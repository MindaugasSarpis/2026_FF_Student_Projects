# Can we see a U.S. recession coming?

A data-analysis project that compares current U.S. economic releases with historical business-cycle patterns and published recession-risk models. The dashboard gives a dated, evidence-based national outlook; it does not predict an individual person's finances.

**Data cutoff:** 14 December 2026. The latest available observations differ by source: GDP through 2026 Q3, CPI and employment through November 2026, Treasury yields through 14 December, and retail sales through October 2026.

- **One-page result recap:** [`results/report.md`](results/report.md)
- **Longer current conclusion:** [`results/current_conclusions.md`](results/current_conclusions.md)
- **Data references:** [`data/SOURCES.md`](data/SOURCES.md)

## Questions

1. What do the latest GDP, labour-market, inflation, spending and interest-rate releases say about U.S. economic conditions?
2. Do published recession models suggest a U.S. recession within the following 12 months?
3. What historical warning information is contained in the yield curve and other macroeconomic indicators?
4. How did a simple logistic-regression model perform on a chronological historical test period?
5. Which signals should be watched as new releases arrive?

## Data

The project keeps three types of data separate because they have different time coverage and purposes.

- **Current official-release snapshot** (`data/current_macro_snapshot.csv`): the latest sourced 2026 observations available by 14 December 2026. Each row has an observation period, release date, source URL and note. The latest values include Q3 GDP growth, November CPI and employment, December Treasury yields, October retail sales, and published recession-model estimates. These observations are bundled, so the dashboard has current KPIs and short recent charts immediately after installation.
- **Long-run FRED series** (`data/fred_extended_quarterly.csv`, `data/fred_extended_monthly.csv`): downloaded by `src/refresh_plot_history.py` from the public FRED CSV endpoint, without an API key. The script retrieves GDP, unemployment, CPI, Treasury rates, the NBER-based recession flag, industrial production, payrolls, retail sales, M2, real consumption and disposable income. It saves the full available history through the latest published observation when the user runs it. This data powers the first two long-run figures and the Historical data dashboard page. These files are generated on first run (internet required), not fabricated or extrapolated.
- **Historical teaching/model sample** (`data/us_macro_quarterly.csv` and `data/nber_recession_dates.csv`): 203 quarterly observations from 1959 Q1 to 2009 Q3. The dataset is distributed with Statsmodels and used only to preserve the original semester-project logistic-regression exercise. It is not the source of the current recession assessment.

Primary sources are the U.S. Bureau of Economic Analysis (BEA), Bureau of Labor Statistics (BLS), Federal Reserve Board, Federal Reserve Banks of Cleveland and New York, U.S. Census Bureau, FRED and NBER. The complete list, series IDs and URLs are in `data/SOURCES.md`.

## Data vintage and release timing

There is no single observation date shared by every indicator. For example, the latest GDP release available at the cutoff is 2026 Q3, while the latest CPI and unemployment data are for November and the latest retail-sales data are for October. The dashboard shows both the **observation period** and **release date** to avoid presenting asynchronous releases as if they were measured on the same day.

The FRED download is revised historical data. It is not an ALFRED real-time vintage and does not apply publication lags to every feature. FRED may revise earlier observations after a new download. For a reproducible repository submission, run the refresh once and commit the generated `fred_extended_*.csv` files, `fred_plot_history_metadata.json`, and refreshed figures 01–02. Then another student can reproduce the extended graphs without repeating the initial download.

## Left out, and why

- **GDP Q4 2026:** not included because no official Q4 GDP estimate had been published by 14 December 2026. The latest available GDP observation is Q3 2026.
- **November 2026 retail sales:** not included because the Census release was scheduled for 16 December 2026, after this project's data cutoff. October is the latest available month.
- **A new current probability from the course logistic regression:** not reported. The course model's fixed teaching sample ends in 2009 Q3 and has not been retrained and validated on a current, publication-lag-adjusted dataset.
- **Lithuania/euro-area verdict:** not included. The dashboard uses U.S. data and must not be interpreted as a recession forecast for Lithuania.
- **Private or paywalled data:** not used. All sources are public official or research publications.

