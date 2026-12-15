// Presentation deck for the Applied Labor Economics project.
// Style follows the VU wildcat theme: 16x9 cm pages, burgundy titles, gold rule.
// Build with: typst compile --root . slides/deck.typ slides/deck.pdf
// Numbers come from results/*.json; figures come from results/figures.

#let vu = rgb("#7D2035")
#let vu-dark = rgb("#4B1320")
#let vu-70 = rgb("#AF667B")
#let vu-40 = rgb("#CDB2B9")
#let vu-20 = rgb("#E6D9DD")
#let vu-10 = rgb("#F2ECEE")
#let gold = rgb("#FFD100")
#let ink = rgb("#1A1A1A")
#let grey = rgb("#6E6E6E")
#let hair = rgb("#D9D9D9")

#let sans = ("TeX Gyre Adventor", "DejaVu Sans")
#let display = ("TeX Gyre Heros", "DejaVu Sans")

#import "@preview/codly:2.0.0" as codly

#let desc = json("../results/descriptives.json")
#let profile = json("../results/data_profile.json")
#let dec = json("../results/decomposition.json")
#let reg = json("../results/regressions.json")
#let ext = json("../results/extended.json")
#let rob = json("../results/rif_robustness.json")

#let fmt(x, d: 1) = {
  let s = str(calc.round(x, digits: d))
  if d == 0 { return s }
  let parts = s.split(".")
  if parts.len() == 1 { s + "." + "0" * d }
  else { parts.at(0) + "." + parts.at(1) + "0" * (d - parts.at(1).len()) }
}
#let pct(x, d: 1) = fmt(x * 100, d: d) + "%"
#let ptext(x) = if x < 0.001 { "p < 0.001" } else { "p = " + fmt(x, d: 3) }

#let mean_weekly = desc.sample.weighted_mean_hours / 4.345
#let share183 = desc.sample.weighted_share_at_183_hours
#let pt_share = desc.sample.weighted_share_part_time
#let between = profile.variance_decomposition_hours.between_unit_share
#let r2c = ext.firm_effects.r2_composition
#let r2u = ext.firm_effects.r2_composition_plus_local_unit
#let unit_p10 = desc.firm_level.p10 / 4.345
#let unit_p90 = desc.firm_level.p90 / 4.345
#let gap = dec.raw_gap.gap_weekly_hours
#let wf = dec.raw_gap.women_weekly_hours
#let wm = dec.raw_gap.men_weekly_hours
#let q10 = dec.quantiles.at(0).gap_weekly_hours
#let q25 = dec.quantiles.at(1).gap_weekly_hours
#let q50 = dec.quantiles.at(2).gap_weekly_hours
#let explained = dec.oaxaca.explained_weekly_hours
#let unexplained = dec.oaxaca.unexplained_weekly_hours
#let pt_contrib = dec.oaxaca.detailed_explained.part_time
#let cf_closed = ext.part_time_counterfactual.share_of_gap_closed
#let corr = profile.correlations.hours_with_log_hourly_wage.overall
#let corr_within = profile.correlations.hours_with_log_hourly_wage.within_local_unit
#let wage_within = reg.headline_terms.within_local_unit.log_hourly_earnings
#let wage_only = reg.headline_terms.within_local_unit_wage_only.log_hourly_earnings

#set page(
  width: 16cm,
  height: 9cm,
  margin: (top: 1.85cm, bottom: 0.75cm, x: 0.95cm),
)
#set text(font: sans, size: 9.5pt, fill: ink)
#set par(leading: 0.65em, spacing: 1.2em, justify: false)
#show raw.where(block: true): codly.new
#set list(
  marker: text(fill: vu, size: 0.85em)[•],
  indent: 0.5em,
  body-indent: 0.4em,
  spacing: 0.75em,
)

// One content slide: section kicker, burgundy title, gold rule, page number.
#let slide(sec, head, body) = page(
  header: block(width: 100%)[
    #text(font: display, size: 7.2pt, fill: vu-70, tracking: 0.12em)[#upper(sec)]
    #v(-1pt)
    #text(font: display, size: 14.5pt, fill: vu)[#head]
    #v(-2pt)
    #line(length: 1.15cm, stroke: 1.4pt + gold)
  ],
  footer: align(right, text(size: 7pt, fill: grey)[
    #context [#(counter(page).get().first()) / #(counter(page).final().first())]
  ]),
  body,
)

// Small grey aside used under tables and figures.
#let note(body) = block(above: 0.55em, text(size: 7.6pt, fill: grey, body))

