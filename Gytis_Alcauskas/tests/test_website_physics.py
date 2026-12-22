"""The website runs its own copy of the integrators in JavaScript (website/physics.js)."""

import json
import shutil
import subprocess

import numpy as np
import pytest

from planetsim import data_sources
from planetsim.settings import ROOT, load_settings
from planetsim.simulation import integrate

NODE = shutil.which("node")

SCRIPT = """
const P = require(process.argv[1]);
const inp = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const out = {};
for (const method of inp.methods) {
  const s = new P.System(inp.masses, inp.pos, inp.vel);
  for (let k = 0; k < inp.steps; k++) s.step(method, inp.dt);
  out[method] = Array.from(s.x);
}
process.stdout.write(JSON.stringify(out));
"""


@pytest.mark.skipif(NODE is None, reason="Node.js not installed")
def test_browser_physics_matches_python():
    settings = load_settings(ROOT / "settings.toml", source="elements", epoch="2026-01-01")
    masses, pos, vel, _, _ = data_sources._from_elements(settings, data_sources.load_bodies(settings.data_dir), np.array([0.0]))
    methods, dt, steps = ["euler", "leapfrog", "rk4", "yoshida4"], 0.5, 730
    payload = json.dumps({"masses": masses.tolist(), "pos": pos.tolist(), "vel": vel.tolist(),
                          "methods": methods, "dt": dt, "steps": steps})
    result = subprocess.run([NODE, "-e", SCRIPT, str(ROOT / "website" / "physics.js")],
                            input=payload, capture_output=True, text=True, check=True)
    js = json.loads(result.stdout)
    for method in methods:
        py = integrate(pos, vel, masses, method, dt, steps, sample_every=steps).pos[-1]
        assert np.allclose(np.array(js[method]).reshape(-1, 3), py, atol=1e-9), method
