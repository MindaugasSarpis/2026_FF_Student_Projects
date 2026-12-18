# How Reliable Is Vilnius Public Transport?

*Jokubas Jurgaitis · Best Research and Data Analysis Practices from CERN · December 2026*

## Question

How punctual are Vilnius buses and trolleybuses, how often do they bunch
together, and where and when do they slow down?

## Data

The open live feed of stops.lt (source: JUDU, judu.lt; free under its terms of
use) gives every vehicle's
position, speed, delay against the timetable and gap to the vehicle ahead, but
only for the present moment. A GitHub Actions workflow saved it once a minute
from 6 to 15 December 2026, with the GTFS timetable whenever it changed: 4.7
million rows, 201 raw files, published in a separate repository and
downloaded by a script at a fixed commit.

## Method

A pipeline of Python scripts, run by one command (`bash rebuild.sh`), cleans
the snapshots, matches each trip with the timetable valid that day, computes
statistics, fits and figures, and runs 8 tests. Two properties of the feed
were checked against the timetable: its delay agrees within 60 s for 96% of
vehicles at a stop, and its gap to the vehicle ahead matches the planned gap
(median ratio 0.98). Delays of exactly 0 s (25% of values, the feed's "no
value") and beyond −10/+30 min were treated as missing. Means and standard
errors are taken over trips, not readings, because readings of one trip are
correlated. A Streamlit dashboard shows the results and a live map.

## Results

- **On time** (−1 to +3 min) in **69%** of 3.1 million delay readings; mean
  trip delay 112 ± 1 s. On weekdays the share falls from 84% at 05:00 to
  **41% at 17:00**; weekends stay above 67% until late afternoon.
- **Least punctual:** bus 43 (48%). Buses and trolleybuses are alike (68%, 70%).
- **Delays are strongly skewed** (skewness 2.9, excess kurtosis 10): most
  vehicles are close to schedule, a long tail is very late.
- **Delay builds up along a trip:** 4.55 ± 0.02 s per minute of travel on
  average, but a constant rate is rejected (χ²/ndf = 5351/10), and so is a
  cubic (113/8): with this much data, differences between routes and times of
  day are larger than the statistical errors.
- **Bunching:** 8% of readings on frequent routes have less than half the
  planned gap; bus 33 is worst (17%).
- **Speed** including stops falls from 26 km/h at 04:00 to 16 km/h at the
  evening peak; the city centre is slowest.

## Conclusions

Vilnius public transport keeps to its timetable most of the day, but the
weekday peaks, especially the evening one, push more than half of the
vehicles off schedule, and buses then also lose their spacing. A single
"delay per minute" does not describe this; a model by route and time of day
would be the next step.

**Limitations:** one winter week; Tuesday evening missing; the feed's fields
are undocumented and were checked against the timetable instead.
