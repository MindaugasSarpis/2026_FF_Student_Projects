#!/usr/bin/env python3
"""Turn the raw Oura files into two tidy tables in data/processed/.

nights.csv  one row per night, dated by the morning I woke up (wake_date):
            HRV, resting heart rate, sleep length, bed and wake time, and
            each value's personal baseline (median of the previous nights).
days.csv    one row per calendar day: planned training (from config.json),
            the swims Oura detected that day, and the night before and the
            night after that day.
naps.csv    one row per daytime nap: date, start time, minutes, day type.
night_hr_profiles.csv  each night's heart-rate curve, stretched to 50 steps from
            falling asleep to waking, in bpm above that night's lowest value.

Per night: HRV, lowest and average heart rate, breathing rate, skin
temperature, sleep length, bed/wake time, time to fall asleep, and when in the
night the heart rate was lowest.

Run from the project folder: python3 scripts/clean.py
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from daylight import day_length_hours
from week import Week

ROOT = Path(__file__).resolve().parent.parent
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
NIGHT_COLS = ["hrv", "rhr", "sleep_h", "bed_clock", "wake_clock", "efficiency",
              "readiness", "temp_dev", "hrv_base", "rhr_base", "hrv_dev", "rhr_dev",
              "hrv_dev_pct", "ill", "latency_min", "avg_hr", "avg_hr_base", "avg_hr_dev",
              "breath", "breath_base", "breath_dev", "low_hr_hours", "low_hr_frac"]


def load_config():
    with open(ROOT / "config.json", encoding="utf-8") as f:
        return json.load(f)


def read_raw(cfg, name):
    path = ROOT / cfg["oura"]["raw_dir"] / f"{name}.json"
    with open(path, encoding="utf-8") as f:
        return pd.DataFrame(json.load(f)["data"])


def local_time(series):
    """Oura times look like 2026-03-29T23:12:00+03:00. Keep the local wall-clock
    time (what the clock on the wall showed), dropping the offset."""
    return pd.to_datetime(series.astype(str).str[:19], format="%Y-%m-%dT%H:%M:%S")


# ------------------------------------------------------------------- nights


def lowest_hr_timing(sample, smooth=3):
    """When in the night was my heart rate lowest? Oura stores the night's heart
    rate as one value per `interval` seconds. The series is smoothed over
    `smooth` samples (15 min) so one odd reading is not taken as the lowest point.
    Returns (hours after the first sample, fraction of the night 0..1)."""
    if not isinstance(sample, dict) or not sample.get("items"):
        return np.nan, np.nan
    hr = pd.Series(sample["items"], dtype=float)
    if hr.notna().sum() < 6:
        return np.nan, np.nan
    sm = hr.rolling(smooth, center=True, min_periods=2).mean()
    i = int(sm.idxmin())
    return i * sample["interval"] / 3600, i / (len(hr) - 1)


def hr_profile(sample, points):
    """The night's heart-rate curve stretched to `points` steps from falling asleep
    to waking, as bpm above that night's lowest value (so nights can be averaged)."""
    if not isinstance(sample, dict) or not sample.get("items"):
        return None
    hr = pd.Series(sample["items"], dtype=float).interpolate(limit_direction="both")
    if hr.isna().all() or len(hr) < 12:
        return None
    curve = np.interp(np.linspace(0, 1, points), np.linspace(0, 1, len(hr)), hr.to_numpy())
    return curve - curve.min()


