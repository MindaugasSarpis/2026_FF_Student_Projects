---
marp: true
title: Statistical Approach to Comparing Mediums 
--- 
# Marp Slide
# About / Hypothesis
This particular project attempts to quantify one medium's influence on the other.
For example: Can digital photo one takes almost every day incluence their paintings?
- **Choose criteria**: Colour
- **Hypothesis**: The colours captured on photographic medium influences the colours of other medium 
Investigated Categories:
- Digital Photography (phone, DSLR, etc)
- Film (analogue photography, SLR and so on)
- Collage (analogue photoshop)
---
## Quantify Colour 
Colour can be simply treated as a vector $\vec{r}_{RGB} = \left(R,G,B\right)$
Picture is esential composed of vectors $\vec{p} = \left[\vec{r}_{xy},\vec{r}_{RGB}\right]$.
1. Flatten the picture
2. K-cluster to find 3 dominant colours (TSNE library in python)
---
![**Left**](Results/Showcase_Pairs/Dominant_Colour_Example_2.png)
---
## Quantify Difference Between Pictures
Distance between colours is essential vectorial distance $\left| \vec{r}_{1,RGB} - \vec{r}_{2,RGB}\right| $
**Criteria**
- Picture's internal pallete spread --> Compare such internal spreads between the pictures
- Matching and comparing closest (in terms of distance $\Delta E$) 3 dominant colours between the picture and then producing $\Delta \bar{E}$ between the pictures.
ADD SHORT CODE EXPLANATION??
---
![](Results/Showcase_Pairs/Pallete_Variance_Example_1.png)
![](Results/Showcase_Pairs/Pallete_Variance_Example_0.png)
---
![](Results/Showcase_Pairs/Delta_Colour_Example_1.png)
![](Results/Showcase_Pairs/Delta_Colour_Example_2.png)

---
## Method for Statistics
Using pandas `pd.merge_asof(target, ref, direction, tolerance)` to compared mediums.
- Dates do no coincide
- direction: Backwards compares target data point with previous data points in reference
- direction: Nearest compares target data point with nearest data points in reference
- tolerance: largest time interval allowed to compare
## Results (Ugly Table)













