"""Extended evidence: mass points, lifecycle part-time, subgroup gaps and firm effects.

Writes results/extended.json and results/figures/part_time_by_age.png.
Everything here describes associations in one cross-section.
"""
from __future__ import annotations

import numpy as np
import polars as pl
import statsmodels.api as sm

from common import FIGURES, HOURS, WEIGHT, load_analysis, style, write_json

WEEKS_PER_MONTH = 52.14 / 12
AGE_ORDER = ["14-29", "30-39", "40-49", "50-59", "60+"]
EDUCATION_ORDER = ["G1", "G2", "G3", "G4"]
CATEGORICAL = ["age_group", "education", "firm_size", "occupation_major", "nace"]


def weighted_share(flag: np.ndarray, w: np.ndarray) -> float:
    return float((flag.astype(float) * w).sum() / w.sum())


def weighted_mean(values: np.ndarray, w: np.ndarray) -> float:
    return float((values * w).sum() / w.sum())


def design(df: pl.DataFrame) -> tuple[np.ndarray, list[str]]:
    dummies = df.select(CATEGORICAL).to_dummies(drop_first=True)
    extra = df.select(
        pl.col("tenure_years").cast(pl.Float64),
        (pl.col("tenure_years").cast(pl.Float64) ** 2).alias("tenure_sq"),
        pl.col("part_time").cast(pl.Int8).cast(pl.Float64),
    )
    frame = pl.concat([dummies, extra], how="horizontal")
    frame = pl.concat(
        [pl.DataFrame({"const": [1.0] * df.height}), frame], how="horizontal"
    )
    return frame.to_numpy().astype(float), frame.columns


def weighted_r2(y: np.ndarray, X: np.ndarray, w: np.ndarray, groups=None) -> float:
    ybar = weighted_mean(y, w)
    tss = float((w * (y - ybar) ** 2).sum())
    if groups is None:
        resid = np.asarray(sm.WLS(y, X, weights=w).fit().resid, dtype=float)
    else:
        frame = pl.DataFrame({"g": groups, "y": y, "w": w})
        for j in range(X.shape[1]):
            frame = frame.with_columns(pl.Series("x" + str(j), X[:, j]))
        cols = ["y"] + ["x" + str(j) for j in range(X.shape[1])]
        means = frame.group_by("g").agg(
            [((pl.col(c) * pl.col("w")).sum() / pl.col("w").sum()).alias(c) for c in cols]
        ).rename({c: c + "_m" for c in cols})
        joined = frame.join(means, on="g", how="left")
        yd = (joined["y"] - joined["y_m"]).to_numpy()
        Xd = np.column_stack(
            [
                (joined["x" + str(j)] - joined["x" + str(j) + "_m"]).to_numpy()
                for j in range(X.shape[1])
            ]
        )
        root_w = np.sqrt(w)
        beta = np.linalg.lstsq(Xd * root_w[:, None], yd * root_w, rcond=None)[0]
        resid = yd - Xd @ beta
    ssr = float((w * resid**2).sum())
    return float(1 - ssr / tss)


