"""Turn a risky night into an alert for one farmer.

Shared by the simulate endpoint and the nightly checker:
1. Bedrock writes the message and picks 2-4 vetted actions; if it is
   unavailable or its reply fails the checks, the template text and default
   picks from messages.py / advice.py are used instead.
2. Polly reads the alert in Hindi into an MP3 in S3 (skipped on failure).
3. SES emails it to the farmer (deliver), then it is saved.
"""

import uuid
from datetime import datetime

from shared import advice, bedrock, email, voice
from shared.config import load_thresholds, now_ist_string, today_ist
from shared.forecast import fake_cold_forecast
from shared.messages import alert_message, night_phrase
from shared.places import place_label
from shared.risk import evaluate_nights, level_rank, worst_night

SIMULATED_COLDEST_C = 3.0


def build_alert(farmer, night, *, today, now=None, simulated=False, enrich=True):
    """An alert dict. enrich=False skips Bedrock and Polly (for dry runs and tests)."""
    lang = farmer.get("lang", "mr")
    level = night["level"]
    place = place_label(farmer, lang)
    night_words = night_phrase(night["night_of"], today, lang)

    written = bedrock.compose(place, night_words, night["min_temp_c"], level, lang) if enrich else None
    if written:
        message, actions, written_by = *written, "bedrock"
    else:
        message = alert_message(place, night_words, night["min_temp_c"], level, lang)
        actions, written_by = advice.default_pick(level), "template"

    alert_id = uuid.uuid4().hex
    audio = None
    if enrich:
        text = voice.speech_text(farmer, night, [advice.text(a, "hi") for a in actions], today)
        audio = voice.synthesize(text, voice.audio_key(farmer["id"], alert_id))

    return {
        "id": alert_id,
        "created_at": now_ist_string(now),
        "night_of": night["night_of"],
        "level": level,
        "min_temp_c": night["min_temp_c"],
        "coldest_at": night["coldest_at"],
        "lang": lang,
        "message": message,
        "actions": [{"id": a["id"], "text": advice.text(a, lang)} for a in actions],
        "written_by": written_by,
        "audio_key": audio,
        "emailed": False,
        "simulated": simulated,
    }


def public_alert(alert):
    """The alert as the API returns it: a fresh presigned audio_url, no S3 key."""
    out = dict(alert)
    out["audio_url"] = voice.presigned_url(out.pop("audio_key", None))
    return out


def already_alerted(store, farmer_id, night):
    """True if a real (not simulated) alert exists for this night at this level or worse.

    The checker runs every evening and looks two nights ahead, so it sees each
    night twice; a second alert only goes out if the risk got worse.
    """
    rank = level_rank(night["level"])
    return any(
        not a.get("simulated")
        and a["night_of"] == night["night_of"]
        and level_rank(a["level"]) >= rank
        for a in store.list_alerts(farmer_id)
    )


def deliver(farmer, alert, store):
    """Email the alert (if SES will take it), then save it with the outcome."""
    alert["emailed"] = email.send_alert(farmer, alert, place_label(farmer, alert["lang"]))
    store.put_alert(farmer["id"], alert)
    return alert


def simulate_cold_night(farmer, store, now: datetime = None):
    """The demo: run the alert pipeline on a fake forecast with a 3 °C night tonight."""
    today = today_ist(now)
    times, temps = fake_cold_forecast(today, coldest_c=SIMULATED_COLDEST_C)
    nights = evaluate_nights(times, temps, load_thresholds(), today)
    night = worst_night(nights)
    alert = build_alert(farmer, night, today=today, now=now, simulated=True)
    return deliver(farmer, alert, store)
