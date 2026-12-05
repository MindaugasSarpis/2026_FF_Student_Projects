import csv
import html
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT / 'results'
STATS_FILE = ROOT / 'data/processed/letter_position_statistics.csv'
OUTPUT_FILE = RESULTS_DIR / 'letter_position_visual_deck.html'
ALPHABET = set('abcdefghijklmnopqrstuvwxyz')
BAR_WIDTH = 740
ROW_HEIGHT = 32


def load_statistics():
    statistics = defaultdict(list)
    with STATS_FILE.open(newline='', encoding='utf-8') as file:
        reader = csv.DictReader(file)
        expected_columns = {'position', 'letter', 'count'}
        if reader.fieldnames is None or not expected_columns.issubset(reader.fieldnames):
            raise ValueError(f'{STATS_FILE} must include position, letter, and count columns')

        for row in reader:
            position = int(row['position'])
            letter = row['letter']
            count = int(row['count'])
            if letter not in ALPHABET or count < 0:
                raise ValueError(f'Invalid statistics row: {row}')
            statistics[position].append({'letter': letter, 'count': count})

    if set(statistics) != set(range(1, 6)):
        raise ValueError('Statistics must include positions 1 through 5')

    totals = set()
    for position, rows in statistics.items():
        if len(rows) != len(ALPHABET) or {row['letter'] for row in rows} != ALPHABET:
            raise ValueError(f'Position {position} must include each letter a-z exactly once')
        totals.add(sum(row['count'] for row in rows))

    if len(totals) != 1 or 0 in totals:
        raise ValueError('Each position must have the same non-zero word count')

    total_words = totals.pop()
    for rows in statistics.values():
        rows.sort(key=lambda row: (-row['count'], row['letter']))
        for row in rows:
            row['percentage'] = row['count'] / total_words * 100

    return statistics, total_words


def render_top_five_cards(rows):
    cards = []
    for rank, row in enumerate(rows[:5], start=1):
        cards.append(
            f'<div class="top-card">'
            f'<span class="rank">#{rank}</span>'
            f'<span class="top-letter">{html.escape(row["letter"].upper())}</span>'
            f'<span class="top-value">{row["count"]} words</span>'
            f'<span class="top-percent">{row["percentage"]:.1f}%</span>'
            f'</div>'
        )
    return ''.join(cards)


def render_chart(position, rows, total_words):
    chart_rows_to_show = rows[:10]
    height = 50 + len(chart_rows_to_show) * ROW_HEIGHT
    chart_rows = []
    max_count = max(row['count'] for row in chart_rows_to_show)

    for index, row in enumerate(chart_rows_to_show):
        y = 30 + index * ROW_HEIGHT
        width = row['count'] / max_count * BAR_WIDTH if max_count else 0
        top_class = ' top-five' if index < 5 else ''
        chart_rows.append(
            f'<g class="chart-row{top_class}">'
            f'<text class="letter-label" x="30" y="{y + 18}">{html.escape(row["letter"].upper())}</text>'
            f'<rect class="bar" x="70" y="{y}" width="{width:.2f}" height="23" rx="5">'
            f'<title>{row["count"]} words, {row["percentage"]:.2f}%</title></rect>'
            f'<text class="count-label" x="835" y="{y + 18}">{row["count"]}</text>'
            f'<text class="percent-label" x="910" y="{y + 18}">{row["percentage"]:.1f}%</text>'
            '</g>'
        )

    return (
        f'<svg class="chart" viewBox="0 0 1000 {height}" role="img" '
        f'aria-label="Letter frequency at position {position}, out of {total_words} words">'
        '<text class="axis-label" x="70" y="15">FREQUENCY</text>'
        '<text class="axis-label" x="835" y="15">COUNT</text>'
        '<text class="axis-label" x="910" y="15">SHARE</text>'
        f'{"".join(chart_rows)}</svg>'
    )


def render_position_slide(position, rows, total_words):
    top_letter = rows[0]
    return (
        '<section class="slide position-slide">'
        '<div class="slide-content">'
        f'<p class="eyebrow">POSITION {position} OF 5</p>'
        f'<h2>Letter {position}</h2>'
        f'<p class="slide-intro">The most common letter is '
        f'<strong>{html.escape(top_letter["letter"].upper())}</strong>, appearing in '
        f'{top_letter["count"]} of {total_words} candidate words '
        f'({top_letter["percentage"]:.1f}%).</p>'
        f'<div class="top-five">{render_top_five_cards(rows)}</div>'
        '<div class="chart-heading"><h3>Top 10 letters</h3>'
        '<p>Sorted by frequency · top five highlighted</p></div>'
        f'{render_chart(position, rows, total_words)}'
        '</div></section>'
    )


