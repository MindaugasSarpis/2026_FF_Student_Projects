# Chlamydia Notification Rates and Healthcare Expenditure Across EU/EEA Countries

## 1. Project information

- Author: Pauli Ahmetzeki
- University: Vilnius University
- Study programme: Nursing
- Course: CERN Methods of Data Analysis for Everyone

## 2. Project background

Chlamydia is a commonly reported sexually transmitted infection in Europe. However, reported notification rates vary considerably between countries.

These differences may reflect not only differences in infection occurrence but also differences in healthcare expenditure, access to healthcare, screening practices, diagnostic testing and national surveillance systems.

This project explores the association between reported chlamydia notification rates and healthcare expenditure across European Union and European Economic Area (EU/EEA) countries using publicly available data and reproducible Python-based data analysis.

## 3. Research questions

### Primary research question

Is there an association between healthcare expenditure per capita and reported chlamydia notification rates across EU/EEA countries?

### Secondary research questions

- How do reported chlamydia notification rates differ between EU/EEA countries?
- Is GDP per capita associated with reported chlamydia notification rates?
- What limitations should be considered when interpreting international differences in reported notification rates?

## 4. Planned data sources

| Data | Source | Status |
|---|---|---|
| Chlamydia notification rates | European Centre for Disease Prevention and Control (ECDC) | Pending |
| Healthcare expenditure | Eurostat | Pending |
| GDP per capita | Eurostat | Pending |

The analysis year will be selected after examining data availability and comparability.

## 5. Planned methodology

1. Obtain publicly available datasets.
2. Examine their structure and variables.
3. Clean and standardize the datasets.
4. Match country names or country codes.
5. Merge datasets using common country identifiers.
6. Calculate descriptive statistics.
7. Produce data visualizations.
8. Conduct exploratory correlation analysis.
9. Interpret the findings and methodological limitations.
10. Automate the analysis and test its reproducibility.

## 6. Software and tools

The project is being developed on macOS using Python 3.14.7, Git, GitHub and Visual Studio Code.

The following Python libraries were selected:

| Library | Version | Purpose |
|---|---|---|
| pandas | 3.1.2 | Data cleaning and manipulation |
| numpy | 2.5.5 | Numerical calculations |
| matplotlib | 3.11.2 | Data visualization |
| scipy | 1.18.1 | Statistical analysis |
| requests | 2.34.2 | HTTP requests and potential automated data retrieval |
| pytest | 9.2.0 | Automated testing |

Exact installed dependency versions are recorded in `requirements.txt`.

These tools were selected because they are widely used, openly available and suitable for a small reproducible data analysis project.

## 7. Project structure

```text
Pauli_Ahmetzeki/
├── data/
│   ├── raw/
│   └── processed/
├── scripts/
├── results/
│   └── figures/
├── tests/
├── .gitignore
├── config.json
├── environment.yml
├── requirements.txt
├── rebuild.sh
└── README.md
```

- `data/raw/`: Original, unmodified datasets.
- `data/processed/`: Cleaned and merged datasets.
- `scripts/`: Python analysis scripts.
- `results/`: Generated analytical outputs.
- `results/figures/`: Generated visualizations.
- `tests/`: Automated tests.
- `config.json`: Central project configuration.
- `environment.yml`: Conda environment specification.
- `requirements.txt`: Exact Python dependency versions.
- `rebuild.sh`: Planned automated analysis pipeline.
- `.gitignore`: Files and directories excluded from Git.
- `README.md`: Project documentation.

## 8. Environment setup

A local Python virtual environment was created using:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

The required Python libraries were installed using:

```bash
python -m pip install pandas numpy matplotlib scipy requests pytest
```

Installed dependency versions were recorded using:

```bash
python -m pip freeze > requirements.txt
```

The Python environment can be recreated using:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

A Conda environment specification has also been prepared in `environment.yml`. Environment recreation will be tested later.

## 9. Reproducibility and automation

