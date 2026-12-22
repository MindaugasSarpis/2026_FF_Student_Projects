# 36_pmqs_pavyzdziai.py - atrenka realius isisukinejimo ir tiesioginio atsakymo pavyzdzius pristatymui
import sys, os, pathlib, numpy as np, pandas as pd
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from analizuoti import esme, vertinama
ROOT=pathlib.Path(__file__).resolve().parents[1]; OUT=ROOT/"data/processed/pmqs"
PM={"Thatcher":"conservative","Major":"conservative","Blair":"labour","Brown":"labour","Cameron":"conservative","May":"conservative"}
D=pd.read_csv(OUT/"PM_poros.csv",parse_dates=["data"]).merge(pd.read_csv(OUT/"PM_strategijos.csv"),on="qa_id")
D["klausimas"]=D.klausimas.fillna("").astype(str); D["atsakymas"]=D.atsakymas.fillna("").astype(str)
D=D[~D.klausimas.str.contains("official engagements",case=False)&D.klausimas.map(vertinama)]
S9=[c for c in D.columns if c in ("Explicit","Implicit","Dodging","General","Deflection","Partial/half-answer","Declining to answer","Claims ignorance","Clarification")]
D["strategija"]=D[S9].idxmax(1); D["kz"]=D.klausimas.map(esme).str.split().str.len(); D["az"]=D.atsakymas.str.split().str.len()
op=lambda r:("labour" if PM[r.premjeras]=="conservative" else "conservative") in str(r.kl_partija).lower()
D["opoz"]=D.apply(op,axis=1); T=D[(D.kz.between(12,45))&(D.az.between(20,70))]
L=["# Kandidatai citatoms\n"]
for p in ["Brown","Thatcher","Blair","Cameron","Major"]:
    x=T[(T.premjeras==p)&T.opoz&(T.strategija!="Explicit")].sort_values("Explicit").head(3)
    L.append(f"\n## {p}: ryskiausi isisukinejimai opozicijai\n")
    for _,r in x.iterrows(): L.append(f"[{r.data:%Y-%m-%d}] {r.klausejas} ({r.kl_partija}) | strategija {r.strategija}, p_Explicit {r.Explicit:.2f}\nK: {esme(r.klausimas)}\nA: {r.atsakymas}\n")
L.append("\n## Kontrastui: ryskiausi TIESIOGINIAI atsakymai\n")
for _,r in T[T.strategija=="Explicit"].sort_values("Explicit",ascending=False).head(5).iterrows():
    L.append(f"[{r.data:%Y-%m-%d}] {r.premjeras} <- {r.klausejas} ({r.kl_partija}) | p_Explicit {r.Explicit:.2f}\nK: {esme(r.klausimas)}\nA: {r.atsakymas}\n")
(ROOT/"results/pmqs_pavyzdziai.md").write_text("\n".join(L),encoding="utf-8"); print("\n".join(L))