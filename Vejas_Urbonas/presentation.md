---
marp: true
theme: default
paginate: true
html: true
style: |
  section {
    background-color: #0b0b0d;
    color: #ffffff;
    font-family: "STIXGeneral", "Times New Roman", Georgia, serif;
    font-size: 24px;
    line-height: 1.35;
    padding: 24px 36px;
  }
  h1, h2, h3 {
    color: #ffffff;
    font-weight: normal;
  }
  h1 {
    font-size: 46px;
    color: #6ecbf5;
    margin-bottom: 10px;
  }
  h2 {
    font-size: 36px;
    border-bottom: 1px solid #2a2d33;
    padding-bottom: 6px;
    margin-bottom: 14px;
    color: #6ecbf5;
  }
  strong {
    color: #f5a66e;
  }
  a {
    color: #6ecbf5;
    text-decoration: underline;
  }
  code {
    background: #16181d;
    color: #6ecbf5;
    padding: 2px 6px;
    border-radius: 4px;
    font-size: 20px;
  }
  li {
    margin-bottom: 10px;
  }
  .cols {
    display: grid;
    grid-template-columns: 0.62fr 1.68fr;
    gap: 22px;
    align-items: center;
    height: 78%;
  }
  .full-fig {
    display: flex;
    align-items: center;
    justify-content: center;
    height: 78%;
  }
  .full-fig img {
    width: auto;
    max-width: 100%;
    height: 530px;
    max-height: 530px;
    margin: 0 auto;
  }
  img {
    width: 100%;
    height: 530px;
    max-height: 530px;
    object-fit: contain;
    border: 1px solid #2a2d33;
    border-radius: 6px;
    background: #0b0b0d;
  }
  .app-card {
    background: #13161c;
    border: 1px solid #2a2d33;
    border-radius: 6px;
    padding: 24px 28px;
    margin-bottom: 20px;
  }
  .launch-link {
    display: inline-block;
    margin-top: 10px;
    font-size: 24px;
    font-weight: bold;
    color: #6ecbf5;
  }
---

# Global Aviation Incidents & Weather Risk (1990–2020)
### Data Pipeline, Spatial Mapping & Weather Exposure Analysis

- **Dataset:** 9,137 ASN incident records (1990–2020)
- **Spatial & Weather Layer:** Airport codes, Nominatim geocoding & NASA POWER daily weather
- **Built Deliverables:** Statistical charts, 3D WebGL globe  & US Flight Risk Lab 

<!--
Speaker notes:
Overview of what was built: 31 years of ASN incident records (9,137 events across 1990–2020), resolved to coordinates where available, enriched with daily weather exposure and US flight counts, visualized in dark-themed statistical plots, and deployed into interactive HTML explorers.
-->

---

## Data Collection & Geocoding Pipeline

- **Source Parsing:** Scraped 109 ASN HTML tables into one CSV (9,137 events)
- **Coordinate Resolution:**
  - Matched **5,557** events via airport code lookup ( 86,402 airports)
  - Resolved **2,692** additional locations via geocoding (3,057 cached queries)
  - **888** records remained unlocated (open water or ambiguous location strings)
- **Exposure & Risk Datasets:** Daily weather durations and 1990–2009 US domestic flight counts 

<!--
Speaker notes:
Walk through the completed pipeline: parsed ASN HTML tables into 9,137 records, matched 5,557 via airport codes and 2,692 via cached geocoding (leaving 888 without coordinates), and joined weather duration plus 1990–2009 US flight volume tables to measure exposure.
-->

---

## Annual Incident Trends (1990–2020)

<div class="cols">
<div>

- **Mean:** **294.74** incidents/year across 9,137 total events
- **Peak:** **342** incidents in **1997**
- **Low:** **238** incidents in **2017** (240 in 2020)

</div>
<div>

![Annual Aviation Incidents](figures/incidents_per_year.png)

</div>
</div>

<!--
Speaker notes:
Highlight what the annual trend shows: incident volume averages ~295 per year, peaking in 1997 and hitting a low in 2017.
-->

---

## Annual Fatality Trends (1990–2020)

<div class="cols">
<div>

- **Total:** **39,462** recorded fatalities across 1990–2020
- **Peak:** **4,132** fatalities in **2001**
- **Low:** **318** fatalities in **2017**

</div>
<div>

![Annual Aviation Fatalities](figures/fatalities_per_year.png)

</div>
</div>

<!--
Speaker notes:
Point out that fatalities are dominated by rare high-casualty spikes (such as 2001), while 2017 is low on both incidents and fatalities.
-->

---

## Weather Exposure vs. Incident Share

<div class="full-fig">

![Weather Exposure vs. Incident Share](figures/weather_time_vs_incident_share.png)

</div>

<!--
Speaker notes:
Categories: clear_mild, storm_rain, snow_icing, and high_wind. Compares each condition's share of total weather days against its share of recorded incidents, normalizing for how often benign versus adverse weather actually occurs.
-->

---

## Incident Rate per 1,000 Weather-Days

<div class="full-fig">

![Aviation Incident Rate and Relative Lift](figures/weather_rate_per_1000_days.png)

</div>

<!--
Speaker notes:
Divides incident count by valid days in each weather category and scales to 1,000 weather-days, quantifying per-day incident frequency relative to baseline exposure.
-->

---

## Interactive Tools Built

<div class="app-card">

### 3D WebGL Globe
Interactive globe explorer for 1990–2020 geocoded aviation incidents and weather attributes.  
<a class="launch-link" href="http://localhost:8000/Vejas_Urbonas/figures/globe_v4.html" target="_blank" rel="noopener noreferrer">Open 3D Globe</a>

</div>

<div class="app-card">

### US Flight Risk & Trajectory Lab
Interactive US flight risk & trajectory calculator combining 1990–2009 US domestic flight volumes, airport proximity, routes, operators, and weather lifts.  
<a class="launch-link" href="http://localhost:8000/Vejas_Urbonas/data/risk_app_output/flight_risk_explorer.html" target="_blank" rel="noopener noreferrer">Open Flight Risk Calculator</a>

</div>

<!--
Speaker notes:
Keep the local server running in 2026_FF_Student_Projects and launch the interactive tools.
-->