The final project aims to reproduce all processed datasets, statistical results and figures from the original raw datasets using a single command:

```bash
bash rebuild.sh
```

The rebuild script is currently under development.

The final reproducibility test will involve deleting generated outputs and rebuilding them without manually modifying the original data.

## 10. Methodological limitations

Reported chlamydia notification rates should not be interpreted as direct measurements of actual infection prevalence.

Differences between countries may be influenced by:

- Screening and testing practices.
- Access to healthcare services.
- National reporting requirements.
- Surveillance system coverage.
- Diagnostic capacity.
- Demographic differences.
- Missing or incomplete data.

Any observed statistical association will not establish causation.

## 11. Development log

### Day 1

**Objective:** Establish the project foundation and prepare a reproducible working environment.

Completed activities:

- Defined the preliminary research topic and research questions.
- Selected EU/EEA countries as the geographical scope.
- Selected chlamydia as the infection of interest.
- Identified ECDC and Eurostat as potential data sources.
- Verified Python and Git availability.
- Cloned the course GitHub repository.
- Created the personal project directory.
- Established the project folder structure.
- Created a local Python virtual environment.
- Installed the required Python libraries.
- Recorded installed dependency versions in `requirements.txt`.
- Configured `.gitignore` to exclude local environments and temporary files.
- Prepared `environment.yml`.
- Created and validated `config.json`.
- Added `.gitkeep` files to preserve empty directories in Git.
- Prepared the initial project documentation.

**Decisions:**

- Python was selected as the primary analysis language.
- Healthcare expenditure per capita was selected as the primary explanatory variable.
- GDP per capita will be considered as a secondary explanatory variable.
- The analysis year remains undecided until the datasets are examined.
- Raw datasets will be preserved without modification.
- Generated outputs will be separated from original data.

**Next steps:**

- Identify and examine official ECDC and Eurostat datasets.
- Determine a comparable analysis year.
- Download and document the original datasets.
- Begin exploratory data analysis.

## 12. Project status

Under development. No datasets have been collected or analyzed yet.
---

## Day 2 – Data Collection and Preliminary Validation


### Objectives

- Collect official epidemiological and economic datasets.
- Preserve original source files.
- Establish reproducible data retrieval methods.
- Verify data integrity using SHA-256 checksums.
- Harmonise country identifiers.
- Compare data availability for 2023 and 2024.
- Select a preliminary analysis year.

### Updated Research Question

What is the association between current healthcare expenditure
as a percentage of GDP and reported chlamydia notification
rates across EU/EEA countries in 2023?

Secondary exploratory analyses will examine healthcare
expenditure per capita and GDP per capita.

This updated research question supersedes the preliminary
research question described in the Day 1 documentation.

### Data Sources

All source files were collected

#### ECDC

European Centre for Disease Prevention and Control.

Chlamydia – Annual Epidemiological Report for 2024.

Source:
https://www.ecdc.europa.eu/en/publications-data/chlamydia-annual-epidemiological-report-2024

The original PDF report is preserved as:

data/raw/ecdc_chlamydia_2024.pdf

Country-level case counts and notification rates for 2023
and 2024 were manually transcribed from Table 1 into:

data/raw/ecdc_chlamydia_table1.csv

The CSV is a manually extracted dataset rather than an
original machine-readable ECDC download.

Original missing-data indicators were retained:

- NDR: No data reported.
- NRC: No rate calculated.

Initial validation confirmed:

- 30 countries.
- 30 unique country names.
- 24 available notification rates in 2024.
- 6 missing notification rates in 2024.
- 213,443 reported cases in 2024.

Individual transcribed values require verification against
the original report.

#### Eurostat – Healthcare Expenditure

Dataset: Total health care expenditure

Dataset code: tps00207

Source:
https://ec.europa.eu/eurostat/databrowser/view/tps00207/default/table?lang=en

Variables:

- Current healthcare expenditure as percentage of GDP.
- Current healthcare expenditure in euros per inhabitant.

