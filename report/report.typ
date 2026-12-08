// Report source for the Applied Labor Economics take-home exam.
// This is an AI-assisted draft. The author must rewrite and verify the text.
// Build: typst compile --root . report/report.typ report/report.pdf

// Two builds come from this one source:
//   draft (default):  typst compile --root . report/report.typ report/report.pdf
//   submission:       typst compile --root . --input draft=false report/report.typ report/report-submission.pdf
#let draft = if "draft" in sys.inputs { sys.inputs.draft != "false" } else { true }

#let profile = json("../results/data_profile.json")
#let desc = json("../results/descriptives.json")
#let reg = json("../results/regressions.json")
#let dec = json("../results/decomposition.json")
#let rob = json("../results/rif_robustness.json")
#let ext = json("../results/extended.json")

#let r2_comp = ext.firm_effects.r2_composition
#let r2_unit = ext.firm_effects.r2_composition_plus_local_unit
#let r2_inc = ext.firm_effects.increment
#let r2_inc_share = ext.firm_effects.share_of_unexplained_variance_from_units
#let above183 = ext.mass_points.share_above_183_monthly
#let above200 = ext.mass_points.share_above_200_monthly
#let above45 = ext.mass_points.share_above_45_weekly
#let cf_hours = ext.part_time_counterfactual.hours_gained_if_male_part_time_rate
#let cf_gap = ext.part_time_counterfactual.counterfactual_gap
#let cf_closed = ext.part_time_counterfactual.share_of_gap_closed
#let ft_w = ext.part_time_counterfactual.women_full_time_weekly_hours
#let pt_w_h = ext.part_time_counterfactual.women_part_time_weekly_hours
#let g_age = ext.gap_by_age
#let g_edu = ext.gap_by_education

#let fmt(x, d: 1) = str(calc.round(x, digits: d))
#let fmt2(x) = {
  let s = fmt(x, d: 2)
  if not s.contains(".") { s + ".00" }
  else if s.split(".").at(1).len() == 1 { s + "0" }
  else { s }
}
#let pct(x, d: 1) = fmt(x * 100, d: d) + "%"
#let pval(x) = if x < 0.001 { "<0.001" } else { fmt(x, d: 3) }
#let ptext(x) = if x < 0.001 { "p < 0.001" } else { "p = " + fmt(x, d: 3) }

#let mean_weekly = desc.sample.weighted_mean_hours / 4.345
#let median_weekly = profile.hours.overall.p50 / 4.345
#let ft_weekly = profile.hours.by_contract.at(0).weighted_mean_hours / 4.345
#let pt_weekly = profile.hours.by_contract.at(1).weighted_mean_hours / 4.345
#let firm_p10 = desc.firm_level.p10 / 4.345
#let firm_p90 = desc.firm_level.p90 / 4.345
#let firm_sd = desc.firm_level.sd_of_unit_means / 4.345
#let within_sd = desc.firm_level.median_within_unit_sd / 4.345
#let between = profile.variance_decomposition_hours.between_unit_share

#let gap = dec.raw_gap.gap_weekly_hours
#let wf = dec.raw_gap.women_weekly_hours
#let wm = dec.raw_gap.men_weekly_hours
#let q10 = dec.quantiles.at(0).gap_weekly_hours
#let q25 = dec.quantiles.at(1).gap_weekly_hours
#let q50 = dec.quantiles.at(2).gap_weekly_hours
#let explained = dec.oaxaca.explained_weekly_hours
#let unexplained = dec.oaxaca.unexplained_weekly_hours
#let explained_share = dec.oaxaca.explained_share
#let pt_contrib = dec.oaxaca.detailed_explained.part_time
#let occ_contrib = dec.oaxaca.detailed_explained.occupation
#let edu_contrib = dec.oaxaca.detailed_explained.education
#let age_contrib = dec.oaxaca.detailed_explained.age
#let size_contrib = dec.oaxaca.detailed_explained.firm_size
#let ind_contrib = dec.oaxaca.detailed_explained.industry
#let ten_contrib = dec.oaxaca.detailed_explained.tenure