def main() -> None:
    style()
    import matplotlib.pyplot as plt

    df = load_analysis().with_columns(
        (pl.col(HOURS) / WEEKS_PER_MONTH).alias("weekly")
    )
    w = df[WEIGHT].to_numpy().astype(float)
    y = df["weekly"].to_numpy().astype(float)
    hours_month = df[HOURS].to_numpy().astype(float)
    female = df["female"].to_numpy()
    pt = df["part_time"].to_numpy()

    payload: dict = {"outcome": "weekly paid hours, B32 divided by 4.345"}

    # Where the hours mass sits: the standard schedule, short hours, long hours.
    payload["mass_points"] = {
        "share_exactly_183_monthly": round(weighted_share(hours_month == 183, w), 4),
        "share_below_183_monthly": round(weighted_share(hours_month < 183, w), 4),
        "share_above_183_monthly": round(weighted_share(hours_month > 183, w), 4),
        "share_above_200_monthly": round(weighted_share(hours_month > 200, w), 4),
        "share_above_45_weekly": round(weighted_share(y > 45, w), 4),
        "share_with_overtime_hours": round(
            weighted_share(df["overtime_hours"].to_numpy() > 0, w), 4
        ),
    }

    rows = []
    # Part-time incidence and mean hours across the life cycle, by sex.
    for sex_label, sex_mask in (("women", female), ("men", ~female)):
        for age in AGE_ORDER:
            mask = sex_mask & (df["age_group"] == age).to_numpy()
            if not mask.any():
                continue
            rows.append(
                {
                    "sex": sex_label,
                    "age_group": age,
                    "employees": int(mask.sum()),
                    "part_time_share": round(weighted_share(pt[mask], w[mask]), 4),
                    "weighted_mean_weekly_hours": round(
                        weighted_mean(y[mask], w[mask]), 2
                    ),
                }
            )
    payload["part_time_by_sex_age"] = rows

    def gaps(column: str, order: list[str]) -> list[dict]:
        out = []
        for value in order:
            mask = (df[column] == value).to_numpy()
            mf, mm = mask & female, mask & ~female
            wf_h = weighted_mean(y[mf], w[mf])
            wm_h = weighted_mean(y[mm], w[mm])
            out.append(
                {
                    "group": value,
                    "women_weekly_hours": round(wf_h, 2),
                    "men_weekly_hours": round(wm_h, 2),
                    "gap_weekly_hours": round(wm_h - wf_h, 2),
                    "women_part_time_share": round(weighted_share(pt[mf], w[mf]), 4),
                    "men_part_time_share": round(weighted_share(pt[mm], w[mm]), 4),
                }
            )
        return out

    payload["gap_by_age"] = gaps("age_group", AGE_ORDER)
    payload["gap_by_education"] = gaps("education", EDUCATION_ORDER)

    # How much of the variance local units add beyond worker composition.
    X, cols = design(df)
    firm = df["firm_id"].to_numpy()
    r2_composition = weighted_r2(y, X, w)
    r2_firm = weighted_r2(y, X, w, groups=firm)
    payload["firm_effects"] = {
        "r2_composition": round(r2_composition, 4),
        "r2_composition_plus_local_unit": round(r2_firm, 4),
        "increment": round(r2_firm - r2_composition, 4),
        "share_of_unexplained_variance_from_units": round(
            (r2_firm - r2_composition) / (1 - r2_composition), 4
        ),
        "local_units": int(df["firm_id"].n_unique()),
    }

    wmask, mmask = female, ~female
    # Counterfactual: give women the male part-time rate, keep their hours
    # within each contract type, and read the remaining gap.
    pt_w = weighted_share(pt[wmask], w[wmask])
    pt_m = weighted_share(pt[mmask], w[mmask])
    h_ft_w = weighted_mean(y[wmask & ~pt], w[wmask & ~pt])
    h_pt_w = weighted_mean(y[wmask & pt], w[wmask & pt])
    h_w = weighted_mean(y[wmask], w[wmask])
    h_m = weighted_mean(y[mmask], w[mmask])
    shift = (pt_m - pt_w) * (h_pt_w - h_ft_w)
    cf_gap = h_m - (h_w + shift)
    payload["part_time_counterfactual"] = {
        "women_part_time_share": round(pt_w, 4),
        "men_part_time_share": round(pt_m, 4),
        "women_full_time_weekly_hours": round(h_ft_w, 2),
        "women_part_time_weekly_hours": round(h_pt_w, 2),
        "women_weekly_hours": round(h_w, 2),
        "men_weekly_hours": round(h_m, 2),
        "raw_gap": round(h_m - h_w, 2),
        "hours_gained_if_male_part_time_rate": round(shift, 2),
        "counterfactual_gap": round(cf_gap, 2),
        "share_of_gap_closed": round((h_m - h_w - cf_gap) / (h_m - h_w), 4),
    }

    write_json("extended.json", payload)

    fig, ax = plt.subplots(figsize=(5.6, 2.6))
    for label, key, colour, marker in (
        ("Women", "women", "#333333", "o"),
        ("Men", "men", "#999999", "s"),
    ):
        pts = [r for r in rows if r["sex"] == key]
        ax.plot(
            [r["age_group"] for r in pts],
            [r["part_time_share"] * 100 for r in pts],
            color=colour,
            marker=marker,
            markersize=4,
            linewidth=1.2,
            label=label,
        )
    ax.set_ylabel("Part-time share (%)")
    ax.set_xlabel("Age group")
    ax.legend(frameon=False, fontsize=8, loc="upper left", ncols=2)
    fig.tight_layout()
    fig.savefig(FIGURES / "part_time_by_age.png")
    plt.close(fig)

    print(
        "extended: firm effects add "
        + str(round(payload["firm_effects"]["increment"], 3))
        + " R2; part-time equalisation closes "
        + str(round(payload["part_time_counterfactual"]["share_of_gap_closed"], 2))
        + " of the gap"
    )


if __name__ == "__main__":
    main()
