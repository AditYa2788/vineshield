"""Build src/shared/data/villages.json from Open-Meteo's free geocoding API.

Usage:  py -3.12 scripts/build_villages.py

Each place is looked up by its English name. Only results inside Nashik district,
Maharashtra are accepted, so a same-named village elsewhere in India can't slip in.
"""

import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
OUT = Path(__file__).resolve().parent.parent / "src" / "shared" / "data" / "villages.json"

# (id, English name to search, Marathi name, taluka in English, taluka in Marathi)
# Grape-growing towns and villages first, then the remaining taluka headquarters.
# (Saykheda, Mohadi and Umrane were dropped: GeoNames has no entry for them in the
# right taluka, and we would rather leave a place out than guess its location.
# Farmers can still pick any spot on the map.)
PLACES = [
    ("nashik", "Nashik", "नाशिक", "Nashik", "नाशिक"),
    ("niphad", "Niphad", "निफाड", "Niphad", "निफाड"),
    ("pimpalgaon-baswant", "Pimpalgaon Baswant", "पिंपळगाव बसवंत", "Niphad", "निफाड"),
    ("ozar", "Ozar", "ओझर", "Niphad", "निफाड"),
    ("lasalgaon", "Lasalgaon", "लासलगाव", "Niphad", "निफाड"),
    ("vinchur", "Vinchur", "विंचूर", "Niphad", "निफाड"),
    ("dindori", "Dindori", "दिंडोरी", "Dindori", "दिंडोरी"),
    ("vani", "Vani", "वणी", "Dindori", "दिंडोरी"),
    ("palkhed", "Palkhed", "पालखेड", "Dindori", "दिंडोरी"),
    ("chandwad", "Chandwad", "चांदवड", "Chandwad", "चांदवड"),
    ("sinnar", "Sinnar", "सिन्नर", "Sinnar", "सिन्नर"),
    ("kalwan", "Kalwan", "कळवण", "Kalwan", "कळवण"),
    ("satana", "Satana", "सटाणा", "Baglan", "बागलाण"),
    ("nampur", "Nampur", "नामपूर", "Baglan", "बागलाण"),
    ("deola", "Deola", "देवळा", "Deola", "देवळा"),
    ("malegaon", "Malegaon", "मालेगाव", "Malegaon", "मालेगाव"),
    ("nandgaon", "Nandgaon", "नांदगाव", "Nandgaon", "नांदगाव"),
    ("yeola", "Yeola", "येवला", "Yeola", "येवला"),
    ("igatpuri", "Igatpuri", "इगतपुरी", "Igatpuri", "इगतपुरी"),
    ("ghoti", "Ghoti", "घोटी", "Igatpuri", "इगतपुरी"),
    ("trimbak", "Trimbak", "त्र्यंबकेश्वर", "Trimbakeshwar", "त्र्यंबकेश्वर"),
    ("peth", "Peth", "पेठ", "Peth", "पेठ"),
    ("surgana", "Surgana", "सुरगाणा", "Surgana", "सुरगाणा"),
]


# Other spellings to try when the main name isn't found (GeoNames spellings vary).
ALT_NAMES = {
    "chandwad": ["Chandvad", "Chandor"],
    "kalwan": ["Kalvan"],
    "peth": ["Peint", "Peth Nashik"],
    "deola": ["Devla", "Dewla", "Devala"],
}

# How GeoNames may spell each taluka (its "admin3" field).
TALUKA_ALIASES = {
    "Yeola": {"yeola", "yevla"},
    "Baglan": {"baglan", "satana"},
    "Trimbakeshwar": {"trimbakeshwar", "trimbak"},
    "Peth": {"peth", "peint"},
    "Chandwad": {"chandwad", "chandvad", "chandor"},
    "Kalwan": {"kalwan", "kalvan"},
    "Deola": {"deola", "devla", "dewla", "devala"},
}


def taluka_matches(result, taluka):
    admin3 = (result.get("admin3") or "").strip().lower()
    return admin3 in TALUKA_ALIASES.get(taluka, {taluka.lower()})


def lookup(name, taluka):
    """Return the best match for `name` that lies in `taluka` of Nashik district."""
    query = urllib.parse.urlencode(
        {"name": name, "count": 20, "language": "en", "format": "json", "countryCode": "IN"}
    )
    for attempt in range(4):
        try:
            with urllib.request.urlopen(f"{GEOCODE_URL}?{query}", timeout=30) as resp:
                results = json.load(resp).get("results", [])
            break
        except OSError as err:  # timeouts and connection resets
            if attempt == 3:
                raise
            print(f"     retrying {name} after: {err}")
            time.sleep(2 * (attempt + 1))
    in_taluka = [
        r for r in results
        if r.get("admin1") == "Maharashtra"
        and "Nashik" in (r.get("admin2") or "")
        and taluka_matches(r, taluka)
    ]
    if not in_taluka:
        return None
    # Prefer the most populous match (towns over hamlets of the same name).
    return max(in_taluka, key=lambda r: r.get("population") or 0)


def main():
    villages, missing = [], []
    for vid, name, name_mr, taluka, taluka_mr in PLACES:
        hit = None
        for candidate in [name, *ALT_NAMES.get(vid, [])]:
            hit = lookup(candidate, taluka)
            time.sleep(0.3)  # be polite to the free API
            if hit:
                break
        if hit is None:
            missing.append(f"{name} ({taluka})")
            continue
        villages.append({
            "id": vid,
            "name_en": name,
            "name_mr": name_mr,
            "taluka_en": taluka,
            "taluka_mr": taluka_mr,
            "lat": round(hit["latitude"], 4),
            "lon": round(hit["longitude"], 4),
        })
        print(f"ok   {name:20s} {hit['latitude']:.4f}, {hit['longitude']:.4f}  ({hit.get('admin3') or hit.get('admin2')})")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "source": "Open-Meteo Geocoding API (GeoNames data, CC BY 4.0)",
        "district": "Nashik, Maharashtra",
        "villages": villages,
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\nwrote {len(villages)} places to {OUT}")
    if missing:
        print("NOT FOUND in Nashik district:", ", ".join(missing))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
