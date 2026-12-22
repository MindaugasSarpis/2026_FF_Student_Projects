"""Build the analysis sample from the raw 2018 SES extract.

Reads ``data/raw/DUS_2018.csv``, renames the SES codes to readable names,
derives the analysis variables, applies the sample restrictions and writes
``data/processed/analysis.parquet`` plus ``results/prepare_audit.json``.
"""
from __future__ import annotations

import polars as pl

from common import PROCESSED, RAW, write_json

RENAME = {
    "YEAR": "year",
    "NACE": "nace",
    "KEY_L": "firm_id",
    "KEY_E": "employee_id",
    "A11": "region",
    "A12": "firm_size_code",
    "A12_CLASS": "firm_size",
    "A15": "collective_agreement",
    "B21": "sex",
    "B22_CLASS": "age_group",
    "B23": "occupation_isco",
    "B25": "education",
    "B26": "tenure_years",
    "B27": "contract_time",
    "B271": "full_time_hours_share",
    "B28": "contract_type",
    "B31": "weeks_paid",
    "B32": "hours_paid",
    "B321": "overtime_hours",
    "B33": "holiday_days",
    "B41": "annual_earnings",
    "B411": "annual_bonus",
    "B42": "monthly_earnings",
    "B421": "overtime_earnings",
    "B422": "shift_earnings",
    "B43": "hourly_earnings",
    "B52": "weight",
}


def main() -> None:
    # Read the extract as it comes from Statistics Lithuania.
    raw = pl.read_csv(
        RAW / "DUS_2018.csv",
        null_values=["", "NA"],
        infer_schema_length=10_000,
    )
    missing = sorted(set(RENAME) - set(raw.columns))
    if missing:
        raise ValueError(f"raw extract is missing columns: {missing}")

    # Give the SES codes readable names and derive the analysis variables.
    df = raw.rename(RENAME).with_columns(
        (pl.col("sex") == "F").alias("female"),
        (pl.col("contract_time") == "PT").alias("part_time"),
        (pl.col("full_time_hours_share") / 100).alias("fte_share"),
        pl.col("hourly_earnings").log().alias("log_hourly_earnings"),
        pl.col("annual_earnings").log().alias("log_annual_earnings"),
        pl.col("monthly_earnings").log().alias("log_monthly_earnings"),
        (pl.col("occupation_isco") // 100).alias("occupation_major"),
    )

    # Sample restrictions: plausible paid hours, positive earnings and weight.
    hours_out = (df["hours_paid"] < 1) | (df["hours_paid"] > 300)
    hourly_bad = df["hourly_earnings"] <= 0
    annual_bad = df["annual_earnings"] <= 0
    monthly_bad = df["monthly_earnings"] <= 0
    weight_bad = df["weight"] <= 0
    keep = ~(hours_out | hourly_bad | annual_bad | monthly_bad | weight_bad)

    clean = df.filter(keep)
    if clean["employee_id"].n_unique() != clean.height:
        raise ValueError("employee identifier is not unique in the analysis sample")

    # Write the analysis sample and the audit of every exclusion.
    PROCESSED.mkdir(parents=True, exist_ok=True)
    clean.write_parquet(PROCESSED / "analysis.parquet")

    # The audit records each rule separately, so an exclusion is never silent.
    write_json(
        "prepare_audit.json",
        {
            "source": "data/raw/DUS_2018.csv",
            "raw_rows": raw.height,
            "analysis_rows": clean.height,
            "dropped_rows": raw.height - clean.height,
            "exclusion_counts_by_rule": {
                "hours_paid_outside_1_300": int(hours_out.sum()),
                "hourly_earnings_nonpositive": int(hourly_bad.sum()),
                "annual_earnings_nonpositive": int(annual_bad.sum()),
                "monthly_earnings_nonpositive": int(monthly_bad.sum()),
                "weight_nonpositive": int(weight_bad.sum()),
            },
            "unique_employees": int(clean["employee_id"].n_unique()),
            "unique_local_units": int(clean["firm_id"].n_unique()),
            "columns": {name: str(dtype) for name, dtype in clean.schema.items()},
        },
    )
    print(
        f"analysis sample: {clean.height:,} employees "
        f"in {clean['firm_id'].n_unique():,} local units "
        f"({raw.height - clean.height} rows excluded)"
    )


if __name__ == "__main__":
    main()
