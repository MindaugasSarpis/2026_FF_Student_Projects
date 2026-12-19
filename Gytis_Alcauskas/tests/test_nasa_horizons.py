import json
from pathlib import Path

import numpy as np
import pytest

from planetsim import nasa_horizons

FIXTURE = Path(__file__).parent / "fixtures" / "horizons_sample.json"


def test_build_params_are_quoted_and_barycentric():
    p = nasa_horizons.build_params("3", "2026-01-01", "2026-03-01", 30)
    assert p["COMMAND"] == "'3'"
    assert p["CENTER"] == "'500@0'"
    assert p["STEP_SIZE"] == "'30 d'"
    assert p["OUT_UNITS"] == "'AU-D'"
    assert p["format"] == "json"


def test_parse_vectors_fixture():
    payload = json.loads(FIXTURE.read_text(encoding="utf-8"))
    rows = nasa_horizons.parse_vectors(payload["result"])
    assert rows.shape == (3, 7)
    assert rows[0, 0] == 2461041.5
    assert np.allclose(np.diff(rows[:, 0]), 30.0)
    assert np.linalg.norm(rows[0, 1:4]) == pytest.approx(0.98, abs=0.03)
    assert np.linalg.norm(rows[0, 4:7]) == pytest.approx(0.0172, abs=0.001)


def test_parse_vectors_reports_horizons_error_text():
    with pytest.raises(nasa_horizons.HorizonsError, match="No \\$\\$SOE"):
        nasa_horizons.parse_vectors("Cannot interpret date. Type \"?!\" for help.")


def test_fetch_uses_cache_without_network(tmp_path, monkeypatch):
    def no_network(*args, **kwargs):
        raise AssertionError("network should not be used when a cache file exists")

    monkeypatch.setattr(nasa_horizons, "urlopen", no_network)
    cached = {"request_url": "x", "fetched_utc": "2026-01-01T00:00:00+00:00",
              "params": {}, "response": json.loads(FIXTURE.read_text(encoding="utf-8"))}
    path = nasa_horizons.cache_path(tmp_path, "3", "2026-01-01", "2026-03-02", 30)
    path.write_text(json.dumps(cached))
    record = nasa_horizons.fetch_vectors("3", "2026-01-01", "2026-03-02", 30, tmp_path)
    assert record["fetched_utc"] == cached["fetched_utc"]
