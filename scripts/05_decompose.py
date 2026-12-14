"""Decompose the gender gap in weekly paid hours.

Uses a weighted Oaxaca-Blinder decomposition with a pooled reference model and
reports the gap at five quantiles. Writes ``results/decomposition.json`` and two
figures under ``results/figures/``.
"""
from __future__ import annotations

import numpy as np
import polars as pl
import statsmodels.api as sm

from common import (
    FIGURES,
    HOURS,
    WEIGHT,
    load_analysis,
    style,
    write_json,
)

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


def group_terms(columns: list[str], values) -> dict:
    values = np.asarray(values, dtype=float)
    out = {}
    assigned = set()
    for group, prefixes in GROUP_PREFIXES.items():
        idx = [
            i
            for i, name in enumerate(columns)
            if any(name == p or name.startswith(p) for p in prefixes)
        ]
        out[group] = float(values[idx].sum())
        assigned.update(idx)
    out["other"] = float(sum(value for i, value in enumerate(values) if i not in assigned))
    return out


def build_design(df: pl.DataFrame) -> tuple[np.ndarray, list[str]]:
    design = df.select(CATEGORICAL).to_dummies(drop_first=True)
    extra = df.select([
        pl.col("tenure_years").cast(pl.Float64),
        (pl.col("tenure_years").cast(pl.Float64) ** 2).alias("tenure_sq"),
        pl.col("part_time").cast(pl.Int8).cast(pl.Float64).alias("part_time"),
    ])
    design = pl.concat([design, extra], how="horizontal")
    # add constant
    const = pl.DataFrame({"const": [1.0] * df.height})
    design = pl.concat([const, design], how="horizontal")
    cols = design.columns
    return design.to_numpy().astype(float), cols


def main() -> None:
    style()
    import matplotlib.pyplot as plt

    df = load_analysis().with_columns((pl.col(HOURS) / WEEKS_PER_MONTH).alias("weekly_hours"))
    # Split the sample by sex and keep the weights alongside.
    female = df["female"].to_numpy()
    weights = df[WEIGHT].to_numpy().astype(float)
    y = df["weekly_hours"].to_numpy().astype(float)
    X, columns = build_design(df)

    wf, wm = weights[female], weights[~female]
    yf, ym = y[female], y[~female]
    Xf, Xm = X[female], X[~female]

    Xbar_f = np.average(Xf, axis=0, weights=wf)
    Xbar_m = np.average(Xm, axis=0, weights=wm)
    ybar_f = np.average(yf, weights=wf)
    ybar_m = np.average(ym, weights=wm)

    # Oaxaca-Blinder: the gap is the difference in means; the explained part
    # prices the characteristic differences at the pooled coefficients.
    beta_f = np.asarray(sm.WLS(yf, Xf, weights=wf).fit().params, dtype=float)
    beta_m = np.asarray(sm.WLS(ym, Xm, weights=wm).fit().params, dtype=float)
    beta_pooled = np.asarray(sm.WLS(y, X, weights=weights).fit().params, dtype=float)

    gap = float(ybar_m - ybar_f)
    explained = float((Xbar_m - Xbar_f) @ beta_pooled)
    unexplained = float(gap - explained)
    explained_terms = group_terms(columns, (Xbar_m - Xbar_f) * beta_pooled)
    unexplained_terms = group_terms(
        columns,
        Xbar_m * (beta_m - beta_pooled) + Xbar_f * (beta_pooled - beta_f),
    )

    quantiles = []
    # The same gap at five quantiles, to see whether the mean hides a tail.
    for q in [0.10, 0.25, 0.50, 0.75, 0.90]:
        qf = weighted_quantile(y[female], wf, q)
        qm = weighted_quantile(y[~female], wm, q)
        quantiles.append(
            {
                "quantile": q,
                "female_weekly_hours": round(qf, 2),
                "male_weekly_hours": round(qm, 2),
                "gap_weekly_hours": round(qm - qf, 2),
            }
        )

    payload = {
        "outcome": "Weekly paid hours, B32 divided by 4.345",
        "sample": {
            "employees": int(df.height),
            "women": int(female.sum()),
            "men": int((~female).sum()),
            "weighted": True,
        },
        "raw_gap": {
            "women_weekly_hours": round(float(ybar_f), 2),
            "men_weekly_hours": round(float(ybar_m), 2),
            "gap_weekly_hours": round(gap, 2),
            "gap_monthly_hours": round(gap * WEEKS_PER_MONTH, 2),
        },
        "oaxaca": {
            "reference": "pooled weighted least squares",
            "explained_weekly_hours": round(explained, 3),
            "unexplained_weekly_hours": round(unexplained, 3),
            "explained_share": round(explained / gap, 3),
            "detailed_explained": {key: round(value, 3) for key, value in explained_terms.items()},
            "detailed_unexplained": {key: round(value, 3) for key, value in unexplained_terms.items()},
            "check_explained_plus_unexplained": round(explained + unexplained, 6),
            "check_gap": round(gap, 6),
        },
        "quantiles": quantiles,
        "note": (
            "Associational decomposition. The cross-section has no exogenous "
            "variation in hours, part-time work or wages."
        ),
    }
    write_json("decomposition.json", payload)

    fig, ax = plt.subplots(figsize=(4.6, 2.9))
    labels = [f"p{int(row['quantile'] * 100)}" for row in quantiles]
    gaps = [row["gap_weekly_hours"] for row in quantiles]
    colors = ["#555555" if value >= 0 else "#999999" for value in gaps]
    ax.bar(labels, gaps, color=colors, width=0.6)
    ax.axhline(0, color="#333333", linewidth=1)
    for i, value in enumerate(gaps):
        ax.annotate(
            f"{value:+.2f}",
            xy=(i, value),
            xytext=(0, 3 if value >= 0 else -11),
            textcoords="offset points",
            ha="center",
            fontsize=8,
            color="#333333",
        )
    ax.set_ylim(-max(gaps) * 0.06, max(gaps) * 1.18)
    ax.set_ylabel("Male minus female hours")
    ax.set_xlabel("Quantile of weekly paid hours")
    ax.set_title("The gender gap is at the bottom of the distribution")
    fig.tight_layout()
    fig.savefig(FIGURES / "gender_gap_quantiles.png")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(5.0, 3.0))
    items = [
        (key.replace("_", " ").capitalize(), value)
        for key, value in explained_terms.items()
        if key != "intercept"
    ]
    items.sort(key=lambda item: item[1])
    names = [item[0] for item in items]
    values = [item[1] for item in items]
    ax.barh(names, values, color="#777777", height=0.6)
    ax.axvline(0, color="#333333", linewidth=1)
    for i, value in enumerate(values):
        ax.annotate(
            f"{value:+.2f}",
            xy=(value, i),
            xytext=(3 if value >= 0 else -3, 0),
            textcoords="offset points",
            va="center",
            ha="left" if value >= 0 else "right",
            fontsize=8,
            color="#333333",
        )
    span = max(abs(min(values)), abs(max(values)))
    ax.set_xlim(-span - 0.35, span + 0.45)
    ax.set_xlabel("Contribution to the weekly hours gap")
    ax.set_title("Part-time work explains most of the mean gap")
    fig.tight_layout()
    fig.savefig(FIGURES / "oaxaca_contributions.png")
    plt.close(fig)

    print(
        f"decomposition: gap {gap:.2f} weekly hours; "
        f"explained {explained:.2f} ({explained / gap:.0%}), "
        f"unexplained {unexplained:.2f}"
    )


if __name__ == "__main__":
    main()
