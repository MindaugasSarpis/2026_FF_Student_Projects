# 34_pmqs_izvalgos.py - papildomos (TYRINEJAMOSIOS, neregistruotos) izvalgos is PMQs: prieskumo laiptai, dvikovos, temos, kadencija, laikas, klausimo tipas
import sys, os, pathlib, re, numpy as np, pandas as pd, statsmodels.formula.api as smf, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from statsmodels.stats.multitest import multipletests
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from analizuoti import esme, vertinama
ROOT=pathlib.Path(__file__).resolve().parents[1]; OUT=ROOT/"data/processed/pmqs"; RES=ROOT/"results"
PM={"Thatcher":("1979-05-04","1990-11-28","conservative"),"Major":("1990-11-28","1997-05-02","conservative"),"Blair":("1997-05-02","2007-06-27","labour"),
    "Brown":("2007-06-27","2010-05-11","labour"),"Cameron":("2010-05-11","2016-07-13","conservative"),"May":("2016-07-13","2019-07-24","conservative")}
LOTO=[("Callaghan","1979-05-04","1980-11-10"),("Foot","1980-11-10","1983-10-02"),("Kinnock","1983-10-02","1992-07-18"),("John Smith","1992-07-18","1994-05-12"),
      ("Beckett","1994-05-12","1994-07-21"),("Blair","1994-07-21","1997-05-02"),("Major","1997-05-02","1997-06-19"),("Hague","1997-06-19","2001-09-13"),
      ("Duncan Smith","2001-09-13","2003-11-06"),("Howard","2003-11-06","2005-12-06"),("Cameron","2005-12-06","2010-05-11"),("Harman","2010-05-11","2010-09-25"),
      ("Miliband","2010-09-25","2015-05-08"),("Harman","2015-05-08","2015-09-12"),("Corbyn","2015-09-12","2020-04-04")]
D=pd.read_csv(OUT/"PM_poros.csv",parse_dates=["data"]); P=pd.read_csv(OUT/"PM_strategijos.csv")
D["klausimas"]=D.klausimas.fillna("").astype(str); D["atsakymas"]=D.atsakymas.fillna("").astype(str); D["zodziu"]=D.atsakymas.str.split().str.len()
eng=D.klausimas.str.contains("official engagements",case=False)|D.atsakymas.str.contains(r"had meetings with ministerial colleagues|I have been asked to reply",case=False)
D=D[~eng&(D.zodziu>=1)&(D.zodziu<=1000)].reset_index(drop=True); D=D.merge(P,on="qa_id"); S9=[c for c in P.columns if c!="qa_id"]
D["nus"]=(D[S9].idxmax(1)!="Explicit").astype(int); D["log_ilg"]=np.log(D.zodziu); D["diena"]=D.data.dt.date.astype(str)
def puse(r):
    p=str(r.kl_partija).lower(); mano=PM[r.premjeras][2]; opo="labour" if mano=="conservative" else "conservative"
    if p in ("nan","none","","<unknown>"): return "nezinoma"
    return "savi" if mano in p else ("opozicija" if opo in p else "kitos partijos")
D["puse"]=D.apply(puse,axis=1); D["lyderis"]=None
for v,a,b in LOTO: D.loc[D.klausejas.astype(str).str.contains(rf"\b{v}\b")&(D.data>=a)&(D.data<b),"lyderis"]=v
D.loc[D.lyderis.notna(),"puse"]="opozicijos lyderis"
V=D[D.klausimas.map(vertinama)].reset_index(drop=True); gr=lambda X:{"groups":X.diena.astype("category").cat.codes}; rng=np.random.default_rng(1)
def bci(x,dn,B=1000):
    g=pd.DataFrame({"n":x,"d":dn}).groupby("d").n.agg(["sum","count"]).values; s=[(lambda q:q[:,0].sum()/q[:,1].sum())(g[rng.integers(0,len(g),len(g))]) for _ in range(B)]
    return np.percentile(s,[2.5,97.5])
R=["# PMQs: papildomos izvalgos (TYRINEJAMOSIOS, neregistruotos)\n",f"Vertinamu poru: {len(V)}\n"]
# 1. prieskumo laiptai
EIL=["savi","nezinoma","kitos partijos","opozicija","opozicijos lyderis"]; L=[]
for k in EIL:
    x=V[V.puse==k]; ci=bci(x.nus.values,x.diena.values); L.append(dict(puse=k,poru=len(x),nusisneka=x.nus.mean(),pi_ap=ci[0],pi_vir=ci[1]))
