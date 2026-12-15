
# Chlamydia Notification Rates and Healthcare Expenditure Across EU/EEA Countries

- **Author:** Pauli Ahmetzeki
- **University:** Vilnius University
- **Programme:** Nursing, Faculty of Medicine
- **Course:** CERN Methods of Data Analysis for Everyone
- **Lecturer:** Mindaugas Šarpis

## 1. How to Run

### Requirements

- Python 3.14.7 (tested version)
- Git
- Bash
- macOS or a compatible Linux environment

### Installation and execution

From the repository root:

```bash
cd Pauli_Ahmetzeki

python3 -m venv .venv
source .venv/bin/activate

python -m pip install -r requirements.txt

bash rebuild.sh
```

If already inside Pauli_Ahmetzeki, omit the first command.

The rebuild script verifies the source checksums, executes
the complete analytical workflow, regenerates the tables
and figures, and runs all 71 automated tests.

No new data downloads are required.

Expected final output:

```text
71 passed
REBUILD COMPLETED SUCCESSFULLY
```

### Manual execution

Alternatively, execute the analytical scripts in this order:

```bash
shasum -a 256 -c data/raw/SHA256SUMS.txt
shasum -a 256 -c data/reference/SHA256SUMS.txt

python scripts/check_coverage.py
python scripts/validate_ecdc.py
python scripts/clean_data.py
python scripts/descriptive_statistics.py
python scripts/create_visualisations.py
python scripts/correlation_analysis.py
python scripts/create_statistical_visualisations.py
python scripts/permutation_analysis.py
python scripts/supplementary_year_analysis.py

python -m pytest tests/ -q
```

On Linux, sha256sum -c may be used instead of shasum.

**Important:** Do not run download_eurostat.py as part of
the reproducibility workflow. The analysis uses the
original committed data snapshots.

## 2. Project Overview

This exploratory ecological study investigates the
association between reported chlamydia notification rates
and healthcare expenditure across European Union and
European Economic Area countries.

The project combines public epidemiological and economic
data with a reproducible Python-based analytical workflow.

The primary analytical year is 2023, with 2024 included
as a supplementary comparison.

### Research question

Is healthcare expenditure as a percentage of GDP associated
with reported chlamydia notification rates across EU/EEA
countries?

### Variables

| Role | Variable | Unit |
| --- | --- | --- |
| Outcome | Chlamydia notification rate | Notifications per 100,000 population |
| Primary exposure | Healthcare expenditure | Percentage of GDP |
| Secondary exposure | Healthcare expenditure per capita | EUR per inhabitant |
| Secondary exposure | GDP per capita | EUR per inhabitant |

## 3. Data Sources

| Source | Dataset | Years |
| --- | --- | --- |
| ECDC | Chlamydia Annual Epidemiological Report for 2024, Table 1 | 2023–2024 |
| Eurostat | Healthcare expenditure, tps00207 | 2023–2024 |
| Eurostat | GDP per capita, nama_10_pc | 2023–2024 |

Original data snapshots are stored in [data/raw/](data/raw/).

Country-code mappings and supplementary source investigations
are stored in [data/reference/](data/reference/).

### Analytical coverage

| Year | Eligible countries | Complete cases | Coverage |
| --- | ---: | ---: | ---: |
| 2023 | 30 | 23 | 76.7% |
| 2024 | 30 | 22 | 73.3% |

The primary year was selected based on data completeness
before correlation analysis.

Countries with missing required variables were excluded
using complete-case analysis. Missing observations were
not replaced with zero.

See:

- [Primary analytical dataset](data/processed/analysis_dataset.csv)
- [Primary excluded countries](data/processed/excluded_countries.csv)
- [Supplementary analytical dataset](data/processed/analysis_dataset_2024.csv)
- [Supplementary excluded countries](data/processed/excluded_countries_2024.csv)

## 4. Methodology

The analytical workflow includes:

- Source validation and country-code harmonisation.
- Dataset integration and complete-case selection.
- Unweighted country-level descriptive statistics.
- Potential outlier identification using the 1.5 × IQR rule.
- Spearman rank correlation as the primary statistical method.
- Pearson correlation as a complementary method.
- Paired percentile bootstrap confidence intervals.
- Outlier-exclusion sensitivity analyses.
- Leave-one-country-out influence analysis.
- Permutation-based statistical verification.
- Supplementary 2024 and matched-country comparisons.

Statistical parameters:

| Parameter | Value |
| --- | --- |
| Significance threshold | 0.05 |
| Confidence level | 95% |
| Bootstrap iterations | 10,000 |
| Permutations | 100,000 |
| Random seed | 42 |
| Alternative hypothesis | Two-sided |

All complete-case countries were retained in the primary
analysis. Outlier exclusions were supplementary.

Secondary and sensitivity analyses are exploratory.
P-values were not adjusted for multiple comparisons.

The analysis configuration is available in
[config.json](config.json).

## 5. Results

### Primary analysis — 2023

The primary association between healthcare expenditure as
a percentage of GDP and reported chlamydia notification
rates was positive but not statistically significant.

