# 7 zingsnis: NKA rodikliai kiekvienam Johnsono atsakymui (metodai is NKA kurso paskaitu)
#  1. atitikimas klausimui: spaCy en_core_web_md vektoriai (Word2vec ir spaCy), raktiniu zodziu aprepties dalis
#     su WordNet sinonimais (Semantine analize), POS raktazodziams (Kalbos daliu zymejimas), taip/ne taisykle
#  2. nereikalingi zodziai: nereiksmingu zodziu dalis (Nereiksmingi zodziai) + srities uzpildu zodynas
#  3. kartojimasis: n-gramos atsakymo viduje ir "stock" frazes, kartojamos skirtinguose atsakymuose
#  4. nukreipimas: ivardytos esybes (NER), kurios atsakyme yra, o klausime nebuvo; "I" vs "we"
import re, pathlib, collections, numpy as np, pandas as pd, spacy
from nltk import ngrams
from scipy import stats
ROOT=pathlib.Path(__file__).resolve().parents[1]; RES=ROOT/"results"; RES.mkdir(exist_ok=True)
rng=np.random.default_rng(80085)
nlp=spacy.load("en_core_web_md")
try:
    from nltk.corpus import wordnet as wn; wn.synsets("party"); WN=True
except Exception as e: WN=False; print("! WordNet nerastas (nltk.download('wordnet')), sinonimai nenaudojami")

qa=pd.read_csv(ROOT/"data"/"processed"/"qa_poros.csv")
qa["sesija"]=qa.saltinis+" "+qa.data
def esme(t):   # tikrasis klausimas buna paskutiniuose sakiniuose (ilgos preambules)
    s=[x for x in re.split(r"(?<=[.?!])\s+",str(t)) if x.strip()]; return " ".join(s[-3:])
Dq=list(nlp.pipe(qa.klausimas.map(esme),batch_size=64)); Da=list(nlp.pipe(qa.atsakymas.astype(str),batch_size=64))

UZPILDAI=["i think","i mean","you know","look","frankly","to be honest","as i say","as i said","as i've said","basically",
 "actually","sort of","kind of","obviously","clearly","of course","absolutely","the reality is","the point is",
 "what i would say","i would say","i'm afraid","let me","in all candour","with great respect"]
TAIP_NE=r"^(yes|no|yeah|correct|that's right|that is right|absolutely|certainly|i do|i did|i don't|i didn't|i was|i wasn't|not at all|of course)\b"
POLINIS=r"^(do|did|does|is|was|were|are|can|could|would|will|have|has|had|should|isn't|wasn't|didn't|don't)\b"
ESYBES={"PERSON","ORG","GPE","NORP","EVENT","FAC","LAW","DATE"}
def raktazodziai(doc): return {t.lemma_.lower() for t in doc if t.pos_ in ("NOUN","PROPN","VERB","ADJ") and not t.is_stop and t.is_alpha}
def sinonimai(l):
    if not WN: return {l}
    return {l}|{x.name().lower().replace("_"," ") for s in wn.synsets(l)[:3] for x in s.lemmas()}
def vekt(doc):   # vektorius be nereiksmingu zodziu (doc.vector - zodziu vektoriu vidurkis)
    v=[t.vector for t in doc if not t.is_stop and t.is_alpha and t.has_vector]; return np.mean(v,0) if v else None
def zodziai(doc): return [t.lower_ for t in doc if t.is_alpha]

eil=[]
for i,(dq,da) in enumerate(zip(Dq,Da)):
    w=zodziai(da); n=max(len(w),1); txt=" ".join(w)
    vq,va=vekt(dq),vekt(da)
    sim=float(vq@va/np.linalg.norm(vq)/np.linalg.norm(va)) if vq is not None and va is not None else np.nan
    kq=raktazodziai(dq); ka={t.lemma_.lower() for t in da}|set(w)
    apr=np.mean([bool(sinonimai(k)&ka) for k in kq]) if kq else np.nan
    tri=list(ngrams(w,3)); pak=1-len(set(tri))/len(tri) if tri else 0.0
    eq={e.text.lower() for e in dq.ents if e.label_ in ESYBES}; ea=[e for e in da.ents if e.label_ in ESYBES]
    VENGTI={"keith","mr","hugo","chair","committee","cabinet","lady","hallett","my","covid","covid-19","sir"}|{w.lower() for w in str(qa.klausejas[i]).replace(".","").split()}
    naujos=[e for e in ea if e.text.lower() not in eq and e.text.lower() not in str(qa.klausimas[i]).lower() and not set(e.text.lower().replace(".","").split())<=VENGTI]
    I=sum(t.lower_ in ("i","me","my") for t in da); WE=sum(t.lower_ in ("we","us","our") for t in da)
    eil.append(dict(qa_id=qa.qa_id[i],zodziu=len(w),
        panasumas_spacy=sim, raktazodziu_apreptis=apr,
        taip_ne=bool(re.match(POLINIS,esme(qa.klausimas[i]).split("?")[0].split(". ")[-1].strip().lower())) and bool(re.match(TAIP_NE,str(qa.atsakymas[i]).strip().lower())),
        nereiksm_dalis=np.mean([t.is_stop for t in da if t.is_alpha]) if w else np.nan,
        uzpildai_100=100*sum(len(re.findall(r"\b"+re.escape(f)+r"\b",txt)) for f in UZPILDAI)/n,
        nutraukimai_100=100*str(qa.atsakymas[i]).count("--")/n,
        trigramu_kartojimas=pak,
        naujos_esybes=len(naujos), naujos_esybes_dalis=len(naujos)/len(ea) if ea else 0.0,
        naujos_esybes_txt="; ".join(sorted({f"{e.text} ({e.label_})" for e in naujos})),
        mes_dalis=WE/(I+WE) if I+WE else np.nan))
