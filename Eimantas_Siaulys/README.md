# How long does it take to get to VU Saulėtekis by public transport?

Semester project for *Best Research and Data Analysis Practices from CERN* (autumn 2026), Eimantas Šiaulys, VU Faculty of Physics.

![Map](results/figures/fig1_map_travel_time.png)

**Video:** [1-minute screen recording of the project](https://drive.google.com/file/d/1vA1ijktMc2F_dAtg1OO4dfJ0aqe-VwmC/view): the code, a full rebuild with the tests, and the results (Google Drive).

## Question

1. From anywhere in Vilnius, how many minutes does it take by bus and trolleybus to reach the VU Faculty of Physics (Saulėtekio al. 9, III rūmai) for a 9:00 lecture?
2. For students living in the VU dormitories: how does the door-to-door time depend on the minute they leave, what is the latest time to leave for a 9:00 lecture, and is it different on each weekday?

## Data

| File | What it is | Source |
|---|---|---|
| `data/raw/gtfs_vilnius_live.zip` | Vilnius public transport timetable in GTFS format, valid 23 Mar 2026 – 1 Dec 2027 | <https://www.stops.lt/vilnius/vilnius/gtfs.zip>, downloaded 6 Dec 2026. The browser unpacked it, so the same unchanged `.txt` files were zipped again; the checksum in `gtfs_vilnius_live.SOURCE.txt` is of this zip |
| `config/config.yaml` | faculty and dormitory positions, all assumptions | dorm addresses from bustas.vu.lt; faculty address from ff.vu.lt |

GTFS is the standard timetable format that Google Maps also uses. It is a set of tables: `stops.txt` (1,543 stops with coordinates), `trips.txt` (every **trip**, i.e. one run of one bus from end to end), `stop_times.txt` (when each trip is at each stop), `calendar.txt` (on which days each trip runs).

No personal data is used. The dorm and faculty coordinates are the public buildings, read off Google Maps (see *Limitations*).

## How to run

From the `Eimantas_Siaulys/` folder:

```bash
pip install -r requirements.txt
python rebuild.py
```

`rebuild.py` runs every script in `scripts/` in order, then the 14 tests, and prints how long it took (about 1 minute). It first writes the prepared tables to `data/processed/`, which is not in the repository (about 13 MB, see `.gitignore`), and then all numbers and figures to `results/`. To check that everything really is rebuilt from `data/raw/`, delete `results/` first.

- **Other ways to run it:** `bash rebuild.sh` does the same. With conda: `conda env create -f environment.yml`, then `conda activate vilnius-commute`.
- **Any editor works:** run the command in a terminal, or open `rebuild.py` in Thonny, VS Code, Spyder or similar and press Run (F5 in Thonny).
- **Python version:** `requirements.txt` pins the exact package versions the results were made with, which need **Python 3.13**. On Windows: `py -3.13 -m pip install -r requirements.txt`, then `py -3.13 rebuild.py`. The project was also checked on **Python 3.10**, with `pip install numpy pandas matplotlib pyyaml pytest` (in Thonny: Tools → Manage packages), and gives exactly the same numbers.

To analyse a newer timetable: delete `data/raw/gtfs_vilnius_live.zip` (script 00 downloads a fresh one) and change `analysis_week` in `config/config.yaml`.

## How it works (in plain words)

**The idea.** A timetable is just a long list of **connections**. A connection is one vehicle going from one stop to the next one: *trolleybus 2 leaves stop A at 08:30:00 and arrives at stop B at 08:31:30*. If you sort all ~228,000 connections of one day by time and go through them once, you can work out the fastest way between any two places, including changes. This is the **Connection Scan Algorithm** (Dibbelt et al., 2013), and it is the core of the project (`src/commute/csa.py`).

**Forward search** ("I leave at 08:10, when am I there?"): mark the stops you can walk to from home. Go through the connections in time order. A connection is usable if you are already on that bus, or you are at its stop before it leaves. Each usable connection updates the earliest time you can be at the next stop. Stop when the next bus leaves after your best arrival so far.

**Reverse search** ("I must be there at 9:00, when do I leave?"): the same, backwards. Start at the faculty with the deadline 9:00, go through connections from the latest to the earliest, and work out for every stop the *latest* time you can be there and still make it. One reverse search gives the answer for all 1,543 stops at once, which is how the map is made.

**Walking.** Up to 800 m from home to a stop and from the last stop to the faculty, up to 400 m between stops when changing. One such short walk between nearby stops is also allowed right at the start or end (e.g. crossing the street to the platform in the right direction); without it, a stop's time would depend on which side of the street you stand. Tested: forbidding it leaves every dorm result unchanged and moves the map's area shares by at most 1 percentage point. Walking time = straight-line distance × 1.3 (streets are not straight) at 4.5 km/h. Changing vehicles needs at least 1 minute.

**What each script does:**

| Script | In plain words | Writes |
|---|---|---|
| `00_download_gtfs.py` | downloads the timetable if it is not there yet | `data/raw/` |
| `01_prepare_week.py` | takes the week 7–11 Dec 2026 (set in the config), finds which trips run on each day, cuts every trip into stop-to-stop connections | `data/processed/connections_*.csv.gz`, `stops.csv`, `routes.csv`, `week.json` |
| `02_travel_time_to_campus.py` | reverse search from the faculty for each weekday: minutes from every stop; neighbourhood table | `data/processed/stop_minutes.csv`, `results/numbers_map.txt`, `results/neighbourhoods.csv` |
| `03_fig_map.py` | gives every 100 m square of the city the quickest "walk to a stop + ride" time and colours it | Figure 1, `results/numbers_map_area.txt` |
| `04_fig_weekdays.py` | compares the five weekday timetables trip by trip | Figure 2, `results/weekday_summary.csv`, `results/numbers_weekdays.txt` |
| `05_dorm_commute.py` | forward search from each dorm for every minute 06:30–09:00; leave-by time; what if the dorm pin is 50 m off | `data/processed/dorm_commute.csv`, `results/leave_by.csv`, `results/numbers_dorms.txt` |
| `06_journeys.py` | the actual journey from each dorm at its leave-by time, step by step, and how often its first bus comes | `results/itineraries_monday.txt`, `results/itineraries_monday_rides.csv` |
| `07_fig_dorm_commute.py` | plots door-to-door time against departure minute | Figure 3, `results/numbers_missed_bus.txt` |
| `08_fig_leave_by.py` | plots leave-by times and typical trip time with its spread | Figure 4 |
| `09_sensitivity.py` | re-runs the analysis with one assumption changed at a time | Figure 5, `results/sensitivity.csv` |

Shared code lives in `src/commute/` (`gtfs.py` reads the timetable, `csa.py` is the algorithm, `geo.py` distances and walking, `data.py` loads the prepared tables and has the leave-by rule, `config.py` reads the config, `style.py` the common figure style).

**How do I know it is right?** (`tests/`, run automatically by `rebuild.py`)

- On a tiny hand-made network with known answers: changes, missed buses, walking being faster, minimum change time.
- On the real network: for 150 random stops, leaving at the computed latest time arrives by 9:00, and leaving **one second** later does not. The forward and reverse searches are written separately, so this checks one against the other.
- For every dorm and weekday: leaving at the reported leave-by minute arrives by 9:00:00 (to the second), and for the bus dorms leaving one minute later is too late.
- Every bus and trolleybus ride in the printed journeys is looked up again in the **original** timetable files: the run operates on that Monday and is at those stops at exactly those times.
- Basic sanity: every stop can reach the campus, travel times are between 0 and 4 hours.

The printed journeys (`results/itineraries_monday.txt`) can also be checked by hand on stops.lt, e.g. trolleybus 4 leaving M. K. Čiurlionio st. at 08:17.

## Results

**Main numbers** (9:00 lecture, week of 7 Dec 2026):

- **City:** the median stop in Vilnius needs **51 min** to reach the faculty. Only **12%** of stops are within 30 min, and **68%** are within an hour.
- **Weekdays:** the 9:00 commute is **identical Monday to Friday**. The timetables differ only after 10:00.
- **Dorms:** leave by **08:52** (Saulėtekio al. 4, walk), **08:45** (Saulėtekio al. 33–39, walk), **08:19** (Olandų g. 51), **08:18** (Baltupiai) and **08:14** (Čiurlionio g. 1). Each time is ±1 min, for where exactly the dorm entrance is.
- **Knife edge:** from Olandų g. and Čiurlionio g., leaving one minute later gets you to the door at **09:00:04**.
- **Robustness:** changing one assumption moves the city median by at most 3.2 min. A dorm's leave-by time moves by at most 10.4 min, and that only happens because of the knife edge.

| | |
|---|---|
| ![Figure 2](results/figures/fig2_weekdays.png) | ![Figure 3](results/figures/fig3_dorm_commute_by_departure.png) |
| ![Figure 4](results/figures/fig4_leave_by.png) | ![Figure 5](results/figures/fig5_sensitivity.png) |

Figure 1 (the map) is at the top of this page. The details follow.

Every number here is printed by a script (file in brackets). "Minutes to allow" (map) = 9:00 minus the latest time you can be at a stop and still make it, so it includes walking, riding, changing and any spare minutes at the end, but no waiting at the first stop. "Door-to-door" (dorms) starts at the dorm door at a given minute, so it also includes waiting for the bus, but no spare minutes at the end. Example, Baltupiai: the leave-by time 08:18 is 42 min before 9:00 and includes about 4 spare minutes (you arrive at 08:56, because the next connection would be too late), while the door-to-door time over the morning is typically 44 min (40–48), depending on how long you wait.

**1. City map ([Figure 1](results/figures/fig1_map_travel_time.png)).** Over the 1,303 stops in the city map area, the median is **51 min** to allow (middle 68% of stops: 34–73 min). **12%** of these stops are within 30 min and **68%** within an hour (`numbers_map.txt`; including the 240 suburban stops outside the map, the median is 56 min). By area, 8% of the mapped 304 km² is under 30 min (`numbers_map_area.txt`). From the stop the map label is placed at (`neighbourhoods.csv`, the best platform of that stop): Antakalnis (Šilo tiltas) 18 min, Žirmūnai 20, Centras 35, Šeškinė 35, Žvėrynas 46 (close, but needs a change: 2 vehicles), the train station 47, Fabijoniškės 48, Pilaitė 48, Lazdynai 54 and Naujoji Vilnia 70 (3 vehicles each).

**2. Weekdays ([Figure 2](results/figures/fig2_weekdays.png)).** The 9:00 commute is **identical Monday to Friday** at every stop. The timetables do differ (compared with Monday, Thursday has 22 trips added and 20 removed, Friday 208 added and 44 removed, 89% of the added Friday trips start at 22:00 or later, i.e. night buses), but **every difference starts at 10:00 or later** (`numbers_weekdays.txt`, `weekday_summary.csv`).

**3. Dormitories ([Figure 3](results/figures/fig3_dorm_commute_by_departure.png) and [Figure 4](results/figures/fig4_leave_by.png))** (`numbers_dorms.txt`, `itineraries_monday.txt`):

| Dorm | Distance | Leave by (9:00 lecture) | Door-to-door, typical (middle 68%) | Recommended |
|---|---|---|---|---|
| Saulėtekio al. 4 | 0.4 km | 08:52 (08:51–08:53) | 8 min on foot | walk |
| Saulėtekio al. 33–39 | 0.8 km | 08:45 (08:44–08:46) | 14 min on foot | walk |
| Olandų g. 51 | 4.5 km | 08:19 (08:18–08:20) | 35 min (32–40) | bus 27, then trolleybus 2 |
| M. K. Čiurlionio g. 1 | 6.0 km | 08:14 (08:13–08:14) | 41 min (39–43) | trolleybus 4, then trolleybus 2 |
| Didlaukio g. 59 (Baltupiai) | 4.5 km | 08:18 (08:17–08:19) | 44 min (40–48) | bus 50, then bus 5G |

- *Leave by* is the latest departure that still arrives by 9:00:00. The range in brackets is what you get if the dorm is really 50 m away from my pin in any direction (a dorm is a big building with several entrances). Dorm and faculty positions are the buildings on Google Maps.
- *Door-to-door* depends on when you leave, because of waiting. Typical = median over every departure minute from 07:00 until the leave-by time (later departures miss the lecture); the brackets give the middle 68% of those minutes (like ±1σ). This is a spread caused by the timetable, not a measurement error.
- For the two Saulėtekis dorms walking is recommended: the last bus that still makes 9:00 would let you leave at most 2 min later than walking, and walking has no waiting and no risk of a late bus (setting `prefer_walk_within_min` in the config).
- **Seconds matter for Olandų g. and Čiurlionio g.** Both journeys end on trolleybus 2 at the "Vilniaus universitetas" stop at 08:50. The next trolleybus 2 arrives there at 08:56, and walking to the faculty door takes 4.1 min, so leaving one minute after the leave-by time means arriving at **09:00:04**, 4 seconds late (`itineraries_monday.txt`). If 4 seconds late is fine for you, Figure 5 (walking at 5 km/h) shows you could leave about 10 min (Olandų g.) and 4 min (Čiurlionio g.) later.

[Figure 3](results/figures/fig3_dorm_commute_by_departure.png) shows the "saw-tooth": leave just after a bus and you wait for the next one. Leaving one minute later can make the trip up to 13 min longer from Olandų g., 8 min from Baltupiai and 7 min from Čiurlionio g. (`numbers_missed_bus.txt`).

Distance is a poor guide: Olandų g. and Baltupiai are both 4.5 km away, Čiurlionio g. 6.0 km, yet Čiurlionio g. needs about the same door-to-door time as Baltupiai. A likely reason, printed in `itineraries_monday.txt`: the first bus from Olandų g. (27) leaves only every 26–35 min between 07:00 and 09:00 and the one from Baltupiai (50) every 14–28 min, while trolleybus 4 from Čiurlionio g. leaves every 6–13 min.

**4. How much do my assumptions matter? ([Figure 5](results/figures/fig5_sensitivity.png))** (`sensitivity.csv`)

- A 0 or 3 min change time moves leave-by times by at most 0.2 min and the city median by 0.5 min.
- Walking at 4.0 km/h instead of 4.5 moves leave-by times by up to 1.8 min. Walking at **5.0 km/h** moves them by up to **10.4 min** (Olandų g.): the faster walk is enough to catch the 08:56 trolleybus 2 (see above). The city median moves by up to 3.2 min.
- Moving the faculty entrance **50 m east** has the same effect: Olandų g. can leave 10.0 min and Čiurlionio g. 4.0 min later. 50 m west changes almost nothing (at most 0.9 min).
- Allowing only 500 m to reach a stop makes Baltupiai leave 5.7 min earlier (its stop is a 9 min walk away). 1,000 m changes nothing.
- So the big jumps come from one trolleybus 2 that arrives 4 seconds too late, not from the assumptions themselves. A real answer would need real arrival times (see Limitations).

## Limitations

- **Scheduled, not real, times.** Morning traffic delays are not in the timetable, so leave-by times are the *latest possible*, not safe. Real-time data (GTFS-RT) would be needed to measure delays.
- **Positions.** Dorm and faculty coordinates are the buildings on Google Maps (7 Dec 2026), ±50 m for which entrance you use (effect quantified above). The faculty address comes from ff.vu.lt (Saulėtekio al. 9, III rūmai); the dorm addresses from bustas.vu.lt.
- **Straight-line walking** × 1.3, not real streets.
- **One ordinary week** (7–11 Dec 2026). Holidays and summer timetables are different.
- The map assumes no waiting at the first stop; Figure 3 shows what waiting adds.

## Folder layout

```
config/config.yaml   every setting and assumption, with comments
data/raw/            the timetable zip + its SOURCE file (never edited by the code)
data/processed/      generated tables (made by rebuild.py, not in git)
results/             figures and printed numbers (rebuilt)
scripts/             one script per step / figure, numbered in the order they run
src/commute/         shared code: timetable reading, Connection Scan Algorithm, walking, figure style
tests/               pytest: algorithm on a hand-made network, consistency and timetable checks on the real data
rebuild.py           one command to rebuild everything (rebuild.sh does the same in bash)
REPORT.md            one-page summary
SLIDES.md            outline for the presentation
SLIDES.pptx, .pdf    the presentation slides (PDF for viewing without PowerPoint)
```
