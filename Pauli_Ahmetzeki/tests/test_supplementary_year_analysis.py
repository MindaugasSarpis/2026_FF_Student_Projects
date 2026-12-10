
"""
Automated tests for supplementary analytical year
comparison and preservation of primary results.
"""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from scipy.stats import pearsonr, spearmanr


# ============================================================
# 1. Load configuration
# ============================================================

ROOT = Path(__file__).resolve().parents[1]

with open(ROOT / "config.json", encoding="utf-8") as file:
    CONFIG = json.load(file)

PRIMARY_YEAR = CONFIG["analysis_year"]

SUPPLEMENTARY_YEAR = CONFIG[
    "sensitivity_analysis"
]["supplementary_year"]

PROCESSED = ROOT / CONFIG["processed_data_directory"]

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

SCENARIOS = {
    f"full_{PRIMARY_YEAR}",
    f"full_{SUPPLEMENTARY_YEAR}",
    f"matched_{PRIMARY_YEAR}",
    f"matched_{SUPPLEMENTARY_YEAR}"
}

SUPPLEMENTARY_FILES = [
    PROCESSED / f"analysis_dataset_{SUPPLEMENTARY_YEAR}.csv",
    PROCESSED / f"merged_all_countries_{SUPPLEMENTARY_YEAR}.csv",
    PROCESSED / f"excluded_countries_{SUPPLEMENTARY_YEAR}.csv",
    RESULTS / "supplementary_year_results.csv",
    RESULTS / "supplementary_country_membership.csv",
    RESULTS / "supplementary_year_summary.txt",
    FIGURES / "12_year_comparison.png",
    FIGURES / "12_year_comparison.pdf"
]


# ============================================================
# 2. Helper functions
# ============================================================

def sha256(path):

    return hashlib.sha256(
        path.read_bytes()
    ).hexdigest()


def snapshot_original_files():

    paths = [
        ROOT / "config.json",
        *PROCESSED.glob("*.csv"),
        *RESULTS.glob("*.csv"),
        *RESULTS.glob("*.txt"),
        *FIGURES.glob("*.png"),
        *FIGURES.glob("*.pdf")
    ]

    return {
        path: sha256(path)
        for path in paths
        if path.is_file()
        and path not in SUPPLEMENTARY_FILES
    }


# ============================================================
# 3. Shared testing fixture
# ============================================================

@pytest.fixture(scope="session")
def supplementary_outputs():

    # Rebuild the necessary primary inputs so the
    # supplementary tests can also run independently.

    for script in [
        "validate_ecdc.py",
        "clean_data.py",
        "correlation_analysis.py"
    ]:

        subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts" / script)
            ],
            cwd=ROOT,
            check=True,
            capture_output=True,
            text=True
        )

    # Remove previous supplementary outputs to prevent
    # stale files from satisfying the output tests.

    for path in SUPPLEMENTARY_FILES:

        path.unlink(missing_ok=True)

    before = snapshot_original_files()

    subprocess.run(
        [
            sys.executable,
            str(
                ROOT / "scripts"
                / "supplementary_year_analysis.py"
            )
        ],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True
    )

    after = snapshot_original_files()

    primary = pd.read_csv(
        PROCESSED / "analysis_dataset.csv"
    )

    supplementary = pd.read_csv(
        PROCESSED
        / f"analysis_dataset_{SUPPLEMENTARY_YEAR}.csv"
    )

    merged = pd.read_csv(
        PROCESSED
        / f"merged_all_countries_{SUPPLEMENTARY_YEAR}.csv"
    )

    excluded = pd.read_csv(
        PROCESSED
        / f"excluded_countries_{SUPPLEMENTARY_YEAR}.csv"
    )

    results = pd.read_csv(
        RESULTS / "supplementary_year_results.csv"
    )

    membership = pd.read_csv(
        RESULTS / "supplementary_country_membership.csv"
    )

    original = pd.read_csv(
        RESULTS / "correlation_results.csv"
    )

    return {
        "primary": primary,
        "supplementary": supplementary,
        "merged": merged,
        "excluded": excluded,
        "results": results,
        "membership": membership,
        "original": original,
        "before": before,
        "after": after
    }


# ============================================================
# 4. Verify supplementary output files
# ============================================================

def test_supplementary_output_files(
    supplementary_outputs
):

    assert len(SUPPLEMENTARY_FILES) == 8

    for path in SUPPLEMENTARY_FILES:

        assert path.is_file(), path

        assert path.stat().st_size > 0, path


# ============================================================
# 5. Verify supplementary analytical dataset
# ============================================================

