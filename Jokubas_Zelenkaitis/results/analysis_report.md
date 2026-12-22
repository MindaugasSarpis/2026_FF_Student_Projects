# Historical Recession-Risk Prediction: Analysis Report

**Research question:** Can quarterly U.S. macroeconomic indicators help predict whether an NBER-dated recession occurs during the following 12 months?

## Executive summary

This project combines a public-domain historical U.S. macroeconomic panel with official NBER business-cycle dates. It engineers six quarterly predictors and fits a logistic-regression model to estimate the chance that an NBER contraction occurs in any of the next four quarters.

The chronological holdout produced an ROC AUC of **0.855** and average precision of **0.704**, compared with a prior-probability benchmark average precision of **0.242**. The Brier score was **0.181**, modestly better than the prior benchmark's **0.192**. However, the model's predicted probabilities never reached 0.50 in the test window. At that threshold it detected none of the eight positive forward windows. This shows why ranking metrics and classification thresholds must be interpreted together.

**This is a historical teaching experiment, not a current forecast.** The input data end in 2009 Q3 and use revised historical observations.

## 1. Data and sources

The macro panel has **203 quarterly observations**, from **1959 Q1 to 2009 Q3**, and contains real GDP, CPI, unemployment, Treasury bill rates and other series. It is the `macrodata` sample distributed with Statsmodels. Statsmodels identifies FRED as the source for all series except unemployment, which comes from the U.S. Bureau of Labor Statistics. The source compilation was accessed on 15 December 2009. The dataset is documented as public domain.

Recession dates are based on the NBER's published chronology. The peak month is the final month of expansion; the recession begins the following month and lasts through the trough month. A quarter is labelled as a recession quarter if any month overlaps the contraction interval.

References:

