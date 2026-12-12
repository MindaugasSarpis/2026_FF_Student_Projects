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
Run these steps in order from the project folder:

1. Install the required packages:
   ```bash
   pip install -r requirements.txt
   ```
2. Open the notebook in `notebooks/` (for example, `notebooks/Solar_System_Impact_Atlas_v4.ipynb`) in Jupyter or VS Code and run all cells from top to bottom.
3. Adjust the interactive controls (**Explore**, **Min D (km)**, **Max D (km)**, **Globe points**, **Grid bins**, and impact scaling inputs) to inspect each tab; optionally run the final cell if you want the separate Earth meteorite landing map.

## 4. Results

- **Survey vs. inventory scale:** Dedicated orbital surveys (Moon, Mars, Mercury, and Ceres) record tens of thousands to over a million craters extending down to sub-kilometer diameters, whereas Earth's inventory contains ~200 confirmed structures due to preservation bias (plate tectonics, subduction, erosion, sedimentation, and ocean cover).
- **Spatial heterogeneity and geological age:** Equal-area spatial density grids and $\chi^2$ uniformity tests reject uniform spatial distributions on surveyed worlds ($p \ll 0.001$). High-density zones align with older, unresurfaced crust (such as highlands), while low-density zones reflect younger resurfaced plains (such as maria or lowlands), rather than localized impactor aim.
- **Size distributions and completeness roll-off:** Truncated Pareto power-law fits and Kolmogorov–Smirnov (KS) goodness-of-fit distances across varying minimum diameter cutoffs ($D_{\min}$) expose detection roll-off at smaller diameters: fitted slopes flatten artificially below a survey's completeness threshold and stabilize better at larger diameters ($D \ge 10\text{–}20\text{ km}$).
- **Atmospheric shielding and planetary physics:** Dense atmospheres (such as Venus and Earth) filter out smaller projectiles through atmospheric breakup and ablation, shifting observed crater sizes toward larger diameters compared with airless bodies. Cross-body correlations with gravity and pressure remain exploratory because surface age and resolution also vary independently.


Just update the exact notebook filename in step 2 if yours has a different name in `notebooks/`, and add links to any specific files you saved in `results/`[cite: 9, 10, 11].
