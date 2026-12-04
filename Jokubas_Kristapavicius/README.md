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
| Comparison         | Direction   |   Tolerance (days) |   $\Delta E$ mean |   $\Delta E$ standard error |   Delta_Pallete Spread mean |   Delta_Pallete Spread mean standard error |   Monte Carlo Shuffles |   Shuffled $\Delta E$ mean |   Shuffled $\Delta E$ standard error |   Shuffled pallete variance mean |   Shuffled pallete variance standard error |
|:-------------------|:------------|-------------------:|------------------:|----------------------------:|----------------------------:|-------------------------------------------:|-----------------------:|---------------------------:|-------------------------------------:|---------------------------------:|-------------------------------------------:|
| Film vs Digital    | backward    |                 10 |           23.3828 |                     9.88747 |                     4.54997 |                                    3.51218 |                   1000 |                    27.0173 |                              2.09624 |                          5.46026 |                                   0.599651 |
| Film vs Digital    | nearest     |                 10 |           22.6552 |                    10.099   |                     4.19836 |                                    3.3051  |                   1000 |                    27.0502 |                              2.10102 |                          5.4176  |                                   0.602271 |
| Film vs Digital    | backward    |                 30 |           23.7993 |                     9.81975 |                     4.71125 |                                    3.62674 |                   1000 |                    27.0657 |                              2.97721 |                          5.47087 |                                   0.860035 |
| Film vs Digital    | nearest     |                 30 |           25.6499 |                    13.2768  |                     4.54423 |                                    3.52672 |                   1000 |                    26.9384 |                              2.69738 |                          5.42934 |                                   0.824393 |
| Film vs Digital    | backward    |                 60 |           24.482  |                     9.98362 |                     4.83856 |                                    3.66082 |                   1000 |                    27.1811 |                              3.45726 |                          5.4407  |                                   0.932152 |
| Film vs Digital    | nearest     |                 60 |           26.5626 |                    13.874   |                     4.66715 |                                    3.55969 |                   1000 |                    27.055  |                              3.37066 |                          5.4379  |                                   0.945533 |
| Collage vs Digital | backward    |                 10 |           23.9647 |                    10.8475  |                     8.28254 |                                    4.18125 |                   1000 |                    28.7773 |                              5.82063 |                          4.97585 |                                   1.51129  |
| Collage vs Digital | nearest     |                 10 |           22.0109 |                    11.797   |                     4.57348 |                                    4.91769 |                   1000 |                    28.9575 |                              5.02537 |                          5.02894 |                                   1.38842  |
| Collage vs Digital | backward    |                 30 |           24.8001 |                    10.445   |                     7.39353 |                                    4.4763  |                   1000 |                    28.7811 |                              4.67663 |                          4.94372 |                                   1.19716  |
| Collage vs Digital | nearest     |                 30 |           24.2989 |                    13.4298  |                     4.47012 |                                    4.50614 |                   1000 |                    28.763  |                              3.79831 |                          4.99869 |                                   1.06462  |
| Collage vs Digital | backward    |                 60 |           24.9747 |                    10.2664  |                     7.46957 |                                    4.49598 |                   1000 |                    29.043  |                              4.66598 |                          4.97058 |                                   1.21846  |
| Collage vs Digital | nearest     |                 60 |           25.3041 |                    14.4935  |                     4.50153 |                                    4.48363 |                   1000 |                    28.9944 |                              3.79463 |                          5.00424 |                                   1.12248  |
| Collage vs Film    | backward    |                 10 |           20.3524 |                     9.72875 |                     5.47738 |                                    4.70224 |                   1000 |                    23.5404 |                              3.17506 |                          4.38554 |                                   1.15806  |
| Collage vs Film    | nearest     |                 10 |           21.7527 |                    12.5843  |                     3.70954 |                                    3.86361 |                   1000 |                    23.5133 |                              3.08901 |                          4.40539 |                                   1.12873  |
| Collage vs Film    | backward    |                 30 |           20.5912 |                    10.0765  |                     5.44526 |                                    4.66653 |                   1000 |                    23.6201 |                              3.25474 |                          4.35542 |                                   1.1023   |
| Collage vs Film    | nearest     |                 30 |           22.8862 |                    13.1786  |                     3.61962 |                                    3.78448 |                   1000 |                    23.7325 |                              3.07319 |                          4.40256 |                                   1.03202  |
| Collage vs Film    | backward    |                 60 |           21.8039 |                    10.0408  |                     5.18906 |                                    4.47586 |                   1000 |                    23.6636 |                              2.78135 |                          4.39339 |                                   1.03954  |
| Collage vs Film    | nearest     |                 60 |           25.7489 |                    14.689   |                     3.73761 |                                    3.8076  |                   1000 |                    23.606  |                              2.49847 |                          4.35297 |                                   0.926924 |
<!-- RESULTS_END -->"