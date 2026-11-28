---
marp:false

---
# The Project Photo Data Exploration 
---
 ## About
This project attempts to statistically compare different mediums of art and whether there is a correlation of "what is captured" visually between them. 

Mediums in this specific report are digital photography, analog collage and
analog photography (film).
---
## How To Run 
1. Run the project frome the main Folder
2. Your image data should be placed in folder ./Data/Raw and categorized into 
the "Film", "Digital", "Collage"
3. If you don't posses such data you can still run the analysis with already proccessed image data
that is placed in .Data/Processed/*.pkl
---
## Results
<!-- RESULTS_START-->

<!-- RESULTS_END-->

## Methods
### K-clustering

### Loading Data 



Fourier analysis (numpy.fft) is used to apply 2D fast fourier transfomr onto the greyscale images

##Correlation Results

##Correlation Results

## Results
<!-- RESULTS_START -->
| Comparison         | Direction   |   Tolerance (days) |   $\rho_{\mathbf{colour}}$ |   $p_{\mathbf{colour}}$ |   $\rho_{\mathbf{pallete}}$ |   $p_{\mathbf{pallete}}$ |
|:-------------------|:------------|-------------------:|---------------------------:|------------------------:|----------------------------:|-------------------------:|
| Film vs Digital    | backward    |                 10 |                    -0.166  |                0.000625 |                     0.0739  |                 0.13     |
| Film vs Digital    | nearest     |                 10 |                    -0.108  |                0.00981  |                    -0.00987 |                 0.814    |
| Film vs Digital    | backward    |                 30 |                    -0.114  |                0.00359  |                     0.112   |                 0.00423  |
| Film vs Digital    | nearest     |                 30 |                    -0.0997 |                0.00548  |                    -0.0377  |                 0.294    |
| Film vs Digital    | backward    |                 60 |                    -0.168  |                3.34e-06 |                     0.0697  |                 0.0545   |
| Film vs Digital    | nearest     |                 60 |                    -0.0345 |                0.297    |                    -0.07    |                 0.0342   |
| Collage vs Digital | backward    |                 10 |                    -0.189  |                0.013    |                    -0.128   |                 0.0934   |
| Collage vs Digital | nearest     |                 10 |                    -0.28   |                0.000102 |                    -0.563   |                 4.8e-17  |
| Collage vs Digital | backward    |                 30 |                    -0.236  |                0.00033  |                    -0.00372 |                 0.956    |
| Collage vs Digital | nearest     |                 30 |                    -0.267  |                1.21e-05 |                    -0.548   |                 6.72e-22 |
| Collage vs Digital | backward    |                 60 |                    -0.241  |                0.00014  |                    -0.0496  |                 0.439    |
| Collage vs Digital | nearest     |                 60 |                    -0.262  |                1.1e-05  |                    -0.535   |                 1.09e-21 |
| Collage vs Film    | backward    |                 10 |                    -0.271  |                0.000396 |                    -0.277   |                 0.000288 |
| Collage vs Film    | nearest     |                 10 |                    -0.365  |                4.73e-07 |                    -0.455   |                 1.36e-10 |
| Collage vs Film    | backward    |                 30 |                    -0.21   |                0.00595  |                    -0.267   |                 0.000423 |
| Collage vs Film    | nearest     |                 30 |                    -0.44   |                1.76e-10 |                    -0.379   |                 5.9e-08  |
| Collage vs Film    | backward    |                 60 |                    -0.347  |                4.55e-07 |                    -0.0609  |                 0.39     |
| Collage vs Film    | nearest     |                 60 |                    -0.57   |                3.31e-22 |                    -0.326   |                 2.14e-07 |
<!-- RESULTS_END -->
