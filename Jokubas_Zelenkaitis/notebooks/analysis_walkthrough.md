# Analysis walkthrough

## Research question

The project asks whether current U.S. macroeconomic conditions point to a recession within the next 12 months, and how historical indicators behaved before NBER-dated U.S. recessions. It also reproduces a separate, interpretable logistic-regression exercise on the original teaching dataset.

## Three separate evidence layers

1. **Current release snapshot (through 14 December 2026).** Official BEA, BLS, Federal Reserve, Census Bureau and Federal Reserve Bank model releases. The latest period differs by indicator: GDP 2026 Q3; CPI and employment November 2026; Treasury yields 14 December; retail sales October 2026.
2. **Long-run FRED chart panel.** Fifteen public FRED series are downloaded from 1959 through the latest published observation on the day the refresh is run. Monthly series are aligned to quarters; GDP supplies the quarter index. The dashboard uses this data in the first two long-run graphs and the Historical Data page.
3. **Historical course model.** The original 1959 Q1–2009 Q3 teaching dataset is retained to make the earlier logistic-regression experiment reproducible. It is not presented as a current 2026 model.

## Why these indicators?

Real GDP and industrial production describe economic activity; unemployment, payrolls and retail sales track labour and demand; CPI, PCE and disposable income describe household price and income conditions; Treasury yields, the federal funds rate and yield spreads reflect financing conditions and market expectations; M2 provides a broad monetary aggregate.

## Current recession assessment

The dashboard reports published Cleveland Fed and New York Fed Treasury-curve estimates (about 13–16% one-year risk in the 2026 vintage). It does not average them into a student-created probability: they are different models and share yield-curve inputs. The conclusion is national U.S. context, not a personal prediction and not a Lithuania/euro-area forecast.

## Reproducibility

Run `python src/refresh_plot_history.py` with internet access, then `python src/run_analysis.py`. The first script writes the aligned FRED panels and recession intervals; the second keeps the historic teaching-model sample but uses the extended FRED panel for Figures 01 and 02. Commit the downloaded FRED CSVs and refreshed first two figures so the repository includes the exact data used.
