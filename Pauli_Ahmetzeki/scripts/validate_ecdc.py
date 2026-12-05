
from pathlib import Path

import pandas as pd


# Locate the project and source dataset
ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/raw/ecdc_chlamydia_table1.csv"

# Load the CSV while preserving missing-data indicators
df = pd.read_csv(SOURCE, dtype=str, keep_default_na=False)

# Expected structure of the source dataset
expected_columns = [
    "country",
    "cases_2023",
    "rate_2023",
    "cases_2024",
    "rate_2024"
]

assert df.columns.tolist() == expected_columns, (
    "Unexpected dataset columns"
)

assert len(df) == 30, "Expected 30 countries"
assert df["country"].nunique() == 30, (
    "Duplicate country names detected"
)

assert df["country"].str.strip().ne("").all(), (
    "Empty country name detected"
)

# Reference totals independently verified against
# ECDC Annual Epidemiological Report for 2024,
# Table 1, page 3.
expected_totals = {
    2023: 230788,
    2024: 213443
}

print("ECDC SOURCE DATA VALIDATION")
print("=" * 50)

for year in [2023, 2024]:

    raw_cases = df[f"cases_{year}"]
    raw_rates = df[f"rate_{year}"]

    # Convert numerical observations while preserving
    # missing observations as NaN.
    cases = pd.to_numeric(raw_cases, errors="coerce")
    rates = pd.to_numeric(raw_rates, errors="coerce")

    # Check that non-numerical values are recognised
    # missing-data indicators.
    assert raw_cases[cases.isna()].eq("NDR").all(), (
        f"Unexpected case-count indicator in {year}"
    )

    assert raw_rates[rates.isna()].eq("NRC").all(), (
        f"Unexpected rate indicator in {year}"
    )

    # Validate numerical observations
    assert (cases.dropna() >= 0).all(), (
        f"Negative case count in {year}"
    )

    assert (cases.dropna() % 1 == 0).all(), (
        f"Non-integer case count in {year}"
    )

    assert (rates.dropna() >= 0).all(), (
        f"Negative notification rate in {year}"
    )

    # Check expected coverage
    assert cases.notna().sum() == 27
    assert rates.notna().sum() == 24

    # Compare total cases against the original report
    assert cases.sum() == expected_totals[year], (
        f"Case total does not match ECDC in {year}"
    )

    print(f"\nYear: {year}")
    print("Countries:", len(df))
    print("Countries reporting cases:", cases.notna().sum())
    print("Available notification rates:", rates.notna().sum())
    print("Missing notification rates:", rates.isna().sum())
    print("Total reported cases:", int(cases.sum()))
    print("Validation: PASSED")

print("\nAll ECDC validation checks passed.")
