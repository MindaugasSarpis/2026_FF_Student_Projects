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

The selected primary analysis year is 2023, following coverage comparison with 2024.

The supplementary 2024 analysis has been completed and verified.

The primary analysis includes 23 complete-case countries, while the supplementary analysis includes 22 complete-case countries.

Matched-country analysis was performed using the 22 countries with complete observations in both analytical years.

All 71 automated project tests passed successfully.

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
### Day 6 — Correlation and Sensitivity Analysis

#### 1. Previous Development Session Verification

Before initiating the correlation analysis,
the final reproducibility and version control
results from Day 5 were documented.

#### 2. Statistical Analysis Methodology

##### Study Design

The project uses an exploratory cross-sectional
ecological study design.

Individual EU/EEA countries constitute the units
of analysis.

The primary analysis uses the 2023 complete-case
dataset containing 23 countries.

##### Research Question

Is healthcare expenditure as a percentage of GDP
associated with reported chlamydia notification
rates across EU/EEA countries?

##### Analytical Variables

| Role | Variable | Unit |
|---|---|---|
| Outcome | chlamydia_rate | Notifications per 100,000 population |
| Primary exposure | health_pct_gdp | Percentage of GDP |
| Secondary exposure | health_eur_capita | EUR per inhabitant |
| Secondary exposure | gdp_eur_capita | EUR per inhabitant |

##### Statistical Methods

Two correlation methods were selected:

- Spearman rank correlation
- Pearson product-moment correlation

Spearman correlation was selected as the primary
statistical method because the descriptive
analysis identified substantial right-skewness
and potential outliers.

Pearson correlation was selected as a complementary
method for evaluating linear associations.

The methodological decision was established
before calculating the correlation results.

##### Statistical Hypotheses

The primary null hypothesis states that there is
no monotonic association between healthcare
expenditure as a percentage of GDP and reported
chlamydia notification rates.

The alternative hypothesis states that a non-zero
monotonic association exists.

Two-sided hypothesis testing was selected.

##### Statistical Parameters

| Parameter | Selected value |
|---|---|
| Significance threshold | 0.05 |
| Confidence level | 95% |
| Hypothesis testing | Two-sided |
| Country weighting | Equal weighting |
| Missing data strategy | Complete-case analysis |
| Bootstrap method | Paired percentile bootstrap |
| Bootstrap repetitions | 10000 |
| Random seed | 42 |

Pearson and Spearman correlation coefficients,
two-sided p-values, confidence intervals and
sample sizes will be reported.

Bootstrap resampling will preserve the paired
exposure and outcome values of each country.

Non-finite bootstrap correlation estimates,
including those caused by constant resampled
variables, will be identified and reported.

The random seed will be fixed to support
computational reproducibility.

The primary inferential analysis concerns
the Spearman correlation between healthcare
expenditure as a percentage of GDP and
chlamydia notification rates.

Complementary, secondary and sensitivity
analyses will be interpreted as exploratory.

No formal multiple-testing adjustment is
planned for these exploratory comparisons.

##### Sensitivity Analysis

Potential outliers identified during Day 4
will be retained in the main analysis.

Sensitivity analyses will investigate whether
these observations influence the estimated
associations.

| Analysis | Exclusion | Expected sample size |
|---|---|---:|
| Main analysis | None | 23 |
| Sensitivity A | Denmark and Iceland | 21 |
| Sensitivity B | Ireland, Luxembourg and Liechtenstein | 20 |
| Sensitivity C | All five potential outlier countries | 18 |
| Leave-one-out | One country per iteration | 22 |

The GDP outlier exclusion is particularly
relevant to the GDP per capita association.

Outlier exclusions are supplementary analytical
procedures rather than modifications to the
primary analytical dataset.

A supplementary 2024 analysis is planned,
subject to successful data validation.

##### Interpretation and Limitations

Statistical association will not be interpreted
as evidence of causation.

Reported chlamydia notification rates do not
necessarily represent the true incidence or
prevalence of chlamydia infections.

Differences in testing availability, screening
policies, diagnostic practices and surveillance
systems may influence notification rates.

Healthcare expenditure as a percentage of GDP
represents relative national healthcare spending
rather than expenditure specifically allocated
to sexual health services.

The ecological study design does not permit
individual-level conclusions.

The small analytical sample and possible
dependence between European countries limit
the interpretation of conventional p-values
and confidence intervals.

Bootstrap confidence intervals are approximate
and assume that countries can be treated as
independent, exchangeable observations.

Statistical significance will not be interpreted
as equivalent to clinical or public health
importance.

All findings will be interpreted within the
exploratory nature of the project.

##### Final Figure Reproducibility Verification

The following commands were executed:

```bash
shasum -a 256 results/figures/*.png results/figures/*.pdf \
> /tmp/cern_figures_after_tests.txt

diff /tmp/cern_figures_second_run.txt \
/tmp/cern_figures_after_tests.txt
```

The checksum comparison returned no differences.

All 14 generated figure files retained identical
SHA-256 checksums following automated testing.

##### Final PDF Metadata Verification

The following command was executed:

```bash
python - <<'PY'
from pathlib import Path

for path in sorted(Path("results/figures").glob("*.pdf")):
    content = path.read_bytes()

    print(
        path.name,
        "| CreationDate:", b"/CreationDate" in content,
        "| ModDate:", b"/ModDate" in content
    )
PY
```

The following results were obtained:

```text
01_distributions.pdf | CreationDate: False | ModDate: False
02_boxplots.pdf | CreationDate: False | ModDate: False
03_chlamydia_country_ranking.pdf | CreationDate: False | ModDate: False
04_health_expenditure_country_ranking.pdf | CreationDate: False | ModDate: False
05_exposure_scatterplots.pdf | CreationDate: False | ModDate: False
06_primary_scatterplot.pdf | CreationDate: False | ModDate: False
07_primary_scatterplot_log.pdf | CreationDate: False | ModDate: False
```

Neither creation nor modification timestamp
markers were detected in any generated PDF.

All seven PDF files decreased in size by exactly
40 bytes following the metadata modification.

The combined reduction was 280 bytes.

Repeated successful executions and post-test
checksum comparisons demonstrated byte-for-byte
figure reproducibility within the current
local software environment.

##### Day 5 Maintenance Commit

The following files were staged:

```bash
git add README.md
git add scripts/create_visualisations.py
git add results/figures/*.pdf
```

The staged changes were inspected using:

```bash
git diff --cached --check
git diff --cached --stat
git status --short
```

Nine modified files were identified:

- README.md
- scripts/create_visualisations.py
- Seven generated PDF figures

The following commands were executed:

```bash
git commit -m "Day 5: Ensure deterministic PDF exports and complete reproducibility documentation"

git pull --rebase origin main

git push origin main

git status

git log --oneline -5
```

The maintenance commit was successfully created:

```text
da8ccc1 Day 5: Ensure deterministic PDF exports and complete reproducibility documentation
```

Commit statistics:

- 9 files changed
- 359 insertions
- 27 deletions

The remote repository was successfully updated:

```text
79afd41..da8ccc1 main -> main
```

The local branch was aligned with origin/main.

The working tree was clean.

##### Remaining Formatting Issues

The staged whitespace verification identified
two trailing whitespace warnings in README.md:

```text
Pauli_Ahmetzeki/README.md:4540: trailing whitespace.
Pauli_Ahmetzeki/README.md:4573: trailing whitespace.
```

These warnings remained in the maintenance commit.

They did not affect executable Python code,
analytical results or generated figures.

Their correction was deferred to Day 6.

##### Day 5 Final Status

| Verification criterion | Result |
|---|---|
| Automated tests | 31 passed |
| Source integrity checks | 6 passed |
| Manual figure assessment | 7 figures reviewed |
| Generated figure files | 14 |
| Repeated-execution reproducibility | Passed |
| Post-test figure checksum comparison | Passed |
| PDF timestamp suppression | Verified |
| Git commit | Successful |
| Git push | Successful |
| Working tree | Clean |
| Remaining README whitespace warnings | 2 |

Day 5 scientific visualisation and local
figure reproducibility objectives were completed.

Cross-platform reproducibility remains subject
to subsequent fresh-environment testing.

#### 3. Statistical Configuration and Environment

The existing project configuration was extended
to include statistical analysis parameters and
sensitivity analysis settings.

The previous configuration properties were
preserved.

##### Statistical Configuration

The following properties were added to config.json:

```json
"statistical_analysis": {
    "primary_method": "spearman",
    "complementary_method": "pearson",
    "alpha": 0.05,
    "confidence_level": 0.95,
    "alternative": "two-sided",
    "bootstrap_iterations": 10000,
    "random_seed": 42
},
"sensitivity_analysis": {
    "outcome_outlier_countries": ["DK", "IS"],
    "gdp_outlier_countries": ["IE", "LU", "LI"],
    "leave_one_out": true,
    "supplementary_year": 2024
}
```

The configuration was validated using:

```bash
python -m json.tool config.json
```

The JSON configuration was successfully parsed.

<details>
<summary>Complete updated config.json</summary>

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
    "figures_directory": "results/figures",
    "statistical_analysis": {
        "primary_method": "spearman",
        "complementary_method": "pearson",
        "alpha": 0.05,
        "confidence_level": 0.95,
        "alternative": "two-sided",
        "bootstrap_iterations": 10000,
        "random_seed": 42
    },
    "sensitivity_analysis": {
        "outcome_outlier_countries": ["DK", "IS"],
        "gdp_outlier_countries": ["IE", "LU", "LI"],
        "leave_one_out": true,
        "supplementary_year": 2024
    }
}
```

</details>

##### Statistical Library Verification

The following command was executed:

```bash
python - <<'PY'
import numpy
import pandas
import scipy
import matplotlib

print("NumPy:", numpy.__version__)
print("pandas:", pandas.__version__)
print("SciPy:", scipy.__version__)
print("Matplotlib:", matplotlib.__version__)

from scipy.stats import pearsonr, spearmanr, bootstrap

print("Required statistical functions imported successfully.")
PY
```

Actual output:

```text
NumPy: 2.5.5
pandas: 3.1.2
SciPy: 1.18.1
Matplotlib: 3.11.2
Required statistical functions imported successfully.
```

No additional package installation was required.

##### File Preparation

The following files were created using Visual Studio Code:

- scripts/correlation_analysis.py
- tests/test_correlation_analysis.py

Both files were initially empty.

The preparation stage was verified using:

```bash
python -m json.tool config.json

ls -l scripts/correlation_analysis.py
ls -l tests/test_correlation_analysis.py

git diff --check
git diff --stat
git status --short --untracked-files=all
```

Both Python files initially had a size of zero bytes.

The following changes were reported:

```text
2 files changed, 346 insertions(+), 4 deletions(-)
 M README.md
 M config.json
?? scripts/correlation_analysis.py
?? tests/test_correlation_analysis.py
```

No whitespace warnings were reported.

The changes were retained locally pending
completion of the Day 6 implementation.

#### 4. Correlation Analysis Implementation

##### Implementation File

`scripts/correlation_analysis.py`

The statistical analysis script was developed
using Python and Visual Studio Code.

The script reads the existing validated
complete-case analytical dataset.

It does not modify the original raw data or
the processed analytical dataset.

##### Implementation Components

The script contains the following components:

1. Library imports.
2. Configuration loading.
3. Analytical dataset validation.
4. Pearson and Spearman correlation calculations.
5. Paired percentile bootstrap confidence intervals.
6. Reusable exposure-outcome analysis function.
7. Main correlation analysis.
8. Outlier sensitivity analyses.
9. Leave-one-out analysis.
10. Leave-one-out summary generation.
11. Statistical output validation.
12. Human-readable report generation.
13. Main execution function.
14. Direct script execution.

##### Bootstrap Implementation

Bootstrap resampling was implemented using
NumPy vectorised operations.

A fixed random seed of 42 was used.

Each analysis generates 10000 paired
bootstrap samples.

The same resampling indices are applied
to the exposure and outcome variables,
preserving country-level pairing.

For Spearman correlation, ranks are
recalculated independently within each
bootstrap sample using scipy.stats.rankdata.

Average ranks are used for tied observations.

For Pearson correlation, the original
resampled numerical values are used.

Non-finite estimates resulting from
constant bootstrap samples are excluded
from percentile calculations.

The numbers of valid and invalid bootstrap
estimates are retained in the output.

The confidence interval is calculated from
the 2.5th and 97.5th percentiles of the
valid bootstrap correlation estimates.

The implementation uses vectorised NumPy
calculations rather than repeatedly calling
the SciPy bootstrap function.

##### Statistical Significance

Two-sided p-values are calculated using
scipy.stats.pearsonr and scipy.stats.spearmanr.

Spearman p-values use an asymptotic
approximation and should be interpreted
cautiously given the small sample size.

No formal multiple-comparison adjustment
is applied.

Secondary and sensitivity analyses are
considered exploratory.

##### Leave-One-Out Analysis

Each country is excluded individually,
and the correlation coefficients are
recalculated.

The absolute change relative to the main
correlation coefficient is recorded.

The most influential country is identified
separately for each exposure and method.

Bootstrap confidence intervals are not
recalculated for every leave-one-out
iteration because this procedure is
intended as an influence diagnostic.

##### Planned Output Files

| File | Purpose |
|---|---|
| results/correlation_results.csv | Main correlation estimates |
| results/sensitivity_results.csv | Outlier sensitivity estimates |
| results/leave_one_out_results.csv | Individual country exclusion results |
| results/leave_one_out_summary.csv | Summary of country influence |
| results/correlation_summary.txt | Human-readable statistical report |

##### Complete Python Source Code

<details>
<summary>scripts/correlation_analysis.py</summary>

```python

"""
Correlation and sensitivity analysis.

This script investigates associations between
reported chlamydia notification rates and
national economic and healthcare expenditure
indicators across EU/EEA countries.
"""

# ============================================================
# 1. Import required libraries
# ============================================================

import json
from pathlib import Path

import numpy as np
import pandas as pd

from scipy.stats import pearsonr, spearmanr, rankdata


# ============================================================
# 2. Load project configuration
# ============================================================

ROOT = Path(__file__).resolve().parents[1]

with open(ROOT / "config.json", encoding="utf-8") as file:
    config = json.load(file)

YEAR = config["analysis_year"]

PROCESSED = ROOT / config["processed_data_directory"]
RESULTS = ROOT / config["results_directory"]

RESULTS.mkdir(parents=True, exist_ok=True)

OUTCOME = config["outcome"]
PRIMARY = config["primary_exposure"]

EXPOSURES = [
    PRIMARY,
    *config["secondary_exposures"]
]

STATISTICS = config["statistical_analysis"]
SENSITIVITY = config["sensitivity_analysis"]

METHODS = [
    STATISTICS["primary_method"],
    STATISTICS["complementary_method"]
]

ALPHA = STATISTICS["alpha"]
CONFIDENCE = STATISTICS["confidence_level"]
ALTERNATIVE = STATISTICS["alternative"]
ITERATIONS = STATISTICS["bootstrap_iterations"]
SEED = STATISTICS["random_seed"]


# ============================================================
# 3. Load and validate analytical dataset
# ============================================================

def load_dataset():

    df = pd.read_csv(
        PROCESSED / "analysis_dataset.csv"
    )

    required = [
        "country",
        "geo",
        "year",
        OUTCOME,
        *EXPOSURES
    ]

    assert set(required).issubset(df.columns)

    assert df["year"].eq(YEAR).all()

    assert df["geo"].is_unique

    assert df[required].notna().all().all()

    assert np.isfinite(
        df[[OUTCOME, *EXPOSURES]].to_numpy()
    ).all()

    assert len(df) >= 4

    return df.sort_values("geo").reset_index(drop=True)


# ============================================================
# 4. Calculate correlation coefficients and p-values
# ============================================================

def calculate_correlation(x, y, method):

    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)

    if len(x) != len(y):
        raise ValueError("Paired arrays must have equal lengths.")

    if len(x) < 3:
        raise ValueError("At least three observations are required.")

    if not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError("Non-finite observations detected.")

    if np.ptp(x) == 0 or np.ptp(y) == 0:
        raise ValueError("Correlation requires non-constant variables.")

    if method == "pearson":

        result = pearsonr(
            x,
            y,
            alternative=ALTERNATIVE
        )

    elif method == "spearman":

        result = spearmanr(
            x,
            y,
            alternative=ALTERNATIVE
        )

    else:

        raise ValueError(
            f"Unsupported correlation method: {method}"
        )

    return (
        float(result.statistic),
        float(result.pvalue)
    )


# ============================================================
# 5. Paired bootstrap confidence intervals
# ============================================================

def bootstrap_interval(
    x,
    y,
    method,
    iterations=ITERATIONS,
    confidence=CONFIDENCE,
    seed=SEED
):

    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)

    if len(x) != len(y) or len(x) < 3:
        raise ValueError("Invalid paired bootstrap input.")

    if not np.isfinite(x).all() or not np.isfinite(y).all():
        raise ValueError("Non-finite bootstrap input.")

    if iterations < 1 or not 0 < confidence < 1:
        raise ValueError("Invalid bootstrap parameters.")

    rng = np.random.default_rng(seed)

    n = len(x)

    indices = rng.integers(
        0,
        n,
        size=(iterations, n)
    )

    x_samples = x[indices]
    y_samples = y[indices]

    if method == "spearman":

        x_samples = rankdata(
            x_samples,
            axis=1
        )

        y_samples = rankdata(
            y_samples,
            axis=1
        )

    elif method != "pearson":

        raise ValueError(
            f"Unsupported bootstrap method: {method}"
        )

    x_centered = (
        x_samples
        - x_samples.mean(axis=1, keepdims=True)
    )

    y_centered = (
        y_samples
        - y_samples.mean(axis=1, keepdims=True)
    )

    numerator = np.sum(
        x_centered * y_centered,
        axis=1
    )

    denominator = np.sqrt(
        np.sum(x_centered ** 2, axis=1)
        * np.sum(y_centered ** 2, axis=1)
    )

    estimates = np.full(
        iterations,
        np.nan,
        dtype=float
    )

    np.divide(
        numerator,
        denominator,
        out=estimates,
        where=denominator > 0
    )

    valid = estimates[np.isfinite(estimates)]

    valid = np.clip(valid, -1.0, 1.0)

    invalid_count = iterations - len(valid)

    if len(valid) < 2:
        raise ValueError(
            "Insufficient valid bootstrap estimates."
        )

    tail = (1 - confidence) / 2

    lower, upper = np.quantile(
        valid,
        [tail, 1 - tail]
    )

    return (
        float(lower),
        float(upper),
        int(len(valid)),
        int(invalid_count)
    )


# ============================================================
# 6. Analyse all exposure-outcome associations
# ============================================================

def analyse_dataset(
    df,
    scenario,
    excluded_countries=None
):

    if excluded_countries is None:
        excluded_countries = []

    records = []

    for exposure in EXPOSURES:

        x = df[exposure].to_numpy(dtype=float)
        y = df[OUTCOME].to_numpy(dtype=float)

        for method in METHODS:

            coefficient, p_value = calculate_correlation(
                x,
                y,
                method
            )

            lower, upper, valid, invalid = bootstrap_interval(
                x,
                y,
                method
            )

            records.append({
                "year": YEAR,
                "scenario": scenario,
                "exposure": exposure,
                "outcome": OUTCOME,
                "method": method,
                "n": len(df),
                "coefficient": coefficient,
                "p_value": p_value,
                "ci_lower": lower,
                "ci_upper": upper,
                "confidence_level": CONFIDENCE,
                "bootstrap_iterations": ITERATIONS,
                "bootstrap_valid": valid,
                "bootstrap_invalid": invalid,
                "significant": p_value < ALPHA,
                "excluded_countries": ";".join(
                    sorted(excluded_countries)
                )
            })

    return pd.DataFrame(records)


# ============================================================
# 7. Main analysis
# ============================================================

def run_main_analysis(df):

    return analyse_dataset(
        df,
        scenario="main"
    )


# ============================================================
# 8. Outlier sensitivity analyses
# ============================================================

def run_sensitivity_analysis(df):

    outcome_outliers = set(
        SENSITIVITY["outcome_outlier_countries"]
    )

    gdp_outliers = set(
        SENSITIVITY["gdp_outlier_countries"]
    )

    scenarios = {
        "exclude_outcome_outliers": outcome_outliers,
        "exclude_gdp_outliers": gdp_outliers,
        "exclude_all_outliers": (
            outcome_outliers | gdp_outliers
        )
    }

    results = []

    for scenario, excluded in scenarios.items():

        actual_exclusions = (
            excluded & set(df["geo"])
        )

        subset = df.loc[
            ~df["geo"].isin(actual_exclusions)
        ].copy()

        result = analyse_dataset(
            subset,
            scenario=scenario,
            excluded_countries=actual_exclusions
        )

        results.append(result)

    return pd.concat(
        results,
        ignore_index=True
    )


# ============================================================
# 9. Leave-one-out analysis
# ============================================================

def run_leave_one_out(df, main_results):

    records = []

    for _, country in df.iterrows():

        subset = df.loc[
            df["geo"] != country["geo"]
        ]

        for exposure in EXPOSURES:

            for method in METHODS:

                coefficient, p_value = calculate_correlation(
                    subset[exposure],
                    subset[OUTCOME],
                    method
                )

                reference = main_results.loc[
                    (main_results["exposure"] == exposure)
                    & (main_results["method"] == method),
                    "coefficient"
                ].iloc[0]

                change = coefficient - reference

                records.append({
                    "year": YEAR,
                    "exposure": exposure,
                    "outcome": OUTCOME,
                    "method": method,
                    "excluded_country": country["country"],
                    "excluded_geo": country["geo"],
                    "n": len(subset),
                    "coefficient": coefficient,
                    "p_value": p_value,
                    "main_coefficient": reference,
                    "change_from_main": change,
                    "absolute_change": abs(change)
                })

    return pd.DataFrame(records)


# ============================================================
# 10. Summarise leave-one-out results
# ============================================================

def summarise_leave_one_out(results):

    records = []

    for (exposure, method), group in results.groupby(
        ["exposure", "method"],
        sort=False
    ):

        influential = group.loc[
            group["absolute_change"].idxmax()
        ]

        records.append({
            "year": YEAR,
            "exposure": exposure,
            "method": method,
            "iterations": len(group),
            "main_coefficient": group[
                "main_coefficient"
            ].iloc[0],
            "minimum_coefficient": group[
                "coefficient"
            ].min(),
            "maximum_coefficient": group[
                "coefficient"
            ].max(),
            "maximum_absolute_change": influential[
                "absolute_change"
            ],
            "most_influential_country": influential[
                "excluded_country"
            ],
            "most_influential_geo": influential[
                "excluded_geo"
            ]
        })

    return pd.DataFrame(records)


# ============================================================
# 11. Validate generated statistical results
# ============================================================

def validate_results(results):

    assert results["coefficient"].between(
        -1, 1
    ).all()

    assert results["p_value"].between(
        0, 1
    ).all()

    assert results["ci_lower"].between(
        -1, 1
    ).all()

    assert results["ci_upper"].between(
        -1, 1
    ).all()

    assert (
        results["ci_lower"]
        <= results["ci_upper"]
    ).all()

    assert (
        results["bootstrap_valid"]
        + results["bootstrap_invalid"]
        == results["bootstrap_iterations"]
    ).all()

    assert (
        results["significant"]
        == (results["p_value"] < ALPHA)
    ).all()


# ============================================================
# 12. Create readable statistical report
# ============================================================

def create_summary(
    df,
    main_results,
    sensitivity_results,
    loo_summary
):

    lines = [
        "=" * 70,
        "CORRELATION AND SENSITIVITY ANALYSIS",
        "=" * 70,
        f"Analysis year: {YEAR}",
        f"Countries included: {len(df)}",
        f"Primary exposure: {PRIMARY}",
        f"Outcome: {OUTCOME}",
        f"Primary method: {METHODS[0]}",
        f"Complementary method: {METHODS[1]}",
        f"Significance threshold: {ALPHA}",
        f"Confidence level: {CONFIDENCE:.0%}",
        f"Bootstrap iterations: {ITERATIONS}",
        f"Random seed: {SEED}",
        "",
        "MAIN ANALYSIS",
        "-" * 70
    ]

    for _, row in main_results.iterrows():

        lines.extend([
            f"Exposure: {row['exposure']}",
            f"Method: {row['method']}",
            f"Sample size: {row['n']}",
            f"Coefficient: {row['coefficient']:.4f}",
            f"P-value: {row['p_value']:.6g}",
            (
                f"{CONFIDENCE:.0%} bootstrap CI: "
                f"[{row['ci_lower']:.4f}, "
                f"{row['ci_upper']:.4f}]"
            ),
            (
                "Invalid bootstrap estimates: "
                f"{row['bootstrap_invalid']}"
            ),
            ""
        ])

    lines.extend([
        "OUTLIER SENSITIVITY ANALYSIS",
        "-" * 70
    ])

    for _, row in sensitivity_results.iterrows():

        lines.append(
            f"{row['scenario']} | "
            f"{row['exposure']} | "
            f"{row['method']} | "
            f"n={row['n']} | "
            f"coefficient={row['coefficient']:.4f} | "
            f"p={row['p_value']:.6g} | "
            f"CI=[{row['ci_lower']:.4f}, "
            f"{row['ci_upper']:.4f}]"
        )

    lines.extend([
        "",
        "LEAVE-ONE-OUT SUMMARY",
        "-" * 70
    ])

    for _, row in loo_summary.iterrows():

        lines.append(
            f"{row['exposure']} | "
            f"{row['method']} | "
            f"range=[{row['minimum_coefficient']:.4f}, "
            f"{row['maximum_coefficient']:.4f}] | "
            f"largest change="
            f"{row['maximum_absolute_change']:.4f} | "
            f"country={row['most_influential_country']}"
        )

    lines.extend([
        "",
        "INTERPRETATION NOTES",
        "-" * 70,
        "All complete-case countries are retained in the main analysis.",
        "Sensitivity analyses are supplementary.",
        "Confidence intervals use paired percentile bootstrapping.",
        "Spearman p-values use the SciPy asymptotic approximation.",
        "Secondary and sensitivity comparisons are exploratory.",
        "P-values are not adjusted for multiple comparisons.",
        "Countries are equally weighted.",
        "Country-level association does not establish causation.",
        "Notification rates may reflect testing and surveillance.",
        "Conventional inference assumes independent observations.",
        "Supplementary 2024 analysis is not included in this script run.",
        ""
    ])

    report = "\n".join(lines)

    path = RESULTS / "correlation_summary.txt"

    path.write_text(
        report,
        encoding="utf-8"
    )

    print(report)


# ============================================================
# 13. Main execution function
# ============================================================

def main():

    df = load_dataset()

    main_results = run_main_analysis(df)

    sensitivity_results = run_sensitivity_analysis(df)

    validate_results(main_results)
    validate_results(sensitivity_results)

    assert len(main_results) == (
        len(EXPOSURES) * len(METHODS)
    )

    assert len(sensitivity_results) == (
        3 * len(EXPOSURES) * len(METHODS)
    )

    main_results.to_csv(
        RESULTS / "correlation_results.csv",
        index=False
    )

    sensitivity_results.to_csv(
        RESULTS / "sensitivity_results.csv",
        index=False
    )

    loo_summary = pd.DataFrame()

    if SENSITIVITY["leave_one_out"]:

        loo_results = run_leave_one_out(
            df,
            main_results
        )

        assert len(loo_results) == (
            len(df) * len(EXPOSURES) * len(METHODS)
        )

        loo_summary = summarise_leave_one_out(
            loo_results
        )

        loo_results.to_csv(
            RESULTS / "leave_one_out_results.csv",
            index=False
        )

        loo_summary.to_csv(
            RESULTS / "leave_one_out_summary.csv",
            index=False
        )

    create_summary(
        df,
        main_results,
        sensitivity_results,
        loo_summary
    )

    print("Correlation analysis completed successfully.")


# ============================================================
# 14. Execute script
# ============================================================

if __name__ == "__main__":

    main()

```

</details>

##### Execution Commands

```bash
python -m py_compile scripts/correlation_analysis.py

python scripts/correlation_analysis.py

ls -lh results/

wc -l \
results/correlation_results.csv \
results/sensitivity_results.csv \
results/leave_one_out_results.csv \
results/leave_one_out_summary.csv

cat results/correlation_results.csv

cat results/leave_one_out_summary.csv
```

##### Actual Execution Results

The Python syntax was checked using:

```bash
python -m py_compile scripts/correlation_analysis.py
```

No syntax errors were reported.

The statistical analysis was executed using:

```bash
python scripts/correlation_analysis.py
```

The script completed successfully.

| Parameter | Actual result |
|---|---|
| Analysis year | 2023 |
| Countries included | 23 |
| Primary statistical method | Spearman |
| Complementary statistical method | Pearson |
| Significance threshold | 0.05 |
| Confidence level | 95% |
| Bootstrap repetitions per estimate | 10000 |
| Random seed | 42 |
| Main correlation estimates | 6 |
| Sensitivity correlation estimates | 18 |
| Leave-one-out estimates | 138 |
| Total bootstrap repetitions | 240000 |

All internal statistical validation assertions passed.

No invalid bootstrap estimates were reported
for the six main correlation calculations.

##### Generated Output Verification

The following command was executed:

```bash
wc -l \
results/correlation_results.csv \
results/sensitivity_results.csv \
results/leave_one_out_results.csv \
results/leave_one_out_summary.csv
```

Actual output:

```text
7 results/correlation_results.csv
19 results/sensitivity_results.csv
139 results/leave_one_out_results.csv
7 results/leave_one_out_summary.csv
172 total
```

All CSV files contained the expected numbers
of data rows and header rows.

| Output file | Data rows |
|---|---:|
| correlation_results.csv | 6 |
| sensitivity_results.csv | 18 |
| leave_one_out_results.csv | 138 |
| leave_one_out_summary.csv | 6 |

The human-readable report was also generated:

`results/correlation_summary.txt`

##### Repository Status

The following commands were executed:

```bash
git diff --check
git status --short --untracked-files=all
```

Actual repository status:

```text
 M README.md
 M config.json