API filters:

- Frequency: A
- Units: PC_GDP and EUR_HAB
- Years: 2023 and 2024

Original API responses:

- data/raw/eurostat_health_expenditure_pct_gdp.json
- data/raw/eurostat_health_expenditure_per_capita.json

#### Eurostat – GDP per Capita

Dataset: Gross domestic product and main components per capita

Dataset code: nama_10_pc

Source:
https://ec.europa.eu/eurostat/databrowser/view/nama_10_pc/default/table?lang=en

API filters:

- Frequency: A
- Unit: CP_EUR_HAB
- National accounts indicator: B1GQ
- Years: 2023 and 2024

Original API response:

data/raw/eurostat_gdp_per_capita.json

GDP per capita is expressed in nominal euros at current
prices and is not adjusted for purchasing power.

### Automated Data Retrieval

The following Python script retrieves Eurostat datasets
through the official Eurostat Statistics API:

scripts/download_eurostat.py

The script uses the requests library and a reusable
download function.

Original JSON-stat responses are preserved without
modification.

The final analysis pipeline will use the saved source files
rather than automatically downloading updated datasets,
because Eurostat may revise historical observations.

### Data Integrity

SHA-256 checksums were generated for all five source files
and saved in:

data/raw/SHA256SUMS.txt

Verification command, executed from the project directory:

    shasum -a 256 -c data/raw/SHA256SUMS.txt

All five files passed the initial integrity verification.

Checksums verify file integrity but do not establish the
scientific accuracy of the original or transcribed data.

### Country Harmonisation

A reference table was created:

data/reference/country_codes.csv

This table maps the names of all 30 EU/EEA countries to
their Eurostat geographical identifiers.

Eurostat uses EL for Greece instead of GR.

### Reusable Data Processing Function

The following module was created:

scripts/eurostat_utils.py

It converts Eurostat JSON-stat responses into pandas
DataFrames containing geographical codes, years and
numerical observations.

### Preliminary Data Availability Analysis

The following script compares data availability:

scripts/check_coverage.py

Run using:

    python scripts/check_coverage.py

| Variable | 2023 | 2024 |
|---|---:|---:|
| Target countries | 30 | 30 |
| Chlamydia notification rate | 24 | 24 |
| Healthcare expenditure (% GDP) | 29 | 29 |
| Healthcare expenditure per capita | 29 | 29 |
| GDP per capita | 30 | 29 |
| Complete cases | 23 | 22 |
| Complete-case coverage | 76.7% | 73.3% |

### Preliminary Analysis Year Selection

2023 was selected because it provides the largest
complete-case sample among the two candidate years.

The selection was based on data availability rather than
observed statistical associations.

The 2024 source data will be retained for potential
supplementary analysis.

### Preliminary Methodological Decisions

- Study design: Cross-sectional ecological analysis.
- Geographical scope: EU/EEA countries.
- Primary analysis year: 2023.
- Target population: 30 countries.
- Preliminary analytical sample: 23 countries.
- Unit of analysis: Individual country.
- Primary explanatory variable: Healthcare expenditure
  as a percentage of GDP.
- Secondary explanatory variables: Healthcare expenditure
  per capita and GDP per capita.
- Outcome: Reported chlamydia notifications per
  100,000 inhabitants.
- Missing-data strategy: Complete-case analysis.
- Missing observations will not be replaced with zero.

These settings are recorded in config.json.

### Preliminary Country Exclusions

Missing chlamydia notification rates:

- Austria
- Belgium
- Czechia
- France
- Germany
- Netherlands

Missing healthcare expenditure in the downloaded dataset:

- Norway

Norway's missing expenditure observations require further
investigation before finalising the analytical sample.

### Methodological Limitations

- Reported notification rates are not equivalent to true
  infection incidence or prevalence.
- Testing, screening and surveillance practices differ
  between countries.
- Missing data may introduce selection bias.
- Nominal economic indicators do not account for
  differences in purchasing power.