def render_deck(statistics, total_words):
    overview = ''.join(
        f'<div class="overview-item"><span class="overview-position">POSITION {position}</span>'
        f'<strong>{html.escape(rows[0]["letter"].upper())}</strong>'
        f'<span>{rows[0]["percentage"]:.1f}% of words</span></div>'
        for position, rows in sorted(statistics.items())
    )
    slides = [
        '<section class="slide cover-slide"><div class="cover-content">'
        '<p class="eyebrow">WORD FREQUENCY · OXFORD-BASED CANDIDATE LIST</p>'
        '<h1>Every position<br><span>has a pattern.</span></h1>'
        f'<p class="cover-intro">The five most frequent letters in each position, '
        f'from a list of {total_words:,} five-letter candidate words.</p>'
        f'<div class="overview">{overview}</div>'
        '<p class="method-note">Bars show all 26 letters; highlighted bars mark each position’s top five. '
        'These are frequencies in this candidate list, not a guarantee of Wordle answer frequency.</p>'
        '</div></section>'
    ]
    slides.extend(
        render_position_slide(position, rows, total_words)
        for position, rows in sorted(statistics.items())
    )

    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="An interactive visual deck of letter frequencies by position in a five-letter word list.">
<title>Wordle Letter Position Patterns</title>
<style>
:root {{ color-scheme: dark; --bg: #10131d; --panel: #1b2030; --text: #f5f4ed; --muted: #a5acc0; --accent: #c6f36a; --bar: #566079; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: var(--bg); color: var(--text); font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; }}
.topbar {{ position: fixed; z-index: 2; inset: 0 0 auto; display: flex; justify-content: space-between; align-items: center; padding: 18px 4vw; background: linear-gradient(180deg, rgba(16,19,29,.98), rgba(16,19,29,.72)); }}
.brand {{ font-size: .78rem; font-weight: 750; letter-spacing: .12em; text-transform: uppercase; }}
.controls {{ display: flex; align-items: center; gap: 12px; color: var(--muted); font-variant-numeric: tabular-nums; }}
button {{ border: 1px solid #444b60; border-radius: 999px; background: var(--panel); color: var(--text); padding: 9px 16px; font: inherit; cursor: pointer; }}
button:hover, button:focus-visible {{ border-color: var(--accent); outline: none; }}
.deck {{ scroll-snap-type: y mandatory; height: 100vh; overflow-y: auto; }}
.slide {{ min-height: 100vh; scroll-snap-align: start; display: grid; align-items: center; padding: 90px max(5vw, 24px) 50px; }}
.slide-content, .cover-content {{ width: min(1180px, 100%); margin: 0 auto; }}
.cover-slide {{ background: radial-gradient(ellipse at 82% 28%, #30394f 0, transparent 38%), var(--bg); }}
.eyebrow {{ color: var(--accent); font-size: .76rem; font-weight: 800; letter-spacing: .16em; }}
h1 {{ margin: 28px 0 18px; font-size: clamp(3.2rem, 9vw, 7rem); line-height: .96; letter-spacing: -.065em; }}
h1 span {{ color: var(--accent); }}
h2 {{ margin: 6px 0 8px; font-size: clamp(2.4rem, 5vw, 4.5rem); letter-spacing: -.05em; }}
.cover-intro, .slide-intro {{ max-width: 720px; color: var(--muted); font-size: clamp(1.05rem, 2vw, 1.35rem); line-height: 1.55; }}
.overview {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 12px; margin: 38px 0 28px; }}
.overview-item {{ display: grid; gap: 6px; padding: 17px; border: 1px solid #343b50; border-radius: 14px; background: rgba(27,32,48,.8); }}
.overview-position, .rank, .chart-heading p {{ color: var(--muted); font-size: .72rem; font-weight: 750; letter-spacing: .1em; }}
.overview-item strong {{ color: var(--accent); font-size: 2.2rem; }}
.overview-item span:last-child {{ color: var(--muted); font-size: .86rem; }}
.method-note {{ max-width: 800px; color: var(--muted); font-size: .85rem; line-height: 1.5; }}
.position-slide {{ background: radial-gradient(ellipse at 90% 15%, rgba(198,243,106,.07), transparent 38%), var(--bg); }}
.top-five {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 10px; margin: 30px 0 28px; }}
.top-card {{ position: relative; display: grid; gap: 5px; padding: 15px; border-radius: 12px; background: var(--panel); border: 1px solid #343b50; }}
.rank {{ letter-spacing: 0; }}
.top-letter {{ color: var(--accent); font-size: 2.25rem; font-weight: 800; line-height: 1.05; }}
.top-value {{ font-weight: 700; font-variant-numeric: tabular-nums; }}
.top-percent {{ color: var(--muted); font-size: .88rem; }}
.chart-heading {{ display: flex; justify-content: space-between; align-items: baseline; gap: 16px; margin: 8px 0 2px; }}
h3 {{ margin: 0; font-size: 1.1rem; }}
.chart-heading p {{ margin: 0; letter-spacing: .02em; }}
.chart {{ display: block; width: 100%; max-height: 62vh; overflow: visible; margin-top: 12px; }}
.axis-label {{ fill: var(--muted); font-size: 10px; font-weight: 700; letter-spacing: .1em; }}
.letter-label {{ fill: var(--muted); font-size: 15px; font-weight: 700; }}
.bar {{ fill: var(--bar); }}
.top-five .bar {{ fill: var(--accent); }}
.count-label, .percent-label {{ fill: var(--text); font-size: 14px; font-variant-numeric: tabular-nums; }}
.position-slide .slide-content {{ padding: 12px 0; }}
@media (max-width: 700px) {{
  .topbar {{ padding: 14px 18px; }} .brand {{ font-size: .62rem; }} .controls {{ gap: 6px; }}
  .controls button {{ padding: 7px 11px; }} .slide {{ padding: 80px 20px 30px; }}
  .overview, .top-five {{ grid-template-columns: repeat(2, 1fr); }}
  .overview-item:last-child, .top-card:last-child {{ grid-column: span 2; }}
  .chart-heading {{ align-items: flex-start; flex-direction: column; gap: 4px; }}
  .chart {{ max-height: 55vh; }} .slide-content {{ overflow: auto; max-height: calc(100vh - 100px); }}
}}
@media (max-height: 700px) and (min-width: 701px) {{
  .slide {{ align-items: start; padding-top: 82px; padding-bottom: 24px; }}
  h1 {{ margin: 14px 0; font-size: clamp(3rem, 7vw, 5rem); }}
  .overview {{ margin: 20px 0 16px; }}
  .position-slide .top-five {{ margin: 18px 0; }}
  .position-slide .chart {{ max-height: 55vh; }}
}}
@media print {{
  .topbar {{ display: none; }} .deck {{ height: auto; overflow: visible; }}
  .slide {{ min-height: 100vh; break-after: page; print-color-adjust: exact; -webkit-print-color-adjust: exact; }}
}}
</style>
</head>
<body>
<header class="topbar"><span class="brand">Wordle · Letter patterns</span>
<nav class="controls" aria-label="Slide navigation">
<button id="previous" type="button" aria-label="Previous slide">←</button>
<span id="counter" aria-live="polite">1 / 6</span>
<button id="next" type="button" aria-label="Next slide">→</button>
</nav></header>
<main class="deck" id="deck">
{"".join(slides)}
</main>
<script>
const deck = document.getElementById('deck');
const slides = Array.from(document.querySelectorAll('.slide'));
const counter = document.getElementById('counter');
let current = 0;
function goTo(index) {{
  current = Math.max(0, Math.min(index, slides.length - 1));
  slides[current].scrollIntoView({{ behavior: 'smooth' }});
  counter.textContent = `${{current + 1}} / ${{slides.length}}`;
}}
document.getElementById('previous').addEventListener('click', () => goTo(current - 1));
document.getElementById('next').addEventListener('click', () => goTo(current + 1));
document.addEventListener('keydown', event => {{
  if (['ArrowRight', 'PageDown', ' '].includes(event.key)) {{ event.preventDefault(); goTo(current + 1); }}
  if (['ArrowLeft', 'PageUp'].includes(event.key)) {{ event.preventDefault(); goTo(current - 1); }}
}});
let scrollTimer;
deck.addEventListener('scroll', () => {{
  clearTimeout(scrollTimer);
  scrollTimer = setTimeout(() => {{
    const nearest = slides.reduce((best, slide, index) =>
      Math.abs(slide.getBoundingClientRect().top) < Math.abs(slides[best].getBoundingClientRect().top) ? index : best, 0);
    current = nearest;
    counter.textContent = `${{current + 1}} / ${{slides.length}}`;
  }}, 80);
}});
</script>
</body>
</html>
'''


if __name__ == '__main__':
    data, word_count = load_statistics()
    RESULTS_DIR.mkdir(exist_ok=True)
    OUTPUT_FILE.write_text(render_deck(data, word_count), encoding='utf-8')
    print(f'Visual deck saved to {OUTPUT_FILE.relative_to(ROOT)}')
