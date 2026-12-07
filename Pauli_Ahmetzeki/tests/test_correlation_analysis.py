
"""
Automated tests for correlation and sensitivity analysis.

Verifies statistical output structure, numerical accuracy,
country exclusions, confidence intervals, influence
calculations and statistical visualisations.
"""

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from scipy.stats import pearsonr, spearmanr, rankdata


# ============================================================
# 1. Configuration
# ============================================================

ROOT = Path(__file__).resolve().parents[1]

with open(ROOT / "config.json", encoding="utf-8") as file:
    config = json.load(file)

YEAR = config["analysis_year"]

PROCESSED = ROOT / config["processed_data_directory"]
RESULTS = ROOT / config["results_directory"]
FIGURES = ROOT / config["figures_directory"]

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

ALPHA = STATISTICS["alpha"]
CONFIDENCE = STATISTICS["confidence_level"]
ITERATIONS = STATISTICS["bootstrap_iterations"]

SENSITIVITY = config["sensitivity_analysis"]

OUTCOME_OUTLIERS = set(
    SENSITIVITY["outcome_outlier_countries"]
)

GDP_OUTLIERS = set(
    SENSITIVITY["gdp_outlier_countries"]
)

SCENARIOS = {
    "exclude_outcome_outliers": OUTCOME_OUTLIERS,
    "exclude_gdp_outliers": GDP_OUTLIERS,
    "exclude_all_outliers": (
        OUTCOME_OUTLIERS | GDP_OUTLIERS
    )
}


# ============================================================
# 2. Expected output files
# ============================================================

STATISTICAL_FILES = [
    "correlation_results.csv",
    "sensitivity_results.csv",
    "leave_one_out_results.csv",
    "leave_one_out_summary.csv",
    "correlation_summary.txt",
    "spearman_correlation_matrix.csv",
    "pearson_correlation_matrix.csv"
]

FIGURE_NAMES = [
    "08_correlation_forest_plot",
    "09_sensitivity_analysis",
    "10_leave_one_out_influence",
    "11_correlation_matrices"
]


# ============================================================
# 3. Generate fresh statistical outputs
# ============================================================

@pytest.fixture(scope="session")
def statistical_outputs():

    scripts = [
        "validate_ecdc.py",
        "clean_data.py",
        "correlation_analysis.py",
        "create_statistical_visualisations.py"
    ]

    for script in scripts:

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

    return {
        "dataset": pd.read_csv(
            PROCESSED / "analysis_dataset.csv"
        ),
        "main": pd.read_csv(
            RESULTS / "correlation_results.csv"
        ),
        "sensitivity": pd.read_csv(
            RESULTS / "sensitivity_results.csv"
        ),
        "loo": pd.read_csv(
            RESULTS / "leave_one_out_results.csv"
        ),
        "loo_summary": pd.read_csv(
            RESULTS / "leave_one_out_summary.csv"
        )
    }


# ============================================================
# 4. Independent correlation calculation
# ============================================================

def calculate_reference(x, y, method):

    if method == "spearman":

        result = spearmanr(
            x,
            y,
            alternative="two-sided"
        )

    elif method == "pearson":

        result = pearsonr(
            x,
            y,
            alternative="two-sided"
        )

    else:

        raise ValueError(
            f"Unsupported method: {method}"
        )

    return (
        float(result.statistic),
        float(result.pvalue)
    )


# ============================================================
# 5. Output existence and structure
# ============================================================

def test_statistical_output_files(statistical_outputs):

    for filename in STATISTICAL_FILES:

        path = RESULTS / filename

        assert path.is_file()
        assert path.stat().st_size > 0


