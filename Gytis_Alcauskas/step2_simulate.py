"""STEP 2 of 5: simulate the Solar System."""

from planetsim.environment import use_project_python

use_project_python()

import time

from planetsim import data_sources, run_info
from planetsim.constants import DAYS_PER_YEAR
from planetsim.settings import ROOT, load_settings
from planetsim.simulation import integrate


def run(settings):
    start = time.perf_counter()
    initial_file = run_info.require(settings.processed_dir / "initial_state.csv", "step1_get_data.py")
    names, masses, positions, velocities = data_sources.load_initial_state(initial_file)

    n_steps = round(settings.years * DAYS_PER_YEAR / settings.dt_days)
    keep_every = round(settings.sample_days / settings.dt_days)
    trajectory = integrate(positions, velocities, masses, settings.integrator,
                           settings.dt_days, n_steps, keep_every, names)

    out_file = settings.results_dir / "simulation" / "main_run.npz"
    trajectory.save(out_file)
    print(f"Step 2/5  simulated {settings.years:g} years ({n_steps:,} steps of {settings.dt_days:g} days, "
          f"{settings.integrator}) in {trajectory.wall_seconds:.1f} s -> {out_file.relative_to(ROOT)}")
    run_info.record_step(settings, "step2_simulate", time.perf_counter() - start)


if __name__ == "__main__":
    run(load_settings())