<!-- RESULTS_START -->
| Comparison         | Direction   |   Tolerance (days) |   $\Delta E$ mean |   $\Delta E$ standard error |   Delta_Pallete Spread mean |   Delta_Pallete Spread mean standard error |   Monte Carlo Shuffles |   Shuffled $\Delta E$ mean |   Shuffled $\Delta E$ standard error |   Shuffled pallete variance mean |   Shuffled pallete variance standard error |
|:-------------------|:------------|-------------------:|------------------:|----------------------------:|----------------------------:|-------------------------------------------:|-----------------------:|---------------------------:|-------------------------------------:|---------------------------------:|-------------------------------------------:|
| Film vs Digital    | backward    |                 10 |           23.3828 |                     9.88747 |                     4.54997 |                                    3.51218 |                   1000 |                    27.0173 |                              2.09624 |                          5.46026 |                                   0.599651 |
| Film vs Digital    | nearest     |                 10 |           22.6552 |                    10.099   |                     4.19836 |                                    3.3051  |                   1000 |                    27.0502 |                              2.10102 |                          5.4176  |                                   0.602271 |
| Film vs Digital    | backward    |                 30 |           23.7993 |                     9.81975 |                     4.71125 |                                    3.62674 |                   1000 |                    27.0657 |                              2.97721 |                          5.47087 |                                   0.860035 |
| Film vs Digital    | nearest     |                 30 |           25.6499 |                    13.2768  |                     4.54423 |                                    3.52672 |                   1000 |                    26.9384 |                              2.69738 |                          5.42934 |                                   0.824393 |
| Film vs Digital    | backward    |                 60 |           24.482  |                     9.98362 |                     4.83856 |                                    3.66082 |                   1000 |                    27.1811 |                              3.45726 |                          5.4407  |                                   0.932152 |
| Film vs Digital    | nearest     |                 60 |           26.5626 |                    13.874   |                     4.66715 |                                    3.55969 |                   1000 |                    27.055  |                              3.37066 |                          5.4379  |                                   0.945533 |
| Collage vs Digital | backward    |                 10 |           23.9647 |                    10.8475  |                     8.28254 |                                    4.18125 |                   1000 |                    28.7773 |                              5.82063 |                          4.97585 |                                   1.51129  |
| Collage vs Digital | nearest     |                 10 |           22.0109 |                    11.797   |                     4.57348 |                                    4.91769 |                   1000 |                    28.9575 |                              5.02537 |                          5.02894 |                                   1.38842  |
| Collage vs Digital | backward    |                 30 |           24.8001 |                    10.445   |                     7.39353 |                                    4.4763  |                   1000 |                    28.7811 |                              4.67663 |                          4.94372 |                                   1.19716  |
| Collage vs Digital | nearest     |                 30 |           24.2989 |                    13.4298  |                     4.47012 |                                    4.50614 |                   1000 |                    28.763  |                              3.79831 |                          4.99869 |                                   1.06462  |
| Collage vs Digital | backward    |                 60 |           24.9747 |                    10.2664  |                     7.46957 |                                    4.49598 |                   1000 |                    29.043  |                              4.66598 |                          4.97058 |                                   1.21846  |
| Collage vs Digital | nearest     |                 60 |           25.3041 |                    14.4935  |                     4.50153 |                                    4.48363 |                   1000 |                    28.9944 |                              3.79463 |                          5.00424 |                                   1.12248  |
| Collage vs Film    | backward    |                 10 |           20.3524 |                     9.72875 |                     5.47738 |                                    4.70224 |                   1000 |                    23.5404 |                              3.17506 |                          4.38554 |                                   1.15806  |
| Collage vs Film    | nearest     |                 10 |           21.7527 |                    12.5843  |                     3.70954 |                                    3.86361 |                   1000 |                    23.5133 |                              3.08901 |                          4.40539 |                                   1.12873  |
| Collage vs Film    | backward    |                 30 |           20.5912 |                    10.0765  |                     5.44526 |                                    4.66653 |                   1000 |                    23.6201 |                              3.25474 |                          4.35542 |                                   1.1023   |
| Collage vs Film    | nearest     |                 30 |           22.8862 |                    13.1786  |                     3.61962 |                                    3.78448 |                   1000 |                    23.7325 |                              3.07319 |                          4.40256 |                                   1.03202  |
| Collage vs Film    | backward    |                 60 |           21.8039 |                    10.0408  |                     5.18906 |                                    4.47586 |                   1000 |                    23.6636 |                              2.78135 |                          4.39339 |                                   1.03954  |
| Collage vs Film    | nearest     |                 60 |           25.7489 |                    14.689   |                     3.73761 |                                    3.8076  |                   1000 |                    23.606  |                              2.49847 |                          4.35297 |                                   0.926924 |
<!-- RESULTS_END -->
---
## Results (Plot)
`tolerance = 30` Collage vs Digital
![](./Results/Plots/Collage_vs_Digital_tolerance_30_days.png)
---
`tolerance = 60` Collage vs Digital 
![](./Results/Plots/Collage_vs_Digital_tolerance_30_days.png)
---
`tolerance = 10` Film vs Digital
![](./Results/Plots/Film_vs_Digital_tolerance_10_days.png)
---
`tolerance = 30` Film vs Digital
![](./Results/Plots/Film_vs_Digital_tolerance_30_days.png)
---
`tolerance = 60` Film vs Digital
![](./Results/Plots/Film_vs_Digital_tolerance_60_days.png)
---
## Results(tolerance effect on Spearman's $\rho$ and $p$)
![](./Results/Plots/Tolerance_variable_Collage_vs_Digital.png)