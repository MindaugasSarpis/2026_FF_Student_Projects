"""Estimate hours regressions: composition, contract, wages and firm effects.

Writes ``results/regressions.json`` and ``results/regression_table.csv``.
All estimates are associational; the data are a single cross-section.
"""
from __future__ import annotations

import numpy as np
import polars as pl
import statsmodels.api as sm
import statsmodels.formula.api as smf

from common import HOURS, RESULTS, WEIGHT, load_analysis, write_json

WEEKS_PER_MONTH = 52.14 / 12

CONTROLS = (
    "female + C(age_group) + C(education) + tenure_years + I(tenure_years**2) "
    "+ C(firm_size) + C(occupation_major) + C(nace)"
)
MODELS = {
    "composition": f"weekly_hours ~ {CONTROLS}",
    "contract": f"weekly_hours ~ part_time + {CONTROLS}",
    "with_wage": f"weekly_hours ~ log_hourly_earnings + part_time + {CONTROLS}",
}


def coefficient_rows(result, model: str) -> list[dict]:
    ci = result.conf_int()
    rows = []
    for term in result.params.index:
        rows.append(
            {
                "model": model,
                "term": term,
                "coef": round(float(result.params[term]), 4),
                "std_error": round(float(result.bse[term]), 4),
                "p_value": round(float(result.pvalues[term]), 4),
                "ci_low": round(float(ci.loc[term, 0]), 4),
                "ci_high": round(float(ci.loc[term, 1]), 4),
            }
        )
    return rows


def weighted_demean(values: np.ndarray, groups: np.ndarray, weights: np.ndarray) -> np.ndarray:
    frame = pl.DataFrame({"g": groups, "x": values, "w": weights}).with_columns(
        (pl.col("x") * pl.col("w")).alias("xw")
    )
    means = frame.group_by("g").agg((pl.col("xw").sum() / pl.col("w").sum()).alias("mean"))
    joined = frame.join(means, on="g", how="left")
    return joined["x"].to_numpy() - joined["mean"].to_numpy()


