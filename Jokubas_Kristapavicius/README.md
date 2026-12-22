# The Project Photo Data Exploration 
---
 ## About
This project attempts to statistically compare different mediums of art and whether there is a correlation of "what is captured" visually between them. 

Mediums in this specific report are digital photography, analogue collage and analogue photography (film).

Hypothesis: There exists temporal connection between medium's produced visual

[**VIDEO OF PROOF OF RUNNING**](https://youtu.be/xpqyOK81Yew) 
### Requirements

Python version: `3.14.4`
All the depenedencies can be found in the `requirements.txt`
---
## How To Run 
### Data
- The Data is my personal photography and collages
- Original Data is not accesible due to privacy concerns but the already proccessed data with sensitive info removed is available at `./Data/Proccessed/processed_image_data.pkl`
- The Data loading function accepts and can handle extensions: `.png .tiff .tif .jpg .jpeg `
### Run Project
1. Due to reasons mentioned afore no pictures are provided. For your own pictures you can place them in `./Data/Raw/{medium}` where 
medium is either Digital, Film, Collage. Otherwise there are example images provided in `./Data/Raw/MOCK`

2. To rebuild the project run `chmod +x {DIR_REBUILD}` where `{DIR_REBUILD}` is path from current working directory to the `rebuild.sh`.

3.  If you have your data in `./Data/Raw/` run `{DIR_REBUILD} --full` else skip `--full`, if you want to run full rebbuild with
    mock data run `{DIR_REBUILD} --mock` **WILL PRODUCE EMPTY PLOTS BUT WON'T TOUCH OG .pkl FILE**
---
## Results




<!-- RESULTS_START -->
### Method: `backward`

| Comparison         |   Tolerance (days) | $\Delta E$ mean        | Shuffled $\Delta E$ mean   | Delta_Pallete Spread mean   | Shuffled pallete variance mean   |
|:-------------------|-------------------:|:-----------------------|:---------------------------|:----------------------------|:---------------------------------|
| Film vs Digital    |                 10 | 23.3828 $\pm$ 0.481886 | 27.0463 $\pm$ 2.12652      | 4.54997 $\pm$ 0.171173      | 5.44159 $\pm$ 0.633073           |
| Film vs Digital    |                 30 | 23.7993 $\pm$ 0.384867 | 26.992 $\pm$ 3.03506       | 4.71125 $\pm$ 0.142143      | 5.44477 $\pm$ 0.816024           |
| Film vs Digital    |                 60 | 24.482 $\pm$ 0.361906  | 27.0762 $\pm$ 3.42308      | 4.83856 $\pm$ 0.132705      | 5.43233 $\pm$ 0.984795           |
| Collage vs Digital |                 10 | 23.9647 $\pm$ 0.827116 | 28.9429 $\pm$ 5.67791      | 8.28254 $\pm$ 0.318817      | 5.13275 $\pm$ 1.68583            |
| Collage vs Digital |                 30 | 24.8001 $\pm$ 0.693256 | 28.9931 $\pm$ 4.78059      | 7.39353 $\pm$ 0.297103      | 4.96568 $\pm$ 1.18829            |
| Collage vs Digital |                 60 | 24.9747 $\pm$ 0.655898 | 29.2065 $\pm$ 4.58631      | 7.46957 $\pm$ 0.287238      | 4.96858 $\pm$ 1.18367            |
| Collage vs Film    |                 10 | 20.3524 $\pm$ 0.752833 | 23.5486 $\pm$ 3.39515      | 5.47738 $\pm$ 0.36387       | 4.38882 $\pm$ 1.21596            |
| Collage vs Film    |                 30 | 20.5912 $\pm$ 0.77283  | 23.7241 $\pm$ 3.39918      | 5.44526 $\pm$ 0.357906      | 4.37053 $\pm$ 1.18589            |
| Collage vs Film    |                 60 | 21.8039 $\pm$ 0.708222 | 23.6141 $\pm$ 2.89607      | 5.18906 $\pm$ 0.315703      | 4.39049 $\pm$ 0.976418           |

### Method: `nearest`

| Comparison         |   Tolerance (days) | $\Delta E$ mean        | Shuffled $\Delta E$ mean   | Delta_Pallete Spread mean   | Shuffled pallete variance mean   |
|:-------------------|-------------------:|:-----------------------|:---------------------------|:----------------------------|:---------------------------------|
| Film vs Digital    |                 10 | 22.6552 $\pm$ 0.423373 | 27.0904 $\pm$ 2.27947      | 4.19836 $\pm$ 0.138557      | 5.4229 $\pm$ 0.602745            |
| Film vs Digital    |                 30 | 25.6499 $\pm$ 0.476916 | 27.0097 $\pm$ 2.8413       | 4.54423 $\pm$ 0.126683      | 5.4275 $\pm$ 0.796213            |
| Film vs Digital    |                 60 | 26.5626 $\pm$ 0.458662 | 27.0408 $\pm$ 3.30404      | 4.66715 $\pm$ 0.11768       | 5.41376 $\pm$ 0.900343           |
| Collage vs Digital |                 10 | 22.0109 $\pm$ 0.862681 | 28.6934 $\pm$ 4.86469      | 4.57348 $\pm$ 0.359617      | 4.94778 $\pm$ 1.39476            |
| Collage vs Digital |                 30 | 24.2989 $\pm$ 0.829696 | 28.9143 $\pm$ 3.90581      | 4.47012 $\pm$ 0.27839       | 4.9344 $\pm$ 1.07539             |
| Collage vs Digital |                 60 | 25.3041 $\pm$ 0.875587 | 28.8187 $\pm$ 3.7555       | 4.50153 $\pm$ 0.270866      | 4.96261 $\pm$ 1.04027            |
| Collage vs Film    |                 10 | 21.7527 $\pm$ 0.937976 | 23.6027 $\pm$ 3.08808      | 3.70954 $\pm$ 0.287976      | 4.42227 $\pm$ 1.08986            |
| Collage vs Film    |                 30 | 22.8862 $\pm$ 0.951084 | 23.4402 $\pm$ 2.80261      | 3.61962 $\pm$ 0.273121      | 4.35549 $\pm$ 1.0325             |
| Collage vs Film    |                 60 | 25.7489 $\pm$ 0.944245 | 23.5253 $\pm$ 2.40095      | 3.73761 $\pm$ 0.244762      | 4.36652 $\pm$ 0.905364           |
<!-- RESULTS_END -->"
---
In the most simple sense every image is being compared to another either by **nearest** or **backward** method.
- nearest - takes a picture from *target* data and compares it to the closest pictures in the *reference* dataframe with some tolerance how big the comparison window can be (*tolerance*)
- bakward - - takes a picture from *target* data and compares it to the previous pictures in the *reference* dataframe with some tolerance how big the comparison window can be (*tolerance*)
- note!({*target*} vs {*reference*})

Here's an example of Film vs Digital, tolerance = 10 days  ![](Results/Plots/Film_vs_Digital_tolerance_10_days.png)

When script compares the images it compares it to their intrinsic pallete spread difference and how different are the 3 dominant colours between the pictures. Monte Carlo method here serves as help to figure out wheter there even is temporal relationship. They way it works is that it randomly reasign the dominant colours and pallete spread to images (in this last analysis only the date is left as some sort of index for an image).

The original dataframe analysis with non randomized qualities is assigned its mean for each observable ($\Delta \mathrm{E}$, and $\Delta \mathrm{Pallete\space spread}$) and then it is compared with the mean of the means of 1000 Monte Carlo shuffles. The idea is that if the original order of the data is 'special' one should see that it is distinguishable from shuffled data. For example: ![](Results/Plots/Monte_Carlo_Film_vs_Digital_tolerance_10_days.png) One can see that the original mean in any case is below the shuffled mean and hence it suggests that analytically original order is significant. As another example: ![](Results/Plots/Monte_Carlo_Collage_vs_Film_tolerance_10_days.png) the original mean sort of overlaps with the shuffled mean and it suggests that original order may not be of significance.
## Conlusion (?)
For the sake of simplicity only 'backward' method is considered and tolerance of 10 days

| Comparison         |  Temporal relationship  $\Delta E$ | Temporal relationship  $\Delta \mathrm{Pallet \space Spread}$|
|:-------------------|-------------------:|-------------------:|
| Film vs Digital    |         YES         |     YES               |
| Collage vs Digital |          NO        |     YES(?)           |
| Collage vs Film |                NO    |    NO                |
