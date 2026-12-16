import sys
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import run_analysis  # noqa: E402


class TestProjectDataAndLabels(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.macro, cls.recession_dates = run_analysis.load_inputs()
        cls.raw, cls.frame = run_analysis.build_model_frame(cls.macro, cls.recession_dates, 4)

    def test_bundled_dataset_shape_and_coverage(self):
        self.assertEqual(len(self.macro), 203)
        self.assertEqual(self.macro.index.min(), pd.Timestamp("1959-03-31"))
        self.assertEqual(self.macro.index.max(), pd.Timestamp("2009-09-30"))
        self.assertEqual(self.frame.index.min(), pd.Timestamp("1960-03-31"))
        self.assertFalse(self.frame[run_analysis.FEATURES].isna().any().any())

    def test_recession_flags_match_known_nber_quarters(self):
        # 1960Q2 contains the first month of the 1960-61 contraction.
        self.assertEqual(int(self.raw.loc["1960-06-30", "nber_recession"]), 1)
        self.assertEqual(int(self.raw.loc["1961-03-31", "nber_recession"]), 1)
        self.assertEqual(int(self.raw.loc["1961-06-30", "nber_recession"]), 0)
        self.assertEqual(int(self.raw.loc["2008-03-31", "nber_recession"]), 1)

    def test_target_is_forward_looking_and_excludes_current_recessions(self):
        self.assertEqual(int(self.frame.loc["2000-03-31", "target"]), 0)
        self.assertEqual(int(self.frame.loc["2000-06-30", "target"]), 1)
        self.assertEqual(int((self.frame["nber_recession"] == 1).sum()), 0)
        self.assertNotIn(pd.Timestamp("2009-09-30"), self.frame.index)

    def test_chronological_split_is_possible(self):
        split = int(len(self.frame) * 0.8)
        self.assertLess(self.frame.index[split - 1], self.frame.index[split])
        self.assertEqual(self.frame["target"].nunique(), 2)


if __name__ == "__main__":
    unittest.main()
