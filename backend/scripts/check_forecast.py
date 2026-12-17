"""Print tonight's and tomorrow night's frost risk for some Nashik villages.

Usage:  py -3.12 scripts/check_forecast.py [village-id ...]
        (no ids = a handful of grape villages)
"""

import json
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(SRC))

from shared.config import load_thresholds, today_ist  # noqa: E402
from shared.forecast import fetch_hourly  # noqa: E402
from shared.risk import evaluate_nights  # noqa: E402

DEFAULT_IDS = ["nashik", "niphad", "pimpalgaon-baswant", "dindori", "sinnar"]


def main(ids):
    villages = json.loads((SRC / "shared" / "data" / "villages.json").read_text(encoding="utf-8"))
    by_id = {v["id"]: v for v in villages["villages"]}
    thresholds = load_thresholds()
    today = today_ist()
    print(f"Thresholds: watch <= {thresholds.watch_c}, warning <= {thresholds.warning_c}, "
          f"severe <= {thresholds.severe_c} (°C)\n")
    for vid in ids or DEFAULT_IDS:
        v = by_id[vid]
        times, temps = fetch_hourly(v["lat"], v["lon"])
        nights = evaluate_nights(times, temps, thresholds, today=today)
        summary = "  |  ".join(
            f"night of {n['night_of']}: {n['min_temp_c']:>4} °C at {n['coldest_at'][11:]} -> {n['level'] or 'ok'}"
            for n in nights
        )
        print(f"{v['name_en']:20s} {summary}")


if __name__ == "__main__":
    main(sys.argv[1:])
