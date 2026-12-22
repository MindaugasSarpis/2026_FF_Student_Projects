#!/usr/bin/env python3
"""Rebuild every figure and number in results/ from the data snapshot in data/.

No API key and no internet needed; the output is the same on every run
(bootstrap uses a fixed seed). Usage: python rebuild.py [data/cvbankas_listings_<date>.csv]
"""
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
BLUE, INK, MUTED = "#257de0", "#191919", "#666666"
MIN_ADS = 30          # groups with fewer ads are left out of the salary comparisons
BOOTSTRAP = 2000      # resamples for the standard error of a median
TOP_CITIES = ["Vilnius", "Kaunas", "Klaipėda", "Šiauliai", "Panevėžys"]
# CVbankas also lists jobs abroad; the location is then a country (in Lithuanian).
COUNTRIES = {"Vokietija", "Nyderlandai", "Švedija", "Norvegija", "Danija", "Prancūzija", "Suomija", "Islandija",
             "Belgija", "Ispanija", "Airija", "Indija", "Tanzanija", "Latvija", "Madagaskaras", "Estija", "Italija",
             "Lenkija", "Austrija", "Šveicarija", "Čekija", "Didžioji Britanija", "Jungtinė Karalystė", "JAV"}


def median_se(values, rng):
    """Median and its bootstrap standard error."""
    v = np.asarray(values, dtype=float)
    boot = np.median(rng.choice(v, size=(BOOTSTRAP, len(v)), replace=True), axis=1)
    return float(np.median(v)), float(boot.std(ddof=1))


def style(ax, xlabel):
    ax.set_xlabel(xlabel, color=MUTED)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(colors=INK, length=0)
    ax.xaxis.grid(True, color="#e6e6e6", linewidth=0.8)
    ax.set_axisbelow(True)


def hbar(df, label, value, xlabel, title, path, err=None, fmt="{:,.0f}"):
    """Horizontal bars, largest on top, value written at the end of each bar."""
    df = df.iloc[::-1]
    fig, ax = plt.subplots(figsize=(8, 0.42 * len(df) + 1.2))
    ax.barh(df[label], df[value], color=BLUE, height=0.65,
            xerr=df[err] if err else None, error_kw={"ecolor": INK, "elinewidth": 1, "capsize": 3})
    pad = df[value].max() * 0.01
    for y, (v, e) in enumerate(zip(df[value], df[err] if err else [0] * len(df))):
        text = fmt.format(v).replace(",", " ") + (f" ± {e:.0f}" if err else "")
        ax.text(v + e + pad, y, text, va="center", fontsize=9, color=INK)
    ax.set_xlim(0, (df[value] + (df[err] if err else 0)).max() * 1.18)
    ax.set_title(title, loc="left", fontsize=12, color=INK, pad=10)
    style(ax, xlabel)
    fig.tight_layout()
    fig.savefig(path, dpi=150, metadata={"Software": None})
    plt.close(fig)


