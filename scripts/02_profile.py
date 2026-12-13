"""Profile the SES extract: variables, structure, quality and hours dispersion.

Writes ``results/data_profile.json``. This is the data-inventory step, not the
econometric analysis: it answers what the file contains and how usable it is.
"""
from __future__ import annotations

import numpy as np
import polars as pl

from common import (
    AGE_ORDER,
    EDUCATION_ORDER,
    FIRM_SIZE_ORDER,
    HOURS,
    RAW,
    VARIABLES,
    WEIGHT,
    load_analysis,
    weighted_mean,
    write_json,
)

IDS = {"KEY_L", "KEY_E"}
CATEGORICAL_NUMERIC = {"B23"}


def numeric_stats(series: pl.Series) -> dict:
    """Count, mean, standard deviation and percentiles, as plain floats."""
    values = series.drop_nulls().to_numpy().astype(float)
    if values.size == 0:
        return {"n": 0}
    q = np.percentile(values, [0, 1, 5, 25, 50, 75, 95, 99, 100])
    return {
        "n": int(values.size),
        "mean": round(float(values.mean()), 3),
        "sd": round(float(values.std(ddof=1)), 3),
        "min": round(float(q[0]), 3),
        "p1": round(float(q[1]), 3),
        "p5": round(float(q[2]), 3),
        "p25": round(float(q[3]), 3),
        "p50": round(float(q[4]), 3),
        "p75": round(float(q[5]), 3),
        "p95": round(float(q[6]), 3),
        "p99": round(float(q[7]), 3),
        "max": round(float(q[8]), 3),
    }


def top_values(series: pl.Series, n: int = 10) -> dict:
    """The n most frequent values, for categorical and identifier columns."""
    counts = series.value_counts(sort=True).head(n)
    return {str(row[0]): int(row[1]) for row in counts.iter_rows()}


def hours_table(df: pl.DataFrame, group: str) -> list[dict]:
    """Hours, earnings and part-time share for one grouping variable."""
    table = (
        df.group_by(group)
        .agg(
            pl.len().alias("n"),
            pl.col(HOURS).mean().alias("mean_hours"),
            pl.col(HOURS).median().alias("median_hours"),
            pl.col(HOURS).std().alias("sd_hours"),
            ((pl.col(HOURS) * pl.col(WEIGHT)).sum() / pl.col(WEIGHT).sum()).alias(
                "weighted_mean_hours"
            ),
            pl.col("hourly_earnings").median().alias("median_hourly_earnings"),
            pl.col("part_time").mean().alias("part_time_share"),
        )
        .sort(group)
    )
    return table.to_dicts()


def ordered(rows: list[dict], group: str, order: list[str]) -> list[dict]:
    return sorted(rows, key=lambda row: order.index(row[group]))


def weighted_corr(x, y, w) -> float:
    """Weighted Pearson correlation, dropping rows with missing values."""
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    w = np.asarray(w, dtype=float)
    mask = np.isfinite(x) & np.isfinite(y) & np.isfinite(w) & (w > 0)
    x, y, w = x[mask], y[mask], w[mask]
    mx = np.average(x, weights=w)
    my = np.average(y, weights=w)
    cov = np.average((x - mx) * (y - my), weights=w)
    vx = np.average((x - mx) ** 2, weights=w)
    vy = np.average((y - my) ** 2, weights=w)
    return float(cov / np.sqrt(vx * vy))


