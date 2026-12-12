# Data provenance

## Quarterly macro panel

`us_macro_quarterly.csv` is the 203-row, 14-variable public-domain `macrodata` sample distributed with Statsmodels, covering 1959Q1–2009Q3. Statsmodels records the source as FRED / Federal Reserve Bank of St. Louis for all series except unemployment, sourced from the U.S. Bureau of Labor Statistics. The source compilation was accessed on 2009-12-15. Variable definitions and source metadata: https://www.statsmodels.org/dev/datasets/generated/macrodata.html and https://github.com/statsmodels/statsmodels/blob/main/statsmodels/datasets/macrodata/data.py

## Recession chronology

`nber_recession_dates.csv` records the NBER business-cycle peak and trough months for recessions within the sample window. Under the NBER convention, the peak month is the last month of expansion; recession begins the following month and ends in the trough month. Source: https://www.nber.org/research/data/us-business-cycle-expansions-and-contractions

The quarter-level flag is set to 1 if any month of that quarter overlaps the NBER contraction period. This is a label constructed from official NBER turning-point dates, not a separately downloaded or model-predicted series.
