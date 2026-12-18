
"""
Statistical visualisations for the correlation analysis.

Generates figures 08-11 in PNG and PDF formats
using the validated analytical dataset and
previously calculated statistical results.
"""

# ============================================================
# 1. Import libraries
# ============================================================

import json
from pathlib import Path

import numpy as np
import pandas as pd

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt


# ============================================================
# 2. Load configuration
# ============================================================

ROOT = Path(__file__).resolve().parents[1]

with open(ROOT / "config.json", encoding="utf-8") as file:
    config = json.load(file)

YEAR = config["analysis_year"]

PROCESSED = ROOT / config["processed_data_directory"]
RESULTS = ROOT / config["results_directory"]
FIGURES = ROOT / config["figures_directory"]

FIGURES.mkdir(parents=True, exist_ok=True)

OUTCOME = config["outcome"]
PRIMARY = config["primary_exposure"]

EXPOSURES = [
    PRIMARY,
    *config["secondary_exposures"]
]

VARIABLES = [
    OUTCOME,
    *EXPOSURES
]

STATISTICS = config["statistical_analysis"]

METHODS = [
    STATISTICS["primary_method"],
    STATISTICS["complementary_method"]
]

CONFIDENCE = STATISTICS["confidence_level"]


# ============================================================
# 3. Load analytical and statistical results
# ============================================================

df = pd.read_csv(
    PROCESSED / "analysis_dataset.csv"
)

main_results = pd.read_csv(
    RESULTS / "correlation_results.csv"
)

sensitivity_results = pd.read_csv(
    RESULTS / "sensitivity_results.csv"
)

loo_results = pd.read_csv(
    RESULTS / "leave_one_out_results.csv"
)

N = len(df)

assert df["year"].eq(YEAR).all()
assert df["geo"].is_unique
assert df[VARIABLES].notna().all().all()

assert main_results["year"].eq(YEAR).all()
assert sensitivity_results["year"].eq(YEAR).all()
assert loo_results["year"].eq(YEAR).all()

assert main_results["n"].eq(N).all()
assert loo_results["n"].eq(N - 1).all()

assert len(main_results) == (
    len(EXPOSURES) * len(METHODS)
)


# ============================================================
# 4. Figure labels and styling
# ============================================================

LABELS = {
    "chlamydia_rate": "Chlamydia notification rate",
    "health_pct_gdp": "Healthcare expenditure (% GDP)",
    "health_eur_capita": "Healthcare expenditure per capita",
    "gdp_eur_capita": "GDP per capita"
}

SHORT_LABELS = {
    "chlamydia_rate": "Chlamydia\nnotification rate",
    "health_pct_gdp": "Healthcare\n(% GDP)",
    "health_eur_capita": "Healthcare\nper capita",
    "gdp_eur_capita": "GDP\nper capita"
}

METHOD_COLOURS = {
    "spearman": "#2878B5",
    "pearson": "#E18B38"
}

METHOD_MARKERS = {
    "spearman": "o",
    "pearson": "s"
}

SCENARIOS = [
    "main",
    "exclude_outcome_outliers",
    "exclude_gdp_outliers",
    "exclude_all_outliers"
]

SCENARIO_LABELS = {
    "main": "All countries",
    "exclude_outcome_outliers": "Exclude DK and IS",
    "exclude_gdp_outliers": "Exclude GDP outliers",
    "exclude_all_outliers": "Exclude all five outliers"
}

SOURCE = (
    "Sources: ECDC Annual Epidemiological Report 2024, "
    "Table 1; Eurostat tps00207 and nama_10_pc."
)

SUBTITLE = (
    f"EU/EEA complete-case dataset | "
    f"{YEAR} | Main analysis n = {N} countries"
)

plt.rcParams.update({
    "font.size": 10,
    "axes.titlesize": 12,
    "axes.labelsize": 10,
    "figure.titlesize": 15,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "savefig.dpi": 300
})

generated_files = []


# ============================================================
# 5. Reproducible figure export function
# ============================================================

def save_figure(
    fig,
    filename,
    title,
    note=None
):

    fig.suptitle(
        title,
        fontweight="bold",
        y=0.98
    )

    fig.text(
        0.5,
        0.935,
        SUBTITLE,
        ha="center",
        fontsize=9
    )

    if note:

        fig.text(
            0.02,
            0.043,
            note,
            fontsize=8,
            ha="left",
            wrap=True
        )

    fig.text(
        0.02,
        0.015,
        SOURCE,
        fontsize=8,
        ha="left",
        wrap=True
    )

    fig.tight_layout(
        rect=[0, 0.085, 1, 0.89]
    )

    for extension in ["png", "pdf"]:

        path = FIGURES / f"{filename}.{extension}"

        metadata = (
            {
                "CreationDate": None,
                "ModDate": None
            }
            if extension == "pdf"
            else None
        )

        fig.savefig(
            path,
            dpi=300,
            bbox_inches="tight",
            facecolor="white",
            metadata=metadata
        )

        generated_files.append(path)

        print("Generated:", path.name)

    plt.close(fig)


