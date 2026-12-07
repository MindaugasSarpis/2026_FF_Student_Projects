
"""
Supplementary analytical year comparison.

The existing cleaning pipeline is executed inside an
isolated temporary project directory.

The original 2023 configuration and analytical outputs
are preserved.

Full and matched-country samples are compared using
the existing correlation and bootstrap functions.
"""

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from correlation_analysis import analyse_dataset


# ============================================================
# 1. Load configuration
# ============================================================

ROOT = Path(__file__).resolve().parents[1]

CONFIG_PATH = ROOT / "config.json"

with open(CONFIG_PATH, encoding="utf-8") as file:
    CONFIG = json.load(file)

PRIMARY_YEAR = CONFIG["analysis_year"]

SUPPLEMENTARY_YEAR = CONFIG[
    "sensitivity_analysis"
]["supplementary_year"]

RAW = ROOT / CONFIG["raw_data_directory"]

REFERENCE = ROOT / CONFIG[
    "reference_data_directory"
]

PROCESSED = ROOT / CONFIG[
    "processed_data_directory"
]

RESULTS = ROOT / CONFIG["results_directory"]

FIGURES = ROOT / CONFIG["figures_directory"]

OUTCOME = CONFIG["outcome"]

EXPOSURES = [
    CONFIG["primary_exposure"],
    *CONFIG["secondary_exposures"]
]

STATISTICS = CONFIG["statistical_analysis"]

METHODS = [
    STATISTICS["primary_method"],
    STATISTICS["complementary_method"]
]

LABELS = {
    "health_pct_gdp": "Healthcare expenditure (% GDP)",
    "health_eur_capita": "Healthcare expenditure per capita",
    "gdp_eur_capita": "GDP per capita"
}


# ============================================================
# 2. Protect original analytical outputs
# ============================================================

def calculate_sha256(path):

    return hashlib.sha256(
        path.read_bytes()
    ).hexdigest()


def snapshot_primary_outputs():

    paths = [
        CONFIG_PATH,
        *PROCESSED.glob("*.csv"),
        *RESULTS.glob("*.csv"),
        *RESULTS.glob("*.txt"),
        *FIGURES.glob("*.png"),
        *FIGURES.glob("*.pdf")
    ]

    # Supplementary outputs may already exist when
    # the script is executed repeatedly.

    supplementary_names = {
        f"analysis_dataset_{SUPPLEMENTARY_YEAR}.csv",
        f"merged_all_countries_{SUPPLEMENTARY_YEAR}.csv",
        f"excluded_countries_{SUPPLEMENTARY_YEAR}.csv",
        "supplementary_year_results.csv",
        "supplementary_year_summary.txt",
        "supplementary_country_membership.csv",
        "12_year_comparison.png",
        "12_year_comparison.pdf"
    }

    return {
        path: calculate_sha256(path)
        for path in paths
        if path.is_file()
        and path.name not in supplementary_names
    }


def verify_primary_outputs(snapshot):

    for path, expected_hash in snapshot.items():

        if not path.is_file():

            raise RuntimeError(
                f"Original file missing: {path}"
            )

        if calculate_sha256(path) != expected_hash:

            raise RuntimeError(
                f"Original file modified: {path}"
            )


# ============================================================
# 3. Generate isolated supplementary dataset
# ============================================================

def prepare_supplementary_dataset():

    with tempfile.TemporaryDirectory(
        prefix="cern_supplementary_"
    ) as directory:

        temporary_root = Path(directory)

        temporary_config = CONFIG.copy()

        temporary_config["analysis_year"] = (
            SUPPLEMENTARY_YEAR
        )

        # Explicit relative paths keep all temporary
        # cleaning outputs inside the isolated directory.

        temporary_config["raw_data_directory"] = "data/raw"

        temporary_config[
            "reference_data_directory"
        ] = "data/reference"

        temporary_config[
            "processed_data_directory"
        ] = "data/processed"

        temporary_config[
            "results_directory"
        ] = "results"

        temporary_config[
            "figures_directory"
        ] = "results/figures"

        temporary_config_path = (
            temporary_root / "config.json"
        )

        temporary_config_path.write_text(
            json.dumps(
                temporary_config,
                indent=4
            ) + "\n",
            encoding="utf-8"
        )

        temporary_scripts = (
            temporary_root / "scripts"
        )

        temporary_scripts.mkdir(
            parents=True,
            exist_ok=True
        )

        for filename in [
            "clean_data.py",
            "eurostat_utils.py"
        ]:

            shutil.copy2(
                ROOT / "scripts" / filename,
                temporary_scripts / filename
            )

        shutil.copytree(
            RAW,
            temporary_root / "data" / "raw"
        )

        shutil.copytree(
            REFERENCE,
            temporary_root / "data" / "reference"
        )

        subprocess.run(
            [
                sys.executable,
                str(
                    temporary_scripts
                    / "clean_data.py"
                )
            ],
            cwd=temporary_root,
            check=True
        )

        temporary_processed = (
            temporary_root
            / "data"
            / "processed"
        )

        datasets = {}

        for stem in [
            "analysis_dataset",
            "merged_all_countries",
            "excluded_countries"
        ]:

            source = (
                temporary_processed
                / f"{stem}.csv"
            )

            datasets[stem] = pd.read_csv(
                source
            )

    return datasets


