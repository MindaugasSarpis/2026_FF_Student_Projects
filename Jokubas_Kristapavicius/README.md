---
marp: false
 
---
# The Project Photo Data Exploration 
---
 ## About
This project attempts to statistically compare different mediums of art and whether there is a correlation of "what is captured" visually between them. 

Mediums in this specific report are digital photography, analogue collage and analogue photography (film).

Hypothesis: Choosing smaller time windows to compare images between mediums should result in smaller vectorial distances between them (in colour space)
### Requirements
Python version: `3.14.4`
All the depenedencies can be found in the `requirements.txt`
---
## How To Run 
### Data
- The Data is my personal photography and collages
- Original Data is not accesible due to privacy concerns but the already proccessed data with sensitive info removed is available at `./Data/Proccessed/processed_image_data_ONLINE.pkl`
- The Data loading function accepts and can handle extensions: `.png .tiff .tif .jpg .jpeg `
### Run Raw Data Analysis
1. Due to reasons mentioned afore no pictures are provided. For your own pictures you can place them in `./Data/Raw/{medium}` where medium is either Digital, Film, Collage. Otherwise there are example images provided in `./Data/Raw/MOCK`
2. Make sure your current working directory is the Main folder.
3. Activate python virtual environment and run in the terminal `python3.14 ./Scripts/Raw_Image_Analysis.py` (it is already written such that it would take the MOCK data, for your own data uncomment the `line 8` for data loading and `line 31` for data saving.)
4. For MOCK data the results are in `./Data/Processed/processed_image_data_MOCK.pkl` otherwise it is `./Data/Processed/processed_image_data.pkl`
### Run Further Data Analysis
1. To produce the plots in terminal run `python3.14 ./Scripts/Processed_Data_Analysis.py`
2. To overwrite the table in the **Results** uncomment lines `156` and `157`
---
## Results

