# Can We See a Recession Coming? A 12-Month U.S. Recession Risk Model

## Project summary

This project tests whether quarterly U.S. macroeconomic indicators can identify an elevated probability of an NBER-dated recession beginning within the next 12 months. It combines real historical economic data, an official recession chronology, exploratory visualisation and a logistic-regression model.

**Research question:** Can real GDP growth, unemployment, CPI inflation and short-term interest rates help predict an NBER-dated U.S. recession during the following four quarters?

This is a historical forecasting exercise for a data-analysis course. It is not an operational or current recession forecast.

## Data: real observations, not simulated data

The project includes the complete input CSV so a fresh clone can run offline:

- `data/us_macro_quarterly.csv`: 203 quarterly observations from **1959 Q1 to 2009 Q3**, with real GDP, CPI, unemployment, 3-month Treasury bill rate and other macroeconomic series.
- `data/nber_recession_dates.csv`: official NBER business-cycle peak and trough months for the recessions within the sample.

The macroeconomic file is the public-domain `macrodata` sample distributed with `statsmodels`. Statsmodels documents that the series were compiled from Federal Reserve Bank of St. Louis FRED data, except unemployment, which came from the U.S. Bureau of Labor Statistics. The original source compilation was accessed on 15 December 2009. The dataset contains 203 observations and 14 variables. The sample intentionally ends in 2009 Q3; it does **not** contain the COVID-19 recession or subsequent years. That limitation is explicit so old data are not misrepresented as current information.

The recession chronology is taken from the National Bureau of Economic Research (NBER). NBER convention treats the peak month as the final month of expansion; the recession begins the following month and continues through the trough month. A quarter is marked as a recession quarter if any month of that quarter overlaps the NBER contraction period.

### Primary references

1. Statsmodels, *United States Macroeconomic data*: https://www.statsmodels.org/dev/datasets/generated/macrodata.html
2. Statsmodels dataset source metadata: https://github.com/statsmodels/statsmodels/blob/main/statsmodels/datasets/macrodata/data.py
3. Federal Reserve Bank of St. Louis, FRED: https://fred.stlouisfed.org/
4. National Bureau of Economic Research, *U.S. Business Cycle Expansions and Contractions*: https://www.nber.org/research/data/us-business-cycle-expansions-and-contractions
5. NBER, *Business Cycle Dating*: https://www.nber.org/research/business-cycle-dating

The macrodata sample is public domain according to its Statsmodels documentation. Attribute Statsmodels, FRED, BLS and NBER when reusing it.

## Variables used by the model

| Model feature | Construction | Economic interpretation |
|---|---|---|
| Real GDP growth q/q (annualized) | `400 × log(GDP_t / GDP_(t-1))` | Near-term economic momentum |
| Real GDP growth y/y | `100 × log(GDP_t / GDP_(t-4))` | Annual real activity growth |
| Unemployment rate | Source series `unemp` | Labour-market slack |
| Change in unemployment y/y | `unemp_t - unemp_(t-4)` | Labour-market deterioration/improvement |
| CPI inflation y/y | `100 × log(CPI_t / CPI_(t-4))` | Price pressure |
| 3-month Treasury bill rate | Source series `tbilrate` | Short-term financial / monetary conditions |

## Target and modelling design

- **Forecast origin:** the end of quarter *t*.
- **Forecast horizon:** quarters *t+1* through *t+4* (12 months).
- **Positive target:** at least one of the next four quarters overlaps an NBER recession.
- **Eligible forecast origins:** only quarters not already in an NBER recession are included. This makes the task about forecasting entry into recession, rather than detecting an ongoing one.
- **Incomplete outcomes:** the final four quarters are removed because their full future window is not present in the dataset.
- **Train/test design:** the observations are sorted chronologically. The earliest 80% are used for training and the latest 20% are held out for testing. The test period is never used to fit the imputer, scaler or model.
- **Model:** median imputation, standardisation and logistic regression in a single scikit-learn pipeline.
- **Benchmark:** a simple prior-probability classifier is included for comparison on average precision and Brier score.

Metrics include ROC AUC, average precision, Brier score, precision, recall and F1. The confusion matrix uses a fixed 0.50 threshold for illustration; it is not claimed to be an optimal threshold.

## Folder structure

```text
Economic_Crisis_Prediction/
├── README.md
├── requirements.txt
├── .gitignore
├── data/
│   ├── us_macro_quarterly.csv
│   ├── nber_recession_dates.csv
│   └── SOURCES.md
├── notebooks/
│   └── analysis_walkthrough.md
├── src/
│   └── run_analysis.py
├── tests/
│   └── test_analysis.py
└── results/
    ├── figures (.png)
    ├── metrics.json
    ├── test_predictions.csv
    ├── model_coefficients.csv
    ├── classification_report.csv
    ├── threshold_sensitivity.csv
    └── analysis_report.md
```

## How to run from a fresh clone

Python 3.10 or later is recommended. The bundled CSV means the analysis does not need an internet connection or an API key.

### macOS / Linux

```bash
cd Economic_Crisis_Prediction
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
python src/run_analysis.py
python -m unittest discover -s tests
```

### Windows PowerShell

```powershell
cd Economic_Crisis_Prediction
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python src/run_analysis.py
python -m unittest discover -s tests
```

Optional: set another forecast horizon, measured in quarters:

```bash
python src/run_analysis.py --horizon 2
```

Optional: change chronological holdout share (between 0.10 and 0.40):

```bash
python src/run_analysis.py --test-fraction 0.25
```

The default setting is four quarters (12 months) and a 20% chronological holdout. The figures, metrics and prediction tables are recreated in `results/` each time.