# ============================================================
# 6. Figure 08: Correlation forest plot
# ============================================================

def create_forest_plot():

    fig, ax = plt.subplots(
        figsize=(12, 7)
    )

    positions = []
    labels = []

    for i, exposure in enumerate(EXPOSURES):

        for j, method in enumerate(METHODS):

            row = main_results.loc[
                (main_results["exposure"] == exposure)
                & (main_results["method"] == method)
            ].iloc[0]

            position = i * 3 + j

            coefficient = row["coefficient"]

            lower = row["ci_lower"]
            upper = row["ci_upper"]

            colour = METHOD_COLOURS[method]

            ax.hlines(
                position,
                lower,
                upper,
                color=colour,
                linewidth=2
            )

            ax.vlines(
                [lower, upper],
                position - 0.09,
                position + 0.09,
                color=colour,
                linewidth=1.5
            )

            ax.scatter(
                coefficient,
                position,
                color=colour,
                marker=METHOD_MARKERS[method],
                s=65,
                zorder=3
            )

            ax.text(
                1.04,
                position,
                f"{coefficient:.3f} "
                f"[{lower:.3f}, {upper:.3f}]",
                va="center",
                fontsize=9,
                transform=ax.get_yaxis_transform(),
                clip_on=False
            )

            positions.append(position)

            labels.append(
                f"{LABELS[exposure]} — "
                f"{method.capitalize()}"
            )

    ax.axvline(
        0,
        color="#555555",
        linestyle="--",
        linewidth=1
    )

    ax.set_yticks(positions)
    ax.set_yticklabels(labels)

    ax.invert_yaxis()

    ax.set_xlim(-1, 1)

    ax.set_xlabel(
        "Correlation coefficient"
    )

    ax.grid(
        axis="x",
        alpha=0.2
    )

    save_figure(
        fig,
        "08_correlation_forest_plot",
        "Correlation estimates and confidence intervals",
        note=(
            f"Horizontal lines represent "
            f"{CONFIDENCE:.0%} paired percentile bootstrap "
            "confidence intervals. All estimates use 23 "
            "countries when the analysis year is 2023."
        )
    )


# ============================================================
# 7. Figure 09: Sensitivity analysis comparison
# ============================================================

def create_sensitivity_plot():

    combined = pd.concat(
        [
            main_results,
            sensitivity_results
        ],
        ignore_index=True
    )

    fig, axes = plt.subplots(
        1,
        3,
        figsize=(16, 7),
        sharey=True
    )

    positions = np.arange(
        len(SCENARIOS)
    )

    offsets = np.linspace(
        -0.12,
        0.12,
        len(METHODS)
    )

    for ax, exposure in zip(
        axes,
        EXPOSURES
    ):

        for offset, method in zip(
            offsets,
            METHODS
        ):

            for position, scenario in enumerate(
                SCENARIOS
            ):

                row = combined.loc[
                    (combined["exposure"] == exposure)
                    & (combined["method"] == method)
                    & (combined["scenario"] == scenario)
                ].iloc[0]

                y = position + offset

                colour = METHOD_COLOURS[method]

                ax.hlines(
                    y,
                    row["ci_lower"],
                    row["ci_upper"],
                    color=colour,
                    linewidth=1.6
                )

                ax.scatter(
                    row["coefficient"],
                    y,
                    color=colour,
                    marker=METHOD_MARKERS[method],
                    s=45,
                    label=(
                        method.capitalize()
                        if position == 0
                        else None
                    ),
                    zorder=3
                )

        ax.axvline(
            0,
            color="#555555",
            linestyle="--",
            linewidth=1
        )

        ax.set_xlim(-1, 1)

        ax.set_title(
            LABELS[exposure]
        )

        ax.set_xlabel(
            "Correlation coefficient"
        )

        ax.grid(
            axis="x",
            alpha=0.2
        )

    scenario_labels = []

    for scenario in SCENARIOS:

        sample_size = combined.loc[
            combined["scenario"] == scenario,
            "n"
        ].iloc[0]

        scenario_labels.append(
            f"{SCENARIO_LABELS[scenario]}\n"
            f"(n = {sample_size})"
        )

    axes[0].set_yticks(positions)
    axes[0].set_yticklabels(scenario_labels)

    axes[0].invert_yaxis()

    axes[-1].legend(
        loc="lower left",
        fontsize=8
    )

    save_figure(
        fig,
        "09_sensitivity_analysis",
        "Sensitivity of correlations to country exclusions",
        note=(
            f"Lines represent {CONFIDENCE:.0%} bootstrap "
            "confidence intervals. Outlier exclusions are "
            "supplementary and do not replace the main analysis."
        )
    )