- Healthcare expenditure does not directly measure
  healthcare quality or STI-specific expenditure.
- Country-level associations cannot establish
  individual-level relationships or causality.
- Manual transcription may introduce errors.

### Day 2 Technical Achievements

- Successfully loaded CSV data using pandas.
- Created a reusable Python downloading function.
- Retrieved official data through an API.
- Preserved original JSON responses.
- Generated and verified SHA-256 checksums.
- Created a country-code reference table.
- Converted JSON-stat data into pandas DataFrames.
- Merged datasets using common country and year identifiers.
- Compared missing-data patterns across candidate years.
- Updated the central project configuration.

### Updated Directory Structure

    data/
        raw/
            ecdc_chlamydia_2024.pdf
            ecdc_chlamydia_table1.csv
            eurostat_health_expenditure_pct_gdp.json
            eurostat_health_expenditure_per_capita.json
            eurostat_gdp_per_capita.json
            SHA256SUMS.txt
        reference/
            country_codes.csv
        processed/
    scripts/
        download_eurostat.py
        eurostat_utils.py
        check_coverage.py

### Outstanding Quality-Control Tasks

- Verify individual ECDC transcription values.
- Investigate missing Norwegian healthcare expenditure.
- Verify dataset reuse and redistribution conditions.
- Confirm the final analytical sample.

### Next Steps – Day 3

- Resolve outstanding source verification tasks.
- Clean and standardise the datasets.
- Implement configuration-based data processing.
- Merge the epidemiological and economic datasets.
- Document missing observations and exclusions.
- Generate processed analytical CSV files.
- Implement data validation checks.
---

## Day 2 – Technical Implementation Log

This section documents the commands, code and technical
procedures used during Day 2 of project development.

### 1. Python Environment Verification

```bash
source .venv/bin/activate
pwd
which python
python --version
python -c "import pandas, numpy, matplotlib, scipy, requests, pytest; print('All libraries work!')"
```

Result:

```text
Python 3.14.7
All libraries work!
```

### 2. ECDC Report Download

```bash
curl -L --fail "https://www.ecdc.europa.eu/sites/default/files/documents/chlamydia-%20anual-epidemiological-report-2024.pdf" -o data/raw/ecdc_chlamydia_2024.pdf
```

File inspection:

```bash
ls -lh data/raw/
file data/raw/ecdc_chlamydia_2024.pdf
open data/raw/ecdc_chlamydia_2024.pdf
shasum -a 256 data/raw/ecdc_chlamydia_2024.pdf
```

The downloaded PDF was approximately 706 KB.

### 3. CSV Inspection

After manually transcribing Table 1 from the ECDC report,
the resulting CSV file was inspected using:

```bash
head -n 6 data/raw/ecdc_chlamydia_table1.csv
tail -n 5 data/raw/ecdc_chlamydia_table1.csv
wc -l data/raw/ecdc_chlamydia_table1.csv
```

### 4. Loading the ECDC Dataset with Python

```python
import pandas as pd

df = pd.read_csv("data/raw/ecdc_chlamydia_table1.csv")

print("Dataset dimensions:")
print(df.shape)

print("\nFirst five observations:")
print(df.head())

print("\nColumn names:")
print(df.columns.tolist())
```

Result:

```text
Dataset dimensions:
(30, 5)
```

### 5. Preliminary ECDC Data Validation

```python
import pandas as pd

df = pd.read_csv("data/raw/ecdc_chlamydia_table1.csv")

print("Total countries:", len(df))
print("Unique countries:", df["country"].nunique())

rates = pd.to_numeric(df["rate_2024"], errors="coerce")
cases = pd.to_numeric(df["cases_2024"], errors="coerce")

print("Countries with valid 2024 rates:", rates.notna().sum())
print("Countries with missing 2024 rates:", rates.isna().sum())
print("Total reported cases in 2024:", int(cases.sum()))
```

Results:

