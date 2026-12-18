import unittest
from datetime import date, datetime, timedelta
from unittest import mock

from checker import app
from shared.config import Thresholds
from shared.forecast import ForecastError, fake_cold_forecast
from shared.store import MemoryStore

TODAY = date(2026, 12, 18)
THRESHOLDS = Thresholds()


def farmer(fid, lat=20.0794, lon=74.1093, village_id="niphad", lang="mr"):
    return {"id": fid, "name": "T", "email": "t@example.com", "lang": lang,
            "village_id": village_id, "place_name": "Niphad", "lat": lat, "lon": lon,
            "created_at": "2026-12-18T10:00:00"}


def mild_forecast(today):
    start = datetime(today.year, today.month, today.day)
    times = [start + timedelta(hours=h) for h in range(72)]
    return times, [15.0] * 72


class CheckerTest(unittest.TestCase):
    def setUp(self):
        self.store = MemoryStore()

    def run_checker(self, forecast=None, side_effect=None, **kwargs):
        with mock.patch.object(app, "fetch_hourly", return_value=forecast,
                               side_effect=side_effect) as fetch:
            summary = app.run(self.store, today=TODAY, thresholds=THRESHOLDS, **kwargs)
        return summary, fetch

    def test_cold_night_creates_one_alert_then_dedupes(self):
        self.store.put_farmer(farmer("a"))
        summary, _ = self.run_checker(fake_cold_forecast(TODAY, coldest_c=3.0))
        self.assertEqual(summary["alerts"], 1)
        alert = self.store.list_alerts("a")[0]
        self.assertEqual(alert["level"], "severe")
        self.assertEqual(alert["night_of"], "2026-12-18")
        self.assertFalse(alert["simulated"])
        self.assertIn("आज रात्री", alert["message"])

        summary, _ = self.run_checker(fake_cold_forecast(TODAY, coldest_c=3.0))
        self.assertEqual(summary["alerts"], 0)
        self.assertEqual(summary["skipped_duplicate"], 1)
        self.assertEqual(len(self.store.list_alerts("a")), 1)

    def test_worse_forecast_sends_a_new_alert(self):
        self.store.put_farmer(farmer("a"))
        self.run_checker(fake_cold_forecast(TODAY, coldest_c=8.0))  # watch
        summary, _ = self.run_checker(fake_cold_forecast(TODAY, coldest_c=5.0))  # warning
        self.assertEqual(summary["alerts"], 1)
        self.assertEqual([a["level"] for a in self.store.list_alerts("a")], ["warning", "watch"])

    def test_simulated_alert_does_not_block_a_real_one(self):
        self.store.put_farmer(farmer("a"))
        self.store.put_alert("a", {"id": "s", "created_at": "2026-12-18T12:00:00",
                                   "night_of": "2026-12-18", "level": "severe", "simulated": True})
        summary, _ = self.run_checker(fake_cold_forecast(TODAY, coldest_c=3.0))
        self.assertEqual(summary["alerts"], 1)

    def test_no_risk(self):
        self.store.put_farmer(farmer("a"))
        summary, _ = self.run_checker(mild_forecast(TODAY))
        self.assertEqual((summary["alerts"], summary["no_risk"]), (0, 1))

    def test_nearby_farms_share_one_forecast_call(self):
        self.store.put_farmer(farmer("a"))
        self.store.put_farmer(farmer("b", lat=20.0791, lon=74.1089, village_id=None))
        self.store.put_farmer(farmer("c", lat=20.20, lon=73.80, village_id=None))
        summary, fetch = self.run_checker(fake_cold_forecast(TODAY))
        self.assertEqual(fetch.call_count, 2)
        self.assertEqual(summary["alerts"], 3)

    def test_forecast_error_is_counted_and_others_continue(self):
        self.store.put_farmer(farmer("a"))
        self.store.put_farmer(farmer("c", lat=20.20, lon=73.80, village_id=None))
        cold = fake_cold_forecast(TODAY)
        summary, _ = self.run_checker(side_effect=[ForecastError("down"), cold])
        self.assertEqual((summary["forecast_errors"], summary["alerts"]), (1, 1))

    def test_bad_record_does_not_stop_the_run(self):
        self.store.put_farmer({"id": "broken"})  # no location
        self.store.put_farmer(farmer("a"))
        summary, _ = self.run_checker(fake_cold_forecast(TODAY))
        self.assertEqual((summary["errors"], summary["alerts"]), (1, 1))

    def test_dry_run_saves_nothing(self):
        self.store.put_farmer(farmer("a"))
        summary, _ = self.run_checker(fake_cold_forecast(TODAY), dry_run=True)
        self.assertEqual(summary["alerts"], 1)
        self.assertEqual(self.store.list_alerts("a"), [])


if __name__ == "__main__":
    unittest.main()
