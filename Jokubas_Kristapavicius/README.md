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

"








<!-- RESULTS_START -->
### Method: `backward`

| Comparison         |   Tolerance (days) | $\Delta E$ mean        | Shuffled $\Delta E$ mean   | Delta_Pallete Spread mean   | Shuffled pallete variance mean   |
|:-------------------|-------------------:|:-----------------------|:---------------------------|:----------------------------|:---------------------------------|
| Film vs Digital    |                 10 | 23.3828 $\pm$ 0.481886 | 27.0315 $\pm$ 2.14274      | 4.54997 $\pm$ 0.171173      | 5.45009 $\pm$ 0.590559           |
| Film vs Digital    |                 30 | 23.7993 $\pm$ 0.384867 | 27.0954 $\pm$ 2.99851      | 4.71125 $\pm$ 0.142143      | 5.41984 $\pm$ 0.839129           |
| Film vs Digital    |                 60 | 24.482 $\pm$ 0.361906  | 27.1731 $\pm$ 3.38302      | 4.83856 $\pm$ 0.132705      | 5.409 $\pm$ 0.886139             |
| Collage vs Digital |                 10 | 23.9647 $\pm$ 0.827116 | 28.8515 $\pm$ 5.69889      | 8.28254 $\pm$ 0.318817      | 4.9729 $\pm$ 1.64366             |
| Collage vs Digital |                 30 | 24.8001 $\pm$ 0.693256 | 29.0182 $\pm$ 4.83101      | 7.39353 $\pm$ 0.297103      | 5.04048 $\pm$ 1.36201            |
| Collage vs Digital |                 60 | 24.9747 $\pm$ 0.655898 | 29.2494 $\pm$ 4.74156      | 7.46957 $\pm$ 0.287238      | 5.04605 $\pm$ 1.25911            |
| Collage vs Film    |                 10 | 20.3524 $\pm$ 0.752833 | 23.4475 $\pm$ 3.10023      | 5.47738 $\pm$ 0.36387       | 4.41768 $\pm$ 1.19408            |
| Collage vs Film    |                 30 | 20.5912 $\pm$ 0.77283  | 23.5663 $\pm$ 3.29309      | 5.44526 $\pm$ 0.357906      | 4.42172 $\pm$ 1.14161            |
| Collage vs Film    |                 60 | 21.8039 $\pm$ 0.708222 | 23.5319 $\pm$ 2.65164      | 5.18906 $\pm$ 0.315703      | 4.37656 $\pm$ 0.973733           |

### Method: `nearest`

| Comparison         |   Tolerance (days) | $\Delta E$ mean        | Shuffled $\Delta E$ mean   | Delta_Pallete Spread mean   | Shuffled pallete variance mean   |
|:-------------------|-------------------:|:-----------------------|:---------------------------|:----------------------------|:---------------------------------|
| Film vs Digital    |                 10 | 22.6552 $\pm$ 0.423373 | 27.0113 $\pm$ 2.18323      | 4.19836 $\pm$ 0.138557      | 5.43614 $\pm$ 0.649197           |
| Film vs Digital    |                 30 | 25.6499 $\pm$ 0.476916 | 27.0694 $\pm$ 2.80108      | 4.54423 $\pm$ 0.126683      | 5.52297 $\pm$ 0.837747           |
| Film vs Digital    |                 60 | 26.5626 $\pm$ 0.458662 | 27.09 $\pm$ 3.16726        | 4.66715 $\pm$ 0.11768       | 5.43731 $\pm$ 0.935189           |
| Collage vs Digital |                 10 | 22.0109 $\pm$ 0.862681 | 28.7046 $\pm$ 5.13052      | 4.57348 $\pm$ 0.359617      | 5.0128 $\pm$ 1.46738             |
| Collage vs Digital |                 30 | 24.2989 $\pm$ 0.829696 | 29.0604 $\pm$ 3.98585      | 4.47012 $\pm$ 0.27839       | 4.97516 $\pm$ 1.00537            |
| Collage vs Digital |                 60 | 25.3041 $\pm$ 0.875587 | 28.88 $\pm$ 3.82091        | 4.50153 $\pm$ 0.270866      | 4.9829 $\pm$ 1.1066              |
| Collage vs Film    |                 10 | 21.7527 $\pm$ 0.937976 | 23.4867 $\pm$ 3.02935      | 3.70954 $\pm$ 0.287976      | 4.31211 $\pm$ 1.05883            |
| Collage vs Film    |                 30 | 22.8862 $\pm$ 0.951084 | 23.3717 $\pm$ 2.69246      | 3.61962 $\pm$ 0.273121      | 4.37691 $\pm$ 1.0216             |
| Collage vs Film    |                 60 | 25.7489 $\pm$ 0.944245 | 23.5666 $\pm$ 2.67124      | 3.73761 $\pm$ 0.244762      | 4.36212 $\pm$ 0.883654           |
<!-- RESULTS_END -->"