## How to run

Python 3.10 or newer is required. Both historical panels are included. Internet access is needed for installing dependencies or refreshing history. The dated 2026 release snapshot is bundled and is available offline.

### Windows PowerShell

```powershell
cd Jokubas_Zelenkaitis
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

Or double-click `run_dashboard.bat` to create the environment, install dependencies and open the local site.

### macOS / Linux

```bash
cd Jokubas_Zelenkaitis
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

The browser opens at `http://127.0.0.1:8501`. The site runs locally; it is not publicly hosted.

### What each command does

1. `python -m venv .venv` and activation create an isolated Python environment.
2. `pip install -r requirements.txt` installs the listed dependencies.
3. `python src/refresh_plot_history.py` downloads current FRED time series, aligns them to quarters, and saves source metadata. Run this whenever you want updated long-run charts.
4. `python src/run_analysis.py` fits and evaluates the historical teaching model, then regenerates figures and result tables. Figures 01 and 02 use the extended FRED data if the download is present.
5. `python -m unittest discover -s tests -v` checks the historical sample, current snapshot, refresh logic and output data.
6. `streamlit run app.py` starts the local website.

## Results

The current national outlook is **“a recession is not the base case over the next 12 months, but the risk is not zero.”** The Cleveland Fed's November 2026 yield-curve model estimates a 13.2% one-year recession probability. A New York Fed Treasury-spread model displays a 15.7% forecast for November 2027. These estimates are model outputs, not guarantees; the two models use related yield-curve information and should not be treated as independent votes.

Supportive evidence includes 4.3% annualized real GDP growth in 2026 Q3, a 4.0% unemployment rate in November (4.5% one year earlier), and a positive 10-year-minus-2-year spread of 0.14 percentage points on 14 December. Warning signs include November payrolls down 6,000, headline CPI inflation of 3.7% year over year, core CPI of 2.9%, and the Federal Reserve's 9 December increase in its target range to 4.00%–4.25%.

The Federal Reserve's December 2026 median projections are 2.5% real GDP growth and 2.4% PCE inflation for 2027. These are projections, not observed results. See the [one-page recap](results/report.md) for the concise conclusion and the [current conclusion](results/current_conclusions.md) for the evidence and caveats.

## Figures

The project retains the original figure numbering; it does not add another set of charts.

| # | File | Shows |
|---|---|---|
| 1 | `results/01_gdp_growth_and_recessions.png` | Real GDP growth and NBER recession periods, using the extended FRED panel when refreshed |
| 2 | `results/02_macro_indicators.png` | Unemployment, CPI inflation and 3-month Treasury bill rate through the latest available quarterly observation |
| 3 | `results/03_roc_curve.png` | Historical model ROC curve |
| 4 | `results/04_precision_recall_curve.png` | Historical model precision-recall trade-off |
| 5 | `results/05_holdout_recession_risk.png` | Historical holdout predictions and realized forward outcomes |
| 6 | `results/06_confusion_matrix.png` | Historical model classification at a 0.50 threshold |
| 7 | `results/07_model_coefficients.png` | Standardized coefficients from the historical logistic regression |

The Streamlit dashboard's **Current indicators** page also shows the bundled recent GDP, CPI and Treasury data. The **Historical data** page shows the longer FRED series from the included CSVs.

## Method

### Current recession assessment

The current verdict compares latest official macro releases with two published yield-curve model estimates:

- Cleveland Fed: November 2026 one-year recession probability and GDP-growth prediction.
- New York Fed: Treasury-spread recession probability forecast for November 2027, based on data through November 2026.

The dashboard interprets these estimates alongside growth, labour, inflation and interest-rate indicators. It does not combine them into a new student-generated probability because the external models have different methods and the project has not independently replicated them.

### Historical logistic-regression exercise

