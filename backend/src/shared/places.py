"""Nashik villages from data/villages.json, and the rules for where a farm may be.

Mirrors frontend/src/lib/places.js so both sides accept the same locations.
"""

import json
import math
from functools import lru_cache
from pathlib import Path

VILLAGES_PATH = Path(__file__).resolve().parent / "data" / "villages.json"

# Roughly Nashik district: inside this box AND within MAX_KM_FROM_VILLAGE of a
# listed village. The box alone lets in parts of neighbouring districts.
DISTRICT_BOUNDS = {"min_lat": 19.3, "max_lat": 21.1, "min_lon": 73.3, "max_lon": 74.9}
MAX_KM_FROM_VILLAGE = 30


@lru_cache(maxsize=1)
def load_villages():
    return json.loads(VILLAGES_PATH.read_text(encoding="utf-8"))["villages"]


def village_by_id(village_id):
    return next((v for v in load_villages() if v["id"] == village_id), None)


def distance_km(lat1, lon1, lat2, lon2):
    """Great-circle distance (haversine)."""
    rad = math.pi / 180
    d_lat = (lat2 - lat1) * rad
    d_lon = (lon2 - lon1) * rad
    a = (math.sin(d_lat / 2) ** 2
         + math.cos(lat1 * rad) * math.cos(lat2 * rad) * math.sin(d_lon / 2) ** 2)
    return 6371 * 2 * math.asin(math.sqrt(a))


def nearest_village(lat, lon):
    """(village, km) for the listed village closest to a point."""
    return min(
        ((v, distance_km(lat, lon, v["lat"], v["lon"])) for v in load_villages()),
        key=lambda pair: pair[1],
    )


def inside_district(lat, lon):
    b = DISTRICT_BOUNDS
    in_box = b["min_lat"] <= lat <= b["max_lat"] and b["min_lon"] <= lon <= b["max_lon"]
    return in_box and nearest_village(lat, lon)[1] <= MAX_KM_FROM_VILLAGE


def village_name(village, lang):
    # Hindi readers read the Devanagari (Marathi) name too.
    return village["name_en"] if lang == "en" else village["name_mr"]


NEAR = {
    "mr": "{} जवळ",
    "hi": "{} के पास",
    "en": "Near {}",
}


def place_label(farmer, lang):
    """A farmer's place in `lang`: the village, or "near <village>" for a map pin."""
    village = village_by_id(farmer.get("village_id"))
    if village:
        return village_name(village, lang)
    near, _ = nearest_village(float(farmer["lat"]), float(farmer["lon"]))
    return NEAR.get(lang, NEAR["en"]).format(village_name(near, lang))