def main() -> None:
    df = load_analysis().with_columns(
        (pl.col(HOURS) / WEEKS_PER_MONTH).alias("weekly_hours")
    )

    results = {
        "outcome": "weekly paid hours (B32 / 4.345)",
        "note": (
            "OLS/WLS associations, not causal effects. The cross-section has no "
            "exogenous variation in wages, hours or firm assignment. Standard "
            "errors are clustered by local unit."
        ),
        "sample": {
            "employees": int(df.height),
            "local_units": int(df["firm_id"].n_unique()),
            "weighted": True,
        },
        "models": {},
    }
    table_rows: list[dict] = []

    # Three WLS models on the same sample: controls only, then contract type,
    # then wages. Standard errors cluster by local unit.
    for label, formula in MODELS.items():
        result = smf.wls(formula, data=df, weights=df[WEIGHT].to_numpy()).fit(
            cov_type="cluster",
            cov_kwds={"groups": df["firm_id"].to_numpy()},
        )
        rows = coefficient_rows(result, label)
        results["models"][label] = {
            "formula": formula,
            "n": int(result.nobs),
            "r2": round(float(result.rsquared), 4),
            "r2_adjusted": round(float(result.rsquared_adj), 4),
            "covariance": "cluster-robust by local unit",
            "coefficients": rows,
        }
        table_rows.extend(rows)

    try:
        # Within-unit model: demean hours and covariates by local unit, so the
        # comparison is between workers in the same workplace.
        firm = df["firm_id"].to_numpy()
        weights = df[WEIGHT].to_numpy().astype(float)
        y = weighted_demean(df["weekly_hours"].to_numpy().astype(float), firm, weights)
        x = np.column_stack(
            [
                weighted_demean(df["log_hourly_earnings"].to_numpy().astype(float), firm, weights),
                weighted_demean(df["tenure_years"].to_numpy().astype(float), firm, weights),
                weighted_demean((df["tenure_years"].to_numpy().astype(float) ** 2), firm, weights),
                weighted_demean(df["part_time"].cast(pl.Int8).to_numpy().astype(float), firm, weights),
            ]
        )
        keep = np.isfinite(y) & np.all(np.isfinite(x), axis=1) & np.isfinite(weights)
        y = y[keep]
        x = x[keep]
        firm = firm[keep]
        weights = weights[keep]
        wsum = weights.sum()
        ybar = np.average(y, weights=weights)
        resid = y - x @ np.linalg.lstsq(np.sqrt(weights)[:, None] * x, np.sqrt(weights) * y, rcond=None)[0]
        tss_within = np.sum(weights * (y - ybar) ** 2)
        ssr_within = np.sum(weights * resid**2)
        fe_fit = sm.WLS(y, x, weights=weights).fit(
            cov_type="cluster",
            cov_kwds={"groups": firm},
        )
        fe_names = ["log_hourly_earnings", "tenure_years", "tenure_sq", "part_time"]
        fe_rows = [
            {
                "model": "within_local_unit",
                "term": name,
                "coef": round(float(fe_fit.params[i]), 4),
                "std_error": round(float(fe_fit.bse[i]), 4),
                "p_value": round(float(fe_fit.pvalues[i]), 4),
                "ci_low": round(float(fe_fit.conf_int()[i, 0]), 4),
                "ci_high": round(float(fe_fit.conf_int()[i, 1]), 4),
            }
            for i, name in enumerate(fe_names)
        ]
        results["models"]["within_local_unit"] = {
            "formula": "weekly_hours ~ log_hourly_earnings + tenure + tenure^2 + part_time | firm FE",
            "n": int(len(y)),
            "r2_within": round(float(1 - ssr_within / tss_within), 4),
            "covariance": "cluster-robust by local unit",
            "coefficients": fe_rows,
        }
        table_rows.extend(fe_rows)

        # The same model without part-time, to see how much that variable adds.
        x_wage_only = np.column_stack(
            [
                weighted_demean(df["log_hourly_earnings"].to_numpy().astype(float), df["firm_id"].to_numpy(), df[WEIGHT].to_numpy().astype(float)),
                weighted_demean(df["tenure_years"].to_numpy().astype(float), df["firm_id"].to_numpy(), df[WEIGHT].to_numpy().astype(float)),
                weighted_demean((df["tenure_years"].to_numpy().astype(float) ** 2), df["firm_id"].to_numpy(), df[WEIGHT].to_numpy().astype(float)),
            ]
        )
        keep2 = np.isfinite(df["weekly_hours"].to_numpy().astype(float)) & np.all(np.isfinite(x_wage_only), axis=1) & np.isfinite(df[WEIGHT].to_numpy().astype(float))
        y2 = df["weekly_hours"].to_numpy().astype(float)[keep2]
        firm2 = df["firm_id"].to_numpy()[keep2]
        w2 = df[WEIGHT].to_numpy().astype(float)[keep2]
        y2 = y2 - (pl.DataFrame({"g": firm2, "x": y2, "w": w2}).with_columns((pl.col("x")*pl.col("w")).alias("xw")).join(pl.DataFrame({"g": firm2, "x": y2, "w": w2}).with_columns((pl.col("x")*pl.col("w")).alias("xw")).group_by("g").agg((pl.col("xw").sum()/pl.col("w").sum()).alias("m")), on="g")["m"].to_numpy())
        x2 = x_wage_only[keep2]
        wage_only_fit = sm.WLS(y2, x2, weights=w2).fit(cov_type="cluster", cov_kwds={"groups": firm2})
        y2bar = np.average(y2, weights=w2)
        resid2 = y2 - x2 @ wage_only_fit.params
        tss2 = np.sum(w2 * (y2 - y2bar) ** 2)
        ssr2 = np.sum(w2 * resid2**2)
        fe_wage_rows = [
            {
                "model": "within_local_unit_wage_only",
                "term": name,
                "coef": round(float(wage_only_fit.params[i]), 4),
                "std_error": round(float(wage_only_fit.bse[i]), 4),
                "p_value": round(float(wage_only_fit.pvalues[i]), 4),
                "ci_low": round(float(wage_only_fit.conf_int()[i, 0]), 4),
                "ci_high": round(float(wage_only_fit.conf_int()[i, 1]), 4),
            }
            for i, name in enumerate(["log_hourly_earnings", "tenure_years", "tenure_sq"])
        ]
        results["models"]["within_local_unit_wage_only"] = {
            "formula": "weekly_hours ~ log_hourly_earnings + tenure + tenure^2 | firm FE",
            "n": int(len(y2)),
            "r2_within": round(float(1 - ssr2 / tss2), 4),
            "covariance": "cluster-robust by local unit",
            "coefficients": fe_wage_rows,
        }
        table_rows.extend(fe_wage_rows)
    except Exception as exc:
        results["within_firm_error"] = str(exc)

    results["headline_terms"] = {
        label: {
            row["term"]: {k: row[k] for k in ("coef", "std_error", "p_value")}
            for row in rows
            if row["term"]
            in {
                "female[T.True]",
                "log_hourly_earnings",
                "part_time[T.True]",
                "part_time",
            }
        }
        for label, rows in ((k, v["coefficients"]) for k, v in results["models"].items())
    }
    write_json("regressions.json", results)

    pl.DataFrame(table_rows).write_csv(RESULTS / "regression_table.csv")
    with_wage = next(
        row
        for row in results["models"]["with_wage"]["coefficients"]
        if row["term"] == "log_hourly_earnings"
    )
    within = next(
        row
        for row in results["models"]["within_local_unit"]["coefficients"]
        if row["term"] == "log_hourly_earnings"
    )
    print(
        f"regressions: N={len(df):,}; wage-hours coefficient {with_wage['coef']:.4f} (overall), "
        f"{within['coef']:.4f} (within local unit, part-time controlled)"
    )


if __name__ == "__main__":
    main()
