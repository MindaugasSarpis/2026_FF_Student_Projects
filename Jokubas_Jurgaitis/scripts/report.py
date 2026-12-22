"""Write the headline numbers into results/summary.md.

Input:  results/*.csv, results/*.json
Output: results/summary.md
"""

import json

import pandas as pd

from common import CONFIG, RESULTS


def pct(x):
    return f"{100 * x:.0f}%"


def main():
    quality = json.loads((RESULTS / "data_quality.json").read_text(encoding="utf-8"))
    overall = pd.read_csv(RESULTS / "punctuality_overall.csv").set_index("vehicle_type")
    routes = pd.read_csv(RESULTS / "punctuality_by_route.csv", dtype={"route": str})
    fit = json.loads((RESULTS / "fit.json").read_text(encoding="utf-8"))
    bunch = pd.read_csv(RESULTS / "bunching_by_route.csv", dtype={"route": str})
    ratio = pd.read_csv(RESULTS / "headway_ratio_histogram.csv")
    speed_hour = pd.read_csv(RESULTS / "speed_by_hour.csv")
    speed_route = pd.read_csv(RESULTS / "speed_by_route.csv", dtype={"route": str})

    lo, hi = CONFIG["on_time_window_seconds"]
    a = overall.loc["all"]
    bunched_share = ratio.loc[ratio["ratio_to"] <= CONFIG["bunched_below_ratio"], "readings"].sum() / ratio["readings"].sum()

    def name(row):
        return f"{'trolleybus' if row['vehicle_type'] == 'trolleybus' else 'bus'} {row['route']}"

    lines = [
        "# Summary",
        "",
        f"Data: {quality['clean_readings']:,} clean GPS readings of {quality['vehicles']} vehicles, "
        f"{quality['first_reading'][:16]} to {quality['last_reading'][:16]}.",
        "",
        "## Punctuality",
        "",
        f"- On time ({lo // 60:+d} to {hi // 60:+d} min): **{pct(a['on_time_share'])}** of readings; "
        f"late {pct(a['late_share'])}, early {pct(a['early_share'])}.",
        f"- Mean delay of a trip: {a['mean_delay_s']:.0f} ± {a['mean_delay_se_s']:.0f} s "
        f"(median of readings {a['median_delay_s']:.0f} s).",
    ]
    for vt, label in [("bus", "Buses"), ("trolleybus", "Trolleybuses")]:
        if vt in overall.index:
            lines.append(f"- {label}: {pct(overall.loc[vt, 'on_time_share'])} on time.")
    hours = pd.read_csv(RESULTS / "punctuality_by_hour.csv").query("day_type == 'weekday'")
    if len(hours):
        worst, best = hours.loc[hours["on_time_share"].idxmin()], hours.loc[hours["on_time_share"].idxmax()]
        lines.append(f"- Weekdays: worst hour {int(worst['hour']):02d}:00 ({pct(worst['on_time_share'])} on time), "
                     f"best {int(best['hour']):02d}:00 ({pct(best['on_time_share'])}).")
    if len(routes):
        worst = routes.iloc[0]
        lines.append(f"- Least punctual route: {name(worst)}, {pct(worst['on_time_share'])} on time.")
    if "b_s_per_min" in fit:
        lines += ["", "## Delay along a trip", "",
                  f"- Straight-line fit: delay grows by {fit['b_s_per_min']:.2f} ± "
                  f"{fit['sigma_b_s_per_min']:.2f} s per minute of travel, "
                  f"but χ²/ndf = {fit['chi2']:.1f}/{fit['ndf']}: a constant rate does not describe the data.",
                  f"- Cubic fit: χ²/ndf = {fit['cubic']['chi2']:.1f}/{fit['cubic']['ndf']}: "
                  f"the rate of falling behind changes along the trip."]
    shape = json.loads((RESULTS / "distribution_stats.json").read_text(encoding="utf-8"))
    d = shape["delay_s"]
    lines.append(f"- Delays are not normally distributed: skewness {d['skewness']:.1f}, excess kurtosis "
                 f"{d['excess_kurtosis']:.0f} (a normal distribution has 0 and 0): a sharp peak near 0 "
                 f"and a long tail of late vehicles.")
    lines += ["", "## Bunching", "",
              f"- {pct(bunched_share)} of readings on frequent routes had less than half "
              f"the timetabled gap to the vehicle ahead."]
    if len(bunch):
        lines.append(f"- Most bunching: {name(bunch.iloc[0])} ({pct(bunch.iloc[0]['bunched_share'])} of readings).")
    g = shape["gap_ratio"]
    lines.append(f"- Gap ratios: median {g['median']:.2f}, skewness {g['skewness']:.1f}: most vehicles keep "
                 f"their spacing, a few fall very far behind.")
    lines += ["", "## Speed", ""]
    if len(speed_route):
        slow = speed_route.iloc[0]
        lines.append(f"- Slowest route: {name(slow)}, {slow['speed_kmh']:.1f} km/h including stops.")
    weekday_speed = speed_hour[speed_hour["day_type"] == "weekday"]
    if len(weekday_speed):
        slow_h = weekday_speed.loc[weekday_speed["speed_kmh"].idxmin()]
        fast_h = weekday_speed.loc[weekday_speed["speed_kmh"].idxmax()]
        lines.append(f"- Weekdays: slowest at {int(slow_h['hour']):02d}:00 ({slow_h['speed_kmh']:.1f} km/h), "
                     f"fastest at {int(fast_h['hour']):02d}:00 ({fast_h['speed_kmh']:.1f} km/h).")
    lines += ["", "Figures: `results/figures/`."]

    (RESULTS / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("report: results/summary.md")


if __name__ == "__main__":
    main()
