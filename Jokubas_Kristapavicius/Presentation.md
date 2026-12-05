---
marp: true
title: Statistical Approach to Comparing Mediums 
--- 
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
| Film vs Digital    | backward    |                 10 |           23.3828 |                    0.481886 |                     4.54997 |                                   0.171173 |                   1000 |                    27.0444 |                              2.09699 |                          5.46496 |                                   0.620513 |
| Film vs Digital    | nearest     |                 10 |           22.6552 |                    0.423373 |                     4.19836 |                                   0.138557 |                   1000 |                    27.2467 |                              2.29868 |                          5.47378 |                                   0.614115 |
| Film vs Digital    | backward    |                 30 |           23.7993 |                    0.384867 |                     4.71125 |                                   0.142143 |                   1000 |                    26.959  |                              2.94082 |                          5.47147 |                                   0.900947 |
| Film vs Digital    | nearest     |                 30 |           25.6499 |                    0.476916 |                     4.54423 |                                   0.126683 |                   1000 |                    26.9827 |                              2.83912 |                          5.43989 |                                   0.837805 |
| Film vs Digital    | backward    |                 60 |           24.482  |                    0.361906 |                     4.83856 |                                   0.132705 |                   1000 |                    27.0787 |                              3.50183 |                          5.45592 |                                   0.969948 |
| Film vs Digital    | nearest     |                 60 |           26.5626 |                    0.458662 |                     4.66715 |                                   0.11768  |                   1000 |                    26.946  |                              3.19537 |                          5.41155 |                                   0.930953 |
| Collage vs Digital | backward    |                 10 |           23.9647 |                    0.827116 |                     8.28254 |                                   0.318817 |                   1000 |                    28.9072 |                              5.86501 |                          4.98796 |                                   1.6175   |
| Collage vs Digital | nearest     |                 10 |           22.0109 |                    0.862681 |                     4.57348 |                                   0.359617 |                   1000 |                    29.1393 |                              5.17962 |                          5.14414 |                                   1.60995  |
| Collage vs Digital | backward    |                 30 |           24.8001 |                    0.693256 |                     7.39353 |                                   0.297103 |                   1000 |                    28.9368 |                              4.60019 |                          4.90056 |                                   1.26471  |
| Collage vs Digital | nearest     |                 30 |           24.2989 |                    0.829696 |                     4.47012 |                                   0.27839  |                   1000 |                    28.863  |                              3.79033 |                          4.96118 |                                   1.06476  |
| Collage vs Digital | backward    |                 60 |           24.9747 |                    0.655898 |                     7.46957 |                                   0.287238 |                   1000 |                    28.815  |                              4.56134 |                          5.01717 |                                   1.22676  |
| Collage vs Digital | nearest     |                 60 |           25.3041 |                    0.875587 |                     4.50153 |                                   0.270866 |                   1000 |                    28.8686 |                              3.67227 |                          4.95235 |                                   1.00004  |
| Collage vs Film    | backward    |                 10 |           20.3524 |                    0.752833 |                     5.47738 |                                   0.36387  |                   1000 |                    23.5502 |                              3.25854 |                          4.40468 |                                   1.13318  |
| Collage vs Film    | nearest     |                 10 |           21.7527 |                    0.937976 |                     3.70954 |                                   0.287976 |                   1000 |                    23.5686 |                              2.97451 |                          4.35659 |                                   1.00221  |
| Collage vs Film    | backward    |                 30 |           20.5912 |                    0.77283  |                     5.44526 |                                   0.357906 |                   1000 |                    23.4733 |                              3.09792 |                          4.37823 |                                   1.11135  |
| Collage vs Film    | nearest     |                 30 |           22.8862 |                    0.951084 |                     3.61962 |                                   0.273121 |                   1000 |                    23.6213 |                              3.02114 |                          4.3812  |                                   1.03355  |
| Collage vs Film    | backward    |                 60 |           21.8039 |                    0.708222 |                     5.18906 |                                   0.315703 |                   1000 |                    23.6475 |                              2.94738 |                          4.40954 |                                   1.06176  |
| Collage vs Film    | nearest     |                 60 |           25.7489 |                    0.944245 |                     3.73761 |                                   0.244762 |                   1000 |                    23.467  |                              2.43741 |                          4.32456 |                                   0.829391 |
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
## Results(Monte Carlo Graphs)
![](./Results/Plots/Tolerance_variable_Collage_vs_Digital.png)