def main() -> None:
    # Inventory the raw extract, then the cleaned sample.
    raw = pl.read_csv(
        RAW / "DUS_2018.csv",
        null_values=["", "NA"],
        infer_schema_length=10_000,
    )
    clean = load_analysis()

    # One entry per raw variable: type, missing count and a short summary.
    variables = {}
    for name in raw.columns:
        series = raw[name]
        entry = {
            "description": VARIABLES.get(name, ""),
            "dtype": str(series.dtype),
            "missing": int(series.null_count()),
        }
        if name in IDS:
            entry["unique_values"] = int(series.n_unique())
        elif name in CATEGORICAL_NUMERIC or not series.dtype.is_numeric():
            entry["top_values"] = top_values(series)
        else:
            entry["stats"] = numeric_stats(series)
        variables[name] = entry

    structure = {
        "rows": raw.height,
        "columns": raw.width,
        "unique_employees": int(raw["KEY_E"].n_unique()),
        "unique_local_units": int(raw["KEY_L"].n_unique()),
        "median_employees_per_unit": float(
            raw.group_by("KEY_L").len()["len"].median()
        ),
        "mean_employees_per_unit": round(
            float(raw.group_by("KEY_L").len()["len"].mean()), 2
        ),
        "single_employee_units": int(
            (raw.group_by("KEY_L").len()["len"] == 1).sum()
        ),
    }

    by_contract = hours_table(clean, "contract_time")
    by_sex = hours_table(clean, "sex")
    by_age = ordered(hours_table(clean, "age_group"), "age_group", AGE_ORDER)
    by_education = ordered(hours_table(clean, "education"), "education", EDUCATION_ORDER)
    by_firm_size = ordered(hours_table(clean, "firm_size"), "firm_size", FIRM_SIZE_ORDER)

    firm = clean.group_by("firm_id").agg(
        pl.col(HOURS).mean().alias("firm_mean"),
        pl.len().alias("n"),
    )
    # Split the variance of hours into a between-unit and a within-unit part.
    hours = clean[HOURS].to_numpy().astype(float)
    firm_mean = firm["firm_mean"].to_numpy().astype(float)
    firm_n = firm["n"].to_numpy().astype(float)
    grand = hours.mean()
    total_var = float(hours.var(ddof=1))
    between_var = float((firm_n * (firm_mean - grand) ** 2).sum() / firm_n.sum())
    within_var = float(total_var - between_var)

    wage_deciles = (
        # Wage deciles use unweighted percentile cutoffs of hourly earnings.
        clean.with_columns(
            pl.Series(
                "wage_decile",
                np.clip(
                    np.digitize(
                        clean["hourly_earnings"].to_numpy(),
                        np.quantile(
                            clean["hourly_earnings"].to_numpy(),
                            np.linspace(0, 1, 11),
                        )[1:-1],
                    ),
                    0,
                    9,
                )
                + 1,
            )
        )
        .group_by("wage_decile")
        .agg(
            pl.len().alias("n"),
            pl.col(HOURS).mean().alias("mean_hours"),
            ((pl.col(HOURS) * pl.col(WEIGHT)).sum() / pl.col(WEIGHT).sum()).alias(
                "weighted_mean_hours"
            ),
            pl.col("hourly_earnings").median().alias("median_hourly_earnings"),
        )
        .sort("wage_decile")
    )

    demeaned = clean.with_columns(
        # Within-unit deviations, so the correlation ignores firm averages.
        (
            pl.col(HOURS)
            - (pl.col(HOURS) * pl.col(WEIGHT)).sum().over("firm_id")
            / pl.col(WEIGHT).sum().over("firm_id")
        ).alias("hours_within"),
        (
            pl.col("log_hourly_earnings")
            - (pl.col("log_hourly_earnings") * pl.col(WEIGHT)).sum().over("firm_id")
            / pl.col(WEIGHT).sum().over("firm_id")
        ).alias("log_wage_within"),
    )

    profile = {
        "source": "data/raw/DUS_2018.csv",
        "sample": {
            "raw_rows": raw.height,
            "analysis_rows": clean.height,
            "unique_employees": structure["unique_employees"],
            "unique_local_units": structure["unique_local_units"],
        },
        "structure": structure,
        "variables": variables,
        "quality": {
            "hours_zero": int((clean[HOURS] == 0).sum()),
            "hours_above_300_raw": int((raw["B32"] > 300).sum()),
            "raw_max_hours": int(raw["B32"].max()),
            "hourly_earnings_min": float(clean["hourly_earnings"].min()),
            "hourly_earnings_max": float(clean["hourly_earnings"].max()),
            "weight_sum": round(float(clean[WEIGHT].sum()), 2),
            "duplicate_employees": int(clean.height - clean["employee_id"].n_unique()),
        },
        "hours": {
            "overall": numeric_stats(clean[HOURS]),
            "weighted_mean": round(
                weighted_mean(clean[HOURS], clean[WEIGHT]), 3
            ),
            "by_contract": by_contract,
            "by_sex": by_sex,
            "by_age": by_age,
            "by_education": by_education,
            "by_firm_size": by_firm_size,
            "by_wage_decile": wage_deciles.to_dicts(),
        },
        "earnings": {
            "hourly": numeric_stats(clean["hourly_earnings"]),
            "monthly": numeric_stats(clean["monthly_earnings"]),
            "annual": numeric_stats(clean["annual_earnings"]),
        },
        "variance_decomposition_hours": {
            "n_employees": int(hours.size),
            "n_local_units": int(firm.height),
            "total_variance": round(total_var, 2),
            "between_unit_variance": round(between_var, 2),
            "within_unit_variance": round(within_var, 2),
            "between_unit_share": round(between_var / total_var, 4),
            "firm_mean_sd": round(float(firm_mean.std(ddof=1)), 2),
            "firm_mean_p10": round(float(np.percentile(firm_mean, 10)), 2),
            "firm_mean_p90": round(float(np.percentile(firm_mean, 90)), 2),
            "units_below_100_hours": int((firm_mean < 100).sum()),
            "units_above_200_hours": int((firm_mean > 200).sum()),
        },
        "correlations": {
            "hours_with_log_hourly_wage": {
                "overall": round(
                    weighted_corr(
                        clean[HOURS],
                        clean["log_hourly_earnings"],
                        clean[WEIGHT],
                    ),
                    4,
                ),
                "within_local_unit": round(
                    weighted_corr(
                        demeaned["hours_within"],
                        demeaned["log_wage_within"],
                        demeaned[WEIGHT],
                    ),
                    4,
                ),
            },
            "hours_with_earnings_october": round(
                weighted_corr(clean[HOURS], clean["monthly_earnings"], clean[WEIGHT]),
                4,
            ),
            "hours_with_overtime": round(
                weighted_corr(clean[HOURS], clean["overtime_hours"], clean[WEIGHT]),
                4,
            ),
            "hours_with_tenure": round(
                weighted_corr(clean[HOURS], clean["tenure_years"], clean[WEIGHT]),
                4,
            ),
        },
    }

    write_json("data_profile.json", profile)
    print(
        f"profile: {profile['sample']['analysis_rows']:,} employees, "
        f"{profile['sample']['unique_local_units']:,} local units; "
        f"between-unit hours variance share "
        f"{profile['variance_decomposition_hours']['between_unit_share']:.1%}"
    )


if __name__ == "__main__":
    main()
