# Leader fates in Archigos

Semester project for "Best Research and Data Analysis Practices from CERN" (Autumn 2026).

## Question

Differences in irregular entries and exits of leadership posts across continents by decade

## Data

- **Dataset:** Archigos 4.1, a database of political leaders (1875–2015)
- **Source:** http://ksgleditsch.com/data/1March_Archigos_4.1.txt (page: ksgleditsch.com/archigos.html)
- **Downloaded:** 11 November 2026
- **File:** `data/raw/Archigos_4.1.txt`, 672,850 bytes
- **MD5:** 9cb7d50e8dc52f8d0740c04bda8f370c
- **Format:** tab-separated text, one row per leader term
- **Licence:** no licence statement found; check the Archigos page before redistributing
- **Citation:** Goemans, H. E., Gleditsch, K. S., & Chiozza, G. (2009). Introducing Archigos: A Dataset of Political Leaders. *Journal of Peace Research*, 46(2), 269–283.

## Folders

- `data/raw/`: the original download, never edited
- `data/processed/`: tables written by scripts
- `scripts/`: one script per step
- `results/`: figures and numbers written by scripts

## Pre-registration (decisions made before the analysis)

**decades.** the 1870s and 2010s will be discarded from decade calculations as they are not full decades

**Continents.** Archigos has no continent column, so I derive one from the
country code (`ccode`) using the number blocks of the dataset: North America
(0-99), South America (100-199), Europe (200-399), Africa (400-629),
Middle East (630-699), Asia (700-899), Oceania (900+).

**Rule.** Continents follow geography, not politics or culture, in line with the UN's standard regional scheme. A few countries fall in a block that contradicts this, so they are assigned by hand:

| ccode | Country | Block says | Assigned |
|---|---|---|---|
| 651 | Egypt | Middle East | Africa |
| 640 | Turkey | Middle East | Asia |
| 352 | Cyprus | Europe | Asia |
| 371, 372, 373 | Armenia, Georgia, Azerbaijan | Europe | Asia |

**Borderline case kept as is.** Russia (365) spans two continents. It stays in Europe, which is also where the UN scheme places it

**Sensitivity analysis:**
I will repeat the analysis with Russia in Asia and the Middle East outside of Asia and report both results.

**Definitions.**
- Irregular entry: `entry` is "Irregular" or "Foreign Imposition".
- Irregular exit: `exit` is "Irregular" or "Foreign".
- Excluded from exit shares: "Still in Office" and "Unknown" (the leader's
  exit is not known). Excluded from entry shares: "Unknown".
- "Natural Death" and "Retired Due to Ill Health" stay in the denominator as
  not irregular. The data is taken at face value.

## How to rebuild

info on this later