# ============================================================
# 4. Validate analytical datasets
# ============================================================

def validate_dataset(df, year):

    required = [
        "country",
        "geo",
        "year",
        OUTCOME,
        *EXPOSURES
    ]

    assert set(required).issubset(
        df.columns
    )

    assert len(df) >= 4

    assert df["year"].eq(year).all()

    assert df["geo"].is_unique

    assert df[required].notna().all().all()

    values = df[
        [OUTCOME, *EXPOSURES]
    ].to_numpy(dtype=float)

    assert np.isfinite(values).all()

    assert (values >= 0).all()

    return df.sort_values(
        "geo"
    ).reset_index(drop=True)


# ============================================================
# 5. Reuse existing statistical analysis
# ============================================================

def analyse_year(
    df,
    year,
    scenario,
    excluded_countries=None
):

    df = validate_dataset(
        df,
        year
    )

    results = analyse_dataset(
        df,
        scenario=scenario,
        excluded_countries=excluded_countries
    )

    # The original function uses the globally configured
    # primary year. Explicitly record the validated year.

    results["year"] = year

    assert results["year"].eq(year).all()

    assert results["n"].eq(len(df)).all()

    assert len(results) == (
        len(EXPOSURES) * len(METHODS)
    )

    return results


# ============================================================
# 6. Compare country membership
# ============================================================

def create_country_membership(
    primary,
    supplementary
):

    primary_membership = primary[
        ["geo", "country"]
    ].copy()

    primary_membership[
        "included_primary_year"
    ] = True

    supplementary_membership = supplementary[
        ["geo", "country"]
    ].copy()

    supplementary_membership[
        "included_supplementary_year"
    ] = True

    membership = primary_membership.merge(
        supplementary_membership,
        on=["geo", "country"],
        how="outer",
        validate="one_to_one"
    )

    for column in [
        "included_primary_year",
        "included_supplementary_year"
    ]:

        membership[column] = (
            membership[column].eq(True)
        )

    membership["included_both_years"] = (
        membership["included_primary_year"]
        & membership["included_supplementary_year"]
    )

    return membership.sort_values(
        "country"
    ).reset_index(drop=True)


# ============================================================
# 7. Generate supplementary figure
# ============================================================

