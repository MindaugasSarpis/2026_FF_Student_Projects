# Getting to a 9:00 lecture at VU Saulėtekis by public transport

*Eimantas Šiaulys, VU Faculty of Physics, December 2026. Every number is printed by the scripts; the file is named in brackets.*

## Question

How long does it take to reach the Faculty of Physics (Saulėtekio al. 9, III rūmai) by bus and trolleybus for a 9:00 lecture, from anywhere in Vilnius and from the VU dormitories? When must you leave, and does it depend on the weekday?

## Data and method

The official Vilnius timetable in GTFS format (stops.lt, downloaded 6 Dec 2026) for Monday 7 to Friday 11 December 2026: 1,543 stops and about 11,900 trips (single bus runs) per weekday (`week.json`). A Connection Scan Algorithm (Dibbelt et al., 2013), written for this project, finds the fastest journey including changes (at least 1 min) and short walks (≤ 800 m to and from stops, ≤ 400 m between stops, 4.5 km/h × 1.3 detour). Run backwards from the faculty with a 9:00 deadline, it gives the *minutes to allow* from every stop (map; no waiting at the first stop). Run forwards from each dorm for every departure minute from 06:30 to 09:00, it gives *door-to-door* times, including waiting at the first stop but no spare minutes at the end (so the two measures differ a little: from Baltupiai you must leave by 08:18, 42 min before 9:00, and arrive with about 4 min to spare, while door-to-door over the morning is typically 44 min). Tests check the two directions against each other on 150 real stops, and check every reported ride against the original timetable files.

## Results

**City (Figure 1).** Over the 1,303 stops in the city, the median is **51 min** to allow (middle 68% of stops: 34–73 min); **12%** of stops are within 30 min and **68%** within an hour (`numbers_map.txt`). Antakalnis is 18 min away, Centras 35, Fabijoniškės 48, Lazdynai 54 and Naujoji Vilnia 70 (`neighbourhoods.csv`, best platform of each stop).

**Weekdays (Figure 2).** The 9:00 commute is **identical Monday to Friday**. The timetables differ (Friday: 208 trips added and 44 removed compared with Monday), but every difference starts at 10:00 or later (`numbers_weekdays.txt`, printed by `04_fig_weekdays.py`).

**Dormitories (Figures 3, 4)** (`numbers_dorms.txt`). Leave-by: latest departure for a 9:00 lecture (range if the dorm pin is 50 m off; positions are the buildings on Google Maps). Door-to-door: median over departure minutes from 07:00 to the leave-by time (middle 68% of those minutes):

| Dorm | Leave by | Door-to-door | Recommended |
|---|---|---|---|
| Saulėtekio al. 4 | 08:52 (08:51–08:53) | 8 min | walk |
| Saulėtekio al. 33–39 | 08:45 (08:44–08:46) | 14 min | walk |
| Olandų g. 51 | 08:19 (08:18–08:20) | 35 min (32–40) | bus 27 + trolleybus 2 |
| M. K. Čiurlionio g. 1 | 08:14 (08:13–08:14) | 41 min (39–43) | trolleybus 4 + trolleybus 2 |
| Didlaukio g. 59 (Baltupiai) | 08:18 (08:17–08:19) | 44 min (40–48) | bus 50 + bus 5G |

Distance is a poor guide: Olandų g. and Baltupiai (both 4.5 km) are about as slow as Čiurlionio g. (6.0 km). Their first buses leave only every 26–35 min (bus 27) and 14–28 min (bus 50) between 07:00 and 09:00, against every 6–13 min for trolleybus 4 (`itineraries_monday.txt`). Leaving one minute too late can cost up to 13 min from Olandų g. (`numbers_missed_bus.txt`). From Olandų g. and Čiurlionio g. the next trolleybus 2 would get you to the faculty door at 09:00:04, four seconds late, so their leave-by times are set by a few seconds of walking.

**Robustness (Figure 5).** Change time (0–3 min) moves leave-by times by at most 0.2 min. Walking at 4.0 km/h moves them by up to 1.8 min, but walking at 5.0 km/h, or a faculty entrance 50 m further east, lets Olandų g. leave 10 min later (10.4 and 10.0), because the 08:56 trolleybus 2 is then just in time. Allowing only 500 m to a stop makes Baltupiai leave 5.7 min earlier (`sensitivity.csv`).

## Limitations

These are **scheduled** times; morning delays are not included, so leave-by times are the latest possible, not safe ones. Dorm and faculty positions are the buildings on Google Maps, ±50 m (effect quantified above). Walking uses straight lines × 1.3. Only one ordinary December week is analysed.

## Reproducing

`pip install -r requirements.txt`, then `python rebuild.py` (or `bash rebuild.sh`). This rebuilds all tables, numbers and figures from `data/raw/` in about a minute and runs the 14 tests.