?? results/correlation_results.csv
?? results/correlation_summary.txt
?? results/leave_one_out_results.csv
?? results/leave_one_out_summary.csv
?? results/sensitivity_results.csv
?? scripts/correlation_analysis.py
?? tests/test_correlation_analysis.py
```

No whitespace warnings were reported.

The changes were retained locally pending
completion of statistical testing and
scientific interpretation.

#### 5. Main Correlation Results

The main analysis included all 23 complete-case
EU/EEA countries from the 2023 analytical dataset.

##### Complete Main Results

| Exposure | Method | n | Coefficient | 95% bootstrap CI | p-value |
|---|---|---:|---:|---|---:|
| Healthcare expenditure (% GDP) | Spearman | 23 | 0.2974 | -0.2032 to 0.6614 | 0.168107 |
| Healthcare expenditure (% GDP) | Pearson | 23 | 0.3532 | -0.1235 to 0.6358 | 0.098271 |
| Healthcare expenditure per capita | Spearman | 23 | 0.8093 | 0.5578 to 0.9275 | 0.000002923 |
| Healthcare expenditure per capita | Pearson | 23 | 0.6535 | 0.4362 to 0.9276 | 0.000720630 |
| GDP per capita | Spearman | 23 | 0.8053 | 0.5524 to 0.9270 | 0.000003559 |
| GDP per capita | Pearson | 23 | 0.4305 | 0.2185 to 0.9062 | 0.040301 |

Full numerical precision is retained in:

`results/correlation_results.csv`

Rounded values are used in this documentation
for readability.

##### Primary Statistical Finding

Healthcare expenditure as a percentage of GDP
demonstrated a positive but statistically
non-significant association with reported
chlamydia notification rates.

Spearman correlation:

- Coefficient: 0.2974
- Two-sided p-value: 0.168107
- 95% bootstrap confidence interval:
  -0.2032 to 0.6614
- Sample size: 23 countries

The primary null hypothesis was not rejected
at the prespecified significance threshold
of 0.05.

The confidence interval included zero and
indicated considerable statistical uncertainty.

A non-significant result does not establish
the absence of an association.

##### Complementary Pearson Analysis

The Pearson correlation coefficient for the
primary exposure was 0.3532.

The result was not statistically significant
at the prespecified threshold.

Both statistical methods therefore produced
positive but statistically non-significant
primary associations.

##### Secondary Statistical Findings

Healthcare expenditure per capita and GDP
per capita demonstrated strong positive
Spearman correlations with reported
chlamydia notification rates.

The corresponding Pearson correlations
were also positive.

These findings are exploratory and have
not been adjusted for multiple comparisons
or potential confounding variables.

##### Independent Numerical Verification

The six main correlation coefficients
and corresponding p-values were independently
recalculated using the previously recorded
23-country analytical dataset.

All six coefficients and p-values agreed
with the generated statistical results
to numerical precision.

Independent verification of the bootstrap
confidence intervals and sensitivity results
remains part of the automated testing stage.

#### 6. Sensitivity Analysis Results

Three supplementary outlier-exclusion
scenarios were evaluated.

Potential outliers were retained in
the primary analytical dataset.

##### Complete Sensitivity Results

| Scenario | Exposure | Method | n | Coefficient | 95% CI | p-value |
|---|---|---|---:|---:|---|---:|
| Exclude outcome outliers | health_pct_gdp | Spearman | 21 | 0.1494 | -0.4101 to 0.6272 | 0.518188 |
| Exclude outcome outliers | health_pct_gdp | Pearson | 21 | 0.2670 | -0.5369 to 0.7433 | 0.241960 |
| Exclude outcome outliers | health_eur_capita | Spearman | 21 | 0.7805 | 0.4544 to 0.9281 | 0.000029886 |
| Exclude outcome outliers | health_eur_capita | Pearson | 21 | 0.6725 | 0.4758 to 0.9434 | 0.000838423 |
| Exclude outcome outliers | gdp_eur_capita | Spearman | 21 | 0.7805 | 0.4522 to 0.9357 | 0.000029886 |
| Exclude outcome outliers | gdp_eur_capita | Pearson | 21 | 0.5013 | 0.2652 to 0.9211 | 0.020598 |
| Exclude GDP outliers | health_pct_gdp | Spearman | 20 | 0.6150 | 0.2273 to 0.8175 | 0.003900 |
| Exclude GDP outliers | health_pct_gdp | Pearson | 20 | 0.5439 | 0.2830 to 0.8119 | 0.013174 |
| Exclude GDP outliers | health_eur_capita | Spearman | 20 | 0.7714 | 0.3807 to 0.9529 | 0.000068125 |
| Exclude GDP outliers | health_eur_capita | Pearson | 20 | 0.9079 | 0.7786 to 0.9611 | 3.2411e-08 |
| Exclude GDP outliers | gdp_eur_capita | Spearman | 20 | 0.7714 | 0.3807 to 0.9577 | 0.000068125 |
| Exclude GDP outliers | gdp_eur_capita | Pearson | 20 | 0.9049 | 0.6889 to 0.9681 | 4.26366e-08 |
| Exclude all outliers | health_pct_gdp | Spearman | 18 | 0.5562 | 0.0578 to 0.8328 | 0.016518 |
| Exclude all outliers | health_pct_gdp | Pearson | 18 | 0.7164 | 0.1538 to 0.8953 | 0.000823153 |
| Exclude all outliers | health_eur_capita | Spearman | 18 | 0.6883 | 0.2155 to 0.9370 | 0.001587 |
| Exclude all outliers | health_eur_capita | Pearson | 18 | 0.8756 | 0.2731 to 0.9590 | 1.94253e-06 |
| Exclude all outliers | gdp_eur_capita | Spearman | 18 | 0.6883 | 0.2008 to 0.9458 | 0.001587 |
| Exclude all outliers | gdp_eur_capita | Pearson | 18 | 0.8127 | 0.2261 to 0.9475 | 0.000041591 |

Full numerical precision is retained in:

`results/sensitivity_results.csv`

##### Primary Association Sensitivity

Excluding Denmark and Iceland reduced
the primary Spearman correlation from
0.2974 to 0.1494.

Excluding Ireland, Luxembourg and
Liechtenstein increased the coefficient
to 0.6150.

Excluding all five potential outlier
countries produced a coefficient of 0.5562.

The primary association was therefore
sensitive to the composition of the
analytical sample.

Statistically significant sensitivity
results were not substituted for the
prespecified primary analysis.

##### Secondary Association Sensitivity

Healthcare expenditure per capita and
GDP per capita retained positive
Spearman correlations across all
outlier-exclusion scenarios.

These associations were comparatively
robust to the investigated exclusions.

All sensitivity findings remain
exploratory and should be interpreted
with appropriate caution.

#### 7. Leave-One-Out Analysis Results

Each of the 23 countries was excluded
individually from the analytical dataset.

Three exposure-outcome associations
were evaluated using two correlation
methods.

A total of 138 leave-one-out correlation
estimates were generated.

Each iteration contained 22 countries.

##### Leave-One-Out Summary

| Exposure | Method | Main coefficient | Minimum | Maximum | Maximum absolute change | Most influential country |
|---|---|---:|---:|---:|---:|---|
| health_pct_gdp | Spearman | 0.2974 | 0.2095 | 0.3936 | 0.0961 | Luxembourg |
| health_pct_gdp | Pearson | 0.3532 | 0.2732 | 0.4367 | 0.0835 | Luxembourg |
| health_eur_capita | Spearman | 0.8093 | 0.7820 | 0.8622 | 0.0529 | Italy |
| health_eur_capita | Pearson | 0.6535 | 0.6188 | 0.8595 | 0.2060 | Liechtenstein |
| gdp_eur_capita | Spearman | 0.8053 | 0.7775 | 0.8566 | 0.0512 | Italy |
| gdp_eur_capita | Pearson | 0.4305 | 0.4044 | 0.6763 | 0.2458 | Liechtenstein |

##### Generated Files

- results/leave_one_out_results.csv
- results/leave_one_out_summary.csv

##### Interpretation

All leave-one-out correlation coefficients
remained positive.

Luxembourg was the most influential
individual observation for the primary
exposure under both correlation methods.

Liechtenstein demonstrated substantial
influence on Pearson correlations
involving the per-capita economic and
healthcare expenditure indicators.

Spearman correlations for the secondary
exposures were less sensitive to
individual country exclusions than
the corresponding Pearson correlations.

Influential observations were not
considered erroneous solely because
of their statistical influence.

All complete-case countries were
retained in the primary analysis.

#### 8. Statistical Visualisations

##### Implementation File

`scripts/create_statistical_visualisations.py`

A separate statistical visualisation script
was developed to maintain modularity between
descriptive analysis, correlation analysis
and scientific figure generation.

The script uses the existing analytical
dataset and previously generated statistical
results.

The bootstrap calculations are not repeated
during figure generation.

##### Planned Statistical Figures

| Figure | Description |
|---|---|
| 08 | Correlation estimates and confidence intervals |
| 09 | Outlier sensitivity analysis |
| 10 | Leave-one-out country influence |
| 11 | Pearson and Spearman correlation matrices |

Each figure is exported in PNG and PDF formats.

##### Additional Statistical Outputs

The correlation matrix calculations also
generate two machine-readable CSV files:

- results/spearman_correlation_matrix.csv
- results/pearson_correlation_matrix.csv

These matrices include associations between
the outcome and exposure variables, as well
as associations between the exposure variables.

##### Figure Reproducibility

The deterministic PDF metadata settings
established during Day 5 were retained.

Automatically generated PDF creation and
modification timestamps are suppressed.

PNG files are exported at 300 DPI.

The figures include the analytical year,
main sample size and source attribution.

Lithuania is highlighted in the leave-one-out
influence figure.

##### Complete Python Source Code

<details>
<summary>scripts/create_statistical_visualisations.py</summary>

```python

"""
Statistical visualisations for the correlation analysis.

Generates figures 08-11 in PNG and PDF formats
using the validated analytical dataset and
previously calculated statistical results.
"""

# ============================================================
# 1. Import libraries
# ============================================================

import json
from pathlib import Path

import numpy as np
import pandas as pd

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt


# ============================================================
# 2. Load configuration
# ============================================================

ROOT = Path(__file__).resolve().parents[1]

with open(ROOT / "config.json", encoding="utf-8") as file:
    config = json.load(file)

YEAR = config["analysis_year"]

PROCESSED = ROOT / config["processed_data_directory"]
RESULTS = ROOT / config["results_directory"]
FIGURES = ROOT / config["figures_directory"]

FIGURES.mkdir(parents=True, exist_ok=True)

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

CONFIDENCE = STATISTICS["confidence_level"]


# ============================================================
# 3. Load analytical and statistical results
# ============================================================

df = pd.read_csv(
    PROCESSED / "analysis_dataset.csv"
)

main_results = pd.read_csv(
    RESULTS / "correlation_results.csv"
)

sensitivity_results = pd.read_csv(
    RESULTS / "sensitivity_results.csv"
)

loo_results = pd.read_csv(
    RESULTS / "leave_one_out_results.csv"
)

N = len(df)

assert df["year"].eq(YEAR).all()
assert df["geo"].is_unique
assert df[VARIABLES].notna().all().all()

assert main_results["year"].eq(YEAR).all()
assert sensitivity_results["year"].eq(YEAR).all()
assert loo_results["year"].eq(YEAR).all()

assert main_results["n"].eq(N).all()
assert loo_results["n"].eq(N - 1).all()

assert len(main_results) == (
    len(EXPOSURES) * len(METHODS)
)


# ============================================================
# 4. Figure labels and styling
# ============================================================

LABELS = {
    "chlamydia_rate": "Chlamydia notification rate",
    "health_pct_gdp": "Healthcare expenditure (% GDP)",
    "health_eur_capita": "Healthcare expenditure per capita",
    "gdp_eur_capita": "GDP per capita"
}

SHORT_LABELS = {
    "chlamydia_rate": "Chlamydia\nnotification rate",
    "health_pct_gdp": "Healthcare\n(% GDP)",
    "health_eur_capita": "Healthcare\nper capita",
    "gdp_eur_capita": "GDP\nper capita"
}

METHOD_COLOURS = {
    "spearman": "#2878B5",
    "pearson": "#E18B38"
}

METHOD_MARKERS = {
    "spearman": "o",
    "pearson": "s"
}

SCENARIOS = [
    "main",
    "exclude_outcome_outliers",
    "exclude_gdp_outliers",
    "exclude_all_outliers"
]

SCENARIO_LABELS = {
    "main": "All countries",
    "exclude_outcome_outliers": "Exclude DK and IS",
    "exclude_gdp_outliers": "Exclude GDP outliers",
    "exclude_all_outliers": "Exclude all five outliers"
}

SOURCE = (
    "Sources: ECDC Annual Epidemiological Report 2024, "
    "Table 1; Eurostat tps00207 and nama_10_pc."
)

