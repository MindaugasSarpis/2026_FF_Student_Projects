# 37_pmqs_zodynas.py - (1) nusisnekejimo zodynas, (2) atviri vs uzdari klausimai (pataisyta klasifikacija), (3) klaidu kandidatai (sarkazmas, ribiniai atvejai)
import sys, os, pathlib, re, numpy as np, pandas as pd, statsmodels.formula.api as smf, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from sklearn.feature_extraction.text import CountVectorizer
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from analizuoti import esme, vertinama
ROOT=pathlib.Path(__file__).resolve().parents[1]; OUT=ROOT/"data/processed/pmqs"; RES=ROOT/"results"
PM={"Thatcher":"conservative","Major":"conservative","Blair":"labour","Brown":"labour","Cameron":"conservative","May":"conservative"}
D=pd.read_csv(OUT/"PM_poros.csv",parse_dates=["data"]).merge(pd.read_csv(OUT/"PM_strategijos.csv"),on="qa_id")
D["klausimas"]=D.klausimas.fillna("").astype(str); D["atsakymas"]=D.atsakymas.fillna("").astype(str); D["zodziu"]=D.atsakymas.str.split().str.len()
D=D[~D.klausimas.str.contains("official engagements",case=False)&~D.atsakymas.str.contains(r"had meetings with ministerial colleagues|I have been asked to reply",case=False)&(D.zodziu.between(1,1000))]
S9=[c for c in ("Explicit","Implicit","Dodging","General","Deflection","Partial/half-answer","Declining to answer","Claims ignorance","Clarification") if c in D.columns]
D["strategija"]=D[S9].idxmax(1); D["nus"]=(D.strategija!="Explicit").astype(int); D["log_ilg"]=np.log(D.zodziu); D["diena"]=D.data.dt.date.astype(str)
def puse(r):
    p=str(r.kl_partija).lower(); mano=PM[r.premjeras]; opo="labour" if mano=="conservative" else "conservative"
    if p in ("nan","none","","<unknown>"): return "nezinoma"
    return "savi" if mano in p else ("opozicija" if opo in p else "kitos partijos")
D["puse"]=D.apply(puse,axis=1); V=D[D.klausimas.map(vertinama)].reset_index(drop=True)
R=["# PMQs: zodynas, klausimo tipas, klaidu kandidatai (TYRINEJAMOSIOS)\n"]
# 1. zodynas: kurie zodziai/frazes daznesni isisukinejimo atsakymuose nei tiesioginiuose
GR={"Keicia tema":["Dodging","Deflection"],"Bendrybes":["General","Implicit"],"Tiesioginis":["Explicit"]}
txt=V.atsakymas.str.replace(r"\[.*?\]"," ",regex=True).str.replace(r"\bhon\.?\b","hon",regex=True)
cv=CountVectorizer(ngram_range=(1,3),min_df=40,binary=True,token_pattern=r"(?u)\b[a-zA-Z][a-zA-Z'\-]+\b"); X=cv.fit_transform(txt); voc=np.array(cv.get_feature_names_out())
ZOD={}
for k,v in GR.items():
    a=V.strategija.isin(v).values; b=~a; pa=(np.asarray(X[a].sum(0)).ravel()+1)/(a.sum()+2); pb=(np.asarray(X[b].sum(0)).ravel()+1)/(b.sum()+2)
    lr=np.log2(pa/pb); n=np.asarray(X[a].sum(0)).ravel(); ok=n>=25; idx=[]
    for i in np.argsort(-np.where(ok,lr,-99)):
        if any(voc[i] in voc[j] or voc[j] in voc[i] for j in idx): continue
        idx.append(i)
        if len(idx)==20: break
    idx=np.array(idx)
    ZOD[k]=pd.DataFrame(dict(fraze=voc[idx],kartu_x=np.round(2**lr[idx],2),atsakymu=n[idx],dalis_grupeje=np.round(pa[idx]*100,1)))
    R+=[f"\n## 1. Zodynas: '{k}' (kiek kartu dazniau nei kitur, bent 25 atsakymuose)\n","```",ZOD[k].to_string(index=False),"```"]
