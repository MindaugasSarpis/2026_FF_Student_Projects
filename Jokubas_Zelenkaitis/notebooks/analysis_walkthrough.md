# Analysis walkthrough

This project is intentionally script-based so that a fresh clone can reproduce the full workflow without relying on hidden notebook state.

## Research design

**Unit of analysis:** U.S. calendar month.

**Forecast origin:** month t.

**Outcome window:** months t+1 through t+12 (inclusive by default).

**Sample eligibility:** month t must be an expansion month (`USREC_t = 0`). A positive label means at least one recession month occurs during the forward horizon.

**Predictors:** the 10y–2y Treasury spread, unemployment rate, 12-month change in unemployment, CPI inflation year-over-year, industrial production growth year-over-year, effective federal funds rate, and 10-year Treasury yield.

## Why these variables?

- The yield curve is a widely monitored financial indicator of expected future economic conditions.
- Unemployment summarizes labor-market slack.
- CPI inflation captures price pressure.
- Industrial production approximates cyclical real activity.
- The federal funds rate and 10-year yield summarize short- and longer-term interest-rate conditions.

These variables are plausible indicators, not a complete representation of the economy.

## Reproducibility

Run `python src/download_data.py`, then `python src/run_analysis.py`. The scripts use relative paths rooted at the project directory, not the current shell directory. The data download is cached locally.


## Extending the plotted time series

The modelling exercise intentionally keeps its original 1959 Q1–2009 Q3 source file unchanged. To extend only the first two plots, run `python src/refresh_plot_history.py` and then `python src/run_analysis.py`. The updater retrieves the same indicator series from FRED at their latest available vintage, aggregates monthly series to quarterly means, and regenerates the existing files `01_gdp_growth_and_recessions.png` and `02_macro_indicators.png`. Model diagnostic charts 03–07 continue to describe the original historical holdout.