def test_supplementary_dataset(
    supplementary_outputs
):

    df = supplementary_outputs["supplementary"]

    required = [
        "country",
        "geo",
        "year",
        OUTCOME,
        *EXPOSURES
    ]

    assert set(required).issubset(df.columns)

    assert df["year"].eq(SUPPLEMENTARY_YEAR).all()

    assert df["geo"].is_unique

    assert df[required].notna().all().all()

    values = df[
        [OUTCOME, *EXPOSURES]
    ].to_numpy(dtype=float)

    assert np.isfinite(values).all()

    assert (values >= 0).all()

    if SUPPLEMENTARY_YEAR == 2024:

        assert len(df) == 22

        lithuania = df.loc[
            df["geo"] == "LT"
        ].iloc[0]

        assert lithuania[OUTCOME] == pytest.approx(14.3)

        assert lithuania["health_pct_gdp"] == pytest.approx(
            7.62
        )

        assert lithuania["health_eur_capita"] == pytest.approx(
            2083.99
        )

        assert lithuania["gdp_eur_capita"] == pytest.approx(
            27630.0
        )


# ============================================================
# 6. Verify country accounting
# ============================================================

def test_supplementary_country_accounting(
    supplementary_outputs
):

    included = supplementary_outputs["supplementary"]

    excluded = supplementary_outputs["excluded"]

    merged = supplementary_outputs["merged"]

    included_codes = set(included["geo"])

    excluded_codes = set(excluded["geo"])

    merged_codes = set(merged["geo"])

    assert len(merged) == 30

    assert merged["geo"].is_unique

    assert excluded["geo"].is_unique

    assert included_codes.isdisjoint(excluded_codes)

    assert included_codes | excluded_codes == merged_codes

    assert len(included) + len(excluded) == 30

    assert merged["year"].eq(SUPPLEMENTARY_YEAR).all()

    assert excluded["year"].eq(SUPPLEMENTARY_YEAR).all()

    assert excluded["exclusion_reason"].notna().all()


# ============================================================
# 7. Verify expected excluded countries
# ============================================================

def test_supplementary_expected_exclusions(
    supplementary_outputs
):

    if SUPPLEMENTARY_YEAR != 2024:

        pytest.skip("Reference exclusions apply to 2024.")

    excluded = supplementary_outputs["excluded"]

    expected = {
        "AT", "BE", "CZ", "FR",
        "DE", "LI", "NL", "NO"
    }

    assert set(excluded["geo"]) == expected

    liechtenstein = excluded.loc[
        excluded["geo"] == "LI"
    ].iloc[0]

    assert pd.isna(
        liechtenstein["gdp_eur_capita"]
    )

    assert liechtenstein["exclusion_reason"] == (
        "Missing GDP per capita"
    )


# ============================================================
# 8. Verify matched-country membership
# ============================================================

def test_matched_country_membership(
    supplementary_outputs
):

    primary = supplementary_outputs["primary"]

    supplementary = supplementary_outputs["supplementary"]

    membership = supplementary_outputs["membership"]

    primary_codes = set(primary["geo"])

    supplementary_codes = set(supplementary["geo"])

    expected_shared = primary_codes & supplementary_codes

    actual_shared = set(
        membership.loc[
            membership["included_both_years"],
            "geo"
        ]
    )

    assert membership["geo"].is_unique

    assert set(membership["geo"]) == (
        primary_codes | supplementary_codes
    )

    assert actual_shared == expected_shared

    for row in membership.itertuples(index=False):

        assert row.included_primary_year == (
            row.geo in primary_codes
        )

        assert row.included_supplementary_year == (
            row.geo in supplementary_codes
        )

    if (
        PRIMARY_YEAR == 2023
        and SUPPLEMENTARY_YEAR == 2024
    ):

        assert len(actual_shared) == 22

        assert primary_codes - supplementary_codes == {
            "LI"
        }

        assert supplementary_codes - primary_codes == set()


# ============================================================
# 9. Verify statistical result structure
# ============================================================

def test_supplementary_result_structure(
    supplementary_outputs
):

    results = supplementary_outputs["results"]

    required = {
        "year",
        "scenario",
        "exposure",
        "outcome",
        "method",
        "n",
        "coefficient",
        "p_value",
        "ci_lower",
        "ci_upper",
        "confidence_level",
        "bootstrap_iterations",
        "bootstrap_valid",
        "bootstrap_invalid",
        "significant",
        "excluded_countries"
    }

    assert required.issubset(results.columns)

    assert len(results) == 24

    assert set(results["scenario"]) == SCENARIOS

    assert set(results["exposure"]) == set(EXPOSURES)

    assert set(results["method"]) == set(METHODS)

    assert results["outcome"].eq(OUTCOME).all()

    assert not results.duplicated(
        ["scenario", "exposure", "method"]
    ).any()

    for scenario in SCENARIOS:

        subset = results.loc[
            results["scenario"] == scenario
        ]

        assert len(subset) == 6

        expected_year = int(
            scenario.split("_")[-1]
        )

        assert subset["year"].eq(expected_year).all()


# ============================================================
# 10. Recalculate statistical estimates
# ============================================================

