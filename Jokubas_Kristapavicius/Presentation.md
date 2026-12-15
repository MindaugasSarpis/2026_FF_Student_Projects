---
marp: true
title: Statistical Approach to Comparing Mediums
theme: default
size: 16:9
paginate: true
math: mathjax
style: |
  section {
    font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
    font-size: 24px;
    padding: 40px 55px;
    justify-content: flex-start;
  }
  h1 { font-size: 1.65em; color: #1e293b; margin-bottom: 0.4em; }
  h2 { font-size: 1.3em; color: #1e293b; margin-bottom: 0.35em; }
  h3 { font-size: 1.05em; color: #475569; margin-bottom: 0.3em; }
  table {
    font-size: 0.62em;
    width: 100%;
    border-collapse: collapse;
  }
  th, td {
    padding: 6px 10px;
  }
  img[alt~="center"] {
    display: block;
    margin: 0 auto;
  }

--- 
# About / Hypothesis
This particular project attempts to quantify one medium's influence on the other.
For example: Can digital photo one takes almost every day influence their paintings?
- **Choose criteria**: Colour
- **Hypothesis**: The colours captured on photographic medium influences the colours of other medium.

Investigated Categories:
---
- Digital Photography (phone, DSLR, etc)
- Film (analogue photography, SLR and so on)
- Collage (analogue photoshop)
---
## Quantify Colour 
Colour can be simply treated as a vector $\vec{r}_{RGB} = \left(R,G,B\right)$
Picture is essential composed of vectors $\vec{p} = \left[\vec{r}_{xy},\vec{r}_{RGB}\right]$.
- Dominant colours
    1. Flatten the picture
    2. K-cluster to find 3 dominant colours (TSNE library in python)
- Palette spread
    1. Find dominant colours in the picture
    2. Compute the average $\mathrm{\Delta E}$ 
---
![**Left**](Results/Showcase_Pairs/Dominant_Colour_Example_2.png)
---
## Quantify Difference Between Pictures
Distance between colours is essentially vectorial distance $\left| \vec{r}_{1,RGB} - \vec{r}_{2,RGB}\right| $
**Criteria**
- Picture's internal palette spread --> Compare such internal spreads between the pictures
- Matching and comparing closest (in terms of distance $\Delta E$) 3 dominant colours between the picture and then producing $\Delta \bar{E}$ between the pictures.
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
- direction: Backwards compares target data point with previous data point in reference
- direction: Nearest compares target data point with nearest data point in reference
- tolerance: largest time interval allowed to compare
---
## Results (Ugly Table)

<!-- RESULTS_START -->
### Method: `backward`

| Comparison         |   Tolerance (days) | $\Delta E$ mean        | Shuffled $\Delta E$ mean   | Delta_Pallete Spread mean   | Shuffled pallete variance mean   |
|:-------------------|-------------------:|:-----------------------|:---------------------------|:----------------------------|:---------------------------------|
| Film vs Digital    |                 10 | 23.3828 $\pm$ 0.481886 | 27.0463 $\pm$ 2.12652      | 4.54997 $\pm$ 0.171173      | 5.44159 $\pm$ 0.633073           |
| Film vs Digital    |                 30 | 23.7993 $\pm$ 0.384867 | 26.992 $\pm$ 3.03506       | 4.71125 $\pm$ 0.142143      | 5.44477 $\pm$ 0.816024           |
| Film vs Digital    |                 60 | 24.482 $\pm$ 0.361906  | 27.0762 $\pm$ 3.42308      | 4.83856 $\pm$ 0.132705      | 5.43233 $\pm$ 0.984795           |
| Collage vs Digital |                 10 | 23.9647 $\pm$ 0.827116 | 28.9429 $\pm$ 5.67791      | 8.28254 $\pm$ 0.318817      | 5.13275 $\pm$ 1.68583            |
| Collage vs Digital |                 30 | 24.8001 $\pm$ 0.693256 | 28.9931 $\pm$ 4.78059      | 7.39353 $\pm$ 0.297103      | 4.96568 $\pm$ 1.18829            |
| Collage vs Digital |                 60 | 24.9747 $\pm$ 0.655898 | 29.2065 $\pm$ 4.58631      | 7.46957 $\pm$ 0.287238      | 4.96858 $\pm$ 1.18367            |
| Collage vs Film    |                 10 | 20.3524 $\pm$ 0.752833 | 23.5486 $\pm$ 3.39515      | 5.47738 $\pm$ 0.36387       | 4.38882 $\pm$ 1.21596            |
| Collage vs Film    |                 30 | 20.5912 $\pm$ 0.77283  | 23.7241 $\pm$ 3.39918      | 5.44526 $\pm$ 0.357906      | 4.37053 $\pm$ 1.18589            |
| Collage vs Film    |                 60 | 21.8039 $\pm$ 0.708222 | 23.6141 $\pm$ 2.89607      | 5.18906 $\pm$ 0.315703      | 4.39049 $\pm$ 0.976418           |

### Method: `nearest`

| Comparison         |   Tolerance (days) | $\Delta E$ mean        | Shuffled $\Delta E$ mean   | Delta_Pallete Spread mean   | Shuffled pallete variance mean   |
|:-------------------|-------------------:|:-----------------------|:---------------------------|:----------------------------|:---------------------------------|
| Film vs Digital    |                 10 | 22.6552 $\pm$ 0.423373 | 27.0904 $\pm$ 2.27947      | 4.19836 $\pm$ 0.138557      | 5.4229 $\pm$ 0.602745            |
| Film vs Digital    |                 30 | 25.6499 $\pm$ 0.476916 | 27.0097 $\pm$ 2.8413       | 4.54423 $\pm$ 0.126683      | 5.4275 $\pm$ 0.796213            |
| Film vs Digital    |                 60 | 26.5626 $\pm$ 0.458662 | 27.0408 $\pm$ 3.30404      | 4.66715 $\pm$ 0.11768       | 5.41376 $\pm$ 0.900343           |
| Collage vs Digital |                 10 | 22.0109 $\pm$ 0.862681 | 28.6934 $\pm$ 4.86469      | 4.57348 $\pm$ 0.359617      | 4.94778 $\pm$ 1.39476            |
| Collage vs Digital |                 30 | 24.2989 $\pm$ 0.829696 | 28.9143 $\pm$ 3.90581      | 4.47012 $\pm$ 0.27839       | 4.9344 $\pm$ 1.07539             |
| Collage vs Digital |                 60 | 25.3041 $\pm$ 0.875587 | 28.8187 $\pm$ 3.7555       | 4.50153 $\pm$ 0.270866      | 4.96261 $\pm$ 1.04027            |
| Collage vs Film    |                 10 | 21.7527 $\pm$ 0.937976 | 23.6027 $\pm$ 3.08808      | 3.70954 $\pm$ 0.287976      | 4.42227 $\pm$ 1.08986            |
| Collage vs Film    |                 30 | 22.8862 $\pm$ 0.951084 | 23.4402 $\pm$ 2.80261      | 3.61962 $\pm$ 0.273121      | 4.35549 $\pm$ 1.0325             |
| Collage vs Film    |                 60 | 25.7489 $\pm$ 0.944245 | 23.5253 $\pm$ 2.40095      | 3.73761 $\pm$ 0.244762      | 4.36652 $\pm$ 0.905364           |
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
## Monte Carlo Approach
Figure out whether the temporal relationship even exists
1. Picture has 3 params: Data, dominant colours, palette spread
2. Attach the pair of dominant colours and palette spread to another date (on large scale, randomly)
3. Run the analysis again and calculate the received mean ($\mathrm{\Delta E}$ and $\mathrm{Palette\space spread}$)
4. Repeat 2. -> 3. 1000 times
5. Calculate the mean of means 

If original mean deviates significantly from the mean of means --> the original data arrangement is special i.e suggests relationship

---
## Results(Monte Carlo Graphs)
![](./Results/Plots/Monte_Carlo_Collage_vs_Digital_tolerance_10_days.png)

---
![](Results/Plots/Monte_Carlo_Collage_vs_Film_tolerance_10_days.png)

---

![](Results/Plots/Monte_Carlo_Film_vs_Digital_tolerance_10_days.png)

---
# Conclusion
- Inconclusive for `Collage vs _` due to the method
- Film and Digital has temporal relationship but not necessarily for one "inspires" the other 

---
# Possible (if i would continue) methods
![](Results/Plots/UMAP_Perspective.png)