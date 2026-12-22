# 25b zingsnis: musu irankio ivertinimas su SubjECTive-QA zmoniu zymemis (uzregistruota plane pries paleidziant)
# Pagrindinis: RELEVANT 0 (neigiamai susijes su klausimu) pries 2 (teigiamai), 1 neimama. Papildomai: CLEAR.
import pathlib, numpy as np, pandas as pd, statsmodels.api as sm
from scipy.stats import chi2, spearmanr
from sklearn.metrics import roc_auc_score
ROOT=pathlib.Path(__file__).resolve().parents[1]; RES=ROOT/"results"; rng=np.random.default_rng(80085)
D=pd.read_csv(RES/"profiliai"/"SubjQA_atsakymai.csv"); D=D[D.vertinama].copy()
D["p"]=1-D.p_Explicit; D["neaisku"]=(D.strategija!="Explicit").astype(int); D["lz"]=np.log1p(D.zodziu)
L=["# Išorinė patikra: SubjECTive-QA (įmonių rezultatų pristatymai, 3 žmonės kiekvienai porai)\n",f"Vertinamų porų: {len(D)}\n",
   "## Kiek kartų neatsakoma: žmonės ir įrankis\n",
   f"- Įrankis (NUSIŠNEKA): {D.neaisku.mean():.0%}",
   f"- Žmonės: RELEVANT=0 (nesusiję su klausimu) {(D.RELEVANT==0).mean():.0%}, RELEVANT<2 {(D.RELEVANT<2).mean():.0%}; CLEAR=0 {(D.CLEAR==0).mean():.0%}, CLEAR<2 {(D.CLEAR<2).mean():.0%}\n",
   "## Ar įrankis atskiria nesusijusius atsakymus nuo susijusių (AUC, 95 % bootstrap)\n","| Požymis | Porų (0 / 2) | Įrankis | Vien ilgis | Įrankio LR testas kontroliuojant ilgį |","|---|---|---|---|---|"]
for poz in ["RELEVANT","CLEAR"]:
    d=D[D[poz]!=1]; y=(d[poz]==0).astype(int).values; p=d.p.values; l=d.lz.values
    def auc(i,x): return roc_auc_score(y[i],x[i]) if 0<y[i].sum()<len(i) else np.nan
    b=[(auc(i,p),auc(i,l)) for i in (rng.integers(0,len(y),len(y)) for _ in range(1000))]; b=np.array(b)
    m0=sm.Logit(y,sm.add_constant(l)).fit(disp=0); m1=sm.Logit(y,sm.add_constant(np.column_stack([l,np.log(np.clip(p,1e-6,1-1e-6)/np.clip(1-p,1e-6,1))]))).fit(disp=0)
    lr=2*(m1.llf-m0.llf)
    L.append(f"| {poz} | {(y==1).sum()} / {(y==0).sum()} | {roc_auc_score(y,p):.2f} [{np.nanpercentile(b[:,0],2.5):.2f}; {np.nanpercentile(b[:,0],97.5):.2f}] | "
             f"{roc_auc_score(y,l):.2f} [{np.nanpercentile(b[:,1],2.5):.2f}; {np.nanpercentile(b[:,1],97.5):.2f}] | χ² = {lr:.1f}, p = {chi2.sf(lr,1):.2g} |")
r1=spearmanr(D.p,D.RELEVANT); r2=spearmanr(D.p,D.CLEAR)
L+=[f"\nSpearmano koreliacija (visa 0-2 skalė): su RELEVANT {r1.statistic:.2f} (p = {r1.pvalue:.2g}), su CLEAR {r2.statistic:.2f} (p = {r2.pvalue:.2g}). Tikimasi neigiamos: kuo labiau įrankis mano, kad neatsakyta, tuo mažesnis įvertis.",
    "\n## Įrankio dalis pagal žmonių įvertį\n",D.groupby("RELEVANT").agg(poros=("p","size"),irankis_neaisku=("neaisku","mean"),vid_zodziu=("zodziu","mean")).round(2).to_string()]
txt="\n".join(L); (RES/"subjective_patikra.md").write_text(txt,encoding="utf-8"); print(txt)