# How Reliable Is Vilnius Public Transport?

**Question:** How punctual are Vilnius buses and trolleybuses, how often do
they bunch together, and where and when do they slow down?

For one week (6–15 December 2026) the live position of every Vilnius bus and
trolleybus was saved once a minute: 4.5 million GPS readings of 737 vehicles.
Matched with the timetable, they show that vehicles are on time in 69% of
readings, but only 41% at the weekday evening peak; that 8% of readings on
frequent routes are bunched; and that average speed falls from 26 to 16 km/h
between night and rush hour.

**Dashboard:** https://vilnius-transport.streamlit.app/

The project has two parts:

1. **Analysis**: scripts that turn the saved positions into statistics,
   figures and fits (`scripts/`, results in `results/`).
2. **Dashboard**: a Streamlit app with a live map of every vehicle and its
   delay, plus the results of the analysis (`dashboard/app.py`).

A one-page report is in [`REPORT.md`](REPORT.md).

## Data

| Source | What it is |
|---|---|
| [gps_full.txt](https://www.stops.lt/vilnius/gps_full.txt) | Live position of every vehicle: route, speed, delay against the timetable, gap to the vehicle ahead and behind |
| [gtfs.zip](https://www.stops.lt/vilnius/vilnius/gtfs.zip) | Timetable in the standard GTFS format: routes, trips, stops, stop times |

**Source and terms of use.** Both are published free of charge by the Vilnius
transport authority JUDU, formerly the municipal enterprise SĮ „Susisiekimo
paslaugos“, on its open data page
([judu.lt/atviri-duomenys](https://judu.lt/atviri-duomenys/)). They are not
under a standard licence such as Creative Commons but under the publisher's own
[terms of use](https://judu.lt/wp-content/uploads/2022/03/Duomenu-naudojimo-salygos-lt.pdf)
(*Duomenų naudojimo sąlygos*, 2017), which name both addresses above. In short:

- the data may be published, also online, translated, and adapted or
  processed without separate consent (point 4.4);
- users must name the publisher as the source, with a link to its website
  (4.3.2), and give it their contact details (4.3.4);
- the data must not be used for advertising, to suggest the publisher's
  endorsement, or to mislead (4.5);
- it is provided as is, and may be changed or removed without notice (4.2, 5.2).

**Data source: JUDU (SĮ „Susisiekimo paslaugos“), [judu.lt](https://judu.lt/),
via [stops.lt](https://www.stops.lt/vilnius/).** The figures, tables and the
dashboard of this project are derived from it and are not endorsed by the
publisher.

**How the data was collected.** The live feed only shows the present moment,
so it had to be saved while it happened. A GitHub Actions workflow in a
separate repository, [qathh/vilnius-transport-data](https://github.com/qathh/vilnius-transport-data),
ran `scripts/collect.py` around the clock: one snapshot a minute, saved
exactly as received in hourly files, plus the timetable whenever it changed
(7 versions). The raw data (201 files, about 200 MB) stays in that repository;
`scripts/download_data.py` downloads it at a fixed commit, so everyone gets
the same files.

- Period: 6 December 2026 21:24 to 15 December 2026 00:53 (Vilnius time).
- Gap: 8 December 17:15 to 9 December 02:55, when the collection stopped and
  restarted. Tuesday evening is therefore missing.

`scripts/collect.py` can also be run on a computer (`python scripts/collect.py`,
stop with `Ctrl+C`); it then saves to `data/raw/gps/`. The analysis does not
read those files, only the published ones in `data/raw/published/`.

## How to run

Requirements: [Miniforge](https://github.com/conda-forge/miniforge) (conda),
and Git Bash on Windows or any terminal on macOS/Linux. About 4 GB of free
memory; the full rebuild takes about 4 minutes.

```bash
git clone https://github.com/MindaugasSarpis/2026_FF_Student_Projects.git
cd 2026_FF_Student_Projects/Jokubas_Jurgaitis
conda env create -f environment.yml
conda activate vilnius-transport

python scripts/download_data.py   # raw data -> data/raw/published/ (about 200 MB)
bash rebuild.sh                   # data/processed/ and results/ from the raw data
streamlit run dashboard/app.py    # opens the dashboard in the browser
```

`rebuild.sh` runs these steps in order:

| Step | Script | Output |
|---|---|---|
| 1 | `scripts/clean.py` | `data/processed/positions.csv.gz`, `results/data_quality.json` |
| 2 | `scripts/timetable.py` | `data/processed/scheduled_trips.csv`, `shapes.csv`, `terminals.csv` |
| 3 | `scripts/analyse.py` | `results/*.csv`, `results/fit.json`, `results/distribution_stats.json` |
| 4 | `scripts/plot.py` | `results/figures/*.png` |
| 5 | `scripts/report.py` | `results/summary.md` |
| 6 | `tests/` (pytest) | 8 checks of the scripts |

All settings (on-time window, outlier limits, bunching thresholds, grid size,
data version) are in `config.json`.

## Methods (short)

- **On time** = between 1 min early and 3 min late (`config.json`).
- **Delay** comes from the feed. Checked against the GTFS timetable for
  vehicles standing at a stop: 96% agree within 60 s.
- **Untrustworthy delays are treated as missing** (`scripts/clean.py`):
  - delays of exactly 0 s (1,063,119 readings, 25% of all delay values):
    about 50 times as common as 1 s or −1 s, and mostly late in a trip, so the
    feed's "no value" rather than "on time to the second";
  - extreme outliers outside −10 to +30 min (70,400 readings, 1.6%): a vehicle
    that far off its timetable is in practice on another trip.
- **Timetable versions**: each day is matched with the GTFS version valid
  that day.
- **Means and standard errors** are taken over trips, not over single
  readings, because readings of the same trip are not independent.
- **Distributions** are compared with a normal curve covering the same middle
  75% of the data (between the 12.5th and 87.5th percentiles, so the tails do
  not stretch it), with skewness and excess kurtosis.
- **Bunching**: gap to the vehicle ahead ÷ the gap planned in the timetable.
  Below 0.5 = bunched, above 1.5 = big gap. Only routes running at least
  every 30 min. Ratios above 3 (47,784 readings, 1.8%) are left out: they
  almost always mean the vehicle ahead dropped out of the feed.
- **Speed**: distance ÷ time between two readings of the same vehicle on the
  same trip, so stops and traffic lights count. End stations, where vehicles
  wait between trips, are left out.
- **Fit**: weighted least squares of mean delay against minutes since the
  trip started, straight line and cubic, with χ² and pulls (Lecture 9).

## Results

All numbers: [`results/summary.md`](results/summary.md); tables in
[`results/`](results/); data cleaning counts in
[`results/data_quality.json`](results/data_quality.json).

**Punctuality.** Vehicles are on time in **69%** of readings, late (more than
3 min) in 23% and early (more than 1 min) in 8%. The mean delay of a trip is
112 ± 1 s; the median reading is 52 s late. Trolleybuses (70%) and buses (68%)
are almost the same. The rush hours decide it: on weekdays the on-time share
falls from 84% at 05:00 to **49% at 08:00** and **41% at 17:00**, while
weekends stay between 67% and 84% until the late afternoon. The least punctual
route is bus 43 (48% on time), the most punctual day route bus 67 (90%).

![On time by hour](results/figures/on_time_by_hour.png)

**Delays are not normally distributed.** Skewness is 2.9 and excess kurtosis
10 (both 0 for a normal distribution): a sharp peak just above 0 and a long
tail of late vehicles.

![Distribution of delays](results/figures/delay_histogram.png)

**Delay builds up along a trip, but not at a constant rate.** A straight line
gives 4.55 ± 0.02 s of extra delay per minute of travel, but χ²/ndf =
5351/10 rejects it; a cubic is much better (113/8) but still rejected. With 3
million readings the standard errors are tiny, so real differences between
routes and times of day dominate. The late upturn is partly a selection
effect: only long or already late trips are still running after 50 minutes.

![Delay along a trip](results/figures/delay_fit.png)

**Bunching.** On routes running at least every 30 min, 8% of readings have
less than half the planned gap to the vehicle ahead. The gap ratio has median
0.98, so most vehicles keep their spacing, but the distribution has heavy
tails. Bus 33 bunches most (17% of readings), then bus 43 and the frequent
express routes 1G and 3G (about 15%).

![Gap ratio](results/figures/headway_ratio.png) ·
[routes that bunch most](results/figures/most_bunched_routes.png)

**Speed.** Average speed including stops falls from 25.6 km/h at 04:00 to
16.1 km/h at 17:00 on weekdays. The slowest areas are in the city centre;
the slowest route is bus 201 (11.6 km/h), the fastest bus 8
(30.3 km/h).

![Speed map](results/figures/speed_map.png) ·
[speed by hour](results/figures/speed_by_hour.png) ·
[slowest routes](results/figures/slowest_routes.png) ·
[least punctual routes](results/figures/least_punctual_routes.png)

**Limitations.** One week in December only (winter, before the holidays);
Tuesday evening is missing; the meaning of the feed's fields (delay sign, gap
to the vehicle ahead) was checked against the timetable, not documented by
the publisher.
