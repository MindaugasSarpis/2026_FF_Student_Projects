
import json
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest


# --------------------------------------------------
# 1. Load project configuration
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]

with open(ROOT / "config.json", encoding="utf-8") as file:
    CONFIG = json.load(file)

RESULTS = ROOT / CONFIG["results_directory"]
PROCESSED = ROOT / CONFIG["processed_data_directory"]
YEAR = CONFIG["analysis_year"]

VARIABLES = [
    CONFIG["outcome"],
    CONFIG["primary_exposure"],
    *CONFIG["secondary_exposures"]
]


# --------------------------------------------------
# 2. Generate fresh statistical results
# --------------------------------------------------

@pytest.fixture(scope="session")
def statistical_results():

    for script in [
        "validate_ecdc.py",
        "clean_data.py",
        "descriptive_statistics.py"
    ]:

        subprocess.run(
            [
                sys.executable,
                str(ROOT / "scripts" / script)
            ],
            cwd=ROOT,
            check=True
        )

    return {
        "data": pd.read_csv(
            PROCESSED / "analysis_dataset.csv"
        ),
        "summary": pd.read_csv(
            RESULTS / "descriptive_statistics.csv"
        ),
        "rankings": pd.read_csv(
            RESULTS / "country_rankings.csv"
        ),
        "outliers": pd.read_csv(
            RESULTS / "potential_outliers.csv"
        )
    }


# --------------------------------------------------
# Test 1: Expected analytical variables
# --------------------------------------------------

def test_descriptive_variables(statistical_results):

    summary = statistical_results["summary"]

    assert len(summary) == len(VARIABLES)

    assert summary["variable"].is_unique

    assert set(summary["variable"]) == set(VARIABLES)


# --------------------------------------------------
# Test 2: Correct observation counts
# --------------------------------------------------

def test_descriptive_counts(statistical_results):

    data = statistical_results["data"]
    summary = statistical_results["summary"]

    assert summary["n"].eq(len(data)).all()


# --------------------------------------------------
# Test 3: Logical ordering of statistics
# --------------------------------------------------

def test_statistical_ordering(statistical_results):

    summary = statistical_results["summary"]

    assert (summary["minimum"] <= summary["q1"]).all()

    assert (summary["q1"] <= summary["median"]).all()

    assert (summary["median"] <= summary["q3"]).all()

    assert (summary["q3"] <= summary["maximum"]).all()

    assert (
        summary["minimum"] <= summary["mean"]
    ).all()

    assert (
        summary["mean"] <= summary["maximum"]
    ).all()


# --------------------------------------------------
# Test 4: Range and IQR calculations
# --------------------------------------------------

def test_range_and_iqr(statistical_results):

    summary = statistical_results["summary"]

    for _, row in summary.iterrows():

        assert row["range"] == pytest.approx(
            row["maximum"] - row["minimum"]
        )

        assert row["iqr"] == pytest.approx(
            row["q3"] - row["q1"]
        )

        assert row["standard_deviation"] >= 0


# --------------------------------------------------
# Test 5: Outlier fence calculations
# --------------------------------------------------

def test_outlier_fences(statistical_results):

    summary = statistical_results["summary"]

    for _, row in summary.iterrows():

        assert row["lower_fence"] == pytest.approx(
            row["q1"] - 1.5 * row["iqr"]
        )

        assert row["upper_fence"] == pytest.approx(
            row["q3"] + 1.5 * row["iqr"]
        )


# --------------------------------------------------
# Test 6: Country ranking completeness
# --------------------------------------------------

def test_ranking_completeness(statistical_results):

    data = statistical_results["data"]
    rankings = statistical_results["rankings"]

    assert len(rankings) == len(data) * len(VARIABLES)

    assert not rankings.duplicated(
        subset=["variable", "geo"]
    ).any()

    for variable in VARIABLES:

        subset = rankings.loc[
            rankings["variable"] == variable
        ]

        assert len(subset) == len(data)

        assert set(subset["geo"]) == set(data["geo"])


# --------------------------------------------------
# Test 7: Descending ranking order
# --------------------------------------------------

def test_ranking_order(statistical_results):

    rankings = statistical_results["rankings"]

    for variable in VARIABLES:

        subset = rankings.loc[
            rankings["variable"] == variable
        ]

        assert subset["value"].is_monotonic_decreasing

        assert subset["rank"].is_monotonic_increasing

        assert subset["rank"].min() == 1

        expected_ranks = subset["value"].rank(
            method="min",
            ascending=False
        ).astype(int)

        assert subset["rank"].eq(expected_ranks).all()


# --------------------------------------------------
# Test 8: Correct outlier identification
# --------------------------------------------------

def test_outlier_identification(statistical_results):

    data = statistical_results["data"]
    summary = statistical_results["summary"]
    outliers = statistical_results["outliers"]

    expected = set()

    for _, row in summary.iterrows():

        variable = row["variable"]

        mask = (
            (data[variable] < row["lower_fence"])
            | (data[variable] > row["upper_fence"])
        )

        for geo in data.loc[mask, "geo"]:

            expected.add((variable, geo))

    actual = set(
        zip(outliers["variable"], outliers["geo"])
    )

    assert actual == expected

    assert not outliers.duplicated(
        subset=["variable", "geo"]
    ).any()


# --------------------------------------------------
# Test 9: Reference statistical results for 2023
# --------------------------------------------------

@pytest.mark.skipif(
    YEAR != 2023,
    reason="Reference statistics verified for 2023 only"
)
def test_reference_statistics_2023(statistical_results):

    summary = statistical_results["summary"]

    references = {
        "chlamydia_rate": {
            "mean": 117.97,
            "median": 21.90,
            "minimum": 0.10,
            "maximum": 625.50
        },
        "health_pct_gdp": {
            "mean": 7.95,
            "median": 7.77,
            "minimum": 5.52,
            "maximum": 11.24
        },
        "health_eur_capita": {
            "mean": 3464.86,
            "median": 2630.33,
            "minimum": 971.51,
            "maximum": 10561.66
        },
        "gdp_eur_capita": {
            "mean": 45842.61,
            "median": 30240.00,
            "minimum": 14750.00,
            "maximum": 185840.00
        }
    }

    for variable, statistics in references.items():

        row = summary.loc[
            summary["variable"] == variable
        ].iloc[0]

        for statistic, expected in statistics.items():

            assert row[statistic] == pytest.approx(
                expected,
                abs=0.005,
                rel=0
            )


# --------------------------------------------------
# Test 10: Expected 2023 potential outliers
# --------------------------------------------------

@pytest.mark.skipif(
    YEAR != 2023,
    reason="Reference outliers verified for 2023 only"
)
def test_expected_outliers_2023(statistical_results):

    outliers = statistical_results["outliers"]

    expected = {
        ("chlamydia_rate", "DK"),
        ("chlamydia_rate", "IS"),
        ("gdp_eur_capita", "IE"),
        ("gdp_eur_capita", "LI"),
        ("gdp_eur_capita", "LU")
    }

    actual = set(
        zip(outliers["variable"], outliers["geo"])
    )

    assert actual == expected


# --------------------------------------------------
# Test 11: Required output files
# --------------------------------------------------

def test_descriptive_output_files(statistical_results):

    filenames = [
        "descriptive_statistics.csv",
        "country_rankings.csv",
        "potential_outliers.csv",
        "descriptive_summary.txt"
    ]

    for filename in filenames:

        path = RESULTS / filename

        assert path.is_file()

        assert path.stat().st_size > 0
