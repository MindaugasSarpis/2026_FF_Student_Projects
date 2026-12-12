"""Data loading and feature preparation shared by the local Streamlit dashboard."""
from __future__ import annotations

from pathlib import Path
import json
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
RESULTS_DIR = ROOT / "results"
MACRO_PATH = DATA_DIR / "us_macro_quarterly.csv"
RECESSION_PATH = DATA_DIR / "nber_recession_dates.csv"
FRED_PATH = DATA_DIR / "fred_extended_monthly.csv"
PLOT_HISTORY_PATH = DATA_DIR / "fred_extended_quarterly.csv"
PLOT_RECESSIONS_PATH = DATA_DIR / "fred_extended_recession_dates.csv"
METRICS_PATH = RESULTS_DIR / "metrics.json"

INDICATORS = {
    "Real GDP growth (quarter-on-quarter, annualized)": "gdp_growth_qoq_annualized",
    "Real GDP growth (year-on-year)": "gdp_growth_yoy",
    "Unemployment rate": "unemployment_rate",
    "Unemployment change (year-on-year)": "unemployment_change_yoy",
    "CPI inflation (year-on-year)": "cpi_inflation_yoy",
    "3-month Treasury bill rate": "three_month_tbill_rate",
    "Real consumption growth (year-on-year)": "consumption_growth_yoy",
    "Real private investment growth (year-on-year)": "investment_growth_yoy",
    "Real government spending growth (year-on-year)": "government_growth_yoy",
    "Real disposable income growth (year-on-year)": "income_growth_yoy",
    "M1 money supply growth (year-on-year)": "m1_growth_yoy",
    "Real interest rate": "real_interest_rate",
    "Population growth (year-on-year)": "population_growth_yoy",
}


def load_historical_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load the bundled quarterly data and NBER dates; derive extra indicators."""
    if not MACRO_PATH.exists() or not RECESSION_PATH.exists():
        raise FileNotFoundError("Expected data/us_macro_quarterly.csv and data/nber_recession_dates.csv")
    macro = pd.read_csv(MACRO_PATH, parse_dates=["date"]).set_index("date").sort_index()
    recessions = pd.read_csv(RECESSION_PATH, parse_dates=["nber_peak_month", "nber_trough_month"])
    required = {"realgdp", "realcons", "realinv", "realgovt", "realdpi", "cpi", "m1", "tbilrate", "unemp", "pop", "realint"}
    missing = required.difference(macro.columns)
    if missing:
        raise ValueError(f"Historical dataset is missing required columns: {sorted(missing)}")

    d = macro.copy()
    d["gdp_growth_qoq_annualized"] = 400 * np.log(d["realgdp"] / d["realgdp"].shift(1))
    d["gdp_growth_yoy"] = 100 * np.log(d["realgdp"] / d["realgdp"].shift(4))
    d["unemployment_rate"] = d["unemp"]
    d["unemployment_change_yoy"] = d["unemp"] - d["unemp"].shift(4)
    d["cpi_inflation_yoy"] = 100 * np.log(d["cpi"] / d["cpi"].shift(4))
    d["three_month_tbill_rate"] = d["tbilrate"]
    d["consumption_growth_yoy"] = 100 * np.log(d["realcons"] / d["realcons"].shift(4))
    d["investment_growth_yoy"] = 100 * np.log(d["realinv"] / d["realinv"].shift(4))
    d["government_growth_yoy"] = 100 * np.log(d["realgovt"] / d["realgovt"].shift(4))
    d["income_growth_yoy"] = 100 * np.log(d["realdpi"] / d["realdpi"].shift(4))
    d["m1_growth_yoy"] = 100 * np.log(d["m1"] / d["m1"].shift(4))
    d["real_interest_rate"] = d["realint"]
    d["population_growth_yoy"] = 100 * np.log(d["pop"] / d["pop"].shift(4))

    # When the user has refreshed the chart data from FRED, extend the same core
    # indicators through the latest published GDP quarter. Other variables that
    # are only present in the bundled academic sample remain unchanged and are
    # visibly missing after their source sample ends.
    if PLOT_HISTORY_PATH.exists():
        extended = pd.read_csv(PLOT_HISTORY_PATH, parse_dates=["date"]).set_index("date").sort_index()
        d = d.reindex(d.index.union(extended.index)).sort_index()
        core_columns = [
            "gdp_growth_qoq_annualized", "unemployment_rate",
            "cpi_inflation_yoy", "three_month_tbill_rate",
        ]
        for column in core_columns:
            if column in extended.columns:
                d.loc[extended.index, column] = extended[column]
        if PLOT_RECESSIONS_PATH.exists():
            recessions = pd.read_csv(
                PLOT_RECESSIONS_PATH,
                parse_dates=["nber_peak_month", "nber_trough_month"],
            )

    d["quarter"] = d.index.to_period("Q").astype(str)
    return d, recessions


def load_json(path: Path, default=None):
    if not path.exists():
        return {} if default is None else default
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def load_fred_extended() -> pd.DataFrame | None:
    """Load optional FRED monthly extension if it has been downloaded locally."""
    if not FRED_PATH.exists():
        return None
    frame = pd.read_csv(FRED_PATH, parse_dates=["date"]).set_index("date").sort_index()
    return frame


def latest_summary(data: pd.DataFrame) -> dict:
    latest = data.iloc[-1]
    return {
        "latest_quarter": data.index[-1].to_period("Q").strftime("%Y Q%q"),
        "last_observation": data.index[-1].date().isoformat(),
        "gdp_growth_qoq_annualized": float(latest["gdp_growth_qoq_annualized"]),
        "unemployment_rate": float(latest["unemployment_rate"]),
        "cpi_inflation_yoy": float(latest["cpi_inflation_yoy"]),
        "three_month_tbill_rate": float(latest["three_month_tbill_rate"]),
    }

CURRENT_SNAPSHOT_PATH = DATA_DIR / "current_macro_snapshot.csv"
CURRENT_GDP_PATH = DATA_DIR / "current_gdp_growth.csv"
CURRENT_CPI_PATH = DATA_DIR / "current_cpi_monthly.csv"
CURRENT_YIELDS_PATH = DATA_DIR / "current_treasury_yields.csv"
CURRENT_CONCLUSIONS_PATH = DATA_DIR / "current_conclusions.json"


def load_current_assets():
    """Load the bundled, dated current-release snapshot and trend series."""
    paths = [
        CURRENT_SNAPSHOT_PATH, CURRENT_GDP_PATH, CURRENT_CPI_PATH,
        CURRENT_YIELDS_PATH, CURRENT_CONCLUSIONS_PATH,
    ]
    missing = [str(path.relative_to(ROOT)) for path in paths if not path.exists()]
    if missing:
        raise FileNotFoundError("Current dashboard data files are missing: " + ", ".join(missing))
    snapshot = pd.read_csv(CURRENT_SNAPSHOT_PATH)
    gdp = pd.read_csv(CURRENT_GDP_PATH, parse_dates=["date"])
    cpi = pd.read_csv(CURRENT_CPI_PATH)
    yields = pd.read_csv(CURRENT_YIELDS_PATH, parse_dates=["date"])
    conclusions = load_json(CURRENT_CONCLUSIONS_PATH, {})
    if snapshot.empty or gdp.empty or cpi.empty or yields.empty:
        raise ValueError("One or more current dashboard datasets are empty.")
    return snapshot, gdp, cpi, yields, conclusions