def create_comparison_figure(results):

    fig, axes = plt.subplots(
        1,
        2,
        figsize=(14, 6),
        sharey=True
    )

    scenarios = [
        (
            f"full_{PRIMARY_YEAR}",
            f"full_{SUPPLEMENTARY_YEAR}",
            "Complete-case samples"
        ),
        (
            f"matched_{PRIMARY_YEAR}",
            f"matched_{SUPPLEMENTARY_YEAR}",
            "Matched-country samples"
        )
    ]

    colours = [
        "#2166AC",
        "#B35806"
    ]

    positions = np.arange(
        len(EXPOSURES)
    )

    for ax, comparison in zip(
        axes,
        scenarios
    ):

        first, second, title = comparison

        for i, scenario in enumerate(
            [first, second]
        ):

            subset = results.loc[
                (results["scenario"] == scenario)
                & (results["method"] == "spearman")
            ].set_index(
                "exposure"
            ).loc[EXPOSURES]

            offsets = positions + (
                -0.13 if i == 0 else 0.13
            )

            year = int(
                subset["year"].iloc[0]
            )

            n = int(
                subset["n"].iloc[0]
            )

            ax.hlines(
                offsets,
                subset["ci_lower"],
                subset["ci_upper"],
                color=colours[i],
                linewidth=2
            )

            ax.scatter(
                subset["coefficient"],
                offsets,
                color=colours[i],
                marker="o" if i == 0 else "s",
                s=55,
                label=f"{year} (n={n})",
                zorder=3
            )

        ax.axvline(
            0,
            color="#555555",
            linestyle="--",
            linewidth=1
        )

        ax.set_xlim(-1.05, 1.05)

        ax.set_title(
            title,
            fontsize=12,
            fontweight="bold"
        )

        ax.set_xlabel(
            "Spearman rank correlation (rho)"
        )

        ax.set_yticks(positions)

        ax.set_yticklabels([
            LABELS.get(exposure, exposure)
            for exposure in EXPOSURES
        ])

        ax.grid(
            axis="x",
            alpha=0.2
        )

        ax.legend(
            loc="lower left",
            frameon=False
        )

    axes[0].invert_yaxis()

    fig.suptitle(
        "Temporal consistency of chlamydia "
        "notification rate associations",
        fontsize=16,
        fontweight="bold"
    )

    fig.text(
        0.5,
        0.91,
        (
            f"EU/EEA countries, "
            f"{PRIMARY_YEAR} and {SUPPLEMENTARY_YEAR}"
            " | 95% paired bootstrap confidence intervals"
        ),
        ha="center",
        fontsize=10
    )

    fig.text(
        0.5,
        0.035,
        (
            "Sources: ECDC Chlamydia Annual Epidemiological "
            "Report 2024, Table 1; Eurostat tps00207 "
            "and nama_10_pc."
        ),
        ha="center",
        fontsize=9
    )

    fig.tight_layout(
        rect=[0, 0.08, 1, 0.88]
    )

    FIGURES.mkdir(
        parents=True,
        exist_ok=True
    )

    fig.savefig(
        FIGURES / "12_year_comparison.png",
        dpi=300,
        bbox_inches="tight"
    )

    fig.savefig(
        FIGURES / "12_year_comparison.pdf",
        bbox_inches="tight",
        metadata={
            "CreationDate": None,
            "ModDate": None
        }
    )

    plt.close(fig)


# ============================================================
# 8. Generate human-readable summary
# ============================================================

def create_summary(
    results,
    primary,
    supplementary,
    shared,
    primary_only,
    supplementary_only,
    coverage
):

    lines = [
        "=" * 70,
        "SUPPLEMENTARY ANALYTICAL YEAR COMPARISON",
        "=" * 70,
        f"Primary year: {PRIMARY_YEAR}",
        f"Supplementary year: {SUPPLEMENTARY_YEAR}",
        f"Primary complete cases: {len(primary)}",
        (
            "Supplementary complete cases: "
            f"{len(supplementary)}"
        ),
        f"Matched countries: {len(shared)}",
        (
            "Primary-year-only countries: "
            f"{', '.join(primary_only) or 'None'}"
        ),
        (
            "Supplementary-year-only countries: "
            f"{', '.join(supplementary_only) or 'None'}"
        ),
        "",
        "SUPPLEMENTARY DATA AVAILABILITY",
        "-" * 70,
        coverage.to_string(),
        "",
        "CORRELATION RESULTS",
        "-" * 70
    ]

    for row in results.itertuples(
        index=False
    ):

        lines.append(
            f"{row.scenario} | "
            f"{row.exposure} | "
            f"{row.method} | "
            f"n={row.n} | "
            f"r={row.coefficient:.4f} | "
            f"p={row.p_value:.8g} | "
            f"95% CI [{row.ci_lower:.4f}, "
            f"{row.ci_upper:.4f}]"
        )

    lines.extend([
        "",
        "INTERPRETATION NOTES",
        "-" * 70,
        "The original primary analysis remains unchanged.",
        "Matched samples reduce sample composition differences.",
        "Year-specific correlations are calculated separately.",
        "No formal test of between-year differences is performed.",
        "The same countries may contribute to both years.",
        "The years are not independent replications.",
        "P-values are not adjusted for multiple comparisons.",
        "Notification rates may reflect surveillance and testing.",
        "Country-level association does not establish causation.",
        "",
        "Supplementary analysis completed successfully."
    ])

    report = "\n".join(lines) + "\n"

    (
        RESULTS / "supplementary_year_summary.txt"
    ).write_text(
        report,
        encoding="utf-8"
    )

    print(report)


# ============================================================
# 9. Main supplementary analysis
# ============================================================