- **Unit:** U.S. quarter.
- **Forecast origin:** quarter *t*.
- **Target:** whether an NBER-dated recession occurs in any of the following four quarters.
- **Eligible observations:** quarters not already in recession; incomplete forward windows are excluded.
- **Predictors:** quarterly real GDP growth, year-on-year GDP growth, unemployment rate and change, CPI inflation, and 3-month Treasury bill rate.
- **Split:** chronological 80/20 holdout; no random shuffling.
- **Model:** median imputation, standardisation and logistic regression.
- **Metrics:** ROC AUC, average precision, Brier score and classification metrics at a 0.50 threshold.

Stored historical holdout results: ROC AUC 0.855; average precision 0.704 versus a 0.242 prior-rate baseline; Brier score 0.181 versus 0.192 for the baseline. At a 0.50 threshold it predicts no positive test cases and misses the recession-warning windows. The test period is small. This experiment is pedagogical, not a live forecasting system.

## Limitations

- Economic statistics are revised. Historical FRED series do not reproduce the exact data releases known to a forecaster at each historical date.
- Release periods differ across GDP, CPI, employment, rates and retail sales. The dashboard identifies them individually.
- The latest GDP quarter is 2026 Q3 at the data cutoff; Q4 is not yet available.
- Yield-curve recession models are uncertain and can issue false alarms. Cleveland Fed cautions against interpreting the probability literally; the New York Fed estimate is also model-dependent.
- The Cleveland and New York Fed estimates both use yield-curve signals and are therefore correlated.
- The course logistic regression is trained on data ending in 2009 Q3. It is not used to issue the current recession outlook.
- The project covers the United States only. It does not make personal financial predictions or predict Lithuania/the euro area.

## Tests

```bash
python -m unittest discover -s tests -v
```

The test suite contains 13 checks. It verifies that the bundled 2026 snapshot contains observation dates and source URLs; that the latest GDP, CPI and Treasury observations match their release files; that the recession-model values and wording are present; and that the FRED transformation can build an aligned quarterly dataset from test series. Existing tests also check the historical model sample, forward target and chronological split.

## Folder layout

```text
Jokubas_Zelenkaitis/
├── README.md                         project questions, data, method, results
├── app.py                            local Streamlit dashboard
├── requirements.txt                  Python dependencies
├── run_dashboard.bat                 Windows one-click launcher
├── refresh_graphs.bat                refresh FRED data and rebuild figures
├── .gitignore
├── .streamlit/
│   └── config.toml                   high-contrast light theme
├── data/
│   ├── SOURCES.md                    source URLs and provenance
│   ├── current_macro_snapshot.csv    2026 official-release snapshot
│   ├── current_gdp_growth.csv        2023 Q4 to 2026 Q3 BEA GDP observations
│   ├── current_cpi_monthly.csv       Jan–Nov 2026 BLS CPI changes
│   ├── current_treasury_yields.csv   2026 daily par yields
│   ├── recession_outlook.json        Cleveland and New York Fed estimates
│   ├── us_macro_quarterly.csv        historical course dataset (1959–2009)
│   ├── nber_recession_dates.csv      historical NBER cycle dates
│   ├── fred_extended_quarterly.csv  generated full FRED quarterly panel
│   ├── fred_extended_monthly.csv    generated monthly FRED panel
│   ├── fred_extended_recession_dates.csv  generated recession intervals
│   └── fred_plot_history_metadata.json    generated download metadata
├── src/
│   ├── dashboard_data.py             shared data preparation/loading
│   ├── refresh_plot_history.py       download and align long-run FRED series
│   ├── run_analysis.py               historical model, figures and metrics
│   ├── download_data.py              original FRED downloader
│   └── update_fred_data.py           optional broader monthly data refresh
├── notebooks/
│   └── analysis_walkthrough.md       research design notes
├── results/
│   ├── report.md                     one-page current result recap
│   ├── current_conclusions.md        current evidence and scenarios
│   ├── metrics.json                  historical model metrics
│   ├── test_predictions.csv          historical holdout probabilities
│   ├── model_coefficients.csv        model coefficients
│   ├── threshold_sensitivity.csv     classification thresholds
│   └── 01–07 figures                 existing seven project figures
└── tests/
    └── test_analysis.py              historical model data/label checks
```
