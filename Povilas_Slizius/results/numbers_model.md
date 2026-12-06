# Daylight and prediction model

## Daylight (51 weeks, weekly means, ill nights left out)

- HRV: correlation with day length r = -0.51; change per extra hour of daylight -0.89 ms (95% CI -1.27 to -0.50)
  - spring (days getting longer) minus autumn at the same day length: -4.4 ms (95% CI -7.0 to -1.8)
- RHR: correlation with day length r = -0.09; change per extra hour of daylight -0.05 bpm (95% CI -0.23 to +0.11)
  - spring (days getting longer) minus autumn at the same day length: +1.0 bpm (95% CI -0.1 to +2.0)

## Predicting tonight's value in the evening (trained before 2026-09-01, tested on 96 nights after)

Mean absolute error on the test nights (lower is better):

- HRV: model 7.13 ms (R² -0.04); without training type 6.78; guess = my baseline 7.14; guess = last night 7.50
- RHR: model 1.83 bpm (R² 0.02); without training type 1.88; guess = my baseline 1.95; guess = last night 2.24

What moves tonight's HRV (ms per unit, all nights):

- my baseline (ms): +0.71 (95% CI +0.46 to +0.97)
- last night's HRV vs baseline (ms): +0.28 (95% CI +0.18 to +0.37)
- last night's sleep (h): +0.16 (95% CI -0.53 to +0.93)
- last night's skin temp (deg C): -2.50 (95% CI -5.33 to +0.44)
- day length (h): -0.30 (95% CI -0.65 to +0.10)
- hard day (vs rest): -6.41 (95% CI -9.14 to -3.79)
- double day (vs rest): -6.06 (95% CI -8.92 to -3.28)
- meet day (vs rest): -4.08 (95% CI -8.21 to +0.29)
- holiday day (vs rest): -3.70 (95% CI -8.05 to +0.48)

What moves tonight's RHR (bpm per unit, all nights):

- my baseline (bpm): +0.60 (95% CI +0.35 to +0.90)
- last night's RHR vs baseline (bpm): +0.28 (95% CI +0.19 to +0.44)
- last night's sleep (h): -0.10 (95% CI -0.37 to +0.16)
- last night's skin temp (deg C): +0.49 (95% CI -0.56 to +1.56)
- day length (h): -0.06 (95% CI -0.16 to +0.03)
- hard day (vs rest): +2.98 (95% CI +2.07 to +3.93)
- double day (vs rest): +2.58 (95% CI +1.72 to +3.42)
- meet day (vs rest): +3.41 (95% CI +2.12 to +4.77)
- holiday day (vs rest): +2.18 (95% CI +0.64 to +3.74)
