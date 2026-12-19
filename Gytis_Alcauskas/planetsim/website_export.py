"""Package the results for the website (used by step 5 -> website/simulation_data.js)."""

from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

from .simulation import Trajectory


def round_numbers(value, sig: int = 6):
    if isinstance(value, dict):
        return {k: round_numbers(v, sig) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [round_numbers(v, sig) for v in value]
    if isinstance(value, np.ndarray):
        return round_numbers(value.tolist(), sig)
    if isinstance(value, (float, np.floating)):
        v = float(value)
        if not math.isfinite(v):
            return None
        return 0.0 if v == 0 else round(v, sig - 1 - int(math.floor(math.log10(abs(v)))))
    return value


def _thin(seq, max_points: int):
    n = len(seq)
    if n <= max_points:
        return list(seq)
    idx = np.unique(np.linspace(0, n - 1, max_points).round().astype(int))
    return [seq[i] for i in idx]


def build_site_data(analysis: dict, traj: Trajectory, initial: tuple, bodies_meta: dict) -> dict:
    names, masses, pos0, vel0 = initial
    hpos, _ = traj.heliocentric()
    kepler_rows = {r["body"]: r for r in analysis["kepler"]["rows"]}

    bodies = []
    orbits = {}
    for k, name in enumerate(names):
        meta = bodies_meta[name]
        row = kepler_rows.get(name, {})
        bodies.append({
            "name": name, "mass": masses[k], "radius_km": meta["radius_km"],
            "a_au": row.get("a_au"), "e": row.get("e"),
            "period_sim_days": row.get("period_sim_days"),
            "period_nasa_days": meta["known_period_days"],
            "period_error_pct": row.get("period_error_pct"),
        })
        if k > 0:
            period = meta["known_period_days"]
            n = min(len(traj.t_days), int(np.searchsorted(traj.t_days, period * 1.01)) + 1)
            orbits[name] = _thin(hpos[:n, k, :2].tolist(), 240)

    def thin_series(series: dict, keys: list[str], max_points=300):
        tkey, ykey = keys
        out = {}
        for name, s in series.items():
            t = np.asarray(s[tkey], dtype=float)
            y = np.asarray(s[ykey], dtype=float)
            ts, ys = [], []
            for chunk in np.array_split(np.arange(len(t)), min(max_points, len(t))):
                if chunk.size == 0 or np.all(np.isnan(y[chunk])):
                    continue
                j = chunk[np.nanargmax(y[chunk])]
                ts.append(t[j]); ys.append(y[j])
            out[name] = {tkey: ts, ykey: ys}
        return out

    return round_numbers({
        "meta": analysis["meta"],
        "bodies": bodies,
        "initial": {"pos": pos0, "vel": vel0},
        "orbits": orbits,
        "analysis": {
            "conservation": {
                "summary": analysis["conservation"]["summary"],
                "series": thin_series(analysis["conservation"]["series"], ["t_years", "rel_energy_error"]),
            },
            "convergence": analysis["convergence"],
            "longterm": analysis["longterm"],
            "kepler": analysis["kepler"],
            "validation": {
                "rows": analysis["validation"]["rows"],
                "series": thin_series(analysis["validation"]["series"], ["t_years", "angle_arcsec"]),
            },
        },
    })


def write_site_data(path: Path, data: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    body = json.dumps(data, separators=(",", ":"))
    path.write_text(
        f"window.SIM_DATA = {body};\n",
        encoding="utf-8", newline="\n",
    )
    return path
