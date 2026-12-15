# 3 zingsnis: B komponentas - ar atsakymas nukrypsta nuo klausimo
# metodas: klausima ir atsakymo sakinius paverciam vektoriais, skaiciuojam kosinusini panasuma
# lyginimo pagrindas: tas pats atsakymas su KITAIS tos pacios apklausos klausimais (permutacijos)
# paleidimas: python src\03_nukrypimas.py            (sentence-transformers)
#             python src\03_nukrypimas.py tfidf      (alternatyvus matavimas jautrumo patikrai)
import re, sys, pathlib, numpy as np, pandas as pd, matplotlib.pyplot as plt
from scipy import stats
ROOT=pathlib.Path(__file__).resolve().parents[1]
RES,FIG=ROOT/"results",ROOT/"figures"; RES.mkdir(exist_ok=True); FIG.mkdir(exist_ok=True)
METODAS=sys.argv[1] if len(sys.argv)>1 else "sbert"
rng=np.random.default_rng(80085); N_PERM=200

qa=pd.read_csv(ROOT/"data"/"processed"/"qa_poros.csv")
qa["klausejas"]=qa.klausejas.replace({"LEAD COUNSEL TO THE INQUIRY":"MR KEITH"})
qa["sesija"]=qa.saltinis+" "+qa.data
# tikras klausimas: yra "?" arba prasideda klausiamuoju/prasymo zodziu
KL=r"^(?:do|did|does|is|was|were|are|can|could|would|will|why|how|what|when|who|which|where|have|has|had|tell|explain|so|and|but)\b"
qa["tikras_klausimas"]=qa.klausimas.str.contains(r"\?")|qa.klausimas.str.lower().str.contains(KL)

def sakiniai(t):
    s=[x.strip() for x in re.split(r"(?<=[.?!])\s+(?=[A-Z\"'])",str(t)) if len(x.split())>=3]
    return s or [str(t)]
def klausimo_esme(t):   # ilgose preambulese tikras klausimas buna gale: imam 3 paskutinius sakinius
    return " ".join(sakiniai(t)[-3:])

# ---------- vektoriai ----------
if METODAS=="sbert":
    from sentence_transformers import SentenceTransformer
    M=SentenceTransformer("all-MiniLM-L6-v2")
    def vekt(tekstai): return M.encode(list(tekstai),batch_size=64,normalize_embeddings=True,show_progress_bar=True)
else:
    from sklearn.feature_extraction.text import TfidfVectorizer
    TF=TfidfVectorizer(stop_words="english",sublinear_tf=True).fit(pd.concat([qa.klausimas,qa.atsakymas]))
    def vekt(tekstai):
        X=TF.transform(list(tekstai)).toarray(); n=np.linalg.norm(X,axis=1,keepdims=True); n[n==0]=1
        return X/n
Q=vekt(qa.klausimas.map(klausimo_esme)); A=vekt(qa.atsakymas)
qa["panasumas"]=(Q*A).sum(1)

# ---------- permutacijos: ar savas klausimas atsakymui artimesnis nei atsitiktinis tos pacios sesijos klausimas ----------
qa["rangas"]=np.nan; nuli=[]
for s,idx in qa.groupby("sesija").groups.items():
    idx=np.array(list(idx))
    for i in idx:
        kiti=rng.choice(idx[idx!=i],size=min(N_PERM,len(idx)-1),replace=False)
        sim_kiti=Q[kiti]@A[i]; nuli.append(sim_kiti)
        o=qa.panasumas[i]; qa.loc[i,"rangas"]=(sim_kiti>o).mean()+0.5*(sim_kiti==o).mean()   # lygiosios skaiciuojamos per puse
nuli=np.concatenate(nuli)
qa["nukrypo"]=qa.rangas>0.5   # atsakymas savo klausimui ne artimesnis nei atsitiktiniam