// Table: burgundy header, zebra rows, first column left, numbers right.
#let vtable(columns, headers, rows, size: 8.2pt) = table(
  columns: columns,
  inset: (x: 5pt, y: 2.6pt),
  stroke: none,
  fill: (x, y) => if y == 0 { vu } else if calc.odd(y) { vu-10 } else { white },
  align: (x, y) => if x == 0 { left } else { right },
  table.header(..headers.map(h => text(fill: white, weight: "bold", size: size)[#h])),
  ..rows.map(r => r.map(c => text(size: size)[#c])).flatten(),
)

// Figure scaled to one dimension, with an optional caption.
#let fig(path, width: 11cm, caption: none) = {
  align(center, image(path, width: width))
  if caption != none { note(align(center, caption)) }
}

// KPI value with a small uppercase label.
#let stat(value, label) = block[
  #text(font: display, size: 18pt, weight: "bold", fill: vu)[#value]
  #v(0.05em)
  #text(size: 7pt, fill: grey, tracking: 0.08em)[#upper(label)]
]

// ---------------------------------------------------------------- Slide 1
#page(
  margin: 0pt,
  background: image("assets/facets.svg", width: 100%, height: 100%),
)[
  #place(top + left, dx: 0.4cm, dy: 0.25cm, image("assets/vu-logo-white.png", width: 1.7cm))
  #place(bottom + left, dx: 0.95cm, dy: -0.55cm)[
    #block(width: 12.2cm)[
      #text(font: display, size: 7.5pt, fill: gold, tracking: 0.14em)[APPLIED LABOR ECONOMICS 2026 · EXAM TYPE 5]
      #v(0.16cm)
      #text(font: display, size: 20pt, fill: white, weight: "bold")[Beyond Wages]
      #v(0.2cm)
      #text(size: 8.8pt, fill: vu-20)[Heterogeneity in hours worked, Lithuania 2018.]
      #v(0.22cm)
      #text(size: 9pt, fill: white)[Aidas Kriščiūnas]
      #v(0.08cm)
      #text(size: 7.5pt, fill: vu-20)[Vilnius University, Faculty of Economics and Business Administration]
      #v(0.04cm)
      #text(size: 7.5pt, fill: vu-20)[Quantitative Economics student]
      #v(0.22cm)
      #text(size: 7.8pt, fill: white)[13 December 2026 · Structure of Earnings Survey]
    ]
  ]
]

// ---------------------------------------------------------------- Slide 2
#slide("1 · Question", "Do hours vary beyond wages?")[
  #text(size: 11pt, fill: vu-dark)[Beyond wages, is there heterogeneity in hours worked?]
  #v(0.35cm)
  - Data: the 2018 Structure of Earnings Survey, 43,164 employees in 4,446 local units.
  - Sample: 43,163 employees after cleaning. All estimates use the B52 weight.
  - Method: descriptive statistics, an Oaxaca-Blinder decomposition, quantile gaps and weighted regressions.
  #note[A local unit is a workplace. Hours are paid hours in October, B32.]
]

// ---------------------------------------------------------------- Slide 3
#slide("2 · The shape of hours", "Hours are lumpy, not smooth")[
  #fig("../results/figures/hours_distribution.png", width: 11.4cm)
  #grid(
    columns: (1fr, 1fr, 1fr),
    stat(fmt(mean_weekly), "mean weekly hours"),
    stat(pct(share183), "work exactly 183 hours"),
    stat(pct(pt_share), "work part-time"),
  )
]

// ---------------------------------------------------------------- Slide 4
#slide("3 · Firms", "The workplace shapes hours")[
  #grid(
    columns: (54%, 1fr),
    column-gutter: 0.5cm,
    [ #fig("../results/figures/firm_hours_distribution.png", width: 7.6cm) ],
    [
      #stat(pct(between, d: 0), "of variance is between units")
      #v(0.2cm)
      #stat(pct(r2c, d: 0) + " → " + pct(r2u, d: 0), "R-squared, composition → unit effects")
      #v(0.2cm)
      #text(size: 8pt)[Unit mean hours run from #fmt(unit_p10) to #fmt(unit_p90) weekly, 10th to 90th percentile.]
    ],
  )
]

// ---------------------------------------------------------------- Slide 5
#slide("4 · Gender", "The gap lives in the lower tail")[
  #grid(
    columns: (52%, 1fr),
    column-gutter: 0.5cm,
    [ #fig("../results/figures/gender_gap_quantiles.png", width: 7.4cm) ],
    [
      - Mean gap: #fmt(gap) weekly hours. Women #fmt(wf), men #fmt(wm).
      - The gap is #fmt(q10) hours at the 10th percentile and #fmt(q25) at the 25th.
      - It is #fmt(q50) at the median and above.
    ],
  )
]

