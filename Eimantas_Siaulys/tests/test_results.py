"""Consistency checks on the real results (run after rebuild.sh)."""
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from commute.config import PROCESSED, RESULTS, hhmm_to_s  # noqa: E402

pytestmark = pytest.mark.skipif(not (RESULTS / "leave_by.csv").exists(), reason="run rebuild.sh first")


def test_leave_by_is_in_time_and_one_minute_later_is_late():
    """Leaving at the reported 'leave by' minute arrives by the deadline (to the second). For dorms that go by
    bus, leaving one minute later is too late: the leave-by time really is the latest."""
    lb = pd.read_csv(RESULTS / "leave_by.csv")
    trips = pd.read_csv(PROCESSED / "dorm_commute.csv")
    for r in lb.itertuples():
        deadline = hhmm_to_s(r.arrive_by)
        t = trips[(trips.dorm == r.dorm) & (trips.day == r.day)].set_index("depart_s")
        leave_s = hhmm_to_s(r.leave_by)
        assert t.loc[leave_s, "arrive_s"] <= deadline
        if not r.walking_is_best and leave_s + 60 in t.index:
            assert t.loc[leave_s + 60, "arrive_s"] > deadline


def test_travel_times_are_sane():
    st = pd.read_csv(PROCESSED / "stop_minutes.csv")
    assert st["median_mon_fri"].notna().mean() > 0.95   #nearly every stop can reach the campus
    m = st["median_mon_fri"].dropna()
    assert (m >= 0).all() and m.max() <= 240


def test_itinerary_rides_exist_in_the_raw_timetable():
    """Every bus/trolleybus ride in the printed journeys is checked against the original GTFS files:
    the trip runs on Monday, stops at both stops in the right order, at exactly those times."""
    import datetime as dt
    import json

    from commute import gtfs
    from commute.config import ROOT

    ids = {"trip_id": str, "board_stop_id": str, "alight_stop_id": str}
    rides = pd.read_csv(RESULTS / "itineraries_monday_rides.csv", dtype=ids)
    week = json.loads((PROCESSED / "week.json").read_text(encoding="utf-8"))
    feed = ROOT / week["feed"]
    st = gtfs.read_table(feed, "stop_times.txt")
    trips = gtfs.read_table(feed, "trips.txt").set_index("trip_id")
    services = gtfs.active_services(gtfs.read_table(feed, "calendar.txt"),
                                    gtfs.read_table(feed, "calendar_dates.txt"),
                                    dt.date.fromisoformat(week["days"]["monday"]["date"]))
    assert len(rides) > 0
    for r in rides.itertuples():
        assert trips.loc[r.trip_id, "service_id"] in services
        t = st[st.trip_id == r.trip_id]
        b = t[t.stop_id == r.board_stop_id]
        a = t[t.stop_id == r.alight_stop_id]
        assert len(b) and len(a)
        assert int(b.stop_sequence.iloc[0]) < int(a.stop_sequence.iloc[-1])
        assert r.board_s in set(gtfs.time_to_s(b.departure_time))
        assert r.alight_s in set(gtfs.time_to_s(a.arrival_time))
