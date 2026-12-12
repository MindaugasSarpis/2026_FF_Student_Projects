# Guided analysis walkthrough

This walkthrough explains how to reproduce and discuss the analysis. Run the code with `python src/run_analysis.py`; all file paths are resolved relative to the project root.

## A. Understand the source data

`data/us_macro_quarterly.csv` contains the 203 quarterly macro observations documented in the Statsmodels macrodata dataset (1959Q1–2009Q3). It includes real GDP, CPI, unemployment and the three-month Treasury bill rate. The file is bundled into the repository, so the project is not dependent on a live API or secret key.

`data/nber_recession_dates.csv` contains official NBER peak and trough months covering the sample. The NBER's convention is used: the peak month is the last month of expansion, so the contraction begins in the following month and includes the trough month.

## B. Define the research target before fitting the model

For quarter t, the model asks whether an NBER recession occurs in any of t+1, t+2, t+3 or t+4. Forecast origins already in recession are removed. The last four quarterly rows are removed because their complete forward outcome is unknown. This is a genuine forward-looking label, not a same-quarter recession detector.

## C. Engineer predictors

- Annualized q/q real GDP growth: 400 times the log difference of real GDP.
- y/y real GDP growth: 100 times the log ratio over four quarters.
- unemployment level and one-year change.
- CPI inflation y/y, computed from the CPI index over four quarters.
- 3-month Treasury bill rate.

All lagged transformations use current and past quarters only. The target is constructed separately from future NBER flags.

## D. Train and evaluate without random shuffling

Rows are chronological. The earliest 80% go to training; the latest 20% are held out. The median imputer, standard scaler and logistic regression are inside one scikit-learn pipeline, so learned preprocessing parameters come only from training data. A prior-probability classifier serves as a simple baseline.

## E. Discuss the seven figures

1. GDP growth and recession bars: relate the contractions to declining activity.
2. Macro indicators: assess unemployment, inflation and rates around recessions.
3. ROC: assess ranking quality across possible classification thresholds.
4. Precision-recall: assess positive-class detection in the context of event prevalence.
5. Holdout risk: inspect whether higher model probabilities align with positive forward windows.
6. Confusion matrix: quantify false alarms and missed recession windows at 0.50.
7. Coefficients: interpret the direction of conditional associations after predictor standardisation.

## F. What the model cannot claim

It cannot forecast the present. The data stop at 2009Q3, are revised historical series, and omit publication delays. The model therefore demonstrates a reproducible historical analysis process, not a live economic crisis warning service.
