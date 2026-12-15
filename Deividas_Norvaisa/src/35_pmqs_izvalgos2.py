# 35_pmqs_izvalgos2.py - dar izvalgos is PMQs (TYRINEJAMOSIOS): medaus menuo, finansu krize, rinkimai, posedzio eiga, priesiski zodziai, ignoruojami parlamentarai, stilius
import sys, os, pathlib, re, numpy as np, pandas as pd, statsmodels.formula.api as smf, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from statsmodels.stats.multitest import multipletests
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from analizuoti import esme, vertinama
ROOT=pathlib.Path(__file__).resolve().parents[1]; OUT=ROOT/"data/processed/pmqs"; RES=ROOT/"results"
PM={"Thatcher":("1979-05-04","1990-11-28","conservative"),"Major":("1990-11-28","1997-05-02","conservative"),"Blair":("1997-05-02","2007-06-27","labour"),
    "Brown":("2007-06-27","2010-05-11","labour"),"Cameron":("2010-05-11","2016-07-13","conservative"),"May":("2016-07-13","2019-07-24","conservative")}
RINK=["1983-06-09","1987-06-11","1992-04-09","1997-05-01","2001-06-07","2005-05-05","2010-05-06","2015-05-07"]
D=pd.read_csv(OUT/"PM_poros.csv",parse_dates=["data"]); D["eil"]=np.arange(len(D)); P=pd.read_csv(OUT/"PM_strategijos.csv")
D["klausimas"]=D.klausimas.fillna("").astype(str); D["atsakymas"]=D.atsakymas.fillna("").astype(str); D["zodziu"]=D.atsakymas.str.split().str.len()
eng=D.klausimas.str.contains("official engagements",case=False)|D.atsakymas.str.contains(r"had meetings with ministerial colleagues|I have been asked to reply",case=False)
D=D[~eng&(D.zodziu>=1)&(D.zodziu<=1000)].reset_index(drop=True); D=D.merge(P,on="qa_id"); S9=[c for c in P.columns if c!="qa_id"]
D["strategija"]=D[S9].idxmax(1); D["nus"]=(D.strategija!="Explicit").astype(int); D["log_ilg"]=np.log(D.zodziu); D["diena"]=D.data.dt.date.astype(str)
def puse(r):
    p=str(r.kl_partija).lower(); mano=PM[r.premjeras][2]; opo="labour" if mano=="conservative" else "conservative"
    if p in ("nan","none","","<unknown>"): return "nezinoma"
    return "savi" if mano in p else ("opozicija" if opo in p else "kitos partijos")
D["puse"]=D.apply(puse,axis=1); V=D[D.klausimas.map(vertinama)].sort_values("eil").reset_index(drop=True)
gr=lambda X:{"groups":X.diena.astype("category").cat.codes}; KT="+C(premjeras)+C(puse)+log_ilg"
def orr(f,X,k):
    m=smf.logit(f,X).fit(disp=0,cov_type="cluster",cov_kwds=gr(X)); c=m.conf_int().loc[k]; return np.exp(m.params[k]),np.exp(c[0]),np.exp(c[1]),m.pvalues[k]
R=["# PMQs: dar izvalgos (TYRINEJAMOSIOS, neregistruotos)\n",f"Vertinamu poru: {len(V)}. Visur kontroliuojama: premjeras, klausejo puse, atsakymo ilgis; SE klasterizuotos pagal posedzio diena.\n"]; TS=[]
# 1. medaus menuo: pirmi 6 men. kiekvieno premjero
V["pradzia"]=V.apply(lambda r:(r.data-pd.Timestamp(PM[r.premjeras][0])).days,axis=1); V["medaus"]=(V.pradzia<183).astype(int)
o=orr("nus~medaus"+KT,V,"medaus"); TS.append(("Medaus menuo (pirmi 6 men.)",)+o)
R+=["## 1. Medaus menuo: pirmi 6 kadencijos menesiai\n",f"OR = {o[0]:.2f} [{o[1]:.2f}; {o[2]:.2f}], p = {o[3]:.2g}"]+[f"- {p}: pirmi 6 men. {V[(V.premjeras==p)&(V.medaus==1)].nus.mean():.1%} (n={((V.premjeras==p)&(V.medaus==1)).sum()}), veliau {V[(V.premjeras==p)&(V.medaus==0)].nus.mean():.1%}" for p in PM if p!="May"]
# 2. Brown: pries ir po Lehman Brothers zlugimo
B=V[V.premjeras=="Brown"].copy(); B["po_krizes"]=(B.data>="2008-09-15").astype(int)
ob=orr("nus~po_krizes+C(puse)+log_ilg",B,"po_krizes"); TS.append(("Brown: po finansu krizes",)+ob)
R+=["\n## 2. Brown: ar suolis del krizes? (iki ir po 2008-09-15)\n",f"Iki krizes {B[B.po_krizes==0].nus.mean():.1%} (n={(B.po_krizes==0).sum()}), po krizes {B[B.po_krizes==1].nus.mean():.1%} (n={(B.po_krizes==1).sum()})",
    f"OR = {ob[0]:.2f} [{ob[1]:.2f}; {ob[2]:.2f}], p = {ob[3]:.2g}",f"Palyginimui Blair paskutiniai 6 men. pries pasitraukima: {V[(V.premjeras=='Blair')&(V.data>='2007-01-01')].nus.mean():.1%}"]
