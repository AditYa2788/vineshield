"""Nightly checker: EventBridge Scheduler runs this every day at 18:00 IST.

For each farmer it reads the forecast for tonight and tomorrow night, and if
either night crosses a threshold it saves an alert for the worse of the two
(unless that night already has an alert at the same or a higher level).

Invoke by hand with {"dry_run": true} to see what it would do without saving.
"""

import logging

from shared.alerts import already_alerted, build_alert, deliver
from shared.config import load_thresholds, today_ist
from shared.forecast import ForecastError, fetch_hourly
from shared.risk import evaluate_nights, worst_night

log = logging.getLogger()
log.setLevel(logging.INFO)

_store = None


def get_store():
    global _store
    if _store is None:
        from shared.store import DynamoStore
        _store = DynamoStore()
    return _store


def location_key(farmer):
    # Farms within about 1 km share one forecast call (Open-Meteo's grid is coarser).
    return (round(float(farmer["lat"]), 2), round(float(farmer["lon"]), 2))


def run(store, *, today, thresholds, dry_run=False, now=None):
    summary = {"farmers": 0, "alerts": 0, "skipped_duplicate": 0, "no_risk": 0,
               "forecast_errors": 0, "errors": 0, "dry_run": dry_run, "created": []}
    forecasts = {}
    for farmer in store.all_farmers():
        summary["farmers"] += 1
        try:
            key = location_key(farmer)
            if key not in forecasts:
                try:
                    forecasts[key] = fetch_hourly(*key)
                except ForecastError as err:
                    forecasts[key] = None
                    log.warning("forecast failed for %s: %s", key, err)
            if forecasts[key] is None:
                summary["forecast_errors"] += 1
                continue

            times, temps = forecasts[key]
            night = worst_night(evaluate_nights(times, temps, thresholds, today))
            if night is None:
                summary["no_risk"] += 1
                continue
            if already_alerted(store, farmer["id"], night):
                summary["skipped_duplicate"] += 1
                continue

            alert = build_alert(farmer, night, today=today, now=now, enrich=not dry_run)
            if not dry_run:
                deliver(farmer, alert, store)
            summary["alerts"] += 1
            summary["created"].append({"farmer_id": farmer["id"], "night_of": night["night_of"],
                                       "level": night["level"], "min_temp_c": night["min_temp_c"]})
        except Exception:
            # One bad record must not stop alerts for everyone else.
            summary["errors"] += 1
            log.exception("checker failed for farmer %s", farmer.get("id"))
    return summary


def handler(event, context):
    event = event if isinstance(event, dict) else {}
    summary = run(get_store(), today=today_ist(), thresholds=load_thresholds(),
                  dry_run=bool(event.get("dry_run")))
    log.info("checker summary: %s", {k: v for k, v in summary.items() if k != "created"})
    return summary
