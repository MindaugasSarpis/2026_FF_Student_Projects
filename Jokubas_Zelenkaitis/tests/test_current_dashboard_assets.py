import sys
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import dashboard_data  # noqa: E402


class TestCurrentDashboardAssets(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot, cls.gdp, cls.cpi, cls.yields, cls.outlook = dashboard_data.load_current_assets()

    def test_gdp_growth_contains_all_twelve_bundled_quarters(self):
        self.assertEqual(len(self.gdp), 12)
        self.assertEqual(self.gdp.iloc[0]["quarter"], "2023 Q4")
        self.assertEqual(self.gdp.iloc[-1]["quarter"], "2026 Q3")

    def test_treasury_spread_is_fourteen_basis_points(self):
        spread = self.snapshot[
            self.snapshot["indicator"].str.startswith("10-year minus 2-year")
        ].iloc[0]
        self.assertAlmostEqual(float(spread["value"]), 0.14, places=2)

    def test_source_urls_are_read_from_the_snapshot_column(self):
        self.assertIn("source_url", self.snapshot.columns)
        urls = self.snapshot["source_url"].dropna()
        self.assertTrue(urls.str.startswith("https://").all())

    def test_outlook_uses_the_recession_outlook_schema(self):
        self.assertAlmostEqual(self.outlook["primary_probability_pct"], 13.2)
        self.assertAlmostEqual(self.outlook["secondary_probability_pct"], 15.6895, places=4)
        self.assertIn("not the base case", self.outlook["bottom_line"].lower())

    def test_current_assets_loader_returns_five_assets(self):
        self.assertEqual(len((self.snapshot, self.gdp, self.cpi, self.yields, self.outlook)), 5)
        self.assertEqual(self.cpi.iloc[-1]["month"], "2026-11")
        self.assertEqual(pd.Timestamp(self.yields.iloc[-1]["date"]), pd.Timestamp("2026-12-14"))


if __name__ == "__main__":
    unittest.main()
