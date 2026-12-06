# Does my training show up in my body?

*One-page report. Swimmer, Oura Ring data 2025-11-29 to 2026-12-05. Written by `scripts/report.py` from the results of the last rebuild.*

**Question.** Do hard swim sessions and early morning practices show up in my HRV, heart rate and sleep at night? And can the same data spot illness?

**Data.** 365 nights from my Oura Ring (HRV, lowest and average heart rate, breathing, skin temperature, sleep timing and stages, naps), downloaded through the Oura API by `scripts/oura_script.py`. My usual training week (hard Tue/Thu/Sat, double practice Mon/Wed/Fri, rest Sunday), 13 meets and a 5-week holiday without training, which serves as a control. Day length in Vilnius is calculated from the sun's position.

**Method.** Each night is compared with my own baseline (median of the previous 28 healthy nights). Means come with 95% bootstrap confidence intervals (fixed seed). Probably-ill nights (skin temperature at least +0.5 °C on 2+ nights in a row) are left out of the training comparisons.

## Findings

1. **Training lowers HRV; the rest day restores it.** After a training day my HRV is -5.2 ms [95% CI -7.9 to -2.6] and my lowest heart rate +2.0 bpm [95% CI +1.3 to +2.7] compared with after Sunday rest. The average heart rate through the night agrees: +2.1 bpm [95% CI +1.2 to +2.9]. Checked against the same weekdays in the holiday (no training), the training effect on HRV remains -8.7 ms [95% CI -14.5 to -3.2], so it is training, not the weekday. Hard and double days do not differ: -0.7 ms [95% CI -2.7 to +1.4]. See `figures/fig03_weekend_slopes.png`.
2. **A 06:00 practice costs sleep.** The night before, I wake 2 h 58 min earlier but go to bed only 1 h 17 min earlier, so I sleep **1 h 23 min less** -1.38 h [95% CI -1.65 to -1.10]. See `figures/fig05_sleep_diary.png`.
3. **Illness is visible, but not in HRV.** I found 3 illnesses (12 nights). On those nights the lowest heart rate was +7.1 bpm [95% CI +4.3 to +10.5] and breathing +0.88 per min [95% CI +0.30 to +1.63]. Measured in typical night-to-night swings, skin temperature moved +3.5, average heart rate +2.7 and HRV only -0.4. See `figures/fig11_illness_fingerprint.png`.
4. **Daylight is not the cause of the seasonal pattern.** HRV is lower when days are long (r = -0.51 over 51 weeks), but at the same day length spring was -4.4 ms [95% CI -7.0 to -1.8] compared with autumn, so the racing season fits better than the light. See `figures/fig15_daylight_loop.png`.
5. **Explaining is not predicting.** A model of tonight's HRV confirms a hard day lowers it by 6.4 ms [95% CI -9.1 to -3.8], yet it predicts single nights no better than my baseline (error 7.1 vs 7.1 ms): night-to-night noise is bigger than the effect. See `figures/fig18_what_moves_hrv.png`.
6. **Naps do not clearly disturb the night.** I napped on 193 of 327 training days (median 56 min). Adjusted for day type, falling asleep took +2.1 min [95% CI -0.5 to +4.8] longer.

## Limitations

Day types are my planned week; Oura saw the swim on only 157 of 284 planned training days, and only mornings with a swim seen count as practice mornings. The holiday control was also travel and lasted only five weeks. Ring measurements are estimates, not a medical ECG. One person, one year: the results describe me, not swimmers in general.

**Rebuild:** `python3 -m pip install -r requirements.txt` then `bash scripts/rebuild.sh` (details in `README.md`).
