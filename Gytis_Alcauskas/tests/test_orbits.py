import numpy as np
import pytest

from planetsim.constants import G
from planetsim.data_sources import jd_from_iso
from planetsim.orbits import elements_from_state, solve_kepler, state_from_elements, wrap_pi


@pytest.mark.parametrize("e", [0.0, 0.0167, 0.2056, 0.6, 0.95])
def test_solve_kepler_satisfies_equation(e):
    M = np.linspace(-np.pi, np.pi, 201)
    E = solve_kepler(M, e)
    assert np.allclose(E - e * np.sin(E), wrap_pi(M), atol=1e-12)


def test_circular_orbit_speed():
    mu = G
    r, v = state_from_elements(a=2.0, e=0.0, i=0.0, Omega=0.0, omega=0.0, M=0.3, mu=mu)
    assert np.linalg.norm(r) == pytest.approx(2.0)
    assert np.linalg.norm(v) == pytest.approx(np.sqrt(mu / 2.0))
    assert np.dot(r, v) == pytest.approx(0.0, abs=1e-15)


@pytest.mark.parametrize("a,e,i,Omega,omega,M", [
    (0.387, 0.2056, np.radians(7.0), np.radians(48.3), np.radians(29.1), 1.0),
    (5.2, 0.048, np.radians(1.3), np.radians(100.5), np.radians(-85.7), -2.0),
    (30.1, 0.0086, np.radians(1.77), np.radians(131.8), np.radians(-86.8), 3.0),
])
def test_elements_roundtrip(a, e, i, Omega, omega, M):
    mu = G * 1.001
    r, v = state_from_elements(a, e, i, Omega, omega, M, mu)
    el = elements_from_state(r, v, mu)
    assert el["a"] == pytest.approx(a, rel=1e-10)
    assert el["e"] == pytest.approx(e, rel=1e-8)
    assert el["i"] == pytest.approx(i, rel=1e-10)
    assert wrap_pi(el["Omega"] - Omega) == pytest.approx(0, abs=1e-9)
    assert wrap_pi(el["omega"] - omega) == pytest.approx(0, abs=1e-7)
    assert wrap_pi(el["M"] - M) == pytest.approx(0, abs=1e-7)


def test_julian_date():
    assert jd_from_iso("2000-01-01") == 2451544.5
    assert jd_from_iso("2026-01-01") == 2461041.5
