   # Solar System Impact Atlas

## 1. Title and Summary
This project analyzes impact crater catalogues across Solar System bodies (Mercury, Venus, Earth, Moon, Mars, and Ceres) using an interactive Python notebook. It explores how survey completeness, surface geology, diameter cutoff choices, and planetary properties (such as surface gravity and atmospheric pressure) shape observed crater spatial patterns and size distributions.

## 2. Data
Large survey files are not committed to this repository; instead, the notebook downloads datasets programmatically from external sources and caches them locally in `impact_atlas_cache_v3/` using relative paths.

- **Dedicated crater surveys (Hugging Face):** `juliensimon/lunar-craters-robbins` (Moon), `juliensimon/mars-craters-robbins` (Mars), `juliensimon/mercury-craters-herrick` (Mercury), and `juliensimon/ceres-craters-dawn` (Ceres).
- **Earth impact crater inventory:** `https://raw.githubusercontent.com/cjwinchester/earth-impact-data/main/earth-impact-craters.csv` (a preservation-biased inventory rather than a complete survey).
- **Venus crater catalogues:** Lunar and Planetary Institute (`https://www.lpi.usra.edu/venus/craters/rel3main.txt`) with fallback to USGS Astrogeology (`https://astropedia.astrogeology.usgs.gov/download/Venus/venuscraters.csv`).
- **Earth meteorite landings:** NASA endpoints (`https://data.nasa.gov/docs/legacy/meteorite_landings/Meteorite_Landings.csv`) with fallback to `juliensimon/meteorite-landings`.

## 3. How to Run

Run these steps from the `Tomas_Jakubauskas` project folder.

1. Install the required packages:

   ```bash
   pip install -r requirements.txt
   ```

2. Launch the Jupyter notebook:

   ```bash
   jupyter notebook notebooks/Solar_System_Impact_Atlas.ipynb
   ```

3. Select "Run All" to execute all notebook cells.

4. Adjust the interactive controls (Explore, Min D (km), Max D (km), Globe points, Grid bins, and impact scaling inputs) to explore the results.

The required datasets are downloaded automatically during execution and cached locally.

## 4. Results

### Crater size distribution

| Celestial body |Recorded craters|North/South hemisphere count| b (D_min = 2 km) | b (D_min = 40 km) |
|---|---:|---:|---:|---:|
| Mercury | 16862 | 7281/9581 | 0.380 | 2.009 |
| Venus | 942 | 498/444 | 0.432 | 2.554 |
| Earth | 189 | 144/45 | NA | NA |
| Moon | 384277 | 150913/233364 | 1.141 | 2.476 |
| Mars | 385049 | 151320/233729 | 1.138 | 2.475 |
| Ceres | 44593 | 25404/19189 | 1.793 | 2.383 |

- **Survey vs. inventory scale:** Dedicated orbital surveys (Moon, Mars, Mercury, and Ceres) record tens of thousands to over a million craters extending down to sub-kilometer diameters, whereas Earth's inventory contains 189 confirmed structures due to preservation bias (plate tectonics, subduction, erosion, sedimentation, and ocean cover).
- **Spatial heterogeneity and geological age:** Equal-area spatial density grids and $\chi^2$ uniformity tests reject uniform spatial distributions on surveyed worlds ($p \ll 0.001$). High-density zones align with older, unresurfaced crust (such as highlands), while low-density zones reflect younger resurfaced plains (such as maria or lowlands), rather than localized impactor aim.
- **Size distributions and completeness roll-off:** Truncated Pareto power-law fits and Kolmogorov–Smirnov (KS) goodness-of-fit distances across varying minimum diameter cutoffs ($D_{\min}$) expose detection roll-off at smaller diameters: fitted slopes flatten artificially below a survey's completeness threshold and stabilize better at larger diameters ($D \ge 10\text{–}20\text{ km}$).
- **Atmospheric shielding and planetary physics:** Dense atmospheres (such as Venus and Earth) filter out smaller projectiles through atmospheric breakup and ablation, shifting observed crater sizes toward larger diameters compared with airless bodies. Cross-body correlations with gravity and pressure remain exploratory because surface age and resolution also vary independently.

[Power law slopes](results/power_law_slope_stability_for_all_planets.png)
[Earth data](results/Earth_crater_heatmap_and_hemisphere_count.png)
[Moon data](results/Moon_crater_heatmap_and_hemisphere_count.png)
[Mars data](results/Mars_crater_heatmap_and_hemisphere_count.png)
[Mercury data](results/Mercury_crater_heatmap_and_hemisphere_count.png)
[Venus data](results/Venus_crater_heatmap_and_hemisphere_count.png)
[Ceres data](results/Ceres_crater_heatmap_and_hemisphere_count.png)

### Project demonstration

[Watch the interactive notebook demonstration](results/Impact%20crater%20analysis.mp4)
