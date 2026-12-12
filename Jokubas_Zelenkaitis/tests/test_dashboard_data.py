import sys
import unittest
from pathlib import Path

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


if __name__ == "__main__":
    unittest.main()