def test_main_result_structure(statistical_outputs):

    main = statistical_outputs["main"]

    required_columns = {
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

    assert required_columns.issubset(main.columns)

    assert len(main) == len(EXPOSURES) * len(METHODS)

    assert not main.duplicated(
        ["exposure", "method"]
    ).any()

    assert set(main["exposure"]) == set(EXPOSURES)

    assert set(main["method"]) == set(METHODS)

    assert main["scenario"].eq("main").all()

    assert main["outcome"].eq(OUTCOME).all()


def test_main_sample_size(statistical_outputs):

    df = statistical_outputs["dataset"]
    main = statistical_outputs["main"]

    assert main["n"].eq(len(df)).all()

    assert main["year"].eq(YEAR).all()


# ============================================================
# 6. Statistical numerical accuracy
# ============================================================

def test_main_correlation_accuracy(statistical_outputs):

    df = statistical_outputs["dataset"]
    main = statistical_outputs["main"]

    for row in main.itertuples(index=False):

        coefficient, p_value = calculate_reference(
            df[row.exposure],
            df[OUTCOME],
            row.method
        )

        assert row.coefficient == pytest.approx(
            coefficient,
            abs=1e-12
        )

        assert row.p_value == pytest.approx(
            p_value,
            rel=1e-9,
            abs=1e-12
        )


def test_statistical_value_ranges(statistical_outputs):

    for name in ["main", "sensitivity"]:

        table = statistical_outputs[name]

        assert table["coefficient"].between(
            -1, 1
        ).all()

        assert table["p_value"].between(
            0, 1
        ).all()

        assert table["ci_lower"].between(
            -1, 1
        ).all()

        assert table["ci_upper"].between(
            -1, 1
        ).all()

        assert (
            table["ci_lower"] <= table["ci_upper"]
        ).all()

        assert np.isfinite(
            table[
                [
                    "coefficient",
                    "p_value",
                    "ci_lower",
                    "ci_upper"
                ]
            ].to_numpy()
        ).all()


def test_significance_classification(statistical_outputs):

    for name in ["main", "sensitivity"]:

        table = statistical_outputs[name]

        expected = table["p_value"] < ALPHA

        assert (
            table["significant"] == expected
        ).all()


def test_bootstrap_accounting(statistical_outputs):

    for name in ["main", "sensitivity"]:

        table = statistical_outputs[name]

        assert table["bootstrap_iterations"].eq(
            ITERATIONS
        ).all()

        assert table["confidence_level"].eq(
            CONFIDENCE
        ).all()

        assert (
            table["bootstrap_valid"] > 0
        ).all()

        assert (
            table["bootstrap_invalid"] >= 0
        ).all()

        assert (
            table["bootstrap_valid"]
            + table["bootstrap_invalid"]
            == ITERATIONS
        ).all()


# ============================================================
# 7. Reference results for the 2023 analysis
# ============================================================

def test_reference_correlations_2023(statistical_outputs):

    if YEAR != 2023:

        pytest.skip(
            "Reference values apply to 2023 only."
        )

    expected = {
        ("health_pct_gdp", "spearman"): 0.2974308300,
        ("health_pct_gdp", "pearson"): 0.3532170129,
        ("health_eur_capita", "spearman"): 0.8092885375,
        ("health_eur_capita", "pearson"): 0.6535206028,
        ("gdp_eur_capita", "spearman"): 0.8053359684,
        ("gdp_eur_capita", "pearson"): 0.4305117507
    }

    main = statistical_outputs["main"]

    for row in main.itertuples(index=False):

        key = (row.exposure, row.method)

        assert row.coefficient == pytest.approx(
            expected[key],
            abs=1e-9
        )


# ============================================================
# 8. Independent bootstrap verification
# ============================================================

def test_primary_bootstrap_reference(statistical_outputs):

    df = statistical_outputs["dataset"]
    main = statistical_outputs["main"]

    x = df[PRIMARY].to_numpy(dtype=float)
    y = df[OUTCOME].to_numpy(dtype=float)

    n = len(df)

    # A different seed is deliberately used to provide
    # an independent Monte Carlo approximation.

    rng = np.random.default_rng(2026)

    indices = rng.integers(
        0,
        n,
        size=(20000, n)
    )

    x_ranked = rankdata(
        x[indices],
        axis=1
    )

    y_ranked = rankdata(
        y[indices],
        axis=1
    )

    x_centered = (
        x_ranked
        - x_ranked.mean(axis=1, keepdims=True)
    )

    y_centered = (
        y_ranked
        - y_ranked.mean(axis=1, keepdims=True)
    )

    numerator = np.sum(
        x_centered * y_centered,
        axis=1
    )

    denominator = np.sqrt(
        np.sum(x_centered ** 2, axis=1)
        * np.sum(y_centered ** 2, axis=1)
    )

    valid = denominator > 0

    estimates = (
        numerator[valid]
        / denominator[valid]
    )

    tail = (1 - CONFIDENCE) / 2

    lower, upper = np.quantile(
        estimates,
        [tail, 1 - tail]
    )

    result = main.loc[
        (main["exposure"] == PRIMARY)
        & (main["method"] == "spearman")
    ].iloc[0]

    # Different random samples will not produce
    # exactly identical confidence intervals.

    assert result["ci_lower"] == pytest.approx(
        lower,
        abs=0.05,
        rel=0
    )

    assert result["ci_upper"] == pytest.approx(
        upper,
        abs=0.05,
        rel=0
    )


# ============================================================
# 9. Sensitivity analysis
# ============================================================

def test_sensitivity_structure(statistical_outputs):

    table = statistical_outputs["sensitivity"]

    expected_rows = (
        len(SCENARIOS)
        * len(EXPOSURES)
        * len(METHODS)
    )

    assert len(table) == expected_rows

    assert set(table["scenario"]) == set(SCENARIOS)

    assert not table.duplicated(
        ["scenario", "exposure", "method"]
    ).any()

    assert table["year"].eq(YEAR).all()


def test_sensitivity_numerical_accuracy(statistical_outputs):

    df = statistical_outputs["dataset"]
    table = statistical_outputs["sensitivity"]

    for row in table.itertuples(index=False):

        excluded = SCENARIOS[row.scenario]

        subset = df.loc[
            ~df["geo"].isin(excluded)
        ]

        assert row.n == len(subset)

        coefficient, p_value = calculate_reference(
            subset[row.exposure],
            subset[OUTCOME],
            row.method
        )

        assert row.coefficient == pytest.approx(
            coefficient,
            abs=1e-12
        )

        assert row.p_value == pytest.approx(
            p_value,
            rel=1e-9,
            abs=1e-12
        )


# ============================================================
# 10. Leave-one-out analysis
# ============================================================

def test_leave_one_out_structure(statistical_outputs):

    df = statistical_outputs["dataset"]
    loo = statistical_outputs["loo"]

    expected_rows = (
        len(df)
        * len(EXPOSURES)
        * len(METHODS)
    )

    assert len(loo) == expected_rows

    assert loo["n"].eq(len(df) - 1).all()

    assert set(loo["excluded_geo"]) == set(df["geo"])

    assert not loo.duplicated(
        ["exposure", "method", "excluded_geo"]
    ).any()

    assert loo["year"].eq(YEAR).all()


def test_leave_one_out_accuracy(statistical_outputs):

    df = statistical_outputs["dataset"]
    main = statistical_outputs["main"]
    loo = statistical_outputs["loo"]

    for row in loo.itertuples(index=False):

        subset = df.loc[
            df["geo"] != row.excluded_geo
        ]

        coefficient, _ = calculate_reference(
            subset[row.exposure],
            subset[OUTCOME],
            row.method
        )

        main_coefficient = main.loc[
            (main["exposure"] == row.exposure)
            & (main["method"] == row.method),
            "coefficient"
        ].iloc[0]

        expected_change = (
            coefficient - main_coefficient
        )

        assert row.coefficient == pytest.approx(
            coefficient,
            abs=1e-12
        )

        assert row.change_from_main == pytest.approx(
            expected_change,
            abs=1e-12
        )

        assert row.absolute_change == pytest.approx(
            abs(expected_change),
            abs=1e-12
        )


def test_leave_one_out_summary(statistical_outputs):

    loo = statistical_outputs["loo"]
    summary = statistical_outputs["loo_summary"]

    assert len(summary) == (
        len(EXPOSURES) * len(METHODS)
    )

    for row in summary.itertuples(index=False):

        subset = loo.loc[
            (loo["exposure"] == row.exposure)
            & (loo["method"] == row.method)
        ]

        assert row.iterations == len(subset)

        assert row.minimum_coefficient == pytest.approx(
            subset["coefficient"].min(),
            abs=1e-12
        )

        assert row.maximum_coefficient == pytest.approx(
            subset["coefficient"].max(),
            abs=1e-12
        )

        maximum_change = subset["absolute_change"].max()

        assert row.maximum_absolute_change == pytest.approx(
            maximum_change,
            abs=1e-12
        )

        influential = subset.loc[
            np.isclose(
                subset["absolute_change"],
                maximum_change,
                atol=1e-12,
                rtol=0
            )
        ]

        assert row.most_influential_geo in set(
            influential["excluded_geo"]
        )


# ============================================================
# 11. Correlation matrices
# ============================================================

def test_correlation_matrices(statistical_outputs):

    df = statistical_outputs["dataset"]

    for method in METHODS:

        matrix = pd.read_csv(
            RESULTS / f"{method}_correlation_matrix.csv",
            index_col=0
        )

        assert matrix.shape == (4, 4)

        assert list(matrix.index) == VARIABLES
        assert list(matrix.columns) == VARIABLES

        values = matrix.to_numpy()

        assert np.allclose(
            values,
            values.T
        )

        assert np.allclose(
            np.diag(values),
            1
        )

        for first in VARIABLES:

            for second in VARIABLES:

                expected, _ = calculate_reference(
                    df[first],
                    df[second],
                    method
                )

                assert matrix.loc[
                    first, second
                ] == pytest.approx(
                    expected,
                    abs=1e-12
                )


# ============================================================
# 12. Statistical visualisations
# ============================================================

def test_statistical_figure_files(statistical_outputs):

    for name in FIGURE_NAMES:

        for extension in ["png", "pdf"]:

            path = FIGURES / f"{name}.{extension}"

            assert path.is_file()

            assert path.stat().st_size > 0


def test_statistical_figure_formats(statistical_outputs):

    for name in FIGURE_NAMES:

        png = (
            FIGURES / f"{name}.png"
        ).read_bytes()

        pdf = (
            FIGURES / f"{name}.pdf"
        ).read_bytes()

        assert png.startswith(
            b"\x89PNG\r\n\x1a\n"
        )

        assert pdf.startswith(b"%PDF-")

        assert pdf.rstrip().endswith(b"%%EOF")


def test_statistical_pdf_metadata(statistical_outputs):

    for name in FIGURE_NAMES:

        content = (
            FIGURES / f"{name}.pdf"
        ).read_bytes()

        assert b"/CreationDate" not in content

        assert b"/ModDate" not in content