def main_nights(sleep, min_hours):
    """One main sleep per wake-up date: Oura's 'long_sleep' if there is one,
    otherwise the longest sleep of at least min_hours."""
    s = sleep.copy()
    s = s[s["type"] != "deleted"]
    s["start"] = local_time(s["bedtime_start"])
    s["end"] = local_time(s["bedtime_end"])
    s["wake_date"] = s["end"].dt.normalize()
    s["sleep_h"] = s["total_sleep_duration"] / 3600
    s["is_long"] = s["type"] == "long_sleep"
    s = s[s["is_long"] | (s["sleep_h"] >= min_hours)]
    s = s.sort_values(["wake_date", "is_long", "sleep_h"]).groupby("wake_date").tail(1)

    readiness = s["readiness"].apply(lambda r: r if isinstance(r, dict) else {})
    timing = s["heart_rate"].apply(lowest_hr_timing) if "heart_rate" in s else pd.Series([(np.nan, np.nan)] * len(s), index=s.index)
    out = pd.DataFrame({
        "wake_date": s["wake_date"],
        "hrv": s["average_hrv"].astype(float),
        "rhr": s["lowest_heart_rate"].astype(float),          # lowest heart rate of the night
        "avg_hr": s["average_heart_rate"].astype(float),      # average heart rate through the night
        "breath": s["average_breath"].astype(float),          # breaths per minute
        "low_hr_hours": timing.str[0],                        # hours after falling asleep
        "low_hr_frac": timing.str[1],                         # 0 = start of the night, 1 = end
        "sleep_h": s["sleep_h"],
        # bed time as hours after the previous noon: 23:30 -> 11.5, 00:30 -> 12.5
        "bed_clock": ((s["start"] - (s["wake_date"] - pd.Timedelta(hours=12)))
                      / pd.Timedelta(hours=1)),
        "wake_clock": s["end"].dt.hour + s["end"].dt.minute / 60,
        "efficiency": s["efficiency"].astype(float),
        "readiness": readiness.apply(lambda r: r.get("score")).astype(float),
        "temp_dev": readiness.apply(lambda r: r.get("temperature_deviation")).astype(float),
        "latency_min": s["latency"].astype(float) / 60,     # time to fall asleep
        "deep_min": s["deep_sleep_duration"].astype(float) / 60 if "deep_sleep_duration" in s else np.nan,
        "rem_min": s["rem_sleep_duration"].astype(float) / 60 if "rem_sleep_duration" in s else np.nan,
        "light_min": s["light_sleep_duration"].astype(float) / 60 if "light_sleep_duration" in s else np.nan,
        "awake_min": s["awake_time"].astype(float) / 60 if "awake_time" in s else np.nan,
        "bed_start": s["start"],
        "wake_time": s["end"],
    })
    out = out.set_index("wake_date").sort_index()
    curves = {w: c for w, c in zip(s["wake_date"], s["heart_rate"].apply(lambda x: hr_profile(x, 50)))
              if c is not None} if "heart_rate" in s else {}
    profiles = pd.DataFrame.from_dict(curves, orient="index", columns=[f"p{k:02d}" for k in range(50)]).sort_index()
    return out, profiles


def naps_per_day(sleep, nights, min_minutes, gap_before_bed_h):
    """Daytime naps: any sleep that is not the main night, at least `min_minutes`
    long, starting after I woke up that morning and ending at least
    `gap_before_bed_h` hours before that evening's bedtime (dozing off just before
    bed belongs to the night, not a nap). One row per calendar day."""
    s = sleep[~sleep["type"].isin(["long_sleep", "deleted"])].copy()
    s = s[s["total_sleep_duration"] >= 60 * min_minutes]
    s["start"] = local_time(s["bedtime_start"])
    s["end"] = local_time(s["bedtime_end"])
    s["date"] = s["start"].dt.normalize()
    bed = nights["bed_start"].reindex(s["date"] + pd.Timedelta(days=1)).to_numpy()
    woke = nights["wake_time"].reindex(s["date"]).to_numpy()
    s["bed"] = bed
    keep = ((s["bed"].isna() | (s["end"] <= s["bed"] - pd.Timedelta(hours=gap_before_bed_h)))
            & (pd.isna(woke) | (s["start"].to_numpy() >= woke)))
    s = s[keep]
    each = pd.DataFrame({"date": s["date"], "start_clock": s["start"].dt.hour + s["start"].dt.minute / 60,
                         "minutes": s["total_sleep_duration"] / 60}).sort_values(["date", "start_clock"])
    g = s.groupby("date")
    out = pd.DataFrame({
        "naps": g.size(),
        "nap_min": g["total_sleep_duration"].sum() / 60,
        "nap_end_clock": g["end"].max().dt.hour + g["end"].max().dt.minute / 60,
        "nap_hours_before_bed": (g["bed"].first() - g["end"].max()) / pd.Timedelta(hours=1),
    })
    return out, each