// ---------------------------------------------------------------- Slide 6
#slide("5 · Why", "Part-time work explains the mean gap")[
  #grid(
    columns: (50%, 1fr),
    column-gutter: 0.5cm,
    [ #fig("../results/figures/oaxaca_contributions.png", width: 7.2cm) ],
    [
      #stat(fmt(pt_contrib) + " h", "part-time contribution")
      #v(0.25cm)
      #text(size: 8.4pt)[
        Part-time work carries #fmt(pt_contrib) of the #fmt(gap)-hour gap.
        Explained: #fmt(explained). Unexplained: #fmt(unexplained).
        Equal part-time rates close #pct(cf_closed, d: 0) of the gap.
      ]
    ],
  )
]

// ---------------------------------------------------------------- Slide 7
#slide("6 · Wages", "Pay and hours barely move together")[
  #grid(
    columns: (52%, 1fr),
    column-gutter: 0.5cm,
    [ #fig("../results/figures/hours_by_wage_decile.png", width: 7.4cm) ],
    [
      - Weighted correlation: #fmt(corr, d: 2). Within units: #fmt(corr_within, d: 2).
      - Within-unit wage coefficient: #fmt(wage_within.coef, d: 2) hours (#ptext(wage_within.p_value)).
      - Without part-time: #fmt(wage_only.coef, d: 2). Part-time carries the wage link.
    ],
  )
]

// ---------------------------------------------------------------- Slide 8
#slide("7 · Robustness", "The story holds under other assumptions")[
  #vtable(
    (1.7fr, 1fr, 1fr, 1fr),
    ("Specification", "Explained", "Part-time", "Unexplained"),
    rob.robustness.rows.map(r => (
      r.specification,
      fmt(r.explained, d: 2),
      fmt(r.part_time_contribution, d: 2),
      fmt(r.unexplained, d: 2),
    )),
    size: 7.6pt,
  )
  #note[Male reference, no weights and another part-time definition. The part-time term stays near 2 hours.]
]

// ---------------------------------------------------------------- Slide 9
#slide("8 · Reproduce", "The pipeline in three commands")[
  ```bash
  uv sync
  uv run python scripts/01_prepare.py
  # then 02_profile to 07_extended, in order
  ```
  #note[Each script writes JSON and figures to results/. The README lists every command.]
]

// ---------------------------------------------------------------- Slide 10
#slide("9 · Project", "One folder, one reproducible pipeline")[
  #vtable(
    (1.25fr, 1fr),
    ("Folder", "Contents"),
    (
      ("data/", "raw SES extract and the analysis sample"),
      ("scripts/", "01_prepare to 07_extended"),
      ("results/", "JSON, regression table, figures"),
      ("report/", "Typst source and the PDF"),
      ("slides/", "this deck and its assets"),
      ("typst-packages/", "codly and elembic, pinned"),
      ("docs/", "the exam brief"),
    ),
    size: 7.6pt,
  )
  #note[uv.lock pins the Python dependencies and typst.lock pins the Typst ones.]
]

// ---------------------------------------------------------------- Slide 11
#slide("10 · Takeaways", "What to do with this")[
  - Hours, not only wages: part-time contracts drive the mean gap.
  - Audit hours per workplace: unit effects raise R-squared from #pct(r2c, d: 0) to #pct(r2u, d: 0).
  - Target the lower tail: childcare and full-time access help women most.
  #v(0.15cm)
  #text(size: 8.2pt, fill: grey)[These are associations in one cross-section, not causal effects.]
]

// ---------------------------------------------------------------- Slide 12
#page(
  margin: 0pt,
  background: image("assets/facets.svg", width: 100%, height: 100%),
)[
  #place(top + left, dx: 0.4cm, dy: 0.25cm, image("assets/vu-logo-white.png", width: 1.7cm))
  #align(center + horizon)[
    #block(width: 12cm)[
      #text(font: display, size: 10pt, fill: gold, tracking: 0.14em)[APPLIED LABOR ECONOMICS 2026]
      #v(0.4cm)
      #text(font: display, size: 20pt, fill: white, weight: "bold")[Thank you]
      #v(0.35cm)
      #text(size: 9pt, fill: vu-20)[Questions and discussion are welcome.]
      #v(0.2cm)
      #text(size: 8.5pt, fill: vu-20)[Aidas Kriščiūnas · Quantitative Economics student]
      #v(0.45cm)
      #text(size: 9pt, fill: gold)[The report and the code are in the repository.]
    ]
  ]
]