```text
Total countries: 30
Unique countries: 30
Countries with valid 2024 rates: 24
Countries with missing 2024 rates: 6
Total reported cases in 2024: 213443
```

### 6. Automated Eurostat Downloads

```bash
python scripts/download_eurostat.py
ls -lh data/raw/
```

All three Eurostat API requests completed successfully.

### 7. JSON-stat Dataset Inspection

```python
import json
from pathlib import Path

for path in sorted(Path("data/raw").glob("eurostat_*.json")):
    with path.open() as file:
        data = json.load(file)

    print("\nFile:", path.name)
    print("Dataset:", data["label"])
    print("Dimensions:", data["id"])
    print("Dimension sizes:", data["size"])
    print("Available observations:", len(data["value"]))
    print("Years:", data["dimension"]["time"]["category"]["index"])
```

### 8. Raw Data Integrity Verification

```bash
shasum -a 256 data/raw/*.pdf data/raw/*.csv data/raw/*.json

shasum -a 256 data/raw/*.pdf data/raw/*.csv data/raw/*.json > data/raw/SHA256SUMS.txt

shasum -a 256 -c data/raw/SHA256SUMS.txt
```

Results:

```text
data/raw/ecdc_chlamydia_2024.pdf: OK
data/raw/ecdc_chlamydia_table1.csv: OK
data/raw/eurostat_gdp_per_capita.json: OK
data/raw/eurostat_health_expenditure_pct_gdp.json: OK
data/raw/eurostat_health_expenditure_per_capita.json: OK
```

### 9. Country Identifier Harmonisation

```bash
mkdir -p data/reference
wc -l data/reference/country_codes.csv
```

A reference CSV was created to match ECDC country names
with Eurostat geographical codes.

### 10. Data Coverage Analysis

```bash
python scripts/check_coverage.py
```

Results:

- 2023: 23 complete country observations.
- 2024: 22 complete country observations.
- Preliminary selected analysis year: 2023.

### 11. Configuration Validation

```bash
python -m json.tool config.json
python -m json.tool config.json > /dev/null && echo "Configuration valid"
```

Result:

```text
Configuration valid
```

### 12. Error Encountered and Troubleshooting

During final validation, several FileNotFoundError messages
occurred because commands were executed from the parent
Git repository directory instead of the personal project
directory.

The affected files were:

- config.json
- data/raw/SHA256SUMS.txt
- scripts/check_coverage.py

The problem was resolved by changing the working directory:

```bash
cd ~/2026_FF_Student_Projects/Pauli_Ahmetzeki
source .venv/bin/activate
pwd
```

All validation commands subsequently completed successfully.

This demonstrated the importance of relative paths and
the current working directory when executing scripts.

### 13. Git Validation

```bash
git diff --check
git status --short
grep -n "Day 2" README.md
```

No whitespace errors were reported by git diff --check.
The Day 2 documentation was confirmed to be present in
the personal project README.

### 14. Source Code Snapshots

The following sections preserve the Python scripts and
configuration files as they existed at the end of Day 2.

These are historical development snapshots. The actual
files in the project directories remain the authoritative
executable versions.


#### `scripts/download_eurostat.py`

```python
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
    output_path.write_bytes(response.content)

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

```

#### `scripts/eurostat_utils.py`

```python
import json
from itertools import product

import pandas as pd


def read_eurostat(path, value_name):
    """Convert a Eurostat JSON-stat dataset into a pandas table."""

    with open(path, encoding="utf-8") as file:
        data = json.load(file)

    dimensions = data["id"]
    categories = []

    for dimension in dimensions:
        index = data["dimension"][dimension]["category"]["index"]

        if isinstance(index, dict):
            codes = sorted(index, key=index.get)
        else:
            codes = index

        categories.append(codes)

    values = data["value"]
    rows = []

    for position, combination in enumerate(product(*categories)):
        row = dict(zip(dimensions, combination))

        if isinstance(values, dict):
            row[value_name] = values.get(str(position))
        else:
            row[value_name] = values[position]

        rows.append(row)

    df = pd.DataFrame(rows)

    df = df.rename(columns={"time": "year"})
    df["year"] = df["year"].astype(int)
    df[value_name] = pd.to_numeric(
        df[value_name], errors="coerce"
    )

    return df[["geo", "year", value_name]]

```

