# 6 zingsnis: automatiniu metodu palyginimas su rankinemis zymemis
# imtis sluoksniuota pagal metodu sutarima, todel populiacijos ivertinimams naudojami svoriai (Horvitz-Thompson)
# intervalai: sluoksninis bootstrap (perrenkama kiekvieno sluoksnio viduje)
import pathlib, numpy as np, pandas as pd, matplotlib.pyplot as plt
ROOT=pathlib.Path(__file__).resolve().parents[1]; RES,FIG=ROOT/"results",ROOT/"figures"
rng=np.random.default_rng(80085); B=2000
z=pd.read_csv(RES/"zymejimas.csv",sep=";",encoding="utf-8-sig",dtype={"mano_zyme":str})
d=z.merge(pd.read_csv(RES/"zymejimo_raktas.csv"),on="qa_id")
print("Zymes:",d.mano_zyme.value_counts().to_dict())
print("\n'?' komentarai:"); [print("  -",k) for k in d[d.mano_zyme=="?"].komentaras.fillna("").tolist()]
N=d.groupby("sluoksnis").svoris.first()*d.groupby("sluoksnis").size()   # sluoksniu dydziai populiacijoje
d=d[d.mano_zyme.isin(["0","1"])].copy(); d["zmogus"]=d.mano_zyme=="1"
d["svoris"]=d.sluoksnis.map(N)/d.sluoksnis.map(d.sluoksnis.value_counts())   # perskaiciuojam be '?' zymiu

def metrikos(g,m,w=True):
    s=g.svoris if w else np.ones(len(g)); p,y=g[m].astype(bool),g.zmogus
    tp,fp,fn,tn=[s[a&b].sum() for a,b in [(p,y),(p,~y),(~p,y),(~p,~y)]]; n=tp+fp+fn+tn
    po=(tp+tn)/n; pe=((tp+fp)*(tp+fn)+(fn+tn)*(fp+tn))/n**2
    return dict(tikslumas=po,precision=tp/(tp+fp) if tp+fp else np.nan,recall=tp/(tp+fn) if tp+fn else np.nan,
                kapa=(po-pe)/(1-pe) if pe<1 else np.nan,nukrypo_dalis=(tp+fn)/n,metodo_dalis=(tp+fp)/n)
def boot(f):
    v=[]
    for _ in range(B):
        g=pd.concat([s.sample(len(s),replace=True,random_state=int(rng.integers(1e9))) for _,s in d.groupby("sluoksnis")])
        v.append(f(g))
    return pd.DataFrame(v).quantile([.025,.975])

print("\n=== Kiekviename sluoksnyje: kiek zmogus pazymejo 'nukrypo' ===")
print(d.groupby("sluoksnis").agg(n=("zmogus","size"),zmogus_nukrypo=("zmogus","mean"),svoris=("svoris","first")).round(2).to_string())
for m in ["sbert","tfidf"]:
    est=metrikos(d,m); ci=boot(lambda g:metrikos(g,m))
    print(f"\n=== {m.upper()} prieš žmogų (svertiniai populiacijos įverčiai, 95% sluoksninis bootstrap) ===")
    for k,v in est.items(): print(f"  {k:14s} {v:.3f}  [{ci[k].iloc[0]:.3f}, {ci[k].iloc[1]:.3f}]")
# trumpi atsakymai: ilgio artefakto patikra
d["trumpas"]=d.atsakymas.str.split().str.len()<=10
print("\n=== Trumpi atsakymai (<=10 zodziu) ===")
print(d.groupby("trumpas").agg(n=("zmogus","size"),zmogus=("zmogus","mean"),sbert=("sbert","mean"),tfidf=("tfidf","mean")).round(2).to_string())
# slenkscio jautrumas: kaip keiciasi sutarimas su zmogumi keiciant rango slenksti
sl=np.arange(.1,.91,.05); fig,ax=plt.subplots(figsize=(7,4))
for m in ["sbert","tfidf"]:
    k=[metrikos(d.assign(**{m:d[f"rangas_{m}"]>t}),m)["kapa"] for t in sl]; ax.plot(sl,k,marker="o",label=m)
ax.axvline(.5,ls="--",c="gray"); ax.set_xlabel("rango slenkstis (nukrypo, jei rangas > slenkstis)"); ax.set_ylabel("Coheno kapa su zmogumi")
ax.set_title("Slenkscio jautrumas (pastaba: tie patys 60 poru, rizika persimokyti)"); ax.legend(); fig.tight_layout(); fig.savefig(FIG/"slenkscio_jautrumas.png",dpi=150)
# kiek visame rinkinyje poru su pertraukimais ("--")
qa=pd.read_csv(ROOT/"data"/"processed"/"qa_poros.csv")
pert=qa.klausimas.str.strip().str.startswith("--")|qa.klausimas.str.strip().str.endswith("--")|qa.atsakymas.str.strip().str.endswith(("--","—"))
print(f"\nPoros su pertraukimu ('--' pradzioje ar gale): {pert.sum()} is {len(qa)} ({pert.mean():.1%})")
print("Grafikas: figures/slenkscio_jautrumas.png")