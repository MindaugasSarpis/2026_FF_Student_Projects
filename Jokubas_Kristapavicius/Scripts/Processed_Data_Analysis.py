import pandas as pd
from Colour_collerator import Pallete_Variance, Delta_Colour
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import numpy as np
from pathlib import Path
import re
from sklearn.preprocessing import MinMaxScaler
from sklearn.manifold import TSNE
import shutil
from tqdm import tqdm
RNG = np.random.default_rng(19491001) 
output_graph_dir = Path(r'./Results/Plots')
read_me_path =  Path(r'./README.md')
presentation_path = Path(r'./Presentation.md')

def shuffler(df : pd.DataFrame, rng: np.random.Generator = RNG):
    # rng = np.random.default_rng()
    dom_col_variance = df[['Dominant_Colour_CIELAB', 'Pallete_Spread']].to_numpy()
    shuffled = rng.permutation(x = dom_col_variance, axis=0)
    df[['Dominant_Colour_CIELAB', 'Pallete_Spread']] = shuffled
    return df

def update_readme(readme_file: Path, results: dict[str,list[dict]]):
    start_marker = "<!-- RESULTS_START -->"
    end_marker = "<!-- RESULTS_END -->"
    sections =[]
    for direction, rows in results_dic.items():
        df = pd.DataFrame(rows)
        sections.append(f"### Method: `{direction}`\n\n{df.to_markdown(index=False)}")
    markdown_content = "\n\n".join(sections)
    block = f"\n{start_marker}\n{markdown_content}\n{end_marker}"


    text = readme_file.read_text(encoding="utf-8")
    pattern = re.compile(rf"{re.escape(start_marker)}.*?{re.escape(end_marker)}", re.DOTALL)

    if pattern.search(text):
        updated_text = pattern.sub(lambda _: block, text)
    # else:
    #     updated_text = text.rstrip() + f"\n\n##Correlation Results\n\n{block}\n"

    readme_file.write_text(updated_text, encoding="utf-8")



def compare_medium(df_target, df_reference, target_suffix, ref_suffix, direction = 'backward', tolerance = 60):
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
    tolerance = pd.Timedelta(str(int(tolerance)) + ' days')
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

# print(data.columns)
#seperate datframes by medium
data_Film = data[data["Medium"] == "Film"].sort_values('Date').copy()
data_Collage = data[data["Medium"] == "Collage"].dropna(subset=["Date"]).sort_values('Date').copy()
data_Digital = data[data["Medium"] == "Digital"].sort_values('Date').copy()

###COMPARING

df_col_Film = compare_medium(data_Collage, data_Film, '_Collage', '_Film', direction='nearest')
df_col_dig  = compare_medium(data_Collage, data_Digital, '_Collage', '_digital', direction='nearest')
df_Film_dig = compare_medium(data_Film, data_Digital, '_Film', '_digital', direction = 'nearest')

###PLOTing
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
    for delta_time in [10,30,60]:
        for direction, ax in zip(directions,[ax_back,ax_near]):
            ax[0].clear()
            ax[1].clear()
            df_compared = compare_medium(target_df, reference_df, '_'+target_, '_'+reference_, direction=direction, tolerance=delta_time)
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
            # ax[0].legend()
            # ax[1].legend()
            ax[0].set_ylim(0,100)
            ax[1].set_ylim(0,25)
            ax[0].set()
          
            # _,ax =plt.subplots()
            ax[0].set_ylabel(r'$\Delta E$') #from german words Empfindung meaning sensation/feeling/impression
            ax[1].set_ylabel(r'$\Delta$ Pallete')
            ax[0].set_title(f'method: {direction}')
            ax[1].set_title(f'method: {direction}')
            for axis in [ax[0],ax[1]]:
                axis.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
                axis.tick_params(axis = 'x', rotation = 30)
                axis.grid(True, which = 'both', alpha = 0.5)
            fig.savefig(output_graph_dir / f'{target_}_vs_{reference_}_tolerance_{delta_time}_days.png', dpi = 300)

plt.close(fig)
###NEED TO ADD CORRELATION STATS POLISH THE PLOTS
### IS THERE EVEN A LINK???
###Monte carlo approach
"""Lets take pictures data in delta E and pallete variance and randomly assign them to the existing dates multiple times
    """
fig, (ax_back,ax_near) = plt.subplots(ncols=2,nrows=2,layout ='tight',
                                      figsize = (12,8))

