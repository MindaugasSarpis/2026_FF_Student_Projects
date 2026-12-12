# Current economic snapshot and concise outlook

**Data cutoff: 13 December 2026.** This is a qualitative reading of selected latest releases, not a statistical forecast.

## What the current data say

- **Growth is currently strong:** real GDP grew at a 4.3% annualized rate in 2026 Q3, up from 2.2% in Q2.
- **Labour is stable but hiring is soft:** unemployment was 4.0% in November (4.5% a year earlier), while payroll employment fell by 6,000.
- **Inflation remains above target:** November CPI inflation was 3.7% year-on-year; core CPI was 2.9%.
- **The yield curve is positive but narrow:** the 10-year yield was 4.93% and the 2-year 4.78% on 10 December, a +0.15 percentage-point spread.
- **Policy is restrictive/tightening:** on 9 December the Fed raised its target range to 4.00%–4.25%.
- **Consumers still spend:** October nominal retail sales rose 0.2% month-on-month and 6.8% year-on-year.

## 2027 outlook scenarios

**Baseline:** continued expansion is more plausible than an immediate recession, but growth may become more uneven. Strong Q3 GDP, stable unemployment and positive retail-sales growth support this view. Confidence is low to moderate.

**Downside:** recession risk would rise if payroll losses broaden, inflation remains sticky, high rates weigh on demand, and the yield curve flattens further or inverts.

**Upside:** resilient household spending, investment and productivity could sustain expansion while inflation eases.

## What the machine-learning model can—and cannot—predict

The logistic regression was trained on a historical quarterly sample ending 2009 Q3 and tested over 1999 Q1–2007 Q4. Its holdout ROC AUC is 0.855 and average precision 0.704, versus a positive-rate baseline of 0.242; Brier score is 0.181 versus 0.192 for the prior baseline. However, at a 0.50 threshold it predicts no positive test windows and misses recession warnings. The model has **not** been trained or validated on 2026 data, so it cannot produce a defensible 2027 numerical recession probability.

**Bottom line:** present indicators favour continued expansion over an immediate recession, but inflation, rate tightening and weak hiring momentum are meaningful downside risks. Monitor payrolls, unemployment, inflation, retail sales and the Treasury spread in upcoming releases.

## Sources

- [BEA: GDP Q3 2026 second estimate](https://www.bea.gov/news/2026/gdp-second-estimate-and-corporate-profits-3rd-quarter-2026/)
- [BLS: Employment Situation, November 2026](https://www.bls.gov/news.release/empsit.nr0.htm)
- [BLS: CPI, November 2026](https://www.bls.gov/news.release/pdf/cpi.pdf)
- [Federal Reserve: H.15, 11 December 2026](https://www.federalreserve.gov/releases/H15/)
- [Federal Reserve: FOMC statement, 9 December 2026](https://www.federalreserve.gov/newsevents/pressreleases/monetary20261209a.htm)
- [U.S. Census Bureau: Monthly Retail Trade](https://www.census.gov/retail/sales.html)