# 3. rinkimu artumas
rd=pd.to_datetime(RINK).values
def iki(d):
    a=rd[rd>np.datetime64(d)]; return (pd.Timestamp(a[0])-d).days if len(a) else 9999
V["iki_rink"]=V.data.map(iki); V["pries_rink"]=(V.iki_rink<=183).astype(int)
o=orr("nus~pries_rink"+KT,V,"pries_rink"); TS.append(("Paskutiniai 6 men. pries rinkimus",)+o)
R+=["\n## 3. Ar pries rinkimus nusisnekama daugiau? (paskutiniai 6 men.)\n",f"Pries rinkimus {V[V.pries_rink==1].nus.mean():.1%} (n={V.pries_rink.sum()}), kitu metu {V[V.pries_rink==0].nus.mean():.1%}",f"OR = {o[0]:.2f} [{o[1]:.2f}; {o[2]:.2f}], p = {o[3]:.2g}"]
# 4. posedzio eiga: kelintas klausimas tos dienos posedyje
V["pozicija"]=V.groupby("diena").cumcount()+1; V["poz_gr"]=pd.cut(V.pozicija,[0,3,6,10,1000],labels=["1-3","4-6","7-10","11+"])
o=orr("nus~np.log(pozicija)"+KT,V,"np.log(pozicija)"); TS.append(("Posedzio eiga (log pozicija)",)+o)
Pz=V.groupby("poz_gr",observed=True).agg(poru=("nus","size"),nusisneka=("nus","mean")).reset_index()
R+=["\n## 4. Ar premjeras 'pavargsta' per posedi? (kelintas klausimas tos dienos posedyje)\n","```",Pz.round(3).to_string(index=False),"```",f"OR pozicijos logaritmui = {o[0]:.2f} [{o[1]:.2f}; {o[2]:.2f}], p = {o[3]:.2g}"]
# 5. priesiski zodziai klausime
PR=r"\b(shambles|disgrace\w*|fail\w*|broken promises?|incompeten\w*|chaos|chaotic|scandal\w*|betray\w*|mess|lie|lies|lied|misled|mislead\w*|hypocri\w*|arrogan\w*|out of touch|u-turn\w*|humiliat\w*|pathetic|shameful)\b"
V["priesiskas"]=V.klausimas.str.contains(PR,case=False,regex=True).astype(int)
o=orr("nus~priesiskas"+KT,V,"priesiskas"); TS.append(("Priesiski zodziai klausime",)+o)
R+=["\n## 5. Ar klausimas su priesiskais zodziais (shambles, failed, misled...) sulaukia maziau atsakymo?\n",f"Priesisku klausimu: {V.priesiskas.mean():.1%}. Nusisneka: priesiskiems {V[V.priesiskas==1].nus.mean():.1%}, kitiems {V[V.priesiskas==0].nus.mean():.1%}",
    f"OR = {o[0]:.2f} [{o[1]:.2f}; {o[2]:.2f}], p = {o[3]:.2g}"]+[f"- {k}: priesiski {V[(V.puse==k)&(V.priesiskas==1)].nus.mean():.1%} vs kiti {V[(V.puse==k)&(V.priesiskas==0)].nus.mean():.1%}" for k in ["savi","opozicija"]]
