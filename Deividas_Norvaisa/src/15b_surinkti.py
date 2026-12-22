# 15b zingsnis: surenka Google Forms atsakymus (CSV) + paties zymes ir parodo zymetoju sutarima
# Formu CSV atsisiusk i results\formos\atsakymai\ (Atsakymai -> trys taskai -> Atsisiusti atsakymus .csv)
import re, json, pathlib, itertools, zipfile, pandas as pd
from sklearn.metrics import cohen_kappa_score
ROOT=pathlib.Path(__file__).resolve().parents[1]; FD=ROOT/"results"/"formos"; AD=FD/"atsakymai"; AD.mkdir(exist_ok=True)
ATS=json.load(open(FD/"atsakymu_variantai.json",encoding="utf-8"))
KOD=["Explicit","Implicit","General","Partial/half-answer","Dodging","Deflection","Claims ignorance","Declining to answer","Clarification","nevertinama"]
M=dict(zip(ATS,KOD)); EV2CL={"Explicit":"Clear Reply","Claims ignorance":"Clear Non-Reply","Declining to answer":"Clear Non-Reply","Clarification":"Clear Non-Reply"}
for zf in AD.glob("*.zip"): zipfile.ZipFile(zf).extractall(AD)   # Google kartais duoda zip
R=[]
for f in AD.glob("*.csv"):
    d=pd.read_csv(f,dtype=str); vard=[c for c in d.columns if c.startswith("Tavo vardas")][0]
    for _,r in d.iterrows():
        for c in d.columns:
            m=re.search(r"\[ID (\d+)\]",c)
            if m and isinstance(r[c],str) and r[c] in M: R.append(dict(zymetojas=r[vard].strip(),qa_id=m.group(1),zyme=M[r[c]],failas=f.name))
sav=pd.read_csv(ROOT/"results"/"zymejimas_clarity.csv",sep=";",encoding="utf-8-sig",dtype=str).fillna("")
R+= [dict(zymetojas="autorius",qa_id=r.qa_id,zyme=r.zyme,failas="15_zymeti_clarity") for r in sav.itertuples() if r.zyme]
if not R: raise SystemExit("Zymiu nerasta: idek formu CSV i results\\formos\\atsakymai\\")
Z=pd.DataFrame(R).drop_duplicates(["zymetojas","qa_id"],keep="last"); Z.to_csv(ROOT/"results"/"zymes_visu.csv",index=False)
print(f"Zymiu: {len(Z)} | zymetoju: {Z.zymetojas.nunique()} | poru su >=2 zymem: {(Z.groupby('qa_id').size()>=2).sum()} is {Z.qa_id.nunique()}\n")
print(Z.groupby("zymetojas").size().rename("zymiu").to_string(),"\n")
W=Z[Z.zyme!="nevertinama"].pivot(index="qa_id",columns="zymetojas",values="zyme"); sl=lambda s:s.map(lambda x:EV2CL.get(x,"Ambivalent"))
print("Zymetoju poru sutarimas (tik abiems vertinamos poros):")
for a,b in itertools.combinations(W.columns,2):
    x=W[[a,b]].dropna()
    if len(x)>=10: print(f"  {a} ~ {b}: n={len(x)}, sutampa {(x[a]==x[b]).mean():.0%}, kapa 9 klasems {cohen_kappa_score(x[a],x[b]):.2f}, kapa 3 klasems {cohen_kappa_score(sl(x[a]),sl(x[b])):.2f}")