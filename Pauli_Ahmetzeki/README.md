# Chlamydia Notification Rates and Healthcare Expenditure Across EU/EEA Countries

## Contents

- [Project information](#1-project-information)
- [Research questions](#3-research-questions)
- [Data sources](#4-data-sources)
- [Project structure](#7-project-structure)
- [Environment setup](#8-environment-setup)
- [Reproducibility and automation](#9-reproducibility-and-automation)
- [Development log](#11-development-log)
- [Data attribution and reuse conditions](#12-data-attribution-and-reuse-conditions)
- [Project status](#13-project-status)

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

Is there an association between healthcare expenditure as a percentage of GDP and reported chlamydia notification rates across EU/EEA countries?

### Secondary research questions

- Is healthcare expenditure per capita associated with reported chlamydia notification rates?

- How do reported chlamydia notification rates differ between EU/EEA countries?
- Is GDP per capita associated with reported chlamydia notification rates?
- What limitations should be considered when interpreting international differences in reported notification rates?

## 4. Data sources

| Data | Source | Status |
|---|---|---|
| Chlamydia notification rates | European Centre for Disease Prevention and Control (ECDC) | Collected; transcription validated |
| Healthcare expenditure | Eurostat | Collected; integrity and coverage checked; quality flags pending |
| GDP per capita | Eurostat | Collected; integrity and coverage checked; quality flags pending |

The selected primary analysis year is 2023, following coverage comparison with 2024. The supplementary 2024 analysis remains pending.

## 5. Analysis methodology and workflow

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
│   ├── reference/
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
- `data/reference/`: Country code mapping and Norwegian investigation snapshot.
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

### Day 1 — Project setup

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
- Healthcare expenditure per capita was selected as the preliminary primary explanatory variable (superseded on Day 2 by expenditure as a percentage of GDP).
- GDP per capita will be considered as a secondary explanatory variable.
- The analysis year remains undecided until the datasets are examined.
- Raw datasets will be preserved without modification.
- Generated outputs will be separated from original data.

**Next steps:**

- Identify and examine official ECDC and Eurostat datasets.
- Determine a comparable analysis year.
- Download and document the original datasets.
- Begin exploratory data analysis.

---

### Day 2 – Data Collection and Preliminary Validation


#### Objectives

- Collect official epidemiological and economic datasets.
- Preserve original source files.
- Establish reproducible data retrieval methods.
- Verify data integrity using SHA-256 checksums.
- Harmonise country identifiers.
- Compare data availability for 2023 and 2024.
- Select a preliminary analysis year.

#### Updated Research Question

What is the association between current healthcare expenditure
as a percentage of GDP and reported chlamydia notification
rates across EU/EEA countries in 2023?

Secondary exploratory analyses will examine healthcare
expenditure per capita and GDP per capita.

This updated research question supersedes the preliminary
research question described in the Day 1 documentation.

#### Data Sources

All source files were collected during Day 2.

##### ECDC

European Centre for Disease Prevention and Control.

Chlamydia – Annual Epidemiological Report for 2024.

Source:
https://www.ecdc.europa.eu/en/publications-data/chlamydia-annual-epidemiological-report-2024

The original PDF report is preserved as:

`data/raw/ecdc_chlamydia_2024.pdf`

Country-level case counts and notification rates for 2023
and 2024 were manually transcribed from Table 1 into:

`data/raw/ecdc_chlamydia_table1.csv`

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

##### Eurostat – Healthcare Expenditure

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

##### Eurostat – GDP per Capita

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

`data/raw/eurostat_gdp_per_capita.json`

GDP per capita is expressed in nominal euros at current
prices and is not adjusted for purchasing power.

#### Automated Data Retrieval

The following Python script retrieves Eurostat datasets
through the official Eurostat Statistics API:

`scripts/download_eurostat.py`

The script uses the requests library and a reusable
download function.

Original JSON-stat responses are preserved without
modification.

The final analysis pipeline will use the saved source files
rather than automatically downloading updated datasets,
because Eurostat may revise historical observations.

#### Data Integrity

SHA-256 checksums were generated for all five source files
and saved in:

`data/raw/SHA256SUMS.txt`

Verification command, executed from the project directory:

    shasum -a 256 -c data/raw/SHA256SUMS.txt

All five files passed the initial integrity verification.

Checksums verify file integrity but do not establish the
scientific accuracy of the original or transcribed data.

#### Country Harmonisation

A reference table was created:

`data/reference/country_codes.csv`

This table maps the names of all 30 EU/EEA countries to
their Eurostat geographical identifiers.

Eurostat uses EL for Greece instead of GR.

#### Reusable Data Processing Function

The following module was created:

`scripts/eurostat_utils.py`

It converts Eurostat JSON-stat responses into pandas
DataFrames containing geographical codes, years and
numerical observations.

#### Preliminary Data Availability Analysis

The following script compares data availability:

`scripts/check_coverage.py`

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

#### Preliminary Analysis Year Selection

2023 was selected because it provides the largest
complete-case sample among the two candidate years.

The selection was based on data availability rather than
observed statistical associations.

The 2024 source data will be retained for potential
supplementary analysis.

#### Preliminary Methodological Decisions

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

#### Preliminary Country Exclusions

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

#### Methodological Limitations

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

#### Day 2 Technical Achievements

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

#### Updated Directory Structure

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

#### Outstanding Quality-Control Tasks

- Verify individual ECDC transcription values.
- Investigate missing Norwegian healthcare expenditure.
- Verify dataset reuse and redistribution conditions.
- Confirm the final analytical sample.

#### Next Steps – Day 3

- Resolve outstanding source verification tasks.
- Clean and standardise the datasets.
- Implement configuration-based data processing.
- Merge the epidemiological and economic datasets.
- Document missing observations and exclusions.
- Generate processed analytical CSV files.
- Implement data validation checks.

---

#### Technical Implementation Log

This section documents the commands, code and technical
procedures used during Day 2 of project development.

##### 1. Python Environment Verification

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

##### 2. ECDC Report Download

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

##### 3. CSV Inspection

After manually transcribing Table 1 from the ECDC report,
the resulting CSV file was inspected using:

```bash
head -n 6 data/raw/ecdc_chlamydia_table1.csv
tail -n 5 data/raw/ecdc_chlamydia_table1.csv
wc -l data/raw/ecdc_chlamydia_table1.csv
```

##### 4. Loading the ECDC Dataset with Python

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

##### 5. Preliminary ECDC Data Validation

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

##### 6. Automated Eurostat Downloads

```bash
python scripts/download_eurostat.py
ls -lh data/raw/
```

All three Eurostat API requests completed successfully.

##### 7. JSON-stat Dataset Inspection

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

##### 8. Raw Data Integrity Verification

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

##### 9. Country Identifier Harmonisation

```bash
mkdir -p data/reference
wc -l data/reference/country_codes.csv
```

A reference CSV was created to match ECDC country names
with Eurostat geographical codes.

##### 10. Data Coverage Analysis

```bash
python scripts/check_coverage.py
```

Results:

- 2023: 23 complete country observations.
- 2024: 22 complete country observations.
- Preliminary selected analysis year: 2023.

##### 11. Configuration Validation

```bash
python -m json.tool config.json
python -m json.tool config.json > /dev/null && echo "Configuration valid"
```

Result:

```text
Configuration valid
```

##### 12. Error Encountered and Troubleshooting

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

##### 13. Git Validation

```bash
git diff --check
git status --short
grep -n "Day 2" README.md
```

No whitespace errors were reported by git diff --check.
The Day 2 documentation was confirmed to be present in
the personal project README.

##### 14. Source Code Snapshots

The following sections preserve the Python scripts and
configuration files as they existed at the end of Day 2.

These are historical development snapshots. The actual
files in the project directories remain the authoritative
executable versions.


<details>
<summary>scripts/download_eurostat.py</summary>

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

</details>

<details>
<summary>scripts/eurostat_utils.py</summary>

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

</details>

<details>
<summary>scripts/check_coverage.py</summary>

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

</details>

<details>
<summary>config.json</summary>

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

</details>

<details>
<summary>Country Code Reference Table</summary>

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

</details>

<details>
<summary>Transcribed ECDC Dataset</summary>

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

</details>

<details>
<summary>SHA-256 Checksums</summary>

```text
9673da54ec9403c758cc231a33f7dac8fca3863448f4118f849ba10739f6b217  data/raw/ecdc_chlamydia_2024.pdf
91d3d3b9b901c4ea995dcbc52fe93bb98fd5137f4f913a38e89f4dbcbe85f6f6  data/raw/ecdc_chlamydia_table1.csv
cbab09ab0dd7897dfc0c657717921cd1819fe981f9df8163124de84c45d2f450  data/raw/eurostat_gdp_per_capita.json
c1c369676783dd6899efae614b1ecb7357a414cbefaafd6f2daf2e6fb8e02e19  data/raw/eurostat_health_expenditure_pct_gdp.json
29bd534c8f513ccb5fbde5ea225b587b622b6f3fea06fda097238fe6a6e87727  data/raw/eurostat_health_expenditure_per_capita.json

```

</details>

---

### Day 3 – Data Cleaning, Validation and Merging

#### Objectives

- Configure Visual Studio Code as the primary development environment.
- Verify the existing Python environment and project files.
- Validate the epidemiological data against the original ECDC publication.
- Investigate missing healthcare expenditure observations.
- Clean and standardise the source datasets.
- Merge datasets using country identifiers and observation years.
- Generate analytical datasets and document excluded observations.
- Introduce automated data validation.

#### 1. Development Environment

Visual Studio Code was selected as the primary development environment for Python programming, file management, Markdown documentation and Git operations.

##### Editor extensions

- Python (Microsoft): https://marketplace.visualstudio.com/items?itemName=ms-python.python
- Pylance (Microsoft): https://marketplace.visualstudio.com/items?itemName=ms-python.vscode-pylance
- Rainbow CSV (mechatroner): https://marketplace.visualstudio.com/items?itemName=mechatroner.rainbow-csv

These are development tools and are not runtime dependencies of the analysis.

##### Opening the project

```bash
cd ~/2026_FF_Student_Projects/Pauli_Ahmetzeki
code .
```

##### Python environment verification

```bash
pwd
source .venv/bin/activate
which python
python --version
python -c "import pandas, numpy, matplotlib, scipy, requests, pytest; print('All libraries work!')"
```

##### Initial repository and data validation

```bash
git status
git log --oneline -3
shasum -a 256 -c data/raw/SHA256SUMS.txt
python -m json.tool config.json
```

#### 2. Documentation Convention

Development progress is organised using sequential day numbers rather than exact development dates. Scientific observation years, publication years and relevant source metadata are retained.

The README records the commands, Python code, data sources, references, methodological decisions, validation results and troubleshooting procedures used throughout the project.

#### 3. README Formatting and Organisation

The project documentation was reorganised to improve
readability and maintain a consistent Markdown structure.

Changes included:

- Standardised heading hierarchy.
- Grouped development activities by day number.
- Introduced collapsible sections for lengthy code snapshots.
- Updated the research question and project status.
- Preserved existing code, data snapshots and source references.
- Verified the corrected Markdown using Visual Studio Code preview.

The README backup was created using:

```bash
cp README.md ~/README_day3_backup.md
```

#### 4. Initial Source Data Verification

The working environment and raw data integrity were
checked using:

```bash
pwd
which python
python --version
git status --short
shasum -a 256 -c data/raw/SHA256SUMS.txt
```

SHA-256 checksums establish file integrity but do not
independently establish scientific data accuracy.

##### ECDC Dataset Inspection

Source files:

- `data/raw/ecdc_chlamydia_2024.pdf`
- `data/raw/ecdc_chlamydia_table1.csv`

Original publication:

https://www.ecdc.europa.eu/en/publications-data/chlamydia-annual-epidemiological-report-2024

The manually transcribed CSV contains country-level case
counts and notification rates for 2023 and 2024.

The dataset was inspected using:

```bash
python -c "import pandas as pd; df = pd.read_csv('data/raw/ecdc_chlamydia_table1.csv'); print(df.to_string(index=False))"
```

The raw data directory was opened using:

```bash
open data/raw
```

Independent verification against the original publication
is required before finalising the analytical dataset.

##### ECDC Source Verification Results

The original ECDC PDF and manually transcribed CSV
were independently compared during Day 3.

Reference:

European Centre for Disease Prevention and Control.
Chlamydia. In: ECDC. Annual Epidemiological Report
for 2024. Stockholm: ECDC; 2026.

Source publication:

https://www.ecdc.europa.eu/en/publications-data/chlamydia-annual-epidemiological-report-2024

Source location: Table 1, page 3.

The PDF table was extracted as layout-preserving text
using pdftotext and compared programmatically against
the uploaded CSV using Python.

| Validation criterion | Result |
|---|---:|
| Country names matched | 30/30 |
| Observation fields compared | 120 |
| Matching observation fields | 120 |
| Transcription errors | 0 |
| Transcription accuracy | 100% |
| Uploaded source file checksums | Matched |

| Variable | 2023 | 2024 |
|---|---:|---:|
| Countries reporting cases | 27 | 27 |
| Available notification rates | 24 | 24 |
| Missing notification rates | 6 | 6 |
| Total reported cases | 230788 | 213443 |

No modifications to the original ECDC source files
or their SHA-256 checksums were required.

##### Missing-Data Interpretation

The original publication confirms:

- NDR: No data reported.
- NRC: No rate calculated.

Austria, Czechia and Germany did not provide
chlamydia surveillance data.

Belgium, France and the Netherlands reported
sentinel surveillance data, but national notification
rates were not calculated because population
denominators were unavailable.

These reasons will be distinguished in the country
exclusion documentation.

Italy changed from sentinel surveillance to national
coverage in 2023. Observations from 2023 onward
should not be directly compared with earlier years.

##### ECDC Reuse Conditions

The copyright notice on page 1 states:

"© European Centre for Disease Prevention and Control,
2026. Reproduction is authorised, provided the source
is acknowledged."

The original publication and extracted data are
attributed to ECDC. Applicable third-party restrictions
remain respected.

##### Repository Housekeeping

An untracked README backup was identified in the
parent course repository.

The backup was moved outside the repository using:

```bash
mv ../README_day3_backup.md ~/README_day3_original_backup.md
git status --short
```

##### Automated ECDC Validation

A new Python script was prepared:

`scripts/validate_ecdc.py`

The script checks:

- Expected dataset columns.
- Number of countries.
- Unique country identifiers.
- Missing-data indicators.
- Non-negative numerical observations.
- Integer case counts.
- Expected data coverage.
- Agreement with published total case counts.

Execution command:

```bash
python scripts/validate_ecdc.py
```

The script provides repeatable structural and aggregate
validation of the saved ECDC dataset.

##### Automated ECDC Validation Results

The validation script was executed successfully using:

```bash
python scripts/validate_ecdc.py
```

Actual terminal output:

```text
ECDC SOURCE DATA VALIDATION
==================================================

Year: 2023
Countries: 30
Countries reporting cases: 27
Available notification rates: 24
Missing notification rates: 6
Total reported cases: 230788
Validation: PASSED

Year: 2024
Countries: 30
Countries reporting cases: 27
Available notification rates: 24
Missing notification rates: 6
Total reported cases: 213443
Validation: PASSED

All ECDC validation checks passed.
```

The automated validation confirmed that the saved
epidemiological dataset satisfies the expected structural,
numerical and aggregate validation criteria.

No changes to the ECDC source dataset were required.
<details>
<summary>Day 3 source code: scripts/validate_ecdc.py</summary>

```python

from pathlib import Path

import pandas as pd


# Locate the project and source dataset
ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "data/raw/ecdc_chlamydia_table1.csv"

# Load the CSV while preserving missing-data indicators
df = pd.read_csv(SOURCE, dtype=str, keep_default_na=False)

# Expected structure of the source dataset
expected_columns = [
    "country",
    "cases_2023",
    "rate_2023",
    "cases_2024",
    "rate_2024"
]

assert df.columns.tolist() == expected_columns, (
    "Unexpected dataset columns"
)

assert len(df) == 30, "Expected 30 countries"
assert df["country"].nunique() == 30, (
    "Duplicate country names detected"
)

assert df["country"].str.strip().ne("").all(), (
    "Empty country name detected"
)

# Reference totals independently verified against
# ECDC Annual Epidemiological Report for 2024,
# Table 1, page 3.
expected_totals = {
    2023: 230788,
    2024: 213443
}

print("ECDC SOURCE DATA VALIDATION")
print("=" * 50)

for year in [2023, 2024]:

    raw_cases = df[f"cases_{year}"]
    raw_rates = df[f"rate_{year}"]

    # Convert numerical observations while preserving
    # missing observations as NaN.
    cases = pd.to_numeric(raw_cases, errors="coerce")
    rates = pd.to_numeric(raw_rates, errors="coerce")

    # Check that non-numerical values are recognised
    # missing-data indicators.
    assert raw_cases[cases.isna()].eq("NDR").all(), (
        f"Unexpected case-count indicator in {year}"
    )

    assert raw_rates[rates.isna()].eq("NRC").all(), (
        f"Unexpected rate indicator in {year}"
    )

    # Validate numerical observations
    assert (cases.dropna() >= 0).all(), (
        f"Negative case count in {year}"
    )

    assert (cases.dropna() % 1 == 0).all(), (
        f"Non-integer case count in {year}"
    )

    assert (rates.dropna() >= 0).all(), (
        f"Negative notification rate in {year}"
    )

    # Check expected coverage
    assert cases.notna().sum() == 27
    assert rates.notna().sum() == 24

    # Compare total cases against the original report
    assert cases.sum() == expected_totals[year], (
        f"Case total does not match ECDC in {year}"
    )

    print(f"\nYear: {year}")
    print("Countries:", len(df))
    print("Countries reporting cases:", cases.notna().sum())
    print("Available notification rates:", rates.notna().sum())
    print("Missing notification rates:", rates.isna().sum())
    print("Total reported cases:", int(cases.sum()))
    print("Validation: PASSED")

print("\nAll ECDC validation checks passed.")
```

</details>

#### 5. Investigation of Missing Norwegian Healthcare Expenditure

The preliminary coverage analysis identified missing
Norwegian healthcare expenditure observations in the
saved Eurostat tps00207 dataset.

Norway has available chlamydia notification rates and
GDP per capita observations. Its exclusion could affect
the exploratory statistical analysis.

An alternative Eurostat dataset was investigated:

- Dataset code: `hlth_sha11_hc`
- Dataset: Healthcare expenditure by function
- Geographical identifier: NO
- Candidate observation years: 2023 and 2024
- Requested units: PC_GDP and EUR_HAB

##### References

Existing Eurostat dataset:

https://ec.europa.eu/eurostat/databrowser/view/tps00207/default/table?lang=en

Alternative Eurostat dataset:

https://ec.europa.eu/eurostat/databrowser/view/hlth_sha11_hc/default/table?lang=en

Eurostat API documentation:

https://ec.europa.eu/eurostat/web/user-guides/data-browser/api-data-access

##### Investigation Script

A separate investigation script was prepared:

`scripts/investigate_norway.py`

Execution command:

```bash
python scripts/investigate_norway.py
```

The script requests Norwegian healthcare expenditure
observations and inspects the dataset dimensions,
available values and statistical status flags.

The investigation response is saved separately as:

`data/reference/eurostat_norway_investigation.json`

The original Day 2 source datasets are not overwritten.

##### Methodological Decision

Alternative observations will only be incorporated
if their definitions, measurement units, reference years
and statistical methodology are sufficiently comparable.

Increasing the analytical sample size is not sufficient
justification for combining incompatible datasets.

##### Investigation Results

The alternative Eurostat dataset was successfully queried
during Day 3.

The API returned HTTP status 200, confirming that the
request was successfully processed.

Exact API request:

https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/hlth_sha11_hc?lang=EN&freq=A&geo=NO&icha11_hc=TOT_HC&unit=PC_GDP&unit=EUR_HAB&time=2023&time=2024

| Parameter | Result |
|---|---|
| Dataset | hlth_sha11_hc |
| Dataset label | Health care expenditure by function |
| Expenditure category | Current health care expenditure (CHE) |
| Country | Norway |
| Observation years | 2023 and 2024 |
| Measurement units | EUR_HAB and PC_GDP |
| HTTP status | 200 |
| Potential observations | 4 |
| Available observations | 0 |

The response contained the following dimensions:

```text
['freq', 'unit', 'icha11_hc', 'geo', 'time']
```

Dimension sizes:

```text
[1, 2, 1, 1, 2]
```

Returned observations:

```json
{}
```

Returned observation status flags:

```json
{}
```

The original API response was preserved in:

`data/reference/eurostat_norway_investigation.json`

The absence of numerical observations was interpreted
as missing data, not zero healthcare expenditure.

##### Final Data Selection Decision

The original Eurostat tps00207 dataset was retained.

Norway was excluded from the primary complete-case
analysis because healthcare expenditure observations
were unavailable in both investigated Eurostat responses.

Alternative statistical providers were not incorporated
in order to maintain a consistent source and avoid
introducing unverified methodological differences.

This does not establish that Norwegian healthcare
expenditure data are unavailable from all statistical
providers.

The decision was based on data availability before
performing correlation analysis.

##### Analytical Sample

| Parameter | Value |
|---|---:|
| Target EU/EEA countries | 30 |
| Included countries | 23 |
| Excluded countries | 7 |
| Complete-case coverage | 76.7% |
| Primary analysis year | 2023 |

Countries excluded because no chlamydia data were reported:

- Austria
- Czechia
- Germany

Countries excluded because notification rates were not calculated:

- Belgium
- France
- Netherlands

Country excluded because healthcare expenditure was missing:

- Norway

The original configuration and Day 2 raw datasets
were retained without modification.

<details>
<summary>Day 3 source code: scripts/investigate_norway.py</summary>

```python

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
```

</details>

#### 6. Data Cleaning and Merging

A configuration-driven data-cleaning pipeline was
implemented during Day 3.

Script:

`scripts/clean_data.py`

##### Input Files

| File | Purpose |
|---|---|
| config.json | Analysis configuration |
| data/raw/ecdc_chlamydia_table1.csv | Chlamydia observations |
| data/reference/country_codes.csv | Country code harmonisation |
| data/raw/eurostat_health_expenditure_pct_gdp.json | Healthcare expenditure as percentage of GDP |
| data/raw/eurostat_health_expenditure_per_capita.json | Healthcare expenditure per inhabitant |
| data/raw/eurostat_gdp_per_capita.json | GDP per inhabitant |
| scripts/eurostat_utils.py | Eurostat JSON-stat conversion |

##### Processing Methodology

The cleaning pipeline performs the following operations:

1. Loads the project configuration.
2. Selects the configured observation year.
3. Loads the original ECDC CSV.
4. Preserves original missing-data indicators.
5. Converts numerical observations to numerical data types.
6. Harmonises country names using Eurostat geographical codes.
7. Loads the three Eurostat economic datasets.
8. Merges observations by geographical code and year.
9. Preserves all 30 target countries using left joins.
10. Identifies and records missing-data reasons.
11. Applies complete-case selection.
12. Validates the resulting datasets.
13. Sorts observations alphabetically by country.
14. Exports three processed CSV files.

The original raw datasets are not modified.

##### Missing-Data Strategy

Complete-case analysis was selected.

Countries must have available observations for all
four configured analytical variables:

- chlamydia_rate
- health_pct_gdp
- health_eur_capita
- gdp_eur_capita

Missing observations are not replaced with zero,
estimated or imputed.

Original missing-data indicators are preserved in
the full merged dataset and exclusion report.

##### Execution Commands

```bash
python scripts/clean_data.py
wc -l data/processed/*.csv
git status --short
```

##### Actual Execution Results

```text
DATA CLEANING AND MERGING
==================================================
Analysis year: 2023
ECDC countries loaded: 30
Countries after merging: 30

Available observations:
chlamydia_rate       24
health_pct_gdp       29
health_eur_capita    29
gdp_eur_capita       30
dtype: int64

Total countries: 30
Included countries: 23
Excluded countries: 7
Complete-case coverage: 76.7%

Excluded countries:
    country                                                                  exclusion_reason
    Austria                                                        No chlamydia data reported
    Belgium                                        Chlamydia notification rate not calculated
    Czechia                                                        No chlamydia data reported
     France                                        Chlamydia notification rate not calculated
    Germany                                                        No chlamydia data reported
Netherlands                                        Chlamydia notification rate not calculated
     Norway Missing healthcare expenditure (% GDP); Missing healthcare expenditure per capita

Generated files:
/Users/pauliahmetzeki/2026_FF_Student_Projects/Pauli_Ahmetzeki/data/processed/merged_all_countries.csv
/Users/pauliahmetzeki/2026_FF_Student_Projects/Pauli_Ahmetzeki/data/processed/analysis_dataset.csv
/Users/pauliahmetzeki/2026_FF_Student_Projects/Pauli_Ahmetzeki/data/processed/excluded_countries.csv

Data cleaning completed successfully.
```

##### Generated Files

| Output file | Countries | Description |
|---|---:|---|
| data/processed/merged_all_countries.csv | 30 | Full merged dataset |
| data/processed/analysis_dataset.csv | 23 | Complete-case analytical dataset |
| data/processed/excluded_countries.csv | 7 | Excluded observations and reasons |

##### File Length Verification

```text
      24 data/processed/analysis_dataset.csv
       8 data/processed/excluded_countries.csv
      31 data/processed/merged_all_countries.csv
      63 total
```

Each CSV contains one additional header line.

The observed file lengths match the expected
numbers of country-level observations.

##### Git Working Tree Status

```text
 M README.md
?? data/processed/analysis_dataset.csv
?? data/processed/excluded_countries.csv
?? data/processed/merged_all_countries.csv
?? data/reference/eurostat_norway_investigation.json
?? scripts/clean_data.py
?? scripts/investigate_norway.py
?? scripts/validate_ecdc.py
```

The data-cleaning pipeline was executed successfully.

The generated analytical dataset is ready for
additional automated testing before statistical analysis.

<details>
<summary>Day 3 source code: scripts/clean_data.py</summary>

```python

import json
from pathlib import Path

import pandas as pd

from eurostat_utils import read_eurostat


# --------------------------------------------------
# 1. Locate project files and load configuration
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]

with open(ROOT / "config.json", encoding="utf-8") as file:
    config = json.load(file)

YEAR = config["analysis_year"]

RAW = ROOT / config["raw_data_directory"]
REFERENCE = ROOT / config["reference_data_directory"]
PROCESSED = ROOT / config["processed_data_directory"]

PROCESSED.mkdir(parents=True, exist_ok=True)

variables = [
    config["outcome"],
    config["primary_exposure"],
    *config["secondary_exposures"]
]

print("DATA CLEANING AND MERGING")
print("=" * 50)
print("Analysis year:", YEAR)


# --------------------------------------------------
# 2. Load and clean ECDC data
# --------------------------------------------------

ecdc = pd.read_csv(
    RAW / "ecdc_chlamydia_table1.csv",
    dtype=str,
    keep_default_na=False
)

countries = pd.read_csv(
    REFERENCE / "country_codes.csv"
)

ecdc = ecdc[
    ["country", f"cases_{YEAR}", f"rate_{YEAR}"]
].copy()

ecdc = ecdc.rename(
    columns={
        f"cases_{YEAR}": "chlamydia_cases_raw",
        f"rate_{YEAR}": "chlamydia_rate_raw"
    }
)

# Preserve original missing-data indicators
# and create separate numerical columns.

ecdc["chlamydia_cases"] = pd.to_numeric(
    ecdc["chlamydia_cases_raw"],
    errors="coerce"
)

ecdc["chlamydia_rate"] = pd.to_numeric(
    ecdc["chlamydia_rate_raw"],
    errors="coerce"
)

ecdc["year"] = YEAR

# Match country names to Eurostat identifiers.

ecdc = ecdc.merge(
    countries,
    on="country",
    how="left",
    validate="one_to_one"
)

assert len(ecdc) == 30
assert ecdc["geo"].notna().all()
assert ecdc["geo"].is_unique

print("ECDC countries loaded:", len(ecdc))


# --------------------------------------------------
# 3. Load Eurostat economic datasets
# --------------------------------------------------

health_pct = read_eurostat(
    RAW / "eurostat_health_expenditure_pct_gdp.json",
    "health_pct_gdp"
)

health_capita = read_eurostat(
    RAW / "eurostat_health_expenditure_per_capita.json",
    "health_eur_capita"
)

gdp_capita = read_eurostat(
    RAW / "eurostat_gdp_per_capita.json",
    "gdp_eur_capita"
)

economic_datasets = [
    health_pct,
    health_capita,
    gdp_capita
]


# --------------------------------------------------
# 4. Merge epidemiological and economic data
# --------------------------------------------------

merged = ecdc.copy()

for dataset in economic_datasets:

    merged = merged.merge(
        dataset,
        on=["geo", "year"],
        how="left",
        validate="one_to_one"
    )

assert len(merged) == 30
assert merged["geo"].is_unique
assert merged["year"].eq(YEAR).all()

print("Countries after merging:", len(merged))


# --------------------------------------------------
# 5. Document missing-data reasons
# --------------------------------------------------

def exclusion_reason(row):

    reasons = []

    if pd.isna(row["chlamydia_rate"]):

        if row["chlamydia_cases_raw"] == "NDR":
            reasons.append(
                "No chlamydia data reported"
            )

        elif row["chlamydia_rate_raw"] == "NRC":
            reasons.append(
                "Chlamydia notification rate not calculated"
            )

        else:
            reasons.append(
                "Missing chlamydia notification rate"
            )

    if pd.isna(row["health_pct_gdp"]):
        reasons.append(
            "Missing healthcare expenditure (% GDP)"
        )

    if pd.isna(row["health_eur_capita"]):
        reasons.append(
            "Missing healthcare expenditure per capita"
        )

    if pd.isna(row["gdp_eur_capita"]):
        reasons.append(
            "Missing GDP per capita"
        )

    return "; ".join(reasons)


merged["exclusion_reason"] = merged.apply(
    exclusion_reason,
    axis=1
)


# --------------------------------------------------
# 6. Apply complete-case selection
# --------------------------------------------------

complete_mask = merged[variables].notna().all(axis=1)

merged["included_in_analysis"] = complete_mask

analysis = merged.loc[complete_mask].copy()

excluded = merged.loc[~complete_mask].copy()

# Retain relevant analytical variables.

analysis = analysis[
    [
        "country",
        "geo",
        "year",
        "chlamydia_cases",
        *variables
    ]
]

excluded = excluded[
    [
        "country",
        "geo",
        "year",
        "chlamydia_cases_raw",
        "chlamydia_rate_raw",
        *variables,
        "exclusion_reason"
    ]
]


# --------------------------------------------------
# 7. Validate processed datasets
# --------------------------------------------------

assert len(analysis) + len(excluded) == len(merged)

assert analysis[variables].notna().all().all()

assert not set(analysis["geo"]).intersection(
    excluded["geo"]
)

assert excluded["exclusion_reason"].ne("").all()

for variable in variables:

    assert (analysis[variable] >= 0).all(), (
        f"Negative observation in {variable}"
    )


# --------------------------------------------------
# 8. Save processed datasets
# --------------------------------------------------

merged = merged.sort_values("country")
analysis = analysis.sort_values("country")
excluded = excluded.sort_values("country")

merged.to_csv(
    PROCESSED / "merged_all_countries.csv",
    index=False
)

analysis.to_csv(
    PROCESSED / "analysis_dataset.csv",
    index=False
)

excluded.to_csv(
    PROCESSED / "excluded_countries.csv",
    index=False
)


# --------------------------------------------------
# 9. Print processing summary
# --------------------------------------------------

print("\nAvailable observations:")
print(merged[variables].notna().sum())

print("\nTotal countries:", len(merged))
print("Included countries:", len(analysis))
print("Excluded countries:", len(excluded))

coverage = len(analysis) / len(merged) * 100

print(f"Complete-case coverage: {coverage:.1f}%")

print("\nExcluded countries:")

print(
    excluded[
        ["country", "exclusion_reason"]
    ].to_string(index=False)
)

print("\nGenerated files:")

for filename in [
    "merged_all_countries.csv",
    "analysis_dataset.csv",
    "excluded_countries.csv"
]:

    print(PROCESSED / filename)

print("\nData cleaning completed successfully.")
```

</details>

#### 7. Automated Software Testing

An automated testing framework was implemented using
pytest to verify the functionality and outputs of the
data-processing pipeline.

Test file:

`tests/test_data_pipeline.py`

##### Testing Environment

| Component | Version |
|---|---|
| Operating system | macOS (Darwin) |
| Python | 3.14.7 |
| pytest | 9.2.0 |
| pluggy | 1.7.0 |
| Python environment | .venv |

##### Testing Methodology

A session-scoped pytest fixture executes the ECDC
validation script and data-cleaning pipeline before
loading the regenerated processed datasets.

The tests therefore evaluate newly generated outputs
rather than relying exclusively on previously saved
processed files.

The current Python interpreter is identified using
`sys.executable`, ensuring that subprocesses use the
same Python environment as pytest.

##### Automated Test Cases

| Test | Purpose |
|---|---|
| test_country_counts | Verify expected country counts |
| test_unique_country_codes | Detect duplicate or missing geographical identifiers |
| test_analysis_year | Verify the configured observation year |
| test_required_columns | Confirm required analytical variables |
| test_complete_cases | Confirm absence of missing analytical observations |
| test_non_negative_values | Validate numerical data types and non-negative values |
| test_no_country_overlap | Prevent overlap between included and excluded countries |
| test_all_countries_accounted_for | Ensure no countries are lost during processing |
| test_exclusion_reasons | Verify documented exclusion reasons |
| test_expected_excluded_countries | Verify the expected excluded countries |
| test_lithuania_reference_values | Compare selected observations against reference values |
| test_excluded_observations_are_incomplete | Verify that exclusions correspond to missing observations |

##### Execution Commands

```bash
python -m pytest --version
python -m pytest tests/ -v
```

##### Actual Execution Results

```text
pytest 9.2.0

platform darwin -- Python 3.14.7, pytest-9.2.0, pluggy-1.7.0

collected 12 items

tests/test_data_pipeline.py::test_country_counts PASSED           [  8%]
tests/test_data_pipeline.py::test_unique_country_codes PASSED     [ 16%]
tests/test_data_pipeline.py::test_analysis_year PASSED            [ 25%]
tests/test_data_pipeline.py::test_required_columns PASSED         [ 33%]
tests/test_data_pipeline.py::test_complete_cases PASSED           [ 41%]
tests/test_data_pipeline.py::test_non_negative_values PASSED      [ 50%]
tests/test_data_pipeline.py::test_no_country_overlap PASSED       [ 58%]
tests/test_data_pipeline.py::test_all_countries_accounted_for PASSED [ 66%]
tests/test_data_pipeline.py::test_exclusion_reasons PASSED        [ 75%]
tests/test_data_pipeline.py::test_expected_excluded_countries PASSED [ 83%]
tests/test_data_pipeline.py::test_lithuania_reference_values PASSED [ 91%]
tests/test_data_pipeline.py::test_excluded_observations_are_incomplete PASSED [100%]

========================== 12 passed in 0.84s ===========================
```

##### Testing Summary

| Parameter | Result |
|---|---:|
| Tests collected | 12 |
| Tests passed | 12 |
| Tests failed | 0 |
| Success rate | 100% |
| Execution time | 0.84 seconds |

All initial automated tests passed successfully.

The tests establish that the current data-processing
pipeline satisfies the specified structural and
analytical requirements for the selected 2023 dataset.

The 2024 test expectations have been defined but have
not yet been independently executed.

The current tests do not independently verify every
economic observation against its original publication.

<details>
<summary>Day 3 source code: tests/test_data_pipeline.py</summary>

```python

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
```

</details>

#### 8. Final Analytical Dataset Inspection

The processed analytical dataset was inspected using
pandas following successful automated testing.

##### Inspection Commands

```bash
python -c "import pandas as pd; df = pd.read_csv('data/processed/analysis_dataset.csv'); print(df.to_string(index=False)); df.info()"
```

##### Dataset Structure

| Parameter | Result |
|---|---:|
| Analysis year | 2023 |
| Target countries | 30 |
| Included countries | 23 |
| Excluded countries | 7 |
| Complete-case coverage | 76.7% |
| Dataset columns | 8 |
| Missing analytical observations | 0 |
| Reported DataFrame memory usage | 1.6 KB |

##### Variable Definitions

| Variable | Data type | Definition | Unit |
|---|---|---|---|
| country | str | Country name | Not applicable |
| geo | str | Eurostat geographical identifier | Country code |
| year | int64 | Observation year | Calendar year |
| chlamydia_cases | float64 | Reported confirmed chlamydia cases | Cases |
| chlamydia_rate | float64 | Chlamydia notification rate | Cases per 100,000 population |
| health_pct_gdp | float64 | Current healthcare expenditure relative to GDP | Percentage |
| health_eur_capita | float64 | Current healthcare expenditure per inhabitant | EUR |
| gdp_eur_capita | float64 | Gross domestic product per inhabitant | EUR |

All eight columns contain 23 non-null observations.

Case counts are represented as floating-point numbers
because of numerical conversion in the presence of
missing source observations.

The source validation script confirms that all
available case counts are whole numbers.

##### Complete Analytical Dataset

<details>
<summary>View all 23 country-level observations</summary>

```csv
country,geo,year,chlamydia_cases,chlamydia_rate,health_pct_gdp,health_eur_capita,gdp_eur_capita
Bulgaria,BG,2023,40.0,0.6,7.93,1163.32,14750.0
Croatia,HR,2023,147.0,3.8,6.96,1429.83,20700.0
Cyprus,CY,2023,32.0,3.4,7.77,2630.33,34610.0
Denmark,DK,2023,37111.0,625.5,9.61,6048.96,62760.0
Estonia,EE,2023,989.0,72.4,7.44,2082.00,27940.0
Finland,FI,2023,17542.0,315.3,10.49,5130.83,48900.0
Greece,EL,2023,96.0,0.9,8.41,1819.48,21670.0
Hungary,HU,2023,677.0,7.1,6.40,1314.72,20570.0
Iceland,IS,2023,1933.0,498.5,8.64,6569.40,77170.0
Ireland,IE,2023,12898.0,244.7,6.34,6264.06,98340.0
Italy,IT,2023,873.0,1.5,8.37,3038.98,36310.0
Latvia,LV,2023,1168.0,62.0,7.34,1540.01,20920.0
Liechtenstein,LI,2023,38.0,95.8,5.52,10561.66,185840.0
Lithuania,LT,2023,260.0,9.1,7.27,1880.84,26310.0
Luxembourg,LU,2023,1636.0,247.6,5.59,6887.88,122970.0
Malta,MT,2023,429.0,79.1,8.68,3286.28,37810.0
Poland,PL,2023,909.0,2.5,7.14,1463.08,19980.0
Portugal,PT,2023,1714.0,16.3,9.95,2548.75,25560.0
Romania,RO,2023,24.0,0.1,5.76,971.51,16840.0
Slovakia,SK,2023,1038.0,19.1,7.37,1677.80,22750.0
Slovenia,SI,2023,464.0,21.9,9.32,2814.49,30240.0
Spain,ES,2023,36967.0,78.8,9.22,2857.25,30950.0
Sweden,SE,2023,32317.0,307.2,11.24,5710.29,50490.0
```

</details>

The displayed dataset is a readable transcription of
the inspected terminal output.

The authoritative machine-readable analytical dataset
remains:

`data/processed/analysis_dataset.csv`

##### Final Raw Data Integrity Verification

```bash
shasum -a 256 -c data/raw/SHA256SUMS.txt
```

Actual output:

```text
data/raw/ecdc_chlamydia_2024.pdf: OK
data/raw/ecdc_chlamydia_table1.csv: OK
data/raw/eurostat_gdp_per_capita.json: OK
data/raw/eurostat_health_expenditure_pct_gdp.json: OK
data/raw/eurostat_health_expenditure_per_capita.json: OK
```

All five original source files retained their original
SHA-256 checksums following data processing and testing.

The original Day 2 raw data snapshots were not modified.

#### 9. Final Integrity Verification and Version Control

##### Supporting Investigation Checksum

The Norwegian healthcare expenditure investigation
response was preserved separately from the original
raw analytical datasets.

Commands:

```bash
shasum -a 256 data/reference/eurostat_norway_investigation.json > data/reference/SHA256SUMS.txt

shasum -a 256 -c data/reference/SHA256SUMS.txt
```

Actual verification result:

```text
data/reference/eurostat_norway_investigation.json: OK
```

##### Git Ignore Configuration

The following rule was added to `.gitignore`:

```gitignore
# Automated testing cache
.pytest_cache/
```

This prevents temporary pytest cache files from being
included in version control.

##### Final Pre-Commit Verification

Commands:

```bash
git diff --check
git status --short
python -m pytest tests/ -q
shasum -a 256 -c data/raw/SHA256SUMS.txt
shasum -a 256 -c data/reference/SHA256SUMS.txt
```

Automated testing result:

```text
12 passed in 0.94s
```

All five original raw data files and the additional
Norwegian investigation response passed their
SHA-256 integrity checks.

##### Git Staging

The following commands were executed:

```bash
git add README.md .gitignore
git add scripts/validate_ecdc.py
git add scripts/investigate_norway.py
git add scripts/clean_data.py
git add tests/test_data_pipeline.py
git add data/processed/
git add data/reference/eurostat_norway_investigation.json
git add data/reference/SHA256SUMS.txt
```

Staged changes were inspected using:

```bash
git diff --cached --stat
git diff --cached --check
git status --short
```

##### Day 3 Commit

Command:

```bash
git commit -m "Day 3: Validate source data, build cleaning pipeline and add automated tests"
```

Actual result:

```text
[main 1087bee] Day 3: Validate source data, build cleaning pipeline and add automated tests
11 files changed, 2452 insertions(+), 94 deletions(-)
```

##### GitHub Synchronisation

Commands:

```bash
git pull --rebase origin main
git push origin main
git status
git log --oneline -4
```

The local branch was already up to date before pushing.

The Day 3 commit was successfully pushed to GitHub.

Final repository status:

```text
On branch main
Your branch is up to date with 'origin/main'.

nothing to commit, working tree clean
```

Commit history:

```text
1087bee Day 3: Validate source data, build cleaning pipeline and add automated tests
c94c7b4 Day 2: Collect official datasets and document data acquisition and coverage
87d33f1 Update README by removing project year and start date
9461322 Initialize project structure, environment and documentation
```

##### Repository Relocation Notice

During the GitHub push, the remote server reported
that the repository had moved to:

https://github.com/paulipalipeh/2026_FF_Student_Projects.git

The push nevertheless completed successfully through
the existing repository redirect.

The local origin URL required updating to the new
repository location.

##### Formatting Warnings

Git identified trailing whitespace in README.md and
tests/test_data_pipeline.py, together with an extra
blank line at the end of the testing script.

These warnings did not prevent the commit or affect
the successful execution of the automated tests.

##### Post-Commit Maintenance

The local Git origin URL was updated using:

```bash
git remote set-url origin https://github.com/paulipalipeh/2026_FF_Student_Projects.git
git remote -v
git fetch origin
git status
```

The identified whitespace warnings were corrected
using Visual Studio Code.

These maintenance operations did not change the
scientific methodology, analytical dataset or
statistical observations.

The maintenance commit `27d1834` (Day 3: Complete documentation and resolve formatting warnings) was pushed successfully. The remote URL and clean working tree were confirmed.

### Day 4 — Descriptive Statistical Analysis

#### 1. Objectives

The objective of Day 4 was to transform the cleaned
country-level analytical dataset into interpretable
descriptive statistical results.

The analysis was conducted using the previously
validated complete-case dataset containing 23 EU/EEA
countries for the observation year 2023.

#### 2. Environment Verification

Commands:

```bash
cd ~/2026_FF_Student_Projects/Pauli_Ahmetzeki
source .venv/bin/activate
pwd
which python
python --version
git status
git log --oneline -3
python -m pytest tests/ -q
shasum -a 256 -c data/raw/SHA256SUMS.txt
shasum -a 256 -c data/reference/SHA256SUMS.txt
```

#### 3. Descriptive Statistical Methodology

The following analytical variables were selected:

| Variable | Analytical role |
|---|---|
| chlamydia_rate | Outcome |
| health_pct_gdp | Primary explanatory variable |
| health_eur_capita | Secondary explanatory variable |
| gdp_eur_capita | Additional exploratory explanatory variable |

The following descriptive statistics were calculated:

- Number of observations
- Arithmetic mean
- Median
- Sample standard deviation
- Minimum
- Maximum
- Range
- First quartile
- Third quartile
- Interquartile range
- Sample skewness
- Lower and upper outlier fences

All descriptive statistics were calculated at the
country level without population weighting.

Sample standard deviation was calculated using
n-1 degrees of freedom (ddof=1).

Quartiles were calculated using the default linear
interpolation method in pandas.

Potential outliers were identified using the
1.5 × interquartile range rule.

Lower fence = Q1 - 1.5 × IQR

Upper fence = Q3 + 1.5 × IQR

Potential outliers were flagged but not automatically
excluded from the analytical dataset.

Country rankings were calculated in descending order.
Tied observations received the same minimum rank.

Numerical precision was retained in machine-readable
CSV files. Human-readable reports displayed rounded
values for readability.

#### 4. Descriptive Statistics Implementation

Script:

`scripts/descriptive_statistics.py`

Input files:

- `config.json`
- `data/processed/analysis_dataset.csv`

Generated output files:

- `results/descriptive_statistics.csv`
- `results/country_rankings.csv`
- `results/potential_outliers.csv`
- `results/descriptive_summary.txt`

Execution commands:

```bash
python scripts/descriptive_statistics.py
wc -l results/*.csv
cat results/descriptive_summary.txt
git status --short
```

#### 5. Source Code

<details>
<summary>Day 4 source code: scripts/descriptive_statistics.py</summary>

```python

import json
from pathlib import Path

import pandas as pd


# --------------------------------------------------
# 1. Locate project files and load configuration
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]

with open(ROOT / "config.json", encoding="utf-8") as file:
    config = json.load(file)

YEAR = config["analysis_year"]

PROCESSED = ROOT / config["processed_data_directory"]
RESULTS = ROOT / config["results_directory"]

RESULTS.mkdir(parents=True, exist_ok=True)

VARIABLES = [
    config["outcome"],
    config["primary_exposure"],
    *config["secondary_exposures"]
]

LABELS = {
    "chlamydia_rate": "Chlamydia notification rate",
    "health_pct_gdp": "Healthcare expenditure (% GDP)",
    "health_eur_capita": "Healthcare expenditure per capita",
    "gdp_eur_capita": "GDP per capita"
}

UNITS = {
    "chlamydia_rate": "Notifications per 100,000 population",
    "health_pct_gdp": "% GDP",
    "health_eur_capita": "EUR per inhabitant",
    "gdp_eur_capita": "EUR per inhabitant"
}


# --------------------------------------------------
# 2. Load the analytical dataset
# --------------------------------------------------

df = pd.read_csv(
    PROCESSED / "analysis_dataset.csv"
)

assert df["year"].eq(YEAR).all()
assert df["geo"].is_unique
assert df[VARIABLES].notna().all().all()

print("DESCRIPTIVE STATISTICAL ANALYSIS")
print("=" * 60)
print("Analysis year:", YEAR)
print("Countries included:", len(df))


# --------------------------------------------------
# 3. Calculate descriptive statistics
# --------------------------------------------------

summary_rows = []

for variable in VARIABLES:

    values = df[variable]

    q1 = values.quantile(0.25)
    q3 = values.quantile(0.75)

    iqr = q3 - q1

    lower_fence = q1 - 1.5 * iqr
    upper_fence = q3 + 1.5 * iqr

    summary_rows.append({
        "variable": variable,
        "label": LABELS[variable],
        "unit": UNITS[variable],
        "n": values.count(),
        "mean": values.mean(),
        "median": values.median(),
        "standard_deviation": values.std(ddof=1),
        "minimum": values.min(),
        "q1": q1,
        "q3": q3,
        "maximum": values.max(),
        "range": values.max() - values.min(),
        "iqr": iqr,
        "skewness": values.skew(),
        "lower_fence": lower_fence,
        "upper_fence": upper_fence
    })

summary = pd.DataFrame(summary_rows)

summary.to_csv(
    RESULTS / "descriptive_statistics.csv",
    index=False
)


# --------------------------------------------------
# 4. Generate country rankings
# --------------------------------------------------

ranking_tables = []

for variable in VARIABLES:

    ranking = df[
        ["country", "geo", "year", variable]
    ].copy()

    ranking = ranking.rename(
        columns={variable: "value"}
    )

    ranking["variable"] = variable
    ranking["unit"] = UNITS[variable]

    ranking["rank"] = ranking["value"].rank(
        method="min",
        ascending=False
    ).astype(int)

    ranking = ranking.sort_values(
        ["rank", "country"]
    )

    ranking = ranking[
        [
            "variable",
            "rank",
            "country",
            "geo",
            "year",
            "value",
            "unit"
        ]
    ]

    ranking_tables.append(ranking)

rankings = pd.concat(
    ranking_tables,
    ignore_index=True
)

rankings.to_csv(
    RESULTS / "country_rankings.csv",
    index=False
)


# --------------------------------------------------
# 5. Identify potential outliers
# --------------------------------------------------

outlier_rows = []

for variable in VARIABLES:

    statistics = summary.loc[
        summary["variable"] == variable
    ].iloc[0]

    lower = statistics["lower_fence"]
    upper = statistics["upper_fence"]

    mask = (
        (df[variable] < lower)
        | (df[variable] > upper)
    )

    for _, row in df.loc[mask].iterrows():

        direction = (
            "Low" if row[variable] < lower else "High"
        )

        outlier_rows.append({
            "variable": variable,
            "country": row["country"],
            "geo": row["geo"],
            "year": YEAR,
            "value": row[variable],
            "lower_fence": lower,
            "upper_fence": upper,
            "direction": direction
        })

outliers = pd.DataFrame(
    outlier_rows,
    columns=[
        "variable",
        "country",
        "geo",
        "year",
        "value",
        "lower_fence",
        "upper_fence",
        "direction"
    ]
)

outliers.to_csv(
    RESULTS / "potential_outliers.csv",
    index=False
)


# --------------------------------------------------
# 6. Generate a readable statistical report
# --------------------------------------------------

report_lines = [
    "DESCRIPTIVE STATISTICAL ANALYSIS",
    "=" * 60,
    f"Analysis year: {YEAR}",
    f"Countries included: {len(df)}",
    "",
    "Unit of analysis: country",
    "Statistics are unweighted across countries.",
    "Standard deviation uses n-1 (ddof=1).",
    "Potential outliers use the 1.5 x IQR rule.",
    "Potential outliers are retained in the dataset.",
    ""
]

for _, row in summary.iterrows():

    report_lines.extend([
        row["label"],
        "-" * 60,
        f"Unit: {row['unit']}",
        f"Count: {row['n']}",
        f"Mean: {row['mean']:.2f}",
        f"Median: {row['median']:.2f}",
        f"Standard deviation: {row['standard_deviation']:.2f}",
        f"Minimum: {row['minimum']:.2f}",
        f"Q1: {row['q1']:.2f}",
        f"Q3: {row['q3']:.2f}",
        f"Maximum: {row['maximum']:.2f}",
        f"Range: {row['range']:.2f}",
        f"IQR: {row['iqr']:.2f}",
        f"Skewness: {row['skewness']:.3f}",
        f"Lower fence: {row['lower_fence']:.2f}",
        f"Upper fence: {row['upper_fence']:.2f}",
        ""
    ])

report_lines.extend([
    "POTENTIAL OUTLIERS",
    "=" * 60
])

if outliers.empty:

    report_lines.append(
        "No potential outliers identified."
    )

else:

    report_lines.append(
        outliers.to_string(index=False)
    )

report_lines.extend([
    "",
    "INTERPRETATION NOTES",
    "=" * 60,
    "Country-level averages are not population-weighted.",
    "Notification rates do not measure true prevalence.",
    "Potential outliers are not necessarily data errors.",
    "Descriptive statistics do not establish causality."
])

report = "\n".join(report_lines) + "\n"

(RESULTS / "descriptive_summary.txt").write_text(
    report,
    encoding="utf-8"
)

print()
print(report)


# --------------------------------------------------
# 7. Validate generated results
# --------------------------------------------------

assert len(summary) == len(VARIABLES)

assert summary["n"].eq(len(df)).all()

assert len(rankings) == len(df) * len(VARIABLES)

assert (summary["iqr"] >= 0).all()

assert (summary["standard_deviation"] >= 0).all()

print("Generated files:")

for filename in [
    "descriptive_statistics.csv",
    "country_rankings.csv",
    "potential_outliers.csv",
    "descriptive_summary.txt"
]:

    print(RESULTS / filename)

print("\nDescriptive statistical analysis completed.")

```

</details>

#### 6. Execution Results

The descriptive statistical analysis was executed
successfully using the validated 2023 analytical
dataset.

The existing 12 automated data pipeline tests passed
in 0.92 seconds.

All five original raw data files and the additional
Norwegian investigation response passed their
SHA-256 integrity checks.

##### Actual Execution Commands

```bash
python -m pytest tests/ -q
shasum -a 256 -c data/raw/SHA256SUMS.txt
shasum -a 256 -c data/reference/SHA256SUMS.txt
python scripts/descriptive_statistics.py
wc -l results/*.csv
git status --short
```

##### Descriptive Statistical Results

| Statistic | Chlamydia rate | Healthcare expenditure (% GDP) | Healthcare expenditure per capita (EUR) | GDP per capita (EUR) |
|---|---:|---:|---:|---:|
| Count | 23 | 23 | 23 | 23 |
| Mean | 117.97 | 7.95 | 3464.86 | 45842.61 |
| Median | 21.90 | 7.77 | 2630.33 | 30240.00 |
| Standard deviation | 174.08 | 1.56 | 2476.29 | 40981.70 |
| Minimum | 0.10 | 5.52 | 971.51 | 14750.00 |
| Q1 | 3.60 | 7.05 | 1608.90 | 21295.00 |
| Q3 | 170.25 | 8.95 | 5420.56 | 49695.00 |
| Maximum | 625.50 | 11.24 | 10561.66 | 185840.00 |
| Range | 625.40 | 5.72 | 9590.15 | 171090.00 |
| IQR | 166.65 | 1.90 | 3811.65 | 28400.00 |
| Skewness | 1.770 | 0.296 | 1.320 | 2.319 |
| Lower fence | -246.38 | 4.20 | -4108.58 | -21305.00 |
| Upper fence | 420.23 | 11.80 | 11138.04 | 92295.00 |

Chlamydia notification rates are expressed as
reported notifications per 100,000 population.

##### Potential Outliers

| Variable | Country | Country code | Value | Lower fence | Upper fence | Direction |
|---|---|---|---:|---:|---:|---|
| chlamydia_rate | Denmark | DK | 625.5 | -246.375 | 420.225 | High |
| chlamydia_rate | Iceland | IS | 498.5 | -246.375 | 420.225 | High |
| gdp_eur_capita | Ireland | IE | 98340.0 | -21305.000 | 92295.000 | High |
| gdp_eur_capita | Liechtenstein | LI | 185840.0 | -21305.000 | 92295.000 | High |
| gdp_eur_capita | Luxembourg | LU | 122970.0 | -21305.000 | 92295.000 | High |

No potential outliers were identified for healthcare
expenditure as a percentage of GDP or healthcare
expenditure per capita.

All observations were retained in the primary
analytical dataset.

##### Generated Output Verification

Actual terminal output:

```text
93 results/country_rankings.csv
5 results/descriptive_statistics.csv
6 results/potential_outliers.csv
104 total
```

The line counts include the CSV header rows.

| File | Data rows |
|---|---:|
| country_rankings.csv | 92 |
| descriptive_statistics.csv | 4 |
| potential_outliers.csv | 5 |

The 92 country ranking observations correspond to
23 countries multiplied by four analytical variables.

##### Complete Generated Report

See:

[Descriptive statistical report](results/descriptive_summary.txt)

[Descriptive statistics dataset](results/descriptive_statistics.csv)

[Country rankings](results/country_rankings.csv)

[Potential outliers](results/potential_outliers.csv)

The machine-readable CSV files retain greater
numerical precision than the rounded report.

#### 7. Interpretation of Descriptive Findings

##### Chlamydia Notification Rates

The mean country-level chlamydia notification rate
was 117.97 per 100,000 population, while the median
was considerably lower at 21.90 per 100,000.

The standard deviation was 174.08, indicating
substantial variation between included countries.

The positive skewness coefficient of 1.770 indicates
a strongly right-skewed distribution.

Denmark and Iceland exceeded the upper IQR fence
and were identified as potential high outliers.

The observed differences may reflect variation in
underlying infection occurrence, testing availability,
screening policies, diagnostic capacity and national
surveillance practices.

Reported notification rates must not be interpreted
as direct measurements of true disease prevalence.

##### Healthcare Expenditure as Percentage of GDP

Mean healthcare expenditure was 7.95% of GDP,
with a median of 7.77% and standard deviation of
1.56 percentage points.

The skewness coefficient of 0.296 indicates a
relatively symmetric distribution.

No observations exceeded the IQR outlier fences.

These findings describe the distribution but do not
establish statistical normality.

##### Healthcare Expenditure per Capita

Mean healthcare expenditure per capita was
EUR 3464.86, compared with a median of EUR 2630.33.

The positive skewness coefficient of 1.320 indicates
a right-skewed distribution.

No potential IQR outliers were identified.

##### GDP per Capita

Mean GDP per capita was EUR 45842.61, while the
median was EUR 30240.00.

GDP per capita demonstrated the highest positive
skewness coefficient among the four analytical
variables (2.319).

Ireland, Liechtenstein and Luxembourg exceeded
the upper IQR fence.

##### Implications for Subsequent Analysis

The substantial positive skewness observed in
several variables supports the use of both Pearson
and Spearman correlation coefficients in the
subsequent exploratory association analysis.

Potential outliers will remain in the primary
analysis. Their influence may be investigated
through additional sensitivity analyses.

All descriptive statistics are unweighted across
countries. Therefore, the mean country-level
notification rate must not be interpreted as a
population-weighted EU/EEA notification rate.

The ecological and cross-sectional study design
does not support individual-level or causal
inferences.

#### 8. Automated Statistical Testing

A separate automated testing module was created
to verify the descriptive statistical analysis.

Test file:

`tests/test_descriptive_statistics.py`

The testing fixture regenerates the source validation,
data-cleaning and descriptive analysis outputs before
loading the statistical results.

Eleven additional tests were implemented.

| Test | Purpose |
|---|---|
| test_descriptive_variables | Verify expected analytical variables |
| test_descriptive_counts | Verify observation counts |
| test_statistical_ordering | Verify logical ordering of descriptive statistics |
| test_range_and_iqr | Verify range and IQR calculations |
| test_outlier_fences | Verify IQR outlier thresholds |
| test_ranking_completeness | Verify country ranking completeness |
| test_ranking_order | Verify descending ranking order and ties |
| test_outlier_identification | Verify identification of potential outliers |
| test_reference_statistics_2023 | Verify reproduction of current reference statistics |
| test_expected_outliers_2023 | Verify expected 2023 outlier observations |
| test_descriptive_output_files | Verify required output files |

The reference statistical tests use an absolute
tolerance of 0.005 to accommodate rounding to two
decimal places in the readable statistical report.

Year-specific regression tests are skipped when the
configured analysis year differs from 2023.

These regression tests verify the reproducibility of
the current analytical results rather than independently
validating all original source observations.

##### Testing Commands

```bash
python -m pytest tests/test_descriptive_statistics.py -v
python -m pytest tests/ -v
```

##### Source Code

<details>
<summary>Day 4 source code: tests/test_descriptive_statistics.py</summary>

```python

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

```

</details>

##### Actual Testing Results

The complete automated test suite was executed using:

```bash
python -m pytest tests/ -v
```

Testing environment:

- Operating system: macOS (Darwin)
- Python: 3.14.7
- pytest: 9.2.0

Actual result:

```text
collected 23 items

tests/test_data_pipeline.py::test_country_counts PASSED
tests/test_data_pipeline.py::test_unique_country_codes PASSED
tests/test_data_pipeline.py::test_analysis_year PASSED
tests/test_data_pipeline.py::test_required_columns PASSED
tests/test_data_pipeline.py::test_complete_cases PASSED
tests/test_data_pipeline.py::test_non_negative_values PASSED
tests/test_data_pipeline.py::test_no_country_overlap PASSED
tests/test_data_pipeline.py::test_all_countries_accounted_for PASSED
tests/test_data_pipeline.py::test_exclusion_reasons PASSED
tests/test_data_pipeline.py::test_expected_excluded_countries PASSED
tests/test_data_pipeline.py::test_lithuania_reference_values PASSED
tests/test_data_pipeline.py::test_excluded_observations_are_incomplete PASSED
tests/test_descriptive_statistics.py::test_descriptive_variables PASSED
tests/test_descriptive_statistics.py::test_descriptive_counts PASSED
tests/test_descriptive_statistics.py::test_statistical_ordering PASSED
tests/test_descriptive_statistics.py::test_range_and_iqr PASSED
tests/test_descriptive_statistics.py::test_outlier_fences PASSED
tests/test_descriptive_statistics.py::test_ranking_completeness PASSED
tests/test_descriptive_statistics.py::test_ranking_order PASSED
tests/test_descriptive_statistics.py::test_outlier_identification PASSED
tests/test_descriptive_statistics.py::test_reference_statistics_2023 PASSED
tests/test_descriptive_statistics.py::test_expected_outliers_2023 PASSED
tests/test_descriptive_statistics.py::test_descriptive_output_files PASSED

23 passed in 1.36s
```

All 12 previously implemented data pipeline tests
and all 11 newly implemented descriptive statistical
tests passed.

No tests failed or were skipped.

The statistical results and five potential outliers
were reproduced successfully.

The test output above preserves the test names and
results, with terminal progress percentages omitted
for readability.

#### 9. Troubleshooting and Technical Maintenance

##### Duplicate Console Heading

The initial descriptive analysis execution displayed
the report heading twice.

This occurred because the script printed an initial
heading before subsequently printing the complete
generated report.

The redundant initial print statements were removed.

This correction affects console presentation only
and does not change statistical calculations or
generated analytical results.

##### Git Tracking Investigation

The following diagnostic commands were executed:

```bash
ls -l scripts/descriptive_statistics.py
git ls-files scripts/descriptive_statistics.py
git check-ignore -v scripts/descriptive_statistics.py
git status --short --untracked-files=all
```

The descriptive statistics script existed and had
a file size of 7070 bytes.

The git ls-files command returned no matching
tracked file.

The git check-ignore command returned no matching
ignore rule.

The final Git status correctly identified both
new Python scripts as untracked files.

No modification of .gitignore was required.

The reason for the script's absence from the
earlier Git status output could not be established
conclusively.

##### Final Formatting Verification

Command:

```bash
git diff --check
```

No whitespace warnings were reported.

The duplicate console heading was successfully
removed, and the statistical results remained
unchanged.

#### 10. Version Control

The following files were prepared for version control:

- README.md
- scripts/descriptive_statistics.py
- tests/test_descriptive_statistics.py
- results/descriptive_statistics.csv
- results/country_rankings.csv
- results/potential_outliers.csv
- results/descriptive_summary.txt

Final pre-commit Git status:

```text
 M README.md
?? results/country_rankings.csv
?? results/descriptive_statistics.csv
?? results/descriptive_summary.txt
?? results/potential_outliers.csv
?? scripts/descriptive_statistics.py
?? tests/test_descriptive_statistics.py
```

Staging and verification commands:

```bash
git add README.md
git add scripts/descriptive_statistics.py
git add tests/test_descriptive_statistics.py
git add results/descriptive_statistics.csv
git add results/country_rankings.csv
git add results/potential_outliers.csv
git add results/descriptive_summary.txt
git diff --cached --check
git diff --cached --stat
```

Commit and synchronisation commands:

```bash
git commit -m "Day 4: Implement descriptive statistics and automated statistical tests"
git pull --rebase origin main
git push origin main
git status
```

##### Actual Commit and Synchronisation Results

Day 4 was successfully committed and pushed to
the remote GitHub repository.

Commit identifier:

`4bd5e24`

Commit message:

`Day 4: Implement descriptive statistics and automated statistical tests`

Verification command:

```bash
git log --oneline -3
```

Actual output:

```text
4bd5e24 (HEAD -> main, origin/main, origin/HEAD) Day 4: Implement descriptive statistics and automated statistical tests
27d1834 Day 3: Complete documentation and resolve formatting warnings
1087bee Day 3: Validate source data, build cleaning pipeline and add automated tests
```

The local and remote branch references pointed to
the same Day 4 commit.

Day 4 was therefore successfully completed.

### Day 5 — Data Visualisation

#### 1. Objectives

The objective of Day 5 was to develop reproducible
scientific visualisations of the validated 2023
country-level analytical dataset.

Visualisations were designed to examine variable
distributions, country-level variability, potential
outliers and preliminary associations between
healthcare expenditure and reported chlamydia
notification rates.

#### 2. Visualisation Methodology

Matplotlib was selected as the visualisation library.

The non-interactive Agg backend was used to allow
figure generation without requiring a graphical
display.

Seven figure designs were implemented:

| Figure | Purpose |
|---|---|
| 01_distributions | Examine distributions of all four analytical variables |
| 02_boxplots | Examine variability, quartiles and potential outliers |
| 03_chlamydia_country_ranking | Compare reported chlamydia notification rates |
| 04_health_expenditure_country_ranking | Compare healthcare expenditure as percentage of GDP |
| 05_exposure_scatterplots | Explore all three explanatory variables |
| 06_primary_scatterplot | Visualise the primary research question |
| 07_primary_scatterplot_log | Supplementary logarithmic-scale visualisation |

Histograms were generated using seven bins for
each analytical variable.

Mean and median reference lines were included.

Box plots used the conventional 1.5 × IQR rule.

Country rankings were displayed as horizontal
bar charts.

Lithuania was highlighted for local context without
changing the analytical weighting of observations.

The primary scatter plot retained the original
linear measurement scales.

A supplementary logarithmic vertical axis was
included because chlamydia notification rates
demonstrated substantial positive skewness.

Logarithmic visualisation was permitted only when
all outcome observations were strictly positive.

No observations were removed or modified to
produce the visualisations.

Formal correlation coefficients and regression
analysis were reserved for subsequent analysis.

#### 3. Figure Export and Reproducibility

Each figure was designed to be exported in:

- PNG format at 300 DPI
- PDF vector format

Figure titles, axis labels, units, observation year,
analytical sample size and source attribution were
included.

Reusable Python functions were implemented to
maintain consistent formatting and reduce
duplicated code.

#### 4. Implementation

Script:

`scripts/create_visualisations.py`

Input files:

- `config.json`
- `data/processed/analysis_dataset.csv`

Output directory:

`results/figures/`

Execution commands:

```bash
python scripts/create_visualisations.py
ls -lh results/figures/
find results/figures -name '*.png' | wc -l
find results/figures -name '*.pdf' | wc -l
open results/figures/
```

#### 5. Source Code

<details>
<summary>Day 5 source code: scripts/create_visualisations.py</summary>

```python

import json
from pathlib import Path

import matplotlib

# Use a non-interactive backend for reproducible
# figure generation, including automated rebuilds.
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd


# --------------------------------------------------
# 1. Load configuration and analytical dataset
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]

with open(ROOT / "config.json", encoding="utf-8") as file:
    config = json.load(file)

YEAR = config["analysis_year"]

PROCESSED = ROOT / config["processed_data_directory"]
FIGURES = ROOT / config["figures_directory"]

FIGURES.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(
    PROCESSED / "analysis_dataset.csv"
)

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

N = len(df)

assert df["year"].eq(YEAR).all()
assert df["geo"].is_unique
assert df[VARIABLES].notna().all().all()


# --------------------------------------------------
# 2. Figure labels and styling
# --------------------------------------------------

LABELS = {
    "chlamydia_rate":
        "Chlamydia notification rate",
    "health_pct_gdp":
        "Healthcare expenditure (% GDP)",
    "health_eur_capita":
        "Healthcare expenditure per capita",
    "gdp_eur_capita":
        "GDP per capita"
}

AXIS_LABELS = {
    "chlamydia_rate":
        "Notifications per 100,000 population",
    "health_pct_gdp":
        "Healthcare expenditure (% GDP)",
    "health_eur_capita":
        "Healthcare expenditure (EUR per inhabitant)",
    "gdp_eur_capita":
        "GDP (EUR per inhabitant)"
}

SOURCE = (
    "Sources: ECDC Annual Epidemiological Report "
    "2024, Table 1; Eurostat tps00207 and nama_10_pc."
)

SUBTITLE = (
    f"EU/EEA complete-case dataset | "
    f"{YEAR} | n = {N} countries"
)

plt.rcParams.update({
    "font.size": 10,
    "axes.titlesize": 12,
    "axes.labelsize": 10,
    "figure.titlesize": 15,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "savefig.dpi": 300
})

generated_files = []


# --------------------------------------------------
# 3. Reusable figure-saving function
# --------------------------------------------------

def save_figure(fig, filename, title):

    fig.suptitle(
        title,
        fontweight="bold",
        y=0.99
    )

    fig.text(
        0.5,
        0.915,
        SUBTITLE,
        ha="center",
        fontsize=9
    )

    fig.text(
        0.02,
        0.015,
        SOURCE,
        fontsize=8,
        ha="left",
        wrap=True
    )

    fig.tight_layout(
        rect=[0, 0.055, 1, 0.87]
    )

    for extension in ["png", "pdf"]:

        path = FIGURES / (
            f"{filename}.{extension}"
        )
        metadata = (
            {
            "CreationDate": None,
            "ModDate": None,
            }
        )
        fig.savefig(
            path,
            dpi=300,
            bbox_inches="tight",
            facecolor="white",
            metadata=metadata,
        )

        generated_files.append(path)

        print("Generated:", path.name)

    plt.close(fig)


# --------------------------------------------------
# 4. Figure 1: Histograms
# --------------------------------------------------

fig, axes = plt.subplots(
    2,
    2,
    figsize=(12, 9)
)

for ax, variable in zip(
    axes.flat,
    VARIABLES
):

    values = df[variable]

    ax.hist(
        values,
        bins=7,
        edgecolor="white",
        alpha=0.85
    )

    ax.axvline(
        values.mean(),
        color="#B45309",
        linestyle="--",
        linewidth=1.8,
        label=f"Mean: {values.mean():,.2f}"
    )

    ax.axvline(
        values.median(),
        color="#1F2937",
        linestyle=":",
        linewidth=2,
        label=f"Median: {values.median():,.2f}"
    )

    ax.set_title(LABELS[variable])

    ax.set_xlabel(AXIS_LABELS[variable])
    ax.set_ylabel("Number of countries")

    ax.legend(fontsize=8)

    ax.grid(
        axis="y",
        alpha=0.2
    )

save_figure(
    fig,
    "01_distributions",
    "Distributions of analytical variables"
)


# --------------------------------------------------
# 5. Figure 2: Box plots
# --------------------------------------------------

fig, axes = plt.subplots(
    2,
    2,
    figsize=(12, 8)
)

for ax, variable in zip(
    axes.flat,
    VARIABLES
):

    values = df[variable]

    ax.boxplot(
        values,
        orientation="horizontal",
        whis=1.5,
        showmeans=True,
        patch_artist=True,
        widths=0.4
    )

    ax.set_title(LABELS[variable])

    ax.set_xlabel(AXIS_LABELS[variable])

    ax.set_yticks([])

    ax.grid(
        axis="x",
        alpha=0.2
    )
fig.text(
    0.5,
    0.875,
    "Orange line: median | Green triangle: mean | "
    "Circles: potential outliers",
    ha="center",
    fontsize=9
)
save_figure(
    fig,
    "02_boxplots",
    "Variability and potential outliers"
)


# --------------------------------------------------
# 6. Reusable country-ranking function
# --------------------------------------------------

def country_ranking(
    variable,
    filename,
    title
):

    ranked = df.sort_values(
        variable,
        ascending=True
    )

    fig, ax = plt.subplots(
        figsize=(11, 10)
    )

    bars = ax.barh(
        ranked["country"],
        ranked[variable]
    )

    # Highlight Lithuania for local context.
    for bar, geo in zip(
        bars,
        ranked["geo"]
    ):

        if geo == "LT":

            bar.set_hatch("///")
            bar.set_edgecolor("black")

    numberformat = (
        "%.2f" if variable == PRIMARY else "%.1f"
    )
    ax.bar_label(
        bars,
        fmt=numberformat,
        padding=3,
        fontsize=8
    )

    ax.set_xlabel(
        AXIS_LABELS[variable]
    )

    ax.set_xlim(
        0,
        ranked[variable].max() * 1.18
    )

    ax.grid(
        axis="x",
        alpha=0.2
    )

    ax.set_axisbelow(True)

    save_figure(
        fig,
        filename,
        title
    )


# --------------------------------------------------
# 7. Figure 3: Chlamydia country ranking
# --------------------------------------------------

country_ranking(
    OUTCOME,
    "03_chlamydia_country_ranking",
    "Reported chlamydia notification rates by country"
)


# --------------------------------------------------
# 8. Figure 4: Healthcare expenditure ranking
# --------------------------------------------------

country_ranking(
    PRIMARY,
    "04_health_expenditure_country_ranking",
    "Healthcare expenditure as a percentage of GDP"
)


# --------------------------------------------------
# 9. Reusable scatter plot function
# --------------------------------------------------

def draw_scatter(
    ax,
    exposure,
    label_countries=False
):
    other_countries = df.loc[
        df["geo"] != "LT"
    ] 
    ax.scatter(
        other_countries[exposure],
        other_countries[OUTCOME],
        s=45,
        alpha=0.75
    )

    lithuania = df.loc[
        df["geo"] == "LT"
    ]

    ax.scatter(
        lithuania[exposure],
        lithuania[OUTCOME],
        marker="D",
        s=75,
        edgecolor="black",
        label="Lithuania"
    )

    ax.set_xlabel(
        AXIS_LABELS[exposure]
    )

    ax.set_ylabel(
        AXIS_LABELS[OUTCOME]
    )

    ax.grid(alpha=0.2)

    ax.set_axisbelow(True)

    
    if label_countries:

        selected = [
            "DK",
            "IS",
            "LT",
            "RO",
            "LI",
            "LU",
            "IE",
            "FI",
            "SE"
        ]

        for _, row in df.iterrows():

            if row["geo"] in selected:

                ax.annotate(
                    row["geo"],
                    (
                        row[exposure],
                        row[OUTCOME]
                    ),
                    xytext=(
                        (-16, -14)
                        if row["geo"] == "LT"
                        else (5, 5)
                    ),
                    textcoords="offset points",
                    fontsize=8
                )



# --------------------------------------------------
# 10. Figure 5: All explanatory variables
# --------------------------------------------------

fig, axes = plt.subplots(
    1,
    3,
    figsize=(16, 6)
)

for ax, exposure in zip(
    axes,
    EXPOSURES
):

    draw_scatter(
        ax,
        exposure
    )

    ax.set_title(
        LABELS[exposure]
    )

save_figure(
    fig,
    "05_exposure_scatterplots",
    "Exploratory associations with chlamydia notifications"
)


# --------------------------------------------------
# 11. Figure 6: Primary research question
# --------------------------------------------------

fig, ax = plt.subplots(
    figsize=(10, 7)
)

draw_scatter(
    ax,
    PRIMARY,
    label_countries=True
)

save_figure(
    fig,
    "06_primary_scatterplot",
    "Healthcare expenditure and chlamydia notifications"
)


# --------------------------------------------------
# 12. Figure 7: Supplementary logarithmic scale
# --------------------------------------------------

if (df[OUTCOME] > 0).all():

    fig, ax = plt.subplots(
        figsize=(10, 7)
    )

    draw_scatter(
        ax,
        PRIMARY,
        label_countries=True
    )

    ax.set_yscale("log")

    ax.set_ylabel(
        "Notifications per 100,000 population "
        "(logarithmic scale)"
    )

    save_figure(
        fig,
        "07_primary_scatterplot_log",
        "Healthcare expenditure and chlamydia notifications"
    )

else:

    print(
        "Logarithmic figure skipped: "
        "non-positive notification rates detected."
    )


# --------------------------------------------------
# 13. Validate generated figures
# --------------------------------------------------

for path in generated_files:

    assert path.is_file()
    assert path.stat().st_size > 0

print()
print("=" * 60)
print("VISUALISATION SUMMARY")
print("=" * 60)
print("Analysis year:", YEAR)
print("Countries included:", N)
print("Files generated:", len(generated_files))
print("Output directory:", FIGURES)
print("Visualisation generation completed.")


</details>

#### 6. Generated Figures

The visualisation script was executed successfully
using:

```bash
python scripts/create_visualisations.py
```

Actual initial execution output:

```text
Generated: 01_distributions.png
Generated: 01_distributions.pdf
Generated: 02_boxplots.png
Generated: 02_boxplots.pdf
Generated: 03_chlamydia_country_ranking.png
Generated: 03_chlamydia_country_ranking.pdf
Generated: 04_health_expenditure_country_ranking.png
Generated: 04_health_expenditure_country_ranking.pdf
Generated: 05_exposure_scatterplots.png
Generated: 05_exposure_scatterplots.pdf
Generated: 06_primary_scatterplot.png
Generated: 06_primary_scatterplot.pdf
Generated: 07_primary_scatterplot_log.png
Generated: 07_primary_scatterplot_log.pdf

============================================================
VISUALISATION SUMMARY
============================================================
Analysis year: 2023
Countries included: 23
Files generated: 14
Output directory: /Users/pauliahmetzeki/2026_FF_Student_Projects/Pauli_Ahmetzeki/results/figures
Visualisation generation completed.
```

The output directory above reflects the original
local execution environment. The script constructs
paths dynamically and does not require this
specific absolute path.

##### Output File Verification

Commands:

```bash
ls -lh results/figures/
find results/figures -name '*.png' | wc -l
find results/figures -name '*.pdf' | wc -l
```

Actual file counts:

```text
7
7
```

Initial generated file sizes:

| Figure | PNG | PDF |
|---|---:|---:|
| 01_distributions | 303 KB | 31 KB |
| 02_boxplots | 185 KB | 29 KB |
| 03_chlamydia_country_ranking | 218 KB | 32 KB |
| 04_health_expenditure_country_ranking | 218 KB | 31 KB |
| 05_exposure_scatterplots | 233 KB | 32 KB |
| 06_primary_scatterplot | 154 KB | 31 KB |
| 07_primary_scatterplot_log | 165 KB | 31 KB |

These are approximate file sizes reported by
the terminal before visual formatting revisions.

All seven figure designs were visually inspected.

The output directory was opened using:

```bash
open results/figures/
```

##### Figure Gallery

<details>
<summary>Figure 1 — Distributions</summary>

![Distributions](results/figures/01_distributions.png)

</details>

<details>
<summary>Figure 2 — Box plots</summary>

![Box plots](results/figures/02_boxplots.png)

</details>

<details>
<summary>Figure 3 — Chlamydia notification rates</summary>

![Chlamydia notification rates](results/figures/03_chlamydia_country_ranking.png)

</details>

<details>
<summary>Figure 4 — Healthcare expenditure</summary>

![Healthcare expenditure](results/figures/04_health_expenditure_country_ranking.png)

</details>

<details>
<summary>Figure 5 — Exploratory scatter plots</summary>

![Exploratory scatter plots](results/figures/05_exposure_scatterplots.png)

</details>

<details>
<summary>Figure 6 — Primary scatter plot</summary>

![Primary scatter plot](results/figures/06_primary_scatterplot.png)

</details>

<details>
<summary>Figure 7 — Logarithmic scatter plot</summary>

![Logarithmic scatter plot](results/figures/07_primary_scatterplot_log.png)

</details>

#### 7. Interpretation of Visual Findings

##### Distribution of Analytical Variables

The chlamydia notification rate demonstrated
substantial positive skewness, with a mean of
117.97 and a median of 21.90 notifications per
100,000 population.

Healthcare expenditure as a percentage of GDP
demonstrated considerably less skewness.

Healthcare expenditure per capita and GDP per
capita exhibited positively skewed distributions.

These observations support the inclusion of
Spearman's rank correlation alongside Pearson's
correlation in the subsequent statistical analysis.

##### Potential Outliers

The box plots reproduced the five potential
outliers identified during Day 4.

Denmark and Iceland were identified as potential
outliers for chlamydia notification rates.

Ireland, Luxembourg and Liechtenstein were
identified as potential outliers for GDP per capita.

No observations were excluded on the basis of
the visualisation findings.

##### Country-Level Comparisons

Denmark demonstrated the highest reported
chlamydia notification rate among the 23
included countries, at 625.5 notifications per
100,000 population.

Romania demonstrated the lowest reported rate,
at 0.1 notifications per 100,000 population.

Lithuania ranked 15th for reported chlamydia
notification rates and 16th for healthcare
expenditure as a percentage of GDP.

Sweden demonstrated the highest healthcare
expenditure share, at 11.24% of GDP.

Liechtenstein demonstrated the lowest healthcare
expenditure share, at 5.52% of GDP.

##### Exploratory Associations

The scatter plots demonstrated substantial
variation in reported notification rates among
countries with comparable healthcare expenditure
as a percentage of GDP.

Healthcare expenditure per capita and GDP per
capita appeared to exhibit clearer positive
patterns with notification rates.

These observations remain preliminary and
require formal statistical evaluation.

##### Logarithmic Visualisation

The supplementary logarithmic vertical axis
improved the visual separation of countries
with relatively low notification rates.

All 23 outcome observations were strictly
positive, permitting logarithmic visualisation
without excluding observations.

The logarithmic axis did not modify the
underlying analytical dataset.

##### Epidemiological Interpretation

Reported chlamydia notification rates do not
directly measure true disease prevalence or
incidence.

Differences in diagnostic access, testing
policies, screening practices and surveillance
systems may contribute to differences in
reported notification rates.

Greater healthcare expenditure could potentially
be associated with improved case detection
and reporting.

This mechanism remains a hypothesis and cannot
be established through the present visualisations.

The ecological, cross-sectional study design
does not permit causal conclusions.

#### 8. Automated Visualisation Testing

A dedicated automated testing module was
implemented:

`tests/test_visualisations.py`

The purpose was to verify that the visualisation
pipeline generates the expected output files
from the validated analytical dataset.

The test fixture executes source validation,
data cleaning and visualisation generation.

Previously generated files at known output
paths are removed before regeneration to prevent
stale outputs from producing false-positive tests.

Eight automated tests were implemented.

| Test | Purpose |
|---|---|
| test_expected_png_count | Verify PNG output count |
| test_expected_pdf_count | Verify PDF output count |
| test_expected_figure_names | Verify expected filenames |
| test_nonempty_figure_files | Detect empty files |
| test_png_file_format | Verify PNG binary signature |
| test_pdf_file_format | Verify PDF binary signature |
| test_png_readability_and_dimensions | Verify PNG decoding and dimensions |
| test_visualisation_dataset | Verify analytical dataset properties |

Testing commands:

```bash
python -m pytest tests/test_visualisations.py -v
python -m pytest tests/ -v
```

Expected total number of automated tests: 31.

##### Testing Source Code

<details>
<summary>Day 5 source code: tests/test_visualisations.py</summary>

```python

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

    # Remove only known generated figure files
    # to prevent old files from passing the tests.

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

    return {
        "dataset": dataset,
        "expected_stems": expected_stems,
        "png": sorted(FIGURES.glob("*.png")),
        "pdf": sorted(FIGURES.glob("*.pdf"))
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

```

</details>

##### Actual Testing Results

The complete automated test suite was executed
using the following command:

```bash
python -m pytest tests/ -q
```

Actual terminal output:

```text
...............................                                     [100%]
31 passed in 6.70s
```

The complete project test suite passed
successfully.

| Testing category | Passed | Total |
|---|---:|---:|
| Data validation, cleaning and merging | 12 | 12 |
| Descriptive statistical analysis | 11 | 11 |
| Scientific visualisation | 8 | 8 |
| Total | 31 | 31 |

No automated test failures were reported.

The visualisation tests regenerated the expected
figure files from the validated analytical
dataset.

The increased execution time compared with Day 4
reflects the additional computational work
required for generating and verifying the
visualisation files.

##### Testing Limitations

Automated tests verify output generation,
expected filenames, basic file format signatures,
PNG readability and selected dataset properties.

They do not independently establish the scientific
accuracy of every plotted observation or verify
the absence of overlapping labels.

Visual inspection remains necessary.

#### 9. Troubleshooting and Technical Maintenance

##### Initial Visual Quality Assessment

All seven figure designs were generated
successfully and visually inspected.

No major scientific inconsistencies were
identified during the initial visual review.

Several presentation improvements were identified.

| Issue | Proposed correction |
|---|---|
| Insufficient title and subtitle separation | Adjust figure layout coordinates |
| Histogram reference line contrast | Use contrasting colours |
| Unexplained box plot symbols | Add explanatory text |
| Rounded expenditure values | Display two decimal places |
| Ambiguous notification ranking title | Explicitly identify notification rates |
| Lithuania annotation near another observation | Adjust annotation offset |
| Lithuania plotted twice at the same coordinates | Separate Lithuania from other observations |
| Selected Nordic observations unlabelled | Add Finland and Sweden country codes |

These changes were designed to improve readability
and scientific communication without modifying
the underlying analytical dataset.

##### Regeneration

Command:

```bash
python scripts/create_visualisations.py
```

The existing generated figures are overwritten
when the visualisation script is executed again.

##### Final Visual Quality Verification

All seven revised PNG figures were manually
reviewed following the implementation of the
visualisation improvements.

The revised figures were compared with their
original versions.

| Verification criterion | Result |
|---|---|
| Distinguishable histogram mean and median lines | Passed |
| Explanatory boxplot caption | Passed |
| Correct chlamydia notification rate title | Passed |
| Healthcare expenditure displayed to two decimal places | Passed |
| Separation of figure titles and subtitles | Passed |
| Readable Lithuanian country annotation | Passed |
| Finland and Sweden annotations | Passed |
| No visible clipping of labels or source references | Passed |
| Consistent analytical year and sample size | Passed |
| Consistent source attribution | Passed |

All seven revised figure designs passed the
manual visual quality assessment.

Minor remaining cosmetic limitations included
additional white space between figure titles
and plotting areas, and closely positioned
observations in the linear scatterplots.

These limitations were considered acceptable
and did not affect the analytical results.

The revised visualisations were accepted as
the final Day 5 figure designs.

The visualisation modifications did not change
the analytical dataset, variable definitions,
country inclusion criteria or statistical
calculations.

Manual visual verification complements the
automated tests because file-generation tests
cannot independently establish the readability
of scientific figures.

##### README Formatting Warnings

The following command was executed to detect
whitespace-related formatting issues:

```bash
git diff --check
```

Two trailing whitespace warnings were reported
in README.md.

- Line 4518: trailing whitespace after a closing
  square bracket.
- Line 4551: unnecessary whitespace on an
  otherwise empty line.

These warnings were unrelated to Python execution,
statistical calculations or data integrity.

The affected lines were identified for manual
correction using Visual Studio Code.

The verification command was executed again
following correction:

```bash
git diff --check
```

Final verification: No whitespace warnings reported.

#### 10. Final Data Integrity and Output Verification

Following the implementation of the visualisation
pipeline and automated tests, the integrity of
the original data snapshots was verified again.

##### Raw Data Integrity

Command:

```bash
shasum -a 256 -c data/raw/SHA256SUMS.txt
```

Actual output:

```text
data/raw/ecdc_chlamydia_2024.pdf: OK
data/raw/ecdc_chlamydia_table1.csv: OK
data/raw/eurostat_gdp_per_capita.json: OK
data/raw/eurostat_health_expenditure_pct_gdp.json: OK
data/raw/eurostat_health_expenditure_per_capita.json: OK
```

All five original raw data files retained their
recorded SHA-256 checksums.

##### Reference Data Integrity

Command:

```bash
shasum -a 256 -c data/reference/SHA256SUMS.txt
```

Actual output:

```text
data/reference/eurostat_norway_investigation.json: OK
```

The Norwegian healthcare expenditure investigation
snapshot also retained its recorded checksum.

No modifications to the checked source data
snapshots were detected.

##### Final Generated Figure Files

Command:

```bash
ls -lh results/figures/
```

The following files were present after the
visualisation revisions and automated testing.

| Filename | Approximate size |
|---|---:|
| 01_distributions.pdf | 31 KB |
| 01_distributions.png | 304 KB |
| 02_boxplots.pdf | 29 KB |
| 02_boxplots.png | 198 KB |
| 03_chlamydia_country_ranking.pdf | 32 KB |
| 03_chlamydia_country_ranking.png | 220 KB |
| 04_health_expenditure_country_ranking.pdf | 31 KB |
| 04_health_expenditure_country_ranking.png | 226 KB |
| 05_exposure_scatterplots.pdf | 31 KB |
| 05_exposure_scatterplots.png | 228 KB |
| 06_primary_scatterplot.pdf | 31 KB |
| 06_primary_scatterplot.png | 152 KB |
| 07_primary_scatterplot_log.pdf | 31 KB |
| 07_primary_scatterplot_log.png | 162 KB |

Total figure designs: 7.

Total PNG files: 7.

Total PDF files: 7.

Total generated figure files: 14.

All figures were generated programmatically
from the analytical dataset.

The PNG format provides convenient viewing
and presentation compatibility.

The PDF format provides scalable figures
suitable for scientific reporting.

The original dataset, analytical year and
complete-case sample size remained unchanged.

#### 11. Final Post-Revision Verification

Following the final visual quality assessment,
the repository status, automated tests and
source data integrity were checked again.

##### Repository Verification

The following commands were executed:

```bash
pwd
git status
git log --oneline -6
git remote -v
git ls-files results/figures/
git ls-files scripts/create_visualisations.py
git ls-files tests/test_visualisations.py
git log -1 --oneline -- README.md
```

The Day 5 implementation commit was confirmed:

```text
79afd41 Day 5: Implement scientific visualisations and automated visualisation tests
```

The local main branch was aligned with origin/main.

The working tree was clean before the final
verification procedure.

All 14 generated figure files, the visualisation
script and the automated visualisation test script
were confirmed to be tracked by Git.

##### Final Automated Testing

The following commands were executed:

```bash
python -m pytest tests/ -q
shasum -a 256 -c data/raw/SHA256SUMS.txt
shasum -a 256 -c data/reference/SHA256SUMS.txt
git diff --check
git status --short --untracked-files=all
```

The automated testing result was:

```text
31 passed in 6.26s
```

| Test category | Passed |
|---|---:|
| Data pipeline tests | 12 |
| Descriptive statistics tests | 11 |
| Visualisation tests | 8 |
| Total | 31 |

All automated tests passed successfully.

##### Final Data Integrity Verification

```text
data/raw/ecdc_chlamydia_2024.pdf: OK
data/raw/ecdc_chlamydia_table1.csv: OK
data/raw/eurostat_gdp_per_capita.json: OK
data/raw/eurostat_health_expenditure_pct_gdp.json: OK
data/raw/eurostat_health_expenditure_per_capita.json: OK
data/reference/eurostat_norway_investigation.json: OK
```

All six recorded SHA-256 checksum
verifications passed successfully.

No whitespace warnings were reported.

##### PDF Reproducibility Investigation

Following automated testing, Git reported modifications
to README.md and all seven generated PDF figures.

No modifications were reported for the corresponding
seven PNG figures.

Automatically generated PDF metadata, particularly
creation timestamps, was identified as a possible
explanation.

###### Metadata Inspection

The following command was executed:

```bash
python - <<'PY'
import re
from pathlib import Path

path = Path("results/figures/01_distributions.pdf")
content = path.read_bytes()

for field in [b"CreationDate", b"ModDate", b"Creator", b"Producer"]:
    match = re.search(
        rb"/" + field + rb"\s*\((.*?)\)",
        content
    )

    if match:
        print(field.decode(), ":", match.group(1).decode(errors="replace"))
    else:
        print(field.decode(), ": Not found")
PY
```

The metadata inspection produced the following results:

| Metadata field | Result |
|---|---|
| CreationDate | Automatically generated timestamp present |
| ModDate | Not found |
| Creator | Matplotlib v3.11.2 |
| Producer | Matplotlib PDF backend v3.11.2 |

The presence of an automatically generated creation
timestamp was confirmed.

The exact timestamp is omitted from this development
record to maintain the Day-based documentation format.

###### Implementation of Deterministic PDF Metadata

The following file was modified:

`scripts/create_visualisations.py`

The `save_figure()` function was updated to suppress
automatically generated PDF creation and modification
timestamps.

The following code was implemented within the figure
export loop:

```python
metadata = (
    {
        "CreationDate": None,
        "ModDate": None,
    }
    if extension == "pdf"
    else None
)

fig.savefig(
    path,
    dpi=300,
    bbox_inches="tight",
    facecolor="white",
    metadata=metadata,
)
```

The metadata modification was applied exclusively
to PDF exports.

PNG export behaviour remained unchanged.

The modification did not alter the analytical dataset,
statistical calculations or intended visual appearance
of the generated figures.

###### Troubleshooting: Python Syntax Error

During the initial execution following the metadata
modification, the following error occurred:

```text
File "scripts/create_visualisations.py", line 152
    facecolor="white"
              ^^^^^^^
SyntaxError: invalid syntax. Perhaps you forgot a comma?
```

The error was caused by a missing comma between
keyword arguments in the `fig.savefig()` function.

The incorrect code was:

```python
facecolor="white"
metadata=metadata,
```

The corrected code was:

```python
facecolor="white",
metadata=metadata,
```

The script was saved and executed again successfully.

The initial checksum comparison was not considered
valid because both script executions failed before
generating new figure files.

Identical checksums from previously existing files
cannot establish successful reproducibility.

###### Repeated Execution and Checksum Comparison

Following correction of the syntax error, the
following commands were executed successfully:

```bash
python scripts/create_visualisations.py

shasum -a 256 results/figures/*.png results/figures/*.pdf \
> /tmp/cern_figures_first_run.txt

python scripts/create_visualisations.py

shasum -a 256 results/figures/*.png results/figures/*.pdf \
> /tmp/cern_figures_second_run.txt

diff /tmp/cern_figures_first_run.txt \
/tmp/cern_figures_second_run.txt
```

Both executions successfully generated all seven
figure designs in PNG and PDF formats.

The checksum comparison returned no differences.

| Verification criterion | Result |
|---|---|
| First successful execution | 14 files generated |
| Second successful execution | 14 files generated |
| PNG checksum comparison | Identical |
| PDF checksum comparison | Identical |
| Total reproducible figure files | 14 of 14 |

Byte-for-byte reproducibility was demonstrated across
two successful executions within the current local
software environment.

Temporary checksum records were stored in `/tmp`
rather than within the project repository.

###### Post-Correction Automated Testing

The following commands were executed:

```bash
python -m pytest tests/ -q
git diff --check
git status --short --untracked-files=all
```

The automated testing result was:

```text
31 passed in 7.40s
```

All automated tests passed successfully.

No whitespace warnings were reported by
`git diff --check`.

The following modified files were reported:

```text
 M README.md
 M results/figures/01_distributions.pdf
 M results/figures/02_boxplots.pdf
 M results/figures/03_chlamydia_country_ranking.pdf
 M results/figures/04_health_expenditure_country_ranking.pdf
 M results/figures/05_exposure_scatterplots.pdf
 M results/figures/06_primary_scatterplot.pdf
 M results/figures/07_primary_scatterplot_log.pdf
 M scripts/create_visualisations.py
```

The PDF modifications were expected because their
metadata differed from the previously committed
versions.

No PNG modifications were reported.

###### Reproducibility Limitations

Identical checksums demonstrate reproducibility
across repeated successful executions within the
current local environment.

This does not independently establish identical
outputs across different operating systems,
Python versions, Matplotlib versions or font
configurations.

Broader reproducibility verification will be
performed during fresh-clone testing.

---

## 12. Data Attribution and Reuse Conditions

### ECDC

Source: European Centre for Disease Prevention and Control.

Chlamydia – Annual Epidemiological Report for 2024.

Data provided by ECDC based on data reported by EU/EEA Member States.

Original publication:
https://www.ecdc.europa.eu/en/publications-data/chlamydia-annual-epidemiological-report-2024

Accessed during Day 2 (see saved source snapshots).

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

---

## 13. Project Status

### Completed

- Project repository and directory structure established.
- Python virtual environment configured.
- Required Python dependencies installed.
- Official epidemiological and economic datasets collected.
- Original raw data snapshots preserved.
- SHA-256 integrity verification implemented.
- Country code reference table created.
- Candidate observation years evaluated.
- Primary analysis year selected: 2023.
- ECDC source dataset validated.
- Missing Norwegian healthcare expenditure investigated.
- Configuration-driven data-cleaning pipeline implemented.
- Complete-case analytical dataset generated.
- Country exclusion report generated.
- Initial automated software testing implemented.
- All 12 Day 3 automated tests passed.
- Descriptive statistical analysis and country rankings generated.
- Five potential outliers identified and retained.
- All 23 Day 4 tests passed; commit `4bd5e24` pushed.
- Seven visualisation designs exported as 14 files.
- All 31 Day 5 automated tests passed in 6.70 seconds.
- Final visual review and Day 5 commit remain pending.
- Final raw data integrity verification completed.

### Current Analytical Dataset

- Target population: 30 EU/EEA countries.
- Analytical sample: 23 countries.
- Complete-case coverage: 76.7%.
- Primary observation year: 2023.
- Primary exposure: healthcare expenditure as percentage of GDP.
- Outcome: reported chlamydia notification rate per 100,000 population.

### Remaining Work

- Final visual inspection and Day 5 version control.
- Supplementary 2024 analysis (if feasible).
- Pearson and Spearman correlation analysis.
- Sensitivity analysis.
- Economic observation quality flag assessment.
- Eurostat data reuse verification.
- Automated rebuild pipeline.
- Additional software testing.
- Fresh-clone reproducibility verification.
- Completion of historical development documentation.
- One-page scientific report.
- Project presentation.
- Short project demonstration video.
- Final GitHub submission.
