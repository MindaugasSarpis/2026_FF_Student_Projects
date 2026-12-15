"""Describe hours heterogeneity across workers, contracts, firms and wages.

Writes ``results/descriptives.json`` and four monochrome figures under
``results/figures/``.
"""
from __future__ import annotations

import numpy as np
import polars as pl

from common import (
    AGE_ORDER,
    EDUCATION_ORDER,
    FIGURES,
    FIRM_SIZE_ORDER,
    HOURS,
    WEIGHT,
    load_analysis,
    style,
    weighted_mean,
    write_json,
)

DARK = "#333333"
MID = "#777777"
LIGHT = "#bbbbbb"


def summarize(df: pl.DataFrame, group: str, order: list[str] | None = None) -> list[dict]:
    rows = (
        df.group_by(group)
        .agg(
            pl.len().alias("n"),
            ((pl.col(HOURS) * pl.col(WEIGHT)).sum() / pl.col(WEIGHT).sum()).alias(
                "weighted_mean_hours"
            ),
            pl.col(HOURS).mean().alias("mean_hours"),
            pl.col(HOURS).median().alias("median_hours"),
            pl.col(HOURS).std().alias("sd_hours"),
            pl.col("part_time").mean().alias("part_time_share"),
            (
                (pl.col("part_time").cast(pl.Float64) * pl.col(WEIGHT)).sum()
                / pl.col(WEIGHT).sum()
            ).alias("weighted_part_time_share"),
        )
        .sort(group)
        .to_dicts()
    )
    if order is not None:
        rows = sorted(rows, key=lambda row: order.index(row[group]))
    return rows


