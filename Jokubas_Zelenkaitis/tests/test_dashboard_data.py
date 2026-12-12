import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import dashboard_data  # noqa: E402


class TestDashboardData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data, cls.recessions = dashboard_data.load_historical_data()

    def test_historical_data_has_all_expected_rows(self):
        self.assertEqual(len(self.data), 203)
        self.assertEqual(str(self.data.index.min().date()), "1959-03-31")
        self.assertEqual(str(self.data.index.max().date()), "2009-09-30")

    def test_additional_indicators_are_derived(self):
        expected = set(dashboard_data.INDICATORS.values())
        self.assertTrue(expected.issubset(self.data.columns))
        self.assertFalse(self.data[list(expected)].iloc[4:].isna().any().any())

    def test_latest_summary_reports_last_bundled_quarter(self):
        summary = dashboard_data.latest_summary(self.data)
        self.assertEqual(summary["latest_quarter"], "2009 Q3")
        self.assertEqual(summary["last_observation"], "2009-09-30")

    def test_nber_chronology_contains_2020_recession(self):
        if (self.recessions["nber_peak_month"] == "2020-02-01").any():
            row = self.recessions.loc[self.recessions["nber_peak_month"] == "2020-02-01"].iloc[0]
            self.assertEqual(str(row["nber_trough_month"].date()), "2020-04-01")

    def test_historical_dashboard_uses_extended_fred_quarters_when_present(self):
        extra_date = pd.Timestamp("2009-12-31")
        extension = pd.DataFrame([{
            "date": extra_date,
            "real_gdp": 16502.754,
            "unemployment_rate": 10.0,
            "cpi_index": 217.347,
            "three_month_tbill_rate": 0.05,
            "nber_recession": 0,
            "real_gdp_growth_qoq_annualized": 4.0,
            "cpi_inflation_yoy": 2.0,
            "quarter": "2009Q4",
        }])
        with TemporaryDirectory() as temp_dir:
            extension_path = Path(temp_dir) / "fred_extended_quarterly.csv"
            recessions_path = Path(temp_dir) / "fred_extended_recession_dates.csv"
            extension.to_csv(extension_path, index=False)
            pd.DataFrame(columns=["nber_peak_month", "nber_trough_month"]).to_csv(recessions_path, index=False)
            with patch.object(dashboard_data, "PLOT_HISTORY_PATH", extension_path), \
                 patch.object(dashboard_data, "PLOT_RECESSIONS_PATH", recessions_path):
                extended_data, _ = dashboard_data.load_historical_data()
        self.assertEqual(extended_data.index.max(), extra_date)
        self.assertAlmostEqual(extended_data.loc[extra_date, "unemployment_rate"], 10.0)
        self.assertAlmostEqual(extended_data.loc[extra_date, "cpi_inflation_yoy"], 2.0)


if __name__ == "__main__":
    unittest.main()
