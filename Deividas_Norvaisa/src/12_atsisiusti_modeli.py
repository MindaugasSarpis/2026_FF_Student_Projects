# 12 zingsnis: atsisiuncia projekte naudota modeli clarity_v2 (RoBERTa-base, apmokytas su QEvasion, 9 strategijos) is Hugging Face
# su siuo modeliu gauti visi pateikti rezultatai; 12_apmokyti_modeli.py leidzia ji apmokyti is naujo, bet rezultatai gali skirtis
import pathlib
from huggingface_hub import snapshot_download
ROOT=pathlib.Path(__file__).resolve().parents[1]; OUT=ROOT/"models"/"clarity_v2"
snapshot_download("edizfer/clarity_v2",local_dir=str(OUT)); print("modelis atsisiustas:",OUT)