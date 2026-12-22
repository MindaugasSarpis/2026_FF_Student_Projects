"""STEP 5 of 5: hand the results to the website."""

from planetsim.environment import use_project_python

use_project_python()

import json
import time

from planetsim import data_sources, run_info, website_export
from planetsim.settings import ROOT, load_settings
from planetsim.simulation import Trajectory


def run(settings):
    start = time.perf_counter()
    results = json.loads(run_info.require(settings.results_dir / "analysis.json", "step3_analyse.py").read_text(encoding="utf-8"))
    trajectory = Trajectory.load(
        run_info.require(settings.results_dir / "simulation" / "main_run.npz", "step2_simulate.py"))
    initial = data_sources.load_initial_state(settings.processed_dir / "initial_state.csv")
    bodies = data_sources.load_bodies(settings.data_dir)

    site_data = website_export.build_site_data(results, trajectory, initial, bodies)
    out_file = website_export.write_site_data(settings.website_dir / "simulation_data.js", site_data)
    print(f"Step 5/5  wrote {out_file.relative_to(ROOT)} ({out_file.stat().st_size / 1024:.0f} kB)")
    run_info.record_step(settings, "step5_build_website_data", time.perf_counter() - start)


if __name__ == "__main__":
    run(load_settings())
