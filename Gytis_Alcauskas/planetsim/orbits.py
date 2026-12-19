"""Two-body (Keplerian) orbit maths."""

from __future__ import annotations

import numpy as np

from .constants import DAYS_PER_CENTURY, J2000_JD


def wrap_pi(angle):
    return (np.asarray(angle) + np.pi) % (2 * np.pi) - np.pi


def solve_kepler(M, e, tol: float = 1e-14, max_iter: int = 50):
    M = wrap_pi(np.asarray(M, dtype=float))
    e = np.asarray(e, dtype=float)
    E = np.where(e < 0.8, M, np.pi * np.sign(M))
    for _ in range(max_iter):
        delta = (E - e * np.sin(E) - M) / (1.0 - e * np.cos(E))
        E = E - delta
        if np.all(np.abs(delta) < tol):
            return E
    raise RuntimeError("Kepler solver did not converge")


def _rotation(i, Omega, omega):
    cO, sO = np.cos(Omega), np.sin(Omega)
    ci, si = np.cos(i), np.sin(i)
    cw, sw = np.cos(omega), np.sin(omega)
    return np.array([
        [cO * cw - sO * sw * ci, -cO * sw - sO * cw * ci, sO * si],
        [sO * cw + cO * sw * ci, -sO * sw + cO * cw * ci, -cO * si],
        [sw * si, cw * si, ci],
    ])


def state_from_elements(a, e, i, Omega, omega, M, mu):
    E = solve_kepler(M, e)
    cE, sE = np.cos(E), np.sin(E)
    b = a * np.sqrt(1.0 - e * e)
    n = np.sqrt(mu / a ** 3)
    E_dot = n / (1.0 - e * cE)
    r_pf = np.array([a * (cE - e), b * sE, 0.0])
    v_pf = np.array([-a * sE * E_dot, b * cE * E_dot, 0.0])
    R = _rotation(i, Omega, omega)
    return R @ r_pf, R @ v_pf


def elements_from_state(r, v, mu):
    r = np.asarray(r, dtype=float)
    v = np.asarray(v, dtype=float)
    r_norm = np.linalg.norm(r, axis=-1)
    h = np.cross(r, v)
    h_norm = np.linalg.norm(h, axis=-1)
    energy = 0.5 * np.sum(v * v, axis=-1) - mu / r_norm
    a = -mu / (2.0 * energy)
    e_vec = np.cross(v, h) / mu - r / r_norm[..., None]
    e = np.linalg.norm(e_vec, axis=-1)
    i = np.arccos(np.clip(h[..., 2] / h_norm, -1.0, 1.0))

    n_vec = np.stack([-h[..., 1], h[..., 0], np.zeros_like(h[..., 0])], axis=-1)
    Omega = np.arctan2(n_vec[..., 1], n_vec[..., 0])

    def signed_angle(u, w):
        cos_part = np.sum(u * w, axis=-1)
        sin_part = np.sum(np.cross(u, w) * h, axis=-1) / h_norm
        return np.arctan2(sin_part, cos_part)

    omega = signed_angle(n_vec, e_vec)
    nu = signed_angle(e_vec, r)
    E = np.arctan2(np.sqrt(1.0 - e * e) * np.sin(nu), e + np.cos(nu))
    M = E - e * np.sin(E)
    L = wrap_pi(Omega + omega + M)
    return {"a": a, "e": e, "i": i, "Omega": Omega, "omega": omega, "M": M, "L": L}


def jpl_elements_at(row: dict, jd: float) -> dict:
    T = (jd - J2000_JD) / DAYS_PER_CENTURY
    a = row["a_au"] + row["a_au_per_cy"] * T
    e = row["e"] + row["e_per_cy"] * T
    i = np.radians(row["i_deg"] + row["i_deg_per_cy"] * T)
    L = row["L_deg"] + row["L_deg_per_cy"] * T
    varpi = row["varpi_deg"] + row["varpi_deg_per_cy"] * T
    Omega = row["Omega_deg"] + row["Omega_deg_per_cy"] * T
    return {
        "a": a,
        "e": e,
        "i": i,
        "Omega": np.radians(Omega),
        "omega": np.radians(varpi - Omega),
        "M": wrap_pi(np.radians(L - varpi)),
    }
