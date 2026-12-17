import unittest

from shared.advice import (
    LANGS, MAX_ACTIONS, MIN_ACTIONS, candidates, default_pick, load_actions, text, validate_choice,
)
from shared.risk import LEVELS


class AdviceFileTest(unittest.TestCase):
    """Guards on the data file itself, so a bad edit to advice.json fails the tests."""

    def test_every_action_is_complete(self):
        ids = set()
        for a in load_actions():
            self.assertNotIn(a["id"], ids, "duplicate id")
            ids.add(a["id"])
            self.assertIn(a["min_level"], LEVELS)
            self.assertIsInstance(a["vetted"], bool)
            for lang in LANGS:
                self.assertTrue(a.get(lang, "").strip(), f"{a['id']} missing {lang}")

    def test_enough_vetted_actions_at_every_level(self):
        for level in LEVELS:
            self.assertGreaterEqual(len(candidates(level)), MIN_ACTIONS, level)


class CandidatesTest(unittest.TestCase):
    def test_never_returns_unvetted(self):
        for level in LEVELS:
            self.assertTrue(all(a["vetted"] for a in candidates(level)))
        unvetted = {a["id"] for a in load_actions() if not a["vetted"]}
        self.assertTrue(unvetted, "expected some unvetted entries in the file")
        for level in LEVELS:
            self.assertFalse(unvetted & {a["id"] for a in candidates(level)})

    def test_higher_levels_include_lower_level_actions(self):
        watch = {a["id"] for a in candidates("watch")}
        severe = {a["id"] for a in candidates("severe")}
        self.assertTrue(watch <= severe)

    def test_level_specific_action_only_when_reached(self):
        self.assertNotIn("berry-cracking", [a["id"] for a in candidates("watch")])
        self.assertIn("berry-cracking", [a["id"] for a in candidates("warning")])

    def test_no_risk_no_actions(self):
        self.assertEqual(candidates(None), [])

    def test_default_pick_size(self):
        for level in LEVELS:
            self.assertTrue(MIN_ACTIONS <= len(default_pick(level)) <= MAX_ACTIONS)


class ValidateChoiceTest(unittest.TestCase):
    def test_accepts_allowed_ids_in_order(self):
        got = validate_choice(["check-at-dawn", "irrigation-moderate"], "watch")
        self.assertEqual([a["id"] for a in got], ["check-at-dawn", "irrigation-moderate"])

    def test_rejects_invented_id(self):
        self.assertIsNone(validate_choice(["irrigation-moderate", "spray-magic"], "watch"))

    def test_rejects_unvetted_id(self):
        self.assertIsNone(validate_choice(["irrigation-moderate", "smoke-fires"], "severe"))

    def test_rejects_action_above_level(self):
        self.assertIsNone(validate_choice(["irrigation-moderate", "berry-cracking"], "watch"))

    def test_rejects_wrong_count_and_duplicates(self):
        self.assertIsNone(validate_choice(["irrigation-moderate"], "watch"))
        self.assertIsNone(validate_choice(["irrigation-moderate"] * 2, "watch"))
        self.assertIsNone(validate_choice("irrigation-moderate", "watch"))


class TextTest(unittest.TestCase):
    def test_language_and_fallback(self):
        action = {"en": "English", "mr": "मराठी"}
        self.assertEqual(text(action, "mr"), "मराठी")
        self.assertEqual(text(action, "hi"), "English")


if __name__ == "__main__":
    unittest.main()
