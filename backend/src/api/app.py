"""API Lambda: one function behind the HTTP API, routed by `routeKey`.

Routes (contract in docs/api.md):
  GET  /hello                   health check shown in the site footer
  POST /farmers                 register a farmer
  GET  /farmers/{id}            profile, upcoming nights, alert history
  POST /farmers/{id}/simulate   demo: alert for a fake 3 °C night
"""

import base64
import json
import logging
import math
import os
import re
import uuid
from dataclasses import asdict
from datetime import datetime, timezone

from shared.alerts import public_alert, simulate_cold_night
from shared.config import load_thresholds, now_ist_string, today_ist
from shared.forecast import ForecastError, fetch_hourly
from shared.places import inside_district, nearest_village, village_by_id
from shared.risk import evaluate_nights

log = logging.getLogger()
log.setLevel(logging.INFO)

LANGS = ("mr", "hi", "en")
EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
ID_RE = re.compile(r"^[0-9a-f]{32}$")
MAX_NAME = 80
MAX_EMAIL = 254

_store = None


def get_store():
    """Created on first use so the tests can swap in a MemoryStore."""
    global _store
    if _store is None:
        from shared.store import DynamoStore
        _store = DynamoStore()
    return _store


class BadRequest(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code
        self.message = message


def respond(status, body):
    return {
        "statusCode": status,
        "headers": {"content-type": "application/json; charset=utf-8"},
        "body": json.dumps(body, ensure_ascii=False),
    }


def read_json(event):
    raw = event.get("body") or ""
    if event.get("isBase64Encoded"):
        raw = base64.b64decode(raw).decode("utf-8")
    try:
        data = json.loads(raw) if raw else {}
    except ValueError:
        raise BadRequest("invalid_json", "Body must be JSON.")
    if not isinstance(data, dict):
        raise BadRequest("invalid_json", "Body must be a JSON object.")
    return data


def as_coordinate(value):
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    value = float(value)
    return value if math.isfinite(value) else None


# ---------- routes ----------

def hello(event):
    return respond(200, {
        "message": "नमस्कार! VineShield API is running.",
        "region": os.environ.get("AWS_REGION", "unknown"),
        "time": datetime.now(timezone.utc).isoformat(),
    })


def register(event):
    data = read_json(event)

    name = data.get("name")
    name = name.strip() if isinstance(name, str) else ""
    if not name or len(name) > MAX_NAME:
        raise BadRequest("invalid_name", f"Name is required (at most {MAX_NAME} characters).")

    email = data.get("email")
    email = email.strip() if isinstance(email, str) else ""
    if len(email) > MAX_EMAIL or not EMAIL_RE.match(email):
        raise BadRequest("invalid_email", "A valid email address is required.")

    lang = data.get("lang") or "mr"
    if lang not in LANGS:
        raise BadRequest("invalid_lang", "lang must be one of mr, hi, en.")

    village = village_by_id(data["village_id"]) if data.get("village_id") else None
    if data.get("village_id") and not village:
        raise BadRequest("invalid_location", "Unknown village_id.")
    if village:
        lat, lon = village["lat"], village["lon"]
        place_name = village["name_en"]
    else:
        lat, lon = as_coordinate(data.get("lat")), as_coordinate(data.get("lon"))
        if lat is None or lon is None or not inside_district(lat, lon):
            raise BadRequest("invalid_location",
                             "Pick a village, or a point on the map inside Nashik district.")
        lat, lon = round(lat, 4), round(lon, 4)
        place_name = f"Near {nearest_village(lat, lon)[0]['name_en']}"

    farmer = {
        "id": uuid.uuid4().hex,
        "name": name,
        "email": email,
        "lang": lang,
        "village_id": village["id"] if village else None,
        "place_name": place_name,
        "lat": lat,
        "lon": lon,
        "created_at": now_ist_string(),
    }
    get_store().put_farmer(farmer)
    log.info("registered farmer %s", farmer["id"])  # no name or email in logs
    return respond(201, {"farmer": farmer})


def find_farmer(event):
    farmer_id = (event.get("pathParameters") or {}).get("id", "")
    farmer = get_store().get_farmer(farmer_id) if ID_RE.match(farmer_id) else None
    return farmer


def get_farmer(event):
    farmer = find_farmer(event)
    if not farmer:
        return respond(404, {"error": "not_found"})
    thresholds = load_thresholds()
    try:
        times, temps = fetch_hourly(farmer["lat"], farmer["lon"], retries=1, timeout=6)
        nights = evaluate_nights(times, temps, thresholds, today_ist())
    except ForecastError as err:
        log.warning("forecast unavailable: %s", err)
        nights = []  # the dashboard says the forecast is down
    return respond(200, {
        "farmer": farmer,
        "thresholds": asdict(thresholds),
        "nights": nights,
        "alerts": [public_alert(a) for a in get_store().list_alerts(farmer["id"])],
    })


def simulate(event):
    farmer = find_farmer(event)
    if not farmer:
        return respond(404, {"error": "not_found"})
    alert = simulate_cold_night(farmer, get_store())
    log.info("simulated alert %s for farmer %s", alert["id"], farmer["id"])
    return respond(201, {"alert": public_alert(alert)})


ROUTES = {
    "GET /hello": hello,
    "POST /farmers": register,
    "GET /farmers/{id}": get_farmer,
    "POST /farmers/{id}/simulate": simulate,
}


def handler(event, context):
    route = ROUTES.get(event.get("routeKey"))
    if route is None:
        return respond(404, {"error": "not_found"})
    try:
        return route(event)
    except BadRequest as err:
        return respond(400, {"error": err.code, "message": err.message})
    except Exception:
        log.exception("unhandled error on %s", event.get("routeKey"))
        return respond(500, {"error": "server", "message": "Something went wrong."})