#let pt_women = desc.by_group.sex.at(0).weighted_part_time_share
#let pt_men = desc.by_group.sex.at(1).weighted_part_time_share
#let age60 = desc.by_group.age_group.at(4).weighted_mean_hours / 4.345
#let age30 = desc.by_group.age_group.at(1).weighted_mean_hours / 4.345
#let edu4 = desc.by_group.education.at(3).weighted_mean_hours / 4.345
#let small = desc.by_group.firm_size.at(0).weighted_mean_hours / 4.345
#let large = desc.by_group.firm_size.at(2).weighted_mean_hours / 4.345
#let corr = profile.correlations.hours_with_log_hourly_wage.overall
#let corr_within = profile.correlations.hours_with_log_hourly_wage.within_local_unit
#let wage_overall = reg.headline_terms.with_wage.log_hourly_earnings
#let wage_within = reg.headline_terms.within_local_unit.log_hourly_earnings
#let wage_within_only = reg.headline_terms.within_local_unit_wage_only.log_hourly_earnings
#let part_time_coef = reg.headline_terms.contract.at("part_time[T.True]")
#let r2_within_only = reg.models.within_local_unit_wage_only.r2_within
#let female_comp = reg.headline_terms.composition.at("female[T.True]")

#let author-note(body) = block(
  stroke: (left: 2pt + gray),
  inset: (left: 0.8em, top: 0.4em, bottom: 0.4em),
  text(fill: gray, size: 10pt, style: "italic")[#body],
)

#set page(
  paper: "a4",
  margin: (x: 2.5cm, top: 2.5cm, bottom: 2.5cm),
  numbering: "1",
  header: context [
    #set text(size: 9pt, fill: gray)
    Aidas Kriščiūnas, Exam ID 307
    #h(1fr)
    Beyond Wages
  ],
)
#set text(font: "TeX Gyre Termes", size: 12pt, lang: "en")
#set par(leading: 0.72em, justify: true)
#set heading(numbering: "1.")
#show heading.where(level: 1): it => block(above: 1.4em, below: 0.7em)[
  #set text(size: 14pt, weight: "bold")
  #it
]
#show heading.where(level: 2): it => block(above: 1.1em, below: 0.5em)[
  #set text(size: 12pt, weight: "bold")
  #it
]

#page(header: none, numbering: none)[
  #v(3.2cm)
  #align(center)[
    #text(size: 17pt, weight: "bold")[Beyond Wages: Heterogeneity in Hours Worked]
    #v(0.4em)
    #text(size: 13pt)[Evidence from the 2018 Structure of Earnings Survey]
    #v(1.6em)
    #text(size: 12pt)[Applied Labor Economics 2026]
    #v(0.3em)
    #text(size: 12pt)[Take-Home Examination, Exam Type 5]
    #v(2.4em)
    #text(size: 12pt)[
      Aidas Kriščiūnas \
      Exam ID 307 \
      aidas.krisciunas\@evaf.stud.vu.lt
    ]
    #v(2.4em)
    #text(size: 11pt)[Vilnius University] \
    #text(size: 11pt)[Quantitative Economics Programme]
    #v(0.3em)
    #text(size: 11pt)[7 December 2026]
  ]
  #v(1.6em)
  #if draft [
    #align(center)[
      #text(size: 9pt, fill: gray)[Draft for author rewrite. Remove this line before submission.]
    ]
  ]
]

#align(center)[#text(size: 14pt, weight: "bold")[Abstract]]
#v(0.3em)

Paid hours vary much more than a single full-time schedule. This report uses the
2018 Structure of Earnings Survey for Lithuania to describe heterogeneity in
hours worked across contracts, firms and workers. The weighted mean is
#fmt(mean_weekly, d: 1) paid hours per week. About #pct(desc.sample.weighted_share_at_183_hours, d: 0)
of employees work exactly 183 hours in October, and
#pct(desc.sample.weighted_share_part_time, d: 1) work part-time. Local units differ
widely. The 10th percentile of unit mean hours is #fmt(firm_p10, d: 1) weekly
hours and the 90th is #fmt(firm_p90, d: 1), and #pct(between, d: 0) of the
variance in hours is between units. The gender gap in weekly hours is
#fmt(gap, d: 1) hours on average. The gap is concentrated below the median:
#fmt(q25, d: 1) hours at the 25th percentile and zero at the median and above.
An Oaxaca-Blinder decomposition shows that part-time composition explains
almost all of the mean gap. Wages are weakly related to hours. These are
associations in a single cross-section, not causal effects.

