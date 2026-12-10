from pathlib import Path

import pandas as pd

from eurostat_utils import read_eurostat

# Project directories
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"

# Load ECDC data and country mapping
ecdc = pd.read_csv(RAW / "ecdc_chlamydia_table1.csv")

countries = pd.read_csv(
    ROOT / "data/reference/country_codes.csv"
)

ecdc = ecdc.merge(
    countries,
    on="country",
    how="left",
    validate="one_to_one"
)

assert ecdc["geo"].notna().all(), "Unmatched country codes"

# Load Eurostat datasets
health_pct = read_eurostat(
    RAW / "eurostat_health_expenditure_pct_gdp.json",
    "health_pct_gdp"
)

health_capita = read_eurostat(
    RAW / "eurostat_health_expenditure_per_capita.json",
    "health_eur_capita"
)

gdp = read_eurostat(
    RAW / "eurostat_gdp_per_capita.json",
    "gdp_eur_capita"
)

# Compare the two candidate years
for year in [2023, 2024]:

    print("\n" + "=" * 50)
    print("ANALYSIS YEAR:", year)
    print("=" * 50)

    df = ecdc[["country", "geo", f"rate_{year}"]].copy()

    df = df.rename(
        columns={f"rate_{year}": "chlamydia_rate"}
    )

    df["chlamydia_rate"] = pd.to_numeric(
        df["chlamydia_rate"], errors="coerce"
    )

    df["year"] = year

    for dataset in [health_pct, health_capita, gdp]:
        df = df.merge(
            dataset,
            on=["geo", "year"],
            how="left",
            validate="one_to_one"
        )

    variables = [
        "chlamydia_rate",
        "health_pct_gdp",
        "health_eur_capita",
        "gdp_eur_capita"
    ]

    print("Total EU/EEA countries:", len(df))

    print("\nAvailable observations:")
    print(df[variables].notna().sum())

    complete = df.dropna(subset=variables)

    print("\nCountries with all variables:", len(complete))

    print("\nCountries with incomplete data:")

    incomplete = df[df[variables].isna().any(axis=1)]

    print(
        incomplete[["country"] + variables]
        .to_string(index=False)
    )

    print("\nCountries with complete data:")
    print(", ".join(complete["country"]))

    print("\nLithuania — example observation:")
    print(
        df[df["geo"] == "LT"]
        .to_string(index=False)
    )
