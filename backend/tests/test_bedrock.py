import json
import os
import unittest
from datetime import date
from unittest import mock

from shared import bedrock, voice
from shared.alerts import build_alert, public_alert

NIGHT = {"night_of": "2026-12-18", "min_temp_c": 3.0, "coldest_at": "2026-12-19T06:00",
         "level": "severe"}
FARMER = {"id": "f1", "lang": "mr", "village_id": "niphad", "lat": 20.0794, "lon": 74.1093}
TODAY = date(2026, 12, 18)


class FakeClient:
    def __init__(self, reply=None, error=None):
        self.reply, self.error, self.calls = reply, error, []

    def converse(self, **kwargs):
        self.calls.append(kwargs)
        if self.error:
            raise self.error
        text = self.reply if isinstance(self.reply, str) else json.dumps(self.reply, ensure_ascii=False)
        return {"output": {"message": {"content": [{"text": text}]}}}


def compose(client):
    with mock.patch.dict(os.environ, {"BEDROCK_MODEL_ID": "test-model"}):
        return bedrock.compose("निफाड", "आज रात्री", 3.0, "severe", "mr", client=client)


GOOD = {"message": "निफाड: आज रात्री तापमान ३°C पर्यंत खाली जाऊ शकते. गंभीर धोका.",
        "action_ids": ["berry-cracking", "irrigation-moderate", "check-at-dawn"]}


class ComposeTest(unittest.TestCase):
    def test_good_reply_is_used_and_action_text_comes_from_advice_file(self):
        client = FakeClient(GOOD)
        message, actions = compose(client)
        self.assertEqual(message, GOOD["message"])
        self.assertEqual([a["id"] for a in actions], GOOD["action_ids"])
        prompt = client.calls[0]["messages"][0]["content"][0]["text"]
        self.assertIn("berry-cracking", prompt)
        self.assertNotIn("smoke-fires", prompt)  # unvetted actions are never offered

    def test_reply_wrapped_in_prose_still_parses(self):
        reply = "Here you go:\n" + json.dumps(GOOD, ensure_ascii=False) + "\nThanks"
        self.assertIsNotNone(compose(FakeClient(reply)))

    def test_rejected_replies_fall_back(self):
        bad = [
            {**GOOD, "action_ids": ["smoke-fires", "check-at-dawn"]},   # unvetted
            {**GOOD, "action_ids": ["made-up-step", "check-at-dawn"]},  # invented
            {**GOOD, "action_ids": ["check-at-dawn"]},                  # too few
            {**GOOD, "message": "निफाड: आज रात्री थंडी."},                  # no temperature
            {**GOOD, "message": "३°C " + "x" * 500},                       # too long
            "not json at all",
        ]
        for reply in bad:
            with self.subTest(reply=reply):
                self.assertIsNone(compose(FakeClient(reply)))

    def test_bedrock_error_falls_back(self):
        self.assertIsNone(compose(FakeClient(error=RuntimeError("Operation not allowed"))))

    def test_no_model_configured_skips_bedrock(self):
        with mock.patch.dict(os.environ, {"BEDROCK_MODEL_ID": ""}):
            self.assertIsNone(bedrock.compose("x", "y", 3.0, "severe", "mr", client=FakeClient(GOOD)))


class BuildAlertTest(unittest.TestCase):
    def test_uses_bedrock_when_it_answers(self):
        with mock.patch.object(bedrock, "compose", return_value=(GOOD["message"], [
                {"id": "check-at-dawn", "en": "e", "mr": "m", "hi": "h"},
                {"id": "irrigation-moderate", "en": "e2", "mr": "m2", "hi": "h2"}])), \
             mock.patch.object(voice, "synthesize", return_value="audio/f1/x.mp3") as synth:
            alert = build_alert(FARMER, NIGHT, today=TODAY)
        self.assertEqual(alert["written_by"], "bedrock")
        self.assertEqual(alert["message"], GOOD["message"])
        self.assertEqual([a["text"] for a in alert["actions"]], ["m", "m2"])
        self.assertEqual(alert["audio_key"], "audio/f1/x.mp3")
        spoken = synth.call_args[0][0]
        self.assertIn("डिग्री सेल्सियस", spoken)  # Hindi, with the unit spoken out
        self.assertIn("1. h", spoken)

    def test_template_when_bedrock_unavailable(self):
        with mock.patch.object(bedrock, "compose", return_value=None), \
             mock.patch.object(voice, "synthesize", return_value=None):
            alert = build_alert(FARMER, NIGHT, today=TODAY)
        self.assertEqual(alert["written_by"], "template")
        self.assertIn("निफाड", alert["message"])
        self.assertIsNone(alert["audio_key"])

    def test_enrich_false_calls_neither_service(self):
        with mock.patch.object(bedrock, "compose") as comp, \
             mock.patch.object(voice, "synthesize") as synth:
            build_alert(FARMER, NIGHT, today=TODAY, enrich=False)
        comp.assert_not_called()
        synth.assert_not_called()

    def test_public_alert_swaps_key_for_url(self):
        with mock.patch.object(voice, "presigned_url", return_value="https://signed"):
            out = public_alert({"id": "a", "audio_key": "audio/f1/a.mp3"})
        self.assertEqual(out, {"id": "a", "audio_url": "https://signed"})
        self.assertIsNone(public_alert({"id": "old", "audio_url": None})["audio_url"])


if __name__ == "__main__":
    unittest.main()
