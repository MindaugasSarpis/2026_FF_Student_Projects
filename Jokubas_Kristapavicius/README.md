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

3.  If you have your data in `./Data/Raw/` run `{DIR_REBUILD} --full` else skip `--full`
---
## Results


<!-- RESULTS_START -->
### Method: `backward`

| Comparison         |   Tolerance (days) | $\Delta E$ mean        | Shuffled $\Delta E$ mean   | Delta_Pallete Spread mean   | Shuffled pallete variance mean   |
|:-------------------|-------------------:|:-----------------------|:---------------------------|:----------------------------|:---------------------------------|
| Film vs Digital    |                 10 | 23.3828 $\pm$ 0.481886 | 27.0831 $\pm$ 2.1581       | 4.54997 $\pm$ 0.171173      | 5.45367 $\pm$ 0.642378           |
| Film vs Digital    |                 30 | 23.7993 $\pm$ 0.384867 | 26.9933 $\pm$ 2.98986      | 4.71125 $\pm$ 0.142143      | 5.41694 $\pm$ 0.815672           |
| Film vs Digital    |                 60 | 24.482 $\pm$ 0.361906  | 27.0492 $\pm$ 3.33645      | 4.83856 $\pm$ 0.132705      | 5.4332 $\pm$ 0.998297            |
| Collage vs Digital |                 10 | 23.9647 $\pm$ 0.827116 | 29.1889 $\pm$ 5.84924      | 8.28254 $\pm$ 0.318817      | 5.06894 $\pm$ 1.70899            |
| Collage vs Digital |                 30 | 24.8001 $\pm$ 0.693256 | 29.1518 $\pm$ 4.63396      | 7.39353 $\pm$ 0.297103      | 4.98605 $\pm$ 1.32335            |
| Collage vs Digital |                 60 | 24.9747 $\pm$ 0.655898 | 29.0248 $\pm$ 4.61199      | 7.46957 $\pm$ 0.287238      | 4.97453 $\pm$ 1.29294            |
| Collage vs Film    |                 10 | 20.3524 $\pm$ 0.752833 | 23.6313 $\pm$ 3.55255      | 5.47738 $\pm$ 0.36387       | 4.39436 $\pm$ 1.20361            |
| Collage vs Film    |                 30 | 20.5912 $\pm$ 0.77283  | 23.5241 $\pm$ 3.25551      | 5.44526 $\pm$ 0.357906      | 4.4019 $\pm$ 1.14659             |
| Collage vs Film    |                 60 | 21.8039 $\pm$ 0.708222 | 23.6699 $\pm$ 2.81993      | 5.18906 $\pm$ 0.315703      | 4.37201 $\pm$ 0.957637           |

### Method: `nearest`

| Comparison         |   Tolerance (days) | $\Delta E$ mean        | Shuffled $\Delta E$ mean   | Delta_Pallete Spread mean   | Shuffled pallete variance mean   |
|:-------------------|-------------------:|:-----------------------|:---------------------------|:----------------------------|:---------------------------------|
| Film vs Digital    |                 10 | 22.6552 $\pm$ 0.423373 | 27.0104 $\pm$ 2.2264       | 4.19836 $\pm$ 0.138557      | 5.41322 $\pm$ 0.59962            |
| Film vs Digital    |                 30 | 25.6499 $\pm$ 0.476916 | 27.0829 $\pm$ 2.87005      | 4.54423 $\pm$ 0.126683      | 5.47289 $\pm$ 0.895209           |
| Film vs Digital    |                 60 | 26.5626 $\pm$ 0.458662 | 27.0336 $\pm$ 3.08311      | 4.66715 $\pm$ 0.11768       | 5.45317 $\pm$ 0.940141           |
| Collage vs Digital |                 10 | 22.0109 $\pm$ 0.862681 | 28.8367 $\pm$ 5.25953      | 4.57348 $\pm$ 0.359617      | 4.93354 $\pm$ 1.36939            |
| Collage vs Digital |                 30 | 24.2989 $\pm$ 0.829696 | 29.0268 $\pm$ 3.93437      | 4.47012 $\pm$ 0.27839       | 4.93435 $\pm$ 1.0575             |
| Collage vs Digital |                 60 | 25.3041 $\pm$ 0.875587 | 29.0458 $\pm$ 3.94747      | 4.50153 $\pm$ 0.270866      | 5.03143 $\pm$ 1.07404            |
| Collage vs Film    |                 10 | 21.7527 $\pm$ 0.937976 | 23.5905 $\pm$ 2.96862      | 3.70954 $\pm$ 0.287976      | 4.39547 $\pm$ 1.09917            |
| Collage vs Film    |                 30 | 22.8862 $\pm$ 0.951084 | 23.6679 $\pm$ 2.90609      | 3.61962 $\pm$ 0.273121      | 4.39165 $\pm$ 1.03705            |
| Collage vs Film    |                 60 | 25.7489 $\pm$ 0.944245 | 23.5697 $\pm$ 2.62804      | 3.73761 $\pm$ 0.244762      | 4.36911 $\pm$ 0.890292           |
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
