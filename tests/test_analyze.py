import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sample = ROOT / "examples" / "synthetic-aggregates.json"
s = importlib.util.spec_from_file_location("analyze", ROOT/"scripts"/"analyze.py")
a = importlib.util.module_from_spec(s)
s.loader.exec_module(a)

class Tests(unittest.TestCase):
    def setUp(self):
        self.data = a.load(sample)

    def test_cli_artifacts(self):
        with tempfile.TemporaryDirectory() as d:
            out = Path(d) / "r"
            a.run(sample, out)
            self.assertEqual(len(list((out/"charts").glob("*.svg"))), 6)
            ET.parse(out/"charts"/"activated-users.svg")
            result = json.loads((out/"report.json").read_text())
            self.assertEqual(result["series"][1]["windows"][2]["rate_pct"], 40.51)
            self.assertIn("ranked recommendations", (out/"report.md").read_text())

    def test_suppresses_cell_complement_and_totals(self):
        self.data["series"][1]["windows"][0]["numerator"] = 115
        for series in a.analyze(self.data, 10)["series"]:
            w = series["windows"][0]
            self.assertEqual(w["status"], "withheld")
            self.assertFalse(set(w) & {"numerator", "denominator", "value", "rate_pct"})

    def test_incomplete_is_not_published(self):
        w = a.analyze(self.data, 10)["series"][0]["windows"][-1]
        self.assertEqual(w["status"], "incomplete")
        self.assertNotIn("value", w)

    def test_rejects_identifier(self):
        self.data["series"][0]["windows"][0]["distinct_id"] = "forbidden"
        with self.assertRaises(ValueError):
            a.analyze(self.data, 10)

    def test_rejects_overlap(self):
        self.data["series"][0]["windows"][1]["start"] = "2026-11-29"
        with self.assertRaises(ValueError):
            a.analyze(self.data, 10)

    def test_rejects_impossible_numerator(self):
        self.data["series"][1]["windows"][0]["numerator"] = 121
        with self.assertRaises(ValueError):
            a.analyze(self.data, 10)

    def test_does_not_assume_valid_telemetry(self):
        self.data["series"] = self.data["series"][:1]
        self.assertIn("No relevant metrics", a.markdown(a.analyze(self.data, 10)))

    def test_zero_is_distinct_from_missing_and_is_withheld(self):
        self.data["series"][0]["windows"][0]["value"] = 0
        self.assertEqual(a.analyze(self.data, 10)["series"][0]["windows"][0]["status"], "withheld")

    def test_withheld_never_echoed_in_svg(self):
        self.data["series"][1]["windows"][0]["numerator"] = 7
        series = a.analyze(self.data, 10)["series"][1]
        self.assertNotIn("7/120", a.chart(series))

    def test_existing_target_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(FileExistsError):
                a.run(sample, Path(d))


    def test_default_colors_and_nonquantitative_hatch(self):
        self.data["series"][0]["windows"][0]["value"] = 0
        out = a.analyze(self.data, 10)
        chart = a.chart(out["series"][0])
        self.assertIn("#0072B2", chart)
        self.assertIn('width="18" height="18" fill="url(#withheld)"', chart)
        self.assertIn("#009E73", a.chart(out["series"][-1]))
