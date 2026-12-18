"""Build the interactive delay map  ->  results/delay_map.html

Usage (from the project folder):
    python src/make_map.py
    python src/make_map.py --data-dir data --out results/delay_map.html --denominator all

The HTML file is self-contained except for plotly.js and the map shapes, which the
browser loads from cdn.plot.ly (so you need an internet connection to view it).
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
from pathlib import Path

import numpy as np
import pandas as pd

from common import DATA_DIR, ISO3_NAME, METRIC_SPECS, RESULTS_DIR, load_all
from geodata import load_europe_geojson

TEMPLATE = Path(__file__).resolve().parent / "map_template.html"


def _compact(arr: np.ndarray):
    """Round to 1 decimal; use ints when everything is integral (smaller JSON)."""
    arr = np.round(arr.astype(float), 1)
    if np.allclose(arr, np.round(arr)):
        return np.round(arr).astype(np.int64)
    return arr


def _pivot(df: pd.DataFrame, key: str, col: str, n_months: int) -> dict:
    p = (df.pivot_table(index=key, columns="mi", values=col, aggfunc="sum", fill_value=0)
         .reindex(columns=range(n_months), fill_value=0))
    return {k: _compact(row.to_numpy()).tolist() for k, row in p.iterrows()}


def metric_payload(spec: dict, rows: pd.DataFrame, y0: int, y1: int) -> dict | None:
    n_months = (y1 - y0 + 1) * 12
    rows = rows[(rows["year"] >= y0) & (rows["year"] <= y1)].copy()
    rows = rows[rows["den"] > 0]
    if rows.empty:
        return None
    rows["year"] = rows["year"].astype(int)
    rows["month"] = rows["month"].astype(int)
    rows["mi"] = (rows["year"] - y0) * 12 + rows["month"] - 1
    perday = spec["perday"]

    # ---- country level (iso '' = entities without a country, e.g. MUAC) ----
    c = rows.groupby(["iso", "mi"], as_index=False).agg(
        num=("num", "sum"), den=("den", "max" if perday else "sum"))
    payload = {k: spec[k] for k in ("id", "short", "label", "unit", "basis", "digits",
                                    "perday", "entity", "desc")}
    payload["first"] = int(rows["year"].min())
    payload["last"] = int(rows["year"].max())
    payload["cnum"] = _pivot(c, "iso", "num", n_months)
    if perday:
        d = rows.groupby("mi")["den"].max()
        payload["den_shared"] = _compact(d.reindex(range(n_months), fill_value=0).to_numpy()).tolist()
    else:
        payload["cden"] = _pivot(c, "iso", "den", n_months)

    # ---- entity level (airports / ANSPs) ----
    e = rows.groupby(["ent", "mi"], as_index=False).agg(
        num=("num", "sum"), den=("den", "max" if perday else "sum"))
    if not perday:                                     # entities that never had any delay never rank
        keep = e.groupby("ent")["num"].sum()
        e = e[e["ent"].isin(keep[keep > 0].index)]
    info = rows.drop_duplicates("ent").set_index("ent")[["name", "iso"]]
    num = _pivot(e, "ent", "num", n_months)
    ids = sorted(num, key=lambda k: str(k))
    payload["ents"] = [{"id": k, "name": str(info.loc[k, "name"]), "iso": str(info.loc[k, "iso"])}
                       for k in ids]
    payload["enum"] = [num[k] for k in ids]
    if not perday:
        den = _pivot(e, "ent", "den", n_months)
        payload["eden"] = [den[k] for k in ids]
    return payload


def main() -> None:
    ap = argparse.ArgumentParser(description="Build the interactive European delay map.")
    ap.add_argument("--data-dir", type=Path, default=DATA_DIR)
    ap.add_argument("--out", type=Path, default=RESULTS_DIR / "delay_map.html")
    ap.add_argument("--denominator", choices=["monitored", "all"], default="monitored",
                    help="airports used as denominator for 'arrival delay per arriving flight'")
    ap.add_argument("--no-custom-geo", action="store_true",
                    help="use Plotly's built-in borders (Crimea will be drawn as Russia)")
    args = ap.parse_args()

    tables, info = load_all(args.data_dir, args.denominator)

    all_years = pd.concat([t["year"] for t in tables.values()])
    y0, y1 = int(all_years.min()), int(all_years.max())

    metrics = []
    for spec in METRIC_SPECS:
        if spec["id"] not in tables:
            continue
        p = metric_payload(spec, tables[spec["id"]], y0, y1)
        if p:
            metrics.append(p)
            print(f"  {spec['id']:<13} {p['first']}-{p['last']}  "
                  f"{len(p['cnum'])} countries, {len(p['ents'])} {spec['entity'].lower()}s")
    if not metrics:
        raise SystemExit("No metric could be built - check the data folder.")

    used = {iso for p in metrics for iso in p["cnum"] if iso}
    countries = {iso: ISO3_NAME.get(iso, iso) for iso in sorted(used)}

    geo = None
    if not args.no_custom_geo:
        try:
            geo = load_europe_geojson(args.data_dir / "geo")
        except Exception as exc:                        # never let the borders break the map
            print(f"  [warn] could not build the borders ({type(exc).__name__}: {exc}); "
                  "using Plotly's built-in map instead")
    if geo:
        have = {f["id"] for f in geo["features"]}
        missing = [f"{iso} ({nm})" for iso, nm in countries.items() if iso not in have]
        if missing:
            print(f"  [note] no border shape for: {', '.join(missing)} (they will not be drawn)")

    data = {"y0": y0, "y1": y1, "countries": countries, "metrics": metrics, "geo": geo,
            "data_until": info["data_until"], "denominator": info["denominator"],
            "generated": dt.date.today().isoformat()}
    blob = json.dumps(data, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/")

    html = TEMPLATE.read_text(encoding="utf-8").replace("__DATA__", blob)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(html, encoding="utf-8")
    print(f"\nWrote {args.out}  ({args.out.stat().st_size / 1e6:.1f} MB) - open it in your browser.")


if __name__ == "__main__":
    main()