#### `scripts/check_coverage.py`

```python
from pathlib import Path

import pandas as pd

from eurostat_utils import read_eurostat

# Project directories
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"

# Load ECDC data and country mapping
ecdc = pd.read_csv(RAW / "ecdc_chlamydia_table1.csv")

countries = pd.read_csv(
    ROOT / "data/reference/country_codes.csv"
)

ecdc = ecdc.merge(
    countries,
    on="country",
    how="left",
    validate="one_to_one"
)

assert ecdc["geo"].notna().all(), "Unmatched country codes"

# Load Eurostat datasets
health_pct = read_eurostat(
    RAW / "eurostat_health_expenditure_pct_gdp.json",
    "health_pct_gdp"
)

health_capita = read_eurostat(
    RAW / "eurostat_health_expenditure_per_capita.json",
    "health_eur_capita"
)

gdp = read_eurostat(
    RAW / "eurostat_gdp_per_capita.json",
    "gdp_eur_capita"
)

# Compare the two candidate years
for year in [2023, 2024]:

    print("\n" + "=" * 50)
    print("ANALYSIS YEAR:", year)
    print("=" * 50)

    df = ecdc[["country", "geo", f"rate_{year}"]].copy()

    df = df.rename(
        columns={f"rate_{year}": "chlamydia_rate"}
    )

    df["chlamydia_rate"] = pd.to_numeric(
        df["chlamydia_rate"], errors="coerce"
    )

    df["year"] = year

    for dataset in [health_pct, health_capita, gdp]:
        df = df.merge(
            dataset,
            on=["geo", "year"],
            how="left",
            validate="one_to_one"
        )

    variables = [
        "chlamydia_rate",
        "health_pct_gdp",
        "health_eur_capita",
        "gdp_eur_capita"
    ]

    print("Total EU/EEA countries:", len(df))

    print("\nAvailable observations:")
    print(df[variables].notna().sum())

    complete = df.dropna(subset=variables)

    print("\nCountries with all variables:", len(complete))

    print("\nCountries with incomplete data:")

    incomplete = df[df[variables].isna().any(axis=1)]

    print(
        incomplete[["country"] + variables]
        .to_string(index=False)
    )

    print("\nCountries with complete data:")
    print(", ".join(complete["country"]))

    print("\nLithuania — example observation:")
    print(
        df[df["geo"] == "LT"]
        .to_string(index=False)
    )

```

#### config.json

```json
{
    "project_name": "Chlamydia and Healthcare Expenditure",
    "geographical_scope": "EU/EEA",
    "analysis_year": 2023,
    "candidate_years": [2023, 2024],
    "disease": "Chlamydia",
    "primary_exposure": "health_pct_gdp",
    "secondary_exposures": [
        "health_eur_capita",
        "gdp_eur_capita"
    ],
    "outcome": "chlamydia_rate",
    "missing_data_strategy": "complete_case",
    "raw_data_directory": "data/raw",
    "reference_data_directory": "data/reference",
    "processed_data_directory": "data/processed",
    "results_directory": "results",
    "figures_directory": "results/figures"
}

```

#### Country Code Reference Table

```csv
country,geo
Austria,AT
Belgium,BE
Bulgaria,BG
Croatia,HR
Cyprus,CY
Czechia,CZ
Denmark,DK
Estonia,EE
Finland,FI
France,FR
Germany,DE
Greece,EL
Hungary,HU
Iceland,IS
Ireland,IE
Italy,IT
Latvia,LV
Liechtenstein,LI
Lithuania,LT
Luxembourg,LU
Malta,MT
Netherlands,NL
Norway,NO
Poland,PL
Portugal,PT
Romania,RO
Slovakia,SK
Slovenia,SI
Spain,ES
Sweden,SE

```

