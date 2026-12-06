#!/usr/bin/env python3
"""Do daytime naps disturb the next night?

For each day in the training period: did I nap, how long, and how many hours
before bedtime the last nap ended. Then the night after: time to fall asleep
(Oura's sleep latency), bed time, sleep length, sleep efficiency, HRV and RHR.

Naps are more common on double days (early practice), and double days also
change the night, so every nap effect is also given "adjusted for day type":
a straight-line fit  y = a + b*nap + day-type terms, where b is the nap effect.
Ill nights and Rest Mode days are left out. Writes results/naps_summary.json,
results/numbers_naps.md and results/tables/naps_*.csv.

Run from the project folder: python3 scripts/naps.py
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from model import boot_ci, design, ols

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results"
METRICS = {"latency_min": ("time to fall asleep", "min"), "bed_clock": ("bed time", "h"),
           "sleep_h": ("sleep length", "h"), "efficiency": ("sleep efficiency", "%"),
           "hrv_dev": ("HRV vs baseline", "ms"), "rhr_dev": ("RHR vs baseline", "bpm")}
DAY_DUMMIES = ["hard", "double", "meet"]             # compared with rest days


def boot_mean_diff(a, b, rng, n_boot):
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = (rng.choice(a, (n_boot, len(a))).mean(1) - rng.choice(b, (n_boot, len(b))).mean(1))
    return {"value": float(a.mean() - b.mean()), "lo": float(np.percentile(d, 2.5)),
            "hi": float(np.percentile(d, 97.5))}


def main():
    cfg = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
    a = cfg["analysis"]
    rng = np.random.default_rng(a["seed"])
    n_boot = a["bootstrap_samples"]
    (OUT / "tables").mkdir(parents=True, exist_ok=True)
    days = pd.read_csv(ROOT / "data/processed/days.csv", parse_dates=["date"], index_col="date")
    for c in ["after_ill", "before_ill", "rest_mode", "nap"]:
        days[c] = days[c].astype("boolean").fillna(False).astype(bool)
    rows = days[(days["period"] == "training") & ~days["after_ill"] & ~days["before_ill"]
                & ~days["rest_mode"]].copy()
    for t in DAY_DUMMIES:
        rows[t] = (rows["planned"] == t).astype(int)
    rows["nap_i"] = rows["nap"].astype(int)

    by_type = rows.groupby("planned").agg(days=("nap", "size"), share_with_nap=("nap", "mean"),
                                          mean_nap_min_when_napping=("nap_min", lambda x: x[x > 0].mean()))
    by_type.round(3).to_csv(OUT / "tables/naps_by_day_type.csv")

    summary = {"n_days": int(len(rows)), "n_nap_days": int(rows["nap"].sum()),
               "median_nap_min": float(rows.loc[rows["nap"], "nap_min"].median()),
               "nap_vs_none": {}, "late_nap": {}}
    table = []
    for m in METRICS:
        col = "after_" + m
        sub = rows.dropna(subset=[col])
        raw = boot_mean_diff(sub.loc[sub["nap"], col], sub.loc[~sub["nap"], col], rng, n_boot)
        X, y = design(sub, ["nap_i"] + DAY_DUMMIES), sub[col].to_numpy(float)
        b = ols(X, y)
        lo, hi = boot_ci(X, y, rng, n_boot)
        adj = {"value": float(b[1]), "lo": float(lo[1]), "hi": float(hi[1])}
        summary["nap_vs_none"][m] = {"raw": raw, "adjusted": adj,
                                     "mean_nap": float(sub.loc[sub["nap"], col].mean()),
                                     "mean_no_nap": float(sub.loc[~sub["nap"], col].mean())}
        table.append({"metric": m, "mean_nap": summary["nap_vs_none"][m]["mean_nap"],
                      "mean_no_nap": summary["nap_vs_none"][m]["mean_no_nap"],
                      "raw_diff": raw["value"], "raw_lo": raw["lo"], "raw_hi": raw["hi"],
                      "adjusted_diff": adj["value"], "adjusted_lo": adj["lo"], "adjusted_hi": adj["hi"]})
    pd.DataFrame(table).round(3).to_csv(OUT / "tables/naps_night_after.csv", index=False)

    lat = []
    for t, sub in rows.dropna(subset=["after_latency_min"]).groupby("planned"):
        for nap, g in sub.groupby("nap"):
            x = g["after_latency_min"].to_numpy(float)
            bm = rng.choice(x, (n_boot, len(x))).mean(1)
            lat.append({"day_type": t, "nap": bool(nap), "n": len(x), "mean": x.mean(),
                        "lo": np.percentile(bm, 2.5), "hi": np.percentile(bm, 97.5)})
    pd.DataFrame(lat).round(2).to_csv(OUT / "tables/naps_latency_by_day_type.csv", index=False)

    # On nap days only: does a longer nap, or a nap closer to bedtime, slow falling asleep?
    napd = rows[rows["nap"]].dropna(subset=["after_latency_min", "nap_hours_before_bed"])
    feats = ["nap_min", "nap_hours_before_bed"] + DAY_DUMMIES
    X, y = design(napd, feats), napd["after_latency_min"].to_numpy(float)
    b = ols(X, y)
    lo, hi = boot_ci(X, y, rng, n_boot)
    for i, f in enumerate(feats[:2], start=1):
        summary["late_nap"][f] = {"value": float(b[i]), "lo": float(lo[i]), "hi": float(hi[i])}
    summary["late_nap"]["n"] = int(len(napd))
    napd[["nap_min", "nap_hours_before_bed", "after_latency_min", "planned"]].round(2).to_csv(
        OUT / "tables/naps_latency_points.csv", index_label="date")
    (OUT / "naps_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    def ci(r, unit, k=1):
        return f"{r['value']:+.{k}f} {unit} (95% CI {r['lo']:+.{k}f} to {r['hi']:+.{k}f})"

    lines = ["# Naps and the next night", "",
             f"{summary['n_nap_days']} of {summary['n_days']} training-period days had a nap "
             f"(median {summary['median_nap_min']:.0f} min). Share of days with a nap: " +
             ", ".join(f"{t} {r['share_with_nap']:.0%}" for t, r in by_type.iterrows()) + ".", "",
             "## Night after a nap day minus night after a day without a nap", "",
             "Raw difference, and adjusted for day type (naps are more common on double days):", ""]
    for m, (name, unit) in METRICS.items():
        r = summary["nap_vs_none"][m]
        k = 2 if unit == "h" else 1
        lines.append(f"- {name}: raw {ci(r['raw'], unit, k)}; adjusted {ci(r['adjusted'], unit, k)}")
    ln = summary["late_nap"]
    lines += ["", f"## On nap days only ({ln['n']} days): what changes the time to fall asleep", "",
              f"- per extra 10 min of napping: {ci({k: 10 * v for k, v in ln['nap_min'].items()}, 'min')}",
              f"- per extra hour between the nap and bedtime: {ci(ln['nap_hours_before_bed'], 'min')}"]
    (OUT / "numbers_naps.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
