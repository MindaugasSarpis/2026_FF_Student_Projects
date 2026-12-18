# Presentation speaking transcript

Pauli Ahmetzeki — approximately 8–10 minutes with figure explanation and pauses.

## Slide 1 — Chlamydia notifications and healthcare expenditure

Hello, I am Pauli Ahmetzeki, a nursing student at Vilnius University. My project explores whether national healthcare expenditure is associated with reported chlamydia notification rates. I developed a reproducible Python workflow using official European data.

## Slide 2 — Why study reported notifications?

As a nursing student I wanted to connect public health and data analysis. A notification is a reported diagnosed infection, not every infection in the population. Countries with greater access to testing may detect more cases. Therefore a higher notification rate could reflect detection rather than a higher true incidence. My study cannot distinguish these mechanisms directly.

## Slide 3 — Research question and exposures

My primary question was whether healthcare expenditure as a percentage of GDP is associated with reported chlamydia notifications per 100,000 population. I also explored expenditure per capita and GDP per capita. These measure different aspects of resources. The analysis is exploratory and country-level, so it cannot establish individual risk or causation.

## Slide 4 — Official sources and sample coverage

I transcribed the ECDC table and downloaded Eurostat JSON snapshots. I harmonised country codes and years. Of 30 EU/EEA countries, 23 had complete data in 2023 and 22 in 2024. I chose 2023 before correlation analysis because it had better complete-case coverage. Missing values were not treated as zeros. Norway lacked healthcare expenditure values in the chosen source.

## Slide 5 — From raw data to reproducible results

I used Python and pandas to read CSV and JSON files, match country codes and merge observations. SciPy calculated correlations, Matplotlib generated figures, and pytest checked the pipeline. Configuration stores the analysis year and parameters. Frozen snapshots and checksums protect the original data. The rebuild script runs the stages in order without downloading revised data.

## Slide 6 — Descriptive findings

The notification rate was strongly right-skewed. The median was 21.9 per 100,000 while the mean was 117.97. Denmark and Iceland were potential high outliers by the interquartile range rule. I retained them in the primary analysis because unusual observations are not automatically errors. The skewness motivated rank correlation.

## Slide 7 — Statistical methodology

Spearman correlation measures whether ranks tend to increase together and is useful for skewed data. Pearson measures linear association. I used 10,000 paired bootstrap resamples to estimate confidence intervals, and 100,000 permutations per Spearman association to check the p-value. I also examined group exclusions and leave-one-out results. Secondary tests were exploratory and not adjusted for multiple comparisons.

## Slide 8 — Primary result: expenditure relative to GDP

The primary Spearman coefficient was 0.297, with p equal to 0.168. The confidence interval ranged from minus 0.203 to 0.661, including zero. Permutation p was 0.167. Thus the primary analysis did not establish a statistically significant association. This is not proof that no relationship exists. Lithuania is highlighted in orange.

## Slide 9 — Secondary results: per-capita indicators

Healthcare expenditure per capita had Spearman rho 0.809, and GDP per capita 0.805, both nominal p below 0.001. The forest plot shows all six correlations and their intervals. The two per-capita exposures were themselves highly correlated, rho 0.988. We cannot interpret these as independent effects or evidence that higher expenditure causes infections.

## Slide 10 — Robustness and supplementary year

Removing Denmark and Iceland reduced the primary rank correlation to 0.149. Removing the three GDP outliers increased it to 0.615. These are sensitivity analyses, not replacements for the primary result. In 2024 the primary rho was 0.415, p 0.055, with 22 countries. The per-capita associations remained strong. The matched-country comparison is descriptive, not a formal test of change over time.

## Slide 11 — Reproducibility and technical verification

The rebuild runs nine analytical scripts and tests in twelve stages. In a fresh clone with a new virtual environment, all seven source and reference checksums passed, all 71 tests passed, and tracked outputs were unchanged. The lecturer independently reproduced the analysis. The downloader now refuses to overwrite frozen snapshots because Eurostat can revise data. Exact cross-platform byte reproducibility is not guaranteed.

## Slide 12 — Conclusion and limitations

In conclusion, healthcare expenditure relative to GDP did not show a statistically significant association in the primary analysis. Per-capita indicators showed stronger exploratory associations, possibly related to diagnostic access and surveillance, but we did not measure these mechanisms. Limitations include missing countries, small samples, provisional economic values, collinearity and unmeasured confounding. The project demonstrates a reproducible workflow, not a causal explanation. Thank you.

## Questions to prepare for

**Why Spearman?** Rank association is less sensitive to extreme magnitudes and does not require a linear relationship.

**Why 2023?** More complete cases before examining correlations.

**Does p = 0.168 prove no association?** No; uncertainty is substantial.

**What is bootstrapping?** Resample country pairs with replacement and recalculate the statistic.

**What is permutation testing?** Shuffle outcome assignments to countries under exchangeability and compare the observed statistic with the null distribution.

**Why no regression?** Small sample and strong collinearity; independent effects were not the objective.

**Why freeze data?** Providers revise values; frozen snapshots and hashes identify the exact inputs.

**What do tests prove?** They check specified software behaviour, not scientific truth.

**What would improve the study?** Comparable testing coverage, surveillance metadata, more years and a design addressing confounding.
