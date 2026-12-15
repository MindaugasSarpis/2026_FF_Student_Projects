"""RIF decompositions at p10 and p25, and robustness checks for the mean gap.

Writes ``results/rif_robustness.json``. The RIF (recentered influence function)
turns a quantile into a regression outcome. The decomposition is a linear
projection, so it describes associations, not causal effects.
"""
from __future__ import annotations

import numpy as np
import polars as pl
import statsmodels.api as sm

from common import HOURS, WEIGHT, load_analysis, write_json

WEEKS_PER_MONTH = 52.14 / 12
CATEGORICAL = ["age_group", "education", "firm_size", "occupation_major", "nace"]

GROUP_PREFIXES = {
    "part_time": ["part_time"],
    "tenure": ["tenure_years", "tenure_sq"],
    "age": ["age_group_"],
    "education": ["education_"],
    "firm_size": ["firm_size_"],
    "occupation": ["occupation_major_"],
    "industry": ["nace_"],
    "intercept": ["const"],
}


def weighted_quantile(values, weights, q: float) -> float:
    order = np.argsort(values)
    x = np.asarray(values, dtype=float)[order]
    w = np.asarray(weights, dtype=float)[order]
    cumulative = np.cumsum(w)
    return float(x[np.searchsorted(cumulative, q * cumulative[-1])])


def build_design(df: pl.DataFrame, part_time_col: str = "part_time") -> tuple[np.ndarray, list[str]]:
    design = df.select(CATEGORICAL).to_dummies(drop_first=True)
    extra = df.select([
        pl.col("tenure_years").cast(pl.Float64),
        (pl.col("tenure_years").cast(pl.Float64) ** 2).alias("tenure_sq"),
        pl.col(part_time_col).cast(pl.Int8).cast(pl.Float64).alias("part_time"),
    ])
    design = pl.concat([design, extra], how="horizontal")
    const = pl.DataFrame({"const": [1.0] * df.height})
    design = pl.concat([const, design], how="horizontal")
    return design.to_numpy().astype(float), design.columns


def group_terms(columns: list[str], values) -> dict:
    values = np.asarray(values, dtype=float)
    out = {}
    assigned = set()
    for group, prefixes in GROUP_PREFIXES.items():
        idx = [i for i, name in enumerate(columns) if any(name == p or name.startswith(p) for p in prefixes)]
        out[group] = float(values[idx].sum())
        assigned.update(idx)
    out["other"] = float(sum(value for i, value in enumerate(values) if i not in assigned))
    return out


def spacing_density(y, w, q: float, h: float = 0.05) -> float:
    lower = weighted_quantile(y, w, max(q - h, 0.001))
    upper = weighted_quantile(y, w, min(q + h, 0.999))
    spread = upper - lower
    if spread <= 0:
        spread = 1.0
    return (2 * h) / spread


def rif_values(y, w, q: float):
    qv = weighted_quantile(y, w, q)
    density = float(spacing_density(y, w, q))
    rif = qv + (q - (y <= qv).astype(float)) / density
    return rif, qv, density


def fit_group(X: np.ndarray, cols: list[str], y: np.ndarray, w: np.ndarray, female: np.ndarray, rif=None):
    Xf, Xm = X[female], X[~female]
    wf, wm = w[female], w[~female]
    if rif is None:
        yf, ym = y[female], y[~female]
        y_all = y
    else:
        yf, ym = rif[female], rif[~female]
        y_all = rif
    beta_f = np.asarray(sm.WLS(yf, Xf, weights=wf).fit().params, dtype=float)
    beta_m = np.asarray(sm.WLS(ym, Xm, weights=wm).fit().params, dtype=float)
    beta_pooled = np.asarray(sm.WLS(y_all, X, weights=w).fit().params, dtype=float)
    return {"columns": cols, "Xf": Xf, "Xm": Xm, "wf": wf, "wm": wm, "yf": yf, "ym": ym, "beta_f": beta_f, "beta_m": beta_m, "beta_pooled": beta_pooled}


