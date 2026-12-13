import numpy as np
import pytest

from planetsim.constants import G
from planetsim.integrators import STEPPERS, accelerations
from planetsim.simulation import angular_momentum, integrate, to_barycentric, total_energy


def two_body(a=1.0, m=1e-3):
    masses = np.array([1.0, m])
    pos = np.array([[0.0, 0.0, 0.0], [a, 0.0, 0.0]])
    vel = np.array([[0.0, 0.0, 0.0], [0.0, np.sqrt(G * (1.0 + m) / a), 0.0]])
    pos, vel = to_barycentric(pos, vel, masses)
    period = 2 * np.pi * np.sqrt(a ** 3 / (G * (1.0 + m)))
    return masses, pos, vel, period


def test_newtons_third_law():
    rng = np.random.default_rng(0)
    pos = rng.normal(size=(6, 3))
    masses = rng.uniform(0.1, 1.0, size=6)
    acc = accelerations(pos, masses)
    assert np.allclose((masses[:, None] * acc).sum(0), 0.0, atol=1e-15)


@pytest.mark.parametrize("name,tol", [("leapfrog", 1e-3), ("rk4", 1e-6), ("yoshida4", 1e-6)])
def test_returns_after_one_period(name, tol):
    masses, pos, vel, period = two_body()
    n = 2000
    tr = integrate(pos, vel, masses, name, period / n, n, sample_every=n)
    assert np.linalg.norm(tr.pos[-1] - pos) < tol


def test_symplectic_energy_is_bounded():
    masses, pos, vel, period = two_body()
    pos[1] *= 1.1
    E0 = total_energy(pos, vel, masses)
    tr = integrate(pos, vel, masses, "yoshida4", period / 200, 200 * 50, sample_every=50)
    dE = np.abs((total_energy(tr.pos, tr.vel, masses) - E0) / E0)
    assert dE.max() < 1e-7
    assert dE[-40:].max() < 2 * dE[:40].max() + 1e-15


@pytest.mark.parametrize("name", list(STEPPERS))
def test_momentum_and_angular_momentum_conserved(name):
    masses, pos, vel, period = two_body()
    L0 = angular_momentum(pos, vel, masses)
    tr = integrate(pos, vel, masses, name, period / 500, 500, sample_every=500)
    momentum = (masses[:, None] * tr.vel[-1]).sum(0)
    assert np.allclose(momentum, 0.0, atol=1e-15)
    if name != "euler":
        assert np.allclose(angular_momentum(tr.pos[-1], tr.vel[-1], masses), L0, rtol=1e-6)


@pytest.mark.parametrize("name,order", [("leapfrog", 2), ("rk4", 4), ("yoshida4", 4)])
def test_measured_order_of_accuracy(name, order):
    masses, pos, vel, period = two_body()
    pos[1] *= 1.2
    errors = []
    for n in (200, 400):
        tr = integrate(pos, vel, masses, name, period / n, n, sample_every=n)
        exact = integrate(pos, vel, masses, "rk4", period / 6400, 6400, sample_every=6400)
        errors.append(np.linalg.norm(tr.pos[-1] - exact.pos[-1]))
    measured = np.log2(errors[0] / errors[1])
    assert measured == pytest.approx(order, abs=0.4)
