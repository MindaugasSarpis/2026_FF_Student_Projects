# Numerical and Experimental Investigation of Airbus A321 Fuel Efficiency

This project investigates the influence of airspeed, altitude, atmospheric conditions, and aerodynamic drag on the fuel efficiency of an Airbus A321-231 equipped with two IAE V2533-A5 engines.

The main objective is to determine the optimal airspeeds for **maximum endurance** (minimum hourly fuel consumption) and **maximum specific air range** (minimum fuel consumption per nautical mile).

The investigation combines simulated flight testing, atmospheric modeling, aerodynamic calculations, analytical optimization, numerical optimization using Brent's method, and uncertainty propagation.

**Author:** Ignas Tumas Derzanauskas  
**Institution:** Vilnius University, Faculty of Physics  
**Course:** CERN Methods of Data Analysis
---

### Experimental Conditions

| Parameter | Value |
|---|---|
| Aircraft | Airbus A321-231 |
| Engines | 2 × IAE V2533-A5 |
| Simulator | X-Plane 11 |
| Aircraft model | ToLiss A321 |
| Flight duration | 3 h 02 min |
| Flight distance | 1,023 NM |
| Initial fuel load | 18,500 kg |
| Zero-fuel weight | 47,780 kg |
| Investigated altitudes | 10,000, 20,000 and 30,000 ft |
| Investigated indicated airspeeds | 200–330 kt |
| Airspeed increment | 10 kt |
| Valid observations | 40 |
| Excluded overspeed observations | 2 |

The recorded quantities include:

- Flight altitude
- Indicated airspeed (IAS)
- True airspeed (TAS)
- Mach number
- Ground speed (GS)
- Aircraft mass
- Engine 1 fuel flow
- Engine 2 fuel flow

Aircraft configuration, fuel distribution, overhead panel configuration, flight instrumentation, and flight trajectory were documented using simulator screenshots.
The original flight trajectory and flight statistics are available through [Volanta](https://fly.volanta.app/flights/01a23704-047a-7030-ac73-2c5be1ed63c5/stats).
The original experimental data and Excel calculations are available in [Experimental_Data.xlsx]([Experimental_Data.xlsx](https://vult-my.sharepoint.com/:x:/r/personal/ignas_derzanauskas_ff_stud_vu_lt/Documents/Experimental_Data.xlsx?d=wa15647bd112b48dbabf9242bd7083a2f&csf=1&web=1&e=8o97vv)).
---

## 2. Set Up the Environment

The analysis requires Python and the following libraries:

- NumPy
- Pandas
- SciPy
- Matplotlib
- IPython
- JupyterLab

The code also works in ["Try_Jupyter"](https://jupyter.org/try#jupyterlab) available online without installing anything.

## 3. Run the Analysis