def main():
    files = [Path(sys.argv[1])] if len(sys.argv) > 1 else sorted((ROOT / "data").glob("cvbankas_listings_*.csv"))
    if not files:
        raise SystemExit("No data/cvbankas_listings_*.csv found.")
    src = files[-1]
    day = src.stem.split("_")[-1]
    ads = pd.read_csv(src, dtype={"id": str})
    RESULTS.mkdir(exist_ok=True)
    rng = np.random.default_rng(42)
    n = len(ads)

    # Salary basis: only ads quoting a gross monthly salary are compared, so net and gross never mix.
    stated = ads["salary_basis"].notna()
    ads["mid"] = ads[["salary_min", "salary_max"]].mean(axis=1)
    gross = ads[(ads["salary_basis"] == "gross") & (ads["salary_period"] == "month")]
    monthly = ads[ads["salary_period"] == "month"]

    # 1. Where the jobs are
    city_counts = ads["city"].value_counts()
    cities = city_counts.head(8).rename_axis("city").reset_index(name="ads")
    hbar(cities, "city", "ads", "Live ads", f"Where the jobs are (top 8 locations, {n:,} ads)",
         RESULTS / "fig1_ads_by_city.png")

    # 2. Occupations (categorised from the ad title by an LLM, see README)
    occ = ads["category"].value_counts().rename_axis("occupation").reset_index(name="ads")
    hbar(occ, "occupation", "ads", "Live ads", "Ads by occupation", RESULTS / "fig2_ads_by_occupation.png")

    # 3. Median gross salary by occupation, with bootstrap standard errors
    rows = []
    for name, g in sorted(gross.groupby("category"), key=lambda t: t[0]):
        if len(g) >= MIN_ADS:
            m, se = median_se(g["mid"], rng)
            rows.append({"occupation": name, "median": m, "se": se, "ads": len(g)})
    sal_occ = pd.DataFrame(rows).sort_values("median", ascending=False)
    hbar(sal_occ, "occupation", "median", "Median gross €/month (± bootstrap standard error)",
         "Median advertised gross salary by occupation",
         RESULTS / "fig3_salary_by_occupation.png", err="se")

    # 4. Salary distribution
    fig, ax = plt.subplots(figsize=(8, 3.6))
    shown = gross["mid"][gross["mid"] <= 8000]
    ax.hist(shown, bins=np.arange(0, 8001, 250), color=BLUE, edgecolor="white", linewidth=1)
    med_all, se_all = median_se(gross["mid"], rng)
    ax.axvline(med_all, color=INK, linewidth=1.2, linestyle="--")
    ax.text(med_all + 80, ax.get_ylim()[1] * 0.92, f"median {med_all:,.0f} €".replace(",", " "), color=INK, fontsize=9)
    ax.set_ylabel("Ads", color=MUTED)
    ax.set_title(f"Advertised gross monthly salary (midpoint of range, {len(gross):,} ads)", loc="left", fontsize=12, color=INK, pad=10)
    style(ax, "Gross €/month")
    ax.yaxis.grid(True, color="#e6e6e6", linewidth=0.8)
    ax.xaxis.grid(False)
    fig.tight_layout()
    fig.savefig(RESULTS / "fig4_salary_distribution.png", dpi=150, metadata={"Software": None})
    plt.close(fig)

    # 5. Median gross salary by city
    rows = []
    groups = {c: gross[gross["city"] == c] for c in TOP_CITIES}
    groups["Rest of Lithuania"] = gross[gross["city"].notna() & ~gross["city"].isin(TOP_CITIES + ["Remote (from home)"])
                                        & ~gross["city"].isin(COUNTRIES)]
    groups["Abroad"] = gross[gross["city"].isin(COUNTRIES)]
    for c, g in groups.items():
        if len(g) < MIN_ADS:
            continue
        m, se = median_se(g["mid"], rng)
        rows.append({"city": c, "median": m, "se": se, "ads": len(g)})
    sal_city = pd.DataFrame(rows).sort_values("median", ascending=False)
    hbar(sal_city, "city", "median", "Median gross €/month (± bootstrap standard error)",
         "Median advertised gross salary by location", RESULTS / "fig5_salary_by_city.png", err="se")

    # 6. Which occupations advertise take-home (net) pay instead of gross
    rows = []
    for name, g in monthly[monthly["salary_basis"].notna()].groupby("category"):
        if len(g) >= MIN_ADS:
            k = int((g["salary_basis"] == "net").sum())
            p = k / len(g)
            rows.append({"occupation": name, "net_pct": 100 * p, "se": 100 * np.sqrt(p * (1 - p) / len(g)), "ads": len(g)})
    net = pd.DataFrame(rows).sort_values("net_pct", ascending=False)
    hbar(net, "occupation", "net_pct", "% of salary-stating ads quoting net (take-home) pay (± standard error)",
         "Who advertises net pay instead of gross?", RESULTS / "fig6_net_pay_by_occupation.png", err="se", fmt="{:.0f}%")

    # Numbers file: every number shown in the figures, in plain text.
    vilnius_share = 100 * city_counts.get("Vilnius", 0) / n
    top2 = 100 * (city_counts.get("Vilnius", 0) + city_counts.get("Kaunas", 0)) / n
    fmt = lambda x: f"{x:,.0f}".replace(",", " ")
    lines = [
        f"# Numbers (generated by rebuild.py from {src.name})", "",
        f"- Snapshot date: {day}",
        f"- Live ads: {n:,}",
        f"- Ads stating a salary: {stated.sum():,} ({100 * stated.mean():.1f} %)",
        f"- Of those: gross {100 * (ads['salary_basis'] == 'gross').sum() / stated.sum():.1f} %, "
        f"net {100 * (ads['salary_basis'] == 'net').sum() / stated.sum():.1f} %; hourly rate {100 * (ads['salary_period'] == 'hour').sum() / stated.sum():.1f} %",
        f"- Ads compared on salary (gross, monthly): {len(gross):,}",
        f"- Median advertised gross salary: {fmt(med_all)} ± {se_all:.0f} €/month",
        f"- Middle 50 % of gross salaries: {fmt(gross['mid'].quantile(0.25))}–{fmt(gross['mid'].quantile(0.75))} €/month",
        f"- Vilnius share of all ads: {vilnius_share:.1f} %; Vilnius + Kaunas: {top2:.1f} %",
        f"- Remote (from home) ads: {city_counts.get('Remote (from home)', 0):,}; ads abroad: {ads['city'].isin(COUNTRIES).sum():,}",
        f"- Distinct employers: {ads['company'].nunique():,}", "",
        "## Median gross salary by occupation (≥30 ads)", "",
        "| Occupation | Median €/month | ± SE | Ads |", "| --- | ---: | ---: | ---: |",
        *[f"| {r.occupation} | {fmt(r.median)} | {r.se:.0f} | {r.ads} |" for r in sal_occ.itertuples()], "",
        "## Median gross salary by location", "",
        "| Location | Median €/month | ± SE | Ads |", "| --- | ---: | ---: | ---: |",
        *[f"| {r.city} | {fmt(r.median)} | {r.se:.0f} | {r.ads} |" for r in sal_city.itertuples()], "",
        "## Share of salary-stating monthly ads quoting net pay (≥30 ads)", "",
        "| Occupation | Net % | ± SE | Ads |", "| --- | ---: | ---: | ---: |",
        *[f"| {r.occupation} | {r.net_pct:.0f} | {r.se:.0f} | {r.ads} |" for r in net.itertuples()], "",
        "## Ads by occupation", "",
        "| Occupation | Ads | % |", "| --- | ---: | ---: |",
        *[f"| {r.occupation} | {r.ads} | {100 * r.ads / n:.1f} |" for r in occ.itertuples()],
    ]
    (RESULTS / "numbers.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Rebuilt results/ from {src.name}: 6 figures + numbers.md")


if __name__ == "__main__":
    main()
