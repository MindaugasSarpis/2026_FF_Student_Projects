# 14 zingsnis: validacijos imtis zymejimui pagal CLARITY schema (9 strategijos)
# = 47 jau zymetos poros (perkoduojamos) + 60 nauju atsitiktiniu poru, sluoksniuota pagal sesija
# AKLAS failas: jokiu modelio spejimu. Paleisti TIK VIENA KARTA (kitaip perrasys zymes)
import pathlib, numpy as np, pandas as pd
ROOT=pathlib.Path(__file__).resolve().parents[1]; RES=ROOT/"results"; F=RES/"zymejimas_clarity.csv"
if F.exists(): raise SystemExit(f"{F.name} jau yra - nieko nedarau, kad neprarastum zymiu")
# imama is irankio isvesties: tie patys vienetai, kuriuos vertino modelis (sujungti pertraukti klausimai), ir visos poros, kad patikrintume ir filtra
qa=pd.read_csv(RES/"profiliai"/"Johnson_atsakymai.csv")
sen=pd.read_csv(RES/"zymejimas.csv",sep=";",encoding="utf-8-sig",dtype={"mano_zyme":str})
senos=sen[sen.mano_zyme.isin(["0","1"])].qa_id
liko=qa[~qa.qa_id.isin(sen.qa_id)]
nauji=pd.concat([g.sample(20,random_state=80085) for _,g in liko.groupby("sesija")])   # po 20 is kiekvienos sesijos
I=pd.concat([qa[qa.qa_id.isin(senos)].assign(kilme="sena"),nauji.assign(kilme="nauja")]).sample(frac=1,random_state=1)
I[["qa_id","kilme"]].to_csv(RES/"zymejimas_clarity_kilme.csv",index=False)
z=I[["qa_id","sesija","klausimas","atsakymas"]].copy(); z["zyme"]=""; z["komentaras"]=""
z.to_csv(F,index=False,sep=";",encoding="utf-8-sig")
print(f"Sukurta {F.name}: {len(z)} poru ({len(senos)} senu + {len(nauji)} nauju). Zymeti: python src\\15_zymeti_clarity.py")