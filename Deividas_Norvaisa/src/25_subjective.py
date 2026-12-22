# 25 zingsnis: isorine patikra su zmoniu zymemis kitoje srityje - SubjECTive-QA (Pardawala ir kt., NeurIPS 2024, CC BY 4.0)
# 2 747 klausimo-atsakymo poros is imoniu rezultatu pristatymu (earnings calls); kiekviena pora 3 zmoniu ivertinta 0-2 skale
# pozymiais RELEVANT (ar atsakymas susijes su klausimu) ir CLEAR (ar aiskus). Isvestis: data/external/subjective/SubjQA.csv -> analizuoti.py
import pathlib, pandas as pd
from datasets import load_dataset
ROOT=pathlib.Path(__file__).resolve().parents[1]; OUT=ROOT/"data"/"external"/"subjective"; OUT.mkdir(parents=True,exist_ok=True)
ds=load_dataset("gtfintechlab/SubjECTive-QA","5768")   # konfiguracija = padalijimo seklos numeris; visos dalys vis tiek sujungiamos
D=pd.concat([ds[s].to_pandas().assign(dalis=s) for s in ds],ignore_index=True)
print("Dalys:",{s:len(ds[s]) for s in ds},"| stulpeliai:",list(D.columns))
D=D.drop_duplicates(["QUESTION","ANSWER"]).reset_index(drop=True)
X=pd.DataFrame(dict(qa_id=range(len(D)),sesija="SubjECTive-QA",klausejas=D.ASKER,klausimas=D.QUESTION,atsakymas=D.ANSWER,
                    RELEVANT=D.RELEVANT,CLEAR=D.CLEAR,SPECIFIC=D.SPECIFIC,imone=D.COMPANYNAME+" "+D.YEAR.astype(str)+" "+D.QUARTER))
X.to_csv(OUT/"SubjQA.csv",index=False,encoding="utf-8")
print(f"Poru: {len(X)}\nRELEVANT: {X.RELEVANT.value_counts().sort_index().to_dict()} | CLEAR: {X.CLEAR.value_counts().sort_index().to_dict()}")
print("Toliau: python src\\analizuoti.py data\\external\\subjective\\SubjQA.csv --vardas SubjQA")