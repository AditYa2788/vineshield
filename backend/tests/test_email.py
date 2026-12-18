import os
import unittest
from unittest import mock

from shared import email
from shared.alerts import deliver
from shared.store import MemoryStore

FARMER = {"id": "f1", "email": "farmer@example.com", "lang": "mr", "village_id": "niphad",
          "lat": 20.0794, "lon": 74.1093}
ALERT = {"id": "a1", "lang": "mr", "level": "severe", "min_temp_c": 3.0,
         "message": "निफाड: आज रात्री तापमान 3°C पर्यंत खाली जाण्याची शक्यता आहे.",
         "actions": [{"id": "x", "text": "पहिला <उपाय>"}, {"id": "y", "text": "दुसरा उपाय"}],
         "emailed": False}
ENV = {"SENDER_EMAIL": "alerts@example.com", "SITE_URL": "https://vineshield.amplify.app/"}


class FakeSes:
    def __init__(self, error=None):
        self.error, self.calls = error, []

    def send_email(self, **kwargs):
        self.calls.append(kwargs)
        if self.error:
            raise self.error
        return {"MessageId": "m1"}


class EmailTest(unittest.TestCase):
    def test_compose_in_marathi_with_link_and_escaped_html(self):
        with mock.patch.dict(os.environ, ENV):
            subject, text, body = email.compose(FARMER, ALERT, "निफाड")
        self.assertIn("गंभीर धोका", subject)
        self.assertIn("3°C", subject)
        self.assertIn("1. पहिला <उपाय>", text)
        self.assertIn("https://vineshield.amplify.app/#/f/f1", text)
        self.assertIn("&lt;उपाय&gt;", body)  # action text is escaped in HTML

    def test_send_uses_sender_and_farmer_address(self):
        ses = FakeSes()
        with mock.patch.dict(os.environ, ENV):
            self.assertTrue(email.send_alert(FARMER, ALERT, "निफाड", client=ses))
        call = ses.calls[0]
        self.assertEqual(call["Destination"]["ToAddresses"], ["farmer@example.com"])
        self.assertIn("alerts@example.com", call["FromEmailAddress"])

    def test_failures_return_false(self):
        with mock.patch.dict(os.environ, ENV):
            self.assertFalse(email.send_alert(FARMER, ALERT, "x", client=FakeSes(RuntimeError("sandbox"))))
        with mock.patch.dict(os.environ, {"SENDER_EMAIL": ""}):
            self.assertFalse(email.send_alert(FARMER, ALERT, "x", client=FakeSes()))

    def test_deliver_records_outcome_and_saves(self):
        store = MemoryStore()
        with mock.patch.object(email, "send_alert", return_value=True):
            deliver(FARMER, dict(ALERT), store)
        self.assertTrue(store.list_alerts("f1")[0]["emailed"])
        with mock.patch.object(email, "send_alert", return_value=False):
            deliver(FARMER, {**ALERT, "id": "a2"}, store)
        self.assertFalse(store.list_alerts("f1")[0]["emailed"])


if __name__ == "__main__":
    unittest.main()
