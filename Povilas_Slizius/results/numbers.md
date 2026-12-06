# Key numbers

365 nights with HRV; 327 training-period days, 27 break days. Typical night: HRV 48 ms, RHR 48 bpm.

## Q1: the night after (difference from my 28-night baseline)

- **hard** days: HRV -0.7 ms (95% CI -2.1 to +0.7), RHR +0.7 bpm (95% CI +0.1 to +1.4) (n = 122)
- **double** days: HRV -0.1 ms (95% CI -1.5 to +1.4), RHR +0.2 bpm (95% CI -0.2 to +0.6) (n = 122)
- **rest** days: HRV +4.8 ms (95% CI +2.5 to +7.2), RHR -1.6 bpm (95% CI -2.1 to -1.0) (n = 41)

Differences (training period):

- any training day (hard or double) minus rest: HRV -5.2 ms (95% CI -7.9 to -2.6), RHR +2.0 bpm (95% CI +1.3 to +2.7)
- hard minus rest: HRV -5.5 ms (95% CI -8.3 to -2.8), RHR +2.3 bpm (95% CI +1.4 to +3.2)
- hard minus double: HRV -0.7 ms (95% CI -2.7 to +1.4), RHR +0.5 bpm (95% CI -0.3 to +1.3)
- check with the average heart rate through the night: training minus rest +2.1 bpm (95% CI +1.2 to +2.9), hard minus double +0.5 bpm (95% CI -0.3 to +1.3)
- when the lowest heart rate came (0 = start of night, 1 = end): training minus rest -0.07 (95% CI -0.14 to -0.00), hard minus double +0.00 (95% CI -0.05 to +0.05)

Control, same weekdays in the holiday break (should be near 0 if the effect is training):

- Mon-Sat minus Sun: HRV +3.6 ms (95% CI -1.2 to +8.9), RHR +0.2 bpm (95% CI -2.1 to +2.4) (only 5 holiday Sundays)
- training effect vs rest, weekday effect removed: HRV -8.7 ms (95% CI -14.5 to -3.2), RHR +1.9 bpm (95% CI -0.4 to +4.2)
- Tue/Thu/Sat minus Mon/Wed/Fri: HRV -4.1 ms (95% CI -10.6 to +1.8), RHR +1.5 bpm (95% CI -1.1 to +4.5)
- training effect hard vs double, weekday effect removed: HRV +3.5 ms (95% CI -2.9 to +10.0), RHR -1.0 bpm (95% CI -4.1 to +1.6)

Same comparisons with the probably-ill days kept in (robustness check):

- any training day minus rest: HRV -5.2 ms (95% CI -7.8 to -2.7), RHR +2.1 bpm (95% CI +1.4 to +2.8)
- hard minus double: HRV -0.5 ms (95% CI -2.5 to +1.5), RHR +0.5 bpm (95% CI -0.3 to +1.2)

## Q1b: recovery after hard days (HRV vs baseline, ms)

- night 1 after: -0.7 ms (95% CI -2.1 to +0.7)
- night 2 after: +0.9 ms (95% CI -0.6 to +2.4)
- night 3 after: +0.1 ms (95% CI -1.4 to +1.7)

## Q2: morning practice

Night before an early (06:00) practice that Oura saw minus night before a day without morning practice:

- wake time: -2.96 h (95% CI -3.35 to -2.56)
- sleep length: -1.38 h (95% CI -1.65 to -1.10)
- bed time: -1.28 h (95% CI -1.68 to -0.94)
- HRV: +1.1 ms (95% CI -1.4 to +3.6), RHR: -0.3 bpm (95% CI -1.2 to +0.5)

Night after a double day minus night after a hard day:

- sleep length: +0.36 h (95% CI +0.05 to +0.66), bed time: -0.28 h (95% CI -0.59 to +0.03)
- HRV: +0.7 ms (95% CI -1.3 to +2.7), RHR: -0.5 bpm (95% CI -1.3 to +0.2)

## Illness detection (skin temperature +0.5 deg C on 2+ nights in a row, or +1.0 deg C once)

- 12 probably-ill nights in 3 episodes (longest 4 nights); 15 days next to them left out of Q1 and Q2
- ill nights minus normal nights: HRV -3.7 ms (95% CI -8.9 to +0.4), RHR +7.1 bpm (95% CI +4.3 to +10.5), sleep +0.10 h (95% CI -1.08 to +1.29)
- breathing rate: +0.88 breaths/min (95% CI +0.30 to +1.63); average heart rate: +8.6 bpm (95% CI +4.7 to +13.0); lowest heart rate came later in the night by +0.12 (95% CI +0.02 to +0.23) (fraction of the night)
- episodes: results/tables/illness_episodes.csv

## Data coverage

Planned practice seen by Oura: yes 157, no 127, not_planned 43
Tables with `confirmed_only` in the name repeat the analysis on confirmed days only.