#### Transcribed ECDC Dataset

```csv
country,cases_2023,rate_2023,cases_2024,rate_2024
Austria,NDR,NRC,NDR,NRC
Belgium,10179,NRC,10343,NRC
Bulgaria,40,0.6,151,2.3
Croatia,147,3.8,138,3.6
Cyprus,32,3.4,22,2.3
Czechia,NDR,NRC,NDR,NRC
Denmark,37111,625.5,29946,502.3
Estonia,989,72.4,810,58.9
Finland,17542,315.3,14486,258.5
France,19122,NRC,22231,NRC
Germany,NDR,NRC,NDR,NRC
Greece,96,0.9,101,1.0
Hungary,677,7.1,806,8.4
Iceland,1933,498.5,1876,489.1
Ireland,12898,244.7,11271,210.6
Italy,873,1.5,1795,3.0
Latvia,1168,62.0,941,50.3
Liechtenstein,38,95.8,27,67.5
Lithuania,260,9.1,413,14.3
Luxembourg,1636,247.6,1412,210.1
Malta,429,79.1,510,90.5
Netherlands,24048,NRC,20174,NRC
Norway,28137,512.6,23100,416.2
Poland,909,2.5,1074,2.9
Portugal,1714,16.3,1955,18.4
Romania,24,0.1,24,0.1
Slovakia,1038,19.1,1041,19.2
Slovenia,464,21.9,487,22.9
Spain,36967,78.8,41978,86.3
Sweden,32317,307.2,26331,249.5

```

#### SHA-256 Checksums

```text
9673da54ec9403c758cc231a33f7dac8fca3863448f4118f849ba10739f6b217  data/raw/ecdc_chlamydia_2024.pdf
91d3d3b9b901c4ea995dcbc52fe93bb98fd5137f4f913a38e89f4dbcbe85f6f6  data/raw/ecdc_chlamydia_table1.csv
cbab09ab0dd7897dfc0c657717921cd1819fe981f9df8163124de84c45d2f450  data/raw/eurostat_gdp_per_capita.json
c1c369676783dd6899efae614b1ecb7357a414cbefaafd6f2daf2e6fb8e02e19  data/raw/eurostat_health_expenditure_pct_gdp.json
29bd534c8f513ccb5fbde5ea225b587b622b6f3fea06fda097238fe6a6e87727  data/raw/eurostat_health_expenditure_per_capita.json

```

---

## Data Attribution and Reuse Conditions

### ECDC

Source: European Centre for Disease Prevention and Control.

Chlamydia – Annual Epidemiological Report for 2024.

Data provided by ECDC based on data reported by EU/EEA Member States.

Original publication:
https://www.ecdc.europa.eu/en/publications-data/chlamydia-annual-epidemiological-report-2024

Accessed: 4 December 2026.

The original PDF is preserved without modification.
Selected observations from Table 1 were manually
transcribed into CSV format.

ECDC intellectual property policy:
https://www.ecdc.europa.eu/en/ecdc-intellectual-property-notices

Creative Commons Attribution 4.0:
https://creativecommons.org/licenses/by/4.0/

Reuse is subject to applicable source-specific conditions
and third-party copyright restrictions.

### Eurostat

Source: European Commission, Eurostat.

Datasets:

- tps00207: Total health care expenditure.
- nama_10_pc: GDP and main components per capita.

Original API responses are preserved without modification.
Subsequent processing, filtering and merging are performed
by the project author.

Eurostat copyright and reuse policy:
https://ec.europa.eu/eurostat/help/copyright-notice

### Disclaimer

This is an independent educational project.

The data providers are not responsible for the author's
data processing, statistical analysis, interpretations
or conclusions.

The project does not represent the official views of
ECDC, Eurostat, CERN or Vilnius University.

Third-party source materials remain subject to their
respective copyright and reuse conditions.