def test_supplementary_correlation_accuracy(
    supplementary_outputs
):

    primary = supplementary_outputs["primary"]

    supplementary = supplementary_outputs["supplementary"]

    results = supplementary_outputs["results"]

    shared = (
        set(primary["geo"])
        & set(supplementary["geo"])
    )

    datasets = {
        f"full_{PRIMARY_YEAR}": primary,
        f"full_{SUPPLEMENTARY_YEAR}": supplementary,
        f"matched_{PRIMARY_YEAR}": primary.loc[
            primary["geo"].isin(shared)
        ],
        f"matched_{SUPPLEMENTARY_YEAR}": supplementary.loc[
            supplementary["geo"].isin(shared)
        ]
    }

    for row in results.itertuples(index=False):

        df = datasets[row.scenario]

        x = df[row.exposure].to_numpy(dtype=float)

        y = df[OUTCOME].to_numpy(dtype=float)

        if row.method == "spearman":

            reference = spearmanr(
                x,
                y,
                alternative=STATISTICS["alternative"]
            )

        else:

            reference = pearsonr(
                x,
                y,
                alternative=STATISTICS["alternative"]
            )

        assert row.n == len(df)

        assert row.coefficient == pytest.approx(
            reference.statistic,
            abs=1e-12,
            rel=0
        )

        assert row.p_value == pytest.approx(
            reference.pvalue,
            abs=1e-12,
            rel=1e-9
        )

        assert row.significant == (
            row.p_value < STATISTICS["alpha"]
        )


# ============================================================
# 11. Verify repeated primary-year results
# ============================================================

def test_primary_result_preservation(
    supplementary_outputs
):

    original = supplementary_outputs["original"]

    results = supplementary_outputs["results"]

    repeated = results.loc[
        results["scenario"] == f"full_{PRIMARY_YEAR}"
    ]

    comparison = original.merge(
        repeated,
        on=["year", "exposure", "method"],
        suffixes=("_original", "_repeated"),
        validate="one_to_one"
    )

    assert len(comparison) == 6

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


# ============================================================
# 12. Verify full and matched 2024 equivalence
# ============================================================

def test_matched_supplementary_equivalence(
    supplementary_outputs
):

    primary = supplementary_outputs["primary"]

    supplementary = supplementary_outputs["supplementary"]

    results = supplementary_outputs["results"]

    if not set(supplementary["geo"]).issubset(
        set(primary["geo"])
    ):

        pytest.skip(
            "Full and matched samples are not identical."
        )

    full = results.loc[
        results["scenario"] == f"full_{SUPPLEMENTARY_YEAR}"
    ].sort_values(
        ["exposure", "method"]
    ).reset_index(drop=True)

    matched = results.loc[
        results["scenario"] == f"matched_{SUPPLEMENTARY_YEAR}"
    ].sort_values(
        ["exposure", "method"]
    ).reset_index(drop=True)

    columns = [
        "year",
        "exposure",
        "method",
        "n",
        "coefficient",
        "p_value",
        "ci_lower",
        "ci_upper",
        "bootstrap_valid",
        "bootstrap_invalid",
        "significant"
    ]

    pd.testing.assert_frame_equal(
        full[columns],
        matched[columns]
    )


# ============================================================
# 13. Verify bootstrap accounting
# ============================================================

def test_supplementary_bootstrap_accounting(
    supplementary_outputs
):

    results = supplementary_outputs["results"]

    assert results["coefficient"].between(-1, 1).all()

    assert results["p_value"].between(0, 1).all()

    assert results["ci_lower"].between(-1, 1).all()

    assert results["ci_upper"].between(-1, 1).all()

    assert (
        results["ci_lower"] <= results["ci_upper"]
    ).all()

    assert results["confidence_level"].eq(
        STATISTICS["confidence_level"]
    ).all()

    assert results["bootstrap_iterations"].eq(
        STATISTICS["bootstrap_iterations"]
    ).all()

    assert (
        results["bootstrap_valid"]
        + results["bootstrap_invalid"]
        == results["bootstrap_iterations"]
    ).all()

    assert results["bootstrap_valid"].ge(2).all()

    assert results["bootstrap_invalid"].ge(0).all()


# ============================================================
# 14. Verify supplementary figure formats
# ============================================================

def test_supplementary_figure_formats(
    supplementary_outputs
):

    png = (
        FIGURES / "12_year_comparison.png"
    ).read_bytes()

    pdf = (
        FIGURES / "12_year_comparison.pdf"
    ).read_bytes()

    assert png.startswith(
        b"\x89PNG\r\n\x1a\n"
    )

    assert pdf.startswith(b"%PDF-")

    assert pdf.rstrip().endswith(b"%%EOF")

    assert b"/CreationDate" not in pdf

    assert b"/ModDate" not in pdf


# ============================================================
# 15. Verify original output preservation
# ============================================================

def test_original_file_preservation(
    supplementary_outputs
):

    before = supplementary_outputs["before"]

    after = supplementary_outputs["after"]

    assert len(before) > 0

    assert before == after

    assert ROOT / "config.json" in before

    assert PROCESSED / "analysis_dataset.csv" in before

    assert RESULTS / "correlation_results.csv" in before
