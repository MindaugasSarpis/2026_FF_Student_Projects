## laboratory data analyzer 

A python based application designed to make your life easier! 


## ℹ️ Overview
Writing laboratory work reports is usually mundane and takes a while, so I made this application to speed up the process. Provide a spreadsheet with laboratory data and use the app to clean the data, convert units, plot graphs, fit linear curves, and export the result.


## 🌟 Highlights

- Upload spreadsheets (`.xlsx` and `.xlsm`) by drag-and-drop.
- Preview and clean spreadsheet data.
- Generate scatter plots and line graphs.
- Configure axis labels and limits and use linear or logarithmic scales.
- Convert units for supported quantities.
- Fit linear curves and calculate slopes, intercepts, standard errors, and R-squared.
- Download plots as PNG or PDF files.


## Requirements

- Python 3.10 or newer
- The packages listed in `requirements.txt`


## How to run

From the project folder, install the dependencies and start the app:

```powers
pip install -r requirements.txt
streamlit run app.py
```

Open the local address printed by Streamlit. Use `assets/sample_data.xlsx` to try the application immediately: select the `Measurements` worksheet and plot `Current (mA)` against `Voltage (V)`.

Or use the link:
https://awesomedataanalyzer.streamlit.app

There is a feature were the app opens a YouTube video in a new browser tab after 10 minutes of use, which will result in Benson from "the regular show" will yell at you to get back to work.


## Results

The application shows the selected data and a fitted plot with the linear equation and fit statistics.

![Example laboratory plot](assets/example_plot.png)



