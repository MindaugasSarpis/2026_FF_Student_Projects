"""Run an N-body integration and compute conserved quantities."""

from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .constants import G
from .integrators import STEPPERS, accelerations


@dataclass
class Trajectory:
    names: list[str]
    masses: np.ndarray
    t_days: np.ndarray
    pos: np.ndarray
    vel: np.ndarray
    integrator: str
    dt_days: float
    wall_seconds: float

    def heliocentric(self) -> tuple[np.ndarray, np.ndarray]:
        return self.pos - self.pos[:, :1, :], self.vel - self.vel[:, :1, :]

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(
            path, names=np.array(self.names), masses=self.masses, t_days=self.t_days,
            pos=self.pos, vel=self.vel, integrator=self.integrator,
            dt_days=self.dt_days, wall_seconds=self.wall_seconds,
        )

    @classmethod
    def load(cls, path: Path) -> "Trajectory":
        d = np.load(path)
        return cls(
            names=[str(n) for n in d["names"]], masses=d["masses"], t_days=d["t_days"],
            pos=d["pos"], vel=d["vel"], integrator=str(d["integrator"]),
            dt_days=float(d["dt_days"]), wall_seconds=float(d["wall_seconds"]),
        )


def integrate(pos0, vel0, masses, integrator: str, dt: float, n_steps: int,
              sample_every: int = 1, names: list[str] | None = None) -> Trajectory:
    step = STEPPERS[integrator]
    masses = np.asarray(masses, dtype=float)
    pos = np.array(pos0, dtype=float)
    vel = np.array(vel0, dtype=float)
    acc = accelerations(pos, masses)

    n_samples = n_steps // sample_every + 1
    out_pos = np.full((n_samples, len(masses), 3), np.nan)
    out_vel = np.full_like(out_pos, np.nan)
    out_pos[0], out_vel[0] = pos, vel

    start = time.perf_counter()
    for k in range(1, n_steps + 1):
        pos, vel, acc = step(pos, vel, acc, masses, dt)
        if k % sample_every == 0:
            if not np.all(np.isfinite(pos)):
                break
            out_pos[k // sample_every] = pos
            out_vel[k // sample_every] = vel
    wall = time.perf_counter() - start

    return Trajectory(
        names=names or [f"body{i}" for i in range(len(masses))],
        masses=masses,
        t_days=np.arange(n_samples) * dt * sample_every,
        pos=out_pos, vel=out_vel, integrator=integrator, dt_days=dt, wall_seconds=wall,
    )


def total_energy(pos, vel, masses) -> np.ndarray:
    pos = np.asarray(pos)
    vel = np.asarray(vel)
    kinetic = 0.5 * np.sum(masses[:, None] * vel ** 2, axis=(-1, -2))
    diff = pos[..., np.newaxis, :, :] - pos[..., :, np.newaxis, :]
    dist = np.linalg.norm(diff, axis=-1)
    iu = np.triu_indices(len(masses), k=1)
    pair_mass = np.outer(masses, masses)[iu]
    potential = -G * np.sum(pair_mass / dist[..., iu[0], iu[1]], axis=-1)
    return kinetic + potential


def angular_momentum(pos, vel, masses) -> np.ndarray:
    return np.sum(masses[:, None] * np.cross(pos, vel), axis=-2)


def to_barycentric(pos, vel, masses):
    m = np.asarray(masses)[:, None]
    m_total = m.sum()
    return pos - (m * pos).sum(0) / m_total, vel - (m * vel).sum(0) / m_total
