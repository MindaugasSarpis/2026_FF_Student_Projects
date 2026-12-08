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
The original experimental data and Excel calculations are available in [Experimental_Data.xlsx](A321_Analysis.xlsx).

## 2. Set Up the Environment

The analysis requires Python and the following libraries:

- NumPy
- Pandas
- SciPy
- Matplotlib
- IPython
- JupyterLab

The code also works in ["JupyterLite"](https://jupyter.org/try#jupyterlab) available online without installing anything.

## 3. Run the Analysis
Open [A321_Analysis.ipynb](A321_Analysis.ipynb) in JupyterLab.

If the dependencies were already installed using pip, comment out the `%mamba install` command at the beginning of the notebook.

Press **Shift + Enter** which runs the code and reproduces the analysis.

The notebook performs the following operations in sequence:

1. Definition of aircraft specifications and physical constants.
2. Experimental data processing and exclusion of overspeed observations.
3. Conversion of experimental quantities into SI units.
4. International Standard Atmosphere (ISA) calculations.
5. Calculation of dynamic pressure, lift, and aerodynamic drag.
6. Calculation of fuel consumption, specific air range, and estimated thrust-specific fuel consumption (TSFC).
7. Investigation of relationships between aerodynamic forces and fuel performance.
8. Measurement uncertainty propagation using partial derivatives.
9. Analytical determination of optimal endurance and range velocities.
10. Numerical optimization using Brent's root-finding method.
11. Comparison of experimental, analytical, and numerical results.
12. Generation of scientific figures and final result tables.

### Generating Figures

To generate all figures, keep the following setting enabled:

```python
show_plots = True
```

To perform only the calculations and generate numerical tables:

```python
show_plots = False
```

---

## 4. Results

The experimental results demonstrate that maximum endurance and maximum specific air range occur at different airspeeds.

### 4.1. Experimental Results

| Quantity | FL100 | FL200 | FL300 |
|---|---:|---:|---:|
| Optimal recorded endurance IAS (kt) | 210 | 210 | 210 |
| Optimal recorded endurance TAS (kt) | 243 | 284 | 335 |
| Optimal recorded range IAS (kt) | 270 | 260 | 260 |
| Optimal recorded range TAS (kt) | 312 | 349 | 409 |
| Minimum fuel flow (kg/h) | 2220 | 2100 | 2000 |
| Minimum fuel consumption (kg/NM) | 8.077 | 6.762 | 5.575 |
| Maximum specific air range (NM/t) | 123.81 | 147.88 | 179.39 |

### 4.2. Analytical and Numerical Comparison

#### Maximum Endurance

| Flight level | Experimental TAS (kt) | Analytical TAS (kt) | Brent solution (kt) |
|---|---:|---:|---:|
| FL100 | 243 | 243.49 | 243.49 |
| FL200 | 284 | 281.97 | 281.97 |
| FL300 | 335 | 330.25 | 330.25 |

#### Maximum Specific Air Range

| Flight level | Experimental TAS (kt) | Analytical TAS (kt) | Brent solution (kt) |
|---|---:|---:|---:|
| FL100 | 312 | 320.45 | 320.45 |
| FL200 | 349 | 371.09 | 371.09 |
| FL300 | 409 | 434.64 | 434.64 |

### 4.3. Measurement Uncertainties

Measurement uncertainties were calculated using the partial-derivative error propagation method described in the Vilnius University laboratory methodology.

The following input uncertainties were assumed based on the apparent resolution of the recorded data:

| Measured quantity | Assigned uncertainty |
|---|---:|
| Indicated airspeed | ±1 kt |
| True airspeed | ±1 kt |
| Ground speed | ±1 kt |
| Aircraft mass | ±100 kg |
| Engine 1 fuel flow | ±10 kg/h |
| Engine 2 fuel flow | ±10 kg/h |
| Mach number | ±0.001 or ±0.01 |

The resulting uncertainties for the principal experimental results are presented below.

| Quantity | FL100 | FL200 | FL300 |
|---|---:|---:|---:|
| Minimum fuel flow (kg/h) | 2220 ± 14.1 | 2100 ± 14.1 | 2000 ± 14.1 |
| Minimum fuel consumption (kg/NM) | 8.077 ± 0.052 | 6.762 ± 0.045 | 5.575 ± 0.037 |
| Maximum specific air range (NM/t) | 123.81 ± 0.80 | 147.88 ± 0.98 | 179.39 ± 1.20 |

### 4.4. Principal Findings

- Minimum recorded hourly fuel consumption occurred at **210 kt IAS** at all three investigated altitudes.

- The lowest recorded fuel consumption per nautical mile occurred at **260–270 kt IAS**.

- Minimum observed fuel consumption per nautical mile decreased by approximately **31%** between FL100 and FL300, with aircraft mass also decreasing throughout the experiment.

- Aerodynamic drag modeling demonstrated the opposing behavior of induced and parasite drag and explained the existence of optimal airspeeds.

- Analytical and Brent numerical solutions demonstrated agreement, verifying the numerical implementation of the theoretical model.

- The mean deviation between experimental and analytical optimal velocities was approximately **0.79% for endurance** and **4.83% for specific air range**.

- Uncertainty analysis indicated that the FL300 range optimum is better described as an efficient operating region around **240–260 kt IAS**, rather than a uniquely determined velocity.

---

## 5. Project Files

| File | Description |
|---|---|
| [A321_Analysis.ipynb](A321_Analysis.ipynb) | Complete Python analysis, numerical calculations, figures, and uncertainty propagation |
| [Experimental_Data.xlsx](Experimental_Data.xlsx) | Original measurements, aircraft screenshots, Excel calculations, and uncertainty analysis |
