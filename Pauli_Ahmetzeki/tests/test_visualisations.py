
import json
import subprocess
import sys
from pathlib import Path

import matplotlib.image as mpimg
import pandas as pd
import pytest


# --------------------------------------------------
# 1. Load configuration
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]

with open(ROOT / "config.json", encoding="utf-8") as file:
    CONFIG = json.load(file)

FIGURES = ROOT / CONFIG["figures_directory"]

PROCESSED = ROOT / CONFIG["processed_data_directory"]

YEAR = CONFIG["analysis_year"]

OUTCOME = CONFIG["outcome"]


# --------------------------------------------------
# 2. Generate figures before testing
# --------------------------------------------------

@pytest.fixture(scope="session")
def figure_outputs():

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

    dataset = pd.read_csv(
        PROCESSED / "analysis_dataset.csv"
    )

    expected_stems = [
        "01_distributions",
        "02_boxplots",
        "03_chlamydia_country_ranking",
        "04_health_expenditure_country_ranking",
        "05_exposure_scatterplots",
        "06_primary_scatterplot"
    ]

    if (dataset[OUTCOME] > 0).all():

        expected_stems.append(
            "07_primary_scatterplot_log"
        )

    # Remove only known generated descriptive figure
    # files to prevent old files from passing tests.

    known_stems = [
        "01_distributions",
        "02_boxplots",
        "03_chlamydia_country_ranking",
        "04_health_expenditure_country_ranking",
        "05_exposure_scatterplots",
        "06_primary_scatterplot",
        "07_primary_scatterplot_log"
    ]

    for stem in known_stems:

        for extension in ["png", "pdf"]:

            path = FIGURES / f"{stem}.{extension}"

            path.unlink(missing_ok=True)

    subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "create_visualisations.py")
        ],
        cwd=ROOT,
        check=True
    )

    # Restrict collection to descriptive figures.
    # Statistical figures 08-11 are tested separately.

    descriptive_prefixes = (
        "01_",
        "02_",
        "03_",
        "04_",
        "05_",
        "06_",
        "07_"
    )

    png_files = sorted(
        path
        for path in FIGURES.glob("*.png")
        if path.name.startswith(descriptive_prefixes)
    )

    pdf_files = sorted(
        path
        for path in FIGURES.glob("*.pdf")
        if path.name.startswith(descriptive_prefixes)
    )

    return {
        "dataset": dataset,
        "expected_stems": expected_stems,
        "png": png_files,
        "pdf": pdf_files
    }


# --------------------------------------------------
# 3. Automated tests
# --------------------------------------------------

def test_expected_png_count(figure_outputs):

    assert len(figure_outputs["png"]) == len(
        figure_outputs["expected_stems"]
    )


def test_expected_pdf_count(figure_outputs):

    assert len(figure_outputs["pdf"]) == len(
        figure_outputs["expected_stems"]
    )


def test_expected_figure_names(figure_outputs):

    expected = set(
        figure_outputs["expected_stems"]
    )

    png_names = {
        path.stem
        for path in figure_outputs["png"]
    }

    pdf_names = {
        path.stem
        for path in figure_outputs["pdf"]
    }

    assert png_names == expected
    assert pdf_names == expected


def test_nonempty_figure_files(figure_outputs):

    files = (
        figure_outputs["png"]
        + figure_outputs["pdf"]
    )

    for path in files:

        assert path.stat().st_size > 0


def test_png_file_format(figure_outputs):

    signature = b"\x89PNG\r\n\x1a\n"

    for path in figure_outputs["png"]:

        with path.open("rb") as file:

            assert file.read(8) == signature


def test_pdf_file_format(figure_outputs):

    for path in figure_outputs["pdf"]:

        with path.open("rb") as file:

            assert file.read(5) == b"%PDF-"


def test_png_readability_and_dimensions(figure_outputs):

    for path in figure_outputs["png"]:

        image = mpimg.imread(path)

        height, width = image.shape[:2]

        assert width >= 1000
        assert height >= 1000


def test_visualisation_dataset(figure_outputs):

    dataset = figure_outputs["dataset"]

    assert dataset["year"].eq(YEAR).all()

    assert dataset["geo"].is_unique

    variables = [
        CONFIG["outcome"],
        CONFIG["primary_exposure"],
        *CONFIG["secondary_exposures"]
    ]

    assert dataset[variables].notna().all().all()

    if YEAR == 2023:

        assert len(dataset) == 23