R+=["Pastaba: tai zodziai, kurie budingi atsakymams, kuriuos ISRANKIS laiko isisukinejimu - tai rodo, i ka jis reaguoja, bet nera nepriklausoma patikra."]
# 2. klausimo tipas pagal paskutinio klausimo sakinio pirma zodi
def tipas(q):
    s=[x.strip() for x in re.split(r"(?<=[.?!])\s+",q) if x.strip().endswith("?")]
    if not s: return "be klaustuko"
    w=re.sub(r"^[^A-Za-z]+","",s[-1]).split(" ")[0].lower()
    if w in ("why","what","how","when","where","who","which","whom","whose"): return "atviras (kodel, kaip, kas...)"
    if w in ("will","would","does","do","did","is","are","was","were","can","could","should","has","have","had","may","might","shall","must"): return "uzdaras (ar...?)"
    return "kitas"
V["tipas"]=V.klausimas.map(tipas)
T=V.groupby("tipas").agg(klausimu=("nus","size"),nusisneka=("nus","mean"),keicia_tema=("strategija",lambda s:s.isin(GR["Keicia tema"]).mean()),bendrybes=("strategija",lambda s:s.isin(GR["Bendrybes"]).mean())).reset_index()
W=V[V.tipas.isin(["atviras (kodel, kaip, kas...)","uzdaras (ar...?)"])].copy(); W["atviras"]=W.tipas.str.startswith("atviras").astype(int)
m=smf.logit("nus~atviras+C(premjeras)+C(puse)+log_ilg",W).fit(disp=0,cov_type="cluster",cov_kwds={"groups":W.diena.astype("category").cat.codes})
R+=["\n## 2. Klausimo tipas (pagal paskutinio sakinio su '?' pirma zodi)\n","```",T.round(3).to_string(index=False),"```",
    f"Atviri vs uzdari (kontrole: premjeras, puse, ilgis): OR = {np.exp(m.params.atviras):.2f} [{np.exp(m.conf_int().loc['atviras',0]):.2f}; {np.exp(m.conf_int().loc['atviras',1]):.2f}], p = {m.pvalues.atviras:.2g}",
    f"Opozicijos uzdariems klausimams: {W[(W.atviras==0)&(W.puse=='opozicija')].nus.mean():.1%} nusisneka"]
# 3. klaidu kandidatai
K=V[V.klausimas.map(esme).str.split().str.len().between(8,45)&V.zodziu.between(8,60)]
sark=r"\b(?:Labour|Conservative|Opposition|his party|her party|their party|Leader of the Opposition|hon Gentleman's party)\b"
A=K[(K.strategija=="Explicit")&K.atsakymas.str.contains(sark)&(K.puse=="opozicija")].sort_values("Explicit",ascending=False).head(8)
B=K[(K.strategija!="Explicit")&K.atsakymas.str.match(r"^\s*(Yes|No)\b")].sort_values("Explicit").head(8)
C=K[K.strategija=="Clarification"].head(4)
def sp(x,ant):
    L=[f"\n### {ant}\n"]
    for _,r in x.iterrows(): L.append(f"[{r.data:%Y-%m-%d}] {r.premjeras} <- {r.klausejas} ({r.puse}) | {r.strategija}, p_Explicit {r.Explicit:.2f}\nK: {esme(r.klausimas)}\nA: {r.atsakymas}\n")
    return L
R+=["\n## 3. Klaidu kandidatai (perziureti akimis)"]+sp(A,"a) 'Tiesioginis', bet atsakymas puola opozicija (galimas sarkazmas / klaidingai tiesioginis)")+sp(B,"b) 'Nusisneka', nors atsakymas prasideda Yes/No (galimai klaidingai isisukinejimas)")+sp(C,"c) 'Prasymas patikslinti' (ne isisukinejimas, bet skaiciuojamas kaip NUSISNEKA)")
fig,ax=plt.subplots(1,2,figsize=(13,4.6))
for a,k,c in [(ax[0],"Keicia tema","tab:red"),(ax[1],"Bendrybes","tab:olive")]:
    z=ZOD[k].head(12).iloc[::-1]; a.barh(z.fraze,z.kartu_x,color=c); a.set_xlabel("kiek kartu dazniau nei kituose atsakymuose"); a.set_title(f"Zodziai, budingi: {k}")
plt.tight_layout(); plt.savefig(RES/"pmqs_zodynas.png",dpi=150)
(RES/"pmqs_zodynas.md").write_text("\n".join(R),encoding="utf-8"); print("\n".join(R)); print("\ngrafikas: results/pmqs_zodynas.png")