SUBTITLE = (
    f"EU/EEA complete-case dataset | "
    f"{YEAR} | Main analysis n = {N} countries"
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


# ============================================================
# 5. Reproducible figure export function
# ============================================================

def save_figure(
    fig,
    filename,
    title,
    note=None
):

    fig.suptitle(
        title,
        fontweight="bold",
        y=0.98
    )

    fig.text(
        0.5,
        0.935,
        SUBTITLE,
        ha="center",
        fontsize=9
    )

    if note:

        fig.text(
            0.02,
            0.043,
            note,
            fontsize=8,
            ha="left",
            wrap=True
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
        rect=[0, 0.085, 1, 0.89]
    )

    for extension in ["png", "pdf"]:

        path = FIGURES / f"{filename}.{extension}"

        metadata = (
            {
                "CreationDate": None,
                "ModDate": None
            }
            if extension == "pdf"
            else None
        )

        fig.savefig(
            path,
            dpi=300,
            bbox_inches="tight",
            facecolor="white",
            metadata=metadata
        )

        generated_files.append(path)

        print("Generated:", path.name)

    plt.close(fig)


# ============================================================
# 6. Figure 08: Correlation forest plot
# ============================================================

def create_forest_plot():

    fig, ax = plt.subplots(
        figsize=(12, 7)
    )

    positions = []
    labels = []

    for i, exposure in enumerate(EXPOSURES):

        for j, method in enumerate(METHODS):

            row = main_results.loc[
                (main_results["exposure"] == exposure)
                & (main_results["method"] == method)
            ].iloc[0]

            position = i * 3 + j

            coefficient = row["coefficient"]

            lower = row["ci_lower"]
            upper = row["ci_upper"]

            colour = METHOD_COLOURS[method]

            ax.hlines(
                position,
                lower,
                upper,
                color=colour,
                linewidth=2
            )

            ax.vlines(
                [lower, upper],
                position - 0.09,
                position + 0.09,
                color=colour,
                linewidth=1.5
            )

            ax.scatter(
                coefficient,
                position,
                color=colour,
                marker=METHOD_MARKERS[method],
                s=65,
                zorder=3
            )

            ax.text(
                1.04,
                position,
                f"{coefficient:.3f} "
                f"[{lower:.3f}, {upper:.3f}]",
                va="center",
                fontsize=9,
                transform=ax.get_yaxis_transform(),
                clip_on=False
            )

            positions.append(position)

            labels.append(
                f"{LABELS[exposure]} — "
                f"{method.capitalize()}"
            )

    ax.axvline(
        0,
        color="#555555",
        linestyle="--",
        linewidth=1
    )

    ax.set_yticks(positions)
    ax.set_yticklabels(labels)

    ax.invert_yaxis()

    ax.set_xlim(-1, 1)

    ax.set_xlabel(
        "Correlation coefficient"
    )

    ax.grid(
        axis="x",
        alpha=0.2
    )

    save_figure(
        fig,
        "08_correlation_forest_plot",
        "Correlation estimates and confidence intervals",
        note=(
            f"Horizontal lines represent "
            f"{CONFIDENCE:.0%} paired percentile bootstrap "
            "confidence intervals. All estimates use 23 "
            "countries when the analysis year is 2023."
        )
    )


# ============================================================
# 7. Figure 09: Sensitivity analysis comparison
# ============================================================

def create_sensitivity_plot():

    combined = pd.concat(
        [
            main_results,
            sensitivity_results
        ],
        ignore_index=True
    )

    fig, axes = plt.subplots(
        1,
        3,
        figsize=(16, 7),
        sharey=True
    )

    positions = np.arange(
        len(SCENARIOS)
    )

    offsets = np.linspace(
        -0.12,
        0.12,
        len(METHODS)
    )

    for ax, exposure in zip(
        axes,
        EXPOSURES
    ):

        for offset, method in zip(
            offsets,
            METHODS
        ):

            for position, scenario in enumerate(
                SCENARIOS
            ):

                row = combined.loc[
                    (combined["exposure"] == exposure)
                    & (combined["method"] == method)
                    & (combined["scenario"] == scenario)
                ].iloc[0]

                y = position + offset

                colour = METHOD_COLOURS[method]

                ax.hlines(
                    y,
                    row["ci_lower"],
                    row["ci_upper"],
                    color=colour,
                    linewidth=1.6
                )

                ax.scatter(
                    row["coefficient"],
                    y,
                    color=colour,
                    marker=METHOD_MARKERS[method],
                    s=45,
                    label=(
                        method.capitalize()
                        if position == 0
                        else None
                    ),
                    zorder=3
                )

        ax.axvline(
            0,
            color="#555555",
            linestyle="--",
            linewidth=1
        )

        ax.set_xlim(-1, 1)

        ax.set_title(
            LABELS[exposure]
        )

        ax.set_xlabel(
            "Correlation coefficient"
        )

        ax.grid(
            axis="x",
            alpha=0.2
        )

    scenario_labels = []

    for scenario in SCENARIOS:

        sample_size = combined.loc[
            combined["scenario"] == scenario,
            "n"
        ].iloc[0]

        scenario_labels.append(
            f"{SCENARIO_LABELS[scenario]}\n"
            f"(n = {sample_size})"
        )

    axes[0].set_yticks(positions)
    axes[0].set_yticklabels(scenario_labels)

    axes[0].invert_yaxis()

    axes[-1].legend(
        loc="lower left",
        fontsize=8
    )

    save_figure(
        fig,
        "09_sensitivity_analysis",
        "Sensitivity of correlations to country exclusions",
        note=(
            f"Lines represent {CONFIDENCE:.0%} bootstrap "
            "confidence intervals. Outlier exclusions are "
            "supplementary and do not replace the main analysis."
        )
    )


# ============================================================
# 8. Figure 10: Leave-one-out influence plot
# ============================================================

def create_influence_plot():

    fig, axes = plt.subplots(
        1,
        2,
        figsize=(13, 10),
        sharey=True,
        sharex=True
    )

    primary_results = loo_results.loc[
        loo_results["exposure"] == PRIMARY
    ].copy()

    primary_method = METHODS[0]

    country_order = primary_results.loc[
        primary_results["method"] == primary_method
    ].sort_values(
        "change_from_main"
    )["excluded_geo"].tolist()

    for ax, method in zip(
        axes,
        METHODS
    ):

        subset = primary_results.loc[
            primary_results["method"] == method
        ].set_index(
            "excluded_geo"
        ).loc[
            country_order
        ].reset_index()

        colours = [
            "#E18B38" if geo == "LT"
            else "#2878B5"
            for geo in subset["excluded_geo"]
        ]

        bars = ax.barh(
            subset["excluded_country"],
            subset["change_from_main"],
            color=colours
        )

        for bar, geo in zip(
            bars,
            subset["excluded_geo"]
        ):

            if geo == "LT":

                bar.set_hatch("///")
                bar.set_edgecolor("black")

        ax.axvline(
            0,
            color="#555555",
            linewidth=1
        )

        ax.set_title(
            method.capitalize()
        )

        ax.set_xlabel(
            "Change from main correlation"
        )

        ax.grid(
            axis="x",
            alpha=0.2
        )

        ax.set_axisbelow(True)

    limit = (
        primary_results["absolute_change"].max()
        * 1.15
    )

    axes[0].set_xlim(
        -limit,
        limit
    )

    save_figure(
        fig,
        "10_leave_one_out_influence",
        "Influence of individual countries on the primary association",
        note=(
            "Positive values indicate an increase after "
            "country exclusion; negative values indicate "
            "a decrease. Lithuania is highlighted."
        )
    )


# ============================================================
# 9. Figure 11: Correlation matrices
# ============================================================

def create_correlation_matrices():

    fig, axes = plt.subplots(
        1,
        2,
        figsize=(14, 7)
    )

    labels = [
        SHORT_LABELS[variable]
        for variable in VARIABLES
    ]

    for ax, method in zip(
        axes,
        METHODS
    ):

        matrix = df[VARIABLES].corr(
            method=method
        )

        assert np.allclose(
            matrix.to_numpy(),
            matrix.to_numpy().T
        )

        assert np.allclose(
            np.diag(matrix),
            1
        )

        image = ax.imshow(
            matrix,
            cmap="RdBu_r",
            vmin=-1,
            vmax=1
        )

        for i in range(len(VARIABLES)):

            for j in range(len(VARIABLES)):

                value = matrix.iloc[i, j]

                ax.text(
                    j,
                    i,
                    f"{value:.2f}",
                    ha="center",
                    va="center",
                    color=(
                        "white"
                        if abs(value) > 0.65
                        else "black"
                    ),
                    fontweight="normal"
                )

        ax.set_xticks(
            range(len(VARIABLES))
        )

        ax.set_yticks(
            range(len(VARIABLES))
        )

        ax.set_xticklabels(
            labels,
            fontsize=8
        )

        ax.set_yticklabels(
            labels,
            fontsize=8
        )

        ax.set_title(
            f"{method.capitalize()} correlation"
        )

        fig.colorbar(
            image,
            ax=ax,
            fraction=0.046,
            pad=0.04
        )

        matrix.to_csv(
            RESULTS / f"{method}_correlation_matrix.csv"
        )

    save_figure(
        fig,
        "11_correlation_matrices",
        "Correlation structure of the analytical variables",
        note=(
            "Matrices show unadjusted bivariate correlations. "
            "Associations between economic indicators do not "
            "establish independent effects."
        )
    )


# ============================================================
# 10. Execute and validate figure generation
# ============================================================

def main():

    create_forest_plot()

    create_sensitivity_plot()

    create_influence_plot()

    create_correlation_matrices()

    assert len(generated_files) == 8

    for path in generated_files:

        assert path.is_file()

        assert path.stat().st_size > 0

    print()

    print("=" * 60)

    print("STATISTICAL VISUALISATION SUMMARY")

    print("=" * 60)

    print("Analysis year:", YEAR)

    print("Countries included:", N)

    print("Figure designs generated:", 4)

    print("Figure files generated:", len(generated_files))

    print("Correlation matrix CSV files generated:", 2)

    print("Output directory:", FIGURES)

    print("Statistical visualisation completed successfully.")


if __name__ == "__main__":

    main()

```

</details>

##### Execution Commands

```bash
python -m py_compile scripts/create_statistical_visualisations.py

python scripts/create_statistical_visualisations.py

ls -lh results/figures/

ls -lh results/*correlation_matrix.csv

cat results/spearman_correlation_matrix.csv

cat results/pearson_correlation_matrix.csv

find results/figures -name "*.png" | wc -l

find results/figures -name "*.pdf" | wc -l
```

##### Repeated-Execution Reproducibility Verification

```bash
python scripts/create_statistical_visualisations.py && \
shasum -a 256 results/figures/{08,09,10,11}_* \
> /tmp/cern_statistical_figures_first.txt && \
python scripts/create_statistical_visualisations.py && \
shasum -a 256 results/figures/{08,09,10,11}_* \
> /tmp/cern_statistical_figures_second.txt && \
diff /tmp/cern_statistical_figures_first.txt \
/tmp/cern_statistical_figures_second.txt
```

The shell AND operator was used to prevent
checksum verification from continuing
following an unsuccessful script execution.

This improvement was introduced following
the Day 5 troubleshooting experience.

##### Actual Execution Results

The statistical visualisation script was
successfully checked for Python syntax errors:

```bash
python -m py_compile scripts/create_statistical_visualisations.py
```

No syntax errors were reported.

The script was executed using:

```bash
python scripts/create_statistical_visualisations.py
```

The following statistical figures were generated:

| Figure | PNG size | PDF size |
|---|---:|---:|
| 08_correlation_forest_plot | 223 KB | 31 KB |
| 09_sensitivity_analysis | 251 KB | 33 KB |
| 10_leave_one_out_influence | 242 KB | 31 KB |
| 11_correlation_matrices | 305 KB | 43 KB |

File sizes are approximate values reported
by the terminal command ls -lh.

Two additional correlation matrix files
were generated:

| File | Size |
|---|---:|
| spearman_correlation_matrix.csv | 375 bytes |
| pearson_correlation_matrix.csv | 379 bytes |

The statistical visualisation summary reported:

- Analysis year: 2023
- Countries included: 23
- Figure designs generated: 4
- Figure files generated: 8
- Correlation matrix CSV files generated: 2

The complete project figure count was verified
using:

```bash
find results/figures -name "*.png" | wc -l

find results/figures -name "*.pdf" | wc -l
```

Actual output:

```text
11
11
```

The project contained 11 figure designs,
each exported in PNG and PDF formats.

A total of 22 figure files were present.

##### Correlation Matrix Results

The correlation matrices were inspected using:

```bash
cat results/spearman_correlation_matrix.csv

cat results/pearson_correlation_matrix.csv
```

###### Spearman Correlation Matrix

| Variable | chlamydia_rate | health_pct_gdp | health_eur_capita | gdp_eur_capita |
|---|---:|---:|---:|---:|
| chlamydia_rate | 1.0000 | 0.2974 | 0.8093 | 0.8053 |
| health_pct_gdp | 0.2974 | 1.0000 | 0.2213 | 0.1561 |
| health_eur_capita | 0.8093 | 0.2213 | 1.0000 | 0.9881 |
| gdp_eur_capita | 0.8053 | 0.1561 | 0.9881 | 1.0000 |

###### Pearson Correlation Matrix

| Variable | chlamydia_rate | health_pct_gdp | health_eur_capita | gdp_eur_capita |
|---|---:|---:|---:|---:|
| chlamydia_rate | 1.0000 | 0.3532 | 0.6535 | 0.4305 |
| health_pct_gdp | 0.3532 | 1.0000 | 0.0033 | -0.3091 |
| health_eur_capita | 0.6535 | 0.0033 | 1.0000 | 0.9404 |
| gdp_eur_capita | 0.4305 | -0.3091 | 0.9404 | 1.0000 |

Both matrices were symmetric and contained
diagonal values of 1.

The outcome-to-exposure coefficients agreed
with the main correlation results to numerical
precision.

Full numerical precision is retained in:

- results/spearman_correlation_matrix.csv
- results/pearson_correlation_matrix.csv

###### Exposure-to-Exposure Associations

Healthcare expenditure per capita and GDP
per capita demonstrated a particularly
strong positive association.

Spearman correlation: 0.9881

Pearson correlation: 0.9404

These indicators therefore capture substantially
overlapping economic characteristics.

Their strong association is partly expected
because healthcare expenditure per capita
is mathematically related to GDP per capita
and healthcare expenditure as a share of GDP,
subject to consistent indicator definitions.

Their separate bivariate associations with
chlamydia notification rates cannot establish
independent effects.

Including both indicators simultaneously in
a multivariable regression model could
introduce substantial multicollinearity.

Given the exploratory study design and
small analytical sample, the project retains
its planned bivariate correlation methodology.

##### Manual Visual Quality Assessment

All four statistical figure designs were
manually reviewed following successful
figure generation.

| Verification criterion | Result |
|---|---|
| Readable figure titles and subtitles | Passed |
| Correct displayed correlation coefficients | Passed |
| Confidence interval representation | Passed |
| Visible zero-correlation reference lines | Passed |
| Distinguishable statistical methods | Passed |
| Correct sensitivity analysis sample sizes | Passed |
| Readable country names | Passed |
| Consistent influence plot scales | Passed |
| Correct correlation matrix colour scales | Passed |
| Consistent source attribution | Passed |
| No visible clipping or overlapping labels | Passed |

All four statistical figure designs were
accepted following manual visual assessment.

Minor cosmetic limitations included additional
white space between figure titles and plotting
areas.

The GDP outlier countries were not individually
named in the sensitivity figure but were
documented in the statistical methodology.

These limitations did not affect the analytical
results or their interpretation.

The project now contains 11 scientific figure
designs exported as 22 figure files.

##### Reproducibility Verification Results

The statistical visualisation script was
successfully executed twice.

Both executions generated all eight
statistical figure files.

SHA-256 checksums were calculated after
each execution.

The checksum comparison returned no
differences.

All eight statistical figure files were
therefore byte-for-byte reproducible
across the two successful executions
within the current local environment.

A non-fatal Matplotlib font weight
warning was reported during both runs.

The warning did not prevent successful
figure generation or identical checksums.

An additional reproducibility verification
including the correlation matrix CSV files
is planned following correction of the
font weight warning.

###### Post-Correction Reproducibility Verification

Following correction of the Matplotlib font
weight warning, reproducibility verification
was extended to include both correlation
matrix CSV files.

The following command was executed:

```bash
python scripts/create_statistical_visualisations.py && \
shasum -a 256 results/figures/{08,09,10,11}_* \
results/*correlation_matrix.csv \
> /tmp/cern_statistical_figures_first.txt && \
python scripts/create_statistical_visualisations.py && \
shasum -a 256 results/figures/{08,09,10,11}_* \
results/*correlation_matrix.csv \
> /tmp/cern_statistical_figures_second.txt && \
diff /tmp/cern_statistical_figures_first.txt \
/tmp/cern_statistical_figures_second.txt
```

Both script executions completed successfully.

No font weight warnings were reported.

The checksum comparison returned no differences.

| Output category | Verified files |
|---|---:|
| Statistical PNG figures | 4 |
| Statistical PDF figures | 4 |
| Correlation matrix CSV files | 2 |
| Total | 10 |

All ten files were byte-for-byte identical
across the two successful executions.

Reproducibility was established within the
current local software environment.

Cross-platform reproducibility remains
subject to subsequent verification.

#### 9. Automated Statistical Testing

##### Implementation File

`tests/test_correlation_analysis.py`

The automated testing framework was extended
to verify the statistical analysis and
statistical visualisation outputs.

A session-scoped pytest fixture regenerates
the analytical dataset and statistical outputs
before verification.

##### Testing Methodology

The statistical tests verify:

- Statistical output existence and structure.
- Main analytical sample size.
- Independently recalculated correlation coefficients.
- Independently recalculated p-values.
- Valid statistical value ranges.
- Significance classification.
- Bootstrap repetition accounting.
- Previously recorded 2023 reference coefficients.
- Independent primary bootstrap confidence intervals.
- Sensitivity analysis sample sizes and coefficients.
- Leave-one-out country exclusions.
- Leave-one-out influence calculations.
- Influence summary accuracy.
- Correlation matrix numerical accuracy.
- Statistical figure existence.
- PNG and PDF file signatures.
- Suppression of PDF timestamp metadata.

##### Independent Bootstrap Verification

The primary Spearman bootstrap confidence
interval is independently approximated using
20,000 paired bootstrap repetitions.

An independent random seed of 2026 is used.

The resampled observations are ranked using
SciPy rankdata.

Pearson correlations of the ranked observations
are calculated using NumPy array operations.

The independently calculated percentile
confidence interval endpoints are compared
with the original results.

An absolute numerical tolerance of 0.05
is applied to accommodate Monte Carlo
sampling variability.

This tolerance is a practical consistency
check rather than a formal statistical
validation threshold.

##### Complete Python Source Code

<details>
<summary>tests/test_correlation_analysis.py</summary>

```python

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

```

</details>

##### Execution Commands

```bash
python -m py_compile tests/test_correlation_analysis.py

python -m pytest tests/test_correlation_analysis.py --collect-only -q

python -m pytest tests/test_correlation_analysis.py -v

python -m pytest tests/ -q
```

##### Source Data Integrity Verification

```bash
shasum -a 256 -c data/raw/SHA256SUMS.txt

shasum -a 256 -c data/reference/SHA256SUMS.txt
```

##### Expected Test Coverage

| Test module | Expected tests |
|---|---:|
| test_data_pipeline.py | 12 |
| test_descriptive_statistics.py | 11 |
| test_visualisations.py | 8 |
| test_correlation_analysis.py | 18 |
| Total | 49 |

##### Final Complete Test Suite Verification

Following correction of the descriptive
visualisation test fixture, Python syntax
verification was performed:

```bash
python -m py_compile tests/test_visualisations.py
```

No syntax errors were reported.

The corrected descriptive visualisation
test module was executed:

```bash
python -m pytest tests/test_visualisations.py -v
```

Actual result:

```text
8 passed in 5.76s
```

The complete project test suite was
subsequently executed:

```bash
python -m pytest tests/ -q
```

Actual result:

```text
49 passed in 11.25s
```

| Test module | Tests | Passed | Failed |
|---|---:|---:|---:|
| test_data_pipeline.py | 12 | 12 | 0 |
| test_descriptive_statistics.py | 11 | 11 | 0 |
| test_visualisations.py | 8 | 8 | 0 |
| test_correlation_analysis.py | 18 | 18 | 0 |
| Total | 49 | 49 | 0 |

All 49 automated tests passed successfully.

The corrected descriptive visualisation
fixture resolved the integration failure
without removing or weakening any of the
original test assertions.

The complete project test suite achieved
a 100% test pass rate in the current
local software environment.

##### Source Data Integrity Results

The integrity of the recorded raw source
and reference files was verified using
SHA-256 checksums.

The following commands were executed:

```bash
shasum -a 256 -c data/raw/SHA256SUMS.txt

shasum -a 256 -c data/reference/SHA256SUMS.txt
```

Actual verification results:

```text
data/raw/ecdc_chlamydia_2024.pdf: OK
data/raw/ecdc_chlamydia_table1.csv: OK
data/raw/eurostat_gdp_per_capita.json: OK
data/raw/eurostat_health_expenditure_pct_gdp.json: OK
data/raw/eurostat_health_expenditure_per_capita.json: OK
data/reference/eurostat_norway_investigation.json: OK
```

| Verification category | Files verified | Result |
|---|---:|---|
| Raw source files | 5 | Passed |
| Recorded reference files | 1 | Passed |
| Total | 6 | Passed |

All six recorded checksums matched
their corresponding files.

No changes to the recorded source
datasets were identified.

Source data integrity verification
was completed successfully.

This verification establishes file
integrity relative to the recorded
checksums.

It does not independently establish
the epidemiological validity or
completeness of the source datasets.

##### Testing Limitations

The automated tests verify numerical accuracy,
output structure and selected reproducibility
properties.

They do not establish causal validity,
representativeness or independence of the
country-level observations.

Independent bootstrap verification currently
focuses on the primary Spearman association.

Manual visual assessment complements automated
figure format verification.

#### 10. Permutation-Based Statistical Verification

##### Rationale

The primary statistical analysis used Spearman
rank correlation with asymptotic p-values.

The analytical dataset contained 23 countries.

A supplementary permutation-based analysis
was introduced to assess statistical evidence
without relying on the asymptotic approximation
used by the original Spearman significance test.

The original correlation analysis was retained
without modification.

##### Configuration

| Parameter | Setting |
|---|---|
| Analytical year | 2023 |
| Analytical sample | 23 countries |
| Correlation method | Spearman |
| Alternative hypothesis | Two-sided |
| Exposure variables | All three economic indicators |
| Permutations per association | 100,000 |
| Random seed | 42 |
| Significance threshold | 0.05 |
| Multiple comparison adjustment | None |
| Analytical role | Supplementary verification |

The configuration file was extended with:

```json
"permutation_iterations": 100000
```

Configuration validity was verified using:

```bash
python -m json.tool config.json
```

##### Implementation Files

- scripts/permutation_analysis.py
- tests/test_permutation_analysis.py

##### Statistical Methodology

The analytical variables are transformed into
ranks using SciPy rankdata.

Average ranks are assigned to tied observations.

Ranked observations are centred and normalised
using NumPy array operations.

The observed Spearman coefficient is calculated
as the dot product of the normalised rank vectors.

The country-level outcome pairings are randomly
permuted 100,000 times.

The same randomly generated outcome permutations
are used for all three exposure variables.

The null distribution of correlation coefficients
is calculated using matrix multiplication.

The number of permuted coefficients with absolute
values at least as large as the observed coefficient
is recorded.

A numerical tolerance of 1e-12 is applied when
comparing absolute correlation coefficients.

The Monte Carlo permutation p-value is calculated
using the plus-one correction:

p = (b + 1) / (B + 1)

Where:

- b is the number of extreme permutations.
- B is the total number of permutations.

The correction prevents reporting a permutation
p-value of zero.

With 100,000 permutations, the minimum reportable
p-value is approximately 0.00001.

##### Numerical Verification

The observed permutation-analysis coefficients
are compared against:

- Independently calculated SciPy Spearman coefficients.
- Previously generated main correlation coefficients.
- Previously recorded asymptotic p-values.
- The configured analytical year and sample size.

The original and permutation-based significance
classifications are compared using alpha = 0.05.

Agreement is recorded but is not imposed as a
required statistical outcome.

##### Computational Efficiency

The implementation uses normalised rank vectors
and NumPy matrix multiplication rather than
repeated individual SciPy correlation calls.

This reduces computational overhead while
preserving the mathematical definition of
Spearman rank correlation.

A fixed random seed supports reproducibility
within the current software environment.

##### Complete Python Source Code

<details>
<summary>scripts/permutation_analysis.py</summary>

```python

"""
Supplementary permutation-based verification of Spearman
rank correlations.

The original country-level outcome pairings are randomly
permuted to approximate the null distribution.

The main correlation analysis remains unchanged.
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from scipy.stats import rankdata, spearmanr


# ============================================================
# 1. Load configuration
# ============================================================

ROOT = Path(__file__).resolve().parents[1]

with open(ROOT / "config.json", encoding="utf-8") as file:
    CONFIG = json.load(file)

YEAR = CONFIG["analysis_year"]

PROCESSED = ROOT / CONFIG["processed_data_directory"]
RESULTS = ROOT / CONFIG["results_directory"]

OUTCOME = CONFIG["outcome"]
PRIMARY = CONFIG["primary_exposure"]

EXPOSURES = [
    PRIMARY,
    *CONFIG["secondary_exposures"]
]

STATISTICS = CONFIG["statistical_analysis"]

ITERATIONS = STATISTICS["permutation_iterations"]
SEED = STATISTICS["random_seed"]
ALPHA = STATISTICS["alpha"]


# ============================================================
# 2. Rank transformation
# ============================================================

def normalised_ranks(values):

    values = np.asarray(values, dtype=float)

    if values.ndim != 1 or len(values) < 3:

        raise ValueError(
            "At least three one-dimensional observations "
            "are required."
        )

    if not np.isfinite(values).all():

        raise ValueError(
            "Observations must be finite."
        )

    ranks = rankdata(
        values,
        method="average"
    )

    centred = ranks - ranks.mean()

    norm = np.linalg.norm(centred)

    if norm == 0:

        raise ValueError(
            "Correlation is undefined for constant data."
        )

    return centred / norm


# ============================================================
# 3. Generate random permutations
# ============================================================

def generate_permutation_indices(
    n,
    iterations,
    seed
):

    if n < 3 or iterations < 1:

        raise ValueError(
            "Invalid permutation parameters."
        )

    rng = np.random.default_rng(seed)

    indices = np.empty(
        (iterations, n),
        dtype=np.int64
    )

    for i in range(iterations):

        indices[i] = rng.permutation(n)

    return indices


# ============================================================
# 4. Calculate permutation p-value
# ============================================================

def permutation_p_value(
    x,
    y,
    permutation_indices
):

    x_ranks = normalised_ranks(x)
    y_ranks = normalised_ranks(y)

    if len(x_ranks) != len(y_ranks):

        raise ValueError(
            "Paired variables must have equal lengths."
        )

    if (
        permutation_indices.ndim != 2
        or permutation_indices.shape[1] != len(y_ranks)
        or len(permutation_indices) == 0
    ):

        raise ValueError(
            "Invalid permutation index dimensions."
        )

    observed = float(
        np.dot(x_ranks, y_ranks)
    )

    permuted_outcomes = y_ranks[
        permutation_indices
    ]

    null_coefficients = (
        permuted_outcomes @ x_ranks
    )

    # Small tolerance prevents floating-point rounding
    # from incorrectly excluding equivalent coefficients.

    tolerance = 1e-12

    extreme_count = int(
        np.count_nonzero(
            np.abs(null_coefficients)
            >= abs(observed) - tolerance
        )
    )

    iterations = len(null_coefficients)

    p_value = (
        (extreme_count + 1)
        / (iterations + 1)
    )

    return {
        "coefficient": observed,
        "extreme_count": extreme_count,
        "permutations": iterations,
        "permutation_p_value": float(p_value),
        "null_mean": float(
            null_coefficients.mean()
        ),
        "null_standard_deviation": float(
            null_coefficients.std(ddof=1)
        )
    }


# ============================================================
# 5. Main analysis
# ============================================================

def main():

    RESULTS.mkdir(
        parents=True,
        exist_ok=True
    )

    df = pd.read_csv(
        PROCESSED / "analysis_dataset.csv"
    )

    main_results = pd.read_csv(
        RESULTS / "correlation_results.csv"
    )

    variables = [
        OUTCOME,
        *EXPOSURES
    ]

    assert df["year"].eq(YEAR).all()
    assert df["geo"].is_unique
    assert df[variables].notna().all().all()
    assert np.isfinite(
        df[variables].to_numpy(dtype=float)
    ).all()

    assert STATISTICS["alternative"] == "two-sided"
    assert STATISTICS["primary_method"] == "spearman"
    assert ITERATIONS >= 2

    n = len(df)

    indices = generate_permutation_indices(
        n,
        ITERATIONS,
        SEED
    )

    rows = []

    for exposure in EXPOSURES:

        x = df[exposure].to_numpy(dtype=float)

        y = df[OUTCOME].to_numpy(dtype=float)

        reference = spearmanr(
            x,
            y,
            alternative="two-sided"
        )

        permutation = permutation_p_value(
            x,
            y,
            indices
        )

        recorded = main_results.loc[
            (main_results["year"] == YEAR)
            & (main_results["exposure"] == exposure)
            & (main_results["method"] == "spearman")
            & (main_results["scenario"] == "main")
        ]

        assert len(recorded) == 1

        recorded = recorded.iloc[0]

        assert int(recorded["n"]) == n

        assert np.isclose(
            permutation["coefficient"],
            reference.statistic,
            atol=1e-12,
            rtol=0
        )

        assert np.isclose(
            permutation["coefficient"],
            recorded["coefficient"],
            atol=1e-12,
            rtol=0
        )

        asymptotic_p = float(
            reference.pvalue
        )

        assert np.isclose(
            asymptotic_p,
            recorded["p_value"],
            atol=1e-12,
            rtol=1e-9
        )

        permutation_p = permutation[
            "permutation_p_value"
        ]

        asymptotic_significant = (
            asymptotic_p < ALPHA
        )

        permutation_significant = (
            permutation_p < ALPHA
        )

        rows.append({
            "year": YEAR,
            "exposure": exposure,
            "outcome": OUTCOME,
            "method": "spearman",
            "alternative": "two-sided",
            "n": n,
            "coefficient": permutation["coefficient"],
            "asymptotic_p_value": asymptotic_p,
            "permutation_p_value": permutation_p,
            "absolute_p_value_difference": abs(
                asymptotic_p - permutation_p
            ),
            "permutations": ITERATIONS,
            "extreme_count": permutation["extreme_count"],
            "random_seed": SEED,
            "null_mean": permutation["null_mean"],
            "null_standard_deviation": (
                permutation["null_standard_deviation"]
            ),
            "alpha": ALPHA,
            "asymptotic_significant": (
                asymptotic_significant
            ),
            "permutation_significant": (
                permutation_significant
            ),
            "significance_agreement": (
                asymptotic_significant
                == permutation_significant
            )
        })

    results = pd.DataFrame(rows)

    assert len(results) == len(EXPOSURES)

    assert results["permutation_p_value"].between(
        1 / (ITERATIONS + 1),
        1
    ).all()

    assert results["extreme_count"].between(
        0,
        ITERATIONS
    ).all()

    csv_path = RESULTS / "permutation_results.csv"

    results.to_csv(
        csv_path,
        index=False
    )


    # ========================================================
    # 6. Human-readable report
    # ========================================================

    lines = [
        "=" * 70,
        "PERMUTATION-BASED STATISTICAL VERIFICATION",
        "=" * 70,
        f"Analysis year: {YEAR}",
        f"Countries included: {n}",
        "Method: Spearman rank correlation",
        "Alternative hypothesis: two-sided",
        f"Permutations per association: {ITERATIONS}",
        f"Random seed: {SEED}",
        f"Significance threshold: {ALPHA}",
        (
            "Minimum reportable permutation p-value: "
            f"{1 / (ITERATIONS + 1):.10f}"
        ),
        "",
        "RESULTS",
        "-" * 70
    ]

    for row in results.itertuples(index=False):

        lines.extend([
            f"Exposure: {row.exposure}",
            f"Sample size: {row.n}",
            f"Coefficient: {row.coefficient:.4f}",
            (
                "Asymptotic p-value: "
                f"{row.asymptotic_p_value:.8g}"
            ),
            (
                "Permutation p-value: "
                f"{row.permutation_p_value:.8g}"
            ),
            (
                "Extreme permutations: "
                f"{row.extreme_count}"
            ),
            (
                "Null distribution mean: "
                f"{row.null_mean:.6f}"
            ),
            (
                "Null distribution standard deviation: "
                f"{row.null_standard_deviation:.6f}"
            ),
            (
                "Significance classification agreement: "
                f"{row.significance_agreement}"
            ),
            ""
        ])

    lines.extend([
        "INTERPRETATION NOTES",
        "-" * 70,
        "Permutation p-values use the plus-one correction.",
        "The same outcome permutations are used for all exposures.",
        "The primary analysis remains unchanged.",
        "Permutation testing is supplementary.",
        "P-values are not adjusted for multiple comparisons.",
        "Permutation inference assumes exchangeability.",
        "Countries may not be statistically independent.",
        "Notification rates may reflect testing and surveillance.",
        "Country-level association does not establish causation.",
        "",
        "Permutation analysis completed successfully."
    ])

    report = "\n".join(lines) + "\n"

    report_path = RESULTS / "permutation_summary.txt"

    report_path.write_text(
        report,
        encoding="utf-8"
    )

    print(report)

    print("Generated:", csv_path.name)
    print("Generated:", report_path.name)


# ============================================================
# 7. Script entry point
# ============================================================

if __name__ == "__main__":

    main()

```

</details>

##### Execution Commands

```bash
python -m py_compile scripts/permutation_analysis.py

python scripts/permutation_analysis.py

cat results/permutation_results.csv

cat results/permutation_summary.txt

wc -l results/permutation_results.csv

ls -lh results/permutation*
```

##### Generated Output Files

| File | Purpose |
|---|---|
| results/permutation_results.csv | Numerical permutation results |
| results/permutation_summary.txt | Human-readable statistical report |

Actual verification results:

The permutation analysis was executed
twice consecutively using the same
analytical dataset, configuration,
software environment and random seed.

SHA-256 checksums were calculated for:

- results/permutation_results.csv
- results/permutation_summary.txt

The checksum comparison produced no
differences.

Both output files were byte-for-byte
identical across repeated executions.

| Reproducibility check | Result |
|---|---|
| Numerical permutation results | Passed |
| Human-readable permutation report | Passed |
| Total | 2/2 passed |

Deterministic output generation was
verified within the current local
software environment.

Cross-platform reproducibility remains
subject to subsequent verification.

##### Actual Execution Results

The permutation analysis executed
successfully using the primary
2023 analytical dataset.

The following configuration was used:

| Parameter | Actual value |
|---|---|
| Analytical year | 2023 |
| Countries included | 23 |
| Statistical method | Spearman rank correlation |
| Alternative hypothesis | Two-sided |
| Permutations per association | 100000 |
| Number of associations | 3 |
| Random seed | 42 |
| Significance threshold | 0.05 |
| Minimum reportable permutation p-value | 0.0000099999 |

###### Observed Correlation Results

| Exposure | Spearman rho | Asymptotic p-value | Permutation p-value |
|---|---:|---:|---:|
| Healthcare expenditure (% GDP) | 0.29743083 | 0.16810724 | 0.16700833 |
| Healthcare expenditure per capita | 0.80928854 | 2.9232849e-06 | 1.99998e-05 |
| GDP per capita | 0.80533597 | 3.5588577e-06 | 1.99998e-05 |

###### Permutation Accounting

| Exposure | Permutations | Extreme permutations |
|---|---:|---:|
| Healthcare expenditure (% GDP) | 100000 | 16700 |
| Healthcare expenditure per capita | 100000 | 1 |
| GDP per capita | 100000 | 1 |

Permutation p-values were calculated
using the plus-one correction:

p = (b + 1) / (B + 1)

where b represents the number of
extreme permutations and B represents
the total number of permutations.

###### Null Distribution Verification

| Exposure | Null mean | Null standard deviation |
|---|---:|---:|
| Healthcare expenditure (% GDP) | 0.000453 | 0.212676 |
| Healthcare expenditure per capita | -0.000221 | 0.213392 |
| GDP per capita | -0.000271 | 0.213222 |

The simulated null distributions
were centred approximately at zero.

Their standard deviations were
consistent with the expected scale
of randomly permuted rank correlations
for the analytical sample size.

###### Statistical Significance Agreement

| Exposure | Asymptotic significance | Permutation significance | Agreement |
|---|---|---|---|
| Healthcare expenditure (% GDP) | No | No | Yes |
| Healthcare expenditure per capita | Yes | Yes | Yes |
| GDP per capita | Yes | Yes | Yes |

All three statistical significance
classifications agreed between the
asymptotic and permutation procedures.

The primary association remained
statistically non-significant.

The secondary associations remained
statistically significant at the
nominal significance threshold.

###### Generated Output Verification

The following files were generated:

| File | Actual verification |
|---|---|
| results/permutation_results.csv | 4 lines including header |
| results/permutation_summary.txt | Generated successfully |

The terminal reported:

```text
Permutation analysis completed successfully.

Generated: permutation_results.csv
Generated: permutation_summary.txt
```

Both expected output files were
successfully generated.

The permutation analysis did not
replace the primary statistical results.

It was retained as supplementary
statistical verification.

The very small secondary permutation
p-values remain subject to Monte Carlo
resolution and sampling limitations.

##### Reproducibility Verification

```bash
python scripts/permutation_analysis.py && \
shasum -a 256 results/permutation_results.csv \
results/permutation_summary.txt \
> /tmp/cern_permutation_first.txt && \
python scripts/permutation_analysis.py && \
shasum -a 256 results/permutation_results.csv \
results/permutation_summary.txt \
> /tmp/cern_permutation_second.txt && \
diff /tmp/cern_permutation_first.txt \
/tmp/cern_permutation_second.txt
```

##### Actual Execution Results

The supplementary permutation analysis
executed successfully.

The analytical sample consisted of 23
EU/EEA countries from the year 2023.

A total of 100,000 random permutations
was evaluated for each of the three
economic exposure variables.

The same randomly generated outcome
permutations were shared across the
three associations.

A total of 300,000 permuted correlation
coefficients was evaluated.

###### Statistical Results

| Exposure | Spearman rho | Asymptotic p | Permutation p | Extreme permutations |
|---|---:|---:|---:|---:|
| Healthcare expenditure (% GDP) | 0.2974 | 0.16810724 | 0.16700833 | 16700 |
| Healthcare expenditure per capita | 0.8093 | 0.0000029233 | 0.0000199998 | 1 |
| GDP per capita | 0.8053 | 0.0000035589 | 0.0000199998 | 1 |

All observed Spearman coefficients agreed
with the previously calculated main
correlation coefficients.

###### Significance Classification

| Exposure | Asymptotic significant | Permutation significant | Agreement |
|---|---|---|---|
| Healthcare expenditure (% GDP) | No | No | Yes |
| Healthcare expenditure per capita | Yes | Yes | Yes |
| GDP per capita | Yes | Yes | Yes |

All three significance classifications
agreed between the two statistical
approaches at alpha = 0.05.

###### Null Distribution Verification

The theoretical null standard deviation
for uniformly permuted nonconstant rank
vectors is:

SD = 1 / sqrt(n - 1)

For n = 23, the theoretical value is
approximately 0.213201.

| Exposure | Null mean | Null SD |
|---|---:|---:|
| Healthcare expenditure (% GDP) | 0.000453 | 0.212676 |
| Healthcare expenditure per capita | -0.000221 | 0.213392 |
| GDP per capita | -0.000271 | 0.213222 |

All simulated null means were close to
zero, and the standard deviations were
close to the theoretical expectation.

These findings provide additional
mathematical consistency checks for
the permutation implementation.

###### Output Verification

| Output file | Size |
|---|---:|
| permutation_results.csv | 929 B |
| permutation_summary.txt | Approximately 1.9 KB |

The numerical CSV contained four lines,
including one header and three results.

Both expected output files were
successfully generated.

###### Scientific Interpretation

The primary association between healthcare
expenditure as a percentage of GDP and
reported chlamydia notification rates did
not reach statistical significance.

The permutation p-value of approximately
0.1670 was consistent with the original
asymptotic p-value of approximately 0.1681.

Both secondary associations remained
statistically significant under the
permutation approach.

Only one extreme permutation was observed
for each secondary association.

Consequently, the estimated very small
permutation p-values have substantial
relative Monte Carlo uncertainty.

Identical permutation p-values do not
establish identical association strengths.

These supplementary findings support the
original significance classifications
but do not establish causal relationships.

The original primary statistical analysis
was retained without modification.

##### Automated Permutation Tests

A dedicated automated test module was
implemented:

tests/test_permutation_analysis.py

The module contains ten automated tests.

| Test function | Verification purpose |
|---|---|
| test_normalised_ranks | Rank transformation and normalisation |
| test_invalid_observations | Invalid input handling |
| test_permutation_indices | Valid random permutations |
| test_random_seed | Deterministic random generation |
| test_exact_small_sample_reference | Exhaustive reference verification |
| test_permutation_output_files | Output existence and file size |
| test_permutation_result_structure | Analytical output structure |
| test_permutation_coefficient_accuracy | Comparison against SciPy and main results |
| test_permutation_p_value_accounting | Plus-one correction and significance classification |
| test_permutation_null_distribution | Theoretical null distribution properties |

###### Independent Small-Sample Verification

A four-observation reference dataset was
used to generate all 24 possible
permutations.

The reference correlations were calculated
individually using SciPy.

Two permutations produced absolute
correlations equal to one.

The expected extreme permutation count
was compared with the NumPy-based
implementation.

The implemented Monte Carlo plus-one
correction was also verified separately.

The exhaustive exact p-value and the
Monte Carlo-corrected p-value were
recognised as distinct quantities.

###### Null Distribution Testing

The simulated null distribution means
were required to lie within 0.005 of zero.

The simulated standard deviations were
required to lie within an absolute
tolerance of 0.005 of the theoretical
standard deviation.

These tolerances represent practical
numerical consistency checks rather
than formal statistical hypothesis tests.

###### Complete Test Source Code

<details>
<summary>tests/test_permutation_analysis.py</summary>

```python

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

```

</details>

###### Execution Commands

```bash
python -m py_compile tests/test_permutation_analysis.py

python -m pytest tests/test_permutation_analysis.py --collect-only -q

python -m pytest tests/test_permutation_analysis.py -v

python -m pytest tests/ -q
```

###### Expected Test Counts

| Test module | Tests |
|---|---:|
| Data pipeline | 12 |
| Descriptive statistics | 11 |
| Descriptive visualisations | 8 |
| Correlation analysis | 18 |
| Permutation analysis | 10 |
| Total | 59 |

###### Actual Automated Test Results

Python syntax verification was performed:

```bash
python -m py_compile tests/test_permutation_analysis.py
```

No syntax errors were reported.

Automated test collection was performed:

```bash
python -m pytest tests/test_permutation_analysis.py --collect-only -q
```

Actual result:

```text
10 tests collected in 1.75s
```

The dedicated permutation test module
was subsequently executed:

```bash
python -m pytest tests/test_permutation_analysis.py -v
```

Actual result:

```text
10 passed in 4.03s
```

All ten permutation tests passed,
including the exhaustive small-sample
reference calculation, random seed
verification, coefficient accuracy,
p-value accounting and theoretical
null distribution verification.

The complete project test suite was
subsequently executed:

```bash
python -m pytest tests/ -q
```

Actual result:

```text
59 passed in 19.79s
```

| Test module | Tests | Passed | Failed |
|---|---:|---:|---:|
| test_data_pipeline.py | 12 | 12 | 0 |
| test_descriptive_statistics.py | 11 | 11 | 0 |
| test_visualisations.py | 8 | 8 | 0 |
| test_correlation_analysis.py | 18 | 18 | 0 |
| test_permutation_analysis.py | 10 | 10 | 0 |
| Total | 59 | 59 | 0 |

All 59 automated tests passed successfully.

The supplementary permutation analysis
was integrated without introducing
regressions into previously implemented
analytical components.

The complete project achieved a 100%
automated test pass rate within the
current local software environment.

###### Post-Permutation Source Integrity Verification

Source data integrity was verified
following permutation analysis and
automated testing.

```bash
shasum -a 256 -c data/raw/SHA256SUMS.txt

shasum -a 256 -c data/reference/SHA256SUMS.txt
```

Actual results:

```text
data/raw/ecdc_chlamydia_2024.pdf: OK
data/raw/ecdc_chlamydia_table1.csv: OK
data/raw/eurostat_gdp_per_capita.json: OK
data/raw/eurostat_health_expenditure_pct_gdp.json: OK
data/raw/eurostat_health_expenditure_per_capita.json: OK
data/reference/eurostat_norway_investigation.json: OK
```

All six recorded source data checksums
were successfully verified.

No modifications to the checksummed
source files were detected.

Repository verification was performed:

```bash
git diff --check

git diff --stat

git status --short --untracked-files=all
```

No whitespace errors were reported.

At this checkpoint, the tracked file
difference summary reported:

- 3 modified tracked files.
- 4951 insertions.
- 8 deletions.

New analytical scripts, automated tests
and generated results remained untracked
pending the final Day 6 commit.

The tracked difference summary did not
include the contents of untracked files.

Permutation analysis implementation,
numerical verification, reproducibility
verification and automated testing
were completed successfully.

##### Methodological Limitations

Permutation inference requires exchangeability
of observations under the null hypothesis.

European countries may share geographical,
economic, healthcare and surveillance
characteristics.

The independence and exchangeability assumptions
cannot be established by the current dataset.

Monte Carlo permutation p-values have finite
numerical resolution.

Secondary comparisons remain exploratory
and are not adjusted for multiple comparisons.

Permutation testing does not establish causation
or eliminate potential confounding.

The analysis remains supplementary to the
original bivariate correlation methodology.

#### 10A. Supplementary Analytical Year Verification

##### Rationale

The primary analytical year was selected
as 2023 because it provided the highest
complete-case coverage across all four
analytical variables.

A supplementary 2024 analysis was
introduced to evaluate the temporal
consistency of the observed country-level
associations.

The supplementary analysis does not
replace the original primary analysis.

##### Proposed Analytical Samples

| Analytical sample | Year | Expected countries |
|---|---:|---:|
| Original complete-case sample | 2023 | 23 |
| Supplementary complete-case sample | 2024 | 22 |
| Matched-country sample | 2023 | 22 |
| Matched-country sample | 2024 | 22 |

The matched-country comparison was
introduced to reduce the influence of
differences in sample composition.

The expected sample sizes and country
membership remain subject to verification.

##### Implementation Preparation

The following new files were created:

- scripts/supplementary_year_analysis.py
- tests/test_supplementary_year_analysis.py

Both files were initially empty.

The existing software architecture was
inspected before implementation.

```bash
cat scripts/clean_data.py

grep -n "^def " scripts/correlation_analysis.py

cat scripts/eurostat_utils.py
```

The existing cleaning pipeline was found
to execute directly and generate processed
datasets using fixed filenames.

Directly importing the cleaning script
could therefore cause unintended execution
and output replacement.

The Eurostat JSON-stat utility provides
a reusable read_eurostat function.

The correlation analysis script provides
existing correlation and bootstrap
functions suitable for further inspection
and potential reuse.

##### Protection of Original Analytical Outputs

Before implementing the supplementary
analysis, SHA-256 checksums were recorded
for all existing processed datasets,
numerical results, text reports and
scientific figures.

```bash
shasum -a 256 \
data/processed/*.csv \
results/*.csv \
results/*.txt \
results/figures/*.png \
results/figures/*.pdf \
> /tmp/cern_2023_baseline_sha256.txt
```

The baseline record was inspected:

```bash
cat /tmp/cern_2023_baseline_sha256.txt

wc -l /tmp/cern_2023_baseline_sha256.txt
```

Actual result:

```text
38 /tmp/cern_2023_baseline_sha256.txt
```

| Output category | Files |
|---|---:|
| Processed datasets | 3 |
| Numerical CSV results | 10 |
| Human-readable reports | 3 |
| PNG scientific figures | 11 |
| PDF scientific figures | 11 |
| Total | 38 |

The baseline checksums will be used to
verify that the supplementary analysis
does not modify the original analytical
outputs.

The temporary checksum record is stored
outside the Git repository.

##### Proposed Software Architecture

An isolated temporary project directory
will be used to execute the existing
data cleaning pipeline for 2024.

Only the temporary configuration will
be modified to select the supplementary
analytical year.

The original project configuration will
retain 2023 as the primary analytical year.

The temporary project will contain the
required source datasets, country mapping
and existing cleaning scripts.

The supplementary analytical outputs
will be exported using separate filenames.

This approach is intended to:

- Preserve the original analytical results.
- Avoid duplication of data cleaning logic.
- Maintain consistent missing-data rules.
- Support reproducible supplementary analysis.
- Minimise changes to previously tested code.

##### Statistical Function Inspection

The existing statistical functions will
be inspected using:

```bash
sed -n '1,335p' scripts/correlation_analysis.py

tail -n 25 scripts/correlation_analysis.py
```

The inspection will establish the
appropriate method for reusing existing
correlation and bootstrap calculations.

##### Statistical Function Inspection Results

The existing correlation analysis script
was inspected using:

```bash
sed -n '1,335p' scripts/correlation_analysis.py

tail -n 25 scripts/correlation_analysis.py
```

The following reusable statistical
functions were identified:

- calculate_correlation()
- bootstrap_interval()
- analyse_dataset()

The existing script uses a conditional
main entry point, allowing its functions
to be imported without executing the
complete correlation pipeline.

The analyse_dataset function records
the globally configured analytical year.

Consequently, the supplementary analysis
explicitly validates and assigns the
correct year to each generated result.

##### Baseline Integrity Verification

Before supplementary implementation,
the original analytical output files
were verified:

```bash
shasum -a 256 -c /tmp/cern_2023_baseline_sha256.txt
```

Actual result:

All 38 original analytical output files
passed SHA-256 integrity verification.

No Git whitespace errors were reported.

##### Supplementary Analysis Implementation

The supplementary analysis was implemented
in:

scripts/supplementary_year_analysis.py

The existing data cleaning pipeline is
executed inside a temporary project
directory using Python tempfile.

The original source datasets, reference
files and cleaning scripts are copied
into the temporary workspace.

Only the temporary configuration is
modified to select the supplementary year.

The temporary cleaning pipeline is
executed using subprocess.run.

The resulting datasets are loaded into
memory before the temporary workspace
is automatically removed.

The original project configuration and
analytical outputs remain protected.

The supplementary implementation also
records internal SHA-256 checksums for
the original configuration and existing
analytical output files.

##### Analytical Scenarios

| Scenario | Year | Expected n |
|---|---:|---:|
| full_2023 | 2023 | 23 |
| full_2024 | 2024 | 22 |
| matched_2023 | 2023 | 22 |
| matched_2024 | 2024 | 22 |

Each scenario contains three exposure
variables and two correlation methods.

A total of 24 correlation estimates
is generated.

The existing correlation and bootstrap
functions are reused without modifying
their original implementation.

The same statistical configuration is
applied across all four scenarios.

##### Matched-Country Methodology

Unique Eurostat country identifiers
are extracted from both complete-case
analytical datasets.

Set intersection is used to identify
countries included in both years.

Separate matched datasets are created
for each analytical year.

Both matched datasets must contain
identical country identifiers.

This comparison reduces the influence
of changing geographical sample
composition.

It does not eliminate temporal
confounding or other sources of bias.

##### Statistical Verification

The full primary-year analysis is
repeated using the supplementary script.

The repeated results are compared
against the original correlation
results.

The following quantities must agree:

- Correlation coefficients.
- Asymptotic p-values.
- Lower bootstrap confidence limits.
- Upper bootstrap confidence limits.

An absolute numerical tolerance of
1e-12 is applied.

Additional validation checks include:

- Correct analytical year.
- Unique country identifiers.
- Complete analytical observations.
- Finite and non-negative values.
- Valid correlation coefficient ranges.
- Valid p-value ranges.
- Bootstrap iteration accounting.
- Unique analytical scenario records.

##### Supplementary Scientific Visualisation

Figure 12 compares Spearman correlation
coefficients and 95% paired bootstrap
confidence intervals between years.

The figure contains two panels:

- Complete-case analytical samples.
- Matched-country analytical samples.

The figure is exported as a 300 DPI
PNG and a vector PDF.

PDF creation and modification timestamps
are suppressed to support deterministic
output generation.

##### Complete Python Source Code

<details>
<summary>scripts/supplementary_year_analysis.py</summary>

```python

"""
Supplementary analytical year comparison.

The existing cleaning pipeline is executed inside an
isolated temporary project directory.

The original 2023 configuration and analytical outputs
are preserved.

Full and matched-country samples are compared using
the existing correlation and bootstrap functions.
"""

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from correlation_analysis import analyse_dataset


# ============================================================
# 1. Load configuration
# ============================================================

ROOT = Path(__file__).resolve().parents[1]

CONFIG_PATH = ROOT / "config.json"

with open(CONFIG_PATH, encoding="utf-8") as file:
    CONFIG = json.load(file)

PRIMARY_YEAR = CONFIG["analysis_year"]

SUPPLEMENTARY_YEAR = CONFIG[
    "sensitivity_analysis"
]["supplementary_year"]

RAW = ROOT / CONFIG["raw_data_directory"]

REFERENCE = ROOT / CONFIG[
    "reference_data_directory"
]

PROCESSED = ROOT / CONFIG[
    "processed_data_directory"
]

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

LABELS = {
    "health_pct_gdp": "Healthcare expenditure (% GDP)",
    "health_eur_capita": "Healthcare expenditure per capita",
    "gdp_eur_capita": "GDP per capita"
}


# ============================================================
# 2. Protect original analytical outputs
# ============================================================

def calculate_sha256(path):

    return hashlib.sha256(
        path.read_bytes()
    ).hexdigest()


def snapshot_primary_outputs():

    paths = [
        CONFIG_PATH,
        *PROCESSED.glob("*.csv"),
        *RESULTS.glob("*.csv"),
        *RESULTS.glob("*.txt"),
        *FIGURES.glob("*.png"),
        *FIGURES.glob("*.pdf")
    ]

    # Supplementary outputs may already exist when
    # the script is executed repeatedly.

    supplementary_names = {
        f"analysis_dataset_{SUPPLEMENTARY_YEAR}.csv",
        f"merged_all_countries_{SUPPLEMENTARY_YEAR}.csv",
        f"excluded_countries_{SUPPLEMENTARY_YEAR}.csv",
        "supplementary_year_results.csv",
        "supplementary_year_summary.txt",
        "supplementary_country_membership.csv",
        "12_year_comparison.png",
        "12_year_comparison.pdf"
    }

    return {
        path: calculate_sha256(path)
        for path in paths
        if path.is_file()
        and path.name not in supplementary_names
    }


def verify_primary_outputs(snapshot):

    for path, expected_hash in snapshot.items():

        if not path.is_file():

            raise RuntimeError(
                f"Original file missing: {path}"
            )

        if calculate_sha256(path) != expected_hash:

            raise RuntimeError(
                f"Original file modified: {path}"
            )


# ============================================================
# 3. Generate isolated supplementary dataset
# ============================================================

def prepare_supplementary_dataset():

    with tempfile.TemporaryDirectory(
        prefix="cern_supplementary_"
    ) as directory:

        temporary_root = Path(directory)

        temporary_config = CONFIG.copy()

        temporary_config["analysis_year"] = (
            SUPPLEMENTARY_YEAR
        )

        # Explicit relative paths keep all temporary
        # cleaning outputs inside the isolated directory.

        temporary_config["raw_data_directory"] = "data/raw"

        temporary_config[
            "reference_data_directory"
        ] = "data/reference"

        temporary_config[
            "processed_data_directory"
        ] = "data/processed"

        temporary_config[
            "results_directory"
        ] = "results"

        temporary_config[
            "figures_directory"
        ] = "results/figures"

        temporary_config_path = (
            temporary_root / "config.json"
        )

        temporary_config_path.write_text(
            json.dumps(
                temporary_config,
                indent=4
            ) + "\n",
            encoding="utf-8"
        )

        temporary_scripts = (
            temporary_root / "scripts"
        )

        temporary_scripts.mkdir(
            parents=True,
            exist_ok=True
        )

        for filename in [
            "clean_data.py",
            "eurostat_utils.py"
        ]:

            shutil.copy2(
                ROOT / "scripts" / filename,
                temporary_scripts / filename
            )

        shutil.copytree(
            RAW,
            temporary_root / "data" / "raw"
        )

        shutil.copytree(
            REFERENCE,
            temporary_root / "data" / "reference"
        )

        subprocess.run(
            [
                sys.executable,
                str(
                    temporary_scripts
                    / "clean_data.py"
                )
            ],
            cwd=temporary_root,
            check=True
        )

        temporary_processed = (
            temporary_root
            / "data"
            / "processed"
        )

        datasets = {}

        for stem in [
            "analysis_dataset",
            "merged_all_countries",
            "excluded_countries"
        ]:

            source = (
                temporary_processed
                / f"{stem}.csv"
            )

            datasets[stem] = pd.read_csv(
                source
            )

    return datasets


# ============================================================
# 4. Validate analytical datasets
# ============================================================

def validate_dataset(df, year):

    required = [
        "country",
        "geo",
        "year",
        OUTCOME,
        *EXPOSURES
    ]

    assert set(required).issubset(
        df.columns
    )

    assert len(df) >= 4

    assert df["year"].eq(year).all()

    assert df["geo"].is_unique

    assert df[required].notna().all().all()

    values = df[
        [OUTCOME, *EXPOSURES]
    ].to_numpy(dtype=float)

    assert np.isfinite(values).all()

    assert (values >= 0).all()

    return df.sort_values(
        "geo"
    ).reset_index(drop=True)


# ============================================================
# 5. Reuse existing statistical analysis
# ============================================================

def analyse_year(
    df,
    year,
    scenario,
    excluded_countries=None
):

    df = validate_dataset(
        df,
        year
    )

    results = analyse_dataset(
        df,
        scenario=scenario,
        excluded_countries=excluded_countries
    )

    # The original function uses the globally configured
    # primary year. Explicitly record the validated year.

    results["year"] = year

    assert results["year"].eq(year).all()

    assert results["n"].eq(len(df)).all()

    assert len(results) == (
        len(EXPOSURES) * len(METHODS)
    )

    return results


# ============================================================
# 6. Compare country membership
# ============================================================

def create_country_membership(
    primary,
    supplementary
):

    primary_membership = primary[
        ["geo", "country"]
    ].copy()

    primary_membership[
        "included_primary_year"
    ] = True

    supplementary_membership = supplementary[
        ["geo", "country"]
    ].copy()

    supplementary_membership[
        "included_supplementary_year"
    ] = True

    membership = primary_membership.merge(
        supplementary_membership,
        on=["geo", "country"],
        how="outer",
        validate="one_to_one"
    )

    for column in [
        "included_primary_year",
        "included_supplementary_year"
    ]:

        membership[column] = (
            membership[column].eq(True)
        )

    membership["included_both_years"] = (
        membership["included_primary_year"]
        & membership["included_supplementary_year"]
    )

    return membership.sort_values(
        "country"
    ).reset_index(drop=True)


# ============================================================
# 7. Generate supplementary figure
# ============================================================

def create_comparison_figure(results):

    fig, axes = plt.subplots(
        1,
        2,
        figsize=(14, 6),
        sharey=True
    )

    scenarios = [
        (
            f"full_{PRIMARY_YEAR}",
            f"full_{SUPPLEMENTARY_YEAR}",
            "Complete-case samples"
        ),
        (
            f"matched_{PRIMARY_YEAR}",
            f"matched_{SUPPLEMENTARY_YEAR}",
            "Matched-country samples"
        )
    ]

    colours = [
        "#2166AC",
        "#B35806"
    ]

    positions = np.arange(
        len(EXPOSURES)
    )

    for ax, comparison in zip(
        axes,
        scenarios
    ):

        first, second, title = comparison

        for i, scenario in enumerate(
            [first, second]
        ):

            subset = results.loc[
                (results["scenario"] == scenario)
                & (results["method"] == "spearman")
            ].set_index(
                "exposure"
            ).loc[EXPOSURES]

            offsets = positions + (
                -0.13 if i == 0 else 0.13
            )

            year = int(
                subset["year"].iloc[0]
            )

            n = int(
                subset["n"].iloc[0]
            )

            ax.hlines(
                offsets,
                subset["ci_lower"],
                subset["ci_upper"],
                color=colours[i],
                linewidth=2
            )

            ax.scatter(
                subset["coefficient"],
                offsets,
                color=colours[i],
                marker="o" if i == 0 else "s",
                s=55,
                label=f"{year} (n={n})",
                zorder=3
            )

        ax.axvline(
            0,
            color="#555555",
            linestyle="--",
            linewidth=1
        )

        ax.set_xlim(-1.05, 1.05)

        ax.set_title(
            title,
            fontsize=12,
            fontweight="bold"
        )

        ax.set_xlabel(
            "Spearman rank correlation (rho)"
        )

        ax.set_yticks(positions)

        ax.set_yticklabels([
            LABELS.get(exposure, exposure)
            for exposure in EXPOSURES
        ])

        ax.grid(
            axis="x",
            alpha=0.2
        )

        ax.legend(
            loc="lower left",
            frameon=False
        )

    axes[0].invert_yaxis()

    fig.suptitle(
        "Temporal consistency of chlamydia "
        "notification rate associations",
        fontsize=16,
        fontweight="bold"
    )

    fig.text(
        0.5,
        0.91,
        (
            f"EU/EEA countries, "
            f"{PRIMARY_YEAR} and {SUPPLEMENTARY_YEAR}"
            " | 95% paired bootstrap confidence intervals"
        ),
        ha="center",
        fontsize=10
    )

    fig.text(
        0.5,
        0.035,
        (
            "Sources: ECDC Chlamydia Annual Epidemiological "
            "Report 2024, Table 1; Eurostat tps00207 "
            "and nama_10_pc."
        ),
        ha="center",
        fontsize=9
    )

    fig.tight_layout(
        rect=[0, 0.08, 1, 0.88]
    )

    FIGURES.mkdir(
        parents=True,
        exist_ok=True
    )

    fig.savefig(
        FIGURES / "12_year_comparison.png",
        dpi=300,
        bbox_inches="tight"
    )

    fig.savefig(
        FIGURES / "12_year_comparison.pdf",
        bbox_inches="tight",
        metadata={
            "CreationDate": None,
            "ModDate": None
        }
    )

    plt.close(fig)


# ============================================================
# 8. Generate human-readable summary
# ============================================================

def create_summary(
    results,
    primary,
    supplementary,
    shared,
    primary_only,
    supplementary_only,
    coverage
):

    lines = [
        "=" * 70,
        "SUPPLEMENTARY ANALYTICAL YEAR COMPARISON",
        "=" * 70,
        f"Primary year: {PRIMARY_YEAR}",
        f"Supplementary year: {SUPPLEMENTARY_YEAR}",
        f"Primary complete cases: {len(primary)}",
        (
            "Supplementary complete cases: "
            f"{len(supplementary)}"
        ),
        f"Matched countries: {len(shared)}",
        (
            "Primary-year-only countries: "
            f"{', '.join(primary_only) or 'None'}"
        ),
        (
            "Supplementary-year-only countries: "
            f"{', '.join(supplementary_only) or 'None'}"
        ),
        "",
        "SUPPLEMENTARY DATA AVAILABILITY",
        "-" * 70,
        coverage.to_string(),
        "",
        "CORRELATION RESULTS",
        "-" * 70
    ]

    for row in results.itertuples(
        index=False
    ):

        lines.append(
            f"{row.scenario} | "
            f"{row.exposure} | "
            f"{row.method} | "
            f"n={row.n} | "
            f"r={row.coefficient:.4f} | "
            f"p={row.p_value:.8g} | "
            f"95% CI [{row.ci_lower:.4f}, "
            f"{row.ci_upper:.4f}]"
        )

    lines.extend([
        "",
        "INTERPRETATION NOTES",
        "-" * 70,
        "The original primary analysis remains unchanged.",
        "Matched samples reduce sample composition differences.",
        "Year-specific correlations are calculated separately.",
        "No formal test of between-year differences is performed.",
        "The same countries may contribute to both years.",
        "The years are not independent replications.",
        "P-values are not adjusted for multiple comparisons.",
        "Notification rates may reflect surveillance and testing.",
        "Country-level association does not establish causation.",
        "",
        "Supplementary analysis completed successfully."
    ])

    report = "\n".join(lines) + "\n"

    (
        RESULTS / "supplementary_year_summary.txt"
    ).write_text(
        report,
        encoding="utf-8"
    )

    print(report)


# ============================================================
# 9. Main supplementary analysis
# ============================================================

def main():

    assert PRIMARY_YEAR != SUPPLEMENTARY_YEAR

    baseline = snapshot_primary_outputs()

    primary = validate_dataset(
        pd.read_csv(
            PROCESSED / "analysis_dataset.csv"
        ),
        PRIMARY_YEAR
    )

    datasets = prepare_supplementary_dataset()

    supplementary = validate_dataset(
        datasets["analysis_dataset"],
        SUPPLEMENTARY_YEAR
    )

    merged = datasets[
        "merged_all_countries"
    ]

    excluded = datasets[
        "excluded_countries"
    ]

    assert len(merged) == 30

    assert merged["geo"].is_unique

    assert merged["year"].eq(
        SUPPLEMENTARY_YEAR
    ).all()

    assert excluded["year"].eq(
        SUPPLEMENTARY_YEAR
    ).all()

    assert len(supplementary) + len(excluded) == 30

    assert not set(
        supplementary["geo"]
    ).intersection(
        excluded["geo"]
    )

    coverage = merged[
        [OUTCOME, *EXPOSURES]
    ].notna().sum()

    primary_codes = set(
        primary["geo"]
    )

    supplementary_codes = set(
        supplementary["geo"]
    )

    shared = sorted(
        primary_codes
        & supplementary_codes
    )

    primary_only = sorted(
        primary_codes
        - supplementary_codes
    )

    supplementary_only = sorted(
        supplementary_codes
        - primary_codes
    )

    matched_primary = primary.loc[
        primary["geo"].isin(shared)
    ].copy()

    matched_supplementary = supplementary.loc[
        supplementary["geo"].isin(shared)
    ].copy()

    assert set(
        matched_primary["geo"]
    ) == set(
        matched_supplementary["geo"]
    )

    assert len(matched_primary) == len(shared)

    assert len(matched_supplementary) == len(shared)

    results = pd.concat(
        [
            analyse_year(
                primary,
                PRIMARY_YEAR,
                f"full_{PRIMARY_YEAR}"
            ),
            analyse_year(
                supplementary,
                SUPPLEMENTARY_YEAR,
                f"full_{SUPPLEMENTARY_YEAR}"
            ),
            analyse_year(
                matched_primary,
                PRIMARY_YEAR,
                f"matched_{PRIMARY_YEAR}",
                primary_only
            ),
            analyse_year(
                matched_supplementary,
                SUPPLEMENTARY_YEAR,
                f"matched_{SUPPLEMENTARY_YEAR}",
                supplementary_only
            )
        ],
        ignore_index=True
    )

    assert len(results) == (
        4 * len(EXPOSURES) * len(METHODS)
    )

    assert not results.duplicated(
        ["scenario", "exposure", "method"]
    ).any()

    assert results["coefficient"].between(
        -1,
        1
    ).all()

    assert results["p_value"].between(
        0,
        1
    ).all()

    assert (
        results["bootstrap_valid"]
        + results["bootstrap_invalid"]
        == results["bootstrap_iterations"]
    ).all()

    # Verify the repeated full primary-year analysis
    # against the original recorded correlation results.

    original = pd.read_csv(
        RESULTS / "correlation_results.csv"
    )

    repeated = results.loc[
        results["scenario"] == f"full_{PRIMARY_YEAR}"
    ]

    comparison = original.merge(
        repeated,
        on=["year", "exposure", "method"],
        suffixes=("_original", "_repeated"),
        validate="one_to_one"
    )

    assert len(comparison) == (
        len(EXPOSURES) * len(METHODS)
    )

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

    membership = create_country_membership(
        primary,
        supplementary
    )

    for stem, dataset in datasets.items():

        dataset.to_csv(
            PROCESSED
            / f"{stem}_{SUPPLEMENTARY_YEAR}.csv",
            index=False
        )

    results.to_csv(
        RESULTS / "supplementary_year_results.csv",
        index=False
    )

    membership.to_csv(
        RESULTS / "supplementary_country_membership.csv",
        index=False
    )

    create_comparison_figure(results)

    create_summary(
        results,
        primary,
        supplementary,
        shared,
        primary_only,
        supplementary_only,
        coverage
    )

    verify_primary_outputs(baseline)

    print(
        "Original files verified:",
        len(baseline)
    )

    print(
        "All original analytical outputs "
        "and configuration remain unchanged."
    )


# ============================================================
# 10. Script entry point
# ============================================================

if __name__ == "__main__":

    main()

```

</details>

##### Execution Commands

```bash
python -m py_compile scripts/supplementary_year_analysis.py

python scripts/supplementary_year_analysis.py

cat data/processed/analysis_dataset_2024.csv

cat data/processed/excluded_countries_2024.csv

wc -l data/processed/*2024.csv

cat results/supplementary_year_results.csv

cat results/supplementary_year_summary.txt

cat results/supplementary_country_membership.csv

wc -l results/supplementary_year_results.csv

ls -lh data/processed/*2024.csv

ls -lh results/supplementary*

ls -lh results/figures/12_*

open results/figures/12_year_comparison.png
```

##### Expected Supplementary Output Files

| File | Purpose |
|---|---|
| data/processed/analysis_dataset_2024.csv | Complete supplementary analytical dataset |
| data/processed/merged_all_countries_2024.csv | All merged country observations |
| data/processed/excluded_countries_2024.csv | Excluded observations and reasons |
| results/supplementary_year_results.csv | Full and matched correlation estimates |
| results/supplementary_country_membership.csv | Country membership comparison |
| results/supplementary_year_summary.txt | Human-readable supplementary report |
| results/figures/12_year_comparison.png | Supplementary scientific figure |
| results/figures/12_year_comparison.pdf | Vector supplementary scientific figure |

##### Actual Execution Results

The supplementary analysis executed successfully.

The original cleaning pipeline was executed
inside an isolated temporary project directory.

The supplementary analytical year was 2024.

| Indicator | 2023 | 2024 |
|---|---:|---:|
| Total countries | 30 | 30 |
| Available chlamydia notification rates | 24 | 24 |
| Available healthcare expenditure (% GDP) | 29 | 29 |
| Available healthcare expenditure per capita | 29 | 29 |
| Available GDP per capita | 30 | 29 |
| Complete cases | 23 | 22 |
| Excluded countries | 7 | 8 |
| Complete-case coverage | 76.7% | 73.3% |

The supplementary complete-case dataset
contained 22 countries.

Eight countries were excluded.

| Country | Exclusion reason |
|---|---|
| Austria | No chlamydia data reported |
| Belgium | Notification rate not calculated |
| Czechia | No chlamydia data reported |
| France | Notification rate not calculated |
| Germany | No chlamydia data reported |
| Liechtenstein | Missing GDP per capita |
| Netherlands | Notification rate not calculated |
| Norway | Missing both healthcare expenditure indicators |

Country membership verification identified
22 countries included in both years.

Liechtenstein was the only country included
in the primary year but not the supplementary year.

No countries were included exclusively in 2024.

| Analytical scenario | Year | Sample size | Estimates |
|---|---:|---:|---:|
| full_2023 | 2023 | 23 | 6 |
| full_2024 | 2024 | 22 | 6 |
| matched_2023 | 2023 | 22 | 6 |
| matched_2024 | 2024 | 22 | 6 |
| Total | | | 24 |

All 240,000 bootstrap evaluations were valid.

No invalid bootstrap evaluations were recorded.

The repeated full 2023 statistical results
agreed with the original analytical results
within the specified numerical tolerance.

##### Generated Output Verification

| Output file | Actual verification |
|---|---|
| analysis_dataset_2024.csv | 23 lines including header |
| excluded_countries_2024.csv | 9 lines including header |
| merged_all_countries_2024.csv | 31 lines including header |
| supplementary_year_results.csv | 25 lines including header |
| supplementary_country_membership.csv | 23 country records |
| supplementary_year_summary.txt | Generated successfully |
| 12_year_comparison.png | Generated successfully |
| 12_year_comparison.pdf | Generated successfully |

All eight expected supplementary output
files were successfully generated.

##### Supplementary Scientific Interpretation

###### Complete-Case Spearman Correlations

| Exposure | 2023 rho | 2023 p-value | 2024 rho | 2024 p-value |
|---|---:|---:|---:|---:|
| Healthcare expenditure (% GDP) | 0.2974 | 0.168107 | 0.4153 | 0.054627 |
| Healthcare expenditure per capita | 0.8093 | 2.9233e-06 | 0.7992 | 8.1473e-06 |
| GDP per capita | 0.8053 | 3.5589e-06 | 0.7670 | 3.1185e-05 |

###### Matched-Country Spearman Correlations

| Exposure | 2023 rho | 2023 p-value | 2024 rho | 2024 p-value |
|---|---:|---:|---:|---:|
| Healthcare expenditure (% GDP) | 0.3913 | 0.071728 | 0.4153 | 0.054627 |
| Healthcare expenditure per capita | 0.8058 | 6.0209e-06 | 0.7992 | 8.1473e-06 |
| GDP per capita | 0.8012 | 7.4261e-06 | 0.7670 | 3.1185e-05 |

###### Complete-Case Pearson Correlations

| Exposure | 2023 r | 2023 p-value | 2024 r | 2024 p-value |
|---|---:|---:|---:|---:|
| Healthcare expenditure (% GDP) | 0.3532 | 0.098271 | 0.3328 | 0.130173 |
| Healthcare expenditure per capita | 0.6535 | 0.000721 | 0.8677 | 1.7022e-07 |
| GDP per capita | 0.4305 | 0.040301 | 0.6769 | 0.000541 |

###### Matched-Country Pearson Correlations

| Exposure | 2023 r | 2023 p-value | 2024 r | 2024 p-value |
|---|---:|---:|---:|---:|
| Healthcare expenditure (% GDP) | 0.3657 | 0.094206 | 0.3328 | 0.130173 |
| Healthcare expenditure per capita | 0.8595 | 2.9911e-07 | 0.8677 | 1.7022e-07 |
| GDP per capita | 0.6763 | 0.000550 | 0.6769 | 0.000541 |

###### Primary Association

Healthcare expenditure as a percentage of GDP
demonstrated positive Spearman correlations
with reported chlamydia notification rates
in both analytical years.

However, none of the four primary-exposure
Spearman estimates reached the predefined
statistical significance threshold of 0.05.

All corresponding 95% paired bootstrap
confidence intervals included zero.

| Scenario | Spearman rho | 95% bootstrap CI |
|---|---:|---|
| full_2023 | 0.2974 | -0.2032 to 0.6614 |
| full_2024 | 0.4153 | -0.0760 to 0.7278 |
| matched_2023 | 0.3913 | -0.1170 to 0.7145 |
| matched_2024 | 0.4153 | -0.0760 to 0.7278 |

The supplementary 2024 p-value of 0.054627
was above the predefined significance threshold.

The positive primary association therefore
remained statistically uncertain.

These findings do not establish the absence
of an underlying association.

###### Secondary Associations

Healthcare expenditure per capita and GDP
per capita demonstrated strong positive
Spearman correlations in both years.

These associations remained statistically
significant at the nominal 0.05 threshold
in the complete-case and matched-country
analyses.

The matched-country Spearman coefficients
showed relatively small between-year differences.

| Exposure | Change in rho, 2024 minus 2023 |
|---|---:|
| Healthcare expenditure (% GDP) | +0.0240 |
| Healthcare expenditure per capita | -0.0066 |
| GDP per capita | -0.0342 |

These results support descriptive temporal
consistency of the observed associations.

They do not constitute independent
replication or establish statistical
equivalence between years.

###### Influence of Country Composition

The complete-case Pearson correlations
for healthcare expenditure per capita
and GDP per capita were stronger in 2024
than in 2023.

After restricting the 2023 dataset to
the 22 matched countries, the Pearson
coefficients became substantially closer
to their 2024 counterparts.

| Exposure | Full 2023 | Matched 2023 | Matched 2024 |
|---|---:|---:|---:|
| Healthcare expenditure per capita | 0.6535 | 0.8595 | 0.8677 |
| GDP per capita | 0.4305 | 0.6763 | 0.6769 |

This suggests that country composition,
particularly the inclusion of Liechtenstein,
contributed substantially to the apparent
between-year differences in Pearson
correlations.

This finding is consistent with the earlier
leave-one-out influence analysis.

###### Overall Supplementary Interpretation

The supplementary analysis supports
descriptive temporal consistency of the
main observed association patterns.

The primary association remains uncertain,
while secondary economic and expenditure
indicators demonstrate strong positive
rank correlations with reported chlamydia
notification rates.

Differences in diagnostic testing,
screening, reporting and surveillance
may contribute to these associations.

The analysis cannot distinguish these
mechanisms from differences in underlying
infection incidence.

No causal interpretation is justified.

##### Manual Visual Quality Assessment

The generated Figure 12 was opened
and manually inspected.

File inspected:

results/figures/12_year_comparison.png

| Quality criterion | Assessment |
|---|---|
| Scientific title | Passed |
| Analytical year identification | Passed |
| Sample size labels | Passed |
| Panel organisation | Passed |
| Exposure labels | Passed |
| Correlation axis | Passed |
| Zero-reference line | Passed |
| Confidence interval representation | Passed |
| Colour and marker differentiation | Passed |
| Source attribution | Passed |
| Text readability | Passed |
| Visible clipping | None identified |

The displayed Spearman coefficients
and confidence intervals were consistent
with the numerical results.

Minor unused vertical space was observed
between the subtitle and analytical panels.

This did not affect scientific interpretation
or readability.

No immediate design modifications were required.

The uploaded raster figure was accepted.

The PDF version was generated successfully
but has not yet been visually inspected.

##### Original Output Preservation

The supplementary implementation recorded
internal SHA-256 checksums for 39 files.

These included the original configuration
and 38 existing analytical output files.

Actual internal verification result:

```text
Original files verified: 39
All original analytical outputs and configuration remain unchanged.
```

Independent external verification was
performed using:

```bash
shasum -a 256 -c /tmp/cern_2023_baseline_sha256.txt
```

All 38 original analytical output files
passed SHA-256 verification.

The original configuration was inspected:

```bash
python -m json.tool config.json
```

The primary analytical year remained 2023.

The supplementary analytical year remained 2024.

The statistical configuration remained unchanged.

No Git whitespace errors were reported.

The supplementary analysis therefore
preserved the original primary analytical
outputs and configuration.

##### Supplementary Output Reproducibility

Repeated execution was selected to evaluate
deterministic supplementary output generation.

The eight supplementary output files
will be compared using SHA-256 checksums.

```bash
python scripts/supplementary_year_analysis.py && \
shasum -a 256 \
data/processed/*2024.csv \
results/supplementary*.csv \
results/supplementary*.txt \
results/figures/12_* \
> /tmp/cern_supplementary_first.txt && \
python scripts/supplementary_year_analysis.py && \
shasum -a 256 \
data/processed/*2024.csv \
results/supplementary*.csv \
results/supplementary*.txt \
results/figures/12_* \
> /tmp/cern_supplementary_second.txt && \
diff /tmp/cern_supplementary_first.txt \
/tmp/cern_supplementary_second.txt
```

Additional verification:

```bash
wc -l /tmp/cern_supplementary_first.txt

shasum -a 256 -c /tmp/cern_2023_baseline_sha256.txt
```

###### Actual Reproducibility Results

The supplementary analytical pipeline was
executed twice using the same configuration,
source datasets and random seed.

Both executions completed successfully.

The SHA-256 checksum comparison returned
no differences between the two executions.

The checksum manifest contained eight entries:

```text
8 /tmp/cern_supplementary_first.txt
```

| Supplementary output | Reproducibility |
|---|---|
| analysis_dataset_2024.csv | Passed |
| excluded_countries_2024.csv | Passed |
| merged_all_countries_2024.csv | Passed |
| supplementary_country_membership.csv | Passed |
| supplementary_year_results.csv | Passed |
| supplementary_year_summary.txt | Passed |
| 12_year_comparison.png | Passed |
| 12_year_comparison.pdf | Passed |

All eight supplementary outputs were
byte-identical across repeated executions.

The internal integrity verification
confirmed that all 39 original files,
including the configuration, remained unchanged.

The independent external checksum
verification confirmed that all 38
original analytical output files remained
unchanged.

Deterministic supplementary output generation
was therefore verified within the existing
local computational environment.

Cross-platform reproducibility and
fresh-environment reproducibility remain
subject to subsequent verification.

##### Automated Supplementary Tests

A dedicated supplementary test module
was implemented:

tests/test_supplementary_year_analysis.py

The test module contains 12 automated tests.

The shared testing fixture regenerates
the required primary analytical inputs.

Previously generated supplementary files
are removed before supplementary execution
to prevent stale supplementary outputs
from satisfying the automated tests.

Original analytical files are recorded
using SHA-256 checksums before and after
supplementary execution.

| Test | Verification purpose |
|---|---|
| test_supplementary_output_files | Eight expected output files |
| test_supplementary_dataset | Dataset completeness and reference observations |
| test_supplementary_country_accounting | Complete accounting of 30 countries |
| test_supplementary_expected_exclusions | Expected 2024 exclusions |
| test_matched_country_membership | Shared geographical membership |
| test_supplementary_result_structure | Statistical result structure |
| test_supplementary_correlation_accuracy | Recalculation using SciPy |
| test_primary_result_preservation | Repeated primary-year estimates |
| test_matched_supplementary_equivalence | Identical full and matched 2024 results |
| test_supplementary_bootstrap_accounting | Confidence intervals and iteration accounting |
| test_supplementary_figure_formats | PNG and PDF format verification |
| test_original_file_preservation | Original output integrity |

###### Complete Automated Test Source Code

<details>
<summary>tests/test_supplementary_year_analysis.py</summary>

```python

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

```

</details>

###### Execution Commands

```bash
python -m py_compile tests/test_supplementary_year_analysis.py

python -m pytest tests/test_supplementary_year_analysis.py --collect-only -q

python -m pytest tests/test_supplementary_year_analysis.py -v

python -m pytest tests/ -q
```

###### Expected Test Distribution

| Test category | Expected tests |
|---|---:|
| Data cleaning and validation | 12 |
| Descriptive statistics | 11 |
| Descriptive visualisations | 8 |
| Correlation and sensitivity analysis | 18 |
| Permutation analysis | 10 |
| Supplementary year analysis | 12 |
| Total | 71 |

###### Actual Automated Test Results

Python syntax verification completed
successfully without errors.

Automated test collection returned:

```text
12 tests collected in 1.18s
```

The dedicated supplementary test module
was executed successfully.

```text
12 passed in 4.69s
```

| Automated test | Actual result |
|---|---|
| test_supplementary_output_files | PASSED |
| test_supplementary_dataset | PASSED |
| test_supplementary_country_accounting | PASSED |
| test_supplementary_expected_exclusions | PASSED |
| test_matched_country_membership | PASSED |
| test_supplementary_result_structure | PASSED |
| test_supplementary_correlation_accuracy | PASSED |
| test_primary_result_preservation | PASSED |
| test_matched_supplementary_equivalence | PASSED |
| test_supplementary_bootstrap_accounting | PASSED |
| test_supplementary_figure_formats | PASSED |
| test_original_file_preservation | PASSED |

All 12 supplementary tests passed.

###### Complete Project Test Suite Verification

The complete automated test suite was
executed using:

```bash
python -m pytest tests/ -q
```

Actual execution result:

```text
71 passed in 19.67s
```

| Test category | Tests passed | Tests failed |
|---|---:|---:|
| Data cleaning and validation | 12 | 0 |
| Descriptive statistics | 11 | 0 |
| Descriptive visualisations | 8 | 0 |
| Correlation and sensitivity analysis | 18 | 0 |
| Permutation analysis | 10 | 0 |
| Supplementary year analysis | 12 | 0 |
| Total | 71 | 0 |

No failed or skipped tests were reported.

The complete project test suite passed
successfully following integration of
the supplementary analytical pipeline.

###### Final Source and Output Integrity Verification

The recorded source and reference checksums
were verified using:

```bash
shasum -a 256 -c data/raw/SHA256SUMS.txt

shasum -a 256 -c data/reference/SHA256SUMS.txt

shasum -a 256 -c /tmp/cern_2023_baseline_sha256.txt

git diff --check
```

| Verification category | Result |
|---|---|
| Raw source files | 5/5 passed |
| Recorded reference files | 1/1 passed |
| Original analytical output files | 38/38 passed |
| Git whitespace verification | Passed |

All recorded checksums matched their
corresponding files.

No Git whitespace errors were reported.

The supplementary analytical implementation
and automated testing phase was completed
successfully.

##### Methodological Limitations

The supplementary analysis assesses
temporal consistency rather than
establishing causal relationships.

The two analytical years include many
of the same countries and cannot be
considered independent replications.

Matched-country selection reduces
differences in sample composition but
does not eliminate confounding.

No formal statistical test of changes
in correlation coefficients between
years is performed.

Secondary associations remain exploratory.

P-values are not adjusted for multiple
comparisons.

The original 2023 analysis remains
the primary statistical analysis.

#### 11. Scientific Interpretation

##### Preliminary Interpretation of the 2023 Analysis

The primary analysis did not identify a
statistically significant association
between healthcare expenditure as a
percentage of GDP and reported chlamydia
notification rates.

The secondary analyses identified strong
positive rank correlations involving
healthcare expenditure per capita and
GDP per capita.

One possible explanation is that countries
with greater economic and healthcare
resources may have more extensive diagnostic
testing, screening and surveillance systems.

However, testing availability and surveillance
intensity were not directly measured.

The findings cannot establish that higher
healthcare expenditure causes higher
chlamydia infection rates.

Healthcare expenditure per capita and GDP
per capita are economically related indicators.

Their separate bivariate associations cannot
establish independent effects.

The primary association was sensitive to
group-level outlier exclusions.

The secondary Spearman correlations were
comparatively robust across the investigated
sensitivity scenarios.

##### Relationship Between Economic Indicators

The correlation matrix analysis identified
a strong association between healthcare
expenditure per capita and GDP per capita.

The Spearman coefficient was 0.9881 and
the Pearson coefficient was 0.9404.

This finding indicates that the two
indicators capture substantially
overlapping economic characteristics.

The strong positive correlations between
these indicators and reported chlamydia
notification rates may therefore reflect
shared economic characteristics rather
than independent effects.

Differences in diagnostic testing,
screening availability and surveillance
capacity remain possible explanations.

These mechanisms were not directly
measured in the present study.

The findings should not be interpreted
as evidence that greater healthcare
expenditure causes more chlamydia
infections.

The exploratory bivariate methodology
was retained without introducing a
multivariable regression model.

##### Limitations

- Cross-sectional ecological study design.
- Small analytical sample of 23 countries.
- Exclusion of seven countries because of
  incomplete data.
- Differences in national testing and
  surveillance practices.
- Notification rates may not represent
  true infection incidence or prevalence.
- Potential socioeconomic confounding.
- No multivariable adjustment.
- Possible dependence between countries.
- Approximate Spearman p-values.
- Unadjusted exploratory comparisons.
- Uncertainty associated with bootstrap
  confidence intervals in a small sample.

##### 11.1. Overview of Analytical Findings

The project investigated associations
between reported chlamydia notification
rates and healthcare expenditure across
EU/EEA countries.

The primary analytical year was 2023,
with 23 complete-case countries.

The supplementary analytical year was
2024, with 22 complete-case countries.

The primary exposure was healthcare
expenditure as a percentage of GDP.

Healthcare expenditure per capita and
GDP per capita were included as
secondary exploratory exposures.

Spearman rank correlation was selected
as the primary statistical method.

Pearson correlation was included as a
complementary analytical method.

##### 11.2. Primary Research Question

The primary research question examined
whether healthcare expenditure as a
percentage of GDP was associated with
reported chlamydia notification rates.

The primary 2023 Spearman correlation
produced the following results:

| Statistical indicator | Result |
|---|---:|
| Sample size | 23 |
| Spearman rho | 0.2974 |
| Asymptotic p-value | 0.168107 |
| Permutation p-value | 0.167008 |
| 95% bootstrap CI lower limit | -0.2032 |
| 95% bootstrap CI upper limit | 0.6614 |
| Significance threshold | 0.05 |

A positive monotonic association was
observed.

However, the association did not reach
the predefined statistical significance
threshold.

The bootstrap confidence interval
included zero and indicated substantial
uncertainty surrounding the estimated
association.

The complementary Pearson correlation
also demonstrated a positive association:

r = 0.3532, p = 0.098271.

The primary results therefore did not
provide sufficient statistical evidence
to reject the null hypothesis of no
association.

This does not establish that an underlying
association is absent.

##### 11.3. Secondary Research Questions

Healthcare expenditure per capita and
GDP per capita demonstrated strong
positive Spearman correlations with
reported chlamydia notification rates.

| Exposure | Spearman rho | p-value | 95% bootstrap CI |
|---|---:|---:|---|
| Healthcare expenditure per capita | 0.8093 | 2.9233e-06 | 0.5578 to 0.9275 |
| GDP per capita | 0.8053 | 3.5589e-06 | 0.5524 to 0.9270 |

Both secondary associations were
statistically significant at the
nominal significance threshold of 0.05.

Countries with higher expenditure per
capita and higher GDP per capita
generally demonstrated higher reported
chlamydia notification rates.

These findings describe country-level
associations rather than causal effects.

The secondary analyses were exploratory
and were not adjusted for multiple
statistical comparisons.

##### 11.4. Interpretation of Healthcare Expenditure Indicators

Healthcare expenditure as a percentage
of GDP measures the relative proportion
of national economic output allocated
to healthcare.

Healthcare expenditure per capita
measures expenditure relative to the
population size.

These indicators represent different
economic characteristics.

A country may allocate a relatively
small proportion of GDP to healthcare
while maintaining high absolute
healthcare expenditure per person.

Conversely, a country with lower GDP
per capita may allocate a substantial
proportion of GDP to healthcare while
maintaining lower absolute expenditure
per person.

The stronger observed association for
healthcare expenditure per capita
suggests that absolute economic
resources may be more closely related
to reported notification rates than
the relative proportion of GDP allocated
to healthcare.

However, this interpretation remains
exploratory.

##### 11.5. Interrelationships Between Economic Indicators

The correlation matrix identified a
very strong association between
healthcare expenditure per capita
and GDP per capita.

| Statistical method | Correlation |
|---|---:|
| Spearman | 0.9881 |
| Pearson | 0.9404 |

These indicators are economically and
partly mathematically related.

Consequently, their separate bivariate
associations with chlamydia notification
rates cannot be interpreted as independent
effects.

Multivariable regression was not
implemented because of the small
analytical sample and substantial
collinearity between the secondary
economic indicators.

The project therefore retained its
exploratory bivariate analytical design.

##### 11.6. Outlier Sensitivity Analysis

Potential outliers were identified
using the interquartile range method.

Denmark and Iceland were identified
as potential upper outliers for
chlamydia notification rates.

Ireland, Luxembourg and Liechtenstein
were identified as potential upper
outliers for GDP per capita.

All valid observations were retained
in the primary analysis.

Alternative exclusion scenarios were
evaluated as supplementary sensitivity
analyses.

| Scenario | Sample size | Primary Spearman rho | p-value |
|---|---:|---:|---:|
| Main analysis | 23 | 0.2974 | 0.168107 |
| Exclude outcome outliers | 21 | 0.1494 | 0.518188 |
| Exclude GDP outliers | 20 | 0.6150 | 0.003900 |
| Exclude all identified outliers | 18 | 0.5562 | 0.016518 |

The primary association was sensitive
to the exclusion of groups of countries.

Excluding GDP outliers produced a
stronger positive correlation.

However, these supplementary findings
do not replace the original primary
analysis.

The exclusions were investigated to
evaluate sensitivity rather than to
obtain statistically significant results.

The secondary Spearman associations
remained positive and statistically
significant across the investigated
outlier exclusion scenarios.

##### 11.7. Leave-One-Out Influence Analysis

Leave-one-out analysis evaluated the
influence of removing each country
individually.

A total of 138 correlation estimates
were generated.

All investigated leave-one-out
correlation coefficients remained
positive.

For the primary Spearman association,
the coefficients ranged from approximately
0.2095 to 0.3936.

Luxembourg produced the largest
absolute change in the primary
Spearman correlation coefficient.

Liechtenstein was particularly influential
for the secondary Pearson correlations.

The findings demonstrate that individual
countries can influence the magnitude
of estimated country-level associations.

However, the overall positive direction
of the associations remained consistent
across the investigated individual
country exclusions.

##### 11.8. Permutation-Based Statistical Verification

Permutation testing was performed
using 100,000 outcome permutations
per exposure.

The same generated permutation indices
were used for all three exposures.

| Exposure | Asymptotic p-value | Permutation p-value |
|---|---:|---:|
| Healthcare expenditure (% GDP) | 0.168107 | 0.167008 |
| Healthcare expenditure per capita | 2.9233e-06 | 1.99998e-05 |
| GDP per capita | 3.5589e-06 | 1.99998e-05 |

The primary association remained
statistically non-significant.

Both secondary associations remained
statistically significant at the
nominal 0.05 threshold.

All three significance classifications
agreed between asymptotic and
permutation-based inference.

The secondary permutation p-values
were limited by the resolution of
the Monte Carlo permutation procedure.

Only one extreme permutation was
observed for each secondary association.

The permutation p-values therefore
should not be interpreted as precise
estimates of extremely small tail
probabilities.

Permutation testing also assumes
exchangeability of observations.

Potential dependence between European
countries may limit this assumption.

##### 11.9. Supplementary Analytical Year Verification

The supplementary 2024 analysis
evaluated descriptive temporal
consistency of the observed associations.

| Exposure | Full 2023 rho | Full 2024 rho |
|---|---:|---:|
| Healthcare expenditure (% GDP) | 0.2974 | 0.4153 |
| Healthcare expenditure per capita | 0.8093 | 0.7992 |
| GDP per capita | 0.8053 | 0.7670 |

The primary association remained
statistically uncertain in both years.

The secondary exposures demonstrated
strong positive rank correlations
in both analytical years.

Matched-country analysis restricted
both years to the same 22 countries.

| Exposure | Matched 2023 rho | Matched 2024 rho |
|---|---:|---:|
| Healthcare expenditure (% GDP) | 0.3913 | 0.4153 |
| Healthcare expenditure per capita | 0.8058 | 0.7992 |
| GDP per capita | 0.8012 | 0.7670 |

The matched-country analysis demonstrated
relatively small differences between
year-specific Spearman coefficients.

The exclusion of Liechtenstein from
the matched 2023 dataset also reduced
the apparent between-year differences
in secondary Pearson correlations.

These findings support descriptive
temporal consistency.

However, the same countries contributed
to both analytical years.

The supplementary analysis does not
constitute independent replication.

No formal statistical test of
between-year correlation differences
was performed.

##### 11.10. Epidemiological Interpretation

Reported chlamydia notification rates
represent diagnosed and reported cases
rather than the complete underlying
burden of chlamydia infection.

Differences in notification rates
between countries may reflect differences
in:

- Underlying infection incidence.
- Access to healthcare services.
- Availability of diagnostic testing.
- Screening policies.
- Healthcare-seeking behaviour.
- Surveillance system characteristics.
- Reporting completeness.
- Population demographic characteristics.

Countries with greater economic
resources may have greater capacity
to detect, diagnose and report
chlamydia infections.

This provides a plausible explanation
for the observed positive associations
between economic resources and
reported notification rates.

However, diagnostic testing intensity,
screening coverage and surveillance
quality were not directly measured
in this project.

The proposed explanation therefore
remains a hypothesis rather than
an empirically demonstrated mechanism.

Higher reported notification rates
should not automatically be interpreted
as evidence of poorer population
sexual health.

Similarly, lower notification rates
should not automatically be interpreted
as evidence of lower infection burden.

##### 11.11. Methodological Strengths

The project incorporated the following
methodological strengths:

- Publicly available institutional
  data sources.
- Explicit geographical scope.
- Comparable analytical years.
- Transparent complete-case strategy.
- Standardised country identifiers.
- Source data integrity verification.
- Automated data cleaning and merging.
- Descriptive statistical analysis.
- Complementary correlation methods.
- Paired bootstrap confidence intervals.
- Outlier sensitivity analysis.
- Leave-one-out influence analysis.
- Permutation-based statistical verification.
- Supplementary analytical year comparison.
- Matched-country analysis.
- Deterministic output generation.
- Automated scientific visualisations.
- Automated numerical verification.
- Version-controlled development.
- Extensive methodological documentation.

These procedures improve transparency
and computational reproducibility.

They do not eliminate limitations
inherent to the observational data.

##### 11.12. Methodological Limitations

###### Ecological Study Design

The unit of analysis was the country
rather than the individual.

Country-level associations cannot
be directly applied to individual
patients or populations.

The analysis is therefore subject
to the ecological fallacy.

###### Observational and Cross-Sectional Design

The analytical years were examined
using separate cross-sectional analyses.

Temporal ordering and causal relationships
cannot be established.

###### Small Analytical Sample

The primary analysis included 23
countries and the supplementary
analysis included 22 countries.

The limited sample size reduces
statistical precision and may increase
sensitivity to individual observations.

###### Missing Data and Selection Bias

Seven countries were excluded from
the primary analysis and eight from
the supplementary analysis.

Missing observations may not occur
randomly across countries.

The complete-case strategy may therefore
introduce selection bias.

The results cannot automatically
be generalised to all EU/EEA countries.

###### Surveillance and Reporting Heterogeneity

Countries differ in diagnostic testing,
screening policies, surveillance systems
and reporting practices.

Reported notification rates may not
be directly comparable measures of
underlying infection incidence.

###### Unmeasured Confounding

Potential confounding variables
were not included in the analysis.

These include population age structure,
sexual behaviour, screening intensity,
healthcare accessibility and socioeconomic
characteristics.

The observed associations may reflect
these unmeasured factors.

###### Economic Indicator Collinearity

Healthcare expenditure per capita
and GDP per capita were strongly
correlated.

Their independent contributions
could not be established.

###### Nominal Monetary Indicators

The per-capita economic indicators
were expressed in euros rather than
purchasing power-adjusted units.

Differences in national price levels
and purchasing power were not accounted
for.

###### Country-Level Dependence

European countries may share economic,
geographical, institutional and
epidemiological characteristics.

The statistical independence and
exchangeability assumptions may
therefore be imperfect.

###### Multiple Statistical Comparisons

The project included multiple
correlation and sensitivity analyses.

No formal multiple-comparison
adjustment was applied.

Secondary and supplementary p-values
should therefore be interpreted
as exploratory.

###### Bootstrap and Permutation Limitations

Bootstrap confidence intervals
were estimated using finite resampling.

The small sample size may limit
the accuracy of percentile bootstrap
confidence intervals.

Permutation p-values were estimated
using a finite number of random
permutations.

Very small p-values were subject
to Monte Carlo resolution limitations.

###### Temporal Comparison Limitations

The same countries contributed
to both analytical years.

The supplementary analysis cannot
be interpreted as independent
replication.

No formal between-year statistical
comparison was performed.

###### Computational Reproducibility

Repeated execution within the
existing local computational
environment produced identical
verified output files.

Fresh-environment and cross-platform
reproducibility remain subject to
subsequent verification.

##### 11.13. Final Scientific Conclusion

The project identified positive
associations between healthcare
expenditure indicators, GDP per
capita and reported chlamydia
notification rates across the
included EU/EEA countries.

The primary association between
healthcare expenditure as a percentage
of GDP and reported chlamydia
notification rates remained
statistically uncertain.

Healthcare expenditure per capita
and GDP per capita demonstrated
strong positive exploratory rank
correlations.

These secondary association patterns
remained broadly consistent across
the investigated sensitivity analyses
and supplementary analytical years.

Differences in diagnostic testing,
screening, healthcare accessibility
and surveillance capacity may contribute
to the observed associations.

However, the available data cannot
establish the mechanisms responsible
for these findings.

No causal relationship between
healthcare expenditure and underlying
chlamydia infection incidence can
be established.

The findings highlight the importance
of interpreting reported infectious
disease notification rates within
their economic, healthcare and
surveillance contexts.

The project demonstrates the application
of reproducible computational data
analysis methods to an exploratory
public health research question.

#### 12. Troubleshooting

##### Matplotlib Font Weight Warning

During statistical visualisation generation,
the following warning was reported:

```text
findfont: Failed to find font weight medium for DejaVu Sans, now using 400.
```

The warning originated from the requested
font weight in the correlation matrix
annotation code.

Matplotlib substituted regular font weight
instead of the requested medium weight.

The warning did not prevent successful
execution or figure generation.

The original setting was:

```python
fontweight="medium"
```

The proposed correction was:

```python
fontweight="normal"
```

The correction explicitly requests the
regular font weight that Matplotlib
previously selected as a fallback.

This modification does not affect the
underlying statistical calculations.

###### Resolution and Verification

The font weight setting was changed from
medium to normal.

The corrected script passed Python syntax
verification and executed successfully.

The original font weight warning did not
reappear.

All eight statistical figure files and both
correlation matrix CSV files were regenerated.

Repeated-execution SHA-256 verification
confirmed identical checksums for all ten
output files.

The troubleshooting issue was resolved
without modifying the statistical methodology
or underlying analytical calculations.

###### Initial Correction Attempt and Additional Failure

The initial correction attempted to restrict
descriptive figure collection to filename
prefixes 01 through 07.

Following the modification, the descriptive
visualisation test module was executed:

```bash
python -m pytest tests/test_visualisations.py -v
```

Actual result:

```text
8 failed in 5.14s
```

All eight tests reported the same error:

```text
TypeError: 'NoneType' object is not subscriptable
```

The shared pytest fixture returned None
instead of the expected dictionary.

Further investigation was performed using:

```bash
python -m pytest tests/test_visualisations.py -x -vv --tb=long

cat tests/test_visualisations.py

git diff -- tests/test_visualisations.py
```

The detailed diagnostic execution reported:

```text
1 failed in 5.28s
```

Execution stopped after the first failure
because the -x option was specified.

Inspection of the complete source code and
Git diff identified two implementation issues:

- The original return dictionary had been
  accidentally removed.
- The PDF file collection assignment was
  incorrectly positioned outside the fixture
  function.

Despite these test failures, source validation,
data cleaning and generation of all 14
descriptive figure files completed successfully.

The failure therefore originated from the
testing framework rather than the analytical
pipeline.

###### Revised Correction

The complete descriptive visualisation test
file was revised to restore the original
fixture return dictionary and correct
Python indentation.

A reusable tuple named descriptive_prefixes
was introduced to restrict figure collection
to prefixes 01 through 07.

Both PNG and PDF collection operations were
positioned inside the fixture function.

The fixture explicitly returns:

- The analytical dataset.
- The expected descriptive figure filenames.
- The collected descriptive PNG files.
- The collected descriptive PDF files.

All eight original automated test functions
and their assertions were preserved.

No statistical calculations, source data,
analytical methodology or figure generation
scripts were modified.

###### Final Resolution Verification

The revised descriptive visualisation test
module passed Python syntax verification.

The corrected module was executed:

```bash
python -m pytest tests/test_visualisations.py -v
```

Actual result:

```text
8 passed in 5.76s
```

The complete project test suite was executed:

```bash
python -m pytest tests/ -q
```

Actual result:

```text
49 passed in 11.25s
```

| Verification stage | Passed | Failed |
|---|---:|---:|
| Initial complete test suite | 46 | 3 |
| Initial correction attempt | 0 | 8 |
| Revised descriptive test module | 8 | 0 |
| Final complete test suite | 49 | 0 |

The integration issue was successfully
resolved.

The descriptive and statistical visualisation
components now coexist within the shared
figures directory while maintaining
separate automated verification.

All original descriptive test assertions
were preserved.

No changes to the statistical methodology,
analytical dataset or calculated results
were required.

This troubleshooting process demonstrated
the importance of modular testing, Python
indentation, fixture return values and
integration testing during incremental
software development.

Issue status: Resolved.

##### Final Statistical Integration Verification

The complete statistical pipeline
was evaluated following integration
of the supplementary analytical
year analysis.

| Verification | Final result |
|---|---|
| Correlation and sensitivity tests | 18 passed |
| Permutation tests | 10 passed |
| Supplementary year tests | 12 passed |
| Complete project test suite | 71 passed |
| Complete test execution time | 19.67 seconds |
| Supplementary output reproducibility | 8/8 identical |
| Original analytical output preservation | 38/38 unchanged |
| Internal original file verification | 39/39 unchanged |
| Recorded source and reference checksums | 6/6 passed |
| Git whitespace verification | Passed |

No additional execution errors
were identified during supplementary
analytical integration.

The previously identified visualisation
test integration issue remained resolved.

The primary 2023 analytical outputs
and configuration remained unchanged.

The supplementary analytical year
was successfully integrated without
replacing the primary analytical
results.

##### Statistical Scope Completion Decision

Following successful implementation
and verification of the statistical
analyses, the analytical scope was
considered sufficient for the
semester project.

No additional statistical models
were introduced.

Subsequent development will focus on:

- Automated pipeline reconstruction.
- Fresh-environment verification.
- Documentation quality assurance.
- Scientific communication.
- Final project submission.

This decision was made to prioritise
reproducibility, methodological clarity
and successful project completion.

#### 13. Day 6 Completion Summary

Day 6 focused on implementation,
verification and documentation of
the project's statistical analytical
pipeline.

##### Completed Development Activities

- Statistical configuration.
- Spearman rank correlation.
- Complementary Pearson correlation.
- Paired bootstrap confidence intervals.
- Outlier sensitivity analysis.
- Leave-one-out influence analysis.
- Statistical correlation matrices.
- Statistical visualisations.
- Automated statistical testing.
- Visualisation test integration correction.
- Permutation-based statistical verification.
- Supplementary 2024 analysis.
- Matched-country comparison.
- Supplementary scientific visualisation.
- Supplementary automated testing.
- Repeated output reproducibility verification.
- Original output integrity verification.
- Final scientific interpretation.
- Methodological limitations documentation.

##### Final Analytical Indicators

| Indicator | Result |
|---|---:|
| Analytical years | 2 |
| Primary analytical countries | 23 |
| Supplementary analytical countries | 22 |
| Matched countries | 22 |
| Main correlation estimates | 6 |
| Outlier sensitivity estimates | 18 |
| Leave-one-out estimates | 138 |
| Supplementary correlation estimates | 24 |
| Bootstrap evaluations across reported scenarios | 480000 |
| Permutation evaluations across exposures | 300000 |
| Scientific figure designs | 12 |
| PNG figure exports | 12 |
| PDF figure exports | 12 |
| Generated analytical output files | 46 |
| Automated tests passed | 71 |
| Automated tests failed | 0 |

##### Final Verification Status

All implemented statistical analyses
executed successfully.

All 71 automated tests passed.

All six recorded source and reference
checksums were verified.

The original 2023 analytical outputs
remained unchanged following the
supplementary analysis.

Deterministic output generation was
verified within the existing local
computational environment.

##### Remaining Development Activities

The statistical analytical phase
was completed.

The following activities remain:

- Implementation of rebuild.sh.
- Complete pipeline reconstruction.
- Fresh-clone verification.
- Fresh-environment verification.
- Final documentation audit.
- One-page scientific report.
- Final project presentation.
- Short project video.
- Final submission and pull request.

##### Day 6 Status

Statistical implementation and
verification completed successfully.

All 71 automated tests passed.

The statistical implementation was
committed and pushed successfully
to the remote GitHub repository.

##### Git Commit and Repository Synchronisation

The Day 6 implementation was committed using:

```bash
git commit -m "Day 6: Complete statistical analysis, permutation verification and supplementary year comparison"
```

The commit was pushed using:

```bash
git push origin main
```

Repository status was verified using:

```bash
git status

git log --oneline -5
```

| Git indicator | Actual result |
|---|---|
| Commit identifier | f251905 |
| Branch | main |
| Files committed | 35 |
| Insertions | 13741 |
| Deletions | 8 |
| Push status | Successful |
| Remote synchronisation | Successful |
| Working tree | Clean |
| Remaining staged changes | 0 |

##### Post-Commit Documentation Inspection

A documentation inspection was performed using:

```bash
grep -nEi 'pending|paste complete|todo|placeholder' README.md

wc -l README.md

du -h README.md
```

The inspection identified several
remaining documentation placeholders
and outdated project status statements.

At the time of inspection:

| Documentation indicator | Result |
|---|---:|
| README lines | 14274 |
| Reported README disk usage | 372 KiB |

The remaining documentation issues
were identified after the successful
statistical implementation commit.

A separate documentation correction
commit was selected to preserve
the existing Git development history.

No statistical implementation changes
were required as a result of this
documentation inspection.

---

## Post-Day 6 — Repository Synchronisation and Pull Request

### 1. Purpose

Following the completion of Day 6, an additional repository
management activity was performed to synchronise the personal
GitHub fork with the original course repository and make the
current project available for review through a pull request.

This activity was administrative and technical rather than
analytical. It did not constitute the beginning of Day 7.

The statistical analysis, datasets, visualisations, automated
tests and scientific conclusions remained unchanged.

### 2. Repository references

Original course repository (upstream):

https://github.com/MindaugasSarpis/2026_FF_Student_Projects

Personal GitHub fork (origin):

https://github.com/paulipalipeh/2026_FF_Student_Projects

Project directory:

`Pauli_Ahmetzeki/`

Development branch:

`main`

### 3. Initial repository status

The following commands were executed:

```bash
git status
git remote -v
git fetch upstream
git rev-list --left-right --count upstream/main...main
git diff --stat upstream/main...main
git diff --name-only upstream/main...main
```

The working tree was clean, and the local main branch was
synchronised with origin/main.

The latest completed Day 6 commit was:

```text
39a9aab
Day 6: Finalise permutation results, source integrity
and project progress documentation
```

However, only the origin remote had been configured locally.

### 4. Troubleshooting: missing upstream remote

The initial attempt to fetch upstream produced the following
error:

```text
fatal: 'upstream' does not appear to be a git repository
fatal: Could not read from remote repository.
```

Subsequent comparison commands failed with:

```text
fatal: ambiguous argument 'upstream/main...main':
unknown revision or path not in the working tree.
```

The cause was the absence of a locally configured upstream
remote, rather than a problem with the project files.

No project files or existing commits were modified by these
failed commands.

### 5. Configuration of the upstream remote

The original course repository was registered as an additional
Git remote:

```bash
git remote add upstream https://github.com/MindaugasSarpis/2026_FF_Student_Projects.git
git remote -v
```

The resulting remote configuration was:

| Remote | Repository |
| --- | --- |
| origin | paulipalipeh/2026_FF_Student_Projects |
| upstream | MindaugasSarpis/2026_FF_Student_Projects |

The upstream remote provides access to changes in the original
course repository, while origin refers to the personal fork.

The upstream repository was subsequently fetched:

```bash
git fetch upstream
```

The fetch completed successfully.

A new remote-tracking branch was created:

```text
main -> upstream/main
```

Fetching downloaded repository objects and references without
merging them into the local development branch.

### 6. Branch divergence assessment

The following command was executed:

```bash
git rev-list --left-right --count upstream/main...main
```

Actual output:

```text
32    11
```

Interpretation:

- The original course repository contained 32 commits not
  present in the local main branch.
- The local main branch contained 11 commits not present
  in upstream/main.

This divergence resulted from independent development of
the semester project and continued contributions to the
shared course repository.

### 7. Pull request file scope verification

The following commands were executed:

```bash
git --no-pager diff --stat upstream/main...main

git --no-pager diff --name-only upstream/main...main

git --no-pager diff --name-only upstream/main...main | grep -v '^Pauli_Ahmetzeki/'

git --no-pager log --oneline upstream/main..main

git status
```

The --no-pager option was used because the initial long
comparison output appeared to be displayed through Git's
interactive pager.

The complete comparison produced:

```text
84 files changed, 23144 insertions(+)
```

The command filtering files outside Pauli_Ahmetzeki/
returned no output.

This established that all proposed changes were restricted
to the personal project directory.

No unrelated course files or other students' project files
were included in the proposed changes.

The working tree remained clean.

### 8. Development commits before synchronisation

The following 11 commits were identified:

| Commit | Description |
| --- | --- |
| 9461322 | Initialize project structure, environment and documentation |
| 87d33f1 | Update README by removing project year and start date |
| c94c7b4 | Day 2: Collect official datasets and document data acquisition and coverage |
| 1087bee | Day 3: Validate source data, build cleaning pipeline and add automated tests |
| 27d1834 | Day 3: Complete documentation and resolve formatting warnings |
| 4bd5e24 | Day 4: Implement descriptive statistics and automated statistical tests |
| 79afd41 | Day 5: Implement scientific visualisations and automated visualisation tests |
| da8ccc1 | Day 5: Ensure deterministic PDF exports and complete reproducibility documentation |
| f251905 | Day 6: Complete statistical analysis, permutation verification and supplementary year comparison |
| 17d64d4 | Day 6: Complete statistical documentation and resolve remaining README placeholders |
| 39a9aab | Day 6: Finalise permutation results, source integrity and project progress documentation |

### 9. Creation of a safety backup branch

Before synchronising the branches, a local backup branch
was created:

```bash
git branch backup-before-upstream-sync
git --no-pager branch -v
```

The backup branch pointed to:

```text
39a9aab
```

This preserved a direct reference to the completed Day 6
project state before the upstream merge.

The backup branch was retained as a precaution.

### 10. Repository synchronisation strategy

A merge-based synchronisation strategy was selected instead
of rebasing the published development history.

The reasons were:

- Preserve all existing development commits.
- Avoid rewriting published commit history.
- Avoid requiring a force push.
- Incorporate the latest upstream changes.
- Maintain a traceable repository history.

The following command was executed:

```bash
git merge upstream/main --no-edit
```

Actual result:

```text
Merge made by the 'ort' strategy.
```

The merge completed without conflicts.

The merge incorporated upstream changes with the following
summary:

```text
132 files changed, 14091 insertions(+),
113714 deletions(-)
```

These changes originated from the original course repository.
They included updates to other students' projects and the
removal of previously stored data logs.

They were not independent modifications made by this project.

The resulting merge commit was:

```text
c48c18c
Merge remote-tracking branch 'upstream/main'
```

The upstream commit incorporated during synchronisation was:

```text
67683af
Merge pull request #44 from azvirb/main
```

### 11. Post-merge verification

The following commands were executed:

```bash
git status

git --no-pager log --oneline -5

git rev-list --left-right --count upstream/main...main
```

Actual divergence:

```text
0    12
```

All 32 previously missing upstream commits had been
incorporated.

The 12 unique local commits consisted of the original
11 development commits and one merge commit.

The working tree was clean.

### 12. Project integrity verification

The tracked project files were compared against the
pre-merge backup branch.

```bash
git --no-pager diff --stat backup-before-upstream-sync HEAD -- .

git --no-pager diff --name-only backup-before-upstream-sync HEAD -- .
```

Both commands returned no output.

These commands were executed from within the
Pauli_Ahmetzeki project directory.

The results established that no tracked files within
the project directory had changed during synchronisation.

The proposed pull request was then checked again:

```bash
git --no-pager diff --stat upstream/main...main

git --no-pager diff --name-only upstream/main...main | grep -v '^Pauli_Ahmetzeki/'
```

The comparison remained:

```text
84 files changed, 23144 insertions(+)
```

The file scope filtering command again returned no output.

Therefore, the upstream merge did not introduce unrelated
changes into the proposed pull request.

### 13. Publication of the synchronised repository

The synchronised local branch was pushed to the personal fork:

```bash
git push origin main
```

Actual push result:

```text
39a9aab..c48c18c  main -> main
```

The push completed successfully without force pushing.

Final repository verification commands:

```bash
git status

git --no-pager log --oneline -5

git rev-list --left-right --count upstream/main...main

git rev-list --left-right --count origin/main...main
```

Actual results:

```text
Upstream divergence: 0    12
Origin divergence:   0    0
```

The local and personal remote branches pointed to the same
commit:

```text
c48c18c (HEAD -> main, origin/main, origin/HEAD)
```

The working tree was clean.

### 14. Pull request creation

A pull request was created in the original course repository
to make the current project available for review.

Pull request number:

`#51`

Pull request URL:

https://github.com/MindaugasSarpis/2026_FF_Student_Projects/pull/51

Pull request title:

Pauli_Ahmetzeki: Chlamydia and healthcare expenditure
in EU/EEA countries (in progress)

Pull request configuration:

| Setting | Value |
| --- | --- |
| Base repository | MindaugasSarpis/2026_FF_Student_Projects |
| Base branch | main |
| Head repository | paulipalipeh/2026_FF_Student_Projects |
| Compare branch | main |
| Initial commits | 12 |
| Initial changed files | 84 |
| Initial inserted lines | 23144 |
| Status at verification | Open |

The description was:

> Semester project: analysing the association between
> reported chlamydia notification rates and healthcare
> expenditure across EU/EEA countries using ECDC and
> Eurostat data for 2023 and 2024.
>
> Data collection, cleaning, descriptive statistics,
> correlation analysis, sensitivity analyses and
> visualisations have been completed. All 71 automated
> tests have passed.
>
> Work in progress. I will continue adding commits for
> the automated rebuild pipeline, reproducibility
> verification and final submission materials.

The title and description followed the concise,
work-in-progress style observed in other students'
pull requests.

A draft pull request was initially considered.
However, the created pull request was verified as Open.

The project remained explicitly identified as unfinished.

### 15. Scientific and technical integrity

No changes were made to:

- Original source datasets.
- Processed analytical datasets.
- Statistical analysis scripts.
- Statistical results.
- Visualisations.
- Automated test implementations.
- Statistical configuration.
- Scientific interpretations or conclusions.

The previously established Day 6 analytical state remained
unchanged.

The 71 automated tests had passed at the end of Day 6.
They were not rerun specifically for this repository
synchronisation activity because the tracked project
files were verified to be unchanged.

Full rebuild and fresh-environment verification remain
scheduled for subsequent development stages.

### 16. Repository management summary

| Verification | Result |
| --- | --- |
| Upstream remote configured | Successful |
| Upstream fetch | Successful |
| Initial upstream divergence | 32 behind, 11 ahead |
| Backup branch | Created |
| Backup commit | 39a9aab |
| Merge conflicts | None |
| Merge commit | c48c18c |
| Final upstream divergence | 0 behind, 12 ahead |
| Final origin divergence | 0 behind, 0 ahead |
| Project files altered by merge | None |
| Unrelated files in pull request | None |
| Push | Successful |
| Pull request | #51 |
| Working tree after push | Clean |

### 17. Concepts learned

This additional activity introduced or reinforced:

- Git remotes.
- The distinction between origin and upstream.
- Remote-tracking branches.
- Fetching without merging.
- Branch divergence.
- Three-dot Git comparisons.
- Git output pagers.
- File scope verification using grep.
- Backup branches.
- Merge-based repository synchronisation.
- Preservation of published commit history.
- Post-merge integrity verification.
- Pull requests and collaborative code review.
- The distinction between an open pull request and a
  draft pull request.

### 18. Development status

Day 6 remains completed.

The statistical analysis is complete within the currently
defined project scope.

The pull request is available for review and will receive
subsequent commits pushed to the personal main branch while
it remains open.

Remaining project development activities include:

- Automated rebuild pipeline.
- Fresh-clone reproducibility verification.
- Final documentation and quality audit.
- One-page scientific report.
- Presentation preparation.
- Short project video.
- Final submission.

Day 7 has not yet started.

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
- Final Day 5 visual review completed.
- Day 5 implementation committed and pushed successfully.
- Deterministic PDF generation verified; commit `da8ccc1` pushed.
- Main statistical correlation analysis completed.
- Paired bootstrap confidence intervals implemented.
- Outlier sensitivity analysis completed.
- Leave-one-out influence analysis completed.
- Permutation-based statistical verification completed.
- Supplementary 2024 analysis completed.
- Matched-country comparison completed.
- Twelve scientific visualisation designs generated.
- Twenty-four PNG and PDF figure exports generated.
- All 71 automated project tests passed in 19.67 seconds.
- Supplementary output reproducibility verified.
- Original primary analytical output integrity verified.
- Final scientific interpretation documented.
- Day 6 statistical implementation committed and pushed; commit `f251905`.
- Day 6 documentation corrections committed and pushed; commit `17d64d4`.
- Final raw data integrity verification completed.

### Current Analytical Dataset

- Target population: 30 EU/EEA countries.
- Analytical sample: 23 countries.
- Complete-case coverage: 76.7%.
- Primary observation year: 2023.
- Primary exposure: healthcare expenditure as percentage of GDP.
- Outcome: reported chlamydia notification rate per 100,000 population.

| Indicator | Primary analysis | Supplementary analysis |
|---|---:|---:|
| Observation year | 2023 | 2024 |
| Target EU/EEA countries | 30 | 30 |
| Complete-case countries | 23 | 22 |
| Excluded countries | 7 | 8 |
| Complete-case coverage | 76.7% | 73.3% |

Matched-country analysis included
22 countries with complete observations
in both analytical years.

The primary analytical year remains 2023.

The supplementary analytical year is 2024.

The statistical analytical phase
has been completed successfully.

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


---

## Post-Day 6 — Lecturer Review and Independent Reproducibility Verification

### Lecturer feedback

Following the submission of pull request #51, the lecturer
independently reviewed and executed the project.

The following feedback was received:

> Thanks, only Pauli_Ahmetzeki is touched and all files are
> small. On a fresh copy with pip install -r requirements.txt,
> the nine analysis scripts from check_coverage.py to
> supplementary_year_analysis.py finish without errors,
> the tables come out the same as the committed ones up to
> the last float digits, and pytest gives 71 passed.
> The main result (Spearman ρ = 0.297, p = 0.168, n = 23)
> is what the code produces.
>
> Before merging:
>
> Put a short "How to run" with the commands in order near
> the top of the README, or fill rebuild.sh, which is
> committed empty.
>
> Add a short Results section with the main numbers and
> links to the key figures.
>
> Move the 15,000-line development log, with its copies
> of every script, out of README.md into a separate file.
>
> Note that download_eurostat.py overwrites the raw
> snapshots: re-downloading today fails the checksum,
> because Eurostat revised Iceland's GDP on 9 Dec.
>
> Bring "Remaining Work" up to date; it still lists
> analyses that are done.

### Independent verification outcomes

| Verification | Result |
| --- | --- |
| Pull request file scope | Correct |
| File sizes | Acceptable |
| Dependency installation | Successful |
| Analysis scripts | All nine successful |
| Numerical reproducibility | Confirmed within floating-point precision |
| Automated tests | 71 passed |
| Primary statistical result | Independently confirmed |

The review established independent reproducibility of the
existing analytical workflow.

No changes to the statistical methodology or results were
requested.

The remaining corrections concern usability, documentation,
repository organisation and source-data preservation.

---

## Day 7 — Automated Rebuild and Source Snapshot Protection

### 7.1 Objectives

- Implement the previously empty rebuild.sh.
- Verify dependencies and source data before analysis.
- Execute all analytical stages in the correct order.
- Run the automated test suite.
- Prevent accidental overwriting of Eurostat snapshots.
- Preserve the independently verified statistical results.
- Address the lecturer's reproducibility recommendations.

### 7.2 Initial repository and environment verification

Commands executed:

```bash
pwd
git status
git --no-pager log --oneline -3
python --version

shasum -a 256 -c data/raw/SHA256SUMS.txt
shasum -a 256 -c data/reference/SHA256SUMS.txt
```

Initial repository commit: 5323b43.

The working tree was clean and synchronised with origin/main.

Python version: 3.14.7.

All five raw-data checksums and the reference-data checksum
passed.

### 7.3 Automated rebuild implementation

The previously empty rebuild.sh was implemented using Bash.

The pipeline performs the following stages:

1. Verify Python and dependency compatibility.
2. Verify raw and reference source checksums.
3. Assess data coverage.
4. Validate ECDC data.
5. Clean and merge datasets.
6. Calculate descriptive statistics.
7. Generate descriptive visualisations.
8. Execute correlation and sensitivity analyses.
9. Generate statistical visualisations.
10. Execute permutation analysis.
11. Execute supplementary year analysis.
12. Execute automated tests.

The script uses:

- set -euo pipefail for strict shell execution.
- Automatic project-directory resolution.
- A configurable Python executable.
- SHA-256 checksum verification.
- Compatibility with sha256sum and shasum.
- Progress messages for each execution stage.

The pipeline does not install dependencies or download
new source data.

The authoritative implementation is available in
[rebuild.sh](rebuild.sh).

Commands executed:

```bash
code rebuild.sh
bash -n rebuild.sh
chmod +x rebuild.sh
ls -l rebuild.sh
```

Bash syntax validation passed.

The script was successfully marked executable.

Observed file size: 2195 bytes.

### 7.4 Eurostat source snapshot revision

The lecturer reported that Eurostat revised Iceland's GDP
on 9 December 2026.

Downloading the same API dataset after this revision no
longer reproduced the original raw-data checksum.

This demonstrates that an unchanged API endpoint does not
guarantee an unchanged dataset.

The original downloaded files are frozen research inputs
and must remain unchanged to reproduce the reported results.

The revision was reported by the lecturer and was not
independently investigated during this development stage.

### 7.5 Downloader protection

Modified file:

[scripts/download_eurostat.py](scripts/download_eurostat.py)

The original implementation used:

```python
output_path.write_bytes(response.content)
```

This operation permitted overwriting existing snapshots.

A pre-download protection check was added:

```python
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
```

The file-writing operation was replaced with exclusive
binary creation:

```python
with output_path.open("xb") as file:
    file.write(response.content)
```

The downloader now refuses to proceed when existing
Eurostat snapshots are detected.

Exclusive file creation provides an additional safeguard
against accidental overwriting.

The normal rebuild pipeline excludes the downloader.

### 7.6 Downloader protection verification

Commands executed:

```bash
git --no-pager diff -- scripts/download_eurostat.py
python scripts/download_eurostat.py
shasum -a 256 -c data/raw/SHA256SUMS.txt
```

Actual downloader output:

```text
Download refused: existing Eurostat snapshots are protected.
Existing files: eurostat_health_expenditure_pct_gdp.json, eurostat_health_expenditure_per_capita.json, eurostat_gdp_per_capita.json
Use the committed snapshots to reproduce the analysis.
Acquire updated data in a separate research directory.
```

All five raw-data checksum checks subsequently passed.

No revised Eurostat data were incorporated into the
analytical dataset.

The protection was tested against the existing snapshots.
A new download into an empty directory was not tested.

### 7.7 Complete automated rebuild

Command executed:

```bash
bash rebuild.sh
```

All 12 execution stages completed successfully.

Python dependency verification reported:

```text
No broken requirements found.
```

All six source and reference checksum checks passed.

The nine analytical scripts completed successfully.

All 12 figure designs and 24 figure exports were regenerated.

The supplementary analysis verified 39 original files,
including the primary configuration and analytical outputs.

Automated test result:

```text
71 passed in 15.73s
```

Final pipeline output:

```text
REBUILD COMPLETED SUCCESSFULLY
```

### 7.8 Scientific result verification

The primary statistical results remained unchanged.

| Exposure | Spearman rho | Asymptotic p | Permutation p |
| --- | ---: | ---: | ---: |
| Healthcare expenditure (% GDP) | 0.297431 | 0.168107 | 0.167008 |
| Healthcare expenditure per capita | 0.809289 | 2.92328e-06 | 1.99998e-05 |
| GDP per capita | 0.805336 | 3.55886e-06 | 1.99998e-05 |

Primary sample: 23 countries.

Primary 95% bootstrap confidence interval:

[-0.203218, 0.661373]

The primary result was not statistically significant.

The supplementary 2024 sample contained 22 countries.

All previously established scientific interpretations
remain unchanged.

### 7.9 Post-rebuild integrity verification

Commands executed:

```bash
git status
git diff --stat
git diff --check

shasum -a 256 -c data/raw/SHA256SUMS.txt
shasum -a 256 -c data/reference/SHA256SUMS.txt

cat results/correlation_results.csv
cat results/permutation_results.csv
```

Only two tracked files were modified:

- rebuild.sh
- scripts/download_eurostat.py

Git diff summary:

```text
2 files changed, 109 insertions(+), 1 deletion(-)
```

No whitespace errors were detected.

All six checksum checks passed again.

No tracked datasets, statistical results or figure exports
differed from their committed versions after rebuilding.

### 7.10 Day 7 verification summary

| Verification | Result |
| --- | --- |
| Bash syntax | Passed |
| Executable permission | Configured |
| Dependency compatibility | Passed |
| Downloader protection | Passed |
| Raw and reference checksums | 6/6 passed |
| Analysis scripts | 9/9 successful |
| Pipeline stages | 12/12 successful |
| Automated tests | 71/71 passed |
| Unexpected tracked changes | None |
| Scientific results | Unchanged |
| Whitespace errors | None |

### 7.11 Decisions and limitations

The original analytical methodology and frozen datasets
were deliberately preserved.

The rebuild pipeline requires an existing Python environment
with the dependencies installed.

The downloader protection is intentionally stricter than
the lecturer's documentation-only recommendation.

The reference checksum manifest covers the Norway
investigation JSON but does not currently cover every
reference file.

The successful rebuild was performed in the existing
development environment. A separate fresh-environment
test of rebuild.sh remains necessary.

The full current implementations are maintained in their
respective source files rather than duplicated here.

Day 7 technical implementation and local verification
completed. Changes await integration with the revised
README and subsequent commit.

---

## Day 8 — Documentation Restructuring and Historical Preservation

### 8.1 Objectives

- Address the lecturer's documentation recommendations.
- Provide concise project execution instructions.
- Present the main scientific results and key figures.
- Preserve the complete historical development documentation.
- Document the Eurostat source revision issue.
- Update the remaining submission activities.

### 8.2 Original documentation preservation

The original README was copied using:

```bash
cp README.md DEVELOPMENT_LOG.md
wc -l README.md DEVELOPMENT_LOG.md
shasum -a 256 README.md DEVELOPMENT_LOG.md
cmp README.md DEVELOPMENT_LOG.md
```

Both original files contained 15,576 lines.

Both files initially produced the same SHA-256 checksum:

```text
1f2fe356161964488cf3d5e5e2062eb93c8fb3c77343fa365f7087b8b4efcde2
```

The initial copy was therefore verified as identical.

### 8.3 README restructuring

The original README was replaced with a concise project
overview containing the following sections:

1. How to Run
2. Project Overview
3. Data Sources
4. Methodology
5. Results
6. Interpretation and Limitations
7. Reproducibility and Data Snapshot Policy
8. Repository Structure
9. Remaining Work
10. References and Acknowledgements

The README includes automated and manual execution
instructions, primary statistical results, confidence
intervals, supplementary findings, figure links and
source-data preservation instructions.

The complete historical documentation was relocated to
[DEVELOPMENT_LOG.md](DEVELOPMENT_LOG.md).

### 8.4 Local link verification

A Python verification command extracted Markdown links
from README.md and checked whether each local target
existed in the project directory.

External URLs and internal heading anchors were excluded.

Actual result:

```text
Local links checked: 28
PASS: All local README links exist.
```

External website availability was not tested.

### 8.5 Historical preservation troubleshooting

The first byte-prefix verification failed with:

```text
AssertionError: Original README content differs from development log
```

A diagnostic comparison established:

- Original document: 379066 bytes.
- Edited development log: 389043 bytes.
- Different historical line positions: 140.
- Whitespace-only differences: 0.
- First differing line: 15428.

The new documentation had been inserted before the
original data attribution section rather than appended
after the complete historical document.

The original historical content remained recoverable
from Git commit 5323b43.

A precautionary backup was created outside the repository:

```bash
cp DEVELOPMENT_LOG.md ~/CERN_DEVELOPMENT_LOG_day8_backup.md
```

The original committed README was recovered using:

```bash
git show 5323b43:Pauli_Ahmetzeki/README.md
```

A Python reconstruction procedure extracted the newly
inserted documentation using its heading marker and
the following original section heading.

The development log was reconstructed by combining
the exact original committed bytes with the extracted
new documentation.

Actual reconstruction results:

```text
Original bytes: 379066
New documentation bytes: 9969
Reconstructed bytes: 389043
Exact historical preservation: True
PASS: Development log reconstructed successfully.
```

A separate verification compared the reconstructed
historical prefix directly against the original Git
document.

Both SHA-256 checksums were identical:

```text
1f2fe356161964488cf3d5e5e2062eb93c8fb3c77343fa365f7087b8b4efcde2
```

Actual verification output:

```text
PASS: Every original byte has been preserved.
PASS: Historical documentation is unchanged.
Original lines: 15576
Current lines: 15961
```

The line positions of the original attribution section,
lecturer review and Day 7 documentation were checked.

The new documentation was confirmed to follow the
complete original historical document.

### 8.6 README formatting correction

Git identified four trailing whitespace warnings in
the author information section.

These were caused by Markdown hard-line-break spaces.

The author information was reformatted as a Markdown
list without trailing spaces.

The subsequent git diff --check produced no output.

### 8.7 Documentation restructuring results

| Metric | Result |
| --- | --- |
| Original README lines | 15576 |
| Revised README lines | 401 |
| README line-count reduction | 97.43% |
| Original README bytes preserved | 379066 |
| Historical content preservation | 100% |
| Development log lines before Day 8 entry | 15961 |
| Local README links verified | 28 |
| Missing local links | 0 |
| Tracked whitespace warnings after correction | 0 |

### 8.8 Lecturer recommendations

| Recommendation | Implementation |
| --- | --- |
| Add execution instructions or rebuild script | Both implemented |
| Add main results and figure links | Implemented |
| Relocate historical development log | Implemented and verified |
| Document Eurostat revision | Implemented |
| Prevent accidental snapshot replacement | Implemented and tested |
| Update Remaining Work | Implemented |

### 8.9 Decisions and limitations

The complete historical README was preserved rather
than selectively extracting individual sections.

The new README prioritises usability and scientific
communication.

Historical descriptions of previously pending tasks
remain in the development log as records of the
project's earlier development stages.

The authoritative current task list is maintained
in README.md.

The exact preservation of the historical document
was verified using Git and SHA-256 comparisons.

The existing analytical methodology, source data,
processed datasets and scientific results were not
modified during this documentation stage.

Fresh-environment verification of the completed
rebuild script remains scheduled for Day 9.

Day 8 documentation implementation and preservation
verification completed.

---

## Day 9 — Final Reproducibility and Quality Audit

### 9.1 Objectives

- Extend source integrity verification.
- Test the complete project in a fresh GitHub clone.
- Install dependencies in an isolated Python environment.
- Execute the automated rebuild pipeline.
- Confirm numerical and file-level reproducibility.
- Review final source attribution and data quality.
- Prepare the repository for final submission.

### 9.2 Reference data integrity improvement

The reference checksum manifest was extended to include:

data/reference/country_codes.csv

This file is essential for harmonising ECDC country names
with Eurostat geographical identifiers.

Commands:

```bash
if ! grep -q 'data/reference/country_codes.csv' data/reference/SHA256SUMS.txt; then
    shasum -a 256 data/reference/country_codes.csv >> data/reference/SHA256SUMS.txt
fi

shasum -a 256 -c data/raw/SHA256SUMS.txt
shasum -a 256 -c data/reference/SHA256SUMS.txt
```

The integrity verification system now covers seven files:

| File | Category |
| --- | --- |
| ecdc_chlamydia_2024.pdf | Raw |
| ecdc_chlamydia_table1.csv | Raw |
| eurostat_gdp_per_capita.json | Raw |
| eurostat_health_expenditure_pct_gdp.json | Raw |
| eurostat_health_expenditure_per_capita.json | Raw |
| eurostat_norway_investigation.json | Reference |
| country_codes.csv | Reference |

No underlying source data were modified.

The updated repository was successfully pushed to GitHub.

Commit before fresh-clone verification: 8674041.

### 9.3 Fresh-clone verification procedure

An isolated temporary repository was created to test
whether the project could be reproduced without relying
on the existing development environment.

Commands:

```bash
ORIGINAL_PROJECT="$(pwd)"
PROJECT_PYTHON="$(python -c 'import sys; print(sys._base_executable)')"

VERIFY_DIR="$(mktemp -d "${TMPDIR:-/tmp}/cern-verification.XXXXXX")"

git clone --depth 1 \
https://github.com/paulipalipeh/2026_FF_Student_Projects.git \
"$VERIFY_DIR/repository"

cd "$VERIFY_DIR/repository/Pauli_Ahmetzeki"
```

The GitHub clone completed successfully.

Clone statistics:

- Objects received: 459.
- Transfer size: 11.64 MiB.
- Transfer speed: 17.09 MiB/s.
- Delta resolution: successful.

These statistics describe the entire course repository,
not exclusively the individual student project.

### 9.4 Isolated Python environment

Commands:

```bash
"$PROJECT_PYTHON" -m venv .venv

source .venv/bin/activate

python --version

python -m pip install -r requirements.txt

python -m pip check
```

Python version: 3.14.7.

All 22 pinned packages were successfully installed.

Major analytical dependencies:

| Package | Version |
| --- | --- |
| pandas | 3.1.2 |
| numpy | 2.5.5 |
| matplotlib | 3.11.2 |
| scipy | 1.18.1 |
| requests | 2.34.2 |
| pytest | 9.2.0 |

Dependency verification:

```text
No broken requirements found.
```

The installation used locally cached package wheels.

A new virtual environment was created, but the underlying
Python installation and operating system were unchanged.

A pip update notification was displayed. It was informational
and did not indicate a dependency installation failure.

### 9.5 Automated rebuild execution

Command:

```bash
bash rebuild.sh
```

All twelve stages completed successfully.

| Stage | Operation | Result |
| --- | --- | --- |
| 1 | Python environment verification | Passed |
| 2 | Source checksum verification | Passed |
| 3 | Coverage assessment | Passed |
| 4 | ECDC source validation | Passed |
| 5 | Data cleaning and merging | Passed |
| 6 | Descriptive statistics | Passed |
| 7 | Descriptive visualisations | Passed |
| 8 | Correlation and sensitivity analyses | Passed |
| 9 | Statistical visualisations | Passed |
| 10 | Permutation analysis | Passed |
| 11 | Supplementary year analysis | Passed |
| 12 | Automated tests | Passed |

All seven source and reference checksum checks passed.

No new epidemiological or economic data were downloaded.

### 9.6 Analytical coverage verification

| Year | Eligible countries | Complete cases | Coverage |
| --- | ---: | ---: | ---: |
| 2023 | 30 | 23 | 76.7% |
| 2024 | 30 | 22 | 73.3% |

Matched countries: 22.

Liechtenstein was included only in the primary year
because its supplementary-year GDP observation was missing.

The ECDC source validation reproduced:

| Year | Total reported cases | Available notification rates |
| --- | ---: | ---: |
| 2023 | 230788 | 24 |
| 2024 | 213443 | 24 |

### 9.7 Primary statistical result verification

The fresh-clone rebuild reproduced all six primary
correlation estimates.

| Exposure | Method | n | Coefficient | p-value |
| --- | --- | ---: | ---: | ---: |
| Healthcare expenditure (% GDP) | Spearman | 23 | 0.2974308300 | 0.1681072411 |
| Healthcare expenditure (% GDP) | Pearson | 23 | 0.3532170129 | 0.0982714403 |
| Healthcare expenditure per capita | Spearman | 23 | 0.8092885375 | 2.92328486e-06 |
| Healthcare expenditure per capita | Pearson | 23 | 0.6535206028 | 0.0007206299 |
| GDP per capita | Spearman | 23 | 0.8053359684 | 3.55885774e-06 |
| GDP per capita | Pearson | 23 | 0.4305117507 | 0.0403005624 |

Primary Spearman 95% bootstrap confidence interval:

[-0.2032175565, 0.6613730631]

All 10,000 bootstrap estimates were valid for each
of the six main correlation analyses.

### 9.8 Permutation verification

The fresh-clone rebuild reproduced the permutation
results using 100,000 permutations per association
and random seed 42.

| Exposure | Permutation p-value | Extreme permutations |
| --- | ---: | ---: |
| Healthcare expenditure (% GDP) | 0.16700833 | 16700 |
| Healthcare expenditure per capita | 1.99998e-05 | 1 |
| GDP per capita | 1.99998e-05 | 1 |

All significance classifications agreed with the
corresponding asymptotic Spearman tests.

### 9.9 Supplementary analysis verification

The supplementary year analysis successfully reproduced
all 24 correlation results across four scenarios.

The supplementary analysis also verified the integrity
of 39 original analytical files and the configuration
collectively, with the configuration included in that
39-file count.

Actual output:

```text
Original files verified: 39
All original analytical outputs and configuration remain unchanged.
```

### 9.10 Automated test verification

Actual output:

```text
71 passed in 15.28s
```

All automated tests passed in the newly created
Python environment.

Final pipeline output:

```text
REBUILD COMPLETED SUCCESSFULLY
```

### 9.11 Post-rebuild repository integrity

Commands:

```bash
git status --short -- .
git diff --stat -- .
git diff --check -- .

shasum -a 256 -c data/raw/SHA256SUMS.txt
shasum -a 256 -c data/reference/SHA256SUMS.txt

cat results/correlation_results.csv
```

The Git status and difference commands produced no
output for the student project directory.

No tracked analytical outputs differed from the
committed versions.

All seven source checksum checks passed again.

The regenerated statistical tables and figure files
were therefore reproduced without Git-detected changes
in the tested environment.

### 9.12 Return to the original development repository

Commands:

```bash
deactivate

cd "$ORIGINAL_PROJECT"

source .venv/bin/activate

pwd
git status
```

The original development environment was successfully
reactivated.

Final repository status:

```text
On branch main
Your branch is up to date with 'origin/main'.

nothing to commit, working tree clean
```

### 9.13 Fresh-clone verification summary

| Verification | Result |
| --- | --- |
| Fresh GitHub clone | Successful |
| New virtual environment | Successful |
| Pinned dependencies | 22 installed |
| Dependency compatibility | Passed |
| Source integrity checks | 7/7 |
| Analytical scripts | 9/9 |
| Rebuild stages | 12/12 |
| Automated tests | 71/71 |
| Test execution time | 15.28 seconds |
| Figure designs regenerated | 12 |
| Figure exports regenerated | 24 |
| Unexpected tracked changes | None |
| Primary statistical result | Reproduced |
| Permutation results | Reproduced |
| Supplementary results | Reproduced |

### 9.14 Reproducibility limitations

The fresh-clone verification demonstrates reproducibility
on the tested macOS environment with Python 3.14.7 and
the pinned dependencies.

The test used a new virtual environment but the same
underlying Python installation and operating system.

Package installation used cached distribution files.

Cross-platform byte-level reproducibility was not tested.

The lecturer had previously independently reproduced
the numerical results and passed all 71 tests.

The completed automated rebuild script has now also
been successfully tested in a fresh GitHub clone.

The statistical analysis is considered complete.

Final source attribution and data quality documentation
remain to be reviewed before closing Day 9.


### 9.15 Lecturer Follow-up and Pull Request Verification

The lecturer reiterated the five requested corrections
and clarified that the first three were mandatory for
merging the pull request.

The lecturer confirmed that the scientific analysis
itself was satisfactory and reproducible.

All five requested corrections had subsequently been
implemented during Days 7 and 8.

Local and remote repository synchronisation was checked
using the following commands:

git remote -v
git branch -vv
git fetch origin
git status
git log --oneline -8
git rev-list --left-right --count origin/main...main
git ls-remote origin refs/heads/main

The local and remote divergence count was 0 0.

Relevant commits:

- ab0da04: Lecturer feedback corrections, automated
  rebuild and documentation restructuring.
- 8674041: Extended reference data integrity verification.

The GitHub REST API was queried using Python urllib
and json to verify the existing pull request.

API endpoint:

https://api.github.com/repos/MindaugasSarpis/2026_FF_Student_Projects/pulls/51

Actual verification results:

| Property | Result |
| --- | --- |
| Pull request | 51 |
| State | Open |
| Merged | False |
| Head repository | paulipalipeh/2026_FF_Student_Projects |
| Head branch | main |
| Base repository | MindaugasSarpis/2026_FF_Student_Projects |
| Base branch | main |
| Head commit | 8674041fcbb2dae67d4f9d8b3e0bc6b12c4c5584 |
| Mergeable | True |
| Latest pushed commit matches PR | Yes |

Actual verification output:

PASS: Pull request tracks the latest pushed commit.

All five lecturer recommendations were implemented
and pushed successfully.

No additional pull request, force push or modification
of the statistical analysis was necessary.

Technical mergeability was confirmed. Final academic
approval and merging remain under the lecturer's control.

### 9.16 Source Attribution and Reuse Audit

The existing historical attribution section and the
current README references were inspected using:

```bash
grep -A 85 '^## 12. Data Attribution and Reuse Conditions' DEVELOPMENT_LOG.md
tail -n 100 README.md
```

Both ECDC and Eurostat were appropriately identified
as the original source data providers.

The original source snapshots remain unmodified.

The ECDC Table 1 observations were manually transcribed,
while Eurostat observations were extracted, filtered,
harmonised and merged by the project author.

The official Eurostat copyright and reuse policy was
reviewed:

https://ec.europa.eu/eurostat/help/copyright-notice

Eurostat permits reuse of published statistical data
subject to source acknowledgement and applicable
source-specific restrictions.

Modifications to the original material must be
identified, and responsibility for the resulting
analysis remains with the project author.

The ECDC source publication permits reproduction
provided the source is acknowledged.

Third-party materials remain subject to their
respective copyright and reuse conditions.

### 9.17 Eurostat Observation Status Audit

A read-only Python audit was executed to identify
observation status flags in the original Eurostat
JSON snapshots.

The audit reconstructed multidimensional observation
coordinates using the JSON-stat dimension ordering.

The geographical identifiers and observation years
were matched against the complete-case analytical
datasets for 2023 and 2024.

Relevant Python libraries:

- json
- pathlib
- collections.Counter
- itertools.product
- pandas

Official observation status definitions:

https://ec.europa.eu/eurostat/data/database

- p: provisional
- e: estimated

The original snapshots contained the following
observation and status counts:

| Dataset | Available values | Status entries | Status frequencies |
| --- | ---: | ---: | --- |
| GDP per capita | 87 | 18 | e: 4; p: 14 |
| Healthcare expenditure (% GDP) | 74 | 5 | p: 5 |
| Healthcare expenditure per capita | 75 | 6 | p: 6 |

These raw counts include geographical entities
outside the complete-case analytical samples.

### 9.18 Flagged Observations in Analytical Samples

GDP per capita:

| Country | Geo | Year | Value | Flag |
| --- | --- | ---: | ---: | --- |
| Cyprus | CY | 2024 | 37240 | p |
| Greece | EL | 2023 | 21670 | p |
| Greece | EL | 2024 | 22920 | p |
| Spain | ES | 2024 | 32710 | p |
| Iceland | IS | 2023 | 77170 | p |
| Iceland | IS | 2024 | 79290 | p |
| Liechtenstein | LI | 2023 | 185840 | p |
| Luxembourg | LU | 2024 | 128710 | p |

Healthcare expenditure as percentage of GDP:

| Country | Geo | Year | Value | Flag |
| --- | --- | ---: | ---: | --- |
| Finland | FI | 2023 | 10.49 | p |
| Finland | FI | 2024 | 10.64 | p |
| Malta | MT | 2023 | 8.68 | p |
| Malta | MT | 2024 | 8.67 | p |

Healthcare expenditure per capita:

| Country | Geo | Year | Value | Flag |
| --- | --- | ---: | ---: | --- |
| Finland | FI | 2023 | 5130.83 | p |
| Finland | FI | 2024 | 5224.33 | p |
| Malta | MT | 2023 | 3286.28 | p |
| Malta | MT | 2024 | 3527.09 | p |

### 9.19 Data Quality Audit Summary

| Indicator | 2023 provisional | 2024 provisional | Total |
| --- | ---: | ---: | ---: |
| Healthcare expenditure (% GDP) | 2 | 2 | 4 |
| Healthcare expenditure per capita | 2 | 2 | 4 |
| GDP per capita | 3 | 5 | 8 |
| Total | 7 | 9 | 16 |

The two complete-case datasets contain 45 country-year
observations collectively.

Each country-year contributes three economic indicator
observations, producing 135 economic values.

Of these:

- 16 of 135 economic observations were provisional.
- Overall provisional proportion: 11.85%.
- Primary-year provisional proportion: 7/69 (10.14%).
- Supplementary-year provisional proportion: 9/66 (13.64%).
- Eight distinct countries had provisional observations.
- No observations flagged as estimated were included.

These counts describe the two full analytical samples.
Repeated use of observations in sensitivity analyses
and matched-year analyses is not counted again.

### 9.20 Source Snapshot Metadata

The GDP per capita snapshot contained the following
dataset update timestamp:

2026-12-02T23:00:00+0100

Both healthcare expenditure snapshots contained the
following dataset update timestamp:

2026-11-04T23:00:00+0100

These are provider-reported update timestamps embedded
in the original JSON responses, not download dates.

The original snapshots remain the authoritative
inputs for reproducing this project.

### 9.21 Data Quality Decisions and Limitations

Provisional observations were retained because they
represent officially published numerical values.

Provisional status does not establish that a value
is erroneous.

Excluding these observations would further reduce
the available analytical samples.

The statistical pipeline was not modified.

No new statistical analyses were performed.

The possible effect of future revisions on the
correlation estimates was not quantified.

The existing analytical datasets do not retain
observation-level Eurostat status flags as columns.

The original flags remain available in the frozen
JSON snapshots, and the included provisional
observations are documented in this development log.

The audit was descriptive and did not establish
the overall accuracy of unflagged observations.

Actual audit completion output:

AUDIT COMPLETED
No source files or analytical outputs modified.

### 9.22 Historical Documentation Integrity

The original committed README from commit 5323b43
was compared with the historical prefix of the
current DEVELOPMENT_LOG.md.

Actual results before the final audit entry:

- Original historical bytes: 379066.
- Current development log bytes: 405554.
- Current development log lines: 16591.
- Current README lines: 424.

Original historical SHA-256:

1f2fe356161964488cf3d5e5e2062eb93c8fb3c77343fa365f7087b8b4efcde2

Actual verification output:

PASS: All original historical documentation preserved.

### 9.23 Formatting Audit

The documentation difference check identified one
additional blank line at the end of DEVELOPMENT_LOG.md.

This was a cosmetic formatting warning and did not
affect the historical content or scientific results.

The final documentation verification includes removal
of unnecessary trailing blank lines while preserving
the exact original historical prefix.

### 9.24 Day 9 Completion Summary

| Task | Result |
| --- | --- |
| Extended reference checksum coverage | Completed |
| Fresh GitHub clone | Passed |
| New Python virtual environment | Passed |
| Dependency verification | Passed |
| Source integrity checks | 7/7 passed |
| Automated rebuild stages | 12/12 passed |
| Analytical scripts | 9/9 successful |
| Automated tests | 71/71 passed |
| Numerical reproducibility | Verified |
| Tracked output reproducibility | Verified |
| Historical documentation preservation | Verified |
| GitHub fork synchronisation | Verified |
| Pull request synchronisation | Verified |
| Technical mergeability | Verified |
| Source attribution audit | Completed |
| Eurostat quality flag audit | Completed |

The technical and scientific development phase is
complete, subject to final documentation verification
and commit.

Remaining activities concern scientific communication
and final submission.

No additional statistical analyses are planned.

Final academic approval and merging remain under
the lecturer's control.

---

## Day 10 — Scientific Report Preparation

### 10.1 Technical Development Completion

Day 9 was successfully completed and committed.

Final Day 9 commit:

366480d

Commit message:

Day 9: Complete reproducibility, data quality and source attribution audit

The commit was successfully pushed to origin/main.

Final repository verification:

- Local and remote divergence: 0 0.
- Working tree: clean.
- README: 463 lines.
- Development log: 16848 lines.
- Source integrity checks: 7/7 passed.
- Original historical documentation preserved.
- No Git whitespace warnings.

### 10.2 Scientific Report Objectives

The project now enters the scientific communication phase.

The report will summarise:

- Research background and objective.
- Official epidemiological and economic data sources.
- Analytical sample and statistical methodology.
- Primary and secondary statistical results.
- Supplementary year findings.
- Scientific interpretation and limitations.
- Reproducibility verification.
- Source references.

The proposed report format is a one-page A4 scientific
summary in PDF format.

The original analytical methodology and results will
remain unchanged.

The final figure selection and document formatting
remain subject to inspection.

### 10.3 Scientific Report Design

The one-page report requirement was identified in the
original course assignment instructions.

The report was prepared in both PDF and editable
Microsoft Word formats.

Formatting decisions:

- A4 paper size.
- Single-page academic report.
- Times New Roman specified in the Word document.
- 17-point bold title.
- 10-point body text.
- Compact single-column layout.
- Academic English.
- Original scientific figure.
- Source references and repository address.

The PDF rendering environment substituted Liberation
Serif for Times New Roman. The editable Word document
retains the requested Times New Roman font setting.

### 10.4 Figure Selection

The following existing scientific figures were
considered:

- results/figures/06_primary_scatterplot.png
- results/figures/08_correlation_forest_plot.png

The correlation forest plot was selected because it
summarises all six primary-year correlation estimates
and their 95% bootstrap confidence intervals.

The original figure and statistical estimates were
not modified.

### 10.5 Scientific Report Content

The report includes:

- Research background and objective.
- Data sources and analytical methodology.
- Primary and secondary correlation results.
- Supplementary 2024 findings.
- Scientific interpretation.
- Methodological limitations.
- Reproducibility verification.
- Source attribution.

The report distinguishes reported chlamydia
notification rates from true infection incidence.

Causal interpretations were avoided.

### 10.6 Document Generation and Verification

The documents were prepared with assistance from
ChatGPT using python-docx and PDF conversion.

The rendered PDF was verified to contain exactly
one page.

The document layout was visually inspected.

Generated deliverables:

- report.pdf
- report.docx

No analytical scripts, raw datasets, statistical
results or original scientific figures were modified.

The README was updated to link to the report.

### 10.7 Day 10 Completion

Scientific report preparation is complete, subject
to final author inspection and repository submission.

Remaining activities:

- Day 11: Presentation preparation.
- Day 12: Short demonstration video.
- Day 13: Final submission.

---

## Day 11 — Scientific Presentation

### 11.1 Presentation Objectives

The presentation was prepared to communicate both
the scientific findings and the computational
methodology developed throughout the project.

No specific presentation duration was specified
by the lecturer.

An approximately 8–10 minute presentation was
selected as a practical academic format.

### 11.2 Presentation Design

Formatting decisions:

- Twelve presentation slides.
- 16:9 widescreen format.
- Times New Roman typography.
- White backgrounds.
- Restrained blue and orange scientific accents.
- Original project figures.
- Embedded speaker notes.

### 11.3 Presentation Structure

1. Introduction.
2. Public health motivation.
3. Research question and exposures.
4. Official sources and sample coverage.
5. Python workflow and data preparation.
6. Descriptive findings.
7. Statistical methodology.
8. Primary research result.
9. Secondary research results.
10. Sensitivity and supplementary analyses.
11. Reproducibility and technical verification.
12. Conclusion and limitations.

### 11.4 Scientific Figure Selection

The presentation incorporates existing project
figures representing country notification rates,
the primary exposure scatterplot and the
correlation estimates with confidence intervals.

The original analytical results were not modified.

### 11.5 Presentation Generation

The presentation was generated with assistance
from ChatGPT using python-pptx.

The PowerPoint file was exported to PDF using
LibreOffice.

The PDF page count was verified as twelve.

Generated deliverables:

- presentation.pptx
- presentation.pdf
- presentation_speaker_notes.md

The speaking transcript includes preparation
for potential scientific and technical questions.

### 11.6 Scientific Interpretation

The presentation distinguishes reported
notification rates from true infection incidence.

The primary association is presented as
statistically non-significant rather than
evidence that no association exists.

Secondary associations are exploratory and
cannot establish independent or causal effects.

The original statistical methodology, raw
datasets and analytical outputs remain unchanged.

### 11.7 Remaining Activities

- Day 12: Short demonstration video.
- Day 13: Final submission.

---

## Day 12 — Project Demonstration Video

### 12.1 Objectives

Prepare a short demonstration video showing the
project's computational workflow, reproducibility
verification and principal scientific findings.

The target video duration was 10–30 seconds.

### 12.2 Binary File Configuration

During the Day 11 commit, Git incorrectly treated
presentation.pdf as a text file and reported
trailing whitespace warnings.

A project-specific .gitattributes file was
created to classify binary document and media
formats correctly.

Verification command:

    git check-attr diff text merge -- presentation.pdf

All three attributes were reported as unset,
confirming binary classification.

No existing PDF or presentation content was
modified to resolve the warnings.

### 12.3 Final Analytical Rebuild

The complete analytical pipeline was executed
twice using:

    bash rebuild.sh

Both executions completed successfully.

Verification results:

- Python version: 3.14.7.
- Dependency integrity check passed.
- Seven source and reference checksums passed.
- All twelve rebuild stages completed.
- All 71 automated tests passed.
- Test execution times: 18.51 and 15.60 seconds.
- Supplementary analysis protected 39 original
  analytical and configuration files.
- No changes to tracked analytical outputs
  were reported by Git.

### 12.4 Scientific Result Verification

The original analytical findings were reproduced.

Primary 2023 analysis:

- Complete-case countries: 23.
- Spearman correlation: 0.2974.
- Asymptotic p-value: 0.168107.
- Permutation p-value: 0.16700833.
- 95% bootstrap CI: -0.2032 to 0.6614.

Secondary Spearman correlations:

- Healthcare expenditure per capita: 0.8093.
- GDP per capita: 0.8053.

Supplementary 2024 analysis:

- Complete-case countries: 22.
- Primary Spearman correlation: 0.4153.
- Asymptotic p-value: 0.05462667.

No scientific methodology or analytical
interpretation was changed.

### 12.5 Video Preparation

A project demonstration recording was prepared
on macOS.

The initial recording exceeded the target duration
and required subsequent editing.

Video development:

| Version | Duration (seconds) | Displayed size |
|---|---:|---:|
| Original | 38.3383 | 19 MB |
| Intermediate | 33.4334 | 22 MB |
| Final | 29.4771 | 21 MB |

The final recording satisfies the required
10–30-second duration.

Only the final recording is intended for inclusion
in the submitted repository.

### 12.6 Troubleshooting

During video preparation, filename inconsistencies
caused file-not-found errors.

The shortened recording was renamed using:

    mv project_demo_shortened.mp4 project_demo_final.mp4

An unwanted .DS_Store file appeared in the parent
repository directory.

A local Git exclusion was configured using:

    printf '\n.DS_Store\n' >> "$(git rev-parse --git-path info/exclude)"

This resolved the issue without modifying shared
repository configuration.

The ffprobe command was unavailable on the local
system. No additional software installation was
required because macOS metadata provided the
video duration.

### 12.7 Final Video Verification

Final filename:

    project_demo_final.mp4

Verification commands:

    ls -lh project_demo_final.mp4
    mdls -name kMDItemDurationSeconds project_demo_final.mp4
    shasum -a 256 project_demo_final.mp4

Final duration:

    29.47706666666667 seconds

Displayed file size:

    21 MB

SHA-256 checksum:

    3ea867150cfd9bc1d628c362a898e5d7980e01734cb703e607f7b1b0b5b4e680

The final video was opened for playback inspection.

### 12.8 Documentation and Repository Verification

The README was updated to include a link to the
project demonstration video.

The Git working tree was inspected using:

    git status --short
    git diff --check

No whitespace warnings were reported.

The only reported pending changes before this
development log entry were:

- README.md
- .gitattributes
- project_demo_final.mp4

### 12.9 Completion

The project demonstration video was prepared
and its duration and checksum were verified.

The original scientific analysis, source datasets,
statistical methodology and analytical outputs
remain unchanged according to the repository checks.

Remaining development activity:

- Day 13: Final repository audit and submission.

---

### 12.10 Pre-Commit Development Log Audit

The complete development log was inspected with
assistance from ChatGPT before the Day 12 commit.

The audit included programmatic inspection of
the uploaded Markdown file, historical checksum
verification, structural inspection and comparison
of the documented principal scientific results
with previously established analytical results.

File characteristics before this audit entry:

- Total lines: 17263.
- File size: 423036 bytes.
- Encoding: valid UTF-8.
- Trailing whitespace lines: 0.
- Unclosed Markdown code fences: 0.
- All twelve main development days present.
- Final newline present.
- No obvious unfinished TODO placeholders.
- No obvious GitHub access tokens or private
  keys detected by pattern-based inspection.

Historical preservation verification:

- Original historical content: 379066 bytes.
- Calculated SHA-256 of historical prefix:

    1f2fe356161964488cf3d5e5e2062eb93c8fb3c77343fa365f7087b8b4efcde2

The calculated checksum matches the previously
recorded checksum of the original historical README.

The original historical documentation remains
unchanged.

SHA-256 of the complete development log before
this audit entry:

    e35d968bf5a7d8475638781b70c47187d0daf8fb2fcc40671814c991e2843b5d

The principal scientific results documented in
Day 12 were consistent with the previously
established analytical results.

Historical project status statements and minor
differences in heading hierarchy were deliberately
preserved to maintain the integrity of the
development history.

No historical entries were rewritten or removed.

The current README remains the authoritative
summary of project status and execution instructions.

Audit limitations:

- This was a documentation audit, not a new
  execution of the analytical pipeline.
- The actual demonstration video content and
  playback quality were not independently inspected.
- External references were not individually
  revalidated during this audit.
- Pattern-based credential inspection does not
  guarantee the absence of all sensitive information.
- Final Git staging, commit and remote
  synchronisation remain to be verified.

Audit conclusion:

No blocking documentation defects were identified.

The development log is ready for the Day 12
commit, subject to final local Git verification.

---
# Day 13 — Final Repository Audit and Submission Preparation

## 13.1 — Objectives

The objective of Day 13 was to perform the final comprehensive verification of the completed semester project before academic submission.

The scientific analysis, computational pipeline, documentation, scientific report, presentation and demonstration video had already been developed during the preceding stages.

The final audit focused on:

- Local and remote repository synchronisation.
- Repository scope verification.
- Submission deliverable completeness.
- README link integrity.
- Source and reference data integrity.
- Historical documentation preservation.
- Independent fresh-clone reproducibility.
- Scientific result consistency.
- Submission artifact integrity.
- Pull request status.
- Final documentation and submission preparation.

No additional scientific analyses or methodological changes were introduced.

## 13.2 — Repository Synchronisation

The original project directory was verified using:

```bash
pwd
git status
git fetch origin
git fetch upstream
git rev-list --left-right --count HEAD...origin/main
git log --oneline -10
git remote -v
```

The working directory was:

```text
/Users/pauliahmetzeki/2026_FF_Student_Projects/Pauli_Ahmetzeki
```

The latest committed project version at the beginning of the final audit was:

```text
e1e37d3b760f25f2ed5ffdfe93369ca581e6c40d
```

Commit description:

```text
Day 12: Complete project demonstration video and binary file configuration
```

The local branch was `main`, and the working tree was clean.

Local and remote divergence:

```text
0    0
```

This confirmed that the local repository and the GitHub fork were fully synchronised.

The configured remote repositories were:

- Origin: `https://github.com/paulipalipeh/2026_FF_Student_Projects.git`
- Upstream: `https://github.com/MindaugasSarpis/2026_FF_Student_Projects.git`

## 13.3 — Upstream Divergence and Repository Scope

The following commands were executed:

```bash
git rev-list --left-right --count upstream/main...HEAD
git diff --stat upstream/main...HEAD
git diff --name-only upstream/main...HEAD
```

The upstream divergence was:

```text
146    19
```

The upstream repository contained 146 commits not present in the local branch, while the local branch contained 19 commits not present in upstream.

The initial terminal output was truncated by the Git pager. Therefore, a Python-based repository scope audit was performed.

```python
import subprocess

output = subprocess.check_output(
    ["git", "diff", "--name-only", "-z", "upstream/main...HEAD"]
)

files = [
    path.decode("utf-8")
    for path in output.split(b"\0")
    if path
]

outside = [
    path for path in files
    if not path.startswith("Pauli_Ahmetzeki/")
]

print("Total changed files:", len(files))
print("Files inside project directory:", len(files) - len(outside))
print("Files outside project directory:", len(outside))

assert not outside
```

Results:

| Indicator | Result |
|---|---:|
| Total changed files | 92 |
| Files inside project directory | 92 |
| Files outside project directory | 0 |

All changes were confined to the designated student project directory.

No upstream merge, rebase or force-push was performed. Upstream divergence alone was not considered evidence of a merge conflict.

## 13.4 — Final Deliverable Inventory

A Python-based file existence and non-empty file audit was performed using `pathlib.Path`.

The following core deliverables were verified:

| File | Size (bytes) |
|---|---:|
| README.md | 15,381 |
| DEVELOPMENT_LOG.md | 425,372 |
| config.json | 1,144 |
| requirements.txt | 365 |
| environment.yml | 131 |
| rebuild.sh | 2,195 |
| .gitignore | 100 |
| .gitattributes | 156 |
| report.pdf | 384,902 |
| report.docx | 825,615 |
| presentation.pptx | 4,339,620 |
| presentation.pdf | 4,940,424 |
| presentation_speaker_notes.md | 6,257 |
| project_demo_final.mp4 | 22,459,133 |
| data/raw/SHA256SUMS.txt | 539 |
| data/reference/SHA256SUMS.txt | 215 |

All 16 expected core deliverables existed and were non-empty.

The recorded sizes represent the files before the final Day 13 documentation modifications.

## 13.5 — README Link Verification

A Python-based Markdown link audit was performed using:

- `pathlib`
- `re`
- `urllib.parse`

The audit extracted inline Markdown links, distinguished local paths from external URLs and checked local target existence.

Results:

| Indicator | Result |
|---|---:|
| Local link occurrences checked | 36 |
| External links excluded | 8 |
| Internal anchors excluded | 0 |
| Missing local targets | 0 |

All checked local links resolved successfully.

The verified targets included the processed datasets, analytical results, scientific figures, checksum manifests, development log, scientific report, presentation and demonstration video.

External URL availability was outside the scope of this local file-existence audit.

## 13.6 — Source and Reference Data Integrity

The following commands were executed:

```bash
shasum -a 256 -c data/raw/SHA256SUMS.txt
shasum -a 256 -c data/reference/SHA256SUMS.txt
```

All seven checksum verifications passed:

- ecdc_chlamydia_2024.pdf
- ecdc_chlamydia_table1.csv
- eurostat_gdp_per_capita.json
- eurostat_health_expenditure_pct_gdp.json
- eurostat_health_expenditure_per_capita.json
- eurostat_norway_investigation.json
- country_codes.csv

The demonstration video was independently verified using:

```bash
shasum -a 256 project_demo_final.mp4
```

SHA-256:

```text
3ea867150cfd9bc1d628c362a898e5d7980e01734cb703e607f7b1b0b5b4e680
```

The checksum matched the previously recorded Day 12 value.

No modifications to the frozen source snapshots or final demonstration video were detected.

## 13.7 — Historical Documentation Preservation

The original historical README was retrieved directly from Git commit `5323b43`.

```python
from pathlib import Path
import subprocess
import hashlib

original = subprocess.check_output([
    "git", "show",
    "5323b43:Pauli_Ahmetzeki/README.md"
])

current = Path("DEVELOPMENT_LOG.md").read_bytes()

assert current.startswith(original)

print(hashlib.sha256(original).hexdigest())
print(hashlib.sha256(current[:len(original)]).hexdigest())
```

Results:

| Indicator | Result |
|---|---:|
| Original historical content | 379,066 bytes |
| Development log before Day 13 additions | 425,372 bytes |
| Development log lines | 17,341 |
| Additional documentation | 46,306 bytes |

Original historical SHA-256:

```text
1f2fe356161964488cf3d5e5e2062eb93c8fb3c77343fa365f7087b8b4efcde2
```

The SHA-256 checksum of the corresponding historical prefix in DEVELOPMENT_LOG.md was identical.

Every original historical byte was preserved.

The subsequent `git diff --check` and `git status --short` commands produced no output.

## 13.8 — Final Fresh-Clone Reproducibility Verification

A separate temporary verification directory was created to test the published GitHub repository independently of the original working directory.

```bash
ORIGINAL_PROJECT="$(pwd)"

PROJECT_PYTHON="$(python -c 'import sys; print(sys._base_executable)')"

VERIFY_DIR="$(mktemp -d "${TMPDIR:-/tmp}/cern-final-verification.XXXXXX")"

git clone --depth 1 \
https://github.com/paulipalipeh/2026_FF_Student_Projects.git \
"$VERIFY_DIR/repository"

cd "$VERIFY_DIR/repository/Pauli_Ahmetzeki"
```

The fresh clone successfully retrieved commit `e1e37d3`.

Clone statistics:

- Git objects received: 466.
- Transfer size: 42.83 MiB.
- Initial working tree: clean.

A new Python virtual environment was created:

```bash
deactivate

"$PROJECT_PYTHON" -m venv .venv

source .venv/bin/activate

python --version

python -m pip install -r requirements.txt

python -m pip check
```

Python version:

```text
Python 3.14.7
```

All 22 pinned dependency packages were installed successfully using cached package distributions.

Dependency verification:

```text
No broken requirements found.
```

The pip upgrade notification was informational. No unnecessary dependency or pip upgrades were introduced.

## 13.9 — Automated Rebuild Execution

The complete analytical pipeline was executed using:

```bash
bash rebuild.sh
```

All 12 stages completed successfully.

| Stage | Operation | Result |
|---|---|---|
| 1 | Environment verification | Passed |
| 2 | Source checksum verification | Passed |
| 3 | Data coverage assessment | Passed |
| 4 | ECDC source validation | Passed |
| 5 | Data cleaning and merging | Passed |
| 6 | Descriptive statistics | Passed |
| 7 | Descriptive visualisations | Passed |
| 8 | Correlation and sensitivity analyses | Passed |
| 9 | Statistical visualisations | Passed |
| 10 | Permutation analysis | Passed |
| 11 | Supplementary year analysis | Passed |
| 12 | Automated testing | Passed |

Final automated testing output:

```text
71 passed in 15.92s
```

Final rebuild output:

```text
REBUILD COMPLETED SUCCESSFULLY
```

The supplementary analytical year workflow additionally verified 39 original analytical and configuration files.

All protected original files remained unchanged.

The rebuild regenerated the analytical datasets, statistical results and 12 scientific figure designs in PNG and PDF formats.

## 13.10 — Post-Rebuild Integrity Verification

The following commands were executed in the fresh clone:

```bash
git status --short
git diff --check
git --no-pager diff --stat
git --no-pager diff --name-only
```

All four commands produced no output.

No changes to tracked repository files were detected after the complete automated rebuild.

The seven source and reference checksum checks were repeated and passed.

The demonstration video SHA-256 checksum also remained unchanged.

The original working directory was restored using:

```bash
deactivate
cd "$ORIGINAL_PROJECT"
source .venv/bin/activate
pwd
git status
git --no-pager log -1 --oneline
```

The original repository remained clean and synchronised with origin/main.

## 13.11 — Final Scientific Results Verification

The reproduced statistical outputs were inspected using:

```bash
cat results/correlation_results.csv
cat results/permutation_results.csv
cat results/supplementary_year_results.csv
```

### Primary analytical year: 2023

The primary complete-case sample contained 23 of the 30 EU/EEA countries.

Complete-case coverage: 76.7%.

| Exposure | Method | Coefficient | p-value |
|---|---|---:|---:|
| Healthcare expenditure (% GDP) | Spearman | 0.297431 | 0.168107 |
| Healthcare expenditure (% GDP) | Pearson | 0.353217 | 0.098271 |
| Healthcare expenditure per capita | Spearman | 0.809289 | 0.000002923 |
| Healthcare expenditure per capita | Pearson | 0.653521 | 0.000720630 |
| GDP per capita | Spearman | 0.805336 | 0.000003559 |
| GDP per capita | Pearson | 0.430512 | 0.040301 |

The primary Spearman 95% bootstrap confidence interval was:

```text
[-0.2032175565, 0.6613730631]
```

All six principal correlation results agreed with the previously established analytical results.

### Permutation verification

The permutation analysis used 100,000 permutations per association and random seed 42.

| Exposure | Permutation p-value |
|---|---:|
| Healthcare expenditure (% GDP) | 0.16700833 |
| Healthcare expenditure per capita | 0.0000199998 |
| GDP per capita | 0.0000199998 |

All three permutation-based significance classifications agreed with the corresponding conventional Spearman tests.

### Supplementary analytical year: 2024

The supplementary complete-case sample contained 22 countries.

Complete-case coverage: 73.3%.

| Exposure | Spearman coefficient | p-value |
|---|---:|---:|
| Healthcare expenditure (% GDP) | 0.415254 | 0.054627 |
| Healthcare expenditure per capita | 0.799209 | 0.000008147 |
| GDP per capita | 0.767015 | 0.000031185 |

All 24 full-sample and matched-sample correlation estimates were regenerated.

No changes to the established scientific interpretation were required.

## 13.12 — Final Scientific Interpretation

The primary analysis did not establish a statistically significant association between healthcare expenditure as a percentage of GDP and reported chlamydia notification rates.

The supplementary 2024 primary association also remained statistically non-significant at the prespecified 0.05 threshold.

Stronger positive correlations were observed for healthcare expenditure per capita and GDP per capita.

These secondary associations remained exploratory and should not be interpreted as independent causal effects.

Differences in diagnostic access, testing practices, surveillance systems, reporting completeness and underlying economic conditions may contribute to the observed associations.

The analysis remains subject to:

- Small country-level sample sizes.
- Incomplete geographical coverage.
- Ecological inference limitations.
- Unmeasured confounding.
- Potential dependence between countries.
- Collinearity between economic indicators.
- Provisional economic observations.
- Unadjusted exploratory multiple comparisons.
- Sensitivity to country composition.

Reported notification rates must not be interpreted directly as true infection incidence or prevalence.

## 13.13 — Final Submission Artifact Verification

The final report, presentation and demonstration video were examined using macOS file identification and metadata commands.

```bash
file report.pdf report.docx presentation.pdf presentation.pptx project_demo_final.mp4

mdls -name kMDItemNumberOfPages report.pdf

mdls -name kMDItemNumberOfPages presentation.pdf

mdls -name kMDItemDurationSeconds project_demo_final.mp4
```

Results:

| Artifact | Verified property |
|---|---|
| report.pdf | PDF 1.4; one page |
| report.docx | Microsoft Word document |
| presentation.pdf | PDF 1.4; 13 pages |
| presentation.pptx | Microsoft OOXML; 13 slides |
| project_demo_final.mp4 | MP4; 29.47706666666667 seconds |

The report satisfied the one-page requirement.

The demonstration video satisfied the 10–30 second duration requirement.

The document archives were verified using Python's standard-library `zipfile` module.

Both the Word and PowerPoint archive integrity checks passed.

PDF header and end-of-file marker checks also passed.

The following files were confirmed to be tracked by Git:

- README.md
- DEVELOPMENT_LOG.md
- rebuild.sh
- report.pdf
- report.docx
- presentation.pdf
- presentation.pptx
- presentation_speaker_notes.md
- project_demo_final.mp4

All nine core artifact tracking checks passed.

## 13.14 — Troubleshooting: Presentation Slide Count

The initial artifact verification script incorrectly assumed that the presentation contained 12 slides.

The following assertion failed:

```python
assert len(slides) == 12
```

The actual PowerPoint presentation contained 13 slides, and the corresponding PDF contained 13 pages.

The discrepancy originated from an incorrect expected slide count supplied during verification rather than a detected presentation defect.

The verification approach was corrected to compare the actual PowerPoint slide count with the PDF page count:

```python
assert slide_count > 0
assert presentation_pages == slide_count
```

The corrected verification completed successfully.

No presentation files were modified to accommodate the incorrect initial expectation.

The report and presentation PDFs, PowerPoint file and demonstration video were opened using macOS:

```bash
open report.pdf
open presentation.pptx
open presentation.pdf
open project_demo_final.mp4
```

Opening the files and passing structural checks do not independently establish complete visual quality or video playback quality.

## 13.15 — Final README Update

Section 9 of README.md was updated to reflect the completed computational development and successful final reproducibility verification.

The updated section documented:

- Successful completion of all 12 rebuild stages.
- All 71 automated tests passing.
- All seven source checksum checks passing.
- All 36 checked local links resolving.
- All 16 expected core deliverables being present.
- No detected changes to tracked analytical outputs.
- Reproduction of the principal scientific results.
- Byte-for-byte preservation of historical documentation.
- Repository changes being confined to the designated student directory.
- Platform-specific reproducibility limitations.

Remaining academic activities were distinguished from completed technical development.

The README modification was inspected using:

```bash
git --no-pager diff -- README.md
git diff --check
git status --short
```

Only the intended Remaining Work section was modified.

No whitespace errors were detected.

## 13.16 — Pull Request Verification

The existing pull request was inspected through the GitHub REST API.

API endpoint:

```text
https://api.github.com/repos/MindaugasSarpis/2026_FF_Student_Projects/pulls/51
```

Verified results before the final documentation commit:

| Indicator | Result |
|---|---|
| Pull request number | 51 |
| State | Open |
| Draft | False |
| Merged | False |
| Head repository | paulipalipeh/2026_FF_Student_Projects |
| Head branch | main |
| Base repository | MindaugasSarpis/2026_FF_Student_Projects |
| Base branch | main |
| Changed files | 92 |
| Commits | 19 |
| Head SHA | e1e37d3b760f25f2ed5ffdfe93369ca581e6c40d |
| Local SHA | e1e37d3b760f25f2ed5ffdfe93369ca581e6c40d |
| Mergeability | Unknown |

The pull request head SHA matched the local repository HEAD exactly.

Repeated API requests returned an unknown mergeability status.

This was not interpreted as evidence of a merge conflict.

The accessible public webpage snapshot was outdated and could not independently establish current mergeability.

The existing pull request was retained. No replacement pull request, force-push, rebase or upstream merge was performed.

Pull request:

https://github.com/MindaugasSarpis/2026_FF_Student_Projects/pull/51

Final approval and merging remain the responsibility of the lecturer.

## 13.17 — Final Reproducibility and Audit Limitations

The final fresh-clone verification demonstrated successful reconstruction of the analytical project from the published repository using a newly created virtual environment.

However:

- Verification was performed on the same macOS computer.
- The same Python version was used.
- Dependency installation used cached package distributions.
- Cross-platform byte-for-byte reproducibility was not established.
- The Conda environment specification was not independently tested during this final audit.
- External README URLs were not comprehensively revalidated.
- Basic document integrity checks do not guarantee complete visual correctness.
- Pull request mergeability remained unconfirmed during the recorded API checks.
- Academic acceptance and grading remained outstanding.

These limitations were retained explicitly to avoid overstating the scope of the final verification.

## 13.18 — Final Development Status

The scientific analysis and computational development have been completed.

The final analytical pipeline

---

# Day 14 — Final Lecturer Feedback and External Demonstration Video Hosting

## 14.1. Objectives

The scientific analysis, computational workflow, reproducibility verification, documentation, report, presentation and demonstration video were completed during Days 1–13.

Following the final submission, the lecturer performed another independent reproducibility assessment and confirmed that all five previously requested corrections had been successfully implemented.

One additional repository-management requirement was identified: the demonstration video should be hosted externally rather than committed directly to the Git repository.

The objectives of Day 14 were therefore:

- Document the lecturer's independent verification.
- Preserve the original demonstration video.
- Upload the video to an external hosting service.
- Remove the video from Git tracking.
- Replace the local README video link with an external link.
- Prevent accidental recommitting of the video.
- Verify that the modifications do not affect computational reproducibility.
- Preserve all previous scientific results and development history.
- Prepare the existing pull request for final merging.

No additional scientific analysis or methodological changes were planned.

## 14.2. Lecturer's Independent Reproducibility Assessment

The lecturer provided the following feedback on pull request #51:

> Thanks, all five points are done, and the project works: on a fresh copy `pip install -r requirements.txt` and `bash rebuild.sh` finish in 37 s, all 7 checksums and all 71 tests pass, and the only output that changes is `results/permutation_results.csv`, in the last float digits of `null_mean`. The README now has "How to Run" and "Results" at the top, and `download_eurostat.py` refuses to overwrite the snapshots.
>
> I am not merging yet because of one new problem: the last commits added `project_demo_final.mp4` (22.5 MB). Videos should be linked, not committed.
>
> Before merging:
>
> 1. Delete `project_demo_final.mp4` from the PR, upload it to YouTube or Google Drive, and point the link in the "Project Demonstration Video" section there.
>
> That is all that is left; then I will merge.

### 14.2.1. Independent verification results

| Verification criterion | Lecturer's reported result |
|---|---|
| Fresh-copy dependency installation | Successful |
| Automated rebuild | Successful |
| Reported execution duration | 37 seconds |
| Source and reference checksums | 7/7 passed |
| Automated tests | 71/71 passed |
| Previous requested corrections | 5/5 completed |
| README structure | Accepted |
| Raw snapshot overwrite protection | Accepted |
| Remaining requirement | External video hosting |

This independent assessment provides additional evidence that the project can be executed outside the original development environment.

### 14.2.2. Minor floating-point differences

The lecturer reported that the only regenerated output exhibiting differences was:

`results/permutation_results.csv`

The differences were restricted to the final floating-point digits of the `null_mean` field.

Floating-point numbers represent real-valued quantities using finite binary precision. Differences in numerical environments, arithmetic implementation or operation ordering can produce minor differences in the least significant digits.

The exact cause of the lecturer's observed difference was not independently investigated.

The reported difference does not indicate a demonstrated change in the principal correlation coefficients, permutation p-values or scientific conclusions.

The lecturer accepted the computational analysis.

Consequently, no modifications were made to the permutation analysis, numerical precision, statistical methodology or committed analytical results.

This observation also illustrates the distinction between scientific numerical reproducibility and exact byte-for-byte reproducibility across computational environments.

## 14.3. Initial Repository Verification

The existing Python virtual environment was activated:

```bash
source /Users/pauliahmetzeki/2026_FF_Student_Projects/Pauli_Ahmetzeki/.venv/bin/activate
```

The initial repository status was inspected:

```bash
pwd
git status
git log -1 --oneline
ls -lh project_demo_final.mp4
```

The working directory was:

```text
/Users/pauliahmetzeki/2026_FF_Student_Projects/Pauli_Ahmetzeki
```

The active branch was `main`, synchronised with `origin/main`.

The working tree was clean.

The initial commit was:

```text
eae6663 Day 13: Complete final reproducibility audit and submission documentation
```

The demonstration video was present locally.

Its displayed file size was approximately 21 MiB, corresponding to 22,459,133 bytes, or approximately 22.5 decimal MB.

## 14.4. Preservation of the Original Demonstration Video

Before removing the video from Git tracking, an independent local backup was created outside the repository.

Commands:

```bash
mkdir -p ~/CERN_Project_Backup

cp -p project_demo_final.mp4 ~/CERN_Project_Backup/

ls -lh ~/CERN_Project_Backup/project_demo_final.mp4
```

The backup location was:

```text
~/CERN_Project_Backup/project_demo_final.mp4
```

The `mkdir -p` command creates the backup directory if necessary.

The `cp -p` command copies the video while preserving relevant file metadata.

The original and backup files were verified using SHA-256:

```bash
shasum -a 256 project_demo_final.mp4 ~/CERN_Project_Backup/project_demo_final.mp4
```

Both files returned the same checksum:

```text
3ea867150cfd9bc1d628c362a898e5d7980e01734cb703e607f7b1b0b5b4e680
```

This checksum also matched the value previously recorded during the demonstration video preparation and final verification.

Result:

- Original video preserved.
- Separate local backup created.
- Original and backup files verified as byte-identical by SHA-256.
- No video editing or re-encoding performed locally.

## 14.5. External Video Hosting

Google Drive was selected as the external hosting platform.

The selection was based on ease of uploading, preservation of the original uploaded file and browser-based accessibility.

The video was uploaded using the Google Drive web interface.

The sharing permissions were configured to allow anyone possessing the link to view the video.

The sharing link was checked by the project author using an incognito browser window.

External demonstration video:

[Watch the project demonstration on Google Drive](https://drive.google.com/file/d/1VSJxjA7rxf8BlXzDdCxg9P-xzRCh4gFC/view?usp=drive_link)

The video remains the demonstration material prepared during Day 12.

Previously verified video duration:

```text
29.477 seconds
```

This satisfies the required demonstration duration of 10–30 seconds.

External playback accessibility was checked manually by the project author. No automated external availability monitoring or independent checksum verification of a downloaded Google Drive copy was performed.

## 14.6. Removal of the Demonstration Video from Git Tracking

The video was removed from the Git index using:

```bash
git rm --cached -- project_demo_final.mp4
```

Observed output:

```text
rm 'Pauli_Ahmetzeki/project_demo_final.mp4'
```

The `--cached` option removes a file from Git tracking without deleting its working-directory copy.

This was selected instead of ordinary `git rm` to preserve the original local video.

The removal was verified using:

```bash
git status
git diff --cached --stat
git ls-files -- project_demo_final.mp4
ls -lh project_demo_final.mp4
ls -lh ~/CERN_Project_Backup/project_demo_final.mp4
```

The staged binary-file difference was:

```text
Pauli_Ahmetzeki/project_demo_final.mp4 | Bin 22459133 -> 0 bytes
```

The video initially appeared both as a staged deletion and as an untracked working-directory file.

This was expected because Git tracking had been removed while the physical file remained present.

The `git ls-files` command returned no video filename.

Both local video copies remained present.

### 14.6.1. Git history preservation

A normal deletion commit was selected rather than rewriting the existing branch history.

This approach removes the video from the final proposed repository contents and, following the commit and push, should remove it from the net pull request file changes.

However, the binary remains present in earlier Git commits.

No history rewriting, force-pushing or repository-wide object purging was performed.

If complete removal from historical commits is required by the lecturer, that would constitute a separate repository-management operation.

## 14.7. Inspection of Existing Video References

Existing README references were inspected using:

```bash
grep -n -i -E 'project_demo_final|demonstration video|\.mp4' README.md
```

Observed output:

```text
410:### Project Demonstration Video
416:[Watch the project demonstration](project_demo_final.mp4)
```

The existing ignore rules were inspected:

```bash
cat .gitignore
```

Tracked text files were searched:

```bash
git grep -n -I 'project_demo_final.mp4' -- . ':!DEVELOPMENT_LOG.md'
```

Observed result:

```text
README.md:416:[Watch the project demonstration](project_demo_final.mp4)
```

The historical development log was excluded from this search because its references document previous development activities and should remain unchanged.

Only one active local demonstration video link required replacement.

## 14.8. README External Link Modification

The local demonstration video link was replaced with the Google Drive sharing link.

The following Python code was executed:

```bash
python - <<'PY'
from pathlib import Path

path = Path("README.md")

original = path.read_bytes()

old = b"[Watch the project demonstration](project_demo_final.mp4)"

new = b"[Watch the project demonstration on Google Drive](https://drive.google.com/file/d/1VSJxjA7rxf8BlXzDdCxg9P-xzRCh4gFC/view?usp=drive_link)"

assert original.count(old) == 1, "Expected exactly one local video link."

updated = original.replace(old, new, 1)

path.write_bytes(updated)

assert path.read_bytes() == updated
assert old not in updated
assert new in updated
assert updated.replace(new, old, 1) == original

print("PASS: Local video link replaced with Google Drive link.")
print("PASS: All other README content preserved.")
PY
```

Byte-level file operations were selected to preserve the existing encoding, line endings and unrelated documentation content.

The assertions verified that:

- Exactly one original link existed.
- The replacement was written successfully.
- The obsolete local link was removed.
- The new external link was present.
- Reversing the replacement reproduced the original README bytes.

Observed output:

```text
PASS: Local video link replaced with Google Drive link.
PASS: All other README content preserved.
```

The modification was inspected using:

```bash
sed -n '405,425p' README.md
git diff -- README.md
```

The Git diff confirmed that only one README line was replaced.

The Project Demonstration Video section now directs readers to Google Drive.

## 14.9. Prevention of Accidental Video Recommitting

Because the original video was intentionally retained locally, an exclusion rule was added to `.gitignore`.

The following Python code was executed:

```bash
python - <<'PY'
from pathlib import Path

path = Path(".gitignore")
original = path.read_bytes()

rule = b"/project_demo_final.mp4"

assert rule not in original.splitlines(), "Video ignore rule already exists."

separator = b"\n" if original.endswith(b"\n") else b"\n\n"

addition = (
    separator
    + b"# Externally hosted project demonstration video\n"
    + rule
    + b"\n"
)

updated = original + addition

path.write_bytes(updated)

assert path.read_bytes().startswith(original)
assert rule in path.read_bytes().splitlines()

print("PASS: Video ignore rule added.")
print("PASS: All previous .gitignore content preserved.")
PY
```

Observed output:

```text
PASS: Video ignore rule added.
PASS: All previous .gitignore content preserved.
```

The updated `.gitignore` contains:

```gitignore
.venv/
__pycache__/
*.py[cod]
.DS_Store
.ipynb_checkpoints/
# Automated testing cache
.pytest_cache/

# Externally hosted project demonstration video
/project_demo_final.mp4
```

A filename-specific exclusion rule was selected rather than a general `*.mp4` rule.

The leading slash anchors the exclusion to the directory containing this `.gitignore` file.

The existing file did not previously contain a final newline. The modification added the required newline while preserving the previous content.

The rule was verified using:

```bash
cat .gitignore
git check-ignore -v project_demo_final.mp4
git status
git diff -- .gitignore
```

Observed ignore-rule verification:

```text
Pauli_Ahmetzeki/.gitignore:10:/project_demo_final.mp4   project_demo_final.mp4
```

The video no longer appeared as an untracked file in the ordinary Git status output.

## 14.10. Initial Combined Modification Audit

The following commands were executed:

```bash
git status --short

git diff --check
git diff --cached --check

git diff --stat
git diff --cached --stat

git ls-files -- project_demo_final.mp4

git grep -n -I 'project_demo_final.mp4' -- . ':!DEVELOPMENT_LOG.md'

shasum -a 256 project_demo_final.mp4 ~/CERN_Project_Backup/project_demo_final.mp4
```

Observed Git status:

```text
 M .gitignore
 M README.md
D  project_demo_final.mp4
```

Observed unstaged difference summary:

```text
Pauli_Ahmetzeki/.gitignore | 5 ++++-
Pauli_Ahmetzeki/README.md  | 2 +-
2 files changed, 5 insertions(+), 2 deletions(-)
```

Observed staged difference summary:

```text
Pauli_Ahmetzeki/project_demo_final.mp4 | Bin 22459133 -> 0 bytes
1 file changed, 0 insertions(+), 0 deletions(-)
```

Both whitespace checks produced no output.

The only remaining active filename reference was:

```text
.gitignore:10:/project_demo_final.mp4
```

Both video copies retained their original SHA-256 checksum.

## 14.11. Computational Dependency Audit

The analytical scripts, tests and configuration files were searched for video dependencies:

```bash
git grep -n -I -i -E 'project_demo_final|\.mp4' -- scripts tests rebuild.sh config.json requirements.txt environment.yml
```

The command returned no matching lines.

This confirms that no direct textual reference to the demonstration video was found in the inspected computational files.

The video is a submission and communication material rather than an analytical input.

## 14.12. Original Scientific Input Verification

The source and reference checksum manifests were verified:

```bash
shasum -a 256 -c data/raw/SHA256SUMS.txt

shasum -a 256 -c data/reference/SHA256SUMS.txt
```

Observed results:

```text
data/raw/ecdc_chlamydia_2024.pdf: OK
data/raw/ecdc_chlamydia_table1.csv: OK
data/raw/eurostat_gdp_per_capita.json: OK
data/raw/eurostat_health_expenditure_pct_gdp.json: OK
data/raw/eurostat_health_expenditure_per_capita.json: OK
data/reference/eurostat_norway_investigation.json: OK
data/reference/country_codes.csv: OK
```

All seven source and reference data files passed checksum verification.

No original scientific inputs were modified.

## 14.13. Final Computational Regression Verification

Although no analytical scripts were modified, the complete rebuild was executed to verify that the repository-management corrections did not disrupt the computational workflow.

Command:

```bash
time bash rebuild.sh
```

The rebuild completed all twelve stages:

1. Python environment verification.
2. Original data checksum verification.
3. Data coverage assessment.
4. ECDC source data validation.
5. Data cleaning and merging.
6. Descriptive statistical analysis.
7. Descriptive visualisation generation.
8. Correlation and sensitivity analyses.
9. Statistical visualisation generation.
10. Permutation-based statistical verification.
11. Supplementary year analysis.
12. Automated testing.

### 14.13.1. Execution environment and timing

Python version:

```text
Python 3.14.7
```

Dependency verification:

```text
No broken requirements found.
```

Automated testing result:

```text
71 passed in 15.60s
```

Final execution timing:

```text
bash rebuild.sh  19.89s user 5.70s system 92% cpu 27.764 total
```

The complete rebuild finished successfully in 27.764 seconds of elapsed time.

The execution duration differs from the lecturer's reported 37 seconds. Execution time depends on the computational environment and is not required to be identical.

### 14.13.2. Data coverage verification

| Indicator | 2023 | 2024 |
|---|---:|---:|
| Total EU/EEA countries | 30 | 30 |
| Available chlamydia notification rates | 24 | 24 |
| Complete-case countries | 23 | 22 |
| Excluded countries | 7 | 8 |
| Complete-case coverage | 76.7% | 73.3% |
| Total reported chlamydia cases in ECDC table | 230,788 | 213,443 |

Both ECDC source validation procedures passed.

The primary analysis year remains 2023.

The supplementary analysis year remains 2024.

### 14.13.3. Principal descriptive findings

The 2023 complete-case dataset retained 23 countries.

| Variable | Mean | Median |
|---|---:|---:|
| Chlamydia notification rate | 117.97 | 21.90 |
| Healthcare expenditure (% GDP) | 7.95 | 7.77 |
| Healthcare expenditure per capita (EUR) | 3,464.86 | 2,630.33 |
| GDP per capita (EUR) | 45,842.61 | 30,240.00 |

The previously identified potential outliers remained unchanged.

No countries were removed from the primary complete-case analysis.

### 14.13.4. Principal correlation results

| Exposure | Method | n | Coefficient | p-value | 95% bootstrap CI |
|---|---|---:|---:|---:|---|
| Healthcare expenditure (% GDP) | Spearman | 23 | 0.2974 | 0.168107 | [-0.2032, 0.6614] |
| Healthcare expenditure (% GDP) | Pearson | 23 | 0.3532 | 0.0982714 | [-0.1235, 0.6358] |
| Healthcare expenditure per capita | Spearman | 23 | 0.8093 | 2.92328e-06 | [0.5578, 0.9275] |
| Healthcare expenditure per capita | Pearson | 23 | 0.6535 | 0.00072063 | [0.4362, 0.9276] |
| GDP per capita | Spearman | 23 | 0.8053 | 3.55886e-06 | [0.5524, 0.9270] |
| GDP per capita | Pearson | 23 | 0.4305 | 0.0403006 | [0.2185, 0.9062] |

All six principal correlations were reproduced.

The primary Spearman association remains statistically non-significant at the predefined 0.05 threshold.

Secondary associations remain exploratory.

### 14.13.5. Sensitivity analysis verification

The primary Spearman sensitivity results remained:

| Scenario | n | Spearman coefficient |
|---|---:|---:|
| Complete-case primary analysis | 23 | 0.2974 |
| Excluding outcome outliers | 21 | 0.1494 |
| Excluding GDP outliers | 20 | 0.6150 |
| Excluding all identified outliers | 18 | 0.5562 |

The primary leave-one-out Spearman coefficient range remained:

```text
0.2095–0.3936
```

Luxembourg remained the country associated with the largest absolute change in the primary Spearman leave-one-out analysis.

No sensitivity analysis replaced the primary analysis.

### 14.13.6. Permutation analysis verification

The permutation analysis retained:

- 100,000 permutations per association.
- Random seed 42.
- Two-sided alternative hypothesis.
- Plus-one p-value correction.

| Exposure | Permutation p-value | Extreme permutations | Null distribution mean |
|---|---:|---:|---:|
| Healthcare expenditure (% GDP) | 0.16700833 | 16,700 | 0.000453 |
| Healthcare expenditure per capita | 1.99998e-05 | 1 | -0.000221 |
| GDP per capita | 1.99998e-05 | 1 | -0.000271 |

The significance classifications agreed with the corresponding asymptotic Spearman tests.

No tracked permutation output differences were detected during the local Day 14 rebuild.

### 14.13.7. Supplementary year verification

The supplementary analysis retained 22 complete-case countries in 2024 and 22 matched countries across both years.

The primary 2024 Spearman result remained:

```text
n = 22
rho = 0.4153
p = 0.05462667
95% bootstrap CI = [-0.0760, 0.7278]
```

The supplementary analysis reported:

```text
Original files verified: 39
All original analytical outputs and configuration remain unchanged.
```

The original 2023 analytical outputs remained protected during supplementary analysis.

### 14.13.8. Visualisation and testing verification

All twelve figure designs were regenerated in PNG and PDF formats.

All 71 automated tests passed.

The final rebuild message was:

```text
REBUILD COMPLETED SUCCESSFULLY
```

No scientific changes were necessary.

## 14.14. Post-Rebuild Git Difference Audit

The following commands were executed after the rebuild:

```bash
git status --short

git diff --stat

git diff --cached --stat

git diff --check

git diff --cached --check

git diff -- data/processed/ results/ scripts/ tests/ config.json rebuild.sh requirements.txt environment.yml
```

The Git status remained:

```text
 M .gitignore
 M README.md
D  project_demo_final.mp4
```

The analytical difference command returned no output.

No changes to tracked processed datasets, analytical results, figures, scripts, tests, configuration or environment specifications were detected.

Both whitespace checks passed.

This demonstrates that the local Day 14 rebuild reproduced the existing tracked analytical outputs without introducing additional tracked modifications.

## 14.15. Final Local Video Integrity Verification

The video exclusion and local file integrity were verified again:

```bash
git check-ignore -v project_demo_final.mp4

git ls-files -- project_demo_final.mp4

shasum -a 256 project_demo_final.mp4 ~/CERN_Project_Backup/project_demo_final.mp4
```

The ignore rule remained active.

The video was not listed among tracked files.

Both local video copies retained the checksum:

```text
3ea867150cfd9bc1d628c362a898e5d7980e01734cb703e607f7b1b0b5b4e680
```

The computational rebuild did not modify either local video copy or restore its Git tracking.

## 14.16. README Reference and Tracking Audit

A final README reference audit was performed using Python.

The audit extracted Markdown link destinations, separated local and external links, checked local path existence, verified that linked local files were tracked by Git and confirmed the correct Google Drive URL.

The executed audit was:

```bash
python - <<'PY'
from pathlib import Path
from urllib.parse import unquote
import re
import subprocess

readme = Path("README.md").read_text(encoding="utf-8")

video_url = (
    "https://drive.google.com/file/d/"
    "1VSJxjA7rxf8BlXzDdCxg9P-xzRCh4gFC/"
    "view?usp=drive_link"
)

links = re.findall(r"\[[^\]]*\]\(([^)]+)\)", readme)

local_links = []
external_links = []
missing_links = []
untracked_links = []

for link in links:
    if link.startswith(("https://", "http://", "mailto:")):
        external_links.append(link)
        continue

    if link.startswith("#"):
        continue

    target = unquote(link.split("#", 1)[0])
    path = Path(target)
    local_links.append(target)

    if not path.exists():
        missing_links.append(target)
        print(f"MISSING: {target}")
        continue

    if path.is_file():
        check = subprocess.run(
            ["git", "ls-files", "--error-unmatch", "--", target],
            capture_output=True
        )

        if check.returncode != 0:
            untracked_links.append(target)
            print(f"UNTRACKED: {target}")
            continue

    print(f"OK: {target}")

print("\nREADME LINK AUDIT")
print(f"Local link occurrences: {len(local_links)}")
print(f"External link occurrences: {len(external_links)}")
print(f"Missing local links: {len(missing_links)}")
print(f"Untracked local file links: {len(untracked_links)}")
print(f"Google Drive video links: {external_links.count(video_url)}")

assert not missing_links
assert not untracked_links
assert external_links.count(video_url) == 1
assert "](project_demo_final.mp4)" not in readme

print("\nPASS: All local README links resolve.")
print("PASS: Local file links refer to tracked files.")
print("PASS: Correct external demonstration video link.")
print("PASS: No obsolete local video link.")
PY
```

Observed output summary:

```text
README LINK AUDIT
Local link occurrences: 35
External link occurrences: 9
Missing local links: 0
Untracked local file links: 0
Google Drive video links: 1

PASS: All local README links resolve.
PASS: Local file links refer to tracked files.
PASS: Correct external demonstration video link.
PASS: No obsolete local video link.
```

Comparison with the previous Day 13 audit:

| Indicator | Day 13 | Day 14 |
|---|---:|---:|
| Local link occurrences | 36 | 35 |
| External link occurrences | 8 | 9 |
| Missing local links | 0 | 0 |
| External demonstration video links | 0 | 1 |

The link counts changed exactly as expected.

The audit counts link occurrences rather than unique destinations.

The automated audit verifies local path existence and tracking of linked local files. It does not verify external website availability, access permissions or playback.

## 14.17. Comparison of Independent and Local Reproducibility Verification

| Verification criterion | Lecturer | Local Day 14 rebuild |
|---|---|---|
| Environment | Independent fresh copy | Existing local virtual environment |
| Reported execution time | 37 seconds | 27.764 seconds |
| Source and reference checksums | 7/7 passed | 7/7 passed |
| Automated tests | 71/71 passed | 71/71 passed |
| Rebuild | Successful | Successful |
| Analytical output differences | Final digits of permutation null_mean | None detected |
| Scientific conclusions | Unchanged | Unchanged |

The independent and local verification results support the reproducibility of the computational workflow.

Exact byte-for-byte reproducibility across all possible computational environments is not claimed.

The local Day 14 rebuild was performed in the existing development environment rather than a newly created clone.

The earlier Day 13 fresh-clone verification and the lecturer's subsequent independent verification remain relevant supporting evidence.

## 14.18. Decisions and Learning Outcomes

The following decisions were made during Day 14:

- Google Drive was selected for external demonstration video hosting.
- The original video was preserved locally and backed up outside the repository.
- Git tracking was removed using `git rm --cached`.
- A filename-specific ignore rule was added.
- The README link was replaced using byte-preserving Python operations.
- Historical video references in the development log were retained.
- Existing Git history was preserved rather than rewritten.
- No numerical rounding or statistical modifications were introduced to address the lecturer's minor floating-point observation.
- A complete computational regression verification was performed despite the absence of analytical code changes.

These activities provided practical experience with:

- Git index and working-directory distinctions.
- Tracked, untracked and ignored files.
- Staged and unstaged modifications.
- Binary file management.
- External hosting of submission materials.
- SHA-256 integrity verification.
- Python file handling and assertions.
- Markdown link validation.
- Regression verification.
- Floating-point reproducibility limitations.
- Preservation of scientific and development provenance.

## 14.19. Day 14 Pre-Commit Completion Status

The lecturer's final requested repository correction has been implemented locally.

The external demonstration video link is present in the README.

The original video is preserved locally but removed from Git tracking.

The video is excluded from accidental recommitting.

All 35 local README link occurrences resolve.

All linked local files checked by the audit are tracked.

All seven original data checksums pass.

All twelve computational rebuild stages complete successfully.

All 71 automated tests pass.

No tracked scientific or analytical output modifications were detected.

The original scientific conclusions remain unchanged.

At the time of writing, the Day 14 modifications still require final documentation preservation verification, staging, committing, pushing and pull request verification.

Final merging remains subject to lecturer approval.

No additional computational or scientific development is currently planned.

---