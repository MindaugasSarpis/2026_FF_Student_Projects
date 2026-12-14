"""
Higher or Lower? - the country data card game (2015-2019)
---------------------------------------------------------
Pick a category and a year. The left card is a country with its number; the
right card is another country with its number hidden. Guess whether the hidden
number is HIGHER or LOWER than the one on the left. Get it right and the right
card moves left and a new challenger is dealt. One wrong guess ends the run.

  - Mouse: click the HIGHER / LOWER chips.  Keyboard: Up / Down arrows, Enter.
  - Your best streak for each category + year is remembered in the browser.

Every number in the game comes straight from your CSV files. Before the page is
saved, the script recomputes every value and rank from the raw rows with a
separate method and stops if anything differs. Countries with no value for a
category in a year are simply not dealt for that category and year.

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
OUTPUT_HTML = DATA_DIR / "higher_or_lower.html"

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


def build() -> dict:
    data = {}
    for y in YEARS:
        df = pd.read_csv(DATA_DIR / f"{y}.csv")
        names = df[first_existing(df, COUNTRY_COLS)].map(canon)
        if names.duplicated().any():
            raise ValueError(f"{y}: duplicate country names {names[names.duplicated()].tolist()}")
        data[str(y)] = {}
        for key, _label, cols in METRICS:
            t = pd.DataFrame({"country": names, "v": pd.to_numeric(df[first_existing(df, cols)], errors="coerce")})
            t = t.dropna(subset=["v"])           # no value in the file -> not in the game
            t["rank"] = t["v"].rank(ascending=False, method="min").astype(int)
            n = len(t)
            data[str(y)][key] = [[c, round(float(v), 6), int(r), n] for c, v, r in zip(t["country"], t["v"], t["rank"])]
    return {"years": YEARS, "metrics": [{"key": k, "label": lab} for k, lab, _ in METRICS], "data": data}


def verify(game: dict) -> None:
    """Recompute each value and rank from the raw CSV rows with plain loops."""
    checked = 0
    for y in YEARS:
        df = pd.read_csv(DATA_DIR / f"{y}.csv")
        names = [canon(n) for n in df[first_existing(df, COUNTRY_COLS)]]
        for key, label, cols in METRICS:
            raw = list(pd.to_numeric(df[first_existing(df, cols)], errors="coerce"))
            column = [(n, float(v)) for n, v in zip(names, raw) if not pd.isna(v)]
            shown = game["data"][str(y)][key]
            if sorted(n for n, _ in column) != sorted(r[0] for r in shown):
                raise ValueError(f"{y} {label}: country list differs from the file")
            lookup = dict(column)
            for country, value, rank, n in shown:
                expect_rank = 1 + sum(1 for _, w in column if w > lookup[country])
                if abs(value - lookup[country]) > 1e-6 or rank != expect_rank or n != len(column):
                    raise ValueError(f"{y} {label} {country}: page ({value}, #{rank}/{n}) vs file "
                                     f"({lookup[country]}, #{expect_rank}/{len(column)})")
                checked += 1
    print(f"Verified: {checked} country values and ranks match the CSV files.")


def main() -> None:
    game = build()
    verify(game)
    html = HTML.replace("__DATA__", json.dumps(game, allow_nan=False))
    OUTPUT_HTML.write_text(html, encoding="utf-8")
    print(f"Saved: {OUTPUT_HTML}")
    webbrowser.open(OUTPUT_HTML.as_uri())


HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Higher or Lower?</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700;900&family=Nunito:wght@600;800&display=swap" rel="stylesheet">
<style>
  :root {
    --felt1: #1f6b4a; --felt2: #0f3a28;
    --wood1: #6b4326; --wood2: #3f2615;
    --card: #fbf4e2; --ink: #2a2118; --red: #c0392b; --gold: #e8bd4f;
    --serif: "Playfair Display", Georgia, "Times New Roman", serif;
    --sans: "Nunito", "Trebuchet MS", system-ui, sans-serif;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    min-height: 100vh; font-family: var(--sans); color: #fff;
    background: radial-gradient(ellipse at 50% 35%, var(--felt1), var(--felt2) 75%);
    background-attachment: fixed;
  }
  body::before {      /* felt grain */
    content: ""; position: fixed; inset: 0; pointer-events: none; opacity: .5;
    background-image: radial-gradient(rgba(255,255,255,.05) 1px, transparent 1.2px); background-size: 5px 5px;
  }

  /* ---------- wooden rail ---------- */
  .rail {
    position: relative; display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 14px 28px;
    padding: 16px 28px; background: linear-gradient(var(--wood1), var(--wood2)); border-bottom: 5px solid #2a190d;
    box-shadow: 0 6px 20px rgba(0,0,0,.45);
  }
  h1 { font: 900 clamp(26px, 4vw, 38px) var(--serif); letter-spacing: .01em; }
  h1 span { color: var(--gold); font-style: italic; font-weight: 700; }
  .pickers { display: flex; gap: 14px; flex-wrap: wrap; }
  .pickers label { font-size: 11px; letter-spacing: .18em; text-transform: uppercase; color: #e9d4b4; display: block; font-weight: 800; }
  select {
    margin-top: 3px; font: 800 16px var(--sans); color: var(--ink); background: var(--card); border: 2px solid var(--gold);
    border-radius: 8px; padding: 7px 10px; cursor: pointer;
  }
  select:focus-visible, .chip:focus-visible, .btn:focus-visible { outline: 3px solid var(--gold); outline-offset: 3px; }
  .score { display: flex; gap: 12px; }
  .score div { background: rgba(0,0,0,.3); border: 2px solid rgba(232,189,79,.5); border-radius: 10px; padding: 6px 16px; text-align: center; font-size: 11px; letter-spacing: .16em; text-transform: uppercase; color: #e9d4b4; font-weight: 800; }
  .score b { display: block; font: 900 28px var(--serif); color: #fff; letter-spacing: 0; line-height: 1.1; }

  /* ---------- table ---------- */
  main { max-width: 980px; margin: 0 auto; padding: 26px 18px 40px; text-align: center; position: relative; }
  .prompt { font: 700 clamp(18px, 2.6vw, 24px) var(--serif); min-height: 2.6em; margin-bottom: 18px; line-height: 1.3; }
  .prompt b { color: var(--gold); }
  .cards { display: flex; justify-content: center; align-items: center; gap: clamp(10px, 3vw, 40px); }
  @media (max-width: 640px) { .cards { flex-direction: column; } }
  .vs { font: 900 italic 22px var(--serif); color: var(--gold); text-shadow: 0 2px 6px rgba(0,0,0,.5); }

  .card {
    width: min(310px, 78vw); aspect-ratio: 3 / 4.15; background: linear-gradient(160deg, #fffaf0, var(--card)); color: var(--ink);
    border-radius: 18px; position: relative; box-shadow: 0 14px 30px rgba(0,0,0,.5), inset 0 0 0 7px #fbf4e2, inset 0 0 0 9px rgba(184,134,11,.55);
    display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 22px 26px;
  }
  .card.deal { animation: deal .55s cubic-bezier(.2, .9, .3, 1) both; }
  .card.shift { animation: shift .45s ease both; }
  @keyframes deal { from { transform: translateX(120px) rotate(8deg); opacity: 0; } to { transform: none; opacity: 1; } }
  @keyframes shift { from { transform: translateX(60px); } to { transform: none; } }
  .corner { position: absolute; display: flex; flex-direction: column; align-items: center; font: 900 17px/1.05 var(--serif); }
  .corner .suit { font-size: 24px; }
  .corner.tl { top: 18px; left: 20px; } .corner.br { bottom: 18px; right: 20px; transform: rotate(180deg); }
  .corner.red { color: var(--red); }
  .cname { font: 900 clamp(24px, 3.6vw, 34px)/1.12 var(--serif); margin-bottom: 16px; min-height: 2.3em; display: flex; align-items: center; justify-content: center; }
  .vwrap { perspective: 800px; width: 100%; height: 38%; }
  .flip { position: relative; width: 100%; height: 100%; transition: transform .6s; transform-style: preserve-3d; }
  .flip.flipped { transform: rotateY(180deg); }
  .front, .back { position: absolute; inset: 0; border-radius: 12px; backface-visibility: hidden; display: flex; flex-direction: column; align-items: center; justify-content: center; }
  .front {
    color: var(--gold); font: 900 58px var(--serif);
    background: repeating-linear-gradient(45deg, #8e1f2c 0 8px, #751824 8px 16px); border: 3px solid #fbf4e2; box-shadow: inset 0 0 0 2px #8e1f2c, 0 0 0 2px #8e1f2c;
  }
  .back { transform: rotateY(180deg); border: 3px dashed rgba(42,33,24,.35); }
  .back .num { font: 900 clamp(40px, 6vw, 56px)/1 var(--serif); letter-spacing: -.01em; }
  .back .rank { font-size: 14px; font-weight: 800; color: #6c5c47; margin-top: 4px; }
  .back.good .num { color: #1c7c4a; } .back.bad .num { color: var(--red); }
  .clabel { margin-top: 10px; font-size: 12px; letter-spacing: .16em; text-transform: uppercase; font-weight: 800; color: #7a6a53; }

  /* ---------- chips ---------- */
  .actions { display: flex; justify-content: center; gap: 34px; margin: 28px 0 8px; }
  .chip {
    all: unset; cursor: pointer; width: 112px; height: 112px; border-radius: 50%; display: grid; place-items: center; text-align: center;
    font: 900 17px/1.15 var(--serif); letter-spacing: .04em; color: #fff; position: relative;
    box-shadow: 0 8px 0 rgba(0,0,0,.35), 0 12px 22px rgba(0,0,0,.4); transition: transform .12s, box-shadow .12s, opacity .2s;
  }
  .chip::before { content: ""; position: absolute; inset: 7px; border-radius: 50%; border: 3px dashed rgba(255,255,255,.75); }
  .chip.up { background: radial-gradient(circle at 35% 30%, #e25b4a, #a52a1c); }
  .chip.down { background: radial-gradient(circle at 35% 30%, #4b86d6, #1e4a93); }
  .chip:hover:not(:disabled) { transform: translateY(-3px); }
  .chip:active:not(:disabled) { transform: translateY(4px); box-shadow: 0 3px 0 rgba(0,0,0,.35); }
  .chip:disabled { opacity: .35; cursor: default; }
  .chip span { font-size: 26px; display: block; }

  .verdict { min-height: 3.2em; margin-top: 16px; font: 700 20px/1.4 var(--serif); }
  .verdict.good { color: #8df0b4; } .verdict.bad { color: #ffaaa0; }
  .foot { max-width: 760px; margin: 18px auto 0; font-size: 13px; color: #b9d8c6; line-height: 1.6; }

  /* ---------- game over ---------- */
  .over { position: absolute; inset: 0; background: rgba(8, 28, 19, .86); display: none; align-items: center; justify-content: center; z-index: 5; border-radius: 12px; }
  .over.show { display: flex; animation: fade .3s ease both; }
  @keyframes fade { from { opacity: 0; } to { opacity: 1; } }
  .overbox { background: var(--card); color: var(--ink); border-radius: 18px; padding: 30px 38px; box-shadow: 0 20px 50px rgba(0,0,0,.6), inset 0 0 0 7px var(--card), inset 0 0 0 9px rgba(184,134,11,.55); max-width: 92%; }
  .overbox h2 { font: 900 44px var(--serif); color: var(--red); }
  .overbox p { margin: 8px 0; font-size: 17px; line-height: 1.5; }
  .overbox .big { font: 900 54px var(--serif); line-height: 1; }
  .btn { all: unset; cursor: pointer; margin-top: 14px; background: var(--ink); color: var(--card); padding: 11px 26px; border-radius: 999px; font: 800 16px var(--sans); letter-spacing: .06em; transition: transform .1s; }
  .btn:hover { transform: translateY(-2px); }
  @media (prefers-reduced-motion: reduce) { * { animation: none !important; transition: none !important; } }
</style>
</head>
<body>
<header class="rail">
  <h1>Higher <span>or</span> Lower?</h1>
  <div class="pickers">
    <div><label for="metric">Category</label><select id="metric"></select></div>
    <div><label for="year">Year</label><select id="year"></select></div>
  </div>
  <div class="score"><div>Streak<b id="streak">0</b></div><div>Best<b id="best">0</b></div></div>
</header>

<main>
  <div class="prompt" id="prompt"></div>
  <div class="cards">
    <div class="card" id="left"></div>
    <div class="vs">VS</div>
    <div class="card" id="right"></div>
  </div>
  <div class="actions">
    <button class="chip up" id="hi"><div><span>&#9650;</span>HIGHER</div></button>
    <button class="chip down" id="lo"><div><span>&#9660;</span>LOWER</div></button>
  </div>
  <div class="verdict" id="verdict"></div>
  <p class="foot" id="foot"></p>

  <div class="over" id="over">
    <div class="overbox">
      <h2 id="overTitle">Bust!</h2>
      <p id="overMsg"></p>
      <div class="big" id="overStreak">0</div>
      <p>correct in a row</p>
      <p id="overBest"></p>
      <button class="btn" id="again">Play again</button>
    </div>
  </div>
</main>

<script>
const G = __DATA__;
const SUITS = ["\u2665", "\u2666", "\u2663", "\u2660", "\u2605", "\u25CF", "\u25B2"];
const RED = new Set([0, 1]);
const $ = id => document.getElementById(id);
function el(tag, cls, text) { const e = document.createElement(tag); if (cls) e.className = cls; if (text !== undefined) e.textContent = text; return e; }
const fmt = v => v.toFixed(3);

let metricIdx = 1, year = 2015;          // default: 2015, GDP per capita
let pool, deck, left, right, streak, best, state, token = 0;

G.metrics.forEach((m, i) => { const o = el("option", "", m.label); o.value = i; $("metric").append(o); });
G.years.forEach(y => { const o = el("option", "", String(y)); o.value = y; $("year").append(o); });
$("metric").value = metricIdx; $("year").value = year;

const bestKey = () => "higherlower:" + year + ":" + G.metrics[metricIdx].key;
function loadBest() { try { return Number(localStorage.getItem(bestKey())) || 0; } catch (e) { return 0; } }
function saveBest(v) { try { localStorage.setItem(bestKey(), String(v)); } catch (e) { /* storage not available: fine */ } }

function shuffle(a) { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
const toCard = r => ({ c: r[0], v: r[1], r: r[2], n: r[3] });
const sameShown = (a, b) => fmt(a.v) === fmt(b.v);   // never deal two cards that look equal

function draw(against) {
  for (let pass = 0; pass < 2; pass++) {
    for (let i = deck.length - 1; i >= 0; i--) {
      if (deck[i].c !== against.c && !sameShown(deck[i], against)) return deck.splice(i, 1)[0];
    }
    deck = shuffle(pool.filter(x => x.c !== against.c));      // deck used up: reshuffle
  }
  return null;
}

function cardFace(c, side, revealed) {
  const root = el("div");
  const suit = SUITS[metricIdx], red = RED.has(metricIdx) ? " red" : "";
  [["tl"], ["br"]].forEach(([pos]) => {
    const k = el("div", "corner " + pos + red); k.append(el("span", "suit", suit), el("span", "", String(year)));
    root.append(k);
  });
  root.append(el("div", "cname", c.c));
  const vw = el("div", "vwrap"), fl = el("div", "flip" + (revealed ? " flipped" : ""));
  fl.append(el("div", "front", "?"));
  const back = el("div", "back"); back.append(el("div", "num", fmt(c.v)), el("div", "rank", "#" + c.r + " of " + c.n));
  fl.append(back); vw.append(fl); root.append(vw);
  root.append(el("div", "clabel", G.metrics[metricIdx].label));
  return { root, flip: fl, back };
}

function render(animate) {
  const L = cardFace(left, "left", true), R = cardFace(right, "right", false);
  $("left").replaceChildren(...L.root.childNodes); $("right").replaceChildren(...R.root.childNodes);
  rightFlip = $("right").querySelector(".flip"); rightBack = $("right").querySelector(".back");
  $("left").className = "card" + (animate ? " shift" : ""); $("right").className = "card" + (animate ? " deal" : "");
  $("prompt").innerHTML = "";
  $("prompt").append(document.createTextNode("Does "), el("b", "", right.c), document.createTextNode(" have a higher or lower " + G.metrics[metricIdx].label + " than "), el("b", "", left.c), document.createTextNode(" in " + year + "?"));
  $("verdict").textContent = ""; $("verdict").className = "verdict";
  $("hi").disabled = $("lo").disabled = false;
  $("streak").textContent = streak; $("best").textContent = best;
}
let rightFlip, rightBack;

function startGame() {
  token++;
  metricIdx = Number($("metric").value); year = Number($("year").value);
  pool = G.data[String(year)][G.metrics[metricIdx].key].map(toCard);
  deck = shuffle(pool.slice());
  left = deck.pop(); right = draw(left);
  streak = 0; best = loadBest(); state = "guess";
  $("over").classList.remove("show");
  $("foot").textContent = "Numbers are exactly the values in your " + year + " file (" + pool.length + " countries have a value for this category). " +
    "Note: these are the Happiness Report's modelled contributions to each country's happiness score, not raw figures like dollars or years.";
  render(false);
}

function guess(dir) {
  if (state !== "guess") return;
  state = "reveal"; const my = token;
  $("hi").disabled = $("lo").disabled = true;
  const correct = dir === "higher" ? right.v > left.v : right.v < left.v;
  rightBack.classList.add(correct ? "good" : "bad");
  rightFlip.classList.add("flipped");
  const word = right.v > left.v ? "higher" : "lower";
  const v = $("verdict"); v.className = "verdict " + (correct ? "good" : "bad");
  v.textContent = (correct ? "Correct! " : "Not quite. ") + right.c + " is " + word + " (" + fmt(right.v) + " vs " + fmt(left.v) + ").";
  if (correct) {
    streak++; $("streak").textContent = streak;
    if (streak > best) { best = streak; saveBest(best); $("best").textContent = best; }
    setTimeout(() => {
      if (my !== token) return;
      left = right; right = draw(left);
      if (!right) return finish(true);
      state = "guess"; render(true);
    }, 1700);
  } else {
    setTimeout(() => { if (my === token) finish(false); }, 1700);
  }
}

function finish(cleared) {
  state = "over";
  $("overTitle").textContent = cleared ? "Deck cleared!" : "Bust!";
  $("overTitle").style.color = cleared ? "#1c7c4a" : "";
  $("overMsg").textContent = cleared ? "You've been through every card in this deck." : G.metrics[metricIdx].label + " \u00b7 " + year;
  $("overStreak").textContent = streak;
  $("overBest").textContent = "Best for this category and year: " + best;
  $("over").classList.add("show");
  $("again").focus();
}

$("hi").onclick = () => guess("higher");
$("lo").onclick = () => guess("lower");
$("again").onclick = startGame;
$("metric").onchange = startGame; $("year").onchange = startGame;
document.addEventListener("keydown", e => {
  if (e.target.tagName === "SELECT") return;
  if (e.key === "ArrowUp") { e.preventDefault(); guess("higher"); }
  if (e.key === "ArrowDown") { e.preventDefault(); guess("lower"); }
  if (e.key === "Enter" && state === "over") startGame();
});

startGame();
</script>
</body>
</html>
"""


if __name__ == "__main__":
    main()