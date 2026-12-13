"""STEP 4 of 5: draw the figures for your report."""

from planetsim.environment import use_project_python

use_project_python()

import time

from planetsim import figures, run_info
from planetsim.settings import ROOT, load_settings
from planetsim.simulation import Trajectory


def run(settings):
    start = time.perf_counter()
    run_info.require(settings.results_dir / "analysis.json", "step3_analyse.py")
    trajectory = Trajectory.load(
        run_info.require(settings.results_dir / "simulation" / "main_run.npz", "step2_simulate.py"))
    paths = figures.make_figures(settings.results_dir, trajectory)
    print(f"Step 4/5  drew {len(paths)} figures -> {(settings.results_dir / 'figures').relative_to(ROOT)}/")
    run_info.record_step(settings, "step4_make_figures", time.perf_counter() - start)


if __name__ == "__main__":
    run(load_settings())
