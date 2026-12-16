import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import refresh_plot_history as refresh  # noqa: E402


class TestFredQuarterlyBuilder(unittest.TestCase):
    def setUp(self):
        qidx = pd.date_range("2019-01-01", periods=32, freq="QS")
        midx = pd.date_range("2019-01-01", periods=96, freq="MS")
        self.series = {
            "GDPC1": pd.Series(np.linspace(19000, 22000, len(qidx)), index=qidx),
            "UNRATE": pd.Series(np.linspace(3.5, 5.0, len(midx)), index=midx),
            "CPIAUCSL": pd.Series(np.linspace(250, 330, len(midx)), index=midx),
            "TB3MS": pd.Series(np.linspace(1.0, 4.0, len(midx)), index=midx),
            "USREC": pd.Series([0] * 66 + [1] * 6 + [0] * 24, index=midx),
            "FEDFUNDS": pd.Series(np.linspace(1.0, 4.0, len(midx)), index=midx),
            "GS2": pd.Series(np.linspace(1.2, 4.2, len(midx)), index=midx),
            "GS10": pd.Series(np.linspace(2.0, 4.5, len(midx)), index=midx),
            "T10Y2Y": pd.Series(np.linspace(0.8, 0.3, len(midx)), index=midx),
            "INDPRO": pd.Series(np.linspace(100, 120, len(midx)), index=midx),
            "PAYEMS": pd.Series(np.linspace(140000, 150000, len(midx)), index=midx),
            "RSAFS": pd.Series(np.linspace(400000, 500000, len(midx)), index=midx),
            "M2SL": pd.Series(np.linspace(14000, 22000, len(midx)), index=midx),
            "PCEC96": pd.Series(np.linspace(13000, 15000, len(midx)), index=midx),
            "DSPIC96": pd.Series(np.linspace(14000, 16000, len(midx)), index=midx),
        }

    def test_panel_extends_to_latest_gdp_quarter(self):
        frame = refresh.build_quarterly_plot_data(self.series)
        self.assertEqual(frame.iloc[-1]["quarter"], "2026 Q4")
        self.assertIn("real_gdp_growth_qoq_annualized", frame.columns)
        self.assertIn("real_pce_growth_yoy", frame.columns)
        self.assertIn("spread_10y2y", frame.columns)

    def test_recession_intervals_have_peak_and_trough(self):
        intervals = refresh.build_recession_intervals(self.series["USREC"])
        self.assertEqual(list(intervals.columns), ["nber_peak_month", "nber_trough_month"])
        self.assertEqual(len(intervals), 1)
        self.assertEqual(intervals.iloc[0]["nber_peak_month"], pd.Timestamp("2024-06-01"))

    def test_missing_core_series_is_rejected(self):
        with self.assertRaises(ValueError):
            refresh.build_quarterly_plot_data({"GDPC1": self.series["GDPC1"]})




class TestBundledHistory(unittest.TestCase):
    def test_complete_panel(self):
        frame = pd.read_csv(refresh.QUARTERLY_PATH)
        self.assertEqual(frame.quarter.iloc[0], "1959 Q1")
        self.assertGreaterEqual(frame.quarter.iloc[-1], "2026 Q3")
        self.assertFalse(frame.date.duplicated().any())
        self.assertFalse(frame.isna().all().any())

    def test_snapshot_matches_daily_file(self):
        daily = pd.read_csv(refresh.DATA_DIR / 'current_treasury_yields.csv')
        snapshot = pd.read_csv(refresh.DATA_DIR / 'current_macro_snapshot.csv')
        np.testing.assert_allclose(daily.ten_year_yield - daily.two_year_yield,
                                   daily.ten_year_minus_two_year, atol=1e-10)
        spread = snapshot[snapshot.indicator.str.startswith("10-year minus")].iloc[0]
        self.assertEqual(spread.observation_period, daily.date.iloc[-1])
        self.assertAlmostEqual(spread.value, daily.ten_year_minus_two_year.iloc[-1])

if __name__ == "__main__":
    unittest.main()