# ============================================================
# 8. Figure 10: Leave-one-out influence plot
# ============================================================

def create_influence_plot():

    fig, axes = plt.subplots(
        1,
        2,
        figsize=(13, 10),
        sharey=True,
        sharex=True
    )

    primary_results = loo_results.loc[
        loo_results["exposure"] == PRIMARY
    ].copy()

    primary_method = METHODS[0]

    country_order = primary_results.loc[
        primary_results["method"] == primary_method
    ].sort_values(
        "change_from_main"
    )["excluded_geo"].tolist()

    for ax, method in zip(
        axes,
        METHODS
    ):

        subset = primary_results.loc[
            primary_results["method"] == method
        ].set_index(
            "excluded_geo"
        ).loc[
            country_order
        ].reset_index()

        colours = [
            "#E18B38" if geo == "LT"
            else "#2878B5"
            for geo in subset["excluded_geo"]
        ]

        bars = ax.barh(
            subset["excluded_country"],
            subset["change_from_main"],
            color=colours
        )

        for bar, geo in zip(
            bars,
            subset["excluded_geo"]
        ):

            if geo == "LT":

                bar.set_hatch("///")
                bar.set_edgecolor("black")

        ax.axvline(
            0,
            color="#555555",
            linewidth=1
        )

        ax.set_title(
            method.capitalize()
        )

        ax.set_xlabel(
            "Change from main correlation"
        )

        ax.grid(
            axis="x",
            alpha=0.2
        )

        ax.set_axisbelow(True)

    limit = (
        primary_results["absolute_change"].max()
        * 1.15
    )

    axes[0].set_xlim(
        -limit,
        limit
    )

    save_figure(
        fig,
        "10_leave_one_out_influence",
        "Influence of individual countries on the primary association",
        note=(
            "Positive values indicate an increase after "
            "country exclusion; negative values indicate "
            "a decrease. Lithuania is highlighted."
        )
    )


# ============================================================
# 9. Figure 11: Correlation matrices
# ============================================================

def create_correlation_matrices():

    fig, axes = plt.subplots(
        1,
        2,
        figsize=(14, 7)
    )

    labels = [
        SHORT_LABELS[variable]
        for variable in VARIABLES
    ]

    for ax, method in zip(
        axes,
        METHODS
    ):

        matrix = df[VARIABLES].corr(
            method=method
        )

        assert np.allclose(
            matrix.to_numpy(),
            matrix.to_numpy().T
        )

        assert np.allclose(
            np.diag(matrix),
            1
        )

        image = ax.imshow(
            matrix,
            cmap="RdBu_r",
            vmin=-1,
            vmax=1
        )

        for i in range(len(VARIABLES)):

            for j in range(len(VARIABLES)):

                value = matrix.iloc[i, j]

                ax.text(
                    j,
                    i,
                    f"{value:.2f}",
                    ha="center",
                    va="center",
                    color=(
                        "white"
                        if abs(value) > 0.65
                        else "black"
                    ),
                    fontweight="normal"
                )

        ax.set_xticks(
            range(len(VARIABLES))
        )

        ax.set_yticks(
            range(len(VARIABLES))
        )

        ax.set_xticklabels(
            labels,
            fontsize=8
        )

        ax.set_yticklabels(
            labels,
            fontsize=8
        )

        ax.set_title(
            f"{method.capitalize()} correlation"
        )

        fig.colorbar(
            image,
            ax=ax,
            fraction=0.046,
            pad=0.04
        )

        matrix.to_csv(
            RESULTS / f"{method}_correlation_matrix.csv"
        )

    save_figure(
        fig,
        "11_correlation_matrices",
        "Correlation structure of the analytical variables",
        note=(
            "Matrices show unadjusted bivariate correlations. "
            "Associations between economic indicators do not "
            "establish independent effects."
        )
    )


# ============================================================
# 10. Execute and validate figure generation
# ============================================================

def main():

    create_forest_plot()

    create_sensitivity_plot()

    create_influence_plot()

    create_correlation_matrices()

    assert len(generated_files) == 8

    for path in generated_files:

        assert path.is_file()

        assert path.stat().st_size > 0

    print()

    print("=" * 60)

    print("STATISTICAL VISUALISATION SUMMARY")

    print("=" * 60)

    print("Analysis year:", YEAR)

    print("Countries included:", N)

    print("Figure designs generated:", 4)

    print("Figure files generated:", len(generated_files))

    print("Correlation matrix CSV files generated:", 2)

    print("Output directory:", FIGURES)

    print("Statistical visualisation completed successfully.")


if __name__ == "__main__":

    main()
