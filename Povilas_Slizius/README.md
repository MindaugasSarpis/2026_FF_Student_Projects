# Does my training show up in my body?

Hard swim sessions, morning practices, HRV and heart rate during sleep, from one year of my own Oura Ring data (29 November 2025 to 5 December 2026).

- **One-page report:** [`results/report.md`](results/report.md)
- **Video (25 s):** [`project_video.mp4`](project_video.mp4)
- **Figures:** [`results/figures/`](results/figures/)

## Questions

1. After a hard training day, is that night's HRV lower and resting heart rate (RHR, Oura's lowest heart rate of the night) higher than my own baseline? Does the average heart rate through the night agree, and does the lowest point come at a different time of the night?
2. How do morning practices change my sleep the night before (wake time, sleep length) and the night after?
3. Do HRV and RHR follow day length over the year?
4. Can tonight's HRV and RHR be predicted in the evening from what is already known?
5. Do daytime naps disturb the next night (time to fall asleep, bed time, sleep length, HRV, RHR)?
6. Can illness be seen in the data (skin temperature, breathing rate, heart rate)?

## Data

- **Oura Ring** (`data/raw/oura/`, as downloaded, never edited). Used: `sleep.json` (each night's average HRV, lowest and average heart rate, the heart rate every 5 minutes through the night, breathing rate, skin temperature, bed and wake time, sleep length, time to fall asleep, and daytime naps), `workout.json` (swims Oura detected, with start times), `rest_mode_period.json` (days I was ill or resting, left out). Downloaded with `scripts/oura_script.py`, which fetches only these three data types (set in `config.json`); `manifest.json` lists row counts and checksums.
- **Meets** (`data/raw/meets.csv`): the 13 meets I swam since November 2025 (dates from my Swimcloud profile). Meet days are their own day type, not hard/double/rest.
- **Day length** in Vilnius, calculated for every date from the sun's position (`scripts/daylight.py`, no download; checked against published values: 7 h 13 min on 21 December, 17 h 18 min on 21 June).
- **Training schedule** (`config.json`): Tue/Thu/Sat **hard** (hardest sets; Tue/Thu evening, Sat morning), Mon/Wed/Fri **double** (06:00 and 17:00, easier), Sun **rest** (`usual_week`). Which days have a morning practice is set in `morning_practice`: every double day at 06:00, and the hard Saturday at 08-09. No training 13 July to 16 August 2026 (holiday): the control period (`no_training`). Days that differ from the usual week can be listed in `data/raw/training_exceptions.csv` (`date,day_type,note`).

## How to run

The raw data is included in `data/raw/`, so nothing needs downloading. Needs **Python 3.12 or 3.13** (the pinned package versions have no builds for 3.14 yet).

```bash
git clone https://github.com/slizius/2026_FF_Student_Projects.git
cd 2026_FF_Student_Projects/Povilas_Slizius
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
bash scripts/rebuild.sh
python3 -m unittest discover tests
```

What each line does:

1. `git clone` and `cd`: download the repository and go into this project's folder.
2. `python3 -m venv .venv` and `source .venv/bin/activate`: a clean Python environment (optional, but it shows that nothing outside `requirements.txt` is needed).
3. `pip install -r requirements.txt`: installs pandas, numpy and matplotlib in the exact versions used.
4. `bash scripts/rebuild.sh`: rebuilds `data/processed/` and everything in `results/`. It ends with `Report written to results/report.md`.
5. `python3 -m unittest discover tests`: optional, 13 checks, about 20 s. It ends with `OK`.

With conda instead: `conda env create -f environment.yml && conda activate training-recovery`.

To check reproducibility: delete `data/processed/` and `results/`, run `bash scripts/rebuild.sh` again, and the same numbers and figures come back.

`rebuild.sh` runs six scripts in order and rewrites `data/processed/` and `results/`, which can be deleted at any time:

| Script | Reads | Writes |
|---|---|---|
| `clean.py` | `data/raw/oura/` + `config.json` | `data/processed/nights.csv`, `days.csv`, `naps.csv`, `night_hr_profiles.csv` |
| `analyse.py` | `data/processed/` | `results/summary.json`, `results/numbers.md`, `results/tables/` |
| `model.py` | `data/processed/days.csv` | `results/model_summary.json`, `results/numbers_model.md`, `results/tables/` |
| `naps.py` | `data/processed/days.csv` | `results/naps_summary.json`, `results/numbers_naps.md`, `results/tables/` |
| `plots.py` | `data/processed/`, `results/` | `results/figures/fig01`–`fig23`, numbered in the order of the story (list below) |
| `report.py` | `results/` | `results/report.md`, the one-page report |

## Results

All numbers below come from `results/numbers*.md`; the [one-page report](results/report.md) has the same findings with confidence intervals.

1. **Training lowers HRV, the rest day restores it.** After a training day HRV is about 5 ms lower and the lowest heart rate about 2 bpm higher than after Sunday rest; the average heart rate agrees. The holiday control shows it is training, not the weekday. Hard and double days do not differ. ([fig03](results/figures/fig03_weekend_slopes.png), [fig02](results/figures/fig02_every_night.png))
2. **A 06:00 practice costs about 1 h 20 min of sleep** the night before: I wake about 3 h earlier but go to bed only about 1 h 15 min earlier. ([fig05](results/figures/fig05_sleep_diary.png))
3. **Illness shows in skin temperature, heart rate and breathing, hardly in HRV.** Three illnesses; the lowest heart rate was about 7 bpm higher and breathing about 0.9 per minute faster. ([fig09](results/figures/fig09_illness_episodes.png), [fig11](results/figures/fig11_illness_fingerprint.png))
4. **The shape of the night:** after training days the heart rate bottoms out around the middle of the night, after rest days later; when ill the whole night runs higher. ([fig13](results/figures/fig13_night_shape.png))
5. **Daylight does not explain the seasons.** HRV is lower in long-day months, but spring and autumn differ at the same day length. ([fig15](results/figures/fig15_daylight_loop.png))
6. **Explaining is not predicting.** Training clearly lowers HRV on average (a hard day about −6 ms), but single nights cannot be predicted better than my baseline. ([fig17](results/figures/fig17_predicted_vs_actual.png), [fig18](results/figures/fig18_what_moves_hrv.png))
7. **Naps do not clearly disturb the night** (falling asleep about 2 min slower, not significant). ([fig21](results/figures/fig21_nap_latency.png))

## Figures

| # | File | Shows |
|---|---|---|
| 1 | `fig01_calendar` | HRV the night after every day of the year |
| 2 | `fig02_every_night` | every night by day type: HRV, lowest and average heart rate |
| 3 | `fig03_weekend_slopes` | every training weekend: HRV jumps after the rest day |
| 4 | `fig04_weekday_month` | HRV by weekday and month |
| 5 | `fig05_sleep_diary` | a typical night before each kind of morning |
| 6 | `fig06_week_dumbbell` | bedtime, wake-up and sleep before each weekday |
| 7 | `fig07_sleep_calendar` | hours of sleep every night |
| 8 | `fig08_weekly_sleep` | hours of sleep per week |
| 9 | `fig09_illness_episodes` | the three illnesses: temperature, breathing, heart rate, HRV |
| 10 | `fig10_temp_vs_heart_rate` | warm nights come with a higher heart rate |
| 11 | `fig11_illness_fingerprint` | which signal reacts most when ill |
| 12 | `fig12_breathing_year` | breathing rate every night |
| 13 | `fig13_night_shape` | the heart-rate curve through the night |
| 14 | `fig14_lowest_vs_average` | lowest and average heart rate agree |
| 15 | `fig15_daylight_loop` | same daylight, different HRV in spring and autumn |
| 16 | `fig16_monthly_daylight` | monthly HRV coloured by day length |
| 17 | `fig17_predicted_vs_actual` | the model cannot predict single nights |
| 18 | `fig18_what_moves_hrv` | but training clearly lowers HRV on average |
| 19 | `fig19_hrv_vs_sleep` | longer sleep does not mean higher HRV |
| 20 | `fig20_sleep_stages` | sleep stages after training, rest and illness |
| 21 | `fig21_nap_latency` | falling asleep with and without a nap |
| 22 | `fig22_nap_clock` | when I nap |
| 23 | `fig23_nap_length` | nap length does not change falling asleep |

## Method

- **One night per morning.** Each night is dated by the morning I woke up (from the sleep's end time), so "the night after Tuesday" is the sleep that ends on Wednesday morning. Oura's main sleep (`long_sleep`) is used; naps are handled separately (see Naps).
- **Personal baseline.** HRV differs a lot between people and drifts over the year, so every night is compared with the median of my previous 28 healthy nights (the night itself and ill nights excluded).
- **Illness detection.** Oura measures skin temperature as degrees above my own normal. A night is *probably ill* when it is at least +0.5 °C warmer on 2 or more nights in a row, or +1.0 °C on a single night (one mildly warm night is more often a warm room or a late meal). Days next to an ill night are left out of the comparisons, and the main results are repeated with them kept in as a check. Thresholds are in `config.json`.
- **Day labels** come from the usual week. A swim detected by Oura marks a day as confirmed; the `confirmed_only` tables repeat the analysis on those days only.
- **Morning practices** count only when Oura saw the morning swim. On planned 06:00 days with no swim seen I usually woke around 08:00, so I probably skipped those; counting them would hide most of the effect. The table `night_before_morning_practice_as_planned.csv` shows the result if every planned morning is counted.
- **Heart rate during sleep.** The lowest heart rate of the night is the main measure (Oura calls it resting heart rate); the average through the night is a check. **When the lowest point came** is taken from the heart rate Oura stores every 5 minutes, smoothed over 15 minutes, as a fraction of the night (0 = falling asleep, 1 = waking up).
- **Breathing rate** (breaths per minute during sleep) is compared between ill and healthy nights. The **illness fingerprint** puts every signal on one scale: how far it moves on ill nights, in standard deviations of healthy nights.
- **Shape of the night.** Each night's 5-minute heart rate is stretched to the same length (falling asleep to waking) and taken relative to that night's lowest value, so nights can be averaged.
- **Sleep stages** (deep, REM, light, awake) come from Oura's own sleep staging.
- **Control.** In the holiday the same weekdays had no training. If Tue/Thu/Sat nights also look different there, it is a weekday effect (weekend, timetable), not training. The "weekday effect removed" number subtracts it (difference in differences).
- **Daylight.** Weekly means of HRV and RHR are fitted with a straight line against day length. Day length is the same in spring and autumn, so a second fit adds "days getting longer": if daylight alone drove HRV, spring and autumn weeks with the same day length would match.
- **Prediction model.** A linear model predicts tonight's HRV (and RHR) from what is known in the evening: my baseline, last night's value, sleep length and skin temperature, today's day length and today's day type. It is fitted on nights before 1 September 2026 and tested on the nights after, against two simple guesses (my baseline; last night's value).
- **Naps.** A nap is any sleep that is not the main night, at least 10 minutes long, after I woke up that morning and ending at least 1 hour before that evening's bedtime (dozing off just before bed belongs to the night). Naps are more common on double days, so nap effects are also given adjusted for day type (a straight-line fit with the nap and the day type together).
- **Uncertainty.** Every mean has a 95% bootstrap confidence interval (5000 resamples, fixed seed, so every run gives the same numbers).

## Limitations

- The day type is the planned one: some days differed from the usual week, and Oura saw a swim on only about half of the planned training days (exact count in `results/report.md`).
- The schedule repeats every week, so the 2nd and 3rd night after a hard day are also the nights after the next days' practices.
- The holiday was travel: different beds, time zones and habits also change sleep, so it is an imperfect control, and it has only five weeks (minus a 3-day meet in the middle).
- Oura's HRV and heart rate are estimates from a ring, not a medical ECG.

## Tests

```bash
python3 -m unittest discover tests
```

`test_pipeline.py` writes fake Oura files with known built-in effects (hard day: HRV −8 ms, RHR +2 bpm; waking about 2 h earlier before 06:00 practice; a Saturday-only weekday effect; a 4-night fever with faster breathing and the lowest heart rate late in the night; naps that make falling asleep 10 min slower, and dozing before bed that must not count as a nap) and checks that the analysis finds them. It also runs the full pipeline, report included, and checks that every figure listed in `plots.py` is drawn. A second run uses a different week with no holiday and no meets, as for someone else's data, and checks that every script still runs and the report says there is no control. `test_oura_script.py` runs the downloader against a fake Oura server. Neither needs real data or a network.

## Folder layout

```text
Povilas_Slizius/
├── README.md                  project description, how to run, results
├── config.json                all settings: dates, training week, thresholds, seed
├── requirements.txt           packages for pip (pandas, numpy, matplotlib)
├── environment.yml            the same for conda
├── .gitignore                 what git never uploads (.env, data/processed/, …)
├── .env.example               blank template for the Oura app keys
├── project_video.mp4          the 25-second video
│
├── data/
│   ├── raw/                   input data, never edited
│   │   ├── meets.csv              13 competitions
│   │   └── oura/
│   │       ├── sleep.json         every night + naps (HRV, heart rate, sleep…)
│   │       ├── workout.json       swims Oura detected
│   │       ├── rest_mode_period.json   ill / rest days
│   │       └── manifest.json      row counts + checksums of the download
│   │
│   └── processed/             made by clean.py (not on GitHub)
│       ├── nights.csv             one row per night
│       ├── days.csv               one row per day, night before + after
│       ├── naps.csv               one row per nap
│       └── night_hr_profiles.csv  heart-rate curve of each night
│
├── scripts/
│   ├── rebuild.sh             runs steps 1–6 with one command
│   ├── clean.py           1   raw → processed tables
│   ├── analyse.py         2   training, morning practice, illness
│   ├── model.py           3   daylight + prediction model
│   ├── naps.py            4   do naps disturb the night?
│   ├── plots.py           5   draws the 23 figures
│   ├── report.py          6   writes the one-page report
│   ├── daylight.py            helper: day length in Vilnius
│   ├── week.py                helper: the training week from config.json
│   └── oura_script.py         downloads the Oura data (separate step)
│
├── results/
│   ├── report.md              one-page report
│   ├── numbers.md             all numbers from analyse.py
│   ├── numbers_model.md       all numbers from model.py
│   ├── numbers_naps.md        all numbers from naps.py
│   ├── summary.json           ┐
│   ├── model_summary.json     ├ the same numbers, machine-readable
│   ├── naps_summary.json      ┘
│   ├── tables/                19 CSV tables
│   └── figures/               23 figures, fig01 … fig23
│
└── tests/
    ├── make_fake_data.py      fake Oura data with known effects
    ├── test_pipeline.py       11 checks: does the analysis find them?
    └── test_oura_script.py    2 checks: downloader vs a fake Oura server
```

## Running it on someone else's Oura data

Work in a copy of the folder, because a run overwrites `data/raw/oura/` and `results/`.

1. Get Oura access for that person (see the next section) and put their Client ID and Secret into `.env`.
2. In `config.json`, set their dates (`oura.start_date`, `end_date`), their week (`training.usual_week`: `hard`, `double` or `rest` for each day), their morning practices (`morning_practice`), a period without training if there was one (`no_training`, or `[]`), their sport as Oura names it (`swim_activity`, e.g. `running`), their city's `latitude`, and `model.test_from` (about two thirds into their date range).
3. Replace `data/raw/meets.csv` with their competitions, or keep only the header line.
4. `python3 scripts/oura_script.py --login` downloads their data. `--login` makes them log in, instead of reusing the saved login in `.secrets/`.
5. `bash scripts/rebuild.sh`.

Without a period free of training the analysis still runs, but there is no control for weekday effects, and the report says so. It needs at least a few months of data: the baseline needs 14 earlier nights, and the model needs nights on both sides of `test_from`. Some figure titles and the report's wording (swimming, the Saturday-Sunday-Monday weekend in `fig03`) are written for my week.

## Getting the Oura data again (optional)

Needs an active Oura Membership and an Oura API application (<https://developer.ouraring.com/applications>, redirect URI `http://localhost:8765/callback`). Copy `.env.example` to `.env`, fill in the Client ID and Secret, then run `python3 scripts/oura_script.py`. The first run opens a browser to log in. `.env` and `.secrets/` are never committed.
