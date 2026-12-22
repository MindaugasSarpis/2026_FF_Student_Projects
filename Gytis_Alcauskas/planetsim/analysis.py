"""Measure how good the simulation is, and what it shows (used by step 3)."""

from __future__ import annotations

import csv
from pathlib import Path

import numpy as np

from .constants import AU_KM, DAYS_PER_YEAR, G
from .integrators import FORCE_EVALS_PER_STEP, THEORETICAL_ORDER
from .orbits import elements_from_state
from .simulation import Trajectory, angular_momentum, integrate, total_energy

ARCSEC_PER_RAD = 180.0 / np.pi * 3600.0


def write_csv(path: Path, rows: list[dict]) -> None:
    def tidy(value):
        if isinstance(value, (float, np.floating)):
            return "" if not np.isfinite(value) else f"{float(value):.8g}"
        return "" if value is None else value

    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows({k: tidy(v) for k, v in row.items()} for row in rows)


def loglog_fit(x, y) -> dict:
    lx, ly = np.log10(x), np.log10(y)
    slope, intercept = np.polyfit(lx, ly, 1)
    pred = slope * lx + intercept
    ss_res = np.sum((ly - pred) ** 2)
    ss_tot = np.sum((ly - ly.mean()) ** 2)
    return {"slope": float(slope), "intercept": float(intercept),
            "r2": float(1 - ss_res / ss_tot) if ss_tot > 0 else 1.0}


def conservation(names, masses, pos0, vel0, integrators, dt, years, sample_days=20.0):
    n_steps = int(round(years * DAYS_PER_YEAR / dt))
    every = max(1, int(round(sample_days / dt)))
    E0 = total_energy(pos0, vel0, masses)
    L0 = np.linalg.norm(angular_momentum(pos0, vel0, masses))

    series, summary = {}, []
    for name in integrators:
        tr = integrate(pos0, vel0, masses, name, dt, n_steps, every, names)
        E = total_energy(tr.pos, tr.vel, masses)
        L = np.linalg.norm(angular_momentum(tr.pos, tr.vel, masses), axis=-1)
        dE = np.abs((E - E0) / E0)
        dL = np.abs((L - L0) / L0)
        series[name] = {"t_years": tr.t_days / DAYS_PER_YEAR, "rel_energy_error": dE}
        summary.append({
            "integrator": name,
            "dt_days": dt,
            "years": years,
            "force_evals_per_step": FORCE_EVALS_PER_STEP[name],
            "max_rel_energy_error": float(np.nanmax(dE)),
            "final_rel_energy_error": float(dE[-1]),
            "max_rel_angmom_error": float(np.nanmax(dL)),
        })
    return series, summary


def convergence(names, masses, pos0, vel0, integrators, dts, years):
    dts = sorted(dts)
    total_days = np.ceil(years * DAYS_PER_YEAR / dts[-1]) * dts[-1]
    ref_dt = dts[0] / 8.0
    ref = integrate(pos0, vel0, masses, "rk4", ref_dt, int(round(total_days / ref_dt)), names=names)
    ref_final = ref.pos[-1]

    rows, orders = [], []
    for name in integrators:
        errs = []
        for dt in dts:
            n_steps = int(round(total_days / dt))
            tr = integrate(pos0, vel0, masses, name, dt, n_steps, names=names)
            err_km = float(np.max(np.linalg.norm(tr.pos[-1] - ref_final, axis=-1)) * AU_KM)
            errs.append(err_km)
            rows.append({"integrator": name, "dt_days": dt, "run_days": float(total_days),
                         "force_evals": FORCE_EVALS_PER_STEP[name] * n_steps,
                         "max_position_error_km": err_km})
        errs = np.array(errs)
        use = np.flatnonzero(errs > 1e-3)[:3]
        fit = loglog_fit(np.array(dts)[use], errs[use]) if len(use) >= 2 else {"slope": float("nan")}
        saturated = errs.min() > 0.1 * AU_KM
        orders.append({"integrator": name, "measured_order": round(fit["slope"], 2),
                       "theoretical_order": THEORETICAL_ORDER[name],
                       "note": "saturated: error ~ orbit size, slope not meaningful" if saturated else ""})
    return rows, orders