def decompose(fit, reference: str):
    Xbar_f = np.average(fit["Xf"], axis=0, weights=fit["wf"])
    Xbar_m = np.average(fit["Xm"], axis=0, weights=fit["wm"])
    ybar_f = np.average(fit["yf"], weights=fit["wf"])
    ybar_m = np.average(fit["ym"], weights=fit["wm"])
    gap = float(ybar_m - ybar_f)
    beta_ref = fit["beta_pooled"] if reference == "pooled" else fit["beta_m"]
    explained = float((Xbar_m - Xbar_f) @ beta_ref)
    unexplained = float(gap - explained)
    terms = (Xbar_m - Xbar_f) * beta_ref
    grouped = group_terms(fit["columns"], terms)
    return {"raw_gap": gap, "explained": explained, "unexplained": unexplained, "explained_share": explained / gap if gap != 0 else None, "part_time_contribution": grouped["part_time"], "detailed_explained": grouped}


def main() -> None:
    df = load_analysis().with_columns((pl.col(HOURS) / WEEKS_PER_MONTH).alias("weekly_hours"))
    # Second part-time definition, used by the robustness check.
    df = df.with_columns((pl.col("full_time_hours_share") < 100).alias("part_time_alt"))

    female = df["female"].to_numpy()
    weights = df[WEIGHT].to_numpy().astype(float)
    y = df["weekly_hours"].to_numpy().astype(float)
    X, cols = build_design(df)

    rif_results = []
    # RIF: turn each quantile into a regression outcome, then decompose it.
    for q in [0.10, 0.25]:
        rif_f, qf, df_f = rif_values(y[female], weights[female], q)
        rif_m, qm, df_m = rif_values(y[~female], weights[~female], q)
        rif = np.empty_like(y)
        rif[female] = rif_f
        rif[~female] = rif_m
        fit = fit_group(X, cols, y, weights, female, rif=rif)
        result = decompose(fit, "pooled")
        actual_gap = float(qm - qf)
        rif_results.append({
            "quantile": q,
            "female_weekly_hours": round(qf, 2),
            "male_weekly_hours": round(qm, 2),
            "gap": round(actual_gap, 2),
            "rif_mean_gap": round(result["raw_gap"], 3),
            "explained": round(result["explained"], 3),
            "unexplained": round(result["unexplained"], 3),
            "explained_share_of_rif_mean": round(result["explained_share"], 3),
            "part_time_contribution": round(result["part_time_contribution"], 3),
            "female_density": round(df_f, 5),
            "male_density": round(df_m, 5),
            "note": "RIF mean gap can differ from the raw quantile gap at mass points; use with caution.",
        })

    robustness = []
    # The mean decomposition under four alternative specifications.
    for label, part_col, use_weights, reference in [
        ("Pooled reference, weighted", "part_time", True, "pooled"),
        ("Male reference, weighted", "part_time", True, "male"),
        ("Pooled reference, unweighted", "part_time", False, "pooled"),
        ("Alternative part-time, weighted", "part_time_alt", True, "pooled"),
    ]:
        X2, cols2 = build_design(df, part_col)
        w = weights if use_weights else np.ones_like(weights)
        fit = fit_group(X2, cols2, y, w, female)
        result = decompose(fit, reference)
        robustness.append({
            "specification": label,
            "raw_gap": round(result["raw_gap"], 2),
            "explained": round(result["explained"], 2),
            "unexplained": round(result["unexplained"], 2),
            "part_time_contribution": round(result["part_time_contribution"], 2),
        })

    write_json("rif_robustness.json", {
        "outcome": "weekly paid hours (B32 / 4.345)",
        "rif": {
            "note": "RIF decomposition with a pooled linear projection at each quantile. Density estimated with a spacing estimator. Associational, not causal.",
            "quantiles": rif_results,
        },
        "robustness": {
            "note": "Mean Oaxaca decomposition under different reference groups, weights and part-time definitions.",
            "rows": robustness,
        },
    })

    for row in rif_results:
        print(f"p{int(row['quantile']*100)}: gap {row['gap']:.2f}, explained {row['explained']:.2f}, part-time {row['part_time_contribution']:.2f}, unexplained {row['unexplained']:.2f}")
    for row in robustness:
        print(f"{row['specification']}: explained {row['explained']:.2f}, part-time {row['part_time_contribution']:.2f}, unexplained {row['unexplained']:.2f}")


if __name__ == "__main__":
    main()
