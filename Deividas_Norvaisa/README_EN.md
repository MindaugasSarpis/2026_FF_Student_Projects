# Does the Prime Minister answer the question? Measuring evasion at UK Prime Minister's Questions, 1979–2016

**Author:** Deividas Norvaiša, Vilnius University, Faculty of Mathematics and Informatics, Data Science

*Lietuviška versija: [README.md](README.md)*

## 1. Research question and summary

The goal of the project is a tool that takes any transcript (question–answer pairs) and estimates what share of the answers are **not direct**: speaking in generalities, changing the subject, claiming not to know, or refusing to answer. The tool is validated against human judgements and then applied to the question: **which British Prime Minister evades questions most at Prime Minister's Questions (PMQs)?**

The tool is a RoBERTa language model fine-tuned on the public QEvasion (CLARITY) dataset. For every answer the model predicts one of 9 answer strategies. The measure **EVASIVE** means that the predicted strategy is not `Explicit` (a direct answer).

## 2. Data

The data are **not committed** to the repository: they are either too large or their licences do not allow redistribution. All data are downloaded by the scripts.

| Data | Source | How it is obtained |
|---|---|---|
| Model training data | Hugging Face [`ailsntua/QEvasion`](https://huggingface.co/datasets/ailsntua/QEvasion), licence CC BY-NC-ND 4.0 | automatically, `src/12_apmokyti_modeli.py` (only needed to retrain the model) |
| Fine-tuned model used for all results | Hugging Face [`edizfer/clarity_v2`](https://huggingface.co/edizfer/clarity_v2) | automatically, `src/12_atsisiusti_modeli.py` |
| UK Prime Minister's Questions 1979–2016 | Cornell ConvoKit [`parliament-corpus`](https://convokit.cornell.edu/documentation/parliament.html) (Hansard) | automatically, `src/33_pmqs.py` (downloads a ~370 MB archive that takes ~3.1 GB unpacked in `~/.convokit`; check your free disk space) |
| B. Johnson hearings (for the human validation) | Public transcripts of the UK Parliament and the UK COVID-19 Inquiry | automatically, `src/01_atsisiusti.py` |
| Human labels (107 answers, 7 annotators) | collected with Google Forms | **included**: `results/zymes_visu.csv` (annotator names replaced with Z1–Z6) |

## 3. How to run

Run all commands from this folder (`Deividas_Norvaisa/`). All paths are relative.

### 3.1. Environment

Python 3.11 is required. An NVIDIA GPU makes the model step much faster, but it also runs on a CPU.

```
conda create -n nusisnekejimas python=3.11 -y
conda activate nusisnekejimas
pip install torch==2.14.1 --index-url https://download.pytorch.org/whl/cu126
pip install -r requirements.txt
python -m spacy download en_core_web_md
```

Without an NVIDIA GPU (e.g. on a Mac), skip the line with `--index-url`; `torch` is then installed from `requirements.txt`.

### 3.2. Main analysis (required, run in this order)

| No. | Command | What it does | Time (RTX 2060) |
|---|---|---|---|
| 1 | `python src/12_atsisiusti_modeli.py` | downloads the model used in the project from [Hugging Face](https://huggingface.co/edizfer/clarity_v2) into `models/clarity_v2` | ~2 min |
| 2 | `python src/33_pmqs.py` | PMQs data, model predictions, tests of predictions 1 and 2 | ~3 min |
| 3 | `python src/34_pmqs_izvalgos.py` | questioner side, duels, topics, time | <1 min |
| 4 | `python src/35_pmqs_izvalgos2.py` | “honeymoon”, financial crisis, elections, session order, tone, style | <1 min |
| 5 | `python src/36_pmqs_pavyzdziai.py` | example quotes | <1 min |
| 6 | `python src/37_pmqs_zodynas.py` | vocabulary, open vs closed questions, error examples | <1 min |

### 3.3. Validation against human judgements (run in this order)

| No. | Command | What it does |
|---|---|---|
| 7 | `python src/01_atsisiusti.py` | downloads the Johnson hearing transcripts |
| 8 | `python src/02_skaidyti.py` | splits them into question–answer pairs |
| 9 | `python src/analizuoti.py data/processed/qa_poros.csv --vardas Johnson` | applies the tool |
| 10 | `python src/17_ivertinti.py autorius_1 autorius` | model–human agreement |
| 11 | `python src/17b_nka_patikra.py` | check of the additional NLP indicators |
| 12 | `python src/17c_ar_daugiau_nei_ilgis.py` | does the model know more than answer length? |

### 3.4. Presentation

`pristatymas/pristatymas.pdf` is already compiled. To compile it again you need [Tectonic](https://tectonic-typesetting.github.io/) (`conda install -c conda-forge tectonic`):
```
cd pristatymas
tectonic pristatymas.tex
```

### 3.5. Additional analyses (optional)

These scripts download data from websites that may change over time. Their results are already in `results/`:
- `src/18–19`: UK COVID-19 Inquiry witnesses, politicians vs scientists;
- `src/20–23`: control groups (Howard interview, NASA, inquiry witnesses, CNBC interviews);
- `src/25*`: check against SubjECTive-QA (requires a Hugging Face account and accepting the dataset's terms);
- `src/26–31`: S&P 500 earnings calls and share prices.

Scripts `03–08`, `10–11` and `13–16` are earlier stages of the project: the first Johnson analysis, a baseline model and preparation of the annotation forms.

### Note on reproducibility

All results were obtained with the model `edizfer/clarity_v2` (step 1). The script `src/12_apmokyti_modeli.py` retrains the model from the public QEvasion data, but such a model gives different absolute percentages (about 20 percentage points lower). The main conclusions still hold: the opposition gets less direct answers (OR 2.3), Prime Ministers differ significantly, and Brown evades most often. On the held-out QEvasion test set (308 pairs that neither model saw during training), the model used agrees with humans better (κ = 0.31) than the retrained one (κ = 0.27).

## 4. Results

Presentation: [`pristatymas/pristatymas.pdf`](pristatymas/pristatymas.pdf)

**Validation of the tool** ([`results/ivertinimas.md`](results/ivertinimas.md)):
- 7 people rated 107 answers. The model agrees with humans at least as well as humans agree with each other (Cohen's κ: model–human 0.37, human–human 0.26).

**PMQs 1979–2016** (20,111 questions and answers, 1,605 sitting days; [`results/pmqs_rezultatai.md`](results/pmqs_rezultatai.md), [`results/pmqs.png`](results/pmqs.png)):

| Prime Minister | Share of evasive answers |
|---|---|
| Brown (2007–2010) | 90 % |
| May (2016, only 11 sittings) | 87 % |
| Cameron (2010–2016) | 85 % |
| Thatcher (1979–1990) | 79 % |
| Blair (1997–2007) | 78 % |
| Major (1990–1997) | 76 % |

- **The opposition gets less direct answers than the PM's own party** (87 % vs 76 %), and this holds for all 6 Prime Ministers. The prediction was written down before the analysis: [`results/preregistracija_pmqs.md`](results/preregistracija_pmqs.md).
- Open questions (“Why…?”) get no direct answer 92 % of the time, closed questions (“Will…?”) 77 % ([`results/pmqs_zodynas.md`](results/pmqs_zodynas.md)).
- Out of 14 topics, only the economy and taxes stand out reliably ([`results/pmqs_izvalgos.md`](results/pmqs_izvalgos.md), [`results/pmqs_izvalgos.png`](results/pmqs_izvalgos.png)).
- Answers are vaguer late in the session and to hostile opposition questions. Brown's high level was not caused by the 2008 financial crisis ([`results/pmqs_izvalgos2.md`](results/pmqs_izvalgos2.md)).
- Timeline: [`results/pmqs_laikas.png`](results/pmqs_laikas.png). Style: [`results/pmqs_stilius.png`](results/pmqs_stilius.png).

**Limitations:**
- Prime Minister and period overlap, so part of the differences may be due to the period.
- The party is unknown for 26 % of questioners.
- Hansard transcripts are edited.
- The model was trained on interviews, not on parliamentary debates.
- The analyses of topics, session order and question type are exploratory, i.e. not pre-registered.

Result files, script names and the presentation are in Lithuanian.
