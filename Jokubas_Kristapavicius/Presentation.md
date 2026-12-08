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

<!-- RESULTS_END -->"




















<!-- RESULTS_START -->
### Method: `backward`

| Comparison         |   Tolerance (days) | $\Delta E$ mean        | Shuffled $\Delta E$ mean   | Delta_Pallete Spread mean   | Shuffled pallete variance mean   |
|:-------------------|-------------------:|:-----------------------|:---------------------------|:----------------------------|:---------------------------------|
| Film vs Digital    |                 10 | 23.3828 $\pm$ 0.481886 | 27.0831 $\pm$ 2.1581       | 4.54997 $\pm$ 0.171173      | 5.45367 $\pm$ 0.642378           |
| Film vs Digital    |                 30 | 23.7993 $\pm$ 0.384867 | 26.9933 $\pm$ 2.98986      | 4.71125 $\pm$ 0.142143      | 5.41694 $\pm$ 0.815672           |
| Film vs Digital    |                 60 | 24.482 $\pm$ 0.361906  | 27.0492 $\pm$ 3.33645      | 4.83856 $\pm$ 0.132705      | 5.4332 $\pm$ 0.998297            |
| Collage vs Digital |                 10 | 23.9647 $\pm$ 0.827116 | 29.1889 $\pm$ 5.84924      | 8.28254 $\pm$ 0.318817      | 5.06894 $\pm$ 1.70899            |
| Collage vs Digital |                 30 | 24.8001 $\pm$ 0.693256 | 29.1518 $\pm$ 4.63396      | 7.39353 $\pm$ 0.297103      | 4.98605 $\pm$ 1.32335            |
| Collage vs Digital |                 60 | 24.9747 $\pm$ 0.655898 | 29.0248 $\pm$ 4.61199      | 7.46957 $\pm$ 0.287238      | 4.97453 $\pm$ 1.29294            |
| Collage vs Film    |                 10 | 20.3524 $\pm$ 0.752833 | 23.6313 $\pm$ 3.55255      | 5.47738 $\pm$ 0.36387       | 4.39436 $\pm$ 1.20361            |
| Collage vs Film    |                 30 | 20.5912 $\pm$ 0.77283  | 23.5241 $\pm$ 3.25551      | 5.44526 $\pm$ 0.357906      | 4.4019 $\pm$ 1.14659             |
| Collage vs Film    |                 60 | 21.8039 $\pm$ 0.708222 | 23.6699 $\pm$ 2.81993      | 5.18906 $\pm$ 0.315703      | 4.37201 $\pm$ 0.957637           |

### Method: `nearest`

| Comparison         |   Tolerance (days) | $\Delta E$ mean        | Shuffled $\Delta E$ mean   | Delta_Pallete Spread mean   | Shuffled pallete variance mean   |
|:-------------------|-------------------:|:-----------------------|:---------------------------|:----------------------------|:---------------------------------|
| Film vs Digital    |                 10 | 22.6552 $\pm$ 0.423373 | 27.0104 $\pm$ 2.2264       | 4.19836 $\pm$ 0.138557      | 5.41322 $\pm$ 0.59962            |
| Film vs Digital    |                 30 | 25.6499 $\pm$ 0.476916 | 27.0829 $\pm$ 2.87005      | 4.54423 $\pm$ 0.126683      | 5.47289 $\pm$ 0.895209           |
| Film vs Digital    |                 60 | 26.5626 $\pm$ 0.458662 | 27.0336 $\pm$ 3.08311      | 4.66715 $\pm$ 0.11768       | 5.45317 $\pm$ 0.940141           |
| Collage vs Digital |                 10 | 22.0109 $\pm$ 0.862681 | 28.8367 $\pm$ 5.25953      | 4.57348 $\pm$ 0.359617      | 4.93354 $\pm$ 1.36939            |
| Collage vs Digital |                 30 | 24.2989 $\pm$ 0.829696 | 29.0268 $\pm$ 3.93437      | 4.47012 $\pm$ 0.27839       | 4.93435 $\pm$ 1.0575             |
| Collage vs Digital |                 60 | 25.3041 $\pm$ 0.875587 | 29.0458 $\pm$ 3.94747      | 4.50153 $\pm$ 0.270866      | 5.03143 $\pm$ 1.07404            |
| Collage vs Film    |                 10 | 21.7527 $\pm$ 0.937976 | 23.5905 $\pm$ 2.96862      | 3.70954 $\pm$ 0.287976      | 4.39547 $\pm$ 1.09917            |
| Collage vs Film    |                 30 | 22.8862 $\pm$ 0.951084 | 23.6679 $\pm$ 2.90609      | 3.61962 $\pm$ 0.273121      | 4.39165 $\pm$ 1.03705            |
| Collage vs Film    |                 60 | 25.7489 $\pm$ 0.944245 | 23.5697 $\pm$ 2.62804      | 3.73761 $\pm$ 0.244762      | 4.36911 $\pm$ 0.890292           |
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