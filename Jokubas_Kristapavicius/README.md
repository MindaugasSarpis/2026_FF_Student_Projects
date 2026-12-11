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
| Film vs Digital    |                 10 | 23.3828 $\pm$ 0.481886 | 27.1384 $\pm$ 2.05846      | 4.54997 $\pm$ 0.171173      | 5.43343 $\pm$ 0.610397           |
| Film vs Digital    |                 30 | 23.7993 $\pm$ 0.384867 | 27.0977 $\pm$ 3.00438      | 4.71125 $\pm$ 0.142143      | 5.47864 $\pm$ 0.864572           |
| Film vs Digital    |                 60 | 24.482 $\pm$ 0.361906  | 27.0018 $\pm$ 3.40565      | 4.83856 $\pm$ 0.132705      | 5.35835 $\pm$ 0.854444           |
| Collage vs Digital |                 10 | 23.9647 $\pm$ 0.827116 | 28.8534 $\pm$ 5.69419      | 8.28254 $\pm$ 0.318817      | 5.02662 $\pm$ 1.65123            |
| Collage vs Digital |                 30 | 24.8001 $\pm$ 0.693256 | 29.0635 $\pm$ 4.74058      | 7.39353 $\pm$ 0.297103      | 4.97939 $\pm$ 1.29021            |
| Collage vs Digital |                 60 | 24.9747 $\pm$ 0.655898 | 28.8529 $\pm$ 4.46874      | 7.46957 $\pm$ 0.287238      | 5.03921 $\pm$ 1.29702            |
| Collage vs Film    |                 10 | 20.3524 $\pm$ 0.752833 | 23.5108 $\pm$ 3.36606      | 5.47738 $\pm$ 0.36387       | 4.40102 $\pm$ 1.20297            |
| Collage vs Film    |                 30 | 20.5912 $\pm$ 0.77283  | 23.6618 $\pm$ 3.31762      | 5.44526 $\pm$ 0.357906      | 4.49058 $\pm$ 1.26896            |
| Collage vs Film    |                 60 | 21.8039 $\pm$ 0.708222 | 23.5319 $\pm$ 2.82519      | 5.18906 $\pm$ 0.315703      | 4.35894 $\pm$ 1.00836            |

### Method: `nearest`

| Comparison         |   Tolerance (days) | $\Delta E$ mean        | Shuffled $\Delta E$ mean   | Delta_Pallete Spread mean   | Shuffled pallete variance mean   |
|:-------------------|-------------------:|:-----------------------|:---------------------------|:----------------------------|:---------------------------------|
| Film vs Digital    |                 10 | 22.6552 $\pm$ 0.423373 | 27.1178 $\pm$ 2.09142      | 4.19836 $\pm$ 0.138557      | 5.45595 $\pm$ 0.617649           |
| Film vs Digital    |                 30 | 25.6499 $\pm$ 0.476916 | 27.1211 $\pm$ 2.79756      | 4.54423 $\pm$ 0.126683      | 5.45987 $\pm$ 0.880969           |
| Film vs Digital    |                 60 | 26.5626 $\pm$ 0.458662 | 26.9211 $\pm$ 3.29357      | 4.66715 $\pm$ 0.11768       | 5.47565 $\pm$ 1.0142             |
| Collage vs Digital |                 10 | 22.0109 $\pm$ 0.862681 | 28.9517 $\pm$ 5.3248       | 4.57348 $\pm$ 0.359617      | 4.97011 $\pm$ 1.45835            |
| Collage vs Digital |                 30 | 24.2989 $\pm$ 0.829696 | 28.8754 $\pm$ 3.90954      | 4.47012 $\pm$ 0.27839       | 4.9892 $\pm$ 1.12049             |
| Collage vs Digital |                 60 | 25.3041 $\pm$ 0.875587 | 28.8538 $\pm$ 3.83944      | 4.50153 $\pm$ 0.270866      | 4.98483 $\pm$ 1.08518            |
| Collage vs Film    |                 10 | 21.7527 $\pm$ 0.937976 | 23.57 $\pm$ 3.20417        | 3.70954 $\pm$ 0.287976      | 4.35165 $\pm$ 1.03437            |
| Collage vs Film    |                 30 | 22.8862 $\pm$ 0.951084 | 23.5872 $\pm$ 2.9709       | 3.61962 $\pm$ 0.273121      | 4.34744 $\pm$ 1.01996            |
| Collage vs Film    |                 60 | 25.7489 $\pm$ 0.944245 | 23.751 $\pm$ 2.64117       | 3.73761 $\pm$ 0.244762      | 4.41826 $\pm$ 0.924861           |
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
