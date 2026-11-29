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
| Comparison         | Direction   |   Tolerance (days) |   $\rho_{\mathbf{colour}}$ |   $p_{\mathbf{colour}}$ |   $\rho_{\mathbf{pallete}}$ |   $p_{\mathbf{pallete}}$ |
|:-------------------|:------------|-------------------:|---------------------------:|------------------------:|----------------------------:|-------------------------:|
| Film vs Digital    | backward    |                 10 |                    -0.166  |                0.000625 |                     0.0739  |                 0.13     |
| Film vs Digital    | nearest     |                 10 |                    -0.108  |                0.00981  |                    -0.00987 |                 0.814    |
| Film vs Digital    | backward    |                 30 |                    -0.114  |                0.00359  |                     0.112   |                 0.00423  |
| Film vs Digital    | nearest     |                 30 |                    -0.0997 |                0.00548  |                    -0.0377  |                 0.294    |
| Film vs Digital    | backward    |                 60 |                    -0.168  |                3.34e-06 |                     0.0697  |                 0.0545   |
| Film vs Digital    | nearest     |                 60 |                    -0.0345 |                0.297    |                    -0.07    |                 0.0342   |
| Collage vs Digital | backward    |                 10 |                    -0.189  |                0.013    |                    -0.128   |                 0.0934   |
| Collage vs Digital | nearest     |                 10 |                    -0.28   |                0.000102 |                    -0.563   |                 4.8e-17  |
| Collage vs Digital | backward    |                 30 |                    -0.236  |                0.00033  |                    -0.00372 |                 0.956    |
| Collage vs Digital | nearest     |                 30 |                    -0.267  |                1.21e-05 |                    -0.548   |                 6.72e-22 |
| Collage vs Digital | backward    |                 60 |                    -0.241  |                0.00014  |                    -0.0496  |                 0.439    |
| Collage vs Digital | nearest     |                 60 |                    -0.262  |                1.1e-05  |                    -0.535   |                 1.09e-21 |
| Collage vs Film    | backward    |                 10 |                    -0.271  |                0.000396 |                    -0.277   |                 0.000288 |
| Collage vs Film    | nearest     |                 10 |                    -0.365  |                4.73e-07 |                    -0.455   |                 1.36e-10 |
| Collage vs Film    | backward    |                 30 |                    -0.21   |                0.00595  |                    -0.267   |                 0.000423 |
| Collage vs Film    | nearest     |                 30 |                    -0.44   |                1.76e-10 |                    -0.379   |                 5.9e-08  |
| Collage vs Film    | backward    |                 60 |                    -0.347  |                4.55e-07 |                    -0.0609  |                 0.39     |
| Collage vs Film    | nearest     |                 60 |                    -0.57   |                3.31e-22 |                    -0.326   |                 2.14e-07 |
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