def flag_illness(nights, threshold, merge_gap, min_nights, strong_threshold):
    """Mark nights when I was probably ill, from Oura's skin temperature (deg C
    above my normal). A warm night is >= `threshold`. Warm nights with gaps of up
    to `merge_gap` nights form one episode. An episode counts as illness if it
    lasts at least `min_nights` nights or reaches `strong_threshold`; a single
    mildly warm night is more often a warm room or a late meal than illness.
    Adds columns ill and ill_episode."""
    n = nights.asfreq("D")
    hot = (n["temp_dev"] >= threshold).astype(int)
    before = hot.shift(1).rolling(merge_gap, min_periods=1).max().fillna(0).astype(bool)
    after = hot[::-1].shift(1).rolling(merge_gap, min_periods=1).max()[::-1].fillna(0).astype(bool)
    warm = hot.astype(bool) | (before & after)
    episode = (warm & ~warm.shift(1, fill_value=False)).cumsum().where(warm)
    size = episode.map(episode.value_counts())
    peak = n["temp_dev"].groupby(episode).transform("max")
    n["ill"] = warm & ((size >= min_nights) | (peak >= strong_threshold))
    starts = n["ill"] & ~n["ill"].shift(1, fill_value=False)
    n["ill_episode"] = starts.cumsum().where(n["ill"])
    return n.dropna(how="all", subset=["hrv", "rhr", "sleep_h"])


def add_baselines(nights, window, min_nights):
    """Personal baseline = median of the previous `window` calendar nights
    (the night itself and nights when I was ill are not included), needing at
    least `min_nights` values."""
    n = nights.asfreq("D")
    n["ill"] = n["ill"].astype("boolean").fillna(False).astype(bool)
    for col in ["hrv", "rhr", "avg_hr", "breath"]:
        base = n[col].where(~n["ill"]).shift(1).rolling(window, min_periods=min_nights).median()
        n[f"{col}_base"] = base
        n[f"{col}_dev"] = n[col] - base
    n["hrv_dev_pct"] = 100 * n["hrv_dev"] / n["hrv_base"]
    return n.dropna(how="all", subset=["hrv", "rhr", "sleep_h"])


# --------------------------------------------------------------------- days


def swims_per_day(workout, tcfg):
    w = workout[workout["activity"] == tcfg["swim_activity"]].copy()
    if w.empty:
        return pd.DataFrame(columns=["swim_morning", "swim_evening", "swims"])
    w["start"] = local_time(w["start_datetime"])
    w["date"] = w["start"].dt.normalize()
    w["hour"] = w["start"].dt.hour
    g = w.groupby("date")
    return pd.DataFrame({
        "swim_morning": g["hour"].apply(lambda h: bool((h < tcfg["morning_before_hour"]).any())),
        "swim_evening": g["hour"].apply(lambda h: bool((h >= tcfg["evening_from_hour"]).any())),
        "swims": g.size(),
    })


def date_ranges(rows, start_key, end_key, last_day):
    days = set()
    for r in rows:
        end = r.get(end_key) or last_day
        days.update(pd.date_range(r[start_key], end, freq="D"))
    return days


