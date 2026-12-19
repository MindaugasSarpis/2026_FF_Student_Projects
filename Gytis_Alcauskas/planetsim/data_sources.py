"""Where the starting positions come from (used by step 1)."""

from __future__ import annotations

import csv
import json
import math
from datetime import date, timedelta
from pathlib import Path

import numpy as np

from . import nasa_horizons
from .settings import Settings
from .constants import G
from .orbits import jpl_elements_at, state_from_elements
from .simulation import to_barycentric

SOURCE_LABELS = {
    "horizons": "NASA/JPL Horizons ephemeris (DE441), fetched via the Horizons API",
    "elements": "JPL 'Approximate Positions of the Planets' Keplerian elements "
                "(Standish, Table 1, valid 1800-2050)",
}


def jd_from_iso(day: str) -> float:
    return date.fromisoformat(day).toordinal() + 1721424.5


def _read_csv(path: Path) -> list[dict]:
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def load_bodies(data_dir: Path) -> dict[str, dict]:
    out = {}
    for row in _read_csv(data_dir / "reference" / "bodies.csv"):
        out[row["body"]] = {
            "horizons_id": row["horizons_id"],
            "mass": 1.0 / float(row["sun_mass_ratio"]),
            "radius_km": float(row["radius_km"]),
            "known_period_days": float(row["known_period_days"]) if row["known_period_days"] else None,
        }
    return out


def load_elements_table(data_dir: Path) -> dict[str, dict]:
    table = {}
    for row in _read_csv(data_dir / "reference" / "jpl_approx_elements.csv"):
        body = row.pop("body")
        table[body] = {k: float(v) for k, v in row.items()}
    return table


def load_initial_state(path: Path):
    rows = _read_csv(path)
    names = [r["body"] for r in rows]
    masses = np.array([float(r["mass_msun"]) for r in rows])
    pos = np.array([[float(r[k]) for k in ("x_au", "y_au", "z_au")] for r in rows])
    vel = np.array([[float(r[k]) for k in ("vx_au_d", "vy_au_d", "vz_au_d")] for r in rows])
    return names, masses, pos, vel


def load_reference(path: Path) -> dict[str, tuple[np.ndarray, np.ndarray]]:
    out: dict[str, list] = {}
    for r in _read_csv(path):
        out.setdefault(r["body"], []).append(
            [float(r["days_since_epoch"]), float(r["x_au"]), float(r["y_au"]), float(r["z_au"])]
        )
    return {b: (np.array(v)[:, 0], np.array(v)[:, 1:]) for b, v in out.items()}


def _from_elements(settings: Settings, bodies: dict, grid_days: np.ndarray):
    table = load_elements_table(settings.data_dir)
    epoch_jd = jd_from_iso(settings.epoch)
    planets = settings.bodies[1:]
    masses = np.array([bodies[b]["mass"] for b in settings.bodies])

    def orbit_state(body, jd, mu):
        el = jpl_elements_at(table[body], jd)
        return state_from_elements(el["a"], el["e"], el["i"], el["Omega"], el["omega"], el["M"], mu)

    pos = np.zeros((len(settings.bodies), 3))
    vel = np.zeros_like(pos)
    cm_pos, cm_vel, cm_mass = np.zeros(3), np.zeros(3), masses[0]
    for k, body in enumerate(planets, start=1):
        r, v = orbit_state(body, epoch_jd, G * (cm_mass + masses[k]))
        pos[k], vel[k] = cm_pos + r, cm_vel + v
        cm_pos = (cm_mass * cm_pos + masses[k] * pos[k]) / (cm_mass + masses[k])
        cm_vel = (cm_mass * cm_vel + masses[k] * vel[k]) / (cm_mass + masses[k])
        cm_mass += masses[k]
    pos, vel = to_barycentric(pos, vel, masses)

    reference = {
        body: np.array([orbit_state(body, epoch_jd + d, G * (1.0 + bodies[body]["mass"]))[0]
                        for d in grid_days])
        for body in planets
    }
    provenance = {
        "method": "Elements evaluated at the epoch as Jacobi orbits (around the centre of mass "
                  "of all interior bodies), converted to barycentric states. Reference positions "
                  "are JPL's heliocentric elements model at each date.",
        "caveat": "JPL rates these elements for 1800-2050 only; reference dates after 2050 are "
                  "extrapolations. Mean elements are not osculating elements, so a few arc-minutes "
                  "of drift against this reference is expected even for a perfect integrator.",
    }
    return masses, pos, vel, reference, provenance


