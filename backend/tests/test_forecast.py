import unittest
from datetime import date, datetime

from shared.config import Thresholds
from shared.forecast import ForecastError, build_url, fake_cold_forecast, parse
from shared.risk import evaluate_nights


class ParseTest(unittest.TestCase):
    def test_parses_open_meteo_shape(self):
        payload = {
            "hourly": {
                "time": ["2026-12-18T18:00", "2026-12-18T19:00"],
                "temperature_2m": [15.2, None],
            }
        }
        times, temps = parse(payload)
        self.assertEqual(times[0], datetime(2026, 12, 18, 18, 0))
        self.assertEqual(temps, [15.2, None])

    def test_bad_shape_raises(self):
        with self.assertRaises(ForecastError):
            parse({"error": True, "reason": "bad latitude"})

    def test_length_mismatch_raises(self):
        with self.assertRaises(ForecastError):
            parse({"hourly": {"time": ["2026-12-18T18:00"], "temperature_2m": []}})

    def test_url_has_required_params(self):
        url = build_url(20.0794, 74.1093)
        for part in ("latitude=20.0794", "longitude=74.1093", "hourly=temperature_2m",
                     "timezone=Asia%2FKolkata", "forecast_days=3"):
            self.assertIn(part, url)


class FakeColdForecastTest(unittest.TestCase):
    def test_tonight_hits_requested_low_before_dawn(self):
        today = date(2026, 12, 18)
        times, temps = fake_cold_forecast(today, coldest_c=3.0)
        self.assertEqual(len(times), 72)

        nights = evaluate_nights(times, temps, Thresholds(), today=today)
        self.assertEqual(nights[0]["min_temp_c"], 3.0)
        self.assertEqual(nights[0]["coldest_at"], "2026-12-19T06:00")
        self.assertEqual(nights[0]["level"], "severe")
        # The cold eases the next night.
        self.assertEqual(nights[1]["min_temp_c"], 7.0)
        self.assertEqual(nights[1]["level"], "warning")

    def test_afternoon_is_warm(self):
        times, temps = fake_cold_forecast(date(2026, 12, 18))
        self.assertEqual(temps[14], 28.0)  # 14:00 today
        self.assertTrue(all(-5 < t < 35 for t in temps))


if __name__ == "__main__":
    unittest.main()
