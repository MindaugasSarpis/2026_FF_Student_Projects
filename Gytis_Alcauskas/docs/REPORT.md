# How accurately can a simple gravity simulation reproduce the Solar System?

**Name:** ______ · **Website:** ______ · **Video:** ______ · **Code:** this repository

**Question and answer.** I simulated the Sun and eight planets with Newton's law of gravity alone, to test how well that matches reality and which numerical method to trust. With a fourth-order symplectic integrator and half-day steps, the periods of Mercury to Mars match NASA's within 0.003 %, and Kepler's third law emerges with an exponent of 1.4992 (expected 1.5).

**Data.** Starting positions are JPL's published orbital elements (Standish, valid 1800–2050), with JPL's DE405 masses and NASA fact-sheet periods, kept unchanged in `data/reference/`; step 1 writes tidy tables to `data/processed/`. NASA Horizons downloads stay as received in `data/raw/`.

**Method.** Every body attracts every other (F = Gm₁m₂/r²) and the positions are stepped forward in time. Four integrators ran from the same start; leapfrog, RK4 and Yoshida show orders of accuracy 2.00, 4.46 and 4.00, while Euler is too inaccurate to measure. The main run uses Yoshida's method with 0.5-day steps for 200 years.

<img src="../results/figures/report_figure.png" width="100%" alt="a: energy error of four integrators over 100 years; b: orbital period against orbit size for the eight planets">

*Figure 1. (a) Largest energy error in each year of a 100-year run, 2-day steps. (b) Period against orbit size from the 200-year run, with the fitted line.*

**Results.** Over a century Euler drifts by 19 % and RK4 by 2.7 × 10⁻⁵, while Yoshida 4 stays below 5.7 × 10⁻⁷ (Fig. 1a). After 100 years at 0.5-day steps, Yoshida's worst planet (Mercury) is 0.52 million km from a fine-step reference against 1.32 million km for RK4, with a quarter fewer force calculations. Over one year RK4 wins (285 against 5,150 km), so a short test would have misled. The Kepler fit has R² = 0.99999994 (Fig. 1b); Saturn's −0.16 % period gap, the largest, reflects a roughly 900-year Jupiter–Saturn cycle that 200 years only partly cover. Against JPL's element model, the planets are 3″ (Uranus) to 7′ (Saturn) off after 10 years and at most 52′ after 50.

**Limits.** Moons, relativity and asteroids are left out, and the reference is a smoothed model rated only until 2050, so the comparison measures it as much as the simulation; the next step is NASA's full Horizons ephemeris.

**Reproducibility.** `python run_all.py` sets up the pinned environment, runs all steps and 31 tests, and reproduces every number here (settings `e041685d4830`), as GitHub Actions does on each push.

**References.** Standish, *Keplerian Elements for Approximate Positions of the Major Planets*, JPL · Yoshida 1990, *Phys. Lett. A* 150, 262 · NASA/JPL Horizons · NASA Fact Sheets.
