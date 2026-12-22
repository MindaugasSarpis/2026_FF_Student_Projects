# 17c zingsnis: ar modelis atpazista NUSISNEKA daugiau nei atsakymo ilgis?
# 1) suporuotas bootstrap: AUC(modelis) - AUC(ilgis) tose paciose porose; 2) logistine regresija: ar p_neaisku prideda informacijos kontroliuojant log(ilgi)
import pathlib, numpy as np, pandas as pd, statsmodels.api as sm
from sklearn.metrics import roc_auc_score
ROOT=pathlib.Path(__file__).resolve().parents[1]; RES=ROOT/"results"; rng=np.random.default_rng(80085)
Z=pd.read_csv(RES/"zymes_visu.csv",dtype=str); Z=Z[(Z.zymetojas!="autorius")&(Z.zyme!="nevertinama")]
M=pd.read_csv(RES/"profiliai"/"Johnson_atsakymai.csv"); M["qa_id"]=M.qa_id.astype(str); M=M.set_index("qa_id")
y=Z.assign(t=Z.zyme.ne("Explicit")).groupby("qa_id").t.mean().ge(0.5).astype(int); d=M.loc[y.index]
p=(1-d.p_Explicit).values; l=np.log1p(d.zodziu.values); yv=y.values
a_m,a_l=roc_auc_score(yv,p),roc_auc_score(yv,l); b=[]
for _ in range(2000):
    i=rng.integers(0,len(yv),len(yv))
    if 0<yv[i].sum()<len(i): b.append(roc_auc_score(yv[i],p[i])-roc_auc_score(yv[i],l[i]))
lo,hi=np.percentile(b,[2.5,97.5]); pv=2*min(np.mean(np.array(b)<=0),np.mean(np.array(b)>=0))
print(f"Poros: {len(yv)} (NUSISNEKA pagal zmones: {yv.sum()})")
print(f"AUC modelis {a_m:.3f} | AUC ilgis {a_l:.3f} | skirtumas {a_m-a_l:+.3f} [{lo:+.3f}; {hi:+.3f}], bootstrap p = {pv:.3f}")
X0=sm.add_constant(l); X1=sm.add_constant(np.column_stack([l,np.log(p/(1-p))]))
m0=sm.Logit(yv,X0).fit(disp=0); m1=sm.Logit(yv,X1).fit(disp=0); lr=2*(m1.llf-m0.llf)
from scipy.stats import chi2
print(f"Logistine regresija: modelio logit koef. {m1.params[2]:.2f} (p = {m1.pvalues[2]:.4f}); LR testas pries vien ilgi: chi2 = {lr:.2f}, p = {chi2.sf(lr,1):.4f}")