# ---------- nukrypimas atsakymo viduje: pirmas vs paskutinis sakinys ----------
ss=qa.atsakymas.map(sakiniai); ok=ss.str.len()>=3   # vektorizuojam visus pirmus ir paskutinius sakinius vienu kartu
V1,V2=vekt(ss[ok].str[0]),vekt(ss[ok].str[-1]); Qk=Q[ok.values]
dreifas=np.full(len(qa),np.nan); dreifas[ok.values]=(V1*Qk).sum(1)-(V2*Qk).sum(1)
qa["dreifas"]=dreifas   # >0: atsakymo pabaiga labiau nutolusi nuo klausimo nei pradzia
qa["pozicija"]=qa.groupby("sesija").cumcount()/qa.groupby("sesija").qa_id.transform("count")
qa.to_csv(RES/f"nukrypimas_{METODAS}.csv",index=False,encoding="utf-8")

# ---------- statistika (tik tikri klausimai) ----------
T=qa[qa.tikras_klausimas]
def bootstrap_ci(x,f=np.mean,B=2000):
    x=np.asarray(x); b=[f(rng.choice(x,len(x))) for _ in range(B)]; return np.percentile(b,[2.5,97.5])
print(f"\nMetodas: {METODAS} | poros: {len(qa)}, is ju tikri klausimai: {len(T)}")
print(f"Savo klausimo panasumas: vid. {T.panasumas.mean():.3f}, atsitiktinio klausimo: vid. {nuli.mean():.3f}")
print("\nNukrypusiu atsakymu dalis (rangas>0.5) su 95% bootstrap intervalu:")
for s,g in T.groupby("sesija"):
    lo,hi=bootstrap_ci(g.nukrypo.astype(float)); print(f"  {s:35s} {g.nukrypo.mean():.3f}  [{lo:.3f}, {hi:.3f}]  n={len(g)}")
pk=T[T.saltinis=="privilegiju_komitetas"].rangas; cv=T[T.saltinis=="covid_tyrimas"].rangas
u=stats.mannwhitneyu(pk,cv); print(f"\nMann-Whitney (rangas: privilegiju k. vs covid): U={u.statistic:.0f}, p={u.pvalue:.4f}")
r=stats.spearmanr(T.pozicija,T.rangas); print(f"Spearman (pozicija sesijoje vs rangas): rho={r.statistic:.3f}, p={r.pvalue:.4f}")
r=stats.spearmanr(T.ats_zodziai,T.rangas); print(f"Spearman (atsakymo ilgis vs rangas): rho={r.statistic:.3f}, p={r.pvalue:.4f}")
d=T.dreifas.dropna(); w=stats.wilcoxon(d); print(f"Wilcoxon (dreifas != 0): mediana={d.median():.3f}, p={w.pvalue:.4f}, n={len(d)}")

# ---------- grafikai ----------
fig,ax=plt.subplots(figsize=(7,4))
ax.hist(nuli,bins=50,density=True,alpha=.5,label="atsitiktinis klausimas (permutacijos)")
ax.hist(T.panasumas,bins=50,density=True,alpha=.6,label="savas klausimas")
ax.set_xlabel("kosinusinis panasumas"); ax.set_ylabel("tankis"); ax.legend(); ax.set_title(f"Ar nukrypimu daugeja sesijos eigoje? ({METODAS})"); fig.tight_layout(); fig.savefig(FIG/f"nukrypimas_eiga_{METODAS}.png",dpi=150)
fig,ax=plt.subplots(figsize=(8,4))
for s,g in T.groupby("sesija"):
    g=g.sort_values("pozicija"); ax.plot(g.pozicija,g.nukrypo.astype(float).rolling(30,min_periods=10).mean(),label=s)
ax.set_xlabel("vieta sesijoje (0 = pradzia, 1 = pabaiga)"); ax.set_ylabel("nukrypusiu dalis (slenkantis vid., 30)")
ax.legend(); ax.set_title("Ar nukrypimu daugeja sesijos eigoje?"); fig.tight_layout(); fig.savefig(FIG/f"nukrypimas_eiga_{METODAS}.png",dpi=150)
print(f"\nRezultatai: results/nukrypimas_{METODAS}.csv, grafikai: figures/")