L=pd.DataFrame(L); R+=["## 1. Prieskumo laiptai: kas klausia\n","```",L.round(3).to_string(index=False),"```"]
m=smf.logit("nus~C(puse,Treatment('savi'))+C(premjeras)+log_ilg",V).fit(disp=0,cov_type="cluster",cov_kwds=gr(V))
R+=["Su premjero ir ilgio kontrole (OR lyginant su savais):"]+[f"- {k}: OR {np.exp(m.params[i]):.2f} [{np.exp(m.conf_int().loc[i,0]):.2f}; {np.exp(m.conf_int().loc[i,1]):.2f}]" for k in EIL[1:] for i in m.params.index if f"[T.{k}]" in i]
# 2. dvikovos
Y=V[V.puse=="opozicijos lyderis"].groupby(["premjeras","lyderis"]).agg(poru=("nus","size"),nusisneka=("nus","mean")).reset_index()
Y=Y[Y.poru>=30].sort_values("nusisneka",ascending=False); Y["vs"]=Y.lyderis+" -> "+Y.premjeras
R+=["\n## 2. Dvikovos: opozicijos lyderis klausia, premjeras atsako (>=30 poru)\n","```",Y[["vs","poru","nusisneka"]].round(3).to_string(index=False),"```"]
# 3. temos
TEM={"Europa / ES":r"\beurop|\bbrussels\b|\beu\b|maastricht|\beuro\b|single currency|referendum","Irakas, Afganistanas, karai":r"\biraq|afghan|saddam|\bwar\b|troops|military",
 "Sveikata (NHS)":r"\bnhs\b|hospital|health|doctor|nurse","Ekonomika, mokesciai":r"\btax|econom|inflation|unemploy|budget|deficit|recession|interest rate","Imigracija":r"immigra|asylum|migrant|border",
 "Svietimas":r"school|education|universit|tuition|teacher","Nusikalstamumas, terorizmas":r"crime|police|prison|terror","Siaures Airija":r"northern ireland|\bira\b|belfast|ulster",
 "Skotija":r"scotland|scottish","Bustas":r"housing|\bhomes\b|\brent\b|mortgage","Rusija":r"russia|soviet|ussr|moscow|putin","Kinija":r"\bchina\b|chinese|hong kong|beijing",
 "Pensijos, socialine parama":r"pension|benefit|welfare|poverty","Bankai, finansu krize":r"\bbank|bonus|financial crisis|bailout"}
ql=V.klausimas.str.lower(); T=[]
for k,rx in TEM.items():
    V["t"]=ql.str.contains(rx).astype(int); n=V.t.sum()
    if n<40: T.append(dict(tema=k,klausimu=n,nusisneka=V[V.t==1].nus.mean() if n else np.nan,OR=np.nan,pi_ap=np.nan,pi_vir=np.nan,p=np.nan)); continue
    mt=smf.logit("nus~t+C(premjeras)+C(puse)+log_ilg",V).fit(disp=0,cov_type="cluster",cov_kwds=gr(V))
    T.append(dict(tema=k,klausimu=n,nusisneka=V[V.t==1].nus.mean(),OR=np.exp(mt.params.t),pi_ap=np.exp(mt.conf_int().loc["t",0]),pi_vir=np.exp(mt.conf_int().loc["t",1]),p=mt.pvalues.t))
T=pd.DataFrame(T); ok=T.p.notna(); T.loc[ok,"p_holm"]=multipletests(T.loc[ok,"p"],method="holm")[1]; T=T.sort_values("OR",ascending=False)
R+=["\n## 3. Temos: OR lyginant su kitais to paties premjero klausimais (kontrole: premjeras, klausejo puse, ilgis; p su Holmo pataisa)\n","```",T.round(3).to_string(index=False),"```"]
# 4. kadencija
V["kad_metai"]=V.apply(lambda r:(r.data-pd.Timestamp(PM[r.premjeras][0])).days/365.25,axis=1)
mk=smf.logit("nus~kad_metai+C(premjeras)+C(puse)+log_ilg",V).fit(disp=0,cov_type="cluster",cov_kwds=gr(V))
R+=["\n## 4. Ar per kadencija nusisnekama vis daugiau\n",f"OR vieneriems kadencijos metams: {np.exp(mk.params.kad_metai):.3f} [{np.exp(mk.conf_int().loc['kad_metai',0]):.3f}; {np.exp(mk.conf_int().loc['kad_metai',1]):.3f}], p = {mk.pvalues.kad_metai:.2g}"]
for p in PM:
    x=V[V.premjeras==p]
    if x.kad_metai.max()>=2: R.append(f"- {p}: pirmi 2 metai {x[x.kad_metai<2].nus.mean():.1%}, veliau {x[x.kad_metai>=2].nus.mean():.1%}")
