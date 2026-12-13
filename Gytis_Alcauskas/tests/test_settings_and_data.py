import numpy as np
import pytest

from planetsim import data_sources
from planetsim.settings import ROOT, load_settings


@pytest.fixture(scope="module")
def offline_settings():
    return load_settings(ROOT / "settings.toml", source="elements", epoch="2026-01-01")


def test_reference_data_files_are_complete(offline_settings):
    bodies = data_sources.load_bodies(offline_settings.data_dir)
    table = data_sources.load_elements_table(offline_settings.data_dir)
    for name in offline_settings.bodies:
        assert bodies[name]["mass"] > 0
    for name in offline_settings.bodies[1:]:
        assert name in table
        assert 0 <= table[name]["e"] < 1


def test_elements_source_gives_sensible_solar_system(offline_settings):
    bodies = data_sources.load_bodies(offline_settings.data_dir)
    grid = np.array([0.0, 30.0])
    masses, pos, vel, reference, _ = data_sources._from_elements(offline_settings, bodies, grid)
    assert np.allclose((masses[:, None] * vel).sum(0), 0.0, atol=1e-18)
    earth = offline_settings.bodies.index("Earth")
    assert np.linalg.norm(pos[earth] - pos[0]) == pytest.approx(0.9833, abs=0.001)
    for k, name in enumerate(offline_settings.bodies[1:], start=1):
        helio = pos[k] - pos[0]
        assert np.linalg.norm(reference[name][0] - helio) < 0.02


def test_config_rejects_bad_values(tmp_path):
    text = (ROOT / "settings.toml").read_text(encoding="utf-8").replace('integrator = "yoshida4"', 'integrator = "magic"')
    bad = tmp_path / "bad.toml"
    bad.write_text(text)
    with pytest.raises(ValueError, match="unknown integrator"):
        load_settings(bad)


def test_config_hash_changes_with_settings():
    a = load_settings(ROOT / "settings.toml", source="elements", epoch="2026-01-01")
    b = load_settings(ROOT / "settings.toml", source="elements", epoch="2026-02-01")
    assert a.hash() != b.hash()