**Spearman rho = 0.297, p = 0.168, n = 23.**

The 95% bootstrap confidence interval was [-0.203, 0.661].

Permutation testing produced a similar p-value of 0.167.

### Main Spearman correlation results

| Exposure | n | Spearman rho | p-value | 95% bootstrap CI |
| --- | ---: | ---: | ---: | --- |
| Healthcare expenditure (% GDP) | 23 | 0.297 | 0.168 | [-0.203, 0.661] |
| Healthcare expenditure per capita | 23 | 0.809 | 2.92e-06 | [0.558, 0.928] |
| GDP per capita | 23 | 0.805 | 3.56e-06 | [0.552, 0.927] |

The two per-capita economic indicators showed strong
positive exploratory associations with reported
chlamydia notification rates.

However, these economic indicators were themselves highly
correlated (Spearman rho = 0.988). Their associations
should not be interpreted as independent effects.

### Sensitivity and supplementary analyses

The primary association was sensitive to the exclusion
of groups of potential outlier countries.

Leave-one-out analysis retained a positive primary
Spearman coefficient across all individual exclusions.

In the supplementary 2024 analysis (n = 22), the primary
association remained positive but was not statistically
significant (rho = 0.415, p = 0.055).

The strong positive associations with per-capita economic
indicators persisted in the supplementary year.

The two years are not independent replications, and no
formal test of between-year differences was performed.

### Key figures

**Primary association**

![Primary scatterplot](results/figures/06_primary_scatterplot.png)

[PDF version](results/figures/06_primary_scatterplot.pdf)

**Main correlation estimates and confidence intervals**

![Correlation forest plot](results/figures/08_correlation_forest_plot.png)

[PDF version](results/figures/08_correlation_forest_plot.pdf)

Additional figures:

- [Variable distributions](results/figures/01_distributions.pdf)
- [Chlamydia country ranking](results/figures/03_chlamydia_country_ranking.pdf)
- [All exposure scatterplots](results/figures/05_exposure_scatterplots.pdf)
- [Sensitivity analysis](results/figures/09_sensitivity_analysis.pdf)
- [Leave-one-out influence](results/figures/10_leave_one_out_influence.pdf)
- [Correlation matrices](results/figures/11_correlation_matrices.pdf)
- [2023–2024 comparison](results/figures/12_year_comparison.pdf)

### Statistical output files

- [Descriptive statistics](results/descriptive_statistics.csv)
- [Main correlation results](results/correlation_results.csv)
- [Sensitivity analysis](results/sensitivity_results.csv)
- [Leave-one-out results](results/leave_one_out_results.csv)
- [Permutation results](results/permutation_results.csv)
- [Supplementary year results](results/supplementary_year_results.csv)

All generated results are available in [results/](results/).

## 6. Interpretation and Limitations

Reported chlamydia notification rates do not directly
measure the true prevalence or incidence of infection.

Higher notification rates may reflect differences in:

- Access to diagnostic testing.
- Screening practices.
- Healthcare accessibility.
- Surveillance systems.
- Reporting completeness.

These mechanisms were not directly measured in this study.

Additional limitations include the small country-level
sample, missing data, potential selection bias, economic
indicator collinearity and the assumption of independent
country observations.

The ecological design does not support individual-level
or causal conclusions.

The results do not establish that increased healthcare
expenditure causes increased chlamydia transmission.

### Provisional economic observations

An audit of the original Eurostat observation status flags identified 16 provisional economic values among 135 economic observations across the two full analytical samples (11.85%).

These included seven observations in 2023 and nine in 2024. No observations flagged as estimated were included.

Provisional observations were retained as officially published values. Subsequent revisions may affect the estimated associations, although their potential impact was not quantified.

The original observation flags remain available in the frozen Eurostat JSON snapshots. Detailed audit results are documented in [DEVELOPMENT_LOG.md](DEVELOPMENT_LOG.md).

## 7. Reproducibility and Data Snapshot Policy

The project uses frozen, committed source-data snapshots.

SHA-256 manifests:

- [Raw data checksums](data/raw/SHA256SUMS.txt)
- [Reference data checksums](data/reference/SHA256SUMS.txt)

During independent review, the lecturer identified that
Eurostat had revised Iceland's GDP on 9 December 2026.

Re-downloading the dataset after this revision produced
a different checksum from the original snapshot.

This is expected when a live statistical database is
updated and does not invalidate the original analysis.

To preserve reproducibility:

- The original raw snapshots are retained.
- The rebuild script verifies source checksums.
- The rebuild script does not download new data.
- The Eurostat downloader refuses to overwrite existing
  snapshots and uses exclusive file creation.
- Updated data should be acquired in a separate research
  directory for any future analysis.

The original checksums must not be replaced simply to
make revised source files pass verification.


### Verification status

The lecturer independently installed the dependencies
on a fresh copy, successfully executed all nine analytical
scripts and reproduced the committed numerical results
within floating-point precision.

All 71 automated tests passed during that independent
verification.

The completed automated rebuild script was subsequently
tested in both the development environment and a fresh
GitHub clone with a newly created Python virtual environment.

Fresh-clone verification results:

