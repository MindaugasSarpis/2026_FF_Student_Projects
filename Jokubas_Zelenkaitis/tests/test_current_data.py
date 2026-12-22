import json
import sys
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import dashboard_data  # noqa: E402


class TestCurrentSnapshot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot, cls.gdp, cls.cpi, cls.yields, cls.outlook = dashboard_data.load_current_assets()

    def test_snapshot_is_cut_off_at_december_2026(self):
        dates = pd.to_datetime(self.snapshot["release_date"].dropna())
        self.assertTrue((dates <= pd.Timestamp("2026-12-14")).all())
        self.assertGreaterEqual(len(self.snapshot), 20)
        self.assertTrue(self.snapshot["source_url"].str.startswith("https://").all())

    def test_current_data_through_latest_published_periods(self):
        self.assertEqual(self.gdp.iloc[-1]["quarter"], "2026 Q3")
        self.assertEqual(float(self.gdp.iloc[-1]["real_gdp_growth_saar"]), 4.3)
        self.assertEqual(self.cpi.iloc[-1]["month"], "2026-11")
        self.assertEqual(float(self.cpi.iloc[-1]["headline_monthly_change_sa"]), -0.1)
        self.assertEqual(pd.Timestamp(self.yields.iloc[-1]["date"]), pd.Timestamp("2026-12-14"))

    def test_external_recession_benchmarks_are_explicit(self):
        self.assertEqual(self.outlook["primary_probability_pct"], 13.2)
        self.assertAlmostEqual(self.outlook["secondary_probability_pct"], 15.6895, places=4)
        self.assertIn("not the base case", self.outlook["bottom_line"].lower())

    def test_result_recap_exists(self):
        report = ROOT / "results" / "report.md"
        self.assertTrue(report.exists())
        text = report.read_text(encoding="utf-8")
        self.assertIn("13.2%", text)
        self.assertIn("14 December 2026", text)
        self.assertIn("Lithuania", text)


if __name__ == "__main__":
    unittest.main()
