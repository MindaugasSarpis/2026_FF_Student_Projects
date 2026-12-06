#!/usr/bin/env python3
"""Write the one-page report, results/report.md, from the analysis results.

Every number in the report is read from the files the other scripts wrote
(results/summary.json, model_summary.json, naps_summary.json and
results/tables/), so the report always matches the latest rebuild.

Run from the project folder: python3 scripts/report.py
"""

import json
from pathlib import Path

import pandas as pd

from week import Week

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "results"


WORDS = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine"}


def ci(r, unit="", k=1, key="diff"):
    v = r.get(key, r.get("value"))
    if v is None:
        return "not available (not enough data)"
    return f"{v:+.{k}f}{unit} [95% CI {r['lo']:+.{k}f} to {r['hi']:+.{k}f}]"


def hm(hours):
    m = round(abs(hours) * 60)
    return f"{m // 60} h {m % 60:02d} min"


def main():
    cfg = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
    s = json.loads((RES / "summary.json").read_text(encoding="utf-8"))
    md = json.loads((RES / "model_summary.json").read_text(encoding="utf-8"))
    nap = json.loads((RES / "naps_summary.json").read_text(encoding="utf-8"))
    coef = pd.read_csv(RES / "tables/model_coefficients_hrv.csv").set_index("term")
    fp = pd.read_csv(RES / "tables/illness_fingerprint.csv").set_index("column")
    q1, q2, ill = s["q1"], s["q2"], s["illness"]
    d, m = md["daylight"], md["model"]["hrv"]
    o = cfg["oura"]
    w = Week(cfg)
    rest = w.name(w.rest) if w.rest else "rest-day"

    # Meets and the holiday control, counted from the files, not typed in.
    meets_path = ROOT / cfg["training"]["meets_file"]
    n_meets = len(pd.read_csv(meets_path)) if meets_path.exists() else 0
    days = pd.date_range(o["start_date"], o["end_date"], freq="D")
    no_training = set()
    for r in cfg["training"]["no_training"]:
        no_training.update(pd.date_range(r["from"], r["to"], freq="D"))
    weeks = round(len(no_training.intersection(days)) / 7)
    has_control = weeks > 0 and q1["hrv_dev"]["did_training_vs_rest"].get("diff") is not None

    week_text = (f"hard {w.short(w.hard)}, double practice {w.short(w.double)}, rest {rest}")
    meets_text = f", {n_meets} meets" if n_meets else ""
    control_text = (f" and a {weeks}-week holiday without training, which serves as a control" if has_control else
                    ". There was no period without training, so there is no control for weekday effects")
    check_text = (f" Checked against the same weekdays in the holiday (no training), the training effect on HRV "
                  f"remains {ci(q1['hrv_dev']['did_training_vs_rest'], ' ms')}, so it is training, not the weekday."
                  if has_control else "")
    limit_text = (f"The holiday control was also travel and lasted only {WORDS.get(weeks, weeks)} weeks."
                  if has_control else "Without a period free of training, a weekday effect cannot be ruled out.")

    text = f"""# Does my training show up in my body?

*One-page report. Swimmer, Oura Ring data {o['start_date']} to {o['end_date']}. Written by `scripts/report.py` from the results of the last rebuild.*

**Question.** Do hard swim sessions and early morning practices show up in my HRV, heart rate and sleep at night? And can the same data spot illness?

**Data.** {s['n_nights']} nights from my Oura Ring (HRV, lowest and average heart rate, breathing, skin temperature, sleep timing and stages, naps), downloaded through the Oura API by `scripts/oura_script.py`. My usual training week ({week_text}){meets_text}{control_text}. Day length in Vilnius is calculated from the sun's position.

**Method.** Each night is compared with my own baseline (median of the previous {cfg['analysis']['baseline_nights']} healthy nights). Means come with 95% bootstrap confidence intervals (fixed seed). Probably-ill nights (skin temperature at least +{cfg['illness']['temp_threshold_c']} °C on {cfg['illness']['min_episode_nights']}+ nights in a row) are left out of the training comparisons.

## Findings

1. **Training lowers HRV; the rest day restores it.** After a training day my HRV is {ci(q1['hrv_dev']['training_minus_rest'], ' ms')} and my lowest heart rate {ci(q1['rhr_dev']['training_minus_rest'], ' bpm')} compared with after {rest} rest. The average heart rate through the night agrees: {ci(q1['avg_hr_dev']['training_minus_rest'], ' bpm')}.{check_text} Hard and double days do not differ: {ci(q1['hrv_dev']['hard_minus_double'], ' ms')}. See `figures/fig03_weekend_slopes.png`.
2. **A {w.early_time} practice costs sleep.** The night before, I wake {hm(q2['wake_clock']['diff'])} earlier but go to bed only {hm(q2['bed_clock']['diff'])} earlier, so I sleep **{hm(q2['sleep_h']['diff'])} less** {ci(q2['sleep_h'], ' h', 2)}. See `figures/fig05_sleep_diary.png`.
3. **Illness is visible, but not in HRV.** I found {ill['n_episodes']} illnesses ({ill['n_ill_nights']} nights). On those nights the lowest heart rate was {ci(ill['ill_minus_normal_rhr_dev'], ' bpm')} and breathing {ci(ill['ill_minus_normal_breath_dev'], ' per min', 2)}. Measured in typical night-to-night swings, skin temperature moved {fp.loc['temp_dev', 'change_in_sd']:+.1f}, average heart rate {fp.loc['avg_hr_dev', 'change_in_sd']:+.1f} and HRV only {fp.loc['hrv_dev', 'change_in_sd']:+.1f}. See `figures/fig11_illness_fingerprint.png`.
4. **Daylight is not the cause of the seasonal pattern.** HRV is lower when days are long (r = {d['hrv']['r']:+.2f} over {d['n_weeks']} weeks), but at the same day length spring was {ci(d['hrv']['spring_minus_autumn_same_daylight'], ' ms', key='value')} compared with autumn, so the racing season fits better than the light. See `figures/fig15_daylight_loop.png`.
5. **Explaining is not predicting.** A model of tonight's HRV confirms a hard day lowers it by {abs(coef.loc['hard', 'estimate']):.1f} ms [95% CI {coef.loc['hard', 'lo']:+.1f} to {coef.loc['hard', 'hi']:+.1f}], yet it predicts single nights no better than my baseline (error {m['model']['mae']:.1f} vs {m['guess_baseline']['mae']:.1f} ms): night-to-night noise is bigger than the effect. See `figures/fig18_what_moves_hrv.png`.
6. **Naps do not clearly disturb the night.** I napped on {nap['n_nap_days']} of {nap['n_days']} training days (median {nap['median_nap_min']:.0f} min). Adjusted for day type, falling asleep took {ci(nap['nap_vs_none']['latency_min']['adjusted'], ' min', key='value')} longer.

## Limitations

Day types are my planned week; Oura saw the swim on only {s['coverage'].get('yes', 0)} of {s['coverage'].get('yes', 0) + s['coverage'].get('no', 0)} planned training days, and only mornings with a swim seen count as practice mornings. {limit_text} Ring measurements are estimates, not a medical ECG. One person, one year: the results describe me, not swimmers in general.

**Rebuild:** `python3 -m pip install -r requirements.txt` then `bash scripts/rebuild.sh` (details in `README.md`).
"""
    (RES / "report.md").write_text(text, encoding="utf-8")
    print(f"Report written to {(RES / 'report.md').relative_to(ROOT)} ({len(text.split())} words)")


if __name__ == "__main__":
    main()
