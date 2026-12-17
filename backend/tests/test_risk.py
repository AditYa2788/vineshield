import unittest
from datetime import date, datetime, timedelta

from shared.config import Thresholds, load_thresholds
from shared.risk import classify, evaluate_nights, night_of, worst_night

T = Thresholds()  # defaults: watch 10, warning 7, severe 4


def hourly(start, temps):
    """Hourly timestamps from `start`, one per temperature."""
    return [start + timedelta(hours=i) for i in range(len(temps))], temps


class ClassifyTest(unittest.TestCase):
    def test_boundaries_are_inclusive(self):
        self.assertEqual(classify(10.0, T), "watch")
        self.assertEqual(classify(7.0, T), "warning")
        self.assertEqual(classify(4.0, T), "severe")

    def test_levels(self):
        self.assertIsNone(classify(10.1, T))
        self.assertEqual(classify(8.5, T), "watch")
        self.assertEqual(classify(5.0, T), "warning")
        self.assertEqual(classify(-1.0, T), "severe")


class ThresholdConfigTest(unittest.TestCase):
    def test_env_overrides(self):
        t = load_thresholds({"RISK_WATCH_C": "12", "RISK_WARNING_C": "8", "RISK_SEVERE_C": "5"})
        self.assertEqual((t.watch_c, t.warning_c, t.severe_c), (12.0, 8.0, 5.0))

    def test_defaults(self):
        self.assertEqual(load_thresholds({}), Thresholds())

    def test_wrong_order_rejected(self):
        with self.assertRaises(ValueError):
            Thresholds(watch_c=5, warning_c=7, severe_c=4)


class NightOfTest(unittest.TestCase):
    def test_evening_belongs_to_same_day(self):
        self.assertEqual(night_of(datetime(2026, 12, 18, 18, 0)), date(2026, 12, 18))
        self.assertEqual(night_of(datetime(2026, 12, 18, 23, 0)), date(2026, 12, 18))

    def test_early_morning_belongs_to_previous_evening(self):
        self.assertEqual(night_of(datetime(2026, 12, 19, 0, 0)), date(2026, 12, 18))
        self.assertEqual(night_of(datetime(2026, 12, 19, 7, 0)), date(2026, 12, 18))

    def test_daytime_is_not_night(self):
        self.assertIsNone(night_of(datetime(2026, 12, 19, 8, 0)))
        self.assertIsNone(night_of(datetime(2026, 12, 19, 14, 0)))


class EvaluateNightsTest(unittest.TestCase):
    def test_pre_dawn_minimum_counts_for_tonight(self):
        # From 18:00 on 18 Dec, 48 hours. Tonight's coldest hour is 06:00 on 19 Dec.
        temps = [14.0] * 48
        temps[12] = 6.0   # 06:00 19 Dec -> night of 18 Dec
        temps[13] = 1.0   # 07:00 19 Dec (still night of 18 Dec)
        temps[20] = 0.0   # 14:00 19 Dec, daytime -> ignored
        temps[36] = 9.0   # 06:00 20 Dec -> night of 19 Dec
        times, temps = hourly(datetime(2026, 12, 18, 18), temps)

        nights = evaluate_nights(times, temps, T, today=date(2026, 12, 18))

        self.assertEqual([n["night_of"] for n in nights], ["2026-12-18", "2026-12-19"])
        self.assertEqual(nights[0]["min_temp_c"], 1.0)
        self.assertEqual(nights[0]["coldest_at"], "2026-12-19T07:00")
        self.assertEqual(nights[0]["level"], "severe")
        self.assertEqual(nights[1]["min_temp_c"], 9.0)
        self.assertEqual(nights[1]["level"], "watch")

    def test_missing_values_skipped(self):
        times, temps = hourly(datetime(2026, 12, 18, 18), [None, 12.0, None])
        nights = evaluate_nights(times, temps, T, today=date(2026, 12, 18), nights=1)
        self.assertEqual(nights[0]["min_temp_c"], 12.0)
        self.assertIsNone(nights[0]["level"])

    def test_night_without_data_left_out(self):
        times, temps = hourly(datetime(2026, 12, 18, 18), [12.0] * 6)
        nights = evaluate_nights(times, temps, T, today=date(2026, 12, 18), nights=2)
        self.assertEqual(len(nights), 1)


class WorstNightTest(unittest.TestCase):
    def test_picks_highest_level(self):
        nights = [
            {"night_of": "a", "level": "watch"},
            {"night_of": "b", "level": "severe"},
        ]
        self.assertEqual(worst_night(nights)["night_of"], "b")

    def test_tie_goes_to_earliest(self):
        nights = [
            {"night_of": "a", "level": "warning"},
            {"night_of": "b", "level": "warning"},
        ]
        self.assertEqual(worst_night(nights)["night_of"], "a")

    def test_all_clear(self):
        self.assertIsNone(worst_night([{"night_of": "a", "level": None}]))


if __name__ == "__main__":
    unittest.main()