def main() -> None:
    style()
    import matplotlib.pyplot as plt

    FIGURES.mkdir(parents=True, exist_ok=True)
    df = load_analysis()
    hours = df[HOURS].to_numpy().astype(float)
    overall = weighted_mean(df[HOURS], df[WEIGHT])

    # Mean hours and part-time share for each grouping variable.
    groups = {
        "sex": summarize(df, "sex"),
        "age_group": summarize(df, "age_group", AGE_ORDER),
        "education": summarize(df, "education", EDUCATION_ORDER),
        "firm_size": summarize(df, "firm_size", FIRM_SIZE_ORDER),
        "contract_time": summarize(df, "contract_time"),
    }

    firm = df.group_by("firm_id").agg(
        pl.col(HOURS).mean().alias("firm_mean_hours"),
        pl.col(HOURS).std().alias("firm_sd_hours"),
        pl.len().alias("employees"),
    )
    # Firm means describe how much workplaces differ from each other.
    firm_means = firm["firm_mean_hours"].to_numpy().astype(float)

    deciles = (
        # Hours by decile of hourly earnings, to compare the two margins.
        df.with_columns(
            pl.Series(
                "wage_decile",
                np.clip(
                    np.digitize(
                        df["hourly_earnings"].to_numpy(),
                        np.quantile(
                            df["hourly_earnings"].to_numpy(),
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
            ((pl.col(HOURS) * pl.col(WEIGHT)).sum() / pl.col(WEIGHT).sum()).alias(
                "weighted_mean_hours"
            ),
            pl.col("hourly_earnings").median().alias("median_hourly_earnings"),
            pl.col("part_time").mean().alias("part_time_share"),
        )
        .sort("wage_decile")
        .to_dicts()
    )

    payload = {
        "sample": {
            "employees": df.height,
            "local_units": int(df["firm_id"].n_unique()),
            "weighted_mean_hours": round(overall, 3),
            "share_part_time": round(float(df["part_time"].mean()), 4),
            "weighted_share_part_time": round(
                float(
                    df.filter(pl.col("part_time"))[WEIGHT].sum()
                    / df[WEIGHT].sum()
                ),
                4,
            ),
            "share_at_183_hours": round(float((df[HOURS] == 183).mean()), 4),
            "weighted_share_at_183_hours": round(
                float(
                    df.filter(pl.col(HOURS) == 183)[WEIGHT].sum()
                    / df[WEIGHT].sum()
                ),
                4,
            ),
        },
        "by_group": groups,
        "firm_level": {
            "n_units": int(firm.height),
            "mean_of_unit_means": round(float(firm_means.mean()), 2),
            "sd_of_unit_means": round(float(firm_means.std(ddof=1)), 2),
            "p10": round(float(np.percentile(firm_means, 10)), 2),
            "p25": round(float(np.percentile(firm_means, 25)), 2),
            "p50": round(float(np.percentile(firm_means, 50)), 2),
            "p75": round(float(np.percentile(firm_means, 75)), 2),
            "p90": round(float(np.percentile(firm_means, 90)), 2),
            "units_below_120_hours": int((firm_means < 120).sum()),
            "units_above_200_hours": int((firm_means > 200).sum()),
            "median_within_unit_sd": round(
                float(firm["firm_sd_hours"].drop_nulls().median()), 2
            ),
        },
        "by_wage_decile": deciles,
    }
    write_json("descriptives.json", payload)

    # Each figure is saved under results/figures and never edited by hand.
    # Figure 1: distribution of paid hours, overall and by contract.
    fig, axes = plt.subplots(1, 2, figsize=(7.4, 2.9))
    bins = np.arange(0, 311, 10)
    axes[0].hist(hours, bins=bins, color=MID, edgecolor="white", linewidth=0.4)
    axes[0].axvline(overall, color=DARK, linestyle="--", linewidth=1, label="Mean")
    axes[0].set_title("All employees")
    axes[0].set_xlabel("Paid hours, October")
    axes[0].set_ylabel("Employees")
    axes[0].legend(frameon=False)
    for label, code, color in [
        ("Full-time", "FT", DARK),
        ("Part-time", "PT", LIGHT),
    ]:
        subset = df.filter(pl.col("contract_time") == code)[HOURS].to_numpy()
        axes[1].hist(
            subset,
            bins=bins,
            histtype="step",
            color=color,
            linewidth=1.2,
            label=label,
        )
    axes[1].set_title("By contractual working time")
    axes[1].set_xlabel("Paid hours, October")
    axes[1].legend(frameon=False)
    fig.tight_layout()
    fig.savefig(FIGURES / "hours_distribution.png")
    plt.close(fig)

    # Figure 2: distribution of local-unit mean hours.
    fig, ax = plt.subplots(figsize=(4.4, 2.9))
    ax.hist(firm_means, bins=36, color=MID, edgecolor="white", linewidth=0.4)
    for value, label in [
        (np.percentile(firm_means, 10), "p10"),
        (np.percentile(firm_means, 90), "p90"),
    ]:
        ax.axvline(value, color=DARK, linestyle="--", linewidth=1)
        right = value > np.median(firm_means)
        ax.annotate(
            f"{label}: {value:.0f}",
            xy=(value, ax.get_ylim()[1] * 0.9),
            xytext=(-3 if right else 3, 0),
            textcoords="offset points",
            ha="right" if right else "left",
            fontsize=8,
            color=DARK,
        )
    ax.set_xlabel("Mean paid hours in local unit, October")
    ax.set_ylabel("Local units")
    ax.set_title("Firm-level hours differ widely")
    fig.tight_layout()
    fig.savefig(FIGURES / "firm_hours_distribution.png")
    plt.close(fig)

    # Figure 3: weighted mean hours by four groupings.
    fig, axes = plt.subplots(2, 2, figsize=(7.4, 5.2))
    label_maps = {
        "sex": {"F": "Female", "M": "Male"},
        "firm_size": {"1_49": "1-49", "50_249": "50-249", "GT_250": "250+"},
    }
    specs = [
        ("Sex", groups["sex"], "sex"),
        ("Age group", groups["age_group"], "age_group"),
        ("Education (ISCED)", groups["education"], "education"),
        ("Enterprise size", groups["firm_size"], "firm_size"),
    ]
    for ax, (title, rows, key) in zip(axes.flat, specs):
        names = [label_maps.get(key, {}).get(row[key], row[key]) for row in rows]
        values = [row["weighted_mean_hours"] for row in rows]
        ax.barh(names, values, color=MID, height=0.6)
        ax.axvline(overall, color=DARK, linestyle="--", linewidth=1)
        for i, value in enumerate(values):
            ax.annotate(
                f"{value:.0f}",
                xy=(value, i),
                xytext=(3, 0),
                textcoords="offset points",
                ha="left",
                va="center",
                fontsize=8,
                color=DARK,
            )
        ax.set_title(title)
        ax.set_xlabel("Weighted mean paid hours")
        ax.set_xlim(0, max(values) * 1.18)
    fig.tight_layout()
    fig.savefig(FIGURES / "hours_by_group.png")
    plt.close(fig)

    # Figure 4: hours across the wage distribution.
    fig, ax = plt.subplots(figsize=(4.4, 2.9))
    x = [row["wage_decile"] for row in deciles]
    y = [row["weighted_mean_hours"] for row in deciles]
    ax.plot(x, y, marker="o", color=DARK, linewidth=1.2, markersize=4)
    ax.axhline(
        overall, color=MID, linestyle="--", linewidth=1, label="Overall mean"
    )
    ax.set_xticks(x)
    ax.set_xlabel("Hourly wage decile")
    ax.set_ylabel("Weighted mean paid hours")
    ax.set_title("Hours barely move with wages")
    ax.legend(frameon=False, loc="lower right")
    fig.tight_layout()
    fig.savefig(FIGURES / "hours_by_wage_decile.png")
    plt.close(fig)

    print(
        f"descriptives: weighted mean hours {overall:.1f}; "
        f"part-time share {payload['sample']['weighted_share_part_time']:.1%} weighted; "
        f"unit-mean hours p10-p90 "
        f"{payload['firm_level']['p10']:.0f}-{payload['firm_level']['p90']:.0f}"
    )


if __name__ == "__main__":
    main()