= Motivation and relevance

Earnings depend on two margins: the wage rate and the number of hours worked.
Labor economics often studies the first margin. The second margin receives less
attention, even though hours shape income, leisure, childcare and firm costs.
This report asks whether hours worked vary across workers and firms in Lithuania
beyond what wages can explain.

The question matters for three reasons. First, a worker with a low hourly wage
can still earn a living wage by working long hours. Second, differences in hours
can create gender gaps in earnings even when hourly pay is equal. Third, firms
with different schedules and part-time shares can offer very different jobs.

The 2018 Structure of Earnings Survey (SES) provides a suitable source. It
records paid hours, earnings, worker characteristics and firm characteristics
for a large sample of employees. The extract contains 43,164 employees in 4,446
local units. A local unit is a workplace, such as a factory, shop or office.

The report studies three margins. The first is the contract margin: full-time
and part-time work. The second is the firm margin: differences between local
units. The third is the worker margin, with a focus on the gender gap. The
analysis describes the distribution of hours, decomposes the gender gap at the
mean, and checks whether the gap differs across the distribution. It then relates
hours to wages with weighted regressions and within-firm models.

The main finding is that hours heterogeneity is not mainly a wage phenomenon.
It is a part-time and firm phenomenon. The gender gap is #fmt(gap, d: 1) weekly
hours on average, and it is concentrated below the median. Part-time composition
explains almost all of the mean gap. About #pct(between, d: 0) of the variance in
hours is between local units.

= Data and empirical approach

== Data

The SES is a quadrennial employer survey. The 2018 wave covers employees in
Lithuania and records hours, earnings and characteristics for each worker and
each local unit. The extract is a single cross-section. The grossing-up factor
`B52` scales the sample to the population, and all descriptives use this weight.

Paid hours are `B32`, the number of hours paid in October. The report converts
`B32` to a weekly equivalent by dividing by 4.345, the average number of weeks
in a month. October has 4.43 weeks, so the conversion is approximate.
Hours of overtime are `B321`. Normal hours relative to a full-timer are `B271`.
Contractual working time is `B27`, with values `FT` and `PT`. Hourly earnings are
`B43`. The worker controls are sex (`B21`), age group (`B22`), education (`B25`),
occupation (`B23`) and tenure (`B26`). The firm controls are size (`A12`) and
industry (`NACE`).

The analysis keeps employees with paid hours between 1 and 300 per month,
positive earnings and a positive weight. One observation with 306 hours is
excluded. The final sample has 43,163 employees in 4,446 local units. The audit
is in `results/prepare_audit.json`.

== Empirical approach

The analysis has five parts. First, it describes the distribution of weekly
hours and group means. A quantile is a point in the distribution, such as the
25th percentile. Second, it splits the variance of hours into a between-unit and
a within-unit part. Third, it decomposes the gender gap at the mean with the
Oaxaca-Blinder method, #cite(<oaxaca1973>, form: "prose") and
#cite(<blinder1973>, form: "prose"). Fourth, it estimates weighted regressions
of hours on worker and firm characteristics, with cluster-robust standard errors
by local unit, and compares the share of variance explained with and without
local-unit effects. Fifth, it recomputes the mean gap under a counterfactual
part-time rate for women. The SES also underpins Eurostat's decomposition of the
unadjusted gender pay gap #cite(<eurostat2018>).

The decomposition splits the mean gap into an explained part and an unexplained
part. The explained part values the difference in average characteristics at the
pooled coefficients. The unexplained part captures differences in coefficients,
including the intercept. The detailed contributions group the dummy variables
into part-time, age, education, occupation, firm size, industry and tenure. The
detailed unexplained terms depend on the omitted category, so the report
interprets the aggregate unexplained part only.

The report also compares weighted quantiles at the 10th, 25th, 50th, 75th and
90th percentiles. This shows whether the mean gap hides differences across the
distribution. The regressions use `B52` weights. The within-unit model demeans
hours and covariates by local unit, so it compares workers in the same
workplace. A second within-unit model excludes part-time work.

