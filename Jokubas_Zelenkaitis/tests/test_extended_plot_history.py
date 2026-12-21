import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import refresh_plot_history as refresh  # noqa: E402


class TestExtendedPlotHistory(unittest.TestCase):
    def setUp(self):
        quarterly_dates = pd.date_range("2000-01-01", periods=32, freq="QS")
        monthly_dates = pd.date_range("2000-01-01", periods=96, freq="MS")
        self.series = {
            "GDPC1": pd.Series(10000 * np.exp(np.arange(32) * 0.01), index=quarterly_dates),
            "UNRATE": pd.Series(5 + np.sin(np.arange(96) / 12), index=monthly_dates),
            "CPIAUCSL": pd.Series(170 * np.exp(np.arange(96) * 0.002), index=monthly_dates),
            "TB3MS": pd.Series(4 + 0.5 * np.cos(np.arange(96) / 8), index=monthly_dates),
            "USREC": pd.Series(0, index=monthly_dates),
        }
        self.series["USREC"].loc["2002-03-01":"2002-04-01"] = 1

    def test_quarterly_panel_keeps_all_available_quarters(self):
        result = refresh.build_quarterly_plot_data(self.series)
        self.assertEqual(len(result), 32)
        self.assertEqual(pd.Timestamp(result.date.iloc[-1]), pd.Timestamp("2007-12-31"))
        self.assertIn("unemployment_rate", result.columns)
        self.assertIn("cpi_inflation_yoy", result.columns)
        self.assertTrue(result["real_gdp_growth_qoq_annualized"].iloc[1:].notna().all())

    def test_recession_intervals_use_peak_month_then_contraction_months(self):
        result = refresh.build_recession_intervals(self.series["USREC"])
        self.assertEqual(len(result), 1)
        self.assertEqual(result.loc[0, "nber_peak_month"], pd.Timestamp("2002-02-01"))
        self.assertEqual(result.loc[0, "nber_trough_month"], pd.Timestamp("2002-04-01"))

    def test_fred_csv_parser_ignores_missing_values(self):
        csv_text = "observation_date,UNRATE\n2026-01-01,4.2\n2026-02-01,.\n2026-03-01,4.1\n"
        result = refresh.parse_fred_csv(csv_text, "UNRATE")
        self.assertEqual(len(result), 2)
        self.assertEqual(result.iloc[-1], 4.1)


if __name__ == "__main__":
    unittest.main()