def longterm_accuracy(names, masses, pos0, vel0, integrators, dt, years):
    total_days = np.floor(years * DAYS_PER_YEAR / dt) * dt
    ref_dt = dt / 8.0
    n_ref = int(round(total_days / ref_dt))
    ref = integrate(pos0, vel0, masses, "rk4", ref_dt, n_ref, n_ref, names)
    rows = []
    for name in integrators:
        n = int(round(total_days / dt))
        tr = integrate(pos0, vel0, masses, name, dt, n, n, names)
        err = np.linalg.norm(tr.pos[-1] - ref.pos[-1], axis=-1) * AU_KM
        worst = int(np.nanargmax(err)) if np.all(np.isfinite(err)) else 0
        rows.append({
            "integrator": name, "dt_days": dt, "years": round(total_days / DAYS_PER_YEAR, 2),
            "force_evals": FORCE_EVALS_PER_STEP[name] * n,
            "max_position_error_km": float(np.nanmax(err)),
            "worst_body": names[worst],
            "earth_position_error_km": float(err[names.index("Earth")]) if "Earth" in names else None,
        })
    return rows


def orbital_elements_series(traj: Trajectory):
    hpos, hvel = traj.heliocentric()
    out = {}
    for k, name in enumerate(traj.names[1:], start=1):
        mu = G * (traj.masses[0] + traj.masses[k])
        out[name] = elements_from_state(hpos[:, k], hvel[:, k], mu)
    return out


def kepler(traj: Trajectory, bodies: dict):
    elements = orbital_elements_series(traj)
    rows = []
    for name, el in elements.items():
        L = np.unwrap(el["L"])
        n, _ = np.polyfit(traj.t_days, L, 1)
        period = 2 * np.pi / n
        known = bodies[name]["known_period_days"]
        rows.append({
            "body": name,
            "a_au": float(np.mean(el["a"])),
            "e": float(np.mean(el["e"])),
            "orbits_simulated": float(traj.t_days[-1] / period),
            "period_sim_days": float(period),
            "period_nasa_days": known,
            "period_error_pct": float(100 * (period - known) / known),
        })
    a = np.array([r["a_au"] for r in rows])
    p_years = np.array([r["period_sim_days"] for r in rows]) / DAYS_PER_YEAR
    fit = loglog_fit(a, p_years)
    fit["expected_slope"] = 1.5
    return rows, fit


def validation(traj: Trajectory, reference: dict, checkpoints_years=(1, 5, 10, 25, 50)):
    hpos, _ = traj.heliocentric()
    series, rows = {}, []
    for k, name in enumerate(traj.names[1:], start=1):
        ref_days, ref_xyz = reference[name]
        idx = np.searchsorted(traj.t_days, ref_days)
        ok = (idx < len(traj.t_days))
        idx, ref_days, ref_xyz = idx[ok], ref_days[ok], ref_xyz[ok]
        if not np.allclose(traj.t_days[idx], ref_days):
            raise ValueError("reference dates do not line up with simulation samples")
        sim = hpos[idx, k]
        cosang = np.sum(sim * ref_xyz, axis=1) / (
            np.linalg.norm(sim, axis=1) * np.linalg.norm(ref_xyz, axis=1))
        ang = np.arccos(np.clip(cosang, -1, 1)) * ARCSEC_PER_RAD
        dist_km = np.linalg.norm(sim - ref_xyz, axis=1) * AU_KM
        series[name] = {"t_years": ref_days / DAYS_PER_YEAR, "angle_arcsec": ang, "distance_km": dist_km}
        for cp in checkpoints_years:
            j = np.argmin(np.abs(ref_days / DAYS_PER_YEAR - cp))
            if abs(ref_days[j] / DAYS_PER_YEAR - cp) < 0.1:
                rows.append({"body": name, "years": cp, "angle_error_arcsec": float(ang[j]),
                             "position_error_km": float(dist_km[j])})
    return series, rows