# 6. ignoruojami parlamentarai
K=V.groupby(["klausejas","kl_partija"]).agg(klausimu=("nus","size"),nusisneka=("nus","mean")).reset_index(); K=K[K.klausimu>=25].sort_values("nusisneka",ascending=False)
R+=["\n## 6. Kuriems parlamentarams premjerai atsako maziausiai tiesiogiai (>=25 klausimu)\n","Daugiausiai nusisnekejimo:","```",K.head(10).round(3).to_string(index=False),"```","Maziausiai:","```",K.tail(10).iloc[::-1].round(3).to_string(index=False),"```"]
# 7. stilius ir ilgis (orientacinis: subkategorijos nepatvirtintos)
GR={"Tiesioginis":["Explicit"],"Bendrybes / netiesiogiai":["General","Implicit","Partial/half-answer"],"Keicia tema":["Dodging","Deflection"],"Nezino / atsisako":["Declining to answer","Claims ignorance"],"Prasymas patikslinti":["Clarification"]}
for k,v in GR.items(): V[k]=V.strategija.isin(v).astype(int)
ST=V.groupby("premjeras")[list(GR)+["zodziu"]].mean().reindex([p for p in PM if p in V.premjeras.unique()])
R+=["\n## 7. Nusisnekejimo stilius (ORIENTACINIS - subkategorijos su zmonemis nepatvirtintos) ir vid. atsakymo ilgis\n","```",ST.round(3).to_string(),"```"]
# Holmo pataisa testams 1-5
T=pd.DataFrame(TS,columns=["analize","OR","pi_ap","pi_vir","p"]); T["p_holm"]=multipletests(T.p,method="holm")[1]
R+=["\n## Suvestine (Holmo pataisa 5 testams)\n","```",T.round(4).to_string(index=False),"```"]
# grafikai
fig,ax=plt.subplots(1,3,figsize=(15,4.3))
x=np.arange(len(PM)-1); pp=[p for p in PM if p!="May"]
ax[0].bar(x-.2,[V[(V.premjeras==p)&(V.medaus==1)].nus.mean()*100 for p in pp],.4,label="pirmi 6 men.",color="tab:green")
ax[0].bar(x+.2,[V[(V.premjeras==p)&(V.medaus==0)].nus.mean()*100 for p in pp],.4,label="veliau",color="grey"); ax[0].set_xticks(x); ax[0].set_xticklabels(pp); ax[0].set_ylim(60,95); ax[0].legend(); ax[0].set_title("Medaus menuo"); ax[0].set_ylabel("NUSISNEKA, %")
ax[1].plot(Pz.poz_gr.astype(str),Pz.nusisneka*100,"o-",color="k"); ax[1].set_xlabel("kelintas klausimas posedyje"); ax[1].set_title("Posedzio eiga")
Tg=T.iloc[::-1]; ax[2].errorbar(Tg.OR,range(len(Tg)),xerr=[Tg.OR-Tg.pi_ap,Tg.pi_vir-Tg.OR],fmt="o",capsize=3,color="k"); ax[2].axvline(1,color="grey",ls="--")
ax[2].set_yticks(range(len(Tg))); ax[2].set_yticklabels([f"{a}{' *' if h<0.05 else ''}" for a,h in zip(Tg.analize,Tg.p_holm)],fontsize=8); ax[2].set_xlabel("OR (* reiksminga po Holmo)"); ax[2].set_title("Suvestine")
plt.tight_layout(); plt.savefig(RES/"pmqs_izvalgos2.png",dpi=150)
ST2=ST[list(GR)]*100; ST2.plot(kind="barh",stacked=True,figsize=(9,3.8),color=["tab:green","tab:olive","tab:red","tab:purple","tab:grey"]); plt.xlabel("% atsakymu"); plt.title("Nusisnekejimo stilius (orientacinis)")
plt.legend(fontsize=7,loc="lower right"); plt.gca().invert_yaxis(); plt.tight_layout(); plt.savefig(RES/"pmqs_stilius.png",dpi=150)
(RES/"pmqs_izvalgos2.md").write_text("\n".join(R),encoding="utf-8"); print("\n".join(R)); print("\ngrafikai: results/pmqs_izvalgos2.png, results/pmqs_stilius.png")