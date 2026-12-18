from pathlib import Path
import requests

# Official Eurostat Statistics API
BASE_URL = (
    "https://ec.europa.eu/eurostat/api/"
    "dissemination/statistics/1.0/data/"
)

# Locate the project directory
ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"

# Create the raw data directory if necessary
RAW_DIR.mkdir(parents=True, exist_ok=True)

# Protect the frozen source snapshots used in the analysis.
SNAPSHOT_FILES = (
    "eurostat_health_expenditure_pct_gdp.json",
    "eurostat_health_expenditure_per_capita.json",
    "eurostat_gdp_per_capita.json",
)

existing_snapshots = [
    filename
    for filename in SNAPSHOT_FILES
    if (RAW_DIR / filename).exists()
]

if existing_snapshots:
    raise SystemExit(
        "Download refused: existing Eurostat snapshots are "
        "protected.\n"
        "Existing files: "
        + ", ".join(existing_snapshots)
        + "\nUse the committed snapshots to reproduce the analysis."
        + "\nAcquire updated data in a separate research directory."
    )

def download_dataset(dataset, params, filename):
    """Download and save an original Eurostat API response."""

    response = requests.get(
        BASE_URL + dataset,
        params=params,
        timeout=120
    )

    response.raise_for_status()

    data = response.json()

    if not data.get("value"):
        raise ValueError(f"No observations returned: {dataset}")

    output_path = RAW_DIR / filename
    with output_path.open("xb") as file:
        file.write(response.content)

    print("Downloaded:", filename)
    print("Source URL:", response.url)
    print("File size:", output_path.stat().st_size, "bytes")
    print()


# Healthcare expenditure as percentage of GDP
download_dataset(
    "tps00207",
    {
        "lang": "EN",
        "freq": "A",
        "unit": "PC_GDP",
        "time": ["2023", "2024"]
    },
    "eurostat_health_expenditure_pct_gdp.json"
)

# Healthcare expenditure in euros per inhabitant
download_dataset(
    "tps00207",
    {
        "lang": "EN",
        "freq": "A",
        "unit": "EUR_HAB",
        "time": ["2023", "2024"]
    },
    "eurostat_health_expenditure_per_capita.json"
)

print("Healthcare expenditure downloads completed.")

# GDP per capita at current prices
download_dataset(
    "nama_10_pc",
    {
        "lang": "EN",
        "freq": "A",
        "unit": "CP_EUR_HAB",
        "na_item": "B1GQ",
        "time": ["2023", "2024"]
    },
    "eurostat_gdp_per_capita.json"
)

print("All Eurostat downloads completed.")
