#!/usr/bin/env python3
"""Answer the two questions from data/processed/days.csv and nights.csv.

Q1  Training load -> recovery: HRV and resting heart rate (RHR) in the night
    after hard days, double days and rest days, as the difference from my own
    28-night baseline. The same weekdays in the holiday break are the control:
    if the "hard-day effect" is really a weekday effect, it shows up there too.
    Then the recovery over the next nights (lags).
Q2  Morning practice -> sleep: the night before (wake time, sleep length) and
    the night after, on days with and without a morning practice. Only mornings
    when Oura saw the swim count as practice mornings.
Also: the average heart rate through the night as a check on the lowest heart
rate, when in the night the heart rate was lowest, and breathing rate when ill.

Every mean comes with a 95% bootstrap confidence interval (seed in config.json,
so the numbers are the same on every run). Writes results/summary.json,
results/tables/*.csv and results/numbers.md.

Run from the project folder: python3 scripts/analyse.py
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from week import Week

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results"
LABELS = {"hrv_dev": "HRV vs baseline (ms)", "rhr_dev": "RHR vs baseline (bpm)",
          "hrv_dev_pct": "HRV vs baseline (%)", "sleep_h": "sleep (h)",
          "bed_clock": "bed time (h after noon)", "wake_clock": "wake time (h)"}


class Stats:
    def __init__(self, n_boot, seed):
        self.n_boot = n_boot
        self.rng = np.random.default_rng(seed)

    def mean_ci(self, x):
        x = np.asarray(pd.Series(x).dropna(), dtype=float)
        if len(x) < 3:
            return {"n": int(len(x)), "mean": None, "lo": None, "hi": None}
        boots = self.rng.choice(x, (self.n_boot, len(x))).mean(axis=1)
        return {"n": int(len(x)), "mean": float(x.mean()),
                "lo": float(np.percentile(boots, 2.5)), "hi": float(np.percentile(boots, 97.5))}

    def boot_means(self, x):
        x = np.asarray(pd.Series(x).dropna(), dtype=float)
        return self.rng.choice(x, (self.n_boot, len(x))).mean(axis=1) if len(x) >= 3 else None

    def diff_ci(self, a, b):
        """Mean of a minus mean of b, groups resampled independently."""
        ba, bb = self.boot_means(a), self.boot_means(b)
        if ba is None or bb is None:
            return {"diff": None, "lo": None, "hi": None}
        d = ba - bb
        return {"diff": float(pd.Series(a).mean() - pd.Series(b).mean()),
                "lo": float(np.percentile(d, 2.5)), "hi": float(np.percentile(d, 97.5))}

    def did_ci(self, a1, b1, a0, b0):
        """Difference in differences: (a1 - b1) - (a0 - b0)."""
        bs = [self.boot_means(v) for v in (a1, b1, a0, b0)]
        if any(v is None for v in bs):
            return {"diff": None, "lo": None, "hi": None}
        d = (bs[0] - bs[1]) - (bs[2] - bs[3])
        point = (pd.Series(a1).mean() - pd.Series(b1).mean()) - (pd.Series(a0).mean() - pd.Series(b0).mean())
        return {"diff": float(point), "lo": float(np.percentile(d, 2.5)), "hi": float(np.percentile(d, 97.5))}


def group_table(st, days, group_col, metrics, prefix):
    rows = []
    for g, sub in days.groupby(group_col):
        for m in metrics:
            r = st.mean_ci(sub[prefix + m])
            rows.append({"group": g, "metric": m, **r})
    return pd.DataFrame(rows)


def fmt(r, unit="", digits=1):
    if r.get("mean", r.get("diff")) is None:
        return "not enough data"
    v = r.get("mean", r.get("diff"))
    return f"{v:+.{digits}f}{unit} (95% CI {r['lo']:+.{digits}f} to {r['hi']:+.{digits}f})"


def main():
    cfg = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
    a = cfg["analysis"]
    st = Stats(a["bootstrap_samples"], a["seed"])
    days = pd.read_csv(ROOT / "data/processed/days.csv", parse_dates=["date"], index_col="date")
    nights = pd.read_csv(ROOT / "data/processed/nights.csv", parse_dates=["wake_date"], index_col="wake_date")
    (OUT / "tables").mkdir(parents=True, exist_ok=True)

    for c in ["after_ill", "before_ill"]:
        days[c] = days[c].astype("boolean").fillna(False).astype(bool)
    nights["ill"] = nights["ill"].astype("boolean").fillna(False).astype(bool)
    with_ill = days[~days["rest_mode"]]
    # Days next to a night when I was probably ill are left out: illness, not training.
    usable = with_ill[~with_ill["after_ill"] & ~with_ill["before_ill"]]
    train = usable[usable["period"] == "training"].copy()
    brk = usable[(usable["period"] == "break") & (usable["planned"] == "break")].copy()
    week = Week(cfg)
    brk["would_be"] = brk["weekday"].map(week.usual)   # what the day would have been in the usual week
    summary = {"n_nights": int(nights["hrv"].notna().sum()),
               "n_days_training": int(len(train)), "n_days_break": int(len(brk)),
               "baseline_hrv_median": float(nights["hrv"].median()),
               "baseline_rhr_median": float(nights["rhr"].median()),
               "n_days_left_out_ill": int(len(with_ill) - len(usable))}

    # ---- Q1: the night after each kind of day
    m1 = ["hrv_dev", "hrv_dev_pct", "rhr_dev", "avg_hr_dev", "low_hr_frac", "low_hr_hours", "sleep_h", "bed_clock"]
    t_train = group_table(st, train, "planned", m1, "after_")
    t_break = group_table(st, brk, "would_be", m1, "after_")
    t_conf = group_table(st, train[train["confirmed"].isin(["yes", "not_planned"])], "planned", m1, "after_")
    t_train.to_csv(OUT / "tables/night_after_training.csv", index=False)
    t_break.to_csv(OUT / "tables/night_after_break_same_weekdays.csv", index=False)
    t_conf.to_csv(OUT / "tables/night_after_training_confirmed_only.csv", index=False)

    def col(df, group, m, key="planned"):
        return df.loc[df[key] == group, "after_" + m]

    def trained(df, m, key="planned"):
        return df.loc[df[key].isin(["hard", "double"]), "after_" + m]

    q1 = {}
    # HRV, lowest heart rate, average heart rate (a check), and when the lowest point came
    for m in ["hrv_dev", "rhr_dev", "avg_hr_dev", "low_hr_frac"]:
        q1[m] = {
            "training_minus_rest": st.diff_ci(trained(train, m), col(train, "rest", m)),
            "break_mon_to_sat_minus_sun": st.diff_ci(trained(brk, m, "would_be"), col(brk, "rest", m, "would_be")),
            "did_training_vs_rest": st.did_ci(trained(train, m), col(train, "rest", m),
                                              trained(brk, m, "would_be"), col(brk, "rest", m, "would_be")),
            "hard_minus_rest": st.diff_ci(col(train, "hard", m), col(train, "rest", m)),
            "hard_minus_double": st.diff_ci(col(train, "hard", m), col(train, "double", m)),
            "double_minus_rest": st.diff_ci(col(train, "double", m), col(train, "rest", m)),
            "break_tue_thu_sat_minus_sun": st.diff_ci(col(brk, "hard", m, "would_be"), col(brk, "rest", m, "would_be")),
            "break_tue_thu_sat_minus_mon_wed_fri": st.diff_ci(col(brk, "hard", m, "would_be"), col(brk, "double", m, "would_be")),
            # Training effect after removing what the same weekdays do without training.
            "did_hard_vs_double": st.did_ci(col(train, "hard", m), col(train, "double", m),
                                            col(brk, "hard", m, "would_be"), col(brk, "double", m, "would_be")),
            "break_minus_training_all_days": st.diff_ci(brk["after_" + m], train["after_" + m]),
        }
    summary["q1"] = q1

    # ---- the same main comparisons with the probably-ill days kept in
    train_ill = with_ill[with_ill["period"] == "training"]
    summary["q1_with_ill_days"] = {m: {
        "training_minus_rest": st.diff_ci(trained(train_ill, m), col(train_ill, "rest", m)),
        "hard_minus_double": st.diff_ci(col(train_ill, "hard", m), col(train_ill, "double", m)),
    } for m in ["hrv_dev", "rhr_dev", "avg_hr_dev"]}

    # ---- illness: episodes, and does the detector catch nights that really differ?
    ill_n = nights[nights["ill"]]
    episodes = ill_n.groupby("ill_episode").agg(
        start=("hrv", lambda x: x.index.min().date().isoformat()),
        end=("hrv", lambda x: x.index.max().date().isoformat()),
        nights=("hrv", "size"), max_temp_dev=("temp_dev", "max"),
        mean_hrv_dev=("hrv_dev", "mean"), mean_rhr_dev=("rhr_dev", "mean"),
        mean_breath_dev=("breath_dev", "mean"), mean_low_hr_frac=("low_hr_frac", "mean")).round(2)
    episodes.to_csv(OUT / "tables/illness_episodes.csv", index=False)
    summary["illness"] = {
        "n_ill_nights": int(nights["ill"].sum()), "n_episodes": int(len(episodes)),
        "longest_episode_nights": int(episodes["nights"].max()) if len(episodes) else 0,
        **{f"ill_minus_normal_{m}": st.diff_ci(nights.loc[nights["ill"], m], nights.loc[~nights["ill"], m])
           for m in ["hrv_dev", "rhr_dev", "avg_hr_dev", "breath_dev", "low_hr_frac", "sleep_h"]},
    }

    # ---- illness fingerprint: how far each signal moves on ill nights, measured in
    # typical night-to-night swings (standard deviations of healthy nights)
    fp = []
    for m, name in [("temp_dev", "skin temperature"), ("breath_dev", "breathing rate"),
                    ("rhr_dev", "lowest heart rate"), ("avg_hr_dev", "average heart rate"),
                    ("hrv_dev", "HRV"), ("low_hr_frac", "time of lowest heart rate")]:
        normal, ill = nights.loc[~nights["ill"], m].dropna(), nights.loc[nights["ill"], m].dropna()
        if len(ill) and normal.std() > 0:
            fp.append({"measure": name, "column": m, "change_in_sd": (ill.mean() - normal.mean()) / normal.std()})
    pd.DataFrame(fp).round(3).to_csv(OUT / "tables/illness_fingerprint.csv", index=False)

    # ---- Q1b: recovery over the following nights (lag 0 = night right after)
    lag_rows = []
    for kind in ["hard", "double", "rest"]:
        d = train.index[train["planned"] == kind]
        for lag in a["lags"]:
            wake = d + pd.Timedelta(days=1 + lag)
            for m in ["hrv_dev", "rhr_dev"]:
                lag_rows.append({"day_type": kind, "lag": lag, "metric": m,
                                 **st.mean_ci(nights[m].reindex(wake))})
    lags = pd.DataFrame(lag_rows)
    lags.to_csv(OUT / "tables/recovery_lags.csv", index=False)

    # ---- Q2: morning practice and sleep
    # Only mornings when Oura saw the swim count as practice mornings: on planned
    # 06:00 days with no swim seen I usually woke around 08:00, so I probably skipped.
    seen = train["swim_morning"].astype("boolean").fillna(False).astype(bool)
    is_early = train["planned"].eq("double")
    is_late = train["planned"].eq("hard") & train["weekday"].isin(week.late)
    early_lbl = f"early ({week.short(week.early)} {week.early_time})"
    late_lbl = f"late ({week.short(week.late)} {week.late_time})"
    none_lbl = f"none ({week.short(week.no_morning)})"
    train["morning_group"] = np.select(
        [is_early & seen, is_late & seen, is_early | is_late],
        [early_lbl, late_lbl, "planned but not seen"], default=none_lbl)
    train["morning_group_plan"] = np.select([is_early, is_late], [early_lbl, late_lbl], default=none_lbl)
    m2 = ["wake_clock", "sleep_h", "bed_clock", "hrv_dev", "rhr_dev"]
    t_before = group_table(st, train, "morning_group", m2, "before_")
    t_before_plan = group_table(st, train, "morning_group_plan", m2, "before_")
    t_before.to_csv(OUT / "tables/night_before_morning_practice.csv", index=False)
    t_before_plan.to_csv(OUT / "tables/night_before_morning_practice_as_planned.csv", index=False)

    early = train["morning_group"].str.startswith("early")
    none = train["morning_group"].str.startswith("none")
    q2 = {m: st.diff_ci(train.loc[early, "before_" + m], train.loc[none, "before_" + m])
          for m in ["wake_clock", "sleep_h", "bed_clock", "hrv_dev", "rhr_dev"]}
    q2["after_double_minus_hard"] = {m: st.diff_ci(col(train, "double", m), col(train, "hard", m))
                                     for m in ["sleep_h", "bed_clock", "hrv_dev", "rhr_dev"]}
    summary["q2"] = q2

    summary["coverage"] = {k: int(v) for k, v in train["confirmed"].value_counts().items()}
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    # ---- numbers for the report and slides
    def mean_of(t, g, m):
        r = t[(t["group"] == g) & (t["metric"] == m)]
        return r.iloc[0].to_dict() if len(r) else {"mean": None}

    lines = ["# Key numbers", "",
             f"{summary['n_nights']} nights with HRV; {summary['n_days_training']} training-period days, "
             f"{summary['n_days_break']} break days. Typical night: HRV {summary['baseline_hrv_median']:.0f} ms, "
             f"RHR {summary['baseline_rhr_median']:.0f} bpm.", "",
             "## Q1: the night after (difference from my 28-night baseline)", ""]
    for g in ["hard", "double", "rest"]:
        lines.append(f"- **{g}** days: HRV {fmt(mean_of(t_train, g, 'hrv_dev'), ' ms')}, "
                     f"RHR {fmt(mean_of(t_train, g, 'rhr_dev'), ' bpm')} "
                     f"(n = {mean_of(t_train, g, 'hrv_dev').get('n')})")
    lines += ["", "Differences (training period):", "",
              f"- any training day (hard or double) minus rest: HRV {fmt(q1['hrv_dev']['training_minus_rest'], ' ms')}, "
              f"RHR {fmt(q1['rhr_dev']['training_minus_rest'], ' bpm')}",
              f"- hard minus rest: HRV {fmt(q1['hrv_dev']['hard_minus_rest'], ' ms')}, RHR {fmt(q1['rhr_dev']['hard_minus_rest'], ' bpm')}",
              f"- hard minus double: HRV {fmt(q1['hrv_dev']['hard_minus_double'], ' ms')}, RHR {fmt(q1['rhr_dev']['hard_minus_double'], ' bpm')}",
              f"- check with the average heart rate through the night: training minus rest "
              f"{fmt(q1['avg_hr_dev']['training_minus_rest'], ' bpm')}, hard minus double {fmt(q1['avg_hr_dev']['hard_minus_double'], ' bpm')}",
              f"- when the lowest heart rate came (0 = start of night, 1 = end): training minus rest "
              f"{fmt(q1['low_hr_frac']['training_minus_rest'], '', 2)}, hard minus double {fmt(q1['low_hr_frac']['hard_minus_double'], '', 2)}",
              "", "Control, same weekdays in the holiday break (should be near 0 if the effect is training):", "",
              f"- {week.short(week.training)} minus {week.short(week.rest)}: HRV {fmt(q1['hrv_dev']['break_mon_to_sat_minus_sun'], ' ms')}, "
              f"RHR {fmt(q1['rhr_dev']['break_mon_to_sat_minus_sun'], ' bpm')} "
              f"(only {int(brk['would_be'].eq('rest').sum())} holiday {week.plural(week.rest, 'rest days')})",
              f"- training effect vs rest, weekday effect removed: HRV {fmt(q1['hrv_dev']['did_training_vs_rest'], ' ms')}, "
              f"RHR {fmt(q1['rhr_dev']['did_training_vs_rest'], ' bpm')}",
              f"- {week.short(week.hard)} minus {week.short(week.double)}: HRV {fmt(q1['hrv_dev']['break_tue_thu_sat_minus_mon_wed_fri'], ' ms')}, "
              f"RHR {fmt(q1['rhr_dev']['break_tue_thu_sat_minus_mon_wed_fri'], ' bpm')}",
              f"- training effect hard vs double, weekday effect removed: HRV {fmt(q1['hrv_dev']['did_hard_vs_double'], ' ms')}, "
              f"RHR {fmt(q1['rhr_dev']['did_hard_vs_double'], ' bpm')}",
              "", "Same comparisons with the probably-ill days kept in (robustness check):", "",
              f"- any training day minus rest: HRV {fmt(summary['q1_with_ill_days']['hrv_dev']['training_minus_rest'], ' ms')}, "
              f"RHR {fmt(summary['q1_with_ill_days']['rhr_dev']['training_minus_rest'], ' bpm')}",
              f"- hard minus double: HRV {fmt(summary['q1_with_ill_days']['hrv_dev']['hard_minus_double'], ' ms')}, "
              f"RHR {fmt(summary['q1_with_ill_days']['rhr_dev']['hard_minus_double'], ' bpm')}",
              "", "## Q1b: recovery after hard days (HRV vs baseline, ms)", ""]
    for _, r in lags[(lags["day_type"] == "hard") & (lags["metric"] == "hrv_dev")].iterrows():
        lines.append(f"- night {int(r['lag']) + 1} after: {fmt(r.to_dict(), ' ms')}")
    lines += ["", "## Q2: morning practice", "",
              "Night before an early (06:00) practice that Oura saw minus night before a day without morning practice:", "",
              f"- wake time: {fmt(q2['wake_clock'], ' h', 2)}",
              f"- sleep length: {fmt(q2['sleep_h'], ' h', 2)}",
              f"- bed time: {fmt(q2['bed_clock'], ' h', 2)}",
              f"- HRV: {fmt(q2['hrv_dev'], ' ms')}, RHR: {fmt(q2['rhr_dev'], ' bpm')}",
              "", "Night after a double day minus night after a hard day:", "",
              f"- sleep length: {fmt(q2['after_double_minus_hard']['sleep_h'], ' h', 2)}, "
              f"bed time: {fmt(q2['after_double_minus_hard']['bed_clock'], ' h', 2)}",
              f"- HRV: {fmt(q2['after_double_minus_hard']['hrv_dev'], ' ms')}, "
              f"RHR: {fmt(q2['after_double_minus_hard']['rhr_dev'], ' bpm')}",
              "", f"## Illness detection (skin temperature +{cfg['illness']['temp_threshold_c']} deg C on "
              f"{cfg['illness']['min_episode_nights']}+ nights in a row, or +{cfg['illness']['single_night_threshold_c']} deg C once)", "",
              f"- {summary['illness']['n_ill_nights']} probably-ill nights in {summary['illness']['n_episodes']} episodes "
              f"(longest {summary['illness']['longest_episode_nights']} nights); "
              f"{summary['n_days_left_out_ill']} days next to them left out of Q1 and Q2",
              f"- ill nights minus normal nights: HRV {fmt(summary['illness']['ill_minus_normal_hrv_dev'], ' ms')}, "
              f"RHR {fmt(summary['illness']['ill_minus_normal_rhr_dev'], ' bpm')}, "
              f"sleep {fmt(summary['illness']['ill_minus_normal_sleep_h'], ' h', 2)}",
              f"- breathing rate: {fmt(summary['illness']['ill_minus_normal_breath_dev'], ' breaths/min', 2)}; "
              f"average heart rate: {fmt(summary['illness']['ill_minus_normal_avg_hr_dev'], ' bpm')}; "
              f"lowest heart rate came later in the night by {fmt(summary['illness']['ill_minus_normal_low_hr_frac'], '', 2)} (fraction of the night)",
              "- episodes: results/tables/illness_episodes.csv",
              "", "## Data coverage", "",
              "Planned practice seen by Oura: " + ", ".join(f"{k} {v}" for k, v in summary["coverage"].items()),
              "Tables with `confirmed_only` in the name repeat the analysis on confirmed days only."]
    (OUT / "numbers.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
