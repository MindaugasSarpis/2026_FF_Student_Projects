# Data Sources
This project loads crater and meteorite datasets dynamically in code and caches them locally in `impact_atlas_cache_v3/`.
## Crater Catalogues
- **Moon, Mars, Mercury, and Ceres:** Dedicated survey datasets loaded via Hugging Face (`juliensimon/lunar-craters-robbins`, `juliensimon/mars-craters-robbins`, `juliensimon/mercury-craters-herrick`, and `juliensimon/ceres-craters-dawn`).
- **Earth:** Impact crater inventory from `https://raw.githubusercontent.com/cjwinchester/earth-impact-data/main/earth-impact-craters.csv` (preservation-biased inventory, not a complete survey)[cite: 7].
- **Venus:** Crater catalogues queried from Lunar and Planetary Institute (`https://www.lpi.usra.edu/venus/craters/rel3main.txt`) with fallback to USGS Astrogeology (`https://astropedia.astrogeology.usgs.gov/download/Venus/venuscraters.csv`).
## Meteorite Landings
- **Earth Meteorite Discoveries:** Queried from NASA's meteorite landings endpoints (`https://data.nasa.gov/docs/legacy/meteorite_landings/Meteorite_Landings.csv`) with a Hugging Face fallback (`juliensimon/meteorite-landings`).
