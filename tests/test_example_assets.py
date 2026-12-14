import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
GALLERY = EXAMPLES / "visualization-mockups"
SVG = "{http://www.w3.org/2000/svg}"


class ExampleAssets(unittest.TestCase):
    def test_all_svg_mockups_are_local_and_labeled_synthetic(self):
        panels = sorted((GALLERY / "comparison-panels").glob("*.svg"))
        variants = sorted((GALLERY / "individual-variants").glob("*.svg"))
        assets = [*panels, *variants, GALLERY / "posthog-engagement-all-variants.svg"]
        self.assertEqual(len(panels), 5)
        self.assertEqual(len(variants), 15)
        gallery = (GALLERY / "README.md").read_text(encoding="utf-8")
        for panel in panels:
            self.assertEqual(len([p for p in variants if p.stem.startswith(panel.stem + "-")]), 3)
        for asset in assets:
            with self.subTest(asset=asset.name):
                self.assertIn(f"({asset.relative_to(GALLERY).as_posix()})", gallery)
                original = asset.read_text(encoding="utf-8")
                self.assertNotIn("<!DOCTYPE", original.upper())
                root = ET.fromstring(original)
                self.assertEqual(root.tag, SVG + "svg")
                self.assertTrue(root.findtext(SVG + "title"))
                self.assertIn("synthetic", original.lower())
                for node in root.iter():
                    self.assertNotIn(node.tag.rsplit("}", 1)[-1], {"script", "image", "foreignObject", "a"})
                    for attr, value in node.attrib.items():
                        name = attr.rsplit("}", 1)[-1]
                        self.assertFalse(name.lower().startswith("on"))
                        if name == "href":
                            self.assertTrue(value.startswith("#"))

    def test_committed_demo_matches_the_cli(self):
        recorded = EXAMPLES / "demo-report"
        data = json.loads((recorded / "report.json").read_text(encoding="utf-8"))
        self.assertEqual(data["dataset"], "synthetic")
        charts = sorted((recorded / "charts").glob("*.svg"))
        self.assertEqual(len(charts), 6)
        markdown = (recorded / "report.md").read_text(encoding="utf-8")
        self.assertIn("Synthetic teaching example", markdown)
        self.assertEqual(
            sorted(re.findall(r"\]\(charts/([^\)]+\.svg)\)", markdown)),
            [p.name for p in charts],
        )
        with tempfile.TemporaryDirectory() as d:
            output = Path(d) / "demo"
            subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "analyze.py"), "--output", str(output)],
                check=True,
            )
            for artifact in [recorded / "report.md", recorded / "report.json", *charts]:
                self.assertEqual(artifact.read_bytes(), (output / artifact.relative_to(recorded)).read_bytes())