- Statsmodels, [United States Macroeconomic data](https://www.statsmodels.org/dev/datasets/generated/macrodata.html).
- Statsmodels, [macrodata source metadata](https://github.com/statsmodels/statsmodels/blob/main/statsmodels/datasets/macrodata/data.py).
- Federal Reserve Bank of St. Louis, [FRED](https://fred.stlouisfed.org/).
- National Bureau of Economic Research, [U.S. Business Cycle Expansions and Contractions](https://www.nber.org/research/data/us-business-cycle-expansions-and-contractions).
- NBER, [Business Cycle Dating](https://www.nber.org/research/business-cycle-dating).

The project includes the CSV inputs under `data/`, so the analysis can be reproduced without downloading the data or using an API key.

## 2. Research design and target definition

The forecast origin is the end of quarter *t*. The model estimates whether an NBER recession occurs in any quarter from *t+1* through *t+4*:

\[
Y_t = \mathbb{1}\left(\max_{h=1,\ldots,4} R_{t+h}=1\right),
\]

where \(R_t\) is the NBER recession indicator for quarter *t*.

Forecast origins already in recession are excluded. This means the model predicts entry into a recession from an expansion quarter; it is not simply classifying whether the economy is currently in recession. The final four quarters of the dataset are excluded because their complete forward outcome is not observed. Rows with incomplete predictor histories are also excluded.

## 3. Predictor construction

Six indicators enter the model:

| Feature | Calculation | Interpretation |
|---|---|---|
| Real GDP growth q/q, annualized | `400 × log(GDP_t / GDP_(t-1))` | Recent output momentum |
| Real GDP growth y/y | `100 × log(GDP_t / GDP_(t-4))` | Annual output growth |
| Unemployment rate | Source `unemp` | Labour-market slack |
| Change in unemployment y/y | `unemp_t - unemp_(t-4)` | Labour-market deterioration or improvement |
| CPI inflation y/y | `100 × log(CPI_t / CPI_(t-4))` | Price pressure |
| 3-month Treasury bill rate | Source `tbilrate` | Short-term financial conditions |

All growth-rate changes are calculated from the current and previous quarters only. The future recession labels are constructed separately and are never predictors.

## 4. Model and validation

The model is a logistic regression pipeline with median imputation, standardisation and logistic regression. Preprocessing parameters are estimated using the training partition only.

The sample is sorted chronologically, with the earliest 80% used for training and the latest 20% held out. The final model sample runs from 1960 Q1 through 2007 Q4, with **130 training observations** and **33 test observations**. The test interval is **1999 Q1–2007 Q4**. A prior-probability classifier is included as a simple reference benchmark.

Logistic regression estimates:

\[
P(Y_t=1\mid X_t)=\frac{1}{1+\exp[-(\beta_0+\sum_j\beta_j X_{j,t})]}.
\]

The model is evaluated with ROC AUC, average precision, Brier score and threshold-based precision/recall/F1. Average precision is particularly important because positive recession-risk windows are less frequent than negative windows.

## 5. Holdout results

| Metric | Logistic regression | Prior-probability benchmark |
|---|---:|---:|
| ROC AUC | **0.855** | Not defined for constant scores |
| Average precision | **0.704** | 0.242 |
| Brier score | **0.181** | 0.192 |

The test set contains **8 positive observations out of 33** (24.2%). The logistic model's average precision is higher than the positive prevalence and higher than the prior benchmark. The Brier score is also slightly lower than the benchmark. These are encouraging historical results, but the holdout is small and contains only a few recession episodes.

### Threshold sensitivity

The default confusion matrix uses a 0.50 threshold. The model's predicted test probabilities stay below 0.50, so it predicts no positive cases at this cutoff. The following table shows the trade-off at several fixed cutoffs:

| Threshold | True positives | False negatives | False positives | True negatives | Precision | Recall |
|---:|---:|---:|---:|---:|---:|---:|
| 0.10 | 4 | 4 | 3 | 22 | 0.571 | 0.500 |
| 0.15 | 3 | 5 | 1 | 24 | 0.750 | 0.375 |
| 0.20 | 3 | 5 | 1 | 24 | 0.750 | 0.375 |
| 0.25 | 3 | 5 | 0 | 25 | 1.000 | 0.375 |
| 0.50 | 0 | 8 | 0 | 25 | 0.000 | 0.000 |

These thresholds are included for diagnostic sensitivity analysis, not to choose a cutoff after observing the test results. In an applied forecasting project, a threshold should be defined using the costs of false alarms and missed recessions and selected using training/validation data only.

## 6. Coefficient interpretation

The largest positive standardised coefficients in this fitted run are:

- 3-month Treasury bill rate: approximately **+1.341**.
- CPI inflation year-over-year: approximately **+0.847**.
- Change in unemployment year-over-year: approximately **+0.456**.

The unemployment-rate coefficient is approximately **−1.278**. This conditional sign is counterintuitive as a simple economic story. It should not be explained as a causal effect. Correlated predictors, few recession episodes and this particular sample can produce unstable conditional coefficients. The coefficient chart is descriptive, not a causal analysis.

## 7. Figures

### Figure 1. Real GDP growth and NBER recessions

![Real GDP growth and NBER recessions](01_gdp_growth_and_recessions.png)

### Figure 2. Selected macroeconomic indicators

![Macroeconomic indicators](02_macro_indicators.png)

### Figure 3. ROC curve

![ROC curve](03_roc_curve.png)

### Figure 4. Precision–recall curve

![Precision recall curve](04_precision_recall_curve.png)

### Figure 5. Recession-risk predictions in the holdout

![Holdout risk predictions](05_holdout_recession_risk.png)

### Figure 6. Confusion matrix at 0.50

![Confusion matrix](06_confusion_matrix.png)

### Figure 7. Standardised model coefficients

![Model coefficients](07_model_coefficients.png)

## 8. Conclusion

The historical quarterly indicators contain useful ranking information in this particular chronological test: the logistic model's ROC AUC and average precision exceed simple no-skill references, and its Brier score is slightly better than the prior-probability benchmark. But the standard 0.50 threshold misses all positive test windows, and alternative thresholds expose the unavoidable trade-off between false alarms and missed warnings.

The correct conclusion is therefore limited: this model demonstrates an end-to-end, reproducible historical recession-risk analysis, but the small holdout and fixed historical data do not establish a reliable recession-warning system. It cannot say whether a recession is imminent today.

## 9. Limitations and improvements

1. **Old sample:** the dataset ends in 2009 Q3 and excludes the COVID recession and later economic cycles.
2. **Revised values:** the panel is not a real-time data vintage. GDP and CPI are released with delays and revised, but the experiment treats quarter-end values as if they were immediately observable.
3. **Small number of episodes:** a 33-observation test window and eight positive outcomes lead to uncertainty in all performance estimates.
4. **Structural change:** relationships can change across monetary regimes, labour markets and financial systems.
5. **Threshold choice:** 0.50 is not automatically suitable for a rare-event warning problem.
6. **Model form:** logistic regression may miss nonlinear relationships and interactions.

Further work should use current FRED/ALFRED vintages, publication-lag alignment, more recent indicators and a rolling-origin validation design. Thresholds should be chosen using a separate validation period and explicit loss assumptions. More complex models should only be added if they improve time-series out-of-sample performance over this transparent baseline.