def build_days(cfg, nights, swims, rest_mode, naps):
    o, t = cfg["oura"], cfg["training"]
    days = pd.DataFrame(index=pd.date_range(o["start_date"], o["end_date"], freq="D", name="date"))
    days["weekday"] = [WEEKDAYS[d.weekday()] for d in days.index]
    days["planned"] = days["weekday"].map(t["usual_week"])

    breaks = date_ranges(t["no_training"], "from", "to", o["end_date"])
    days["period"] = np.where(days.index.isin(list(breaks)), "break", "training")
    days.loc[days["period"] == "break", "planned"] = "break"

    # Meet days are racing, not the usual training (also a meet inside the holiday).
    meets_path = ROOT / t["meets_file"]
    days["meet"] = False
    if meets_path.exists():
        for m in pd.read_csv(meets_path).to_dict("records"):
            days.loc[m["start"]:m["end"], "meet"] = True
        days.loc[days["meet"], "planned"] = "meet"

    days["day_length_h"] = day_length_hours(days.index, cfg["location"]["latitude"]).values

    exceptions = ROOT / t["exceptions_file"]
    days["exception"] = False
    if exceptions.exists():
        ex = pd.read_csv(exceptions, parse_dates=["date"]).set_index("date")
        hit = ex.index.intersection(days.index)
        days.loc[hit, "planned"] = ex.loc[hit, "day_type"]
        days.loc[hit, "exception"] = True

    days = days.join(naps)
    days["nap"] = days["naps"].notna()
    days[["naps", "nap_min"]] = days[["naps", "nap_min"]].fillna(0)

    days = days.join(swims)
    days["swims"] = days["swims"].fillna(0).astype(int)
    for c in ["swim_morning", "swim_evening"]:
        days[c] = days[c].astype("boolean").fillna(False).astype(bool)

    # Did Oura see the practice the plan says happened?
    expect_morning = days["planned"].eq("double") | (days["planned"].eq("hard") & days["weekday"].isin(Week(cfg).late))
    days["confirmed"] = np.select(
        [days["planned"].isin(["rest", "break"]),
         expect_morning & days["swim_morning"],
         ~expect_morning & days["swims"].gt(0)],
        ["not_planned", "yes", "yes"], default="no")

    days["rest_mode"] = days.index.isin(list(date_ranges(rest_mode, "start_day", "end_day", o["end_date"])))

    # Night after day D ends on the morning of D+1; night before D ends on D.
    after = nights.reindex(days.index + pd.Timedelta(days=1))[NIGHT_COLS]
    after.index = days.index
    before = nights.reindex(days.index)[NIGHT_COLS]
    days = days.join(after.add_prefix("after_")).join(before.add_prefix("before_"))
    return days


def main():
    cfg = load_config()
    a = cfg["analysis"]
    nights, profiles = main_nights(read_raw(cfg, "sleep"), a["min_main_sleep_hours"])
    ill = cfg["illness"]
    nights = flag_illness(nights, ill["temp_threshold_c"], ill["merge_gap_nights"],
                          ill["min_episode_nights"], ill["single_night_threshold_c"])
    nights = add_baselines(nights, a["baseline_nights"], a["baseline_min_nights"])
    swims = swims_per_day(read_raw(cfg, "workout"), cfg["training"])
    # A Rest Mode period that ends the moment it starts was switched on by mistake.
    rest = [r for r in read_raw(cfg, "rest_mode_period").to_dict("records")
            if not (r.get("end_time") and r.get("end_time") == r.get("start_time"))]
    nc = cfg["naps"]
    naps, each_nap = naps_per_day(read_raw(cfg, "sleep"), nights, nc["min_minutes"], nc["gap_before_bed_hours"])
    days = build_days(cfg, nights, swims, rest, naps)

    out = ROOT / "data" / "processed"
    out.mkdir(parents=True, exist_ok=True)
    nights.round(3).to_csv(out / "nights.csv", index_label="wake_date")
    days.round(3).to_csv(out / "days.csv")
    profiles.round(2).to_csv(out / "night_hr_profiles.csv", index_label="wake_date")
    each_nap["day_type"] = days["planned"].reindex(each_nap["date"]).to_numpy()
    each_nap.round(3).to_csv(out / "naps.csv", index=False)
    print(f"nights.csv: {len(nights)} nights, {nights['hrv'].notna().sum()} with HRV, "
          f"{int(nights['ill'].sum())} probably ill ({int(nights['ill_episode'].nunique())} episodes)")
    print(f"days.csv: {len(days)} days; planned: " +
          ", ".join(f"{k} {v}" for k, v in days["planned"].value_counts().items()))
    print(f"naps: {int(days['naps'].sum())} on {int(days['nap'].sum())} days")
    print("practice seen by Oura on planned days: " +
          ", ".join(f"{k} {v}" for k, v in days["confirmed"].value_counts().items()))


if __name__ == "__main__":
    main()
