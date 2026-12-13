"""Gravity and time-stepping schemes for the N-body problem."""

from __future__ import annotations

import numpy as np

from .constants import G


def accelerations(pos: np.ndarray, masses: np.ndarray, g: float = G) -> np.ndarray:
    diff = pos[np.newaxis, :, :] - pos[:, np.newaxis, :]
    dist2 = np.einsum("ijk,ijk->ij", diff, diff)
    np.fill_diagonal(dist2, 1.0)
    inv_d3 = dist2 ** -1.5
    np.fill_diagonal(inv_d3, 0.0)
    return g * np.einsum("ij,ijk->ik", inv_d3 * masses[np.newaxis, :], diff)


def step_euler(pos, vel, acc, masses, dt):
    new_pos = pos + dt * vel
    new_vel = vel + dt * acc
    return new_pos, new_vel, accelerations(new_pos, masses)


def step_leapfrog(pos, vel, acc, masses, dt):
    v_half = vel + 0.5 * dt * acc
    new_pos = pos + dt * v_half
    new_acc = accelerations(new_pos, masses)
    new_vel = v_half + 0.5 * dt * new_acc
    return new_pos, new_vel, new_acc


def step_rk4(pos, vel, acc, masses, dt):
    p2 = pos + 0.5 * dt * vel
    v2 = vel + 0.5 * dt * acc
    a2 = accelerations(p2, masses)

    p3 = pos + 0.5 * dt * v2
    v3 = vel + 0.5 * dt * a2
    a3 = accelerations(p3, masses)

    p4 = pos + dt * v3
    v4 = vel + dt * a3
    a4 = accelerations(p4, masses)

    new_pos = pos + dt / 6.0 * (vel + 2 * v2 + 2 * v3 + v4)
    new_vel = vel + dt / 6.0 * (acc + 2 * a2 + 2 * a3 + a4)
    return new_pos, new_vel, accelerations(new_pos, masses)


_CBRT2 = 2.0 ** (1.0 / 3.0)
_W1 = 1.0 / (2.0 - _CBRT2)
_W0 = -_CBRT2 / (2.0 - _CBRT2)


def step_yoshida4(pos, vel, acc, masses, dt):
    for weight in (_W1, _W0, _W1):
        pos, vel, acc = step_leapfrog(pos, vel, acc, masses, weight * dt)
    return pos, vel, acc


STEPPERS = {
    "euler": step_euler,
    "leapfrog": step_leapfrog,
    "rk4": step_rk4,
    "yoshida4": step_yoshida4,
}

FORCE_EVALS_PER_STEP = {"euler": 1, "leapfrog": 1, "rk4": 4, "yoshida4": 3}
THEORETICAL_ORDER = {"euler": 1, "leapfrog": 2, "rk4": 4, "yoshida4": 4}
