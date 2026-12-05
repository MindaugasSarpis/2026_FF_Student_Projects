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
| Film vs Digital    |                 10 | 23.3828 $\pm$ 0.481886 | 27.0315 $\pm$ 2.14274      | 4.54997 $\pm$ 0.171173      | 5.45009 $\pm$ 0.590559           |
| Film vs Digital    |                 30 | 23.7993 $\pm$ 0.384867 | 27.0954 $\pm$ 2.99851      | 4.71125 $\pm$ 0.142143      | 5.41984 $\pm$ 0.839129           |
| Film vs Digital    |                 60 | 24.482 $\pm$ 0.361906  | 27.1731 $\pm$ 3.38302      | 4.83856 $\pm$ 0.132705      | 5.409 $\pm$ 0.886139             |
| Collage vs Digital |                 10 | 23.9647 $\pm$ 0.827116 | 28.8515 $\pm$ 5.69889      | 8.28254 $\pm$ 0.318817      | 4.9729 $\pm$ 1.64366             |
| Collage vs Digital |                 30 | 24.8001 $\pm$ 0.693256 | 29.0182 $\pm$ 4.83101      | 7.39353 $\pm$ 0.297103      | 5.04048 $\pm$ 1.36201            |
| Collage vs Digital |                 60 | 24.9747 $\pm$ 0.655898 | 29.2494 $\pm$ 4.74156      | 7.46957 $\pm$ 0.287238      | 5.04605 $\pm$ 1.25911            |
| Collage vs Film    |                 10 | 20.3524 $\pm$ 0.752833 | 23.4475 $\pm$ 3.10023      | 5.47738 $\pm$ 0.36387       | 4.41768 $\pm$ 1.19408            |
| Collage vs Film    |                 30 | 20.5912 $\pm$ 0.77283  | 23.5663 $\pm$ 3.29309      | 5.44526 $\pm$ 0.357906      | 4.42172 $\pm$ 1.14161            |
| Collage vs Film    |                 60 | 21.8039 $\pm$ 0.708222 | 23.5319 $\pm$ 2.65164      | 5.18906 $\pm$ 0.315703      | 4.37656 $\pm$ 0.973733           |

### Method: `nearest`

| Comparison         |   Tolerance (days) | $\Delta E$ mean        | Shuffled $\Delta E$ mean   | Delta_Pallete Spread mean   | Shuffled pallete variance mean   |
|:-------------------|-------------------:|:-----------------------|:---------------------------|:----------------------------|:---------------------------------|
| Film vs Digital    |                 10 | 22.6552 $\pm$ 0.423373 | 27.0113 $\pm$ 2.18323      | 4.19836 $\pm$ 0.138557      | 5.43614 $\pm$ 0.649197           |
| Film vs Digital    |                 30 | 25.6499 $\pm$ 0.476916 | 27.0694 $\pm$ 2.80108      | 4.54423 $\pm$ 0.126683      | 5.52297 $\pm$ 0.837747           |
| Film vs Digital    |                 60 | 26.5626 $\pm$ 0.458662 | 27.09 $\pm$ 3.16726        | 4.66715 $\pm$ 0.11768       | 5.43731 $\pm$ 0.935189           |
| Collage vs Digital |                 10 | 22.0109 $\pm$ 0.862681 | 28.7046 $\pm$ 5.13052      | 4.57348 $\pm$ 0.359617      | 5.0128 $\pm$ 1.46738             |
| Collage vs Digital |                 30 | 24.2989 $\pm$ 0.829696 | 29.0604 $\pm$ 3.98585      | 4.47012 $\pm$ 0.27839       | 4.97516 $\pm$ 1.00537            |
| Collage vs Digital |                 60 | 25.3041 $\pm$ 0.875587 | 28.88 $\pm$ 3.82091        | 4.50153 $\pm$ 0.270866      | 4.9829 $\pm$ 1.1066              |
| Collage vs Film    |                 10 | 21.7527 $\pm$ 0.937976 | 23.4867 $\pm$ 3.02935      | 3.70954 $\pm$ 0.287976      | 4.31211 $\pm$ 1.05883            |
| Collage vs Film    |                 30 | 22.8862 $\pm$ 0.951084 | 23.3717 $\pm$ 2.69246      | 3.61962 $\pm$ 0.273121      | 4.37691 $\pm$ 1.0216             |
| Collage vs Film    |                 60 | 25.7489 $\pm$ 0.944245 | 23.5666 $\pm$ 2.67124      | 3.73761 $\pm$ 0.244762      | 4.36212 $\pm$ 0.883654           |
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