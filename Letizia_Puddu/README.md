# Υ(nS) production in Pb–Pb collisions at √s_NN = 5.36 TeV with LHCb

## 1. Set up the environment

Open a terminal in the `Letizia_Puddu` folder, where this README is located. You need Conda. If you are starting from scratch, you can install it with [Miniforge](https://github.com/conda-forge/miniforge#install).

Run this command once to create `cern_env`. It installs Python, ROOT (including PyROOT and RooFit), and the Google Drive downloader.

```bash
conda env create -f environment.yml
```

If you **already have** `cern_env`, use `conda env update -n cern_env -f environment.yml` to add any missing dependencies.

If you use VS Code, open the `Letizia_Puddu` folder, run **Python: Select Interpreter** from the Command Palette, and choose `cern_env`.

## 2. Run the analysis

```bash
conda activate cern_env
python src/download_data.py
python src/fitmass.py
```

The first script downloads the data and simulation samples (about 597 MB) into `data/`. It verifies their checksums and reuses valid local copies. The fit reads the data sample. [Samples on Google Drive](https://drive.google.com/drive/folders/1K9I33wll4jbsyhfssnait1_3vphh-Wx1)

## 3. View the results

Open `results/fitmass.pdf` for the mass spectrum and pulls. The nominal fit uses a Crystal Ball function plus a Gaussian for each peak and an exponential background. The reference yield in `results/result.txt` is **453 ± 46** Υ(1S) candidates.

The project includes four reference fits and `results/systematics.txt`. Rerunning a script replaces its own outputs. Copy them first if you need to keep the original files.

## 4. What each script does

Run the commands below from the project root (the folder containing this README) after activating `cern_env`. The fit and variable plots read the samples in `data/`. The scan scripts plot numerical results already stored in their source files, so they do not need to open the ROOT samples.

| File in `src/` | What it does | Output |
| --- | --- | --- |
| `download_data.py` | Downloads the 2025 Pb–Pb data and Υ(1S) simulation samples from Google Drive. Checks their SHA-256 hashes and reuses valid local copies. Run this before the fits or variable comparisons if `data/` is empty. | Two `.root` files in `data/` |
| `variables.py` | Compares variables from real collision data with the corresponding variables from the simulation. | Ten comparison PDFs in `results/` |
| `fitmass.py` | Runs the nominal invariant-mass fit for Υ(1S), Υ(2S) and Υ(3S). It uses a Crystal Ball plus Gaussian signal shape and an exponential background, then calculates yields, yield ratios and fit diagnostics. | `results/fitmass.pdf` and `results/result.txt` |
| `fitmass_2CB.py` | Repeats the mass fit with two Crystal Ball functions per signal peak, with the second width fixed to twice the first. It provides the signal-model variation used for the systematic study. | `results/fitmass_2CB.pdf` and `results/result_2CB.txt` |
| `fitmass_CB.py` | Repeats the mass fit with one Crystal Ball function per signal peak and an exponential background. It provides another signal-shape comparison. | `results/fitmass_CB.pdf` and `results/result_CB.txt` |
| `fitmass_chebychev.py` | Repeats the nominal signal fit with a Chebyshev-polynomial background. It provides the background-model variation used for the systematic study. | `results/fitmass_chebychev.pdf` and `results/result_chebychev.txt` |
| `ratio_systematics.py` | Calculates the 2S/1S and 3S/1S yield ratios for the nominal fit and the signal- and background-model variations, then prints the corresponding systematic uncertainties. | `results/systematics.txt` |
| `ratio_plot.py` | Runs `ratio_systematics.py` under the earlier command name. | `results/systematics.txt` |
| `scan_without_cut.py` | Plots the tabulated signal significance against muon PIDMU and transverse-momentum selections without an `nFTClusters` cut. It also writes a table. | `results/scan_without_cut/` |
| `scan_with_cut.py` | Plots the tabulated signal significance and Υ(1S) yield against the same selections with `nFTClusters < 30000`. It also writes a table. | `results/scan_with_cut/` |
| `scan_with_cut_probnn.py` | Plots the tabulated significance and signal yields against the muon PROBNNMU threshold for different PIDMU and transverse-momentum selections, with `nFTClusters < 30000` and linear axes. | `results/scan_with_cut_probnn/` |
| `scan_with_cut_probnn_log.py` | Plots the same tabulated study with `nFTClusters < 30000`, logarithmic vertical axes and adds summary tables for each PIDMU and transverse-momentum selection. | `results/scan_with_cut_probnn_log/` |
| `lhcbstyle.C` | Defines optional ROOT plot styling in a C++ macro. It is not a standalone analysis command in this project. | No output by itself |

For example, run `python src/scan_with_cut.py` to generate the selection plots. Each scan creates its own subfolder inside the project-root `results/` directory, even when launched from another working directory.

If you rerun a fit, it replaces that fit's PDF and text file. `ratio_systematics.py` does not read the fit text files automatically. Update its stored yields and uncertainties if you want its plots and systematics to reflect a new fit.

## 5. Where the numbers in the ratio and scan plots come from

`ratio_plot.py` is a compatibility entry point for `ratio_systematics.py`. Both commands use the same numerical values written directly in `ratio_systematics.py`. These values correspond to the following fit results included in `results/`:

| Values in `ratio_systematics.py` | Fit configuration | Reference result |
| --- | --- | --- |
| `n1_nom`, `n2_nom`, `n3_nom` and their errors | Nominal signal: one Crystal Ball plus one Gaussian for each Υ state. Exponential background. | `results/result.txt` from `fitmass.py` |
| `n1_sig`, `n2_sig`, `n3_sig` and their errors | Signal variation: two Crystal Ball functions for each state, with the second width fixed to twice the first. Exponential background. | `results/result_2CB.txt` from `fitmass_2CB.py` |
| `n1_bkg`, `n2_bkg`, `n3_bkg` and their errors | Background variation: nominal Crystal Ball plus Gaussian signals, with a Chebyshev-polynomial background. | `results/result_chebychev.txt` from `fitmass_chebychev.py` |

All three fits use the same event selection: `mum_PIDMU > 0`, `mup_PIDMU > 0`, `mum_PROBNNMU > 0.99`, `mup_PROBNNMU > 0.99`, `mum_PT > 1000 MeV/c`, `mup_PT > 1000 MeV/c`, `Ups_PT > 300 MeV/c` and `nFTClusters < 30000`. The single-Crystal-Ball fit in `fitmass_CB.py` is a separate comparison and is not used by `ratio_systematics.py`. The pp, pO, OO and pPb ratios plotted alongside PbPb are also constants in that script. Their source fit configurations are not documented there.

The four `scan_*.py` scripts contain numbers transcribed by hand from the text results of repeated fits at different selection cuts. For these initial selection studies, the fit used the nominal signal model (one Crystal Ball plus one Gaussian for each Υ state) with an exponential background. Each run produced yields, backgrounds and significances; the values relevant to each scan were copied into arrays in its script. Running a scan plots those stored values and does not rerun the mass fit or read the original result files. The starting selection used muon PIDMU, muon transverse momentum and Υ transverse momentum requirements. The stored scan grids vary PIDMU and muon transverse momentum; they do not record a separate grid for the Υ threshold. The fit selections and values stored in each script are:

| Scan script | Recorded selection settings | Stored results |
| --- | --- | --- |
| `scan_without_cut.py` | Varies the muon PIDMU threshold from 0 to 5 and the muon `pT` threshold from 700 to 1500 MeV/c. No `nFTClusters < 30000` requirement. | Υ(1S) significance and background for each selection. |
| `scan_with_cut.py` | Uses the same PIDMU and `pT` grids, with `nFTClusters < 30000`. | Yields, significances and background for each selection. |
| `scan_with_cut_probnn.py` | Starts from the `scan_with_cut.py` selection with `nFTClusters < 30000` and additionally varies PROBNNMU. Uses PIDMU thresholds from 0 to 3, muon `pT` thresholds of 800, 900 and 1000 MeV/c, and PROBNNMU thresholds from 0.95 to 0.99 for both muons. | Three-state yields and significances, shown with linear axes. |
| `scan_with_cut_probnn_log.py` | Uses the same threshold grid as `scan_with_cut_probnn.py`. | The same three-state results, shown with logarithmic axes and tables. |

The scan arrays came from repeated nominal-model fits, as described above. The two PROBNNMU scans also used `nFTClusters < 30000` in those fits, in addition to the PROBNNMU requirement. The individual text result files for every scan point are not included here, so the arrays cannot be regenerated directly from the current single `results/result.txt`. The scripts do not retain all fit parameter ranges or every cut used in the original runs.

**If ROOT reports that the C++ header `new` is missing**, open a fresh terminal in this folder and run `conda activate cern_env`. Check the interpreter with `python -c "import sys; print(sys.executable)"`. Its path should contain `cern_env`.