R=qa[["qa_id","sesija","klausejas","klausimas","atsakymas"]].merge(pd.DataFrame(eil),on="qa_id")

# "stock" frazes: 4-gramos, kurios kartojasi bent 3 skirtinguose atsakymuose (be grynai nereiksmingu)
st=set(nlp.Defaults.stop_words); kur=collections.defaultdict(set)
for qid,d in zip(qa.qa_id,Da):
    for g in set(ngrams(zodziai(d),4)):
        if sum(x not in st for x in g)>=2: kur[g].add(qid)
stock={g:s for g,s in kur.items() if len(s)>=3}
R["stock_frazes"]=[sum(g in stock for g in set(ngrams(zodziai(d),4))) for d in Da]
top=sorted(stock.items(),key=lambda x:-len(x[1]))[:20]
pd.DataFrame([(" ".join(g),len(s)) for g,s in top],columns=["fraze","atsakymu_sk"]).to_csv(RES/"stock_frazes.csv",index=False)
R.to_csv(RES/"nka_rodikliai.csv",index=False,encoding="utf-8")

ROD=["panasumas_spacy","raktazodziu_apreptis","nereiksm_dalis","uzpildai_100","nutraukimai_100","trigramu_kartojimas","stock_frazes","naujos_esybes","naujos_esybes_dalis","mes_dalis"]
print(f"Atsakymu: {len(R)} | taip/ne atsakymai: {R.taip_ne.sum()}")
print("\nDazniausiai kartojamos frazes (skirtingu atsakymu sk.):"); [print(f"  {' '.join(g):35s} {len(s)}") for g,s in top[:10]]
ent=collections.Counter(x for t in R.naujos_esybes_txt for x in t.split("; ") if x)
print("\nDazniausios naujos esybes atsakymuose (nukreipimas):"); [print(f"  {k:40s} {v}") for k,v in ent.most_common(10)]

# ---------- validacija su rankinemis zymemis (zvalgomoji: tos pacios 47 poros) ----------
z=pd.read_csv(RES/"zymejimas.csv",sep=";",encoding="utf-8-sig",dtype={"mano_zyme":str})
V=R.merge(z[["qa_id","mano_zyme"]],on="qa_id"); V=V[V.mano_zyme.isin(["0","1"])]; y=V.mano_zyme=="1"
print(f"\n=== Kurie rodikliai susije su zmogaus zyme 'nukrypo'? (n={len(V)}, nukrypo={y.sum()}) ===")
print("  rang-biserial r > 0: rodiklis didesnis nukrypusiuose atsakymuose")
for r in ROD+["zodziu"]:
    a,b=V.loc[y,r].dropna(),V.loc[~y,r].dropna()
    if len(a)<3 or len(b)<3: continue
    u=stats.mannwhitneyu(a,b); rb=2*u.statistic/(len(a)*len(b))-1
    print(f"  {r:22s} nukrypo med={a.median():7.3f}  atsake med={b.median():7.3f}  r={rb:+.2f}  p={u.pvalue:.3f}")
print(f"  taip/ne taisykle: is {V.taip_ne.sum()} 'taip/ne' atsakymu zmogus 'nukrypo' pazymejo {(V.taip_ne&y).sum()}")

# ---------- aprasomoji statistika pagal sesijas (medianos su bootstrap 95% intervalais) ----------
def ci(x,B=2000):
    x=x.dropna().values; b=[np.median(rng.choice(x,len(x))) for _ in range(B)]; return np.median(x),*np.percentile(b,[2.5,97.5])
print("\n=== Rodikliu medianos pagal sesija [95% bootstrap] ===")
for r in ["raktazodziu_apreptis","uzpildai_100","trigramu_kartojimas","naujos_esybes_dalis","mes_dalis"]:
    print(f" {r}:"); [print(f"   {s:35s} {m:.3f} [{lo:.3f}, {hi:.3f}]") for s,g in R.groupby("sesija") for m,lo,hi in [ci(g[r])]]
print("\nRezultatai: results/nka_rodikliai.csv, results/stock_frazes.csv")