All estimates are associations. The data are a single cross-section. Part-time
work is a choice or a constraint, not a random treatment. Selection into
employment is not modeled. `B32` refers to October. The report makes no causal
claim. The robustness checks repeat the mean decomposition with male reference
coefficients, without weights, and with an alternative part-time definition
(`B271` below 100).

= Results and economic interpretation

== The distribution of hours

The weighted mean is #fmt(mean_weekly, d: 1) weekly hours (#fmt(desc.sample.weighted_mean_hours, d: 1)
per month). The median is #fmt(median_weekly, d: 1) weekly hours
(#fmt(profile.hours.overall.p50, d: 0) per month). The distribution has a large
mass at the median: #pct(desc.sample.weighted_share_at_183_hours, d: 1) of
weighted employees report exactly 183 monthly hours. Part-time work covers
#pct(desc.sample.weighted_share_part_time, d: 1) of weighted employees. Full-time workers average
#fmt(ft_weekly, d: 1) weekly hours and part-time workers average
#fmt(pt_weekly, d: 1).

#figure(
  image("../results/figures/hours_distribution.png", width: 78%),
  caption: [Paid hours in October, all employees and by contractual working time. Source: @ses2018.],
)

Figure 1 shows two regimes. Full-time work creates a narrow peak near 42 weekly
hours. Part-time work creates a wide spread below it. The peak is not a smooth
labor-supply response. It reflects standard full-time schedules. The part-time
spread is the main source of variation in the lower half of the distribution.

The upper tail is smaller but not empty. About #pct(above183, d: 0) of employees
work more than 183 hours in October, #pct(above200, d: 1) work more than 200, and
#pct(above45, d: 1) exceed 45 hours in a week. A large mass at the standard
schedule and a thin long-hours tail are what a schedule-driven labor market looks
like: hours are set by contractual norms and overtime, not only by individual
choice.

