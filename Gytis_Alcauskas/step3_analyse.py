"""STEP 3 of 5: measure how good the simulation is, and what it shows."""

from planetsim.environment import use_project_python

use_project_python()

import json
import time

from planetsim import __version__, analysis, data_sources, run_info
from planetsim.settings import ROOT, load_settings
from planetsim.simulation import Trajectory
from planetsim.website_export import round_numbers


def run(settings):
    start = time.perf_counter()
    processed = settings.processed_dir
    names, masses, pos, vel = data_sources.load_initial_state(
        run_info.require(processed / "initial_state.csv", "step1_get_data.py"))
    trajectory = Trajectory.load(
        run_info.require(settings.results_dir / "simulation" / "main_run.npz", "step2_simulate.py"))
    bodies = data_sources.load_bodies(settings.data_dir)
    reference = data_sources.load_reference(processed / "reference_ephemeris.csv")
    provenance = json.loads((processed / "provenance.json").read_text(encoding="utf-8"))
    methods = settings.exp_integrators

    energy_series, energy_summary = analysis.conservation(
        names, masses, pos, vel, methods, settings.conservation_dt_days, settings.conservation_years)
    convergence_rows, convergence_orders = analysis.convergence(
        names, masses, pos, vel, methods, settings.convergence_dts, settings.convergence_years)
    longterm_rows = analysis.longterm_accuracy(
        names, masses, pos, vel, [m for m in methods if m != "euler"],
        settings.dt_days, settings.longterm_years)

    kepler_rows, kepler_fit = analysis.kepler(trajectory, bodies)
    validation_series, validation_rows = analysis.validation(trajectory, reference)

    tables = settings.results_dir / "tables"
    analysis.write_csv(tables / "conservation_summary.csv", energy_summary)
    analysis.write_csv(tables / "convergence.csv", convergence_rows)
    analysis.write_csv(tables / "convergence_orders.csv", convergence_orders)
    analysis.write_csv(tables / "longterm_accuracy.csv", longterm_rows)
    analysis.write_csv(tables / "kepler_periods.csv", kepler_rows)
    analysis.write_csv(tables / "kepler_fit.csv", [kepler_fit])
    analysis.write_csv(tables / "validation_checkpoints.csv", validation_rows)

    everything = {
        "meta": {
            "epoch": settings.epoch,
            "source": settings.source,
            "source_label": provenance["source_label"],
            "integrator": settings.integrator,
            "dt_days": settings.dt_days,
            "years": settings.years,
            "settings_hash": settings.hash(),
            "planetsim_version": __version__,
        },
        "conservation": {"summary": energy_summary, "series": energy_series},
        "convergence": {"rows": convergence_rows, "orders": convergence_orders},
        "longterm": longterm_rows,
        "kepler": {"rows": kepler_rows, "fit": kepler_fit},
        "validation": {"rows": validation_rows, "series": validation_series},
    }
    (settings.results_dir / "analysis.json").write_text(json.dumps(round_numbers(everything), indent=1), encoding="utf-8", newline="\n")

    orders = ", ".join(f"{o['integrator']} {o['measured_order']}" for o in convergence_orders)
    print(f"Step 3/5  Kepler's law slope {kepler_fit['slope']:.4f} (expected 1.5); "
          f"measured orders: {orders} -> {tables.relative_to(ROOT)}/")
    run_info.record_step(settings, "step3_analyse", time.perf_counter() - start)


if __name__ == "__main__":
    run(load_settings())
