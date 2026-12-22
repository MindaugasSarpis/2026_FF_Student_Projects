"""Checks of scripts/analyze.py: the share with its error and the bootstrap interval.

Run from the Ervinas_Trusilo folder:  python -m pytest -q tests
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import analyze  # noqa: E402


def test_share_and_its_error():
    s = analyze.share(pd.Series([True, False, False, False]))
    assert s["n_with"] == 1 and s["n_products"] == 4
    assert s["percent"] == 25
    assert abs(s["se_percent"] - 100 * np.sqrt(0.25 * 0.75 / 4)) < 1e-9   # 21.65 %


def test_bootstrap_finds_a_known_shift():
    """Group b is group a moved up by exactly 5: the 95 % interval must hold 5 and not 0."""
    a = np.random.default_rng(1).normal(10, 2, 300)
    lo, hi = analyze.boot_median_diff(a, a + 5, np.random.default_rng(analyze.SEED))
    assert lo < 5 < hi
    assert lo > 0


def test_bootstrap_is_repeatable():
    """The fixed seed gives the same interval every time."""
    a, b = np.arange(50.0), np.arange(50.0) + 1
    first = analyze.boot_median_diff(a, b, np.random.default_rng(analyze.SEED))
    second = analyze.boot_median_diff(a, b, np.random.default_rng(analyze.SEED))
    assert np.array_equal(first, second)
