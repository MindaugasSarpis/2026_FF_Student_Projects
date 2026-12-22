# 10 zingsnis: CLARITY / QEvasion mokymo rinkinys (Thomas et al. 2024, SemEval-2026 Task 6)
# 3756 klausimo-atsakymo poru is JAV prezidentu interviu, pazymetu pagal atsakymo aiskuma
# licencija CC BY-NC-ND 4.0: naudojam mokymui, bet I REPOZITORIJA NEDEDAM (data/external yra .gitignore)
import hashlib, pathlib
from datasets import load_dataset
ROOT=pathlib.Path(__file__).resolve().parents[1]; EXT=ROOT/"data"/"external"; EXT.mkdir(parents=True,exist_ok=True)
ds=load_dataset("ailsntua/QEvasion")
for split in ds:
    df=ds[split].to_pandas(); p=EXT/f"clarity_{split}.csv"; df.to_csv(p,index=False,encoding="utf-8")
    print(f"{split}: {len(df)} eiluciu -> {p.name}")
    print("  clarity_label:",df["clarity_label"].value_counts(dropna=False).to_dict())
    print("  sha256:",hashlib.sha256(p.read_bytes()).hexdigest()[:16])
print("\nStulpeliai:",list(df.columns))