import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("textbook", ROOT / "scripts/textbook_engagement.py")
textbook = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(textbook)


class TextbookTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / "examples/synthetic-textbook-engagement.json").read_text())

    def test_separate_methods_and_denominator(self):
        result = textbook.report(self.data)
        self.assertEqual(result["navigation"]["denominator"], 180)
        self.assertEqual(result["pages"][0]["coverage"], .75)
        self.assertEqual(result["pages"][1]["coverage"], .13)
        self.assertIsNone(result["pages"][2]["median_seconds"])

    def test_small_nonzero_complements_and_movement(self):
        self.data["pages"][0]["timed_visits"] = 99
        self.data["pages"][1].update(timed_visits=0, median_seconds=None)
        self.data["moves"]["back"] = 2
        result = textbook.report(self.data)
        self.assertIsNone(result["pages"][0]["visits"])
        self.assertIsNone(result["navigation"]["moves"])

    def test_incomplete(self):
        self.data["complete"] = False
        result = textbook.report(self.data)
        self.assertIsNone(result["navigation"]["denominator"])
        self.assertTrue(all(r["status"] == "incomplete" for r in result["pages"]))

    def test_invalid_input(self):
        self.data["pages"][0]["median_seconds"] = float("inf")
        with self.assertRaises(ValueError):
            textbook.report(self.data)
        self.data["pages"][0]["median_seconds"] = 30
        self.data["pages"][0]["url"] = "https://example.test"
        with self.assertRaises(ValueError):
            textbook.report(self.data)

    def test_zero_timing_not_zero_duration(self):
        self.data["pages"][0].update(timed_visits=0, median_seconds=None)
        self.assertIsNone(textbook.report(self.data)["pages"][0]["median_seconds"])

    def test_tiny_combined_residual_is_withheld_but_not_independent_visible(self):
        self.data["pages"][1]["timed_visits"] = 23
        self.data["pages"].append({**self.data["pages"][0], "method": "active_visible"})
        result = textbook.report(self.data)
        for row in result["pages"][:2]:
            self.assertEqual(row["status"], "withheld")
            self.assertTrue(all(row[key] is None for key in
                                ("visits", "timed_visits", "coverage", "median_seconds")))
        self.assertEqual(result["pages"][-1]["status"], "reported")

    def test_elapsed_methods_require_a_shared_denominator_and_disjoint_counts(self):
        self.data["pages"][1]["visits"] = 110
        with self.assertRaisesRegex(ValueError, "share the page visit denominator"):
            textbook.report(self.data)
        self.data["pages"][1].update(visits=100, timed_visits=26)
        with self.assertRaisesRegex(ValueError, "exceed all page visits"):
            textbook.report(self.data)