results_dic = {direction: [] for direction in directions}
for target_, reference_ in versus_:

    target_df = data[data["Medium"] == target_].dropna(subset=["Date"]).sort_values('Date').copy()
    reference_df = data[data["Medium"] == reference_].dropna(subset=["Date"]).sort_values('Date').copy()
    for delta_time in [10,30,60]:
        for direction, ax in zip(directions,[ax_back,ax_near]):
            ax[0].cla() -
            ax[1].cla()
            df_compared = compare_medium(target_df, reference_df, '_'+target_, '_'+reference_, direction=direction, tolerance=delta_time)
            shuffled_mean_E_pallet = []
            N = 1000 #monte carlo shuffles
            for n in tqdm(range(N)):
                target_copy = target_df.copy()
                reference_copy = reference_df.copy()
                target_copy = shuffler(target_copy)
                reference_copy = shuffler(reference_copy)
                df_compared_shuffle = compare_medium(target_copy, reference_copy, '_'+target_, '_'+reference_, direction=direction, tolerance=delta_time)
                means = df_compared_shuffle[['Delta_Colour', 'Delta_Pallete_Spread']].mean(axis = 0)
                shuffled_mean_E_pallet.append(means)
            shuffled_mean_E_pallet = np.array(shuffled_mean_E_pallet, dtype=float)
            means_E_pal = np.nanmean(shuffled_mean_E_pallet,axis = 0)
            std_error = np.nanstd(np.array(shuffled_mean_E_pallet,dtype='float'), axis=0,ddof = 1)

            sem_colour = df_compared['Delta_Colour'].std(ddof=1) / np.sqrt(df_compared['Delta_Colour'].notna().sum())
            sem_pallete = df_compared['Delta_Pallete_Spread'].std(ddof=1) / np.sqrt(df_compared['Delta_Pallete_Spread'].notna().sum())

            ax[0].scatter(np.arange(N),shuffled_mean_E_pallet[:,0], label = 'mean value', color = 'green', alpha = 0.8)
            ax[1].scatter(np.arange(N),shuffled_mean_E_pallet[:,1], label = 'mean value', color = 'green', alpha = 0.8)
            ax[0].hlines(means_E_pal[0], xmin = 0, xmax = N, label = 'final shuffled mean', color= 'red', )
            ax[0].hlines(means_E_pal[0]+ std_error[0] ,xmin = 0, xmax = N, color ='red', ls = '--',alpha = 0.8)
            ax[0].hlines(means_E_pal[0]- std_error[0] ,xmin = 0, xmax = N, color ='red', ls = '--',alpha = 0.8)

            ax[0].hlines(df_compared['Delta_Colour'].mean(),xmin = 0, xmax = N, label = 'original mean',color = 'blue')
            ax[0].hlines(df_compared['Delta_Colour'].mean() + sem_colour ,xmin = 0, xmax = N, color ='blue', ls = '--',alpha = 0.8)
            ax[0].hlines(df_compared['Delta_Colour'].mean() - sem_colour ,xmin = 0, xmax = N, color ='blue', ls = '--',alpha = 0.8)

            ax[1].hlines(means_E_pal[1], xmin = 0, xmax = N, label = 'final shuffled mean',color= 'red', )
            ax[1].hlines(means_E_pal[1]+ std_error[1] ,xmin = 0, xmax = N, color ='red', ls = '--',alpha = 0.8)
            ax[1].hlines(means_E_pal[1]- std_error[1] ,xmin = 0, xmax = N, color ='red', ls = '--',alpha = 0.8)
            ax[1].hlines(df_compared['Delta_Pallete_Spread'].mean(),xmin = 0, xmax = N, label = 'original mean',color = 'blue')
            ax[1].hlines(df_compared['Delta_Pallete_Spread'].mean() + sem_pallete ,xmin = 0, xmax = N, color ='blue', ls = '--',alpha = 0.8)
            ax[1].hlines(df_compared['Delta_Pallete_Spread'].mean() - sem_pallete ,xmin = 0, xmax = N, color ='blue', ls = '--',alpha = 0.8)

            ax[0].legend()
            ax[1].legend()
            ax[0].set_title(f'{direction}')
            ax[0].set_xlabel(r'$\mathrm{n^{th}}$ Monte Carlo sim.')
            ax[1].set_xlabel(r'$\mathrm{n^{th}}$ Monte Carlo sim.')
            ax[0].set_ylabel(r'$\mathrm{\bar{\Delta E}}$')
            ax[1].set_ylabel(r'$\mathrm{\bar{\Delta Pallete Spread}}$ ')
            ax[0].grid(True, alpha = 0.8)
            ax[1].grid(True, alpha = 0.8)
            results_dic[direction].append({
                'Comparison': f'{target_} vs {reference_}',
                'Tolerance (days)': delta_time,
                r'$\Delta E$ mean': fr"{df_compared['Delta_Colour'].mean():2g} $\pm$ {sem_colour:2g}",
                r'Shuffled $\Delta E$ mean':fr"{means_E_pal[0]:2g} $\pm$ {std_error[0]:2g}",
                r'Delta_Pallete Spread mean': fr"{df_compared['Delta_Pallete_Spread'].mean():2g} $\pm$ {sem_pallete:2g}",
                r'Shuffled pallete variance mean':fr"{means_E_pal[1]:2g} $\pm$ {std_error[1]:2g}",
            })
        fig.suptitle(f'{target_} vs {reference_}\ntolerance: {delta_time} days')
        fig.savefig(output_graph_dir / f"Monte_Carlo_{target_}_vs_{reference_}_tolerance_{delta_time}_days.png")

update_readme(readme_file=read_me_path,results=     results_dic)
update_readme(readme_file=presentation_path,results=results_dic)
#UMAP PERSPECTIVE
fig.clear()
exif_data_frame = data.copy()
LAB = np.array([np.array(x).flatten() for x in exif_data_frame["Dominant_Colour_CIELAB"]])
LAB_scaled = MinMaxScaler().fit_transform(LAB)
# pallete_variance_scalled = MinMaxScaler().fit_transform(exif_data_frame['Pallete_Spread'])
tsne_model = TSNE(n_components=2, perplexity=10, verbose = 1, random_state=21)
time_embedung = tsne_model.fit_transform(LAB_scaled)
exif_data_frame["Code"], camera_names = pd.factorize(exif_data_frame["Medium"])

scatter = plt.scatter(time_embedung[:,0],
            time_embedung[:,1],
            c = exif_data_frame["Code"]
            )
plt.legend(
    handles = scatter.legend_elements()[0],
    labels = list(camera_names),
    title = "Medium"
)
plt.savefig(output_graph_dir / "UMAP_Perspective.png", dpi = 300)
plt.close()