def _from_horizons(settings: Settings, bodies: dict, grid_days: np.ndarray, refresh: bool):
    cache = settings.data_dir / "raw"
    step = int(round(settings.validation_step_days))
    start = settings.epoch
    stop = (date.fromisoformat(start) + timedelta(days=int(grid_days[-1]) + 1)).isoformat()
    epoch_jd = jd_from_iso(start)

    masses = np.array([bodies[b]["mass"] for b in settings.bodies])
    pos = np.zeros((len(settings.bodies), 3))
    vel = np.zeros_like(pos)
    series = {}
    requests = []
    for k, body in enumerate(settings.bodies):
        record = nasa_horizons.fetch_vectors(bodies[body]["horizons_id"], start, stop, step, cache, refresh)
        rows = nasa_horizons.parse_vectors(record["response"]["result"])
        if not math.isclose(rows[0, 0], epoch_jd, abs_tol=1e-6):
            raise nasa_horizons.HorizonsError(f"{body}: first row JD {rows[0, 0]} != epoch {epoch_jd}")
        pos[k], vel[k] = rows[0, 1:4], rows[0, 4:7]
        series[body] = rows
        rel_cache = nasa_horizons.cache_path(Path("data/raw"), bodies[body]["horizons_id"],
                                        start, stop, step)
        requests.append({"body": body, "url": record["request_url"],
                         "fetched_utc": record["fetched_utc"], "cache_file": str(rel_cache)})

    pos, vel = to_barycentric(pos, vel, masses)

    sun = series["Sun"]
    reference = {}
    for body in settings.bodies[1:]:
        rows = series[body]
        days = rows[:, 0] - epoch_jd
        helio = rows[:, 1:4] - sun[:, 1:4]
        keep = np.isin(np.round(days, 6), np.round(grid_days, 6))
        reference[body] = helio[keep][: len(grid_days)]
    provenance = {"method": "Barycentric state vectors from Horizons; reference positions are "
                            "body minus Sun at each date", "requests": requests}
    return masses, pos, vel, reference, provenance


def prepare(settings: Settings, refresh: bool = False) -> Path:
    bodies = load_bodies(settings.data_dir)
    missing = [b for b in settings.bodies if b not in bodies]
    if missing:
        raise ValueError(f"bodies not in data/reference/bodies.csv: {missing}")

    n_ref = int(round(settings.validation_years * 365.25 / settings.validation_step_days)) + 1
    grid_days = np.arange(n_ref) * settings.validation_step_days

    if settings.source == "horizons":
        masses, pos, vel, reference, prov = _from_horizons(settings, bodies, grid_days, refresh)
    else:
        masses, pos, vel, reference, prov = _from_elements(settings, bodies, grid_days)

    out = settings.data_dir / "processed"
    out.mkdir(parents=True, exist_ok=True)

    with open(out / "initial_state.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["body", "mass_msun", "x_au", "y_au", "z_au", "vx_au_d", "vy_au_d", "vz_au_d"])
        for name, m, p, v in zip(settings.bodies, masses, pos, vel):
            w.writerow([name, repr(float(m)), *[repr(float(x)) for x in (*p, *v)]])

    epoch_jd = jd_from_iso(settings.epoch)
    with open(out / "reference_ephemeris.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["body", "jd_tdb", "days_since_epoch", "x_au", "y_au", "z_au"])
        for body, xyz in reference.items():
            for d, p in zip(grid_days[: len(xyz)], xyz):
                w.writerow([body, f"{epoch_jd + d:.6f}", f"{d:g}", *[repr(float(x)) for x in p]])

    provenance = {
        "source": settings.source,
        "source_label": SOURCE_LABELS[settings.source],
        "epoch": settings.epoch,
        "epoch_jd_tdb": epoch_jd,
        "frame": "ecliptic and equinox of J2000; origin = Solar System barycentre (initial state), "
                 "Sun (reference ephemeris)",
        "units": {"length": "AU", "time": "day (TDB)", "mass": "solar masses"},
        "bodies": settings.bodies,
        "validation_grid": {"years": settings.validation_years, "step_days": settings.validation_step_days},
        "settings_hash": settings.hash(),
        **prov,
    }
    (out / "provenance.json").write_text(json.dumps(provenance, indent=2), encoding="utf-8", newline="\n")
    return out
