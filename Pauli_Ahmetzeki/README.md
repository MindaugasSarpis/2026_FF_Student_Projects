# Chlamydia Notification Rates and Healthcare Expenditure Across EU/EEA Countries

## 1. Project information

- Author: Pauli Ahmetzeki
- University: Vilnius University
- Study programme: Nursing
- Course: CERN Methods of Data Analysis for Everyone
- Project year: 2026
- Project started: 3 December 2026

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

### Day 1 — 3 December 2026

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