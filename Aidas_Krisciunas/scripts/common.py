"""Shared paths, variable metadata and plotting defaults for the exam pipeline."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
RESULTS = ROOT / "results"
FIGURES = RESULTS / "figures"

HOURS = "hours_paid"
WEIGHT = "weight"

# Official SES 2018 variable dictionary (DUS_01_variables_2018.xlsx).
# Code to meaning, used by the profile step and the documentation.
VARIABLES = {
    "YEAR": "Reference year",
    "NACE": "Principal economic activity of the local unit (NACE Rev. 2)",
    "KEY_L": "Key identifying the local unit",
    "KEY_E": "Key identifying the employee",
    "A11": "Geographical location of the local unit (NUTS-1)",
    "A12": "Size code of the enterprise the local unit belongs to",
    "A12_CLASS": "Size of the enterprise the local unit belongs to",
    "A15": "Collective pay agreement",
    "B21": "Sex",
    "B22_CLASS": "Age group",
    "B23": "Occupation (ISCO-08)",
    "B25": "Highest successfully completed education (ISCED-2011)",
    "B26": "Length of service in the enterprise (years)",
    "B27": "Contractual working time (FT/PT)",
    "B271": "Share of a full-timer's normal hours (percent)",
    "B28": "Type of employment contract",
    "B31": "Number of weeks in the reference year",
    "B32": "Number of hours paid, October",
    "B321": "Number of overtime hours, October",
    "B33": "Annual days of holiday leave",
    "B41": "Gross annual earnings in the reference year",
    "B411": "Annual bonuses and allowances not paid in each pay period",
    "B42": "Gross earnings, October",
    "B421": "Earnings related to overtime, October",
    "B422": "Special payments for shift work, October",
    "B43": "Average gross hourly earnings, October",
    "B52": "Grossing-up factor for the employees",
}

AGE_ORDER = ["14-29", "30-39", "40-49", "50-59", "60+"]
EDUCATION_ORDER = ["G1", "G2", "G3", "G4"]
FIRM_SIZE_ORDER = ["1_49", "50_249", "GT_250"]


def load_analysis():
    """Load the cleaned analysis sample produced by 01_prepare.py."""
    # Every analysis script reads the same parquet through this loader.
    import polars as pl

    path = PROCESSED / "analysis.parquet"
    if not path.exists():
        raise FileNotFoundError(
            f"{path} is missing; run scripts/01_prepare.py first"
        )
    return pl.read_parquet(path)


def write_json(name: str, payload) -> None:
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / name).write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def weighted_mean(values, weights) -> float:
    import numpy as np

    v = np.asarray(values, dtype=float)
    w = np.asarray(weights, dtype=float)
    mask = np.isfinite(v) & np.isfinite(w) & (w > 0)
    return float((v[mask] * w[mask]).sum() / w[mask].sum())


def style() -> None:
    """Monochrome, print-ready defaults shared by every figure."""
    # One style for all figures, so the report looks consistent.
    matplotlib.rcParams.update(
        {
            "font.family": "serif",
            "mathtext.fontset": "cm",
            "font.size": 9,
            "axes.edgecolor": "#555555",
            "axes.labelcolor": "#333333",
            "axes.titlesize": 10,
            "axes.grid": True,
            "grid.color": "#dddddd",
            "grid.linewidth": 0.6,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "figure.dpi": 220,
            "savefig.dpi": 220,
            "savefig.bbox": "tight",
        }
    )
