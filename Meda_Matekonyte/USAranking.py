"""
Where's the gold? - how the USA places in every category, 2015-2019
--------------------------------------------------------------------
Builds an interactive page that treats each category as a running-track lane.
A runner (dot) for every year shows the USA's finishing place: the closer to
the finish line on the right, the better the rank (1st place = gold).

What is on the page
  1. THE TRACK         one lane per category, one dot per year, hover for details
  2. THE REPORT CARD   rank table: categories x years, plus change 2015 -> 2019
  3. THE PODIUM        click any dot or table cell to see who actually took
                       gold / silver / bronze that year, and where the USA finished

The categories are the 7 measures in your files: happiness score, GDP per
capita, family / social support, healthy life expectancy, freedom, trust in
government and generosity. Rank 1 = best of all countries in that year's file.
Everything comes straight from your CSVs; before saving, the script recomputes
every rank and podium independently from the raw rows and stops if anything
doesn't match.

Change COUNTRY / LABEL below to run it for any other country.

Install once (in the Terminal):
    python3 -m pip install pandas
"""

import json
import webbrowser
from pathlib import Path

import pandas as pd

# ---------------------------------------------------------------------------
# Folder with 2015.csv ... 2019.csv (the page is saved here too)
# ---------------------------------------------------------------------------
DATA_DIR = Path("/Users/meda/Documents/Meda_Matekonyte/2026_FF_Student_Projects/Meda_Matekonyte")
YEARS = [2015, 2016, 2017, 2018, 2019]
OUTPUT_HTML = DATA_DIR / "usa_scoreboard.html"

COUNTRY = "United States"   # exactly as spelled in the files
LABEL = "USA"               # how it is written on the page

COUNTRY_COLS = ["Country", "Country or region"]
METRICS = [
    ("score", "Happiness score", ["Happiness Score", "Happiness.Score", "Score"]),
    ("gdp", "GDP per capita", ["Economy (GDP per Capita)", "Economy..GDP.per.Capita.", "GDP per capita"]),
    ("social", "Family / social support", ["Family", "Social support"]),
    ("health", "Healthy life expectancy", ["Health (Life Expectancy)", "Health..Life.Expectancy.", "Healthy life expectancy"]),
    ("freedom", "Freedom", ["Freedom", "Freedom to make life choices"]),
    ("trust", "Trust in government", ["Trust (Government Corruption)", "Trust..Government.Corruption.", "Perceptions of corruption"]),
    ("generosity", "Generosity", ["Generosity"]),
]
RENAME = {
    "Hong Kong S.A.R., China": "Hong Kong",
    "Taiwan Province of China": "Taiwan",
    "Macedonia": "North Macedonia",
    "North Cyprus": "Northern Cyprus",
    "Somaliland Region": "Somaliland region",
    "Trinidad & Tobago": "Trinidad and Tobago",
}


def first_existing(df: pd.DataFrame, candidates: list[str]) -> str:
    for col in candidates:
        if col in df.columns:
            return col
    raise KeyError(f"None of {candidates} found in columns {list(df.columns)}")


def canon(name: str) -> str:
    name = str(name).strip()
    return RENAME.get(name, name)


def load_year(year: int) -> pd.DataFrame:
    df = pd.read_csv(DATA_DIR / f"{year}.csv")
    out = pd.DataFrame({"country": df[first_existing(df, COUNTRY_COLS)].map(canon)})
    for key, _label, cols in METRICS:
        out[key] = pd.to_numeric(df[first_existing(df, cols)], errors="coerce")
    return out


