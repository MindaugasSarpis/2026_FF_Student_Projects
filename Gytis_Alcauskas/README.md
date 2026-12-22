# Planet Sim

An interactive simulation of the Solar System, built from real NASA/JPL data, with a reproducible Python pipeline that measures how accurate it is.

- **Live website:** Created once code is run
- **Video (10-30 s):** [Project_recording.mp4 (23 MB, in the pull request)](https://github.com/MindaugasSarpis/2026_FF_Student_Projects/blob/59dbdb6f33633ce759b9113b27a9dc16cfd8ee1b/Gytis_Alcauskas/recording/Project_recording.mp4)
- **Report (one page):** [docs/REPORT.md]
## How to run

**On your computer** (Python 3.12 or newer):
```
python run_all.py
```
That's the only command. The first time, it creates a private Python environment in `.venv` and installs the exact package versions from `requirements.txt` (about a minute, needs internet). Then it runs steps 1-5 and the 31 automatic checks, and ends with `All done`. Open `website/index.html` to see the result. On a Mac, type `python3`.

The run reproduces every committed result exactly; all settings are in `settings.toml`. Optional: Node.js lets one more check run (it's skipped without it).

**On GitHub:** [Actions tab](../../actions) → *Run project and publish website* → **Run workflow**. GitHub runs the same command, checks the results and publishes the website. The first time, switch on the website in the repository's **Settings → Pages → Source: GitHub Actions**.


## Results so far
*From the offline run included in this folder; regenerate with NASA Horizons data for the final version.*

| Finding | Value |
|---|---|
| Kepler's third law from the simulation | P ∝ a^1.4992 (R² = 0.99999994) |
| Orbital periods vs NASA (Mercury-Mars) | within 0.003 % |
| Energy error over 100 years, Yoshida-4 vs RK4 | 5.7 × 10⁻⁷ (bounded) vs 2.7 × 10⁻⁵ (growing) |
| Measured order of accuracy (leapfrog / RK4 / Yoshida-4) | 2.00 / 4.46 / 4.00 |

Figures are in `results/figures/`, tables in `results/tables/`.
