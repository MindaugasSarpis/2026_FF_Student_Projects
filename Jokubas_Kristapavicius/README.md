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
| Film vs Digital    | backward    |                 10 |           23.3828 |                    0.481886 |                     4.54997 |                                   0.171173 |                   1000 |                    27.0444 |                              2.09699 |                          5.46496 |                                   0.620513 |
| Film vs Digital    | nearest     |                 10 |           22.6552 |                    0.423373 |                     4.19836 |                                   0.138557 |                   1000 |                    27.2467 |                              2.29868 |                          5.47378 |                                   0.614115 |
| Film vs Digital    | backward    |                 30 |           23.7993 |                    0.384867 |                     4.71125 |                                   0.142143 |                   1000 |                    26.959  |                              2.94082 |                          5.47147 |                                   0.900947 |
| Film vs Digital    | nearest     |                 30 |           25.6499 |                    0.476916 |                     4.54423 |                                   0.126683 |                   1000 |                    26.9827 |                              2.83912 |                          5.43989 |                                   0.837805 |
| Film vs Digital    | backward    |                 60 |           24.482  |                    0.361906 |                     4.83856 |                                   0.132705 |                   1000 |                    27.0787 |                              3.50183 |                          5.45592 |                                   0.969948 |
| Film vs Digital    | nearest     |                 60 |           26.5626 |                    0.458662 |                     4.66715 |                                   0.11768  |                   1000 |                    26.946  |                              3.19537 |                          5.41155 |                                   0.930953 |
| Collage vs Digital | backward    |                 10 |           23.9647 |                    0.827116 |                     8.28254 |                                   0.318817 |                   1000 |                    28.9072 |                              5.86501 |                          4.98796 |                                   1.6175   |
| Collage vs Digital | nearest     |                 10 |           22.0109 |                    0.862681 |                     4.57348 |                                   0.359617 |                   1000 |                    29.1393 |                              5.17962 |                          5.14414 |                                   1.60995  |
| Collage vs Digital | backward    |                 30 |           24.8001 |                    0.693256 |                     7.39353 |                                   0.297103 |                   1000 |                    28.9368 |                              4.60019 |                          4.90056 |                                   1.26471  |
| Collage vs Digital | nearest     |                 30 |           24.2989 |                    0.829696 |                     4.47012 |                                   0.27839  |                   1000 |                    28.863  |                              3.79033 |                          4.96118 |                                   1.06476  |
| Collage vs Digital | backward    |                 60 |           24.9747 |                    0.655898 |                     7.46957 |                                   0.287238 |                   1000 |                    28.815  |                              4.56134 |                          5.01717 |                                   1.22676  |
| Collage vs Digital | nearest     |                 60 |           25.3041 |                    0.875587 |                     4.50153 |                                   0.270866 |                   1000 |                    28.8686 |                              3.67227 |                          4.95235 |                                   1.00004  |
| Collage vs Film    | backward    |                 10 |           20.3524 |                    0.752833 |                     5.47738 |                                   0.36387  |                   1000 |                    23.5502 |                              3.25854 |                          4.40468 |                                   1.13318  |
| Collage vs Film    | nearest     |                 10 |           21.7527 |                    0.937976 |                     3.70954 |                                   0.287976 |                   1000 |                    23.5686 |                              2.97451 |                          4.35659 |                                   1.00221  |
| Collage vs Film    | backward    |                 30 |           20.5912 |                    0.77283  |                     5.44526 |                                   0.357906 |                   1000 |                    23.4733 |                              3.09792 |                          4.37823 |                                   1.11135  |
| Collage vs Film    | nearest     |                 30 |           22.8862 |                    0.951084 |                     3.61962 |                                   0.273121 |                   1000 |                    23.6213 |                              3.02114 |                          4.3812  |                                   1.03355  |
| Collage vs Film    | backward    |                 60 |           21.8039 |                    0.708222 |                     5.18906 |                                   0.315703 |                   1000 |                    23.6475 |                              2.94738 |                          4.40954 |                                   1.06176  |
| Collage vs Film    | nearest     |                 60 |           25.7489 |                    0.944245 |                     3.73761 |                                   0.244762 |                   1000 |                    23.467  |                              2.43741 |                          4.32456 |                                   0.829391 |
<!-- RESULTS_END -->"