def build() -> dict:
    cells = {key: {} for key, _, _ in METRICS}
    max_rank = 0
    for y in YEARS:
        t = load_year(y)
        if COUNTRY not in set(t["country"]):
            raise KeyError(f"'{COUNTRY}' not found in {y}.csv")
        for key, _label, _cols in METRICS:
            col = t[["country", key]].dropna()
            n = len(col)
            max_rank = max(max_rank, n)
            ranked = col.assign(rank=col[key].rank(ascending=False, method="min").astype(int))
            me = ranked[ranked["country"] == COUNTRY]
            if me.empty:
                cells[key][str(y)] = None      # no value in the file - nothing is guessed
                continue
            top = ranked.sort_values([key, "country"], ascending=[False, True]).head(3)
            cells[key][str(y)] = {
                "rank": int(me["rank"].iloc[0]),
                "n": int(n),
                "value": round(float(me[key].iloc[0]), 6),
                "top": [[c, int(r), round(float(v), 6)] for c, r, v in zip(top["country"], top["rank"], top[key])],
            }

    # headline numbers (all derived from the cells above)
    flat = [(lab, y, cells[key][str(y)]) for key, lab, _ in METRICS for y in YEARS if cells[key][str(y)]]
    best = min(c["rank"] for _, _, c in flat)
    stats = {
        "cells": len(flat),
        "gold": sum(1 for _, _, c in flat if c["rank"] == 1),
        "best_rank": best,
        "best_where": [[lab, y] for lab, y, c in flat if c["rank"] == best],
        "avg_rank": {
            str(y): (
                round(sum(cells[k][str(y)]["rank"] for k, _, _ in METRICS) / len(METRICS), 1)
                if all(cells[k][str(y)] for k, _, _ in METRICS) else None
            )
            for y in YEARS
        },
    }
    missing = [[lab, y] for key, lab, _ in METRICS for y in YEARS if not cells[key][str(y)]]
    return {
        "label": LABEL,
        "country": COUNTRY,
        "years": YEARS,
        "max_rank": max_rank,
        "metrics": [{"key": k, "label": lab} for k, lab, _ in METRICS],
        "cells": cells,
        "stats": stats,
        "missing": missing,
    }


def verify(data: dict) -> None:
    """Recompute every rank and podium straight from the raw CSV rows."""
    checked = 0
    for y in YEARS:
        df = pd.read_csv(DATA_DIR / f"{y}.csv")
        names = [canon(n) for n in df[first_existing(df, COUNTRY_COLS)]]
        for key, label, cols in METRICS:
            raw_vals = list(pd.to_numeric(df[first_existing(df, cols)], errors="coerce"))
            column = [(n, float(v)) for n, v in zip(names, raw_vals) if not pd.isna(v)]
            mine = dict(column).get(COUNTRY)
            cell = data["cells"][key][str(y)]
            if mine is None:
                if cell is not None:
                    raise ValueError(f"{y} {label}: page has a value but the file has none")
                continue
            rank = 1 + sum(1 for _, w in column if w > mine)
            top = sorted(column, key=lambda t: (-t[1], t[0]))[:3]
            top_expect = [[n, 1 + sum(1 for _, w in column if w > v), round(v, 6)] for n, v in top]
            if (cell["rank"] != rank or cell["n"] != len(column) or abs(cell["value"] - mine) > 1e-6
                    or [[a, b] for a, b, _ in cell["top"]] != [[a, b] for a, b, _ in top_expect]
                    or any(abs(a[2] - b[2]) > 1e-6 for a, b in zip(cell["top"], top_expect))):
                raise ValueError(f"{y} {label}: page {cell} != recomputed rank {rank}/{len(column)}, top {top_expect}")
            checked += 1
    print(f"Verified: {checked} category-year results (ranks, values and podiums) match the CSV files.")


def main() -> None:
    data = build()
    verify(data)
    s = data["stats"]
    print(f"{LABEL}: {s['gold']} gold medals in {s['cells']} category-years; best finish #{s['best_rank']}.")
    html = HTML.replace("__DATA__", json.dumps(data, allow_nan=False))
    OUTPUT_HTML.write_text(html, encoding="utf-8")
    print(f"Saved: {OUTPUT_HTML}")
    webbrowser.open(OUTPUT_HTML.as_uri())


HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Where's the gold?</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Anton&family=Barlow:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
  :root {
    --paper: #f4f0e6;
    --navy: #12233f;
    --gold: #ffc532;
    --clay: #c4552e;
    --teal: #2a9d8f;
    --coral: #e76f51;
    --muted: #5d6a80;
    --head: "Anton", Impact, "Arial Narrow Bold", sans-serif;
    --body: "Barlow", "Helvetica Neue", Arial, sans-serif;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { background: var(--paper); color: var(--navy); font-family: var(--body); }

  /* ---------- hero ---------- */
  .hero {
    background: var(--navy); color: #fff; text-align: center; padding: 54px 22px 70px; position: relative;
    background-image: repeating-linear-gradient(90deg, rgba(255,255,255,.035) 0 34px, transparent 34px 68px);
  }
  .hero::after {   /* checkered edge */
    content: ""; position: absolute; left: 0; right: 0; bottom: 0; height: 16px;
    background: repeating-conic-gradient(var(--navy) 0 25%, #fff 0 50%) 0 0 / 32px 32px;
  }
  .kicker { letter-spacing: .3em; text-transform: uppercase; font-size: 13px; font-weight: 600; color: var(--gold); }
  h1 { font: 400 clamp(46px, 9vw, 104px)/1 var(--head); text-transform: uppercase; margin: 14px 0 10px; letter-spacing: .01em; }
  h1 em { font-style: normal; color: var(--gold); }
  .sub { max-width: 760px; margin: 0 auto; font-size: clamp(16px, 2.2vw, 20px); line-height: 1.5; color: #cfd8e8; }
  .sub b { color: #fff; }

  main { max-width: 1060px; margin: 0 auto; padding: 44px 20px 70px; }
  h2 { font: 400 30px var(--head); text-transform: uppercase; letter-spacing: .03em; margin-bottom: 4px; }
  .lead { color: var(--muted); font-size: 15.5px; margin-bottom: 18px; line-height: 1.5; }
  section { margin-bottom: 56px; }

  /* ---------- track ---------- */
  .legend { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 12px; align-items: center; }
  .legend .lbl { font-size: 12px; letter-spacing: .2em; text-transform: uppercase; color: var(--muted); margin-right: 4px; font-weight: 600; }
  .chip {
    all: unset; cursor: pointer; display: inline-flex; align-items: center; gap: 7px; padding: 5px 13px 5px 9px;
    border: 2px solid var(--navy); border-radius: 999px; font-weight: 700; font-size: 14px; transition: opacity .15s, background .15s;
  }
  .chip i { width: 13px; height: 13px; border-radius: 50%; border: 2px solid var(--navy); background: var(--c); }
  .chip.off { opacity: .38; }
  .chip:focus-visible, td.cell:focus-visible { outline: 3px solid var(--gold); outline-offset: 2px; }
  .trackwrap { position: relative; background: #fff; border-radius: 14px; padding: 8px 8px 4px; box-shadow: 0 10px 30px rgba(18,35,63,.12); }
  svg { display: block; width: 100%; height: auto; }
  svg text { font-family: var(--body); }
  .dot { cursor: pointer; transition: r .12s; }
  .dot:hover { r: 9; }
  #tip {
    position: fixed; pointer-events: none; z-index: 10; background: var(--navy); color: #fff; padding: 9px 12px; border-radius: 8px;
    font-size: 13.5px; line-height: 1.45; max-width: 260px; opacity: 0; transition: opacity .1s; box-shadow: 0 8px 24px rgba(0,0,0,.3);
  }
  #tip b { color: var(--gold); }

  /* ---------- report card ---------- */
  .scroll { overflow-x: auto; }
  table.card { border-collapse: separate; border-spacing: 5px; width: 100%; min-width: 640px; }
  table.card th { font-size: 12px; letter-spacing: .16em; text-transform: uppercase; color: var(--muted); padding: 4px 6px; text-align: center; font-weight: 600; }
  table.card th.row, table.card td.row { text-align: left; }
  td.row { font-weight: 700; font-size: 16px; padding-right: 10px; white-space: nowrap; }
  td.cell {
    text-align: center; border-radius: 10px; padding: 11px 4px 9px; cursor: pointer; background: var(--bg, #eee);
    transition: transform .1s; border: 3px solid transparent;
  }
  td.cell:hover { transform: translateY(-2px); }
  td.cell.sel { border-color: var(--navy); }
  td.cell b { display: block; font: 400 25px/1 var(--head); letter-spacing: .02em; }
  td.cell small { font-size: 11.5px; color: rgba(18,35,63,.65); }
  td.nodata { text-align: center; color: var(--muted); }
  td.trend { text-align: center; font-weight: 700; font-size: 14px; white-space: nowrap; padding-left: 6px; }
  td.trend.up { color: var(--teal); } td.trend.down { color: var(--coral); } td.trend.same { color: var(--muted); }
  tr.avg td { padding-top: 10px; border-top: 2px dashed rgba(18,35,63,.25); }
  tr.avg td.avgv { text-align: center; font: 400 21px var(--head); }

  /* ---------- podium ---------- */
  .stage { background: var(--navy); color: #fff; border-radius: 16px; padding: 30px 20px 26px; }
  .stage h3 { text-align: center; font: 400 22px var(--head); letter-spacing: .05em; text-transform: uppercase; color: var(--gold); margin-bottom: 22px; }
  .podium { display: flex; justify-content: center; align-items: flex-end; gap: 10px; }
  .step { width: min(190px, 30%); text-align: center; }
  .step .who { font-weight: 700; font-size: clamp(14px, 2vw, 18px); margin-bottom: 2px; min-height: 2.4em; display: flex; align-items: flex-end; justify-content: center; line-height: 1.15; }
  .step .val { font-size: 13px; color: #aebbd2; margin-bottom: 8px; }
  .block { border-radius: 8px 8px 0 0; display: grid; place-items: center; font: 400 44px var(--head); color: var(--navy); }
  .step.p1 .block { height: 130px; background: linear-gradient(#ffd964, var(--gold)); }
  .step.p2 .block { height: 96px; background: linear-gradient(#e4e9f0, #b8c2d2); }
  .step.p3 .block { height: 70px; background: linear-gradient(#e0a070, #c98448); }
  .verdict { margin: 24px auto 0; max-width: 640px; text-align: center; background: rgba(255,255,255,.08); border: 2px dashed rgba(255,197,50,.6); border-radius: 12px; padding: 16px 18px; line-height: 1.5; }
  .verdict .big { font: 400 34px var(--head); color: var(--gold); letter-spacing: .02em; }

  .notes { font-size: 13.5px; color: var(--muted); line-height: 1.7; border-top: 2px dashed rgba(18,35,63,.25); padding-top: 18px; }
  .notes p { margin-bottom: 6px; }
  .notes b { color: var(--navy); }
  @media (prefers-reduced-motion: reduce) { * { transition: none !important; } }
</style>
</head>
<body>
<header class="hero">
  <div class="kicker">World Happiness Report files &middot; 2015&ndash;2019</div>
  <h1 id="headline"></h1>
  <p class="sub" id="sub"></p>
</header>

<main>
  <section>
    <h2>The track</h2>
    <p class="lead" id="tracklead"></p>
    <div class="legend" id="legend"><span class="lbl">Years</span></div>
    <div class="trackwrap"><svg id="track" role="img" aria-label="Finishing positions by category and year"></svg></div>
  </section>

  <section>
    <h2>The report card</h2>
    <p class="lead">Finishing place in each category, year by year. Click any cell to see the podium for it.</p>
    <div class="scroll"><table class="card" id="card"></table></div>
  </section>

  <section>
    <h2>The podium</h2>
    <div class="stage" id="stage"></div>
  </section>

  <div class="notes" id="notes"></div>
</main>
<div id="tip"></div>

<script>
const D = __DATA__;
const L = D.label;
const YC = ["#ffd23f", "#ffffff", "#7fd1ae", "#4cc9f0", "#1d3557"];
const NS = "http://www.w3.org/2000/svg";
const $ = id => document.getElementById(id);
function el(tag, cls, text) { const e = document.createElement(tag); if (cls) e.className = cls; if (text !== undefined) e.textContent = text; return e; }
function sv(tag, attrs, parent) { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; }
const ord = n => { const s = ["th", "st", "nd", "rd"], v = n % 100; return n + (s[(v - 20) % 10] || s[v] || s[0]); };

let sel = null;       // {m: metric index, y: year}
const visible = new Set(D.years);

/* ---------- hero ---------- */
const S = D.stats;
$("headline").innerHTML = L + ": <em>" + S.gold + "</em> gold medals";
const grouped = {};
S.best_where.forEach(([lab, y]) => { (grouped[lab] = grouped[lab] || []).push(y); });
const bestWhere = Object.keys(grouped).map(lab => lab + " in " + grouped[lab].join(", "));
$("sub").innerHTML = "Across <b>" + S.cells + "</b> category-years in your files, " + L + " finished <b>1st " + S.gold + " times</b>. " +
  "Its best finish was <b>" + ord(S.best_rank) + "</b> (" + bestWhere.join(", ") + ").";
$("tracklead").textContent = "Each lane is a category and each dot a year. The closer to the finish line on the right, the better the rank. " +
  "The gold zone is the podium (ranks 1\u20133). Hover a dot for details, click it for the podium.";

/* ---------- legend ---------- */
D.years.forEach((y, i) => {
  const b = el("button", "chip"); b.style.setProperty("--c", YC[i]);
  b.append(el("i"), document.createTextNode(String(y)));
  b.onclick = () => { visible.has(y) ? visible.delete(y) : visible.add(y); b.classList.toggle("off", !visible.has(y)); drawTrack(); };
  $("legend").append(b);
});

/* ---------- tooltip ---------- */
const tip = $("tip");
function showTip(e, m, y) {
  const c = D.cells[D.metrics[m].key][String(y)];
  const top = c.top[0];
  tip.innerHTML = "";
  const b = el("b", "", y + " \u00b7 " + D.metrics[m].label); tip.append(b, el("br"));
  tip.append(document.createTextNode(L + ": " + ord(c.rank) + " of " + c.n + " (value " + c.value.toFixed(3) + ")"), el("br"));
  tip.append(document.createTextNode("Gold: " + top[0] + " (" + top[2].toFixed(3) + ")"));
  tip.style.left = Math.min(e.clientX + 14, window.innerWidth - 280) + "px";
  tip.style.top = (e.clientY + 14) + "px"; tip.style.opacity = 1;
}
const hideTip = () => { tip.style.opacity = 0; };

/* ---------- track ---------- */
function drawTrack() {
  const svg = $("track"); svg.innerHTML = "";
  const W = 1000, LEFT = 220, RIGHT = 56, PLOTW = W - LEFT - RIGHT, LANE = 66, TOP = 54;
  const H = TOP + LANE * D.metrics.length + 14;
  svg.setAttribute("viewBox", "0 0 " + W + " " + H);
  const MAXR = D.max_rank;
  const x = r => LEFT + (1 - (r - 1) / (MAXR - 1)) * PLOTW;
  const endX = LEFT + PLOTW;

  const defs = sv("defs", {}, svg);
  const pat = sv("pattern", { id: "chk", width: 16, height: 16, patternUnits: "userSpaceOnUse" }, defs);
  sv("rect", { width: 16, height: 16, fill: "#fff" }, pat);
  sv("rect", { width: 8, height: 8, fill: "#12233f" }, pat);
  sv("rect", { x: 8, y: 8, width: 8, height: 8, fill: "#12233f" }, pat);

  D.metrics.forEach((m, i) => {
    const y0 = TOP + i * LANE;
    sv("rect", { x: LEFT, y: y0, width: PLOTW, height: LANE, fill: i % 2 ? "#cc5f37" : "#c4552e" }, svg);
    sv("line", { x1: LEFT, x2: endX, y1: y0, y2: y0, stroke: "#fff", "stroke-width": 2, opacity: .85 }, svg);
    const t = sv("text", { x: LEFT - 14, y: y0 + LANE / 2 + 5, "text-anchor": "end", "font-size": 17, "font-weight": 700, fill: "#12233f" }, svg);
    t.textContent = m.label;
  });
  const yb = TOP + D.metrics.length * LANE;
  sv("line", { x1: LEFT, x2: endX, y1: yb, y2: yb, stroke: "#fff", "stroke-width": 2, opacity: .85 }, svg);

  /* podium zone (ranks 1-3) */
  sv("rect", { x: x(3), y: TOP, width: endX - x(3), height: yb - TOP, fill: "#ffc532", opacity: .35 }, svg);

  /* rank ticks */
  [150, 125, 100, 75, 50, 25, 10].filter(r => r < MAXR).forEach(r => {
    sv("line", { x1: x(r), x2: x(r), y1: TOP, y2: yb, stroke: "#fff", "stroke-width": 1, "stroke-dasharray": "3 5", opacity: .5 }, svg);
    const t = sv("text", { x: x(r), y: TOP - 10, "text-anchor": "middle", "font-size": 12.5, fill: "#5d6a80", "font-weight": 600 }, svg);
    t.textContent = "#" + r;
  });
  const st = sv("text", { x: LEFT, y: TOP - 28, "font-size": 12.5, "font-weight": 700, fill: "#12233f", "letter-spacing": 2 }, svg); st.textContent = "START (last place)";
  const fn = sv("text", { x: endX + 14, y: TOP - 28, "text-anchor": "end", "font-size": 12.5, "font-weight": 700, fill: "#12233f", "letter-spacing": 2 }, svg); fn.textContent = "FINISH \u00b7 1ST";

  /* finish line */
  sv("rect", { x: endX, y: TOP, width: 16, height: yb - TOP, fill: "url(#chk)" }, svg);

  /* runners */
  D.metrics.forEach((m, mi) => {
    const cy0 = TOP + mi * LANE + LANE / 2;
    const pts = D.years.filter(y => visible.has(y) && D.cells[m.key][String(y)]);
    if (pts.length > 1) {
      const rs = pts.map(y => D.cells[m.key][String(y)].rank);
      sv("line", { x1: x(Math.max(...rs)), x2: x(Math.min(...rs)), y1: cy0, y2: cy0, stroke: "#fff", "stroke-width": 3, opacity: .55, "stroke-linecap": "round" }, svg);
    }
    pts.forEach(y => {
      const yi = D.years.indexOf(y);
      const c = D.cells[m.key][String(y)];
      const cy = cy0 + (yi - 2) * 9.5;
      if (sel && sel.m === mi && sel.y === y) sv("circle", { cx: x(c.rank), cy, r: 12, fill: "none", stroke: "#12233f", "stroke-width": 3 }, svg);
      const dot = sv("circle", { class: "dot", cx: x(c.rank), cy, r: 6.5, fill: YC[yi], stroke: "#12233f", "stroke-width": 1.6, tabindex: 0 }, svg);
      dot.addEventListener("mousemove", e => showTip(e, mi, y));
      dot.addEventListener("mouseleave", hideTip);
      dot.addEventListener("click", () => select(mi, y));
      dot.addEventListener("keydown", e => { if (e.key === "Enter") select(mi, y); });
    });
  });
}

/* ---------- report card ---------- */
function mix(p) {   // p: 0 (1st) .. 1 (last)  -> teal .. coral, light
  const a = [160, 222, 205], b = [243, 160, 138];
  const t = Math.min(1, p * 1.6);
  return "rgb(" + a.map((v, i) => Math.round(v + (b[i] - v) * t)).join(",") + ")";
}
function drawCard() {
  const t = $("card"); t.innerHTML = "";
  const head = el("tr"); head.append(el("th", "row", "Category"));
  D.years.forEach(y => head.append(el("th", "", String(y))));
  head.append(el("th", "", D.years[0] + " \u2192 " + D.years[D.years.length - 1]));
  t.append(head);
  D.metrics.forEach((m, mi) => {
    const tr = el("tr"); tr.append(el("td", "row", m.label));
    D.years.forEach(y => {
      const c = D.cells[m.key][String(y)];
      if (!c) { tr.append(el("td", "nodata", "no data")); return; }
      const td = el("td", "cell"); td.tabIndex = 0;
      td.style.setProperty("--bg", mix((c.rank - 1) / (c.n - 1)));
      td.append(el("b", "", "#" + c.rank), el("small", "", "of " + c.n));
      if (sel && sel.m === mi && sel.y === y) td.classList.add("sel");
      td.onclick = () => select(mi, y);
      td.onkeydown = e => { if (e.key === "Enter") select(mi, y); };
      tr.append(td);
    });
    const a = D.cells[m.key][String(D.years[0])], b = D.cells[m.key][String(D.years[D.years.length - 1])];
    const tdT = el("td", "trend");
    if (a && b) {
      const d = a.rank - b.rank;
      if (d > 0) { tdT.classList.add("up"); tdT.textContent = "\u25B2 up " + d; }
      else if (d < 0) { tdT.classList.add("down"); tdT.textContent = "\u25BC down " + (-d); }
      else { tdT.classList.add("same"); tdT.textContent = "no change"; }
    } else tdT.textContent = "\u2014";
    tr.append(tdT); t.append(tr);
  });
  const avg = el("tr", "avg"); avg.append(el("td", "row", "Average place (7 categories)"));
  D.years.forEach(y => { const v = S.avg_rank[String(y)]; avg.append(el("td", "avgv", v === null ? "\u2014" : v.toFixed(1))); });
  avg.append(el("td"));
  t.append(avg);
}

/* ---------- podium ---------- */
function drawStage() {
  const st = $("stage"); st.innerHTML = "";
  if (!sel) return;
  const m = D.metrics[sel.m], c = D.cells[m.key][String(sel.y)];
  st.append(el("h3", "", m.label + " \u00b7 " + sel.y));
  const pod = el("div", "podium");
  [1, 0, 2].forEach(i => {
    const t = c.top[i];
    const step = el("div", "step p" + (i + 1));
    step.append(el("div", "who", t[0]), el("div", "val", t[2].toFixed(3)), el("div", "block", String(t[1])));
    pod.append(step);
  });
  st.append(pod);
  const v = el("div", "verdict");
  v.append(el("div", "big", L + " finished " + ord(c.rank) + " of " + c.n));
  const gold = c.top[0];
  const gapVal = (gold[2] - c.value);
  v.append(el("div", "", L + "'s value: " + c.value.toFixed(3) + ". Gold (" + gold[0] + "): " + gold[2].toFixed(3) +
    (gapVal > 0 ? ", a gap of " + gapVal.toFixed(3) + "." : ".") + " That is " + (c.rank - 1) + " countr" + (c.rank - 1 === 1 ? "y" : "ies") + " ahead of " + L + "."));
  st.append(v);
}

function select(m, y) { sel = { m, y }; drawTrack(); drawCard(); drawStage(); }

/* ---------- notes ---------- */
(function notes() {
  const n = $("notes");
  const p1 = el("p"); p1.append(el("b", "", "How ranks work: "), document.createTextNode(
    "in each year, every country with a value in that year's file is ranked from highest to lowest on that category (1 = best). Tied countries share a rank. 'Of N' is how many countries had a value."));
  const p2 = el("p"); p2.append(el("b", "", "What this covers: "), document.createTextNode(
    "only the 7 measures in your files. It shows where the " + L + " places on those, not on anything else. Rankings use each year's own list of countries, so the number of countries changes slightly between years."));
  n.append(p1, p2);
  if (D.missing.length) {
    const p3 = el("p"); p3.append(el("b", "", "Missing in the files: "), document.createTextNode(D.missing.map(x => x[0] + " " + x[1]).join(", ") + " \u2014 left blank, not estimated."));
    n.append(p3);
  }
  const p4 = el("p"); p4.append(el("b", "", "Naming: "), document.createTextNode(
    "'Family' (2015\u20132017) and 'Social support' (2018\u20132019) are treated as the same category, as are 'Freedom' and 'Freedom to make life choices', and 'Trust (Government Corruption)' and 'Perceptions of corruption'."));
  n.append(p4);
})();

/* default selection = the best finish */
(function init() {
  const [lab, y] = S.best_where[0];
  select(D.metrics.findIndex(m => m.label === lab), y);
})();
</script>
</body>
</html>
"""


if __name__ == "__main__":
    main()