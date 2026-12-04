import pandas as pd
from Colour_collerator import Pallete_Variance, Delta_Colour
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import numpy as np
from pathlib import Path
import re
from sklearn.preprocessing import MinMaxScaler
from sklearn.manifold import TSNE
from scipy.stats import spearmanr
import shutil
 
output_graph_dir = Path(r'./Results/Plots')
read_me_path =  Path(r'./README.md')
presentation_path = Path(r'./Presentation.md')


def update_readme(readme_file: Path, results: pd.DataFrame):
    start_marker = "<!-- RESULTS_START -->"
    end_marker = "<!-- RESULTS_END -->"
    markdown_content = results.to_markdown(index = False)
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
results_dic = []
for target_, reference_ in versus_:

    target_df = data[data["Medium"] == target_].dropna(subset=["Date"]).sort_values('Date').copy()
    reference_df = data[data["Medium"] == reference_].dropna(subset=["Date"]).sort_values('Date').copy()
    for delta_time in [10,30,60]:
        for direction, ax in zip(directions,[ax_back,ax_near]):
            ax[0].clear()
            ax[1].clear()
            df_compared = compare_medium(target_df, reference_df, '_'+target_, '_'+reference_, direction=direction, tolerance=delta_time)
            rho_colour, p_colour = spearmanr(df_compared['Date'].astype('int64') // 10**9  ,df_compared['Delta_Colour']        , nan_policy= 'omit')
            rho_pallete, p_pallete = spearmanr(df_compared['Date'].astype('int64') // 10**9,df_compared['Delta_Pallete_Spread'], nan_policy= 'omit')
            results_dic.append({
                'Comparison': f'{target_} vs {reference_}',
                'Direction': direction,
                'Tolerance (days)': delta_time,
                # 'n': len(clean),
                r'$\rho_{\mathbf{colour}}$': f'{rho_colour:+.3g}',
                r'$p_{\mathbf{colour}}$': f'{p_colour:.3g}',
                r'$\rho_{\mathbf{pallete}}$': f'{rho_pallete:+.3g}',
                r'$p_{\mathbf{pallete}}$': f'{p_pallete:.3g}',
            })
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
results = pd.DataFrame(results_dic)
update_readme(readme_file=read_me_path,results=results)
update_readme(readme_file=presentation_path,results=results)
###NEED TO ADD CORRELATION STATS POLISH THE PLOTS
###VIBED SECTION COULDNT BE ARS*D
delta_times = np.arange(start=5, stop=120)
impact_delta_t = []
for direction in directions:
  for target_, reference_ in versus_:
    target_df = (
        data[data["Medium"] == target_]
        .dropna(subset=["Date"])
        .sort_values("Date")
        .copy()
    )
    reference_df = (
        data[data["Medium"] == reference_]
        .dropna(subset=["Date"])
        .sort_values("Date")
        .copy()
    )

    for delta_time in delta_times:
      df_compared = compare_medium(
          target_df,
          reference_df,
          f"_{target_}",
          f"_{reference_}",
          direction=direction,
          tolerance=int(delta_time),
      )
      date_sec = df_compared["Date"].astype("int64") // 10**9
      rho_colour, p_colour = spearmanr(
          date_sec, df_compared["Delta_Colour"], nan_policy="omit"
      )
      rho_pallete, p_pallete = spearmanr(
          date_sec, df_compared["Delta_Pallete_Spread"], nan_policy="omit"
      )

      impact_delta_t.append({
          "Comparison": f"{target_} vs {reference_}",
          "Direction": direction,
          "Tolerance (days)": int(delta_time),
          "rho_colour": rho_colour,
          "p_colour": p_colour,
          "rho_pallete": rho_pallete,
          "p_pallete": p_pallete,
      })

results_df = pd.DataFrame(impact_delta_t)
for comp, comp_df in results_df.groupby("Comparison", sort=False):
    fig, axes = plt.subplots(
        nrows=2, ncols=2, figsize=(12, 7), sharex=True, layout="tight"
    )
    fig.suptitle(f"{comp}", fontsize=13)

    for col_idx, direction in enumerate(directions):
        sub = comp_df[comp_df["Direction"] == direction].sort_values(
            "Tolerance (days)"
        )
        x = sub["Tolerance (days)"]

        ax_rho = axes[0, col_idx]
        ax_rho.plot(x, sub["rho_colour"], label=r"$\rho_{\mathrm{colour}}$")
        ax_rho.plot(x, sub["rho_pallete"], label=r"$\rho_{\mathrm{pallete}}$")
        ax_rho.axhline(0, color="gray", linestyle=":", linewidth=1)
        ax_rho.set_title(f"Direction: {direction}")
        ax_rho.set_ylabel(r"Spearman $\rho$")
        ax_rho.legend(loc="best")
        ax_rho.grid(True, alpha=0.3)

        ax_p = axes[1, col_idx]
        ax_p.plot(x, sub["p_colour"], label=r"$p_{\mathrm{colour}}$")
        ax_p.plot(x, sub["p_pallete"], label=r"$p_{\mathrm{pallete}}$")
        ax_p.axhline(
            0.05, color="red", linestyle="--", linewidth=1, label="p = 0.05"
        )
        ax_p.set_yscale("log")
        ax_p.set_xlabel("Tolerance (days)")
        ax_p.set_ylabel("p-value")
        ax_p.legend(loc="best")
        ax_p.grid(True, which="both", alpha=0.25)

    safe_comp = re.sub(r"[^\w\-]+", "_", str(comp)).strip("_")
    fig.savefig(
        output_graph_dir / f"Tolerance_variable_{safe_comp}.png",
        dpi=300,
    )
    plt.close(fig)

#UMAP PERSPECTIVE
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
    title = "Camera Make"
)
plt.savefig(output_graph_dir / "UMAP_Perspective.png", dpi = 300)
plt.close()
