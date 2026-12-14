# Summary

Data: 4,417,262 clean GPS readings of 737 vehicles, 2026-12-06 20:06 to 2026-12-14 18:25.

## Punctuality

- On time (-1 to +3 min): **69%** of readings; late 23%, early 8%.
- Mean delay of a trip: 114 ± 1 s (median of readings 53 s).
- Buses: 68% on time.
- Trolleybuses: 70% on time.
- Weekdays: worst hour 17:00 (41% on time), best 05:00 (84%).
- Least punctual route: bus 43, 48% on time.

## Delay along a trip

- Straight-line fit: delay grows by 4.62 ± 0.02 s per minute of travel, but χ²/ndf = 5208.4/10: a constant rate does not describe the data.
- Cubic fit: χ²/ndf = 111.5/8: the rate of falling behind changes along the trip.
- Delays are not normally distributed: skewness 2.9, excess kurtosis 10 (a normal distribution has 0 and 0): a sharp peak near 0 and a long tail of late vehicles.

## Bunching

- 8% of readings on frequent routes had less than half the timetabled gap to the vehicle ahead.
- Most bunching: bus 33 (18% of readings).
- Gap ratios: median 0.98, skewness 1.1: most vehicles keep their spacing, a few fall very far behind.

## Speed

- Slowest route: bus 201, 11.6 km/h including stops.
- Weekdays: slowest at 17:00 (16.1 km/h), fastest at 04:00 (25.6 km/h).

Figures: `results/figures/`.
