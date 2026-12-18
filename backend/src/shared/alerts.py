"""Turn a risky night into an alert for one farmer.

Used by the simulate endpoint now and by the nightly checker later. Bedrock
(text), Polly (voice note) and SES (email) plug in here as later steps; until
then the message comes from the templates in messages.py.
"""

import uuid
from datetime import datetime

from shared import advice
from shared.config import load_thresholds, now_ist_string, today_ist
from shared.forecast import fake_cold_forecast
from shared.messages import alert_message, night_phrase
from shared.places import place_label
from shared.risk import evaluate_nights, worst_night

SIMULATED_COLDEST_C = 3.0


def build_alert(farmer, night, *, today, now=None, simulated=False):
    lang = farmer.get("lang", "mr")
    level = night["level"]
    actions = advice.default_pick(level)
    return {
        "id": uuid.uuid4().hex,
        "created_at": now_ist_string(now),
        "night_of": night["night_of"],
        "level": level,
        "min_temp_c": night["min_temp_c"],
        "coldest_at": night["coldest_at"],
        "lang": lang,
        "message": alert_message(
            place_label(farmer, lang),
            night_phrase(night["night_of"], today, lang),
            night["min_temp_c"],
            level,
            lang,
        ),
        "actions": [{"id": a["id"], "text": advice.text(a, lang)} for a in actions],
        "audio_url": None,
        "emailed": False,
        "simulated": simulated,
    }


def simulate_cold_night(farmer, store, now: datetime = None):
    """The demo: run the alert pipeline on a fake forecast with a 3 °C night tonight."""
    today = today_ist(now)
    times, temps = fake_cold_forecast(today, coldest_c=SIMULATED_COLDEST_C)
    nights = evaluate_nights(times, temps, load_thresholds(), today)
    night = worst_night(nights)
    alert = build_alert(farmer, night, today=today, now=now, simulated=True)
    store.put_alert(farmer["id"], alert)
    return alert