# 5. klausimo tipas
V["uzdaras"]=V.klausimas.map(esme).str.contains(r"\b(?:will|does|is|can|has|did|would|could|should|do|are|was)\s+(?:he|she|the prime minister|my right hon|the right hon)\b|yes or no|guarantee",case=False).astype(int)
mu=smf.logit("nus~uzdaras+C(premjeras)+C(puse)+log_ilg",V).fit(disp=0,cov_type="cluster",cov_kwds=gr(V))
R+=["\n## 5. Uzdari (taip/ne, garantijos) vs atviri klausimai\n",f"Uzdaru klausimu: {V.uzdaras.mean():.0%}. Nusisneka: uzdariems {V[V.uzdaras==1].nus.mean():.1%}, atviriems {V[V.uzdaras==0].nus.mean():.1%}",
    f"OR = {np.exp(mu.params.uzdaras):.2f} [{np.exp(mu.conf_int().loc['uzdaras',0]):.2f}; {np.exp(mu.conf_int().loc['uzdaras',1]):.2f}], p = {mu.pvalues.uzdaras:.2g}"]
# grafikai
fig,ax=plt.subplots(1,2,figsize=(13,4.6))
ax[0].errorbar(L.nusisneka*100,range(len(L)),xerr=[(L.nusisneka-L.pi_ap)*100,(L.pi_vir-L.nusisneka)*100],fmt="o",color="tab:red",capsize=3)
ax[0].set_yticks(range(len(L))); ax[0].set_yticklabels([f"{a} (n={b})" for a,b in zip(L.puse,L.poru)]); ax[0].set_xlabel("NUSISNEKA, %"); ax[0].set_title("Kuo prieskesnis klausejas, tuo maziau atsakymo")
Tg=T[T.OR.notna()].sort_values("OR"); ax[1].errorbar(Tg.OR,range(len(Tg)),xerr=[Tg.OR-Tg.pi_ap,Tg.pi_vir-Tg.OR],fmt="o",capsize=3,color="k")
ax[1].axvline(1,color="grey",ls="--"); ax[1].set_yticks(range(len(Tg))); ax[1].set_yticklabels([f"{a}{' *' if h<0.05 else ''}" for a,h in zip(Tg.tema,Tg.p_holm)])
ax[1].set_xlabel("OR (>1 = daugiau nusisnekama nei kitais klausimais)"); ax[1].set_title("Temos (* reiksminga po Holmo pataisos)")
plt.tight_layout(); plt.savefig(RES/"pmqs_izvalgos.png",dpi=150)
V["men"]=V.data.dt.to_period("M").dt.to_timestamp(); Mn=V.groupby("men").nus.mean().rolling(12,min_periods=6).mean()
fig,ax=plt.subplots(figsize=(13,4)); ax.plot(Mn.index,Mn*100,color="k")
spal=dict(zip(PM,["tab:blue","tab:cyan","tab:red","tab:orange","tab:green","tab:purple"]))
for p,(a,b,_) in PM.items(): ax.axvspan(pd.Timestamp(a),min(pd.Timestamp(b),pd.Timestamp("2016-12-31")),color=spal[p],alpha=.12); ax.text(pd.Timestamp(a),Mn.max()*100+.5,p,fontsize=8)
for d,t in [("1982-04-02","Folklandai"),("1992-09-16","Juodasis treciadienis"),("2003-03-20","Irako karas"),("2008-09-15","Finansu krize"),("2009-05-08","Islaidu skandalas"),("2016-06-23","Brexit ref.")]:
    ax.axvline(pd.Timestamp(d),color="grey",ls=":"); ax.text(pd.Timestamp(d),Mn.min()*100,t,rotation=90,fontsize=7,va="bottom")
ax.set_ylabel("NUSISNEKA, % (12 men. slenkantis vid.)"); ax.set_title("Premjeru nusisnekejimas PMQs 1979-2016"); plt.tight_layout(); plt.savefig(RES/"pmqs_laikas.png",dpi=150)
(RES/"pmqs_izvalgos.md").write_text("\n".join(R),encoding="utf-8"); print("\n".join(R)); print("\ngrafikai: results/pmqs_izvalgos.png, results/pmqs_laikas.png")