| Verification | Result |
| --- | --- |
| Python version | 3.14.7 |
| Pinned dependencies installed | 22 |
| Source and reference checksums | 7/7 passed |
| Analytical scripts | 9/9 successful |
| Rebuild stages | 12/12 successful |
| Automated tests | 71/71 passed |
| Unexpected tracked output changes | None |

All statistical results and tracked figure exports were
reproduced without Git-detected changes in the tested
macOS environment.

Exact byte-level reproducibility across different
operating systems and numerical-library environments
is not guaranteed.

Further verification details are available in
[DEVELOPMENT_LOG.md](DEVELOPMENT_LOG.md).


## 8. Repository Structure

```text
Pauli_Ahmetzeki/
├── README.md
├── DEVELOPMENT_LOG.md
├── config.json
├── requirements.txt
├── environment.yml
├── rebuild.sh
├── data/
│   ├── raw/
│   ├── reference/
│   └── processed/
├── scripts/
├── results/
│   └── figures/
└── tests/
```

The main README provides a concise project overview.

The complete historical development documentation,
including commands, decisions, troubleshooting, code
records and verification results, is preserved in
[DEVELOPMENT_LOG.md](DEVELOPMENT_LOG.md).

### Scientific Report

The one-page scientific report summarises the research
objective, data sources, statistical methodology,
principal findings, limitations and reproducibility.

- [Scientific report (PDF)](report.pdf)
- [Editable report (Word)](report.docx)

### Scientific Presentation

The scientific presentation summarises the research
question, data sources, computational workflow,
statistical methodology, findings, limitations
and reproducibility verification.

- [PowerPoint presentation](presentation.pptx)
- [PDF presentation](presentation.pdf)
- [Speaking transcript](presentation_speaker_notes.md)

### Project Demonstration Video

A short demonstration of the computational workflow,
automated reproducibility verification and principal
scientific findings.

[Watch the project demonstration on Google Drive](https://drive.google.com/file/d/1VSJxjA7rxf8BlXzDdCxg9P-xzRCh4gFC/view?usp=drive_link)

## 9. Remaining Work

All scientific analysis, computational development,
documentation and submission materials have been completed.

### Final verification

The final project was successfully rebuilt from a fresh
GitHub clone using a newly created Python 3.14.7
virtual environment and the pinned dependencies.

Final verification results:

- All 12 automated rebuild stages completed successfully.
- All 71 automated tests passed.
- All seven source and reference data checksums passed.
- All 36 checked local README links resolved correctly.
- All 16 expected core deliverables were present.
- No changes to tracked analytical outputs were detected.
- All principal scientific results were reproduced.
- The original historical development documentation
  was preserved byte-for-byte.
- All repository changes were confined to the
  `Pauli_Ahmetzeki/` project directory.

The final reproducibility verification was performed
on macOS. Identical behaviour across all operating
systems and Python versions is not guaranteed.

### Remaining academic activities

- Final submission confirmation and lecturer review.
- Scientific presentation and discussion.
- Pull request approval and merging by the lecturer.

No additional computational development or scientific
analysis is currently planned.

## 10. References and Acknowledgements

1. European Centre for Disease Prevention and Control.
   Chlamydia. In: ECDC. Annual Epidemiological Report
   for 2024. Stockholm: ECDC; 2026.
   [Source report](https://www.ecdc.europa.eu/en/publications-data/chlamydia-annual-epidemiological-report-2024).

2. Eurostat. Healthcare expenditure statistics (tps00207).
   [Dataset](https://ec.europa.eu/eurostat/databrowser/view/tps00207/default/table?lang=en).

3. Eurostat. GDP and main components per capita (nama_10_pc).
   [Dataset](https://ec.europa.eu/eurostat/databrowser/view/nama_10_pc/default/table?lang=en).

### Data attribution and reuse

ECDC and Eurostat source datasets were accessed during
Day 2 of project development (4 December 2026).

The original ECDC publication and Eurostat API snapshots
are preserved without modification.

Selected ECDC observations were manually transcribed
from Table 1. Eurostat observations were extracted,
filtered, harmonised and merged by the project author.

Applicable source policies:

- [ECDC intellectual property notices](https://www.ecdc.europa.eu/en/ecdc-intellectual-property-notices).
- [Eurostat copyright and free reuse policy](https://ec.europa.eu/eurostat/help/copyright-notice).
- [Eurostat observation status definitions](https://ec.europa.eu/eurostat/data/database).

Third-party materials remain subject to their respective
copyright and reuse conditions.

ECDC and Eurostat are not responsible for the author's
data processing, statistical analysis, interpretations
or conclusions.

This independent educational project does not represent
the official views of ECDC, Eurostat, CERN or Vilnius
University.

This project was developed for the CERN Methods of Data
Analysis for Everyone course at Vilnius University.

The lecturer's independent reproducibility verification
and constructive review are gratefully acknowledged.

[Course repository](https://github.com/MindaugasSarpis/2026_FF_Student_Projects) |
[Pull request #51](https://github.com/MindaugasSarpis/2026_FF_Student_Projects/pull/51)
