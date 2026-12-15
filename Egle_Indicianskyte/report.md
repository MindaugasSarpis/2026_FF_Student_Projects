# Most Challenging Sightseeing Walks in Vilnius

**Eglė Indičianskytė** · Best Research and Data Analysis Practices from CERN, Vilnius University, 2026

## Question

Vilnius Old Town is flat, but many famous viewpoints (Gediminas Hill, the Three Crosses, Tauras Hill) are on steep ground. How physically demanding is a sightseeing walk in Vilnius, and which route between well-known sights is the hardest?

## Data and tools

I built a Streamlit route tool (`src/freehand.py`) where I draw a route freehand on a map or find one between places. It computes distance, elevation profile, total climb, estimated time and energy, and exports each route as GeoJSON. Using it, I created 10 walking routes in four categories: Hilly / Trail, Urban, Riverside and Park / Forest. Elevation comes from a public ~30 m terrain model sampled at up to 60 points per route.

## Method

The notebook (`notebooks/analysis.ipynb`) smooths each elevation profile with a 3-point median, then measures total climb, descent and climb per km. Descent counts at 0.3 of a metre of climb. The challenge score (0–100, relative to this set of routes) combines distance (0.25), effective load (0.40) and load per km (0.35). Because the weights are my own choice, I recompute the ranking under six alternative weightings to test its stability.

## Results

| Rank | Route | Distance (km) | Climb (m) | Score |
| :--- | :--- | ---: | ---: | ---: |
| 1 | Vingis Park Loop | 5.3 | 96 | 68.9 |
| 2 | Hill to Hill | 1.2 | 101 | 66.6 |
| 3 | Sakuros Tauras Gediminas | 3.7 | 88 | 58.6 |
| 4 | Three Crosses | 0.6 | 77 | 58.5 |

- **Hardest walk:** Vingis Park Loop, which combines the longest distance with a large climb. Its lead over Hill to Hill (2.3 points) is small, and #3 and #4 are effectively tied, so these should be read as near-ties.
- **Climb drives the ranking:** the four highest scores belong to the four routes with the most climb, whether short or long (Spearman ρ with score: 0.98 for climb, 0.14 for distance). This is partly built into the score, so it holds *as defined here*.
- **Route type:** Hilly / Trail is hardest (4 routes, mean score 56.8), ahead of Riverside (26.7) and Urban (21.9). Park / Forest has one route and cannot be compared.
- **Stability:** the ranking is almost unchanged when descent weighting changes (ρ = 0.99) but depends strongly on the weighting family: ρ = 0.67 for steepness only and 0.14 for distance only. Sakuros Tauras Gediminas is the most consistent route (#3 or #4 in every scenario).
- **For visitors:** Old Town Spine and Vilnia River Path are easy; Neris Embankment and Grand Old Town Loop are long but gentle; the top four need good shoes and some fitness.

## Limitations

The sample is small and hand-picked, with overlapping routes. The terrain model is coarse, and smoothing lowers measured climb (Vingis: 159 m in the app, 96 m after smoothing). Maximum grades of up to 170% are sampling artifacts and are not used in the score. Calories ignore slope (Spearman ρ with distance = 1.00), so they are excluded. Weights, descent weight and category labels are judgement calls, and scores are relative.

## Reproducibility

Code, data, results, a README with run instructions and a demo screen recording are in `Egle_Indicianskyte/` of the course repository. The notebook reads only the saved GeoJSON files with relative paths and reproduces every table and figure in `results/`.