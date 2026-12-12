# Analysis walkthrough

## Research question

Can macroeconomic indicators help identify the risk of a U.S. recession? The project has two separate layers: a reproducible historical quarterly model and a recent-release dashboard. Their datasets are not merged because their frequencies, vintages and periods differ.

## Historical model

- Unit: U.S. quarter.
- Forecast horizon: the next four quarters (12 months).
- Target: 1 when an NBER contraction occurs in any of the next four quarters.
- Forecast quarters already in recession and incomplete future outcome windows are excluded.
- Predictors: GDP growth, unemployment level/change, CPI inflation and 3-month Treasury bill rate.
- Model: imputation + standardization + logistic regression.
- Validation: chronological 80/20 split.

The stored holdout uses 33 observations from 1999 Q1 to 2007 Q4. ROC AUC is 0.855, average precision 0.704 and Brier score 0.181. At a 0.50 cutoff the model predicts no positive cases, so the threshold sensitivity table matters. These results are historical teaching results, not current model validation.

## Recent current-release dashboard

The current-data CSV files are bundled so the graphs show data immediately without requiring a network connection:

- `data/current_gdp_growth.csv`: BEA real GDP growth, 2025 Q2–2026 Q3.
- `data/current_cpi_monthly.csv`: BLS monthly CPI changes, Dec 2025–Nov 2026.
- `data/current_treasury_yields.csv`: Federal Reserve H.15 3-month, 2-year and 10-year yields, Dec 4–10, 2026.
- `data/current_macro_snapshot.csv`: selected labor, CPI, retail sales, policy-rate and interest-rate observations with source and release dates.

Current values are a dated snapshot, not one synchronous panel. The latest GDP observation is 2026 Q3; unemployment and CPI are November; retail sales are October; Treasury yields are through Dec 10.

## Conclusion and qualitative 2027 scenarios

The most recent sourced releases support continued expansion as the baseline, but persistent inflation, the December 9 Fed rate hike and weak November payroll change are downside risks. The downside scenario strengthens if labor-market weakness broadens and the yield curve flattens or inverts. The upside scenario depends on resilient consumption, investment and easing inflation.

Do not present a numeric 2027 recession probability from the historical logistic model: its training data stop in 2009 Q3 and it has not been revalidated on current data. See `results/current_conclusions.md` for the concise conclusions and references.

## Reproducibility

Run `python src/run_analysis.py` to reproduce the historical model; run `python src/generate_current_figures.py` to regenerate the four current-data PNGs; run `python -m unittest discover -s tests -v` to run the test suite. Start the website with `streamlit run app.py`.
