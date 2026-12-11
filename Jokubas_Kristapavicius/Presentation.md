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
### Method: `backward`

| Comparison         |   Tolerance (days) | $\Delta E$ mean        | Shuffled $\Delta E$ mean   | Delta_Pallete Spread mean   | Shuffled pallete variance mean   |
|:-------------------|-------------------:|:-----------------------|:---------------------------|:----------------------------|:---------------------------------|
| Film vs Digital    |                 10 | 23.3828 $\pm$ 0.481886 | 27.1384 $\pm$ 2.05846      | 4.54997 $\pm$ 0.171173      | 5.43343 $\pm$ 0.610397           |
| Film vs Digital    |                 30 | 23.7993 $\pm$ 0.384867 | 27.0977 $\pm$ 3.00438      | 4.71125 $\pm$ 0.142143      | 5.47864 $\pm$ 0.864572           |
| Film vs Digital    |                 60 | 24.482 $\pm$ 0.361906  | 27.0018 $\pm$ 3.40565      | 4.83856 $\pm$ 0.132705      | 5.35835 $\pm$ 0.854444           |
| Collage vs Digital |                 10 | 23.9647 $\pm$ 0.827116 | 28.8534 $\pm$ 5.69419      | 8.28254 $\pm$ 0.318817      | 5.02662 $\pm$ 1.65123            |
| Collage vs Digital |                 30 | 24.8001 $\pm$ 0.693256 | 29.0635 $\pm$ 4.74058      | 7.39353 $\pm$ 0.297103      | 4.97939 $\pm$ 1.29021            |
| Collage vs Digital |                 60 | 24.9747 $\pm$ 0.655898 | 28.8529 $\pm$ 4.46874      | 7.46957 $\pm$ 0.287238      | 5.03921 $\pm$ 1.29702            |
| Collage vs Film    |                 10 | 20.3524 $\pm$ 0.752833 | 23.5108 $\pm$ 3.36606      | 5.47738 $\pm$ 0.36387       | 4.40102 $\pm$ 1.20297            |
| Collage vs Film    |                 30 | 20.5912 $\pm$ 0.77283  | 23.6618 $\pm$ 3.31762      | 5.44526 $\pm$ 0.357906      | 4.49058 $\pm$ 1.26896            |
| Collage vs Film    |                 60 | 21.8039 $\pm$ 0.708222 | 23.5319 $\pm$ 2.82519      | 5.18906 $\pm$ 0.315703      | 4.35894 $\pm$ 1.00836            |

### Method: `nearest`

| Comparison         |   Tolerance (days) | $\Delta E$ mean        | Shuffled $\Delta E$ mean   | Delta_Pallete Spread mean   | Shuffled pallete variance mean   |
|:-------------------|-------------------:|:-----------------------|:---------------------------|:----------------------------|:---------------------------------|
| Film vs Digital    |                 10 | 22.6552 $\pm$ 0.423373 | 27.1178 $\pm$ 2.09142      | 4.19836 $\pm$ 0.138557      | 5.45595 $\pm$ 0.617649           |
| Film vs Digital    |                 30 | 25.6499 $\pm$ 0.476916 | 27.1211 $\pm$ 2.79756      | 4.54423 $\pm$ 0.126683      | 5.45987 $\pm$ 0.880969           |
| Film vs Digital    |                 60 | 26.5626 $\pm$ 0.458662 | 26.9211 $\pm$ 3.29357      | 4.66715 $\pm$ 0.11768       | 5.47565 $\pm$ 1.0142             |
| Collage vs Digital |                 10 | 22.0109 $\pm$ 0.862681 | 28.9517 $\pm$ 5.3248       | 4.57348 $\pm$ 0.359617      | 4.97011 $\pm$ 1.45835            |
| Collage vs Digital |                 30 | 24.2989 $\pm$ 0.829696 | 28.8754 $\pm$ 3.90954      | 4.47012 $\pm$ 0.27839       | 4.9892 $\pm$ 1.12049             |
| Collage vs Digital |                 60 | 25.3041 $\pm$ 0.875587 | 28.8538 $\pm$ 3.83944      | 4.50153 $\pm$ 0.270866      | 4.98483 $\pm$ 1.08518            |
| Collage vs Film    |                 10 | 21.7527 $\pm$ 0.937976 | 23.57 $\pm$ 3.20417        | 3.70954 $\pm$ 0.287976      | 4.35165 $\pm$ 1.03437            |
| Collage vs Film    |                 30 | 22.8862 $\pm$ 0.951084 | 23.5872 $\pm$ 2.9709       | 3.61962 $\pm$ 0.273121      | 4.34744 $\pm$ 1.01996            |
| Collage vs Film    |                 60 | 25.7489 $\pm$ 0.944245 | 23.751 $\pm$ 2.64117       | 3.73761 $\pm$ 0.244762      | 4.41826 $\pm$ 0.924861           |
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