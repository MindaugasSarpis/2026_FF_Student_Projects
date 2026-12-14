"""Shared, validated data-loading helpers for the Economic Crisis Monitor."""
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
EXTENDED_PATH = DATA_DIR / "fred_extended_quarterly.csv"
EXTENDED_RECESSIONS_PATH = DATA_DIR / "fred_extended_recession_dates.csv"
METRICS_PATH = RESULTS_DIR / "metrics.json"

EXTENDED_INDICATORS = {
    "Real GDP growth (quarter-on-quarter, annualized)": "real_gdp_growth_qoq_annualized",
    "Real GDP growth (year-on-year)": "real_gdp_growth_yoy",
    "Unemployment rate": "unemployment_rate",
    "CPI inflation (year-on-year)": "cpi_inflation_yoy",
    "3-month Treasury bill rate": "three_month_tbill_rate",
    "Effective federal funds rate": "effective_fed_funds_rate",
    "2-year Treasury yield": "treasury_2y_rate",
    "10-year Treasury yield": "treasury_10y_rate",
    "10-year minus 2-year spread": "spread_10y2y",
    "Industrial production growth (year-on-year)": "industrial_production_growth_yoy",
    "Payroll growth (year-on-year)": "payroll_growth_yoy",
    "Retail sales growth (year-on-year)": "retail_sales_growth_yoy",
    "M2 money growth (year-on-year)": "m2_growth_yoy",
    "Real consumption growth (year-on-year)": "real_pce_growth_yoy",
    "Real disposable income growth (year-on-year)": "real_disposable_income_growth_yoy",
}

LEGACY_INDICATORS = {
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


def load_json(path: Path, default=None):
    if not path.exists():
        return {} if default is None else default
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def load_historical_data() -> tuple[pd.DataFrame, pd.DataFrame, bool]:
    """Use full FRED quarterly history when available; otherwise use bundled teaching data."""
    if EXTENDED_PATH.exists():
        data = pd.read_csv(EXTENDED_PATH, parse_dates=["date"]).set_index("date").sort_index()
        if EXTENDED_RECESSIONS_PATH.exists():
            recessions = pd.read_csv(EXTENDED_RECESSIONS_PATH, parse_dates=["nber_peak_month", "nber_trough_month"])
        else:
            recessions = pd.read_csv(RECESSION_PATH, parse_dates=["nber_peak_month", "nber_trough_month"])
        return data, recessions, True

    macro = pd.read_csv(MACRO_PATH, parse_dates=["date"]).set_index("date").sort_index()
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
    d["quarter"] = d.index.to_period("Q").astype(str)
    recessions = pd.read_csv(RECESSION_PATH, parse_dates=["nber_peak_month", "nber_trough_month"])
    return d, recessions, False


def load_current_assets():
    snapshot = pd.read_csv(DATA_DIR / "current_macro_snapshot.csv")
    gdp = pd.read_csv(DATA_DIR / "current_gdp_growth.csv")
    cpi = pd.read_csv(DATA_DIR / "current_cpi_monthly.csv")
    yields = pd.read_csv(DATA_DIR / "current_treasury_yields.csv", parse_dates=["date"])
    outlook = load_json(DATA_DIR / "recession_outlook.json", {})
    required = {"indicator", "value", "unit", "observation_period", "release_date", "source_url"}
    if not required.issubset(snapshot.columns):
        raise ValueError("Current macro snapshot has missing provenance columns.")
    for name, frame, cols in [
        ("GDP", gdp, {"quarter", "real_gdp_growth_saar"}),
        ("CPI", cpi, {"month", "headline_monthly_change_sa", "core_monthly_change_sa"}),
        ("Treasury yields", yields, {"date", "three_month_yield", "two_year_yield", "ten_year_yield", "ten_year_minus_two_year"}),
    ]:
        if not cols.issubset(frame.columns):
            raise ValueError(f"{name} data file has missing columns: {sorted(cols - set(frame.columns))}")
    if not outlook.get("primary_probability_pct"):
        raise ValueError("Recession outlook file is missing the current one-year benchmark.")
    return snapshot, gdp, cpi, yields, outlook
