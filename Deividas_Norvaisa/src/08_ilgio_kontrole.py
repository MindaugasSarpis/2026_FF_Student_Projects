# 8 zingsnis: ar NKA rodikliai sako ka nors daugiau nei atsakymo ilgis?
# 1) logistine regresija: nukrypo ~ log(ilgis)  vs  nukrypo ~ log(ilgis) + rodiklis, tiketinumu santykio testas
# 2) tas pats tik ilgiems atsakymams (>= 15 zodziu)
import pathlib, numpy as np, pandas as pd
from scipy import stats
from sklearn.linear_model import LogisticRegression
ROOT=pathlib.Path(__file__).resolve().parents[1]; RES=ROOT/"results"
R=pd.read_csv(RES/"nka_rodikliai.csv")
R["paruostas_pareiskimas"]=R.zodziu>1000   # skaitytas is anksto paruostas tekstas, ne spontaniskas atsakymas
print("Paruosti pareiskimai (>1000 zodziu, ismetami):",R.loc[R.paruostas_pareiskimas,"qa_id"].tolist())
R=R[~R.paruostas_pareiskimas].copy(); R["log_ilgis"]=np.log1p(R.zodziu)
ROD=["panasumas_spacy","raktazodziu_apreptis","nereiksm_dalis","uzpildai_100","nutraukimai_100","trigramu_kartojimas","stock_frazes","naujos_esybes_dalis","mes_dalis"]
print("\nSpearman koreliacija su log(ilgiu), visi atsakymai:"); print(R[ROD].corrwith(R.log_ilgis,method="spearman").round(2).to_string())

z=pd.read_csv(RES/"zymejimas.csv",sep=";",encoding="utf-8-sig",dtype={"mano_zyme":str})
V=R.merge(z[["qa_id","mano_zyme"]],on="qa_id"); V=V[V.mano_zyme.isin(["0","1"])].copy(); V["y"]=(V.mano_zyme=="1").astype(int)
def fit(X,y):
    m=LogisticRegression(C=1e6,max_iter=5000).fit(X,y); p=np.clip(m.predict_proba(X)[:,1],1e-9,1-1e-9)
    return np.sum(y*np.log(p)+(1-y)*np.log(1-p)),m.coef_[0][-1]
def holm(p):   # Holm pataisa daugkartiniams testams ("look-elsewhere" efektas)
    p=np.asarray(p); o=np.argsort(p); a=np.empty(len(p)); a[o]=np.minimum(1,np.maximum.accumulate((len(p)-np.arange(len(p)))*p[o])); return a
def testai(D):
    eil=[]
    for r in ROD:
        d=D.dropna(subset=[r])
        if d.y.nunique()<2 or d[r].nunique()<2: continue
        X=d[["log_ilgis",r]].copy(); X[r]=(X[r]-X[r].mean())/(X[r].std() or 1)   # standartizuotas rodiklis
        l0,_=fit(d[["log_ilgis"]],d.y); l1,b=fit(X,d.y); eil.append((r,b,stats.chi2.sf(2*(l1-l0),1)))
    T=pd.DataFrame(eil,columns=["rodiklis","koef_std","p"]); T["p_Holm"]=holm(T.p); return T
def analize(D,pavad,N0=200):
    print(f"\n=== {pavad}: n={len(D)}, nukrypo={D.y.sum()} ===")
    T=testai(D)
    print("  koef_std > 0: didesne rodiklio reiksme -> didesne 'nukrypo' tikimybe, esant tam paciam ilgiui")
    print(T.round(3).to_string(index=False))
    # nulinis testas: sumaisom zymes ir ziurim, kaip daznai bent vienas rodiklis "reiksmingas" vien atsitiktinai
    rng=np.random.default_rng(80085); k=0
    for _ in range(N0): k+=testai(D.assign(y=rng.permutation(D.y.values))).p_Holm.min()<0.05
    print(f"  Nulinis testas: su sumaisytomis zymemis bent vienas rodiklis p_Holm<0.05 {k}/{N0} kartu ({k/N0:.1%})")
analize(V,"Visi pazymeti atsakymai (kontroliuojant ilgi)")
analize(V[V.zodziu>=15],"Tik ilgi atsakymai (>=15 zodziu)")
print("\nPastaba: tos pacios poros, pagal kurias rodikliai tikrinti 7 zingsnyje -> rezultatai zvalgomieji")