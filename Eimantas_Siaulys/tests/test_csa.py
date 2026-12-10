"""Unit tests on a tiny hand-made network where the right answer is obvious."""
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from commute import csa, geo, gtfs  # noqa: E402

#Stops A=0, B=1, C=2, D=3. Trip 1: A 08:00 -> B 08:10 -> C 08:20. Trip 2: B 08:12 -> D 08:30.
#Trip 3 (slow): A 08:00 -> D 09:00.
CON = pd.DataFrame([
    ("t1", 1, "A", "B", 8 * 3600, 8 * 3600 + 600),
    ("t1", 2, "B", "C", 8 * 3600 + 600, 8 * 3600 + 1200),
    ("t2", 1, "B", "D", 8 * 3600 + 720, 8 * 3600 + 1800),
    ("t3", 1, "A", "D", 8 * 3600, 9 * 3600),
], columns=["trip_id", "seq", "dep_stop", "arr_stop", "dep_s", "arr_s"]).assign(route_id="r", board=True, alight=True)
INDEX = {"A": 0, "B": 1, "C": 2, "D": 3}
NO_WALK = [[], [], [], []]  #no walking between stops


def net(footpaths=NO_WALK):
    return csa.make_network(CON, INDEX, footpaths)


def test_earliest_arrival_uses_transfer():
    #From A at 07:55 to D: t1 to B (08:10), change to t2, arrive 08:30 (beats t3 at 09:00).
    assert csa.earliest_arrival(net(), {0: 7 * 3600 + 55 * 60}, {3: 0}, 7 * 3600 + 55 * 60) == 8 * 3600 + 1800


def test_missed_bus_means_slow_trip_or_nothing():
    #Leaving A at 08:01 misses everything from A.
    assert csa.earliest_arrival(net(), {0: 8 * 3600 + 60}, {3: 0}, 8 * 3600 + 60) == float("inf")


def test_walk_beats_bus_when_shorter():
    assert csa.earliest_arrival(net(), {0: 7 * 3600}, {3: 0}, 7 * 3600, walk_all_s=600) == 7 * 3600 + 600


def test_latest_departure_matches_forward():
    ld = csa.latest_departure(net(), {3: 0}, deadline=8 * 3600 + 1800)
    assert ld[0] == 8 * 3600          #must catch t1 at A at 08:00
    assert ld[1] == 8 * 3600 + 720    #catch t2 at B at 08:12
    assert ld[2] == float("-inf")     #nothing leaves C


def test_footpath_transfer():
    #Ride X 08:00 -> Y 08:10, walk 5 min from Y to the nearby stop Z, ride Z 08:20 -> W 08:30.
    con = pd.DataFrame([("a", 1, "X", "Y", 8 * 3600, 8 * 3600 + 600),
                        ("b", 1, "Z", "W", 8 * 3600 + 1200, 8 * 3600 + 1800)],
                       columns=["trip_id", "seq", "dep_stop", "arr_stop", "dep_s", "arr_s"]
                       ).assign(route_id="r", board=True, alight=True)
    index = {"X": 0, "Y": 1, "Z": 2, "W": 3}
    fp = [[], [(2, 300)], [(1, 300)], []]
    network = csa.make_network(con, index, fp, transfer_s=60)
    assert csa.earliest_arrival(network, {0: 8 * 3600}, {3: 0}, 8 * 3600) == 8 * 3600 + 1800
    assert csa.latest_departure(network, {3: 0}, 8 * 3600 + 1800)[0] == 8 * 3600
    #Without the footpath the change is impossible.
    assert csa.earliest_arrival(csa.make_network(con, index, NO_WALK), {0: 8 * 3600}, {3: 0}, 8 * 3600) == float("inf")


def test_gtfs_time_after_midnight():
    assert list(gtfs.time_to_s(pd.Series(["08:30:00", "24:05:30"]))) == [30600, 86730]


def test_haversine_one_degree_latitude():
    assert geo.haversine_m(54.0, 25.0, 55.0, 25.0) == pytest.approx(111_195, rel=1e-3)


def test_calendar_exceptions():
    import datetime as dt
    cal = pd.DataFrame({"service_id": ["wk"], "monday": ["1"], "tuesday": ["1"], "wednesday": ["1"],
                        "thursday": ["1"], "friday": ["1"], "saturday": ["0"], "sunday": ["0"],
                        "start_date": ["20260101"], "end_date": ["20261231"]})
    cd = pd.DataFrame({"service_id": ["wk", "hol"], "date": ["20261224", "20261224"], "exception_type": ["2", "1"]})
    assert gtfs.active_services(cal, cd, dt.date(2026, 12, 23)) == {"wk"}
    assert gtfs.active_services(cal, cd, dt.date(2026, 12, 24)) == {"hol"}
    assert gtfs.active_services(cal, cd, dt.date(2026, 12, 26)) == set()


def test_min_transfer_time_blocks_tight_change():
    #Change at B needs 08:10 + transfer <= 08:12. With 3 min it fails and only the slow trip t3 is left.
    assert csa.earliest_arrival(csa.make_network(CON, INDEX, NO_WALK, transfer_s=180),
                                {0: 7 * 3600}, {3: 0}, 7 * 3600) == 9 * 3600
    ld = csa.latest_departure(csa.make_network(CON, INDEX, NO_WALK, transfer_s=180), {3: 0}, 8 * 3600 + 1800)
    assert ld[0] == float("-inf")


def test_journey_legs_describe_the_transfer():
    arr, legs = csa.earliest_journey(net(), {0: 7 * 3600}, {3: 0}, 7 * 3600)
    rides = []
    for leg in legs:
        if leg[0] == "ride":
            rides.append(leg)
    assert arr == 8 * 3600 + 1800 and len(rides) == 2
