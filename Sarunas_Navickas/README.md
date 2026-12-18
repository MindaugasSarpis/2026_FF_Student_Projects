# Flight delays in Europe, 2016–2026


## 1. Question and summary


How have flight delays in Europe changed since 2016, when and where do they occur most, what are they caused by, and how does the season affect all this, etc.?

The project uses the open data published by EUROCONTROL on the
[Aviation Intelligence Portal](https://ansperformance.eu/csv/) and produces:

- an **interactive map** of Europe (`results/delay_map.html`): choose an indicator, a period and a season, click a country to see its statistics, charts and its worst airports or air navigation providers;
- **static figures** (`results/figures/`): the monthly development of delays (en-route and arrival delays), delay per country broken down by cause (years are customizable), and the cause mix by year.

## 2. Data

All data come from EUROCONTROL's Aviation Intelligence Portal
(<https://ansperformance.eu/csv/>). Nothing is stored in this repository because the files are large:
the download script fetches them into `data/`.

| Folder in `data/` | Content | Years |
|---|---|---|
| `airport_traffic` | daily flights per airport | 2016– |
| `airport_arrival_atfm_delays` | arrival ATFM (Air traffic flow management) delay per airport and day (lists only days with delay), with causes | 2016– |
| `daily_en-route_delays` | daily en-route ATFM delay per air navigation provider (ANSP), with causes | 2016– |
| `atc_pre_departure_delays` | ATC-attributed pre-departure delay per airport | 2016– |
| `all_pre_departure_delays` | pre-departure delay, all causes (no cause breakdown) | 2020– |


`data/geo/` additionally holds the country borders used by the map: Natural Earth's *Ukraine point
of view* version (Crimea is part of Ukraine), downloaded automatically the first time the map is built.

The data are updated by EUROCONTROL, so results depend on the day the files were downloaded
(my download: 2026-12-13). The current year is always incomplete.

## 3. How to run

Requires Python 3.12 or newer (I used Python 3.14.10) and an internet connection (for downloading the data and for viewing the map).

```bash
git clone https://github.com/<your-username>/2026_FF_Student_Projects.git
cd 2026_FF_Student_Projects/Sarunas_Navickas

pip install -r requirements.txt

python src/data_download_script.py      # 1. download the data into data (folder)
python src/make_map.py           # 2. interactive map  -> results/delay_map.html
python src/make_plots.py         # 3. figures          -> results/figures/

python src/make_plots.py --highlight "SWE"    # To create exact figures seen in Results part of this README.
```

Open `results/delay_map.html` in a browser. The scripts can be re-run at any time; the download
script skips files that already exist (except the current year, which is refreshed).

### Choosing figures and periods (`make_plots.py`)

By default it builds figures 1, 3 and 4, with figure 3 being for 2016 - 2025 with no highlighted country.

| Option | Meaning | Example |
|---|---|---|
| `--figures` | which figures to build | `--figures 1,3,4` (default); add `2` for the heatmaps |
| `--years` | periods for figure 3; one image per entry; may be repeated | `--years 2024`, `--years 2022-2024`, `--years 2020,2021,2022`, `--years each`|
| `--months` | restrict figures 3 and 4 to some months | `--months 6-9` (summer) |
| `--top` | countries shown in figure 3 | `--top 10` |
| `--highlight` | country always shown (red) in figure 3; `""` for none | `--highlight ""` (default) |
| `--min-flights` | minimum flights for a country to be ranked in figure 3 | `--min-flights 50000` |
| `--free-scale` | give each image of figure 3 its own x-axis | |
| `--rolling` | figure 1: add a dashed 12-month average | |



## 4. Results

![Monthly ATFM delay per flight](results/figures/fig1_europe_timeline.png)

![Countries by cause](results/figures/fig3_countries_by_cause_2016-2025.png)

![Cause mix by year](results/figures/fig4_cause_mix_by_year.png)

- **[Overall trend]** total flights slightly increase with each year with the exception of COVID-19 pandemic, which reset this tendency. 
- **[Seasonality]** consistently there are more flights and more delays in summer than in winter. For example, in the summer of 2018, we see a peak of ~1.25 for en-route delay and ~0.9 min/flight for arrival delay, whereas winter of 2018 (January, February) has a peak of ~0.1 en-route delay and ~0.6 min/flight arrival delay.
- **[Countries]** larger central countries like France experience larger en-route delays than smaller countries, most likely because air traffic in these countries are the largest. For instance, France had 1.38 whereas Belgium 0.26 min/flight average en-route ATFM delay for 2016-2025.
 On the other hand, countries like the Netherlands experience larger arrival delays, presumably because of these countries having very popular (frequently visited) airports. For example, Netherlands had 2.7 whereas Sweden 0.16 min/flight average arrival airport ATFM delay for 2016-2025.
- **[Causes]** consistently for arrival delays, the main causes are weather and aerodrome capacity, whereas for en-route delays - they are weather and capacity/staffing.


## 5. Method notes

- **Averages are weighted.** Every "per flight" value is *total delay minutes ÷ total flights* over the
  selected airports, countries and months, never an average of averages.
- **Arrival ATFM delay per arrival.** ATFM delay is the waiting time imposed on the ground before
  departure because of a problem at the *destination*; it is credited to the destination airport and
  country. The delay file only lists airport-days *with* delay, so the number of arrivals comes from
  `airport_traffic`. By default only airports that appear in the delay files at least once
  ("monitored" airports) are counted in the denominator.
- **Arrival ATFM delay per delayed flight** divides the same minutes by the number of flights that
  received a delay, so it describes severity independent of traffic volume.
- **Pre-departure delay** is only available for airports covered by the data source (airline-reported
  CODA data), so it is not a complete picture of Europe. The all-cause series starts in 2020.
- **Duplicates and incomplete months.** If a day appears twice, the latest `ATFM_VERSION` is kept.
  Figures 1 and 4 leave out months that are not complete; years with fewer months than requested are
  marked with `*` in figure 4.

## 6. Limitations and known data issues

- **Cancelled flights are not covered.** Delay statistics describe flights that operated; the CSV
  files contain no cancellation data, so disruption days (strikes, storms) may be understated.
- **Source gap:** the en-route file for 2025 ends on 30 November 2025,
  so December 2025 is missing for en-route delay and 2025 is marked `*`.
- **Lithuania:** all-cause pre-departure data for Lithuanian airports ends in spring 2021; the all-cause indicator is therefore unavailable for Lithuania afterwards.
- **2026 is incomplete** (data up to the download date).


## 7. Troubleshooting

- A `[WARN] … file is probably truncated` message: delete the named file in `data/` and run the
  download script again. If the warning remains, the gap is in the source data.
- `FAIL` lines from the download script are usually network problems (internet issues); just run it again.
- The map needs internet access when it is opened (plotting library from `cdn.plot.ly`).

## 8. Data and software credits

- Delay and traffic data: EUROCONTROL, Aviation Intelligence Portal.
- Country borders: Natural Earth (public domain).
- Python, pandas, NumPy, Matplotlib, Requests; the map uses Plotly.js.
