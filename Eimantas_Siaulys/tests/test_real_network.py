"""Forward and reverse searches must agree on the real Vilnius network (run after rebuild)."""
import math
import random
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from commute import csa, data  # noqa: E402
from commute.config import PROCESSED, hhmm_to_s, load_config  # noqa: E402

pytestmark = pytest.mark.skipif(not (PROCESSED / "week.json").exists(), reason="run rebuild first")


def test_latest_departure_is_really_the_latest():
    """Starting at a stop at its latest departure time arrives in time; starting 1 s later does not."""
    cfg = load_config()
    stops = data.load_stops()
    net = data.load_network("monday", stops, cfg)
    dest = cfg["destination"]
    egress = data.walk_links(dest["lat"], dest["lon"], stops, cfg)
    deadline = hhmm_to_s(cfg["arrive_by"])
    ld = csa.latest_departure(net, egress, deadline)
    rng = random.Random(1)
    checked = 0
    candidates = []  #stops that can reach the faculty, but not by walking only
    for s in range(len(stops)):
        if math.isfinite(ld[s]) and s not in egress:
            candidates.append(s)
    for s in rng.sample(candidates, 150):
        assert csa.earliest_arrival(net, {s: ld[s]}, egress, ld[s]) <= deadline
        assert csa.earliest_arrival(net, {s: ld[s] + 1}, egress, ld[s] + 1) > deadline
        checked += 1
    assert checked == 150
