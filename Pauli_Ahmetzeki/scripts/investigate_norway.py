
import json
from pathlib import Path

import requests


# Project directories
ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "data" / "reference"

REFERENCE.mkdir(parents=True, exist_ok=True)

# Official Eurostat Statistics API
BASE_URL = (
    "https://ec.europa.eu/eurostat/api/"
    "dissemination/statistics/1.0/data/"
)

# Detailed healthcare expenditure dataset
DATASET = "hlth_sha11_hc"

# Request Norwegian total healthcare expenditure
params = {
    "lang": "EN",
    "freq": "A",
    "geo": "NO",
    "icha11_hc": "TOT_HC",
    "unit": ["PC_GDP", "EUR_HAB"],
    "time": ["2023", "2024"]
}

print("NORWEGIAN HEALTHCARE EXPENDITURE INVESTIGATION")
print("=" * 50)

response = requests.get(
    BASE_URL + DATASET,
    params=params,
    timeout=120
)

print("Request URL:", response.url)
print("HTTP status:", response.status_code)

response.raise_for_status()

data = response.json()

# Preserve the original investigation response
output_path = REFERENCE / "eurostat_norway_investigation.json"

output_path.write_bytes(response.content)

print("\nSaved response:", output_path.name)

# Inspect dataset metadata
print("\nDataset:", data.get("label"))
print("Dimensions:", data.get("id"))
print("Dimension sizes:", data.get("size"))

print("\nDimension categories:")

for dimension in data.get("id", []):

    category = data["dimension"][dimension]["category"]

    print(f"\n{dimension}:")
    print(category.get("index"))
    print(category.get("label"))

# Inspect available numerical observations
print("\nReported observations:")
print(json.dumps(data.get("value", {}), indent=4))

# Inspect statistical quality flags
print("\nObservation status flags:")
print(json.dumps(data.get("status", {}), indent=4))

print("\nInvestigation completed.")
