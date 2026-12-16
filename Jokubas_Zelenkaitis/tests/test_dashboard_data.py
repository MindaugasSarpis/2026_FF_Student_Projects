import sys
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import dashboard_data  # noqa: E402


class TestDashboardDataLoaders(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.loaded = dashboard_data.load_historical_data()

    def test_historical_loader_returns_three_values(self):
        self.assertEqual(len(self.loaded), 3)
        data, recessions, is_extended = self.loaded
        self.assertIsInstance(data, pd.DataFrame)
        self.assertIsInstance(recessions, pd.DataFrame)
        self.assertIsInstance(is_extended, bool)

    def test_extended_history_is_selected_when_bundled(self):
        data, _, is_extended = self.loaded
        self.assertTrue(is_extended)
        self.assertIn("real_gdp_growth_qoq_annualized", data.columns)
        self.assertIn("unemployment_rate", data.columns)

    def test_historical_panel_is_chronologically_indexed(self):
        data, _, _ = self.loaded
        self.assertTrue(data.index.is_monotonic_increasing)
        self.assertFalse(data.index.has_duplicates)
        self.assertGreaterEqual(data.index.min(), pd.Timestamp("1959-01-01"))

    def test_recession_dates_have_expected_fields(self):
        _, recessions, _ = self.loaded
        self.assertIn("nber_peak_month", recessions.columns)
        self.assertIn("nber_trough_month", recessions.columns)
        self.assertTrue(pd.api.types.is_datetime64_any_dtype(recessions["nber_peak_month"]))


if __name__ == "__main__":
    unittest.main()