def main():

    assert PRIMARY_YEAR != SUPPLEMENTARY_YEAR

    baseline = snapshot_primary_outputs()

    primary = validate_dataset(
        pd.read_csv(
            PROCESSED / "analysis_dataset.csv"
        ),
        PRIMARY_YEAR
    )

    datasets = prepare_supplementary_dataset()

    supplementary = validate_dataset(
        datasets["analysis_dataset"],
        SUPPLEMENTARY_YEAR
    )

    merged = datasets[
        "merged_all_countries"
    ]

    excluded = datasets[
        "excluded_countries"
    ]

    assert len(merged) == 30

    assert merged["geo"].is_unique

    assert merged["year"].eq(
        SUPPLEMENTARY_YEAR
    ).all()

    assert excluded["year"].eq(
        SUPPLEMENTARY_YEAR
    ).all()

    assert len(supplementary) + len(excluded) == 30

    assert not set(
        supplementary["geo"]
    ).intersection(
        excluded["geo"]
    )

    coverage = merged[
        [OUTCOME, *EXPOSURES]
    ].notna().sum()

    primary_codes = set(
        primary["geo"]
    )

    supplementary_codes = set(
        supplementary["geo"]
    )

    shared = sorted(
        primary_codes
        & supplementary_codes
    )

    primary_only = sorted(
        primary_codes
        - supplementary_codes
    )

    supplementary_only = sorted(
        supplementary_codes
        - primary_codes
    )

    matched_primary = primary.loc[
        primary["geo"].isin(shared)
    ].copy()

    matched_supplementary = supplementary.loc[
        supplementary["geo"].isin(shared)
    ].copy()

    assert set(
        matched_primary["geo"]
    ) == set(
        matched_supplementary["geo"]
    )

    assert len(matched_primary) == len(shared)

    assert len(matched_supplementary) == len(shared)

    results = pd.concat(
        [
            analyse_year(
                primary,
                PRIMARY_YEAR,
                f"full_{PRIMARY_YEAR}"
            ),
            analyse_year(
                supplementary,
                SUPPLEMENTARY_YEAR,
                f"full_{SUPPLEMENTARY_YEAR}"
            ),
            analyse_year(
                matched_primary,
                PRIMARY_YEAR,
                f"matched_{PRIMARY_YEAR}",
                primary_only
            ),
            analyse_year(
                matched_supplementary,
                SUPPLEMENTARY_YEAR,
                f"matched_{SUPPLEMENTARY_YEAR}",
                supplementary_only
            )
        ],
        ignore_index=True
    )

    assert len(results) == (
        4 * len(EXPOSURES) * len(METHODS)
    )

    assert not results.duplicated(
        ["scenario", "exposure", "method"]
    ).any()

    assert results["coefficient"].between(
        -1,
        1
    ).all()

    assert results["p_value"].between(
        0,
        1
    ).all()

    assert (
        results["bootstrap_valid"]
        + results["bootstrap_invalid"]
        == results["bootstrap_iterations"]
    ).all()

    # Verify the repeated full primary-year analysis
    # against the original recorded correlation results.

    original = pd.read_csv(
        RESULTS / "correlation_results.csv"
    )

    repeated = results.loc[
        results["scenario"] == f"full_{PRIMARY_YEAR}"
    ]

    comparison = original.merge(
        repeated,
        on=["year", "exposure", "method"],
        suffixes=("_original", "_repeated"),
        validate="one_to_one"
    )

    assert len(comparison) == (
        len(EXPOSURES) * len(METHODS)
    )

    for column in [
        "coefficient",
        "p_value",
        "ci_lower",
        "ci_upper"
    ]:

        np.testing.assert_allclose(
            comparison[f"{column}_original"],
            comparison[f"{column}_repeated"],
            atol=1e-12,
            rtol=0
        )

    membership = create_country_membership(
        primary,
        supplementary
    )

    for stem, dataset in datasets.items():

        dataset.to_csv(
            PROCESSED
            / f"{stem}_{SUPPLEMENTARY_YEAR}.csv",
            index=False
        )

    results.to_csv(
        RESULTS / "supplementary_year_results.csv",
        index=False
    )

    membership.to_csv(
        RESULTS / "supplementary_country_membership.csv",
        index=False
    )

    create_comparison_figure(results)

    create_summary(
        results,
        primary,
        supplementary,
        shared,
        primary_only,
        supplementary_only,
        coverage
    )

    verify_primary_outputs(baseline)

    print(
        "Original files verified:",
        len(baseline)
    )

    print(
        "All original analytical outputs "
        "and configuration remain unchanged."
    )


# ============================================================
# 10. Script entry point
# ============================================================

if __name__ == "__main__":

    main()
