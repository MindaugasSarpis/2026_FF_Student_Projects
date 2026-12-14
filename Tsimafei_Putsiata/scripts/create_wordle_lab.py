import csv
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / 'data/raw'
PROCESSED_DIR = ROOT / 'data/processed'
OUTPUT_FILE = ROOT / 'results' / 'index.html'

VIEWS = ('home', 'results', 'openers', 'letters', 'rate')
NAV_ITEMS = (
    ('home', 'Overview', 'M3 10.5 12 3l9 7.5v9a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 19.5z M9 21v-8h6v8'),
    ('results', 'Results', 'M5 20V10 M12 20V4 M19 20v-7'),
    ('openers', 'Openers', 'm12 3 2.7 5.5 6.1.9-4.4 4.3 1 6.1-5.4-2.9-5.4 2.9 1-6.1-4.4-4.3 6.1-.9z'),
    ('letters', 'Letters', 'M4 4h6v6H4z M14 4h6v6h-6z M4 14h6v6H4z M14 14h6v6h-6z'),
    ('rate', 'Rate a word', 'M20 6 9 17l-5-5 M20 12v7a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h10'),
)

HTML = r'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#eceef2">
<meta name="description" content="Explore Wordle strategy results, opening words, letter patterns, and rate your own opener.">
<title>Wordle Lab</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700;12..96,800&family=DM+Sans:wght@400;500;700&display=swap" rel="stylesheet">
<style>
:root {
  color-scheme: light;
  --bg: #eceef2;
  --panel: #ffffff;
  --panel2: #f4f5f8;
  --ink: #171a22;
  --muted: #5d6472;
  --line: #d9dce4;
  --green: #5c9a5f;
  --yellow: #cfae3e;
  --gray: #868b96;
  --error: #c4503f;
  --focus: #cfae3e;
  --shadow: 0 1px 0 rgba(20,24,40,.04), 0 12px 32px -16px rgba(20,24,40,.25);
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    color-scheme: dark;
    --bg: #12141a;
    --panel: #1c1f27;
    --panel2: #242832;
    --ink: #eef0f5;
    --muted: #a1a8b7;
    --line: #303542;
    --shadow: 0 12px 32px -16px rgba(0,0,0,.7);
  }
}
:root[data-theme="dark"] {
  color-scheme: dark;
  --bg: #12141a;
  --panel: #1c1f27;
  --panel2: #242832;
  --ink: #eef0f5;
  --muted: #a1a8b7;
  --line: #303542;
  --shadow: 0 12px 32px -16px rgba(0,0,0,.7);
}
:root[data-theme="light"] {
  color-scheme: light;
  --bg: #eceef2;
  --panel: #ffffff;
  --panel2: #f4f5f8;
  --ink: #171a22;
  --muted: #5d6472;
  --line: #d9dce4;
  --shadow: 0 1px 0 rgba(20,24,40,.04), 0 12px 32px -16px rgba(20,24,40,.25);
}
* { box-sizing: border-box; }
html { min-height: 100%; scroll-behavior: smooth; }
body {
  min-width: 320px;
  min-height: 100vh;
  margin: 0;
  padding-top: env(safe-area-inset-top);
  padding-bottom: env(safe-area-inset-bottom);
  background: var(--bg);
  color: var(--ink);
  font-family: "DM Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  transition: background .2s ease, color .2s ease;
}
button, input { font: inherit; }
button { color: inherit; }
button:focus-visible, input:focus-visible, summary:focus-visible, a:focus-visible {
  outline: 3px solid var(--focus);
  outline-offset: 3px;
}
.app-shell { display: grid; grid-template-columns: 244px minmax(0, 1fr); min-height: 100vh; }
.sidebar {
  position: sticky;
  top: 0;
  display: flex;
  flex-direction: column;
  height: 100vh;
  padding: 28px 18px 22px;
  border-right: 1px solid var(--line);
  background: var(--bg);
}
.brand { display: flex; align-items: center; gap: 11px; padding: 0 12px; font: 800 1.25rem/1 "Bricolage Grotesque", "Arial Black", sans-serif; letter-spacing: -.035em; }
.brand-mark { display: grid; grid-template-columns: repeat(2, 13px); gap: 3px; }
.brand-mark i { width: 13px; height: 13px; border-radius: 4px; background: var(--green); }
.brand-mark i:nth-child(2) { background: var(--yellow); }
.brand-mark i:nth-child(3) { background: var(--gray); }
.sidebar-nav { position: relative; display: grid; gap: 5px; margin-top: 42px; }
.nav-pill { position: absolute; z-index: 0; top: 0; left: 0; width: 100%; height: 54px; border-radius: 14px; background: var(--panel); box-shadow: var(--shadow); transform: translate(0,0); transition: transform .45s cubic-bezier(.3,1.2,.4,1), width .35s ease, height .35s ease; pointer-events: none; }
.nav-item { position: relative; z-index: 1; display: flex; align-items: center; gap: 14px; width: 100%; min-height: 54px; padding: 0 14px; border: 0; border-radius: 14px; background: transparent; color: var(--muted); text-align: left; cursor: pointer; transition: color .18s ease; }
.nav-item[aria-current="page"] { color: var(--ink); font-weight: 700; }
.nav-item svg { width: 20px; height: 20px; flex: 0 0 20px; fill: none; stroke: currentColor; stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; }
.nav-item span { font-size: .95rem; }
.theme-button { display: flex; align-items: center; gap: 9px; width: max-content; margin: auto 0 0 8px; padding: 10px 13px; border: 1px solid var(--line); border-radius: 999px; background: transparent; color: var(--muted); cursor: pointer; }
.theme-button svg { width: 17px; height: 17px; fill: none; stroke: currentColor; stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; }
.main-column { min-width: 0; width: 100%; max-width: 1040px; padding: 44px clamp(20px,5vw,64px) 64px; }
.view { display: none; min-height: calc(100vh - 108px); }
.view.active { display: block; }
.view.live { animation: view-in .5s cubic-bezier(.2,.9,.2,1) both; }
@keyframes view-in { from { opacity: 0; transform: translateY(14px) scale(.99); } to { opacity: 1; transform: translateY(0) scale(1); } }
h1, h2, h3, p { margin-top: 0; }
h1, h2, h3, .stat-value, .gauge-number, .rank-number, .letter-percent, .bar-count {
  font-family: "Bricolage Grotesque", "Arial Black", sans-serif;
  letter-spacing: -.035em;
}
h1 { max-width: 11ch; margin-bottom: 20px; font-size: clamp(2.6rem,6.2vw,4.8rem); font-weight: 800; line-height: 1.02; }
h2 { max-width: 18ch; margin-bottom: 15px; font-size: clamp(1.9rem,4vw,2.9rem); font-weight: 800; line-height: 1.02; }
h3 { margin-bottom: 8px; font-size: 1.15rem; font-weight: 700; line-height: 1.02; }
.lede { max-width: 56ch; margin-bottom: 24px; color: var(--muted); font-size: clamp(1.05rem,1.8vw,1.22rem); line-height: 1.55; }
.card { border-radius: 22px; background: var(--panel); padding: clamp(18px,3vw,30px); box-shadow: var(--shadow); }
.button { display: inline-flex; align-items: center; justify-content: center; gap: 9px; min-height: 50px; padding: 14px 22px; border: 0; border-radius: 14px; background: var(--ink); color: var(--bg); font-weight: 700; text-decoration: none; cursor: pointer; transition: transform .18s ease, box-shadow .18s ease, background .18s ease; }
.button:hover { transform: translateY(-2px); }
.button:active { transform: scale(.97); }
.button.alt { background: var(--panel); color: var(--ink); box-shadow: var(--shadow); }
.button.small { min-height: 44px; padding: 11px 16px; }
.pager { display: flex; justify-content: space-between; gap: 12px; margin-top: 30px; }
.pager .button:only-child { margin-left: auto; }
.hero { display: grid; grid-template-columns: minmax(0,1.1fr) minmax(280px,.9fr); gap: clamp(24px,5vw,60px); align-items: center; }
.hero-copy .actions { display: flex; flex-wrap: wrap; gap: 12px; }
.board-card { border-radius: 26px; padding: 26px; }
.word-board { display: grid; gap: 8px; width: max-content; max-width: 100%; margin: 0 auto; perspective: 700px; }
.board-row { display: grid; grid-template-columns: repeat(5,56px); gap: 8px; }
.tile { display: grid; place-items: center; width: 56px; height: 56px; border-radius: 10px; background: var(--c,var(--panel2)); color: white; font: 800 1.75rem/1 "Bricolage Grotesque", "Arial Black", sans-serif; text-transform: uppercase; }
.board-tile { background: var(--panel2); color: transparent; transform: rotateX(0); }
.live .board-tile, .live .opener-tile, .live .letter-tile, .live .result-letter-tile { animation: tile-flip .7s both; animation-delay: var(--delay,0s); }
@keyframes tile-flip {
  0% { transform: rotateX(0); background: var(--panel2); color: transparent; }
  49% { transform: rotateX(90deg); background: var(--panel2); color: transparent; }
  50% { transform: rotateX(90deg); background: var(--c); color: #fff; }
  100% { transform: rotateX(0); background: var(--c); color: #fff; }
}
.stats-grid { display: grid; grid-template-columns: repeat(2,minmax(0,1fr)); gap: 16px; margin-top: 24px; }
.stat-card { min-height: 150px; }
.stat-value { display: block; margin-bottom: 4px; color: var(--green); font-size: clamp(2.4rem,5vw,3.6rem); font-weight: 800; line-height: 1; }
.stat-caption { margin-bottom: 8px; font-weight: 700; }
.muted { color: var(--muted); }
.stat-card .muted { margin-bottom: 0; font-size: .92rem; line-height: 1.45; }
.chart-card { margin: 20px 0; }
.chart { display: grid; grid-template-columns: repeat(6,minmax(0,1fr)); gap: clamp(8px,2.2vw,22px); align-items: end; height: 260px; margin-top: 8px; padding: 12px 8px 0; border-bottom: 1px solid var(--line); }
.chart-col { display: grid; grid-template-rows: auto 1fr; align-items: end; gap: 8px; height: 100%; text-align: center; }
.bar-count { font-size: .95rem; font-variant-numeric: tabular-nums; }
.bar-space { display: flex; align-items: end; height: 100%; }
.bar { width: 100%; min-height: 3px; border-radius: 12px 12px 6px 6px; background: color-mix(in srgb,var(--green) 55%,var(--panel2)); transform: scaleY(0); transform-origin: bottom; }
.bar.highlight { background: var(--green); }
.live .bar { animation: bar-rise .8s cubic-bezier(.2,.9,.25,1) both; animation-delay: var(--delay,0s); }
@keyframes bar-rise { to { transform: scaleY(1); } }
.axis { display: grid; grid-template-columns: repeat(6,minmax(0,1fr)); gap: clamp(8px,2.2vw,22px); margin: 10px 8px 0; color: var(--muted); font-size: .82rem; text-align: center; }
.chart-note { margin: 18px 0 0; color: var(--muted); }
.compare-card { margin-top: 20px; }
.compare-head { display: flex; justify-content: space-between; align-items: center; gap: 18px; margin-bottom: 18px; }
.compare-head h3 { margin: 0; }
.segmented { display: flex; gap: 4px; padding: 4px; border-radius: 14px; background: var(--panel2); }
.segmented button { padding: 9px 13px; border: 0; border-radius: 11px; background: transparent; color: var(--muted); cursor: pointer; white-space: nowrap; }
.segmented button[aria-pressed="true"] { background: var(--panel); color: var(--ink); box-shadow: var(--shadow); font-weight: 700; }
.strategy-list { display: grid; }
.strategy-row { display: grid; grid-template-columns: minmax(175px,1.1fr) minmax(120px,1.5fr) minmax(75px,.45fr); gap: 18px; align-items: center; padding: 17px 0; border-top: 1px solid var(--line); }
.strategy-name { margin: 0 0 5px; font: 700 1rem/1.2 "DM Sans",sans-serif; letter-spacing: 0; }
.strategy-open { display: flex; align-items: center; flex-wrap: wrap; gap: 4px 8px; color: var(--muted); font-size: .82rem; }
.mini-tiles { display: inline-flex; gap: 3px; }
.mini-tile { display: grid; place-items: center; width: 24px; height: 24px; border-radius: 5px; background: var(--gray); color: white; font: 800 .85rem "Bricolage Grotesque",sans-serif; }
.strategy-track { height: 14px; overflow: hidden; border-radius: 99px; background: var(--panel2); }
.strategy-fill { width: 0; height: 100%; border-radius: inherit; background: var(--green); }
.live .strategy-fill { animation: bar-grow .75s cubic-bezier(.2,.9,.25,1) both; animation-delay: var(--delay,0s); }
@keyframes bar-grow { from { width: 0; } to { width: var(--width); } }
.strategy-detail { margin-top: 7px; color: var(--muted); font-size: .8rem; }
.strategy-value { font: 800 1.5rem/1 "Bricolage Grotesque",sans-serif; text-align: right; white-space: nowrap; }
details.method { margin-top: 18px; padding: 16px 18px; border-radius: 16px; background: var(--panel2); }
details.method summary { cursor: pointer; font-weight: 700; }
details.method p { margin: 12px 0 0; color: var(--muted); line-height: 1.55; }
.opener-list { display: grid; overflow: hidden; }
.opener-row { display: grid; grid-template-columns: 48px minmax(0,1fr); gap: 16px; padding: 20px 0; border-bottom: 1px solid var(--line); }
.opener-row:last-child { border-bottom: 0; }
.rank-number { color: var(--muted); font-size: 2rem; font-weight: 800; line-height: 1; }
.opener-main { min-width: 0; }
.opener-wordline { display: flex; align-items: center; flex-wrap: wrap; gap: 8px 12px; margin-bottom: 13px; }
.opener-tiles { display: flex; gap: 4px; }
.opener-tile { width: 38px; height: 38px; border-radius: 7px; font-size: 1.25rem; }
.also-words { color: var(--muted); font-size: .9rem; }
.score-track { height: 14px; overflow: hidden; border-radius: 99px; background: var(--panel2); }
.score-fill { width: 0; height: 100%; border-radius: inherit; background: var(--green); }
.live .score-fill { animation: bar-grow .8s cubic-bezier(.2,.9,.25,1) both; animation-delay: var(--delay,0s); }
.score-meta { display: flex; justify-content: space-between; gap: 12px; margin-top: 8px; color: var(--muted); font-size: .84rem; }
.score-meta strong { color: var(--ink); }
.opener-note { max-width: 74ch; margin: 17px 0 0; color: var(--muted); font-size: .9rem; line-height: 1.55; }
.position-tabs { display: grid; grid-template-columns: repeat(5,minmax(0,116px)); gap: 12px; margin: 25px 0 20px; }
.position-tab { display: grid; justify-items: center; gap: 10px; padding: 13px 8px; border: 2px solid transparent; border-radius: 18px; background: var(--panel); box-shadow: var(--shadow); cursor: pointer; transition: transform .18s ease,border-color .18s ease; }
.position-tab:hover,.position-tab[aria-selected="true"] { transform: translateY(-3px); border-color: var(--green); }
.position-tab .tile { width: 44px; height: 44px; font-size: 1.4rem; }
.position-tab-label { color: var(--muted); font-size: .83rem; }
.letter-chart-card { margin-top: 16px; }
.letter-chart-card h3 { margin-bottom: 5px; }
.letter-chart-lede { margin-bottom: 18px; color: var(--muted); line-height: 1.5; }
.letter-chart { display: grid; grid-template-columns: repeat(5,minmax(0,1fr)); gap: 12px; align-items: end; min-height: 310px; }
.letter-column { display: flex; flex-direction: column; align-items: center; justify-content: end; gap: 8px; min-width: 0; height: 300px; }
.letter-percent { font-size: .9rem; font-variant-numeric: tabular-nums; }
.letter-bar-outer { display: flex; align-items: end; justify-content: center; height: 160px; width: 100%; }
.letter-bar { width: min(58px,72%); height: var(--height); min-height: 2px; border-radius: 10px 10px 4px 4px; background: var(--green); transform: scaleY(0); transform-origin: bottom; }
.live .letter-bar { animation: bar-rise .65s cubic-bezier(.2,.9,.25,1) both; animation-delay: var(--delay,0s); }
.letter-tile { width: 52px; height: 52px; font-size: 1.55rem; }
.letter-count { color: var(--muted); font-size: .78rem; white-space: nowrap; }
.rate-view { max-width: 760px; margin: clamp(15px,7vh,80px) auto 0; text-align: center; }
.rate-view h2 { max-width: none; }
.rate-view .lede { margin-right: auto; margin-left: auto; }
.rate-card { margin: 26px auto 0; }
.rate-inputs { display: flex; justify-content: center; gap: clamp(6px,1.8vw,14px); margin: 4px 0 22px; }
.rate-input { width: clamp(49px,11vw,74px); height: clamp(54px,12vw,80px); border: 2px solid var(--line); border-radius: 14px; background: var(--panel2); color: var(--ink); font: 800 clamp(1.9rem,6vw,2.8rem)/1 "Bricolage Grotesque",sans-serif; text-align: center; text-transform: uppercase; transition: transform .16s ease,border-color .16s ease; }
.rate-input:focus:placeholder-shown { caret-color: transparent; background-image: linear-gradient(var(--green),var(--green)); background-position: center; background-repeat: no-repeat; background-size: 2px 1em; animation: caret-blink 1s steps(2,start) infinite; }
@keyframes caret-blink { 50% { background-size: 0 1em; } }
.rate-input:focus { transform: translateY(-3px); border-color: var(--green); outline: none; }
.rate-inputs.shake { animation: shake .4s ease; }
@keyframes shake { 20%,60% { transform: translateX(-8px); } 40%,80% { transform: translateX(8px); } }
.rate-submit { margin: 0 auto; }
.try-row { display: flex; justify-content: center; align-items: center; flex-wrap: wrap; gap: 8px; margin-top: 20px; }
.try-row span { color: var(--muted); font-size: .9rem; }
.try-chip { padding: 8px 13px; border: 1px solid var(--line); border-radius: 99px; background: var(--panel2); cursor: pointer; font-weight: 700; transition: transform .16s ease; }
.try-chip:hover { transform: translateY(-2px); }
.rate-error { margin: 17px 0 0; color: var(--error); font-weight: 700; }
.rate-result { display: grid; grid-template-columns: 145px minmax(0,1fr); gap: 22px; align-items: center; margin-top: 24px; text-align: left; }
.gauge { position: relative; width: 130px; height: 130px; margin: 0 auto; }
.gauge svg { width: 100%; height: 100%; transform: rotate(-90deg); }
.gauge-track,.gauge-progress { fill: none; stroke-width: 12; }
.gauge-track { stroke: var(--panel2); }
.gauge-progress { stroke: var(--green); stroke-linecap: round; stroke-dasharray: 326.73; stroke-dashoffset: 326.73; transition: stroke-dashoffset 1.1s cubic-bezier(.2,.8,.2,1),stroke .2s ease; }
.gauge-number { position: absolute; inset: 0; display: grid; place-items: center; font-size: 2.4rem; font-weight: 800; }
.result-copy h3 { margin-bottom: 8px; }
.result-copy p { margin: 0; color: var(--muted); line-height: 1.5; }
.result-letters { display: flex; justify-content: space-between; gap: 8px; margin-top: 23px; }
.result-letter { display: grid; justify-items: center; gap: 6px; min-width: 0; }
.result-letter-tile { width: 42px; height: 42px; border-radius: 8px; font-size: 1.35rem; }
.letter-share { color: var(--muted); font-size: .78rem; font-variant-numeric: tabular-nums; }
.result-caption { margin-top: 8px !important; font-size: .78rem; }
.pager-spacer { flex: 1; }
@media (max-width: 820px) {
  .app-shell { display: block; }
  .sidebar { position: fixed; z-index: 10; inset: auto 0 0; display: block; width: 100%; height: auto; padding: 8px 10px calc(8px + env(safe-area-inset-bottom)); border: 0; border-radius: 20px 20px 0 0; background: var(--panel); box-shadow: 0 -8px 28px rgba(20,24,40,.14); }
  .brand,.theme-button { display: none; }
  .sidebar-nav { grid-template-columns: repeat(5,minmax(0,1fr)); gap: 2px; margin: 0; }
  .nav-pill { top: 0; width: 0; height: 0; border-radius: 14px; background: var(--panel2); box-shadow: none; }
  .nav-item { flex-direction: column; justify-content: center; gap: 4px; min-width: 0; min-height: 60px; padding: 5px 2px; border-radius: 14px; text-align: center; }
  .nav-item svg { width: 20px; height: 20px; }
  .nav-item span { max-width: 100%; font-size: .7rem; line-height: 1.1; }
  .main-column { max-width: 100%; padding: 34px clamp(18px,5vw,38px) 128px; }
  .view { min-height: calc(100vh - 150px); }
  .chart { height: 220px; }
  .hero { grid-template-columns: minmax(0,1fr); }
  .hero-copy { order: 0; }
  .board-card { max-width: 440px; width: 100%; margin: 0 auto; }
  .rate-view { margin-top: 15px; }
}
@media (max-width: 560px) {
  .main-column { padding-right: 18px; padding-left: 18px; }
  .hero-copy .actions { align-items: stretch; flex-direction: column; }
  .hero-copy .button { width: 100%; }
  .stats-grid { gap: 10px; }
  .stat-card { padding: 17px; }
  .stat-card .muted { font-size: .82rem; }
  .board-card { padding: 18px; }
  .board-row { grid-template-columns: repeat(5,minmax(0,1fr)); gap: 6px; width: 100%; }
  .word-board { width: min(100%,320px); gap: 6px; }
  .board-row .tile { width: 100%; height: auto; aspect-ratio: 1; border-radius: 8px; font-size: clamp(1.25rem,8vw,1.75rem); }
  .compare-head { align-items: flex-start; flex-direction: column; }
  .segmented { width: 100%; }
  .segmented button { flex: 1; padding-inline: 8px; font-size: .82rem; }
  .strategy-row { grid-template-columns: minmax(0,1fr) auto; gap: 10px 12px; }
  .strategy-row .strategy-middle { grid-column: 1 / -1; grid-row: 2; }
  .strategy-row .strategy-value { grid-column: 2; grid-row: 1; }
  .opener-row { grid-template-columns: 34px minmax(0,1fr); gap: 10px; }
  .rank-number { font-size: 1.6rem; }
  .opener-tile { width: 33px; height: 33px; font-size: 1.1rem; }
  .score-meta { align-items: flex-start; flex-direction: column; gap: 3px; }
  .position-tabs { grid-template-columns: repeat(5,minmax(0,1fr)); gap: 6px; }
  .position-tab { padding: 10px 4px; border-radius: 14px; }
  .position-tab .tile { width: 37px; height: 37px; font-size: 1.2rem; }
  .position-tab-label { font-size: .7rem; }
  .letter-chart { gap: 6px; }
  .letter-tile { width: 42px; height: 42px; font-size: 1.3rem; }
  .letter-count { font-size: .68rem; }
  .letter-percent { font-size: .78rem; }
  .rate-result { grid-template-columns: minmax(0,1fr); text-align: center; }
  .result-letters { max-width: 360px; margin-right: auto; margin-left: auto; }
  .result-letter-tile { width: 38px; height: 38px; }
  .pager .button { padding: 12px 14px; font-size: .88rem; }
}
@media (max-width: 380px) {
  .nav-item span { font-size: .64rem; }
  .nav-item svg { width: 18px; height: 18px; }
  .rate-input { width: 48px; height: 54px; }
}
@media (prefers-reduced-motion: reduce) {
  *,*::before,*::after { scroll-behavior: auto !important; animation-duration: .01ms !important; animation-iteration-count: 1 !important; transition-duration: .01ms !important; }
}
</style>
</head>
<body>
<div class="app-shell">
  <aside class="sidebar" aria-label="Main navigation">
    <div class="brand"><span class="brand-mark" aria-hidden="true"><i></i><i></i><i></i><i></i></span>Wordle Lab</div>
    <nav class="sidebar-nav" id="sidebar-nav" aria-label="Sections">
      <span class="nav-pill" id="nav-pill" aria-hidden="true"></span>
      __NAV_ITEMS__
    </nav>
    <button class="theme-button" id="theme-toggle" type="button" aria-label="Switch theme">
      <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"></circle><path d="M12 2v2m0 16v2M4.93 4.93l1.42 1.42m11.3 11.3 1.42 1.42M2 12h2m16 0h2M4.93 19.07l1.42-1.42m11.3-11.3 1.42-1.42"></path></svg>
      Switch theme
    </button>
  </aside>
  <main class="main-column" id="main">
    <section class="view" id="view-home" data-view="home" aria-labelledby="home-title">
      <div class="hero">
        <div class="hero-copy">
          <h1 id="home-title">Can each clue make your next guess better?</h1>
          <p class="lede">Wordle tells you which letters are right, misplaced or missing. We tested four ways of using that feedback, each played against all 2,315 possible answers.</p>
          <div class="actions">
            <button class="button" type="button" data-go="results">See how they did</button>
            <button class="button alt" type="button" data-go="rate">Rate your own opener</button>
          </div>
        </div>
        <div class="card board-card" aria-hidden="true">
          <div class="word-board">
            <div class="board-row" data-row="0"></div>
            <div class="board-row" data-row="1"></div>
            <div class="board-row" data-row="2"></div>
          </div>
        </div>
      </div>
      <div class="stats-grid">
        <article class="card stat-card"><strong class="stat-value" data-count="98.7" data-decimals="1">0%</strong><p class="stat-caption">solved within six guesses</p><p class="muted">2,286 of 2,315 answers, opening with OATER.</p></article>
        <article class="card stat-card"><strong class="stat-value" data-count="3.81" data-decimals="2">0.00</strong><p class="stat-caption">guesses on average</p><p class="muted">A game that runs out at six still counts as six.</p></article>
      </div>
      <div class="pager"></div>
    </section>
    <section class="view" id="view-results" data-view="results" aria-labelledby="results-title">
      <h2 id="results-title">Most games end on the fourth guess</h2>
      <p class="lede">Here is how many guesses the letter-frequency strategy needed, starting with OATER, across every possible answer.</p>
      <article class="card chart-card"><div class="chart" id="turn-chart" role="img" aria-label="Guesses used to solve"></div><div class="axis" id="turn-axis"></div><p class="chart-note">29 answers weren’t solved in six guesses. The other 2,286 were.</p></article>
      <article class="card compare-card">
        <div class="compare-head"><h3>How the four strategies compare</h3><div class="segmented" role="group" aria-label="Comparison metric"><button type="button" data-metric="solved" aria-pressed="true">Solved within 6</button><button type="button" data-metric="average" aria-pressed="false">Average guesses</button></div></div>
        <div class="strategy-list" id="strategy-list"></div>
      </article>
      <details class="method"><summary>How the strategy picks a word</summary><p>After every guess, the green, yellow and gray tiles rule out answers that no longer fit. The strategy then picks the word likely to reveal the most new letters among the answers still in play, treating each one as equally likely. Ties go to the word that covers more answers, then to one that could itself be the answer, then to one with more different letters, and finally to whichever comes first alphabetically.</p></details>
      <div class="pager"></div>
    </section>
    <section class="view" id="view-openers" data-view="openers" aria-labelledby="openers-title">
      <h2 id="openers-title">The best opening words</h2>
      <p class="lede">We scored 10,657 allowed guesses by how many different letters they find in a typical answer. Words made from the same letters share a rank.</p>
      <article class="card opener-list" id="opener-list"></article>
      <p class="opener-note">The score is the average number of different letters from your guess that appear in an answer. A repeated letter only counts once. Bars start at 1.70 so the small gaps are visible. A great first guess is only one piece of a strategy, and this score doesn’t tell you how well a full game goes.</p>
      <div class="pager"></div>
    </section>
    <section class="view" id="view-letters" data-view="letters" aria-labelledby="letters-title">
      <h2 id="letters-title">Which letters sit where</h2>
      <p class="lede">These counts describe the 2,315 possible answers, not how well any strategy plays. Pick a position to see its five most common letters.</p>
      <div class="position-tabs" id="position-tabs" role="tablist" aria-label="Letter position"></div>
      <article class="card letter-chart-card" id="letter-chart-card" role="tabpanel"></article>
      <div class="pager"></div>
    </section>
    <section class="view rate-view" id="view-rate" data-view="rate" aria-labelledby="rate-title">
      <h2 id="rate-title">How strong is your opener?</h2>
      <p class="lede">Type a five-letter word and we’ll check how many answer letters it tends to uncover.</p>
      <article class="card rate-card">
        <form id="rate-form" novalidate>
          <div class="rate-inputs" id="rate-inputs" role="group" aria-label="Enter five-letter word"></div>
          <button class="button rate-submit" type="submit">Rate this word</button>
        </form>
        <div class="try-row"><span>Try</span><button class="try-chip" type="button" data-try="oater">OATER</button><button class="try-chip" type="button" data-try="crane">CRANE</button><button class="try-chip" type="button" data-try="audio">AUDIO</button><button class="try-chip" type="button" data-try="fuzzy">FUZZY</button></div>
        <p class="rate-error" id="rate-error" role="alert" hidden></p>
        <div id="rate-result" aria-live="polite"></div>
      </article>
      <div class="pager"></div>
    </section>
  </main>
</div>
<script id="app-data" type="application/json">__APP_DATA__</script>
<script>
(() => {
  "use strict";
  const data = JSON.parse(document.getElementById("app-data").textContent);
  const views = ["home","results","openers","letters","rate"];
  const names = {home:"Overview",results:"Results",openers:"Openers",letters:"Letters",rate:"Rate a word"};
  const nav = document.getElementById("sidebar-nav");
  const pill = document.getElementById("nav-pill");
  const navButtons = [...document.querySelectorAll(".nav-item")];
  const viewNodes = [...document.querySelectorAll(".view")];
  const motionPreference = matchMedia("(prefers-reduced-motion: reduce)");
  let reducedMotion = motionPreference.matches;
  let activeView = "";
  let metric = "solved";
  let selectedPosition = 1;
  let viewToken = 0;
  motionPreference.addEventListener("change",event => { reducedMotion = event.matches; });

  function routeFromHash() {
    const candidate = location.hash.slice(1);
    return views.includes(candidate) ? candidate : "home";
  }
  function updatePill() {
    const button = navButtons.find(item => item.dataset.go === activeView);
    if (!button) return;
    const navBox = nav.getBoundingClientRect();
    const buttonBox = button.getBoundingClientRect();
    pill.style.width = `${buttonBox.width}px`;
    pill.style.height = `${buttonBox.height}px`;
    pill.style.transform = `translate(${buttonBox.left-navBox.left}px,${buttonBox.top-navBox.top}px)`;
  }
  function animateCounter(element, target, decimals) {
    element.textContent = `${(0).toFixed(decimals)}${decimals === 1 ? "%" : ""}`;
    if (reducedMotion) {
      element.textContent = `${target.toFixed(decimals)}${decimals === 1 ? "%" : ""}`;
      return;
    }
    const started = performance.now();
    const duration = 1200;
    const frame = now => {
      const progress = Math.min(1,(now-started)/duration);
      const eased = 1-Math.pow(1-progress,3);
      const value = target*eased;
      element.textContent = `${value.toFixed(decimals)}${decimals === 1 ? "%" : ""}`;
      if (progress < 1) requestAnimationFrame(frame);
    };
    requestAnimationFrame(frame);
  }
  function enterView(id) {
    activeView = id;
    viewToken += 1;
    const token = viewToken;
    viewNodes.forEach(view => {
      view.classList.remove("active","live");
      view.setAttribute("aria-hidden","true");
    });
    const active = document.getElementById(`view-${id}`);
    active.classList.add("active");
    active.setAttribute("aria-hidden","false");
    navButtons.forEach(button => {
      if (button.dataset.go === id) button.setAttribute("aria-current","page");
      else button.removeAttribute("aria-current");
    });
    updatePill();
    window.scrollTo({top:0,behavior:reducedMotion?"auto":"smooth"});
    requestAnimationFrame(() => {
      if (token !== viewToken) return;
      active.classList.add("live");
      if (id === "home") {
        active.querySelectorAll("[data-count]").forEach(el => animateCounter(el,Number(el.dataset.count),Number(el.dataset.decimals)));
      } else if (id === "results") {
        renderTurnChart();
        renderStrategyList();
      } else if (id === "openers") {
        renderOpeners();
      } else if (id === "letters") {
        renderLetters();
      }
    });
  }
  function goTo(id) {
    if (!views.includes(id)) return;
    if (location.hash === `#${id}`) enterView(id);
    else location.hash = id;
  }
  function renderPagers() {
    viewNodes.forEach((view,index) => {
      const host = view.querySelector(".pager");
      const back = index > 0 ? `<button class="button alt small" type="button" data-go="${views[index-1]}">Back: ${names[views[index-1]]}</button>` : "";
      const next = index < views.length-1 ? `<button class="button small" type="button" data-go="${views[index+1]}">Next: ${names[views[index+1]]}</button>` : "";
      host.innerHTML = `${back}${next}`;
    });
  }
  document.addEventListener("click",event => {
    const target = event.target.closest("[data-go]");
    if (target) goTo(target.dataset.go);
  });
  window.addEventListener("hashchange",() => enterView(routeFromHash()));
  window.addEventListener("resize",updatePill);
  if (document.fonts?.ready) document.fonts.ready.then(updatePill);
  document.addEventListener("keydown",event => {
    if (event.altKey || event.ctrlKey || event.metaKey) return;
    if (event.target.closest("input,textarea,select,[contenteditable=true]")) return;
    if (event.key === "ArrowLeft" && views.indexOf(activeView)>0) goTo(views[views.indexOf(activeView)-1]);
    if (event.key === "ArrowRight" && views.indexOf(activeView)<views.length-1) goTo(views[views.indexOf(activeView)+1]);
  });
  renderPagers();
  if (!views.includes(location.hash.slice(1))) history.replaceState(null,"","#home");

  const savedTheme = localStorage.getItem("wordle-lab-theme");
  if (savedTheme === "light" || savedTheme === "dark") document.documentElement.dataset.theme = savedTheme;
  document.getElementById("theme-toggle").addEventListener("click",() => {
    const current = document.documentElement.dataset.theme || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
    const next = current === "dark" ? "light" : "dark";
    document.documentElement.dataset.theme = next;
    localStorage.setItem("wordle-lab-theme",next);
  });

  const boardRows = [
    {word:"OATER",colors:["yellow","gray","gray","green","yellow"]},
    {word:"CLUES",colors:["gray","gray","yellow","yellow","gray"]},
    {word:"SOLVE",colors:["green","green","green","green","green"]}
  ];
  document.querySelectorAll(".board-row").forEach((row,index) => {
    row.innerHTML = [...boardRows[index].word].map((letter,i) =>
      `<span class="tile board-tile" style="--c:var(--${boardRows[index].colors[i]});--delay:${.9+index*.8+i*.12}s">${letter}</span>`
    ).join("");
  });

  function renderTurnChart() {
    const values = [0,100,778,1011,314,83];
    document.getElementById("turn-chart").innerHTML = values.map((value,index) => {
      const height = Math.max(value/1011*100,1.5);
      return `<div class="chart-col"><span class="bar-count">${value.toLocaleString("en-US")}</span><div class="bar-space"><div class="bar ${index===3?"highlight":""}" style="height:${height}%;--delay:${.1+index*.07}s"></div></div></div>`;
    }).join("");
    document.getElementById("turn-axis").innerHTML = values.map((_,index)=>`<span>${index+1} ${index===0?"guess":"guesses"}</span>`).join("");
  }
  function renderStrategyList() {
    const sorted = [...data.strategies].sort((a,b) => metric==="solved" ? b.solvedPct-a.solvedPct : a.average-b.average);
    document.querySelectorAll("[data-metric]").forEach(button => button.setAttribute("aria-pressed",String(button.dataset.metric===metric)));
    document.getElementById("strategy-list").innerHTML = sorted.map((strategy,index) => {
      const value = metric==="solved" ? `${strategy.solvedPct.toFixed(1)}%` : strategy.average.toFixed(2);
      const width = metric==="solved" ? strategy.solvedPct : strategy.average/6*100;
      const detail = metric==="solved" ? `${strategy.solved.toLocaleString("en-US")} of 2,315 solved` : "Lower is better";
      const letters = [...strategy.opener].map(letter=>`<span class="mini-tile">${letter}</span>`).join("");
      return `<div class="strategy-row"><div><h3 class="strategy-name">${strategy.name}</h3><div class="strategy-open">First guess <span>${strategy.opener}</span><span class="mini-tiles" aria-hidden="true">${letters}</span></div></div><div class="strategy-middle"><div class="strategy-track"><div class="strategy-fill" style="--width:${width}%;--delay:${index*.08}s"></div></div><div class="strategy-detail">${detail}</div></div><strong class="strategy-value">${value}</strong></div>`;
    }).join("");
    document.querySelectorAll("[data-metric]").forEach(button => button.onclick = () => {
      metric = button.dataset.metric;
      renderStrategyList();
      document.getElementById("view-results").classList.remove("live");
      requestAnimationFrame(()=>document.getElementById("view-results").classList.add("live"));
    });
  }
  const openerGroups = data.rankings;
  function renderOpeners() {
    document.getElementById("opener-list").innerHTML = openerGroups.slice(0,5).map((group,index) => {
      const main = group.words[0];
      const tiles = [...main].map((letter,i)=>`<span class="tile opener-tile" style="--c:var(--green);--delay:${i*.12+index*.1}s">${letter}</span>`).join("");
      const others = group.words.length>1 ? `<span class="also-words">also ${group.words.slice(1).join(", ")}</span>` : "";
      const width = Math.max(0,Math.min(100,(group.score-1.70)/(.1)*100));
      return `<div class="opener-row"><div class="rank-number">${index+1}</div><div class="opener-main"><div class="opener-wordline"><div class="opener-tiles">${tiles}</div>${others}</div><div class="score-track"><div class="score-fill" style="--width:${width}%;--delay:${index*.1}s"></div></div><div class="score-meta"><span><strong>${group.score.toFixed(3)}</strong> different letters found per answer</span><span>${group.coverage.toFixed(1)}% of answers share a letter</span></div></div></div>`;
    }).join("");
  }
  const ordinals = ["first","second","third","fourth","fifth"];
  function renderLetters() {
    document.getElementById("position-tabs").innerHTML = data.letters.map((position,index) => {
      const top = position[0];
      return `<button class="position-tab" id="position-tab-${index+1}" type="button" role="tab" aria-selected="${selectedPosition===index+1}" aria-controls="letter-chart-card"><span class="tile" style="--c:var(--green)">${top.letter.toUpperCase()}</span><span class="position-tab-label">${ordinals[index]}</span></button>`;
    }).join("");
    document.querySelectorAll(".position-tab").forEach((tab,index)=>tab.onclick=()=> {
      selectedPosition=index+1;
      renderLetters();
      document.getElementById(`position-tab-${selectedPosition}`).focus();
    });
    const rows = data.letters[selectedPosition-1];
    const top = rows[0];
    const max = rows[0].count;
    document.getElementById("letter-chart-card").innerHTML = `<h3>The ${ordinals[selectedPosition-1]} letter</h3><p class="letter-chart-lede">${top.letter.toUpperCase()} leads here. It starts ${top.count.toLocaleString("en-US")} of 2,315 answers’ ${ordinals[selectedPosition-1]} slot, about ${top.pct.toFixed(1)}%.</p><div class="letter-chart">${rows.slice(0,5).map((item,index)=>`<div class="letter-column"><span class="letter-percent">${item.pct.toFixed(1)}%</span><div class="letter-bar-outer"><div class="letter-bar" style="--height:${item.count/max*70}%;--delay:${index*.07}s"></div></div><span class="tile letter-tile" style="--c:var(--green);--delay:${index*.1}s">${item.letter.toUpperCase()}</span><span class="letter-count">${item.count.toLocaleString("en-US")} words</span></div>`).join("")}</div>`;
  }

  const rateInputsHost = document.getElementById("rate-inputs");
  rateInputsHost.innerHTML = Array.from({length:5},(_,index)=>`<input class="rate-input" type="text" maxlength="1" autocomplete="off" autocapitalize="characters" spellcheck="false" aria-label="Letter ${index+1}" inputmode="text" placeholder=" ">`).join("");
  const rateInputs = [...document.querySelectorAll(".rate-input")];
  const validWords = new Set(data.validWords);
  const possibleAnswers = data.answers;
  const rateError = document.getElementById("rate-error");
  const rateResult = document.getElementById("rate-result");
  const colorForLetter = pct => pct>=30 ? "green" : pct>=12 ? "yellow" : "gray";
  function clearRateError() {
    rateError.hidden = true;
    rateError.textContent = "";
  }
  function failRate(message) {
    rateError.textContent = message;
    rateError.hidden = false;
    rateResult.innerHTML = "";
    rateInputsHost.classList.remove("shake");
    void rateInputsHost.offsetWidth;
    rateInputsHost.classList.add("shake");
    setTimeout(()=>rateInputsHost.classList.remove("shake"),420);
  }
  function rateGuess(word) {
    rateInputs.forEach((input,index)=>input.value=word[index]?.toUpperCase()||"");
    clearRateError();
    if (!/^[a-z]{5}$/i.test(word)) {
      failRate("Type all five letters first.");
      return;
    }
    const guess = word.toLowerCase();
    if (!validWords.has(guess)) {
      failRate("That isn’t in the Wordle word list.");
      return;
    }
    const letters = [...new Set(guess)];
    let totalHits = 0;
    let covered = 0;
    const perLetter = Object.fromEntries([...new Set(guess)].map(letter=>[letter,0]));
    for (const answer of possibleAnswers) {
      const answerLetters = new Set(answer);
      let hits = 0;
      for (const letter of letters) {
        if (answerLetters.has(letter)) {
          hits++;
          perLetter[letter]++;
        }
      }
      totalHits += hits;
      if (hits) covered++;
    }
    const averageHits = totalHits/possibleAnswers.length;
    const coverage = covered/possibleAnswers.length*100;
    const score = Math.max(1,Math.min(100,Math.round(averageHits/1.7892*100)));
    const gaugeColor = score>=85 ? "var(--green)" : score>=70 ? "var(--yellow)" : "var(--error)";
    const message = score>=95 ? "Right at the top. About as good as an opener gets." :
      score>=85 ? "Strong. It should uncover plenty of answer letters straight away." :
      score>=70 ? "Decent. A different mix of common letters could do more." :
      "A weak start. Try a word with more common, different letters.";
    const differentLetters = new Set(guess).size;
    const repeats = differentLetters===5 ? "All five letters are different." : `Only ${differentLetters} different letters, so the repeats are wasted slots.`;
    const letterCards = [...guess].map((letter,index)=>{
      const pct=perLetter[letter]/possibleAnswers.length*100;
      return `<div class="result-letter"><span class="tile result-letter-tile" style="--c:var(--${colorForLetter(pct)});--delay:${index*.12}s">${letter.toUpperCase()}</span><span class="letter-share">${pct.toFixed(1)}%</span></div>`;
    }).join("");
    rateResult.innerHTML = `<div class="rate-result"><div class="gauge" style="--gauge-color:${gaugeColor}"><svg viewBox="0 0 120 120" aria-hidden="true"><circle class="gauge-track" cx="60" cy="60" r="52"></circle><circle class="gauge-progress" cx="60" cy="60" r="52"></circle></svg><strong class="gauge-number" data-target="${score}">0</strong></div><div class="result-copy"><h3>${message}</h3><p>On average, ${averageHits.toFixed(2)} of its letters turn up in an answer, and ${coverage.toFixed(1)}% of answers contain at least one. ${repeats}</p></div></div><div class="result-letters">${letterCards}</div><p class="result-copy result-caption">Under each letter: the share of answers that contain it.</p>`;
    const gauge = rateResult.querySelector(".gauge-progress");
    const circumference = 2*Math.PI*52;
    gauge.style.strokeDasharray = `${circumference}`;
    gauge.style.stroke = gaugeColor;
    gauge.style.strokeDashoffset = `${circumference}`;
    const number = rateResult.querySelector(".gauge-number");
    if (reducedMotion) {
      gauge.style.strokeDashoffset = `${circumference*(1-score/100)}`;
      number.textContent=String(score);
    } else {
      requestAnimationFrame(()=>gauge.style.strokeDashoffset=`${circumference*(1-score/100)}`);
      const start=performance.now();
      const tick=now=>{
        const progress=Math.min(1,(now-start)/1100);
        number.textContent=String(Math.round(score*(1-Math.pow(1-progress,3))));
        if(progress<1) requestAnimationFrame(tick);
      };
      requestAnimationFrame(tick);
    }
    if (activeView==="rate") {
      document.getElementById("view-rate").classList.remove("live");
      requestAnimationFrame(()=>document.getElementById("view-rate").classList.add("live"));
    }
  }
  rateInputs.forEach((input,index)=>{
    input.addEventListener("input",()=>{
      input.value=input.value.replace(/[^a-z]/gi,"").slice(-1).toUpperCase();
      clearRateError();
      if(input.value&&index<4) rateInputs[index+1].focus();
    });
    input.addEventListener("keydown",event=>{
      if(event.key==="Backspace"&&!input.value&&index>0) rateInputs[index-1].focus();
      if(event.key==="ArrowLeft"&&index>0) rateInputs[index-1].focus();
      if(event.key==="ArrowRight"&&index<4) rateInputs[index+1].focus();
    });
    input.addEventListener("paste",event=>{
      const pasted=event.clipboardData.getData("text").trim().toUpperCase();
      if(!/^[A-Z]{2,5}$/.test(pasted)) return;
      event.preventDefault();
      rateInputs.forEach((tile,i)=>tile.value=pasted[i]||"");
      rateInputs[Math.min(pasted.length,4)].focus();
      clearRateError();
    });
  });
  document.getElementById("rate-form").addEventListener("submit",event=>{
    event.preventDefault();
    const guess=rateInputs.map(input=>input.value).join("");
    if(guess.length!==5) {
      failRate("Type all five letters first.");
      return;
    }
    rateGuess(guess);
  });
  document.querySelectorAll("[data-try]").forEach(chip=>chip.addEventListener("click",()=>rateGuess(chip.dataset.try)));

  enterView(routeFromHash());
})();
</script>
</body>
</html>
'''


def read_csv(path):
    with path.open(newline='', encoding='utf-8-sig') as file:
        return list(csv.DictReader(file))


def load_app_data():
    guesses = [row['word'].strip().lower() for row in read_csv(RAW_DIR / 'valid_guesses.csv')]
    answers = [row['word'].strip().lower() for row in read_csv(RAW_DIR / 'valid_solutions.csv')]
    ranking_rows = read_csv(PROCESSED_DIR / 'opening_strategy_rankings.csv')
    strategy_rows = read_csv(PROCESSED_DIR / 'strategy_comparison.csv')
    statistic_rows = read_csv(PROCESSED_DIR / 'letter_position_statistics.csv')

    answer_count = len(answers)
    if answer_count != 2315 or len(guesses) != 10657:
        raise ValueError(f'Expected the current Wordle lists (10,657 guesses and 2,315 answers); got {len(guesses)} and {answer_count}.')

    strategies = []
    for row in strategy_rows:
        strategy_name = (
            'CRANE, then letter frequency'
            if row['strategy'] == 'crane_frequency'
            else row['name']
        )
        strategies.append({
            'name': strategy_name,
            'opener': row['opening_guess'].upper(),
            'solvedPct': float(row['solve_rate_pct']),
            'solved': int(row['solved_count']),
            'average': float(row['average_guesses_all_games']),
        })

    grouped = {}
    for row in ranking_rows:
        key = ''.join(sorted(row['guess']))
        group = grouped.setdefault(key, {
            'key': key,
            'words': [],
            'score': float(row['expected_distinct_letter_hits']),
            'coverage': float(row['answer_coverage_pct']),
        })
        group['words'].append(row['guess'].upper())
    rankings = sorted(grouped.values(), key=lambda row: (-row['score'], row['key']))

    letters = []
    for position in range(1, 6):
        rows = [
            {
                'letter': row['letter'],
                'count': int(row['count']),
                'pct': float(row['percentage']),
            }
            for row in statistic_rows if int(row['position']) == position
        ]
        rows.sort(key=lambda row: (-row['count'], row['letter']))
        letters.append(rows)

    return {
        'validWords': sorted(set(guesses) | set(answers)),
        'answers': answers,
        'strategies': strategies,
        'rankings': rankings,
        'letters': letters,
    }


def render_nav():
    entries = []
    for view, label, icon_path in NAV_ITEMS:
        entries.append(
            f'<button class="nav-item" type="button" data-go="{view}" aria-label="{label}">'
            f'<svg viewBox="0 0 24 24" aria-hidden="true"><path d="{icon_path}"></path></svg>'
            f'<span>{label}</span></button>'
        )
    return '\n      '.join(entries)


def main():
    app_data = json.dumps(load_app_data(), separators=(',', ':'), ensure_ascii=True)
    app_data = app_data.replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026')
    output = HTML.replace('__NAV_ITEMS__', render_nav()).replace('__APP_DATA__', app_data)
    OUTPUT_FILE.write_text(output, encoding='utf-8')
    print(f'Wordle Lab saved to {OUTPUT_FILE.relative_to(ROOT)}')


if __name__ == '__main__':
    main()
