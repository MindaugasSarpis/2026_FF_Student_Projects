
import json
import subprocess
import sys
from pathlib import Path

import pandas as pd
import pytest


# Locate the project directory.
ROOT = Path(__file__).resolve().parents[1]

# Load the project configuration.
with open(ROOT / "config.json", encoding="utf-8") as file:
    CONFIG = json.load(file)

PROCESSED = ROOT / CONFIG["processed_data_directory"]
YEAR = CONFIG["analysis_year"]

VARIABLES = [
    CONFIG["outcome"],
    CONFIG["primary_exposure"],
    *CONFIG["secondary_exposures"]
]


# Run the cleaning pipeline once before testing.
@pytest.fixture(scope="session")
def datasets():

    subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "validate_ecdc.py")
        ],
        cwd=ROOT,
        check=True
    )

    subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "clean_data.py")
        ],
        cwd=ROOT,
        check=True
    )

    return {
        "merged": pd.read_csv(
            PROCESSED / "merged_all_countries.csv"
        ),
        "analysis": pd.read_csv(
            PROCESSED / "analysis_dataset.csv"
        ),
        "excluded": pd.read_csv(
            PROCESSED / "excluded_countries.csv"
        )
    }


# Test 1: Expected number of countries.
def test_country_counts(datasets):

    assert len(datasets["merged"]) == 30

    expected_counts = {
        2023: 23,
        2024: 22
    }

    assert len(datasets["analysis"]) == expected_counts[YEAR]

    assert len(datasets["excluded"]) == (
        30 - expected_counts[YEAR]
    )


# Test 2: Country identifiers must be unique.
def test_unique_country_codes(datasets):

    for dataset in datasets.values():

        assert dataset["geo"].is_unique
        assert dataset["geo"].notna().all()


# Test 3: Correct observation year.
def test_analysis_year(datasets):

    for dataset in datasets.values():

        assert dataset["year"].eq(YEAR).all()


# Test 4: Required analytical variables exist.
def test_required_columns(datasets):

    for variable in VARIABLES:

        assert variable in datasets["analysis"].columns


# Test 5: No missing analytical observations.
def test_complete_cases(datasets):

    analysis = datasets["analysis"]

    assert analysis[VARIABLES].notna().all().all()


# Test 6: Numerical variables are non-negative.
def test_non_negative_values(datasets):

    analysis = datasets["analysis"]

    for variable in VARIABLES:

        assert pd.api.types.is_numeric_dtype(
            analysis[variable]
        )

        assert (analysis[variable] >= 0).all()


# Test 7: Included and excluded countries do not overlap.
def test_no_country_overlap(datasets):

    included = set(datasets["analysis"]["geo"])
    excluded = set(datasets["excluded"]["geo"])

    assert included.isdisjoint(excluded)


# Test 8: No countries are lost during processing.
def test_all_countries_accounted_for(datasets):

    merged = set(datasets["merged"]["geo"])
    included = set(datasets["analysis"]["geo"])
    excluded = set(datasets["excluded"]["geo"])

    assert merged == included.union(excluded)


# Test 9: Excluded countries have documented reasons.
def test_exclusion_reasons(datasets):

    reasons = datasets["excluded"]["exclusion_reason"]

    assert reasons.notna().all()
    assert reasons.str.strip().ne("").all()


# Test 10: Expected excluded countries.
def test_expected_excluded_countries(datasets):

    expected = {
        "Austria",
        "Belgium",
        "Czechia",
        "France",
        "Germany",
        "Netherlands",
        "Norway"
    }

    if YEAR == 2024:
        expected.add("Liechtenstein")

    actual = set(datasets["excluded"]["country"])

    assert actual == expected


# Test 11: Verify selected Lithuanian observations.
def test_lithuania_reference_values(datasets):

    analysis = datasets["analysis"]

    lithuania = analysis.loc[
        analysis["geo"] == "LT"
    ].iloc[0]

    reference = {
        2023: {
            "chlamydia_rate": 9.1,
            "health_pct_gdp": 7.27,
            "health_eur_capita": 1880.84,
            "gdp_eur_capita": 26310
        },
        2024: {
            "chlamydia_rate": 14.3,
            "health_pct_gdp": 7.62,
            "health_eur_capita": 2083.99,
            "gdp_eur_capita": 27630
        }
    }

    for variable, expected in reference[YEAR].items():

        assert lithuania[variable] == pytest.approx(
            expected
        )


# Test 12: Exclusions correspond to missing observations.
def test_excluded_observations_are_incomplete(datasets):

    excluded = datasets["excluded"]

    assert excluded[VARIABLES].isna().any(axis=1).all()
    