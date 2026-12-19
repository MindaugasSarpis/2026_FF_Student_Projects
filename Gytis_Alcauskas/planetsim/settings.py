"""Read settings.toml and check that the values make sense."""

from __future__ import annotations

import hashlib
import json
import tomllib
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

VALID_SOURCES = {"horizons", "elements"}
VALID_INTEGRATORS = {"euler", "leapfrog", "rk4", "yoshida4"}


@dataclass
class Settings:
    source: str
    epoch: str
    bodies: list[str]
    integrator: str
    dt_days: float
    years: float
    sample_days: float
    validation_years: float
    validation_step_days: float
    exp_integrators: list[str]
    conservation_years: float
    conservation_dt_days: float
    convergence_years: float
    convergence_dts: list[float]
    longterm_years: float
    raw: dict = field(repr=False, default_factory=dict)

    @property
    def data_dir(self) -> Path:
        return ROOT / "data"

    @property
    def processed_dir(self) -> Path:
        return ROOT / "data" / "processed"

    @property
    def results_dir(self) -> Path:
        return ROOT / "results"

    @property
    def website_dir(self) -> Path:
        return ROOT / "website"

    def hash(self) -> str:
        blob = json.dumps(self.raw, sort_keys=True).encode()
        return hashlib.sha256(blob).hexdigest()[:12]


def _resolve_epoch(value: str) -> str:
    if value == "today":
        return date.today().isoformat()
    date.fromisoformat(value)
    return value


def load_settings(path: str | Path = ROOT / "settings.toml", **overrides) -> Settings:
    with open(path, "rb") as fh:
        raw = tomllib.load(fh)

    for key, value in overrides.items():
        if value is not None:
            raw.setdefault("data", {})[key] = value

    d, s, v, x = raw["data"], raw["simulation"], raw["validation"], raw["experiments"]
    raw["data"]["epoch"] = _resolve_epoch(d["epoch"])

    settings = Settings(
        source=d["source"],
        epoch=raw["data"]["epoch"],
        bodies=list(d["bodies"]),
        integrator=s["integrator"],
        dt_days=float(s["dt_days"]),
        years=float(s["years"]),
        sample_days=float(s["sample_days"]),
        validation_years=float(v["years"]),
        validation_step_days=float(v["step_days"]),
        exp_integrators=list(x["integrators"]),
        conservation_years=float(x["conservation_years"]),
        conservation_dt_days=float(x["conservation_dt_days"]),
        convergence_years=float(x["convergence_years"]),
        convergence_dts=[float(t) for t in x["convergence_dts"]],
        longterm_years=float(x["longterm_years"]),
        raw=raw,
    )
    _validate(settings)
    return settings


def _validate(settings: Settings) -> None:
    if settings.source not in VALID_SOURCES:
        raise ValueError(f"settings.toml: source must be \"horizons\" or \"elements\", not {settings.source!r}")
    for name in [settings.integrator, *settings.exp_integrators]:
        if name not in VALID_INTEGRATORS:
            raise ValueError(f"settings.toml: unknown integrator {name!r}; choose from {sorted(VALID_INTEGRATORS)}")
    if settings.bodies[0] != "Sun":
        raise ValueError("the first body must be the Sun (it anchors heliocentric output)")

    def _multiple(big: float, small: float) -> bool:
        ratio = big / small
        return abs(ratio - round(ratio)) < 1e-9

    if not _multiple(settings.sample_days, settings.dt_days):
        raise ValueError("simulation.sample_days must be a whole multiple of dt_days")
    if not _multiple(settings.validation_step_days, settings.sample_days):
        raise ValueError("validation.step_days must be a whole multiple of simulation.sample_days")
    if settings.validation_years > settings.years:
        raise ValueError("validation.years cannot exceed simulation.years")
