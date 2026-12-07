
"""
Automated tests for supplementary permutation analysis.

Tests cover mathematical correctness, random permutation
generation, output integrity and statistical consistency.
"""

import importlib.util
import itertools
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from scipy.stats import rankdata, spearmanr


# ============================================================
# 1. Configuration and module loading
# ============================================================

ROOT = Path(__file__).resolve().parents[1]

with open(ROOT / "config.json", encoding="utf-8") as file:
    CONFIG = json.load(file)

RESULTS = ROOT / CONFIG["results_directory"]
PROCESSED = ROOT / CONFIG["processed_data_directory"]

YEAR = CONFIG["analysis_year"]
OUTCOME = CONFIG["outcome"]

EXPOSURES = [
    CONFIG["primary_exposure"],
    *CONFIG["secondary_exposures"]
]

STATISTICS = CONFIG["statistical_analysis"]

ITERATIONS = STATISTICS["permutation_iterations"]
SEED = STATISTICS["random_seed"]
ALPHA = STATISTICS["alpha"]

SCRIPT = ROOT / "scripts" / "permutation_analysis.py"

spec = importlib.util.spec_from_file_location(
    "permutation_analysis",
    SCRIPT
)

permutation = importlib.util.module_from_spec(spec)

spec.loader.exec_module(permutation)


# ============================================================
# 2. Generate analytical outputs
# ============================================================

