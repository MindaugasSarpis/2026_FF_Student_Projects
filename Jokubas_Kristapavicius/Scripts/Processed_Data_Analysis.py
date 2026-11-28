import pandas as pd
from Colour_collerator import Pallete_Variance, Delta_Colour
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import numpy as np
from pathlib import Path
from scipy.stats import spearmanr
 
output_graph_dir = Path(r'./Results/Plots')

def compare_medium(df_target, df_reference, target_suffix, ref_suffix, direction = 'backward', tolerance = '60'):
    """Alligns dataframes in chosen direction and and computes according to function
        direction:
            backward- selects last row in the reference dataframe whose 'on' key is less than or equel to the target df
                        i.e. picture in the target df is compared to multiple pics on the reference df such that the picture
                        in reference is taken before the picture in targer df
            nearest -  sort of creates cluster around picture in df_target where pic in df_references is at the smalles distance
                        based on data ('on')
        returns a merged data frame where Delta_Colour
            tolerance - write as a string how many max days the comparator looks at  
    """
    tolerance = pd.Timedelta(tolerance + ' days')
    merged = pd.merge_asof(
        df_target.dropna(subset=['Date']).sort_values('Date'),
        df_reference.dropna(subset=['Date']).sort_values('Date'),
        on = 'Date',
        direction= direction,
        suffixes=(target_suffix,ref_suffix),
        tolerance=tolerance
    )
    col_a = f'Dominant_Colour_CIELAB{target_suffix}'
    col_b = f'Dominant_Colour_CIELAB{ref_suffix}'
    merged['Delta_Colour'] = [
        Delta_Colour(a,b) if isinstance(a, np.ndarray) and isinstance(b, np.ndarray) else np.nan #just in case
        for a,b in zip(merged[col_a],merged[col_b])
    ]

    col_a = f'Pallete_Spread{target_suffix}'
    col_b = f'Pallete_Spread{ref_suffix}'
    merged['Delta_Pallete_Spread'] = abs(merged[col_a].values - merged[col_b].values)

    return merged
###priming the data
data = pd.read_pickle("./Data/Processed/processed_image_data.pkl")
data = data[data.index.notna()].dropna(subset=["Dominant_Colour_CIELAB"])
data["Pallete_Spread"] = data["Dominant_Colour_CIELAB"].apply(Pallete_Variance)
#fixin Collage stuff
Collage_mask = data["Medium"] == "Collage"
data.loc[Collage_mask, "DateTimeOriginal"] = data.loc[Collage_mask, "DateTimeDigitized"]

data["Date"] = pd.to_datetime(
    data["DateTimeOriginal"].astype(str).str.strip(),
    format="%Y:%m:%d %H:%M:%S",
    errors="coerce"
)

print(data.columns)
#seperate datframes by medium
data_Film = data[data["Medium"] == "Film"].sort_values('Date').copy()
data_Collage = data[data["Medium"] == "Collage"].dropna(subset=["Date"]).sort_values('Date').copy()
data_Digital = data[data["Medium"] == "Digital"].sort_values('Date').copy()

###COMPARING

df_col_Film = compare_medium(data_Collage, data_Film, '_Collage', '_Film', direction='nearest')
df_col_dig  = compare_medium(data_Collage, data_Digital, '_Collage', '_digital', direction='nearest')
df_Film_dig = compare_medium(data_Film, data_Digital, '_Film', '_digital', direction = 'nearest')

# ###Ploting
# fig, ax = plt.subplots()
# ax.scatter(
#     df_Film_dig['Date'],
#     df_Film_dig['Delta_Pallete_Spread'],
#     )
# ax.scatter(
#     df_Film_dig['Date'],
#     df_Film_dig['Delta_Colour'],
#     alpha = 0.5
#     )
# ax.grid(True, alpha = 0.5)
# plt.show()
#export plots such that we should try comparing every medium
#Collage vs digital
directions = ['backward','nearest']
fig, (ax_back,ax_near) = plt.subplots(ncols=2,nrows=2,layout ='tight',
                                      figsize = (12,8))

versus_ = [
    ("Film", "Digital"),
    ("Collage", "Digital"),
    ("Collage", "Film"),
    ]

for target_, reference_ in versus_:

    target_df = data[data["Medium"] == target_].dropna(subset=["Date"]).sort_values('Date').copy()
    reference_df = data[data["Medium"] == reference_].dropna(subset=["Date"]).sort_values('Date').copy()

    for direction, ax in zip(directions,[ax_back,ax_near]):
        ax[0].clear()
        ax[1].clear()
        df_compared = compare_medium(target_df, reference_df, '_'+target_, '_'+reference_, direction=direction)
        ax[0].scatter(
            df_compared['Date'],
            df_compared['Delta_Colour'],
            # label = "Delta Colour" 
        )
        ax[1].scatter(
            df_compared['Date'],
            df_compared['Delta_Pallete_Spread'],
            # label = "Delta_Pallete" 
        )
        ax[0].legend()
        ax[1].legend()
        # _,ax =plt.subplots()
        ax[0].set_ylabel(r'$\Delta E$') #from german words Empfindung meaning sensation/feeling/impression
        ax[1].set_ylabel(r'$\Delta$ Pallete')
        ax[0].set_title(f'method is {direction}')
        ax[1].set_title(f'method is {direction}')
        for axis in [ax[0],ax[1]]:
            axis.xaxis.set_major_formatter(m.dates.DateFormatter('%Y-%m'))
            axis.tick_params(axis = 'x', rotation = 30)
            axis.grid(True, which = 'both', alpha = 0.5)
    fig.savefig(output_graph_dir / f'{target_}_vs_{reference_}', dpi = 300)
###NEED TO ADD CORRELATION STATS POLISH THE PLOTS