#figure(
  table(
    columns: (auto, 1fr),
    align: (left, right),
    stroke: none,
    table.header([Measure], [Value]),
    table.hline(stroke: 0.8pt),
    [Employees], [43,163],
    [Local units], [4,446],
    [Weighted mean weekly hours], [#fmt(mean_weekly, d: 1)],
    [Median weekly hours], [#fmt(median_weekly, d: 1)],
    [Part-time share], [#pct(desc.sample.weighted_share_part_time, d: 1)],
    [Share at 183 monthly hours], [#pct(desc.sample.weighted_share_at_183_hours, d: 1)],
    [Full-time mean weekly hours], [#fmt(ft_weekly, d: 1)],
    [Part-time mean weekly hours], [#fmt(pt_weekly, d: 1)],
  ),
  caption: [Sample summary. All statistics use the `B52` weight.],
)

== Firm heterogeneity

Local units differ widely. The 10th percentile of unit mean hours is
#fmt(firm_p10, d: 1) weekly hours and the 90th percentile is
#fmt(firm_p90, d: 1). The standard deviation of unit means is
#fmt(firm_sd, d: 1) weekly hours. #desc.firm_level.units_below_120_hours units
average below 120 monthly hours, and #desc.firm_level.units_above_200_hours
average above 200. About #pct(between, d: 0) of the variance in weekly hours is
between units. The remaining #pct(1 - between, d: 0) is within units. The median
within-unit standard deviation is #fmt(within_sd, d: 1) weekly hours.

Regression evidence points the same way. Worker and job composition explains
#pct(r2_comp, d: 0) of the variance in weekly hours. Giving each local unit its
own intercept raises the share to #pct(r2_unit, d: 0). The
#fmt(r2_inc * 100, d: 1)-point gain is #pct(r2_inc_share, d: 0) of the variance
that composition leaves unexplained. Workplaces therefore differ beyond the
workers they employ, but composition already carries most of the difference.

#figure(
  image("../results/figures/firm_hours_distribution.png", width: 74%),
  caption: [Distribution of mean paid hours across local units. Source: @ses2018.],
)

Figure 2 shows that many units cluster near full-time hours, but a long left
tail exists. These differences can reflect industry, firm size, schedules and the
part-time mix. The within-unit variation shows that firm averages hide worker
differences. A firm with a high average can still employ part-time workers, and
a firm with a low average can employ full-time workers.

== The gender gap

Women average #fmt(wf, d: 1) weekly hours and men average #fmt(wm, d: 1). The raw
gap is #fmt(gap, d: 1) hours per week, or #fmt(dec.raw_gap.gap_monthly_hours, d: 1)
hours per month. The gap is not uniform. At the 10th percentile it is
#fmt(q10, d: 1) hours, at the 25th percentile it is #fmt(q25, d: 1), and at the
median and above it is #fmt(q50, d: 1). The mean gap comes from the lower tail.

#figure(
  image("../results/figures/gender_gap_quantiles.png", width: 72%),
  caption: [Gender gap in weekly paid hours by quantile. A positive value means that men work more hours. Source: @ses2018.],
)

The Oaxaca-Blinder decomposition explains the mean gap. Table 2 reports the
results. Measured characteristics explain #fmt(explained, d: 2) of the
#fmt(gap, d: 2)-hour gap, or #pct(explained / gap, d: 0). The unexplained part
is #fmt(unexplained, d: 2) hours. Part-time work contributes
#fmt(pt_contrib, d: 2) hours, or #pct(pt_contrib / gap, d: 0) of the gap.
Occupation contributes #fmt(occ_contrib, d: 2), education #fmt(edu_contrib, d: 2)
and age #fmt(age_contrib, d: 2). Firm size, industry and tenure contribute small
negative amounts.

#figure(
  table(
    columns: (1fr, auto, auto),
    align: (left, right, right),
    stroke: none,
    table.header([Component], [Weekly hours], [Share of gap]),
    table.hline(stroke: 0.8pt),
    [Raw gap], [#fmt(gap, d: 2)], [100%],
    [Explained], [#fmt(explained, d: 2)], [#pct(explained / gap, d: 0)],
    [Part-time], [#fmt(pt_contrib, d: 2)], [#pct(pt_contrib / gap, d: 0)],
    [Occupation], [#fmt(occ_contrib, d: 2)], [#pct(occ_contrib / gap, d: 0)],
    [Education], [#fmt(edu_contrib, d: 2)], [#pct(edu_contrib / gap, d: 0)],
    [Age], [#fmt(age_contrib, d: 2)], [#pct(age_contrib / gap, d: 0)],
    [Firm size], [#fmt(size_contrib, d: 2)], [#pct(size_contrib / gap, d: 0)],
    [Industry], [#fmt(ind_contrib, d: 2)], [#pct(ind_contrib / gap, d: 0)],
    [Tenure], [#fmt(ten_contrib, d: 2)], [#pct(ten_contrib / gap, d: 0)],
    [Unexplained], [#fmt(unexplained, d: 2)], [#pct(unexplained / gap, d: 0)],
  ),
  caption: [Oaxaca-Blinder decomposition of the mean gender gap in weekly paid hours. Components do not sum exactly because of rounding.],
)

The part-time result is the core of the story. Women have a part-time rate of
#pct(pt_women, d: 1), compared with #pct(pt_men, d: 1) for men. Part-time jobs
have much lower hours, so this difference in contract types accounts for most of
the average gap. At the 25th percentile, women are more likely to fall below
full-time hours, which produces the larger gap. At the median and above, almost
all workers are full-time, so the gap disappears. The conditional female
coefficient in the composition model is #fmt(female_comp.coef, d: 2) weekly
hours (#ptext(female_comp.p_value)), which is close to the aggregate
unexplained part. The robustness table checks the mean decomposition against other
assumptions. The part-time contribution stays close to the raw gap under a male
reference, without weights, and with an alternative part-time definition.

The gap is not confined to one age band or one education group (Figure 4). It is
#fmt2(g_age.at(0).gap_weekly_hours) hours at ages 14 to 29,
#fmt2(g_age.at(1).gap_weekly_hours) at 30 to 39,
#fmt2(g_age.at(2).gap_weekly_hours) at 40 to 49,
#fmt2(g_age.at(3).gap_weekly_hours) at 50 to 59 and
#fmt2(g_age.at(4).gap_weekly_hours) at 60 and above. By education it falls
from #fmt2(g_edu.at(0).gap_weekly_hours) hours for the least educated to
#fmt2(g_edu.at(3).gap_weekly_hours) for the most educated. This pattern is
hard to reconcile with a pure childcare story, because the part-time difference
is present at every age and is widest among young workers and near retirement.

A counterfactual shows how much of the mean gap rests on this margin. If women
had the male part-time rate and kept their own hours within each contract type,
mean weekly hours would rise by #fmt(cf_hours, d: 1) and the gap would fall to
#fmt2(cf_gap), closing #pct(cf_closed, d: 0) of the raw difference. The
counterfactual and the decomposition both leave a residual gap close to zero.

The unexplained aggregate is close to zero. The detailed unexplained terms
offset each other, and they depend on the omitted category. The report therefore
does not interpret them separately. The result does not mean that employers
treat women and men equally. It means that the measured characteristics,
especially contract type, account for the average gap in this sample.

#figure(
  table(
    columns: (1fr, auto, auto, auto, auto),
    align: (left, right, right, right, right),
    stroke: none,
    table.header([Specification], [Raw gap], [Explained], [Part-time], [Unexplained]),
    table.hline(stroke: 0.8pt),
    [Pooled reference, weighted], [#fmt(rob.robustness.rows.at(0).raw_gap, d: 2)], [#fmt(rob.robustness.rows.at(0).explained, d: 2)], [#fmt(rob.robustness.rows.at(0).part_time_contribution, d: 2)], [#fmt(rob.robustness.rows.at(0).unexplained, d: 2)],
    [Male reference, weighted], [#fmt(rob.robustness.rows.at(1).raw_gap, d: 2)], [#fmt(rob.robustness.rows.at(1).explained, d: 2)], [#fmt(rob.robustness.rows.at(1).part_time_contribution, d: 2)], [#fmt(rob.robustness.rows.at(1).unexplained, d: 2)],
    [Pooled reference, unweighted], [#fmt(rob.robustness.rows.at(2).raw_gap, d: 2)], [#fmt(rob.robustness.rows.at(2).explained, d: 2)], [#fmt(rob.robustness.rows.at(2).part_time_contribution, d: 2)], [#fmt(rob.robustness.rows.at(2).unexplained, d: 2)],
    [Alternative part-time, weighted], [#fmt(rob.robustness.rows.at(3).raw_gap, d: 2)], [#fmt(rob.robustness.rows.at(3).explained, d: 2)], [#fmt(rob.robustness.rows.at(3).part_time_contribution, d: 2)], [#fmt(rob.robustness.rows.at(3).unexplained, d: 2)],
  ),
  caption: [Robustness of the mean Oaxaca decomposition. The alternative part-time definition uses `B271` below 100.],
)

#figure(
  image("../results/figures/part_time_by_age.png", width: 68%),
  caption: [Part-time share by sex and age group. Source: author calculations from @ses2018.],
)

== Other worker and firm groups

Hours also differ by age, education and firm size. Workers aged 60 and above
average #fmt(age60, d: 1) weekly hours, compared with #fmt(age30, d: 1) for
workers aged 30 to 39. Workers with tertiary education above four years average
#fmt(edu4, d: 1) hours, but they have the highest hourly earnings. Small firms
with 1 to 49 employees average #fmt(small, d: 1) hours, compared with
#fmt(large, d: 1) in firms with 250 or more employees.

#figure(
  image("../results/figures/hours_by_group.png", width: 70%),
  caption: [Weighted mean paid hours by worker and firm groups. Source: @ses2018.],
)

These patterns are consistent with part-time composition and firm sorting.
Older workers and highly educated workers are more likely to work part-time.
Small firms employ more part-time workers. A group with high hourly pay can have
low hours, because pay and hours are different margins.

== Wages and hours

Wages are weakly related to hours. The weighted correlation between weekly hours
and log hourly earnings is #fmt(corr, d: 3). Within local units it is
#fmt(corr_within, d: 3). In the weighted model with controls, the coefficient on
log hourly earnings is #fmt(wage_overall.coef, d: 2) weekly hours
(SE #fmt(wage_overall.std_error, d: 2), #ptext(wage_overall.p_value)).
Within local units, the coefficient is #fmt(wage_within.coef, d: 2)
(SE #fmt(wage_within.std_error, d: 2), #ptext(wage_within.p_value)) when
part-time is controlled. Without part-time, it is #fmt(wage_within_only.coef, d: 2)
(SE #fmt(wage_within_only.std_error, d: 2), #ptext(wage_within_only.p_value)).
The wage-only within model explains #pct(r2_within_only, d: 1) of within-unit
variance. Part-time work alone explains about 76%.

#figure(
  table(
    columns: (1fr, auto, auto),
    align: (left, right, right),
    stroke: none,
    table.header([Coefficient], [Weekly hours], [p-value]),
    table.hline(stroke: 0.8pt),
    [Part-time, contract model], [#fmt(part_time_coef.coef, d: 2)], [#pval(part_time_coef.p_value)],
    [Log hourly wage, overall], [#fmt(wage_overall.coef, d: 2)], [#pval(wage_overall.p_value)],
    [Log hourly wage, within unit], [#fmt(wage_within.coef, d: 2)], [#pval(wage_within.p_value)],
    [Log hourly wage, within unit, no part-time], [#fmt(wage_within_only.coef, d: 2)], [#pval(wage_within_only.p_value)],
  ),
  caption: [Selected coefficients from the weighted hours regressions. Standard errors are clustered by local unit. The outcome is weekly paid hours.],
)

The negative within-unit association can reflect salaried jobs, overtime,
measurement error or job design. It is not a causal wage effect. The main point is
that wages explain little of the variation in hours. Contract type and workplace
explain much more.

== Mechanisms

The results point to three mechanisms. First, the part-time margin: some groups
work fewer contractual hours. Second, firm sorting: workers with different hours
work in different local units. Third, wage setting: hourly pay and hours are
weakly related, so low hours do not simply reflect low wages.

The data cannot separate preferences, constraints and employer practices. A
woman can choose part-time work to care for children. A firm can offer part-time
jobs because of its production schedule. A worker can accept a low-hour job
because full-time jobs are scarce. All three stories fit the same cross-section.

= Conclusions

The report finds large and structured heterogeneity in hours worked in Lithuania.
Hours cluster at full-time, but #pct(desc.sample.weighted_share_part_time, d: 1) of
employees work part-time. Firms differ widely, and #pct(between, d: 0) of the
variance in hours is between local units. The gender gap is #fmt(gap, d: 1)
weekly hours on average and #fmt(q25, d: 1) hours at the 25th percentile.
Part-time composition explains almost all of the mean gap. Wages explain little
of the variation in hours.

The results point to specific margins for policy. Part-time work is the main one.
Women have a part-time rate of #pct(pt_women, d: 1) against #pct(pt_men, d: 1) for
men, a part-time job averages #fmt(pt_w_h, d: 1) weekly hours against
#fmt(ft_w, d: 1) for a full-time woman, and equalising the rates would close
#pct(cf_closed, d: 0) of the mean gap. Policies that lower the cost of full-time
work for women, such as affordable childcare and care that matches working hours,
act on that margin. Policies that improve part-time jobs, such as proportional
pay, benefits and promotion, lower the cost of shorter hours for those who stay
part-time. Because #pct(above183, d: 0) of employees work more than the standard
month, hours regulation and overtime enforcement matter for the long-hours tail.
Firm-level hours audits can show where full-time and part-time jobs diverge.

The analysis has limits. It uses one cross-section, so it cannot identify causal
effects. Hours refer to October. The data are employer-reported. Selection into
employment is not modeled. Part-time work is a choice or a constraint, not a
random treatment. Unpaid hours are not observed. Future work can use panel data,
linked employer-employee data, and direct measures of preferences and childcare
constraints.

The answer to the research question is yes. Hours heterogeneity is large, and it
is not mainly a wage phenomenon. It is a part-time and firm phenomenon, with a
gender gap at the bottom of the distribution. The robustness checks keep the
same mean result.

= References

#bibliography("refs.bib", style: "apa", title: none)

= AI-use statement

Ideas and analysis decisions were mine. I used an AI coding assistant (Omo/Senpi) to scaffold the code, scripts, and repository structure. I reviewed the code, checked the results, and I am responsible for the final report.