@pytest.fixture(scope="session")
def permutation_outputs():

    for script in [
        "validate_ecdc.py",
        "clean_data.py",
        "correlation_analysis.py",
        "permutation_analysis.py"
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

    return {
        "dataset": pd.read_csv(
            PROCESSED / "analysis_dataset.csv"
        ),
        "results": pd.read_csv(
            RESULTS / "permutation_results.csv"
        ),
        "main": pd.read_csv(
            RESULTS / "correlation_results.csv"
        )
    }


# ============================================================
# 3. Mathematical and computational tests
# ============================================================

def test_normalised_ranks():

    values = np.array([
        10.0,
        20.0,
        20.0,
        40.0,
        50.0
    ])

    actual = permutation.normalised_ranks(
        values
    )

    expected_ranks = rankdata(
        values,
        method="average"
    )

    centred = (
        expected_ranks
        - expected_ranks.mean()
    )

    expected = (
        centred
        / np.linalg.norm(centred)
    )

    np.testing.assert_allclose(
        actual,
        expected,
        atol=1e-12
    )

    assert actual.mean() == pytest.approx(
        0,
        abs=1e-12
    )

    assert np.linalg.norm(actual) == pytest.approx(
        1,
        abs=1e-12
    )

    assert actual[1] == actual[2]


def test_invalid_observations():

    invalid_inputs = [
        [1, 1, 1],
        [1, 2],
        [1, np.nan, 3],
        [1, np.inf, 3],
        [[1, 2], [3, 4]]
    ]

    for values in invalid_inputs:

        with pytest.raises(ValueError):

            permutation.normalised_ranks(
                values
            )


def test_permutation_indices():

    indices = (
        permutation.generate_permutation_indices(
            n=5,
            iterations=100,
            seed=SEED
        )
    )

    assert indices.shape == (100, 5)

    expected = np.arange(5)

    for row in indices:

        np.testing.assert_array_equal(
            np.sort(row),
            expected
        )

    assert len(
        np.unique(indices, axis=0)
    ) > 1


def test_random_seed():

    first = (
        permutation.generate_permutation_indices(
            5,
            100,
            SEED
        )
    )

    second = (
        permutation.generate_permutation_indices(
            5,
            100,
            SEED
        )
    )

    different = (
        permutation.generate_permutation_indices(
            5,
            100,
            SEED + 1
        )
    )

    np.testing.assert_array_equal(
        first,
        second
    )

    assert not np.array_equal(
        first,
        different
    )


def test_exact_small_sample_reference():

    x = np.array([1, 2, 3, 4])

    y = np.array([1, 2, 3, 4])

    indices = np.array(
        list(
            itertools.permutations(
                range(4)
            )
        )
    )

    actual = permutation.permutation_p_value(
        x,
        y,
        indices
    )

    observed = spearmanr(x, y).statistic

    reference_coefficients = np.array([
        spearmanr(x, y[row]).statistic
        for row in indices
    ])

    extreme_count = np.count_nonzero(
        np.abs(reference_coefficients)
        >= abs(observed) - 1e-12
    )

    assert len(indices) == 24

    assert extreme_count == 2

    assert actual["coefficient"] == pytest.approx(
        1,
        abs=1e-12
    )

    assert actual["extreme_count"] == extreme_count

    # Verify the implemented Monte Carlo correction
    # using exhaustive permutations as test inputs.

    expected_p = (
        (extreme_count + 1)
        / (len(indices) + 1)
    )

    assert actual["permutation_p_value"] == pytest.approx(
        expected_p,
        abs=1e-12
    )


# ============================================================
# 4. Analytical output tests
# ============================================================

def test_permutation_output_files(
    permutation_outputs
):

    expected_files = [
        RESULTS / "permutation_results.csv",
        RESULTS / "permutation_summary.txt"
    ]

    for path in expected_files:

        assert path.is_file()

        assert path.stat().st_size > 0


def test_permutation_result_structure(
    permutation_outputs
):

    results = permutation_outputs["results"]

    dataset = permutation_outputs["dataset"]

    expected_columns = {
        "year",
        "exposure",
        "outcome",
        "method",
        "alternative",
        "n",
        "coefficient",
        "asymptotic_p_value",
        "permutation_p_value",
        "absolute_p_value_difference",
        "permutations",
        "extreme_count",
        "random_seed",
        "null_mean",
        "null_standard_deviation",
        "alpha",
        "asymptotic_significant",
        "permutation_significant",
        "significance_agreement"
    }

    assert set(results.columns) == expected_columns

    assert len(results) == len(EXPOSURES)

    assert set(results["exposure"]) == set(EXPOSURES)

    assert results["exposure"].is_unique

    assert results["year"].eq(YEAR).all()

    assert results["n"].eq(len(dataset)).all()

    assert results["outcome"].eq(OUTCOME).all()

    assert results["method"].eq("spearman").all()

    assert results["alternative"].eq("two-sided").all()


def test_permutation_coefficient_accuracy(
    permutation_outputs
):

    dataset = permutation_outputs["dataset"]

    results = permutation_outputs["results"]

    main = permutation_outputs["main"]

    for row in results.itertuples(index=False):

        reference = spearmanr(
            dataset[row.exposure],
            dataset[OUTCOME],
            alternative="two-sided"
        )

        assert row.coefficient == pytest.approx(
            reference.statistic,
            abs=1e-12,
            rel=0
        )

        assert row.asymptotic_p_value == pytest.approx(
            reference.pvalue,
            abs=1e-12,
            rel=1e-9
        )

        recorded = main.loc[
            (main["exposure"] == row.exposure)
            & (main["method"] == "spearman")
            & (main["scenario"] == "main")
            & (main["year"] == YEAR)
        ]

        assert len(recorded) == 1

        assert row.coefficient == pytest.approx(
            recorded.iloc[0]["coefficient"],
            abs=1e-12,
            rel=0
        )


def test_permutation_p_value_accounting(
    permutation_outputs
):

    results = permutation_outputs["results"]

    assert results["permutations"].eq(
        ITERATIONS
    ).all()

    assert results["random_seed"].eq(
        SEED
    ).all()

    assert results["alpha"].eq(
        ALPHA
    ).all()

    assert results["extreme_count"].between(
        0,
        ITERATIONS
    ).all()

    assert (
        results["extreme_count"] % 1 == 0
    ).all()

    expected_p = (
        (results["extreme_count"] + 1)
        / (ITERATIONS + 1)
    )

    np.testing.assert_allclose(
        results["permutation_p_value"],
        expected_p,
        atol=1e-12,
        rtol=0
    )

    assert results["permutation_p_value"].between(
        1 / (ITERATIONS + 1) - 1e-15,
        1
    ).all()

    expected_difference = (
        results["asymptotic_p_value"]
        - results["permutation_p_value"]
    ).abs()

    np.testing.assert_allclose(
        results["absolute_p_value_difference"],
        expected_difference,
        atol=1e-12,
        rtol=0
    )

    expected_asymptotic = (
        results["asymptotic_p_value"] < ALPHA
    )

    expected_permutation = (
        results["permutation_p_value"] < ALPHA
    )

    assert results["asymptotic_significant"].eq(
        expected_asymptotic
    ).all()

    assert results["permutation_significant"].eq(
        expected_permutation
    ).all()

    assert results["significance_agreement"].eq(
        expected_asymptotic == expected_permutation
    ).all()


def test_permutation_null_distribution(
    permutation_outputs
):

    results = permutation_outputs["results"]

    for row in results.itertuples(index=False):

        theoretical_sd = (
            1 / np.sqrt(row.n - 1)
        )

        assert np.isfinite(row.null_mean)

        assert np.isfinite(
            row.null_standard_deviation
        )

        assert abs(row.null_mean) < 0.005

        assert row.null_standard_deviation == pytest.approx(
            theoretical_sd,
            abs=0.005,
            rel=0
        )
