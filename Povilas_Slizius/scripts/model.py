#!/usr/bin/env python3
"""Two extra questions, from data/processed/days.csv.

Daylight  Do my HRV and RHR follow day length over the year? Weekly means are
          fitted with a straight line (HRV = a + b * day length). Day length is
          the same in spring and autumn, so a second fit adds "days getting
          longer": if daylight alone drove HRV, spring and autumn would match.
Model     Can tonight's HRV (and RHR) be predicted in the evening, from what is
          already known: my baseline, last night's HRV and sleep, last night's
          skin temperature, today's day length and today's training? A linear
          model is fitted on the nights before `test_from` and tested on the
          nights after it, against two simple guesses (my baseline; last night).

Ill nights and Rest Mode days are left out. Writes results/model_summary.json,
results/numbers_model.md and results/tables/{daylight,model}_*.csv.

Run from the project folder: python3 scripts/model.py
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results"
DAY_TYPES = ["hard", "double", "meet", "break"]     # compared with rest days (Sunday)


def ols(X, y):
    """Least-squares fit y = X @ beta. X already has a column of ones."""
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    return beta


def boot_ci(X, y, rng, n_boot):
    """95% interval of each coefficient: refit on rows drawn with replacement."""
    n = len(y)
    draws = np.array([ols(X[i], y[i]) for i in (rng.integers(0, n, n) for _ in range(n_boot))])
    return np.percentile(draws, 2.5, axis=0), np.percentile(draws, 97.5, axis=0)


def design(df, cols):
    return np.column_stack([np.ones(len(df))] + [df[c].to_numpy(float) for c in cols])


# ------------------------------------------------------------------ daylight


def daylight(nights, rng, n_boot, min_nights):
    weekly = nights.resample("W-SUN").agg(
        hrv=("hrv", "mean"), rhr=("rhr", "mean"), day_length_h=("day_length_h", "mean"),
        lengthening=("lengthening", "mean"), n=("hrv", "count"))
    weekly = weekly[weekly["n"] >= min_nights].copy()
    weekly["lengthening"] = (weekly["lengthening"] >= 0.5).astype(int)
    out = {"n_weeks": int(len(weekly))}
    for m in ["hrv", "rhr"]:
        y = weekly[m].to_numpy(float)
        X1 = design(weekly, ["day_length_h"])
        b1 = ols(X1, y)
        lo1, hi1 = boot_ci(X1, y, rng, n_boot)
        X2 = design(weekly, ["day_length_h", "lengthening"])
        b2 = ols(X2, y)
        lo2, hi2 = boot_ci(X2, y, rng, n_boot)
        weekly[f"{m}_fit"] = X1 @ b1
        out[m] = {
            "r": float(np.corrcoef(weekly["day_length_h"], y)[0, 1]),
            "slope_per_hour": {"value": float(b1[1]), "lo": float(lo1[1]), "hi": float(hi1[1])},
            "intercept": float(b1[0]),
            "spring_minus_autumn_same_daylight": {"value": float(b2[2]), "lo": float(lo2[2]), "hi": float(hi2[2])},
            "slope_per_hour_with_season_half": {"value": float(b2[1]), "lo": float(lo2[1]), "hi": float(hi2[1])},
        }
    weekly.round(3).to_csv(OUT / "tables/daylight_weekly.csv", index_label="week_ending")
    return out


# --------------------------------------------------------------------- model


def predict(rows, target, features, test_from, rng, n_boot):
    train, test = rows[rows.index < test_from], rows[rows.index >= test_from]
    beta = ols(design(train, features), train[target].to_numpy(float))
    pred = design(test, features) @ beta
    y = test[target].to_numpy(float)

    def scores(p):
        err = y - p
        return {"mae": float(np.mean(np.abs(err))),
                "r2": float(1 - np.sum(err ** 2) / np.sum((y - y.mean()) ** 2))}

    base_col, last_col = target.replace("after_", "after_") + "_base", target.replace("after_", "before_")
    no_training = [f for f in features if f not in DAY_TYPES]
    beta_nt = ols(design(train, no_training), train[target].to_numpy(float))
    result = {
        "n_train": int(len(train)), "n_test": int(len(test)),
        "model": scores(pred),
        "model_without_training_type": scores(design(test, no_training) @ beta_nt),
        "guess_baseline": scores(test[base_col].to_numpy(float)),
        "guess_last_night": scores(test[last_col].to_numpy(float)),
    }
    # Coefficients from all nights, with bootstrap intervals.
    X, yall = design(rows, features), rows[target].to_numpy(float)
    b = ols(X, yall)
    lo, hi = boot_ci(X, yall, rng, n_boot)
    coefs = pd.DataFrame({"term": ["intercept"] + features, "estimate": b, "lo": lo, "hi": hi})
    preds = pd.DataFrame({"actual": y, "model": pred, "baseline": test[base_col].to_numpy(float)},
                         index=test.index)
    return result, coefs, preds


def main():
    cfg = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
    mc, a = cfg["model"], cfg["analysis"]
    rng = np.random.default_rng(a["seed"])
    (OUT / "tables").mkdir(parents=True, exist_ok=True)
    days = pd.read_csv(ROOT / "data/processed/days.csv", parse_dates=["date"], index_col="date")
    for c in ["after_ill", "before_ill", "rest_mode"]:
        days[c] = days[c].astype("boolean").fillna(False).astype(bool)

    # Night after day D, with the day length of D.
    healthy = days[~days["after_ill"] & ~days["rest_mode"]]
    nights = pd.DataFrame({"hrv": healthy["after_hrv"], "rhr": healthy["after_rhr"],
                           "day_length_h": healthy["day_length_h"],
                           "lengthening": healthy["day_length_h"].diff().shift(-1).fillna(0) > 0}).dropna()
    summary = {"daylight": daylight(nights, rng, a["bootstrap_samples"], mc["min_nights_per_week"])}

    rows = days[~days["after_ill"] & ~days["before_ill"] & ~days["rest_mode"]].copy()
    for t in DAY_TYPES:
        rows[t] = (rows["planned"] == t).astype(int)
    test_from = pd.Timestamp(mc["test_from"])
    summary["model"] = {}
    for m in ["hrv", "rhr"]:
        feats = [f"after_{m}_base", f"before_{m}_dev", "before_sleep_h", "before_temp_dev",
                 "day_length_h"] + DAY_TYPES
        data = rows.dropna(subset=[f"after_{m}"] + feats)
        res, coefs, preds = predict(data, f"after_{m}", feats, test_from, rng, a["bootstrap_samples"])
        summary["model"][m] = res
        coefs.round(4).to_csv(OUT / f"tables/model_coefficients_{m}.csv", index=False)
        preds.round(2).to_csv(OUT / f"tables/model_test_predictions_{m}.csv", index_label="date")
    (OUT / "model_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    d, md = summary["daylight"], summary["model"]

    def ci(r, unit, k=2):
        return f"{r['value']:+.{k}f}{unit} (95% CI {r['lo']:+.{k}f} to {r['hi']:+.{k}f})"

    names = {"after_hrv_base": "my baseline (ms)", "before_hrv_dev": "last night's HRV vs baseline (ms)",
             "after_rhr_base": "my baseline (bpm)", "before_rhr_dev": "last night's RHR vs baseline (bpm)",
             "before_sleep_h": "last night's sleep (h)", "before_temp_dev": "last night's skin temp (deg C)",
             "day_length_h": "day length (h)", "hard": "hard day (vs rest)", "double": "double day (vs rest)",
             "meet": "meet day (vs rest)", "break": "holiday day (vs rest)", "intercept": "intercept"}
    lines = ["# Daylight and prediction model", "",
             f"## Daylight ({d['n_weeks']} weeks, weekly means, ill nights left out)", ""]
    for m, unit in [("hrv", " ms"), ("rhr", " bpm")]:
        lines += [f"- {m.upper()}: correlation with day length r = {d[m]['r']:+.2f}; "
                  f"change per extra hour of daylight {ci(d[m]['slope_per_hour'], unit)}",
                  f"  - spring (days getting longer) minus autumn at the same day length: "
                  f"{ci(d[m]['spring_minus_autumn_same_daylight'], unit, 1)}"]
    lines += ["", f"## Predicting tonight's value in the evening (trained before {mc['test_from']}, "
              f"tested on {md['hrv']['n_test']} nights after)", "",
              "Mean absolute error on the test nights (lower is better):", ""]
    for m, unit in [("hrv", "ms"), ("rhr", "bpm")]:
        r = md[m]
        lines.append(f"- {m.upper()}: model {r['model']['mae']:.2f} {unit} (R² {r['model']['r2']:.2f}); "
                     f"without training type {r['model_without_training_type']['mae']:.2f}; "
                     f"guess = my baseline {r['guess_baseline']['mae']:.2f}; "
                     f"guess = last night {r['guess_last_night']['mae']:.2f}")
    for m, unit in [("hrv", "ms"), ("rhr", "bpm")]:
        c = pd.read_csv(OUT / f"tables/model_coefficients_{m}.csv")
        lines += ["", f"What moves tonight's {m.upper()} ({unit} per unit, all nights):", ""]
        for _, r in c[c["term"] != "intercept"].iterrows():
            lines.append(f"- {names.get(r['term'], r['term'])}: {r['estimate']:+.2f} "
                         f"(95% CI {r['lo']:+.2f} to {r['hi']:+.2f})")
    (OUT / "numbers_model.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
