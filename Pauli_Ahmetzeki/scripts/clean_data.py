
import json
from pathlib import Path

import pandas as pd

from eurostat_utils import read_eurostat


# --------------------------------------------------
# 1. Locate project files and load configuration
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]

with open(ROOT / "config.json", encoding="utf-8") as file:
    config = json.load(file)

YEAR = config["analysis_year"]

RAW = ROOT / config["raw_data_directory"]
REFERENCE = ROOT / config["reference_data_directory"]
PROCESSED = ROOT / config["processed_data_directory"]

PROCESSED.mkdir(parents=True, exist_ok=True)

variables = [
    config["outcome"],
    config["primary_exposure"],
    *config["secondary_exposures"]
]

print("DATA CLEANING AND MERGING")
print("=" * 50)
print("Analysis year:", YEAR)


# --------------------------------------------------
# 2. Load and clean ECDC data
# --------------------------------------------------

ecdc = pd.read_csv(
    RAW / "ecdc_chlamydia_table1.csv",
    dtype=str,
    keep_default_na=False
)

countries = pd.read_csv(
    REFERENCE / "country_codes.csv"
)

ecdc = ecdc[
    ["country", f"cases_{YEAR}", f"rate_{YEAR}"]
].copy()

ecdc = ecdc.rename(
    columns={
        f"cases_{YEAR}": "chlamydia_cases_raw",
        f"rate_{YEAR}": "chlamydia_rate_raw"
    }
)

# Preserve original missing-data indicators
# and create separate numerical columns.

ecdc["chlamydia_cases"] = pd.to_numeric(
    ecdc["chlamydia_cases_raw"],
    errors="coerce"
)

ecdc["chlamydia_rate"] = pd.to_numeric(
    ecdc["chlamydia_rate_raw"],
    errors="coerce"
)

ecdc["year"] = YEAR

# Match country names to Eurostat identifiers.

ecdc = ecdc.merge(
    countries,
    on="country",
    how="left",
    validate="one_to_one"
)

assert len(ecdc) == 30
assert ecdc["geo"].notna().all()
assert ecdc["geo"].is_unique

print("ECDC countries loaded:", len(ecdc))


# --------------------------------------------------
# 3. Load Eurostat economic datasets
# --------------------------------------------------

health_pct = read_eurostat(
    RAW / "eurostat_health_expenditure_pct_gdp.json",
    "health_pct_gdp"
)

health_capita = read_eurostat(
    RAW / "eurostat_health_expenditure_per_capita.json",
    "health_eur_capita"
)

gdp_capita = read_eurostat(
    RAW / "eurostat_gdp_per_capita.json",
    "gdp_eur_capita"
)

economic_datasets = [
    health_pct,
    health_capita,
    gdp_capita
]


# --------------------------------------------------
# 4. Merge epidemiological and economic data
# --------------------------------------------------

merged = ecdc.copy()

for dataset in economic_datasets:

    merged = merged.merge(
        dataset,
        on=["geo", "year"],
        how="left",
        validate="one_to_one"
    )

assert len(merged) == 30
assert merged["geo"].is_unique
assert merged["year"].eq(YEAR).all()

print("Countries after merging:", len(merged))


# --------------------------------------------------
# 5. Document missing-data reasons
# --------------------------------------------------

def exclusion_reason(row):

    reasons = []

    if pd.isna(row["chlamydia_rate"]):

        if row["chlamydia_cases_raw"] == "NDR":
            reasons.append(
                "No chlamydia data reported"
            )

        elif row["chlamydia_rate_raw"] == "NRC":
            reasons.append(
                "Chlamydia notification rate not calculated"
            )

        else:
            reasons.append(
                "Missing chlamydia notification rate"
            )

    if pd.isna(row["health_pct_gdp"]):
        reasons.append(
            "Missing healthcare expenditure (% GDP)"
        )

    if pd.isna(row["health_eur_capita"]):
        reasons.append(
            "Missing healthcare expenditure per capita"
        )

    if pd.isna(row["gdp_eur_capita"]):
        reasons.append(
            "Missing GDP per capita"
        )

    return "; ".join(reasons)


merged["exclusion_reason"] = merged.apply(
    exclusion_reason,
    axis=1
)


# --------------------------------------------------
# 6. Apply complete-case selection
# --------------------------------------------------

complete_mask = merged[variables].notna().all(axis=1)

merged["included_in_analysis"] = complete_mask

analysis = merged.loc[complete_mask].copy()

excluded = merged.loc[~complete_mask].copy()

# Retain relevant analytical variables.

analysis = analysis[
    [
        "country",
        "geo",
        "year",
        "chlamydia_cases",
        *variables
    ]
]

excluded = excluded[
    [
        "country",
        "geo",
        "year",
        "chlamydia_cases_raw",
        "chlamydia_rate_raw",
        *variables,
        "exclusion_reason"
    ]
]


# --------------------------------------------------
# 7. Validate processed datasets
# --------------------------------------------------

assert len(analysis) + len(excluded) == len(merged)

assert analysis[variables].notna().all().all()

assert not set(analysis["geo"]).intersection(
    excluded["geo"]
)

assert excluded["exclusion_reason"].ne("").all()

for variable in variables:

    assert (analysis[variable] >= 0).all(), (
        f"Negative observation in {variable}"
    )


# --------------------------------------------------
# 8. Save processed datasets
# --------------------------------------------------

merged = merged.sort_values("country")
analysis = analysis.sort_values("country")
excluded = excluded.sort_values("country")

merged.to_csv(
    PROCESSED / "merged_all_countries.csv",
    index=False
)

analysis.to_csv(
    PROCESSED / "analysis_dataset.csv",
    index=False
)

excluded.to_csv(
    PROCESSED / "excluded_countries.csv",
    index=False
)


# --------------------------------------------------
# 9. Print processing summary
# --------------------------------------------------

print("\nAvailable observations:")
print(merged[variables].notna().sum())

print("\nTotal countries:", len(merged))
print("Included countries:", len(analysis))
print("Excluded countries:", len(excluded))

coverage = len(analysis) / len(merged) * 100

print(f"Complete-case coverage: {coverage:.1f}%")

print("\nExcluded countries:")

print(
    excluded[
        ["country", "exclusion_reason"]
    ].to_string(index=False)
)

print("\nGenerated files:")

for filename in [
    "merged_all_countries.csv",
    "analysis_dataset.csv",
    "excluded_countries.csv"
]:

    print(PROCESSED / filename)

print("\nData cleaning completed successfully.")