Before submitting to the course repository, rename this project folder itself to your required `Name_Lastname` format and place that folder directly in the repository root. Do not place the project files directly in the repository root.

## Expected outputs

1. `01_gdp_growth_and_recessions.png` — real GDP growth with NBER recession shading.
2. `02_macro_indicators.png` — unemployment, CPI inflation and Treasury bill rate.
3. `03_roc_curve.png` — ROC curve on the chronological holdout.
4. `04_precision_recall_curve.png` — precision-recall curve and positive-class prevalence.
5. `05_holdout_recession_risk.png` — forecast probabilities and realized forward-window outcomes.
6. `06_confusion_matrix.png` — holdout classification at a 0.50 threshold.
7. `07_model_coefficients.png` — standardized logistic-regression coefficients.
8. `analysis_report.md` — written analysis with the seven figures, measured results and limitations. `metrics.json`, `test_predictions.csv`, `model_coefficients.csv`, `classification_report.csv` and `threshold_sensitivity.csv` contain the supporting numerical outputs.

The numerical findings in `results/metrics.json` are generated by running the script. `threshold_sensitivity.csv` compares several fixed cutoffs; the thresholds are shown for diagnostic comparison and are not optimized on the holdout period.

### Results from the bundled-data run

The included results were generated from the bundled data with the default 4-quarter horizon and 20% chronological holdout:

- Model sample after feature construction: **1960 Q1–2007 Q4**, with **163** forecast origins.
- Evaluation window: **1999 Q1–2007 Q4**, with **33** test observations.
- Positive forward recession windows: **8 of 33** (24.2%).
- ROC AUC: **0.855**.
- Average precision: **0.704**, compared with **0.242** for the prior-probability baseline.
- Brier score: **0.181**, compared with **0.192** for the prior-probability baseline (lower is better).
- At a fixed 0.50 classification threshold, the model predicts no positive cases: 25 true negatives, 8 false negatives, 0 false positives and 0 true positives. The 0.50 threshold is therefore too conservative for this fitted model and holdout.
- In the threshold sensitivity analysis, a 0.10 cutoff detects 4 of 8 positive windows and produces 3 false alarms; a 0.25 cutoff detects 3 of 8 positive windows with no false alarms. These are trade-offs, not an instruction to choose a cutoff after inspecting the test set.

The probability ranking is better than the prior-probability baseline in this small historical test, but this is not robust evidence of reliable crisis prediction. There are only 33 test observations and 8 positive windows, the predictors are revised historical data, and the sample ends in 2009Q3. Use the threshold sensitivity table to see how classification outcomes change at lower cutoffs; do not select a threshold by optimizing on the holdout results.

The largest positive standardized coefficients in this fitted run were the 3-month Treasury bill rate (about +1.341) and CPI inflation year-over-year (about +0.847); the unemployment-rate coefficient was about -1.278. Coefficients are conditional associations in a small model, not causal effects. The counterintuitive sign on unemployment is a reason for caution and further model validation, not a result to explain away.

## Step-by-step interpretation

1. Inspect Figure 1. Compare recessions with quarterly real GDP growth and identify whether GDP growth slows before or during contractions.
2. Inspect Figure 2. Check how labour-market slack, inflation and short-term interest rates behave around the historical recessions.
3. Review the data construction in `src/run_analysis.py`: four-quarter shifts generate year-over-year changes, and NBER peak/trough dates create the recession labels.
4. Verify the split dates in `results/metrics.json`. The test observations must be later than all training observations.
5. Evaluate discrimination with ROC AUC and average precision. Average precision should be compared with the positive-class prevalence because recession-risk windows are less common than non-events.
6. Evaluate probability quality with the Brier score; lower is better. Compare it with the prior-probability benchmark.
7. Inspect Figure 5 and the confusion matrix. A missed recession warning (false negative) and a false alarm (false positive) have different practical implications.
8. Read coefficient signs cautiously. A positive coefficient means a higher feature value is associated with higher fitted recession odds after conditioning on other included features; it does not establish causality.

## Limitations

- The bundled dataset ends in 2009 Q3. The model cannot estimate present-day U.S. recession risk and excludes the 2020 COVID recession.
- The historical sample is modest and contains relatively few recession episodes. A 20% holdout can produce unstable estimates when the number of positive outcomes is small.
- The dataset contains revised historical macroeconomic observations, not real-time data vintages. Some figures may not have been known to a forecaster at the quarter end.
- GDP and CPI figures have publication delays. The exercise does not model those information delays, so it is not a strict real-time backtest.
- NBER recession dates are determined retrospectively. They are an authoritative historical chronology, not real-time labels.
- Logistic regression imposes a linear relationship between predictors and log-odds. Economic crises can involve nonlinearities, structural breaks and interactions not captured here.
- The 0.50 classification threshold is illustrative. For rare outcomes, a different threshold may be more useful, but it should be chosen using training/validation data only.
- Historical association is not a causal explanation, and this simple model is not a policy or investment tool.

## Suggested conclusion template

After running the code, write your conclusion using the measured values:

- The model produced a holdout ROC AUC of **[value]**, average precision of **[value]**, and Brier score of **[value]**.
- The prior-probability benchmark had average precision **[value]** and Brier score **[value]**.
- At the illustrative 0.50 threshold, the model recorded **[TP]** true positives, **[FN]** missed recession windows, **[FP]** false alarms and **[TN]** true negatives.
- The largest positive and negative fitted coefficients were **[features]**. Interpret these as associations, not causes.
- Because the dataset ends in 2009 Q3 and uses revised historical data, the result demonstrates a reproducible historical forecasting workflow; it does not establish current recession risk.
