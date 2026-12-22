# 17b zingsnis: ar NKA rodikliai atpazista tai, ka zmones pazymejo kaip tuscia kalba / temos keitima / neaisku atsakyma
# AUC: 0,5 = kaip atsitiktinai, 1 = tobulai. Lyginama su atsakymo ilgiu (jei rodiklis nelenkia ilgio, jis matuoja ilgi)
import pathlib, numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
ROOT=pathlib.Path(__file__).resolve().parents[1]; RES=ROOT/"results"; rng=np.random.default_rng(80085)
Z=pd.read_csv(RES/"zymes_visu.csv",dtype=str); Z=Z[(Z.zymetojas!="autorius")&(Z.zyme!="nevertinama")]
M=pd.read_csv(RES/"profiliai"/"Johnson_atsakymai.csv"); M["qa_id"]=M.qa_id.astype(str); M=M.set_index("qa_id")
M["n_asmenu"]=M.nauji_asmenys.fillna("").map(lambda t:len([x for x in str(t).split("; ") if x]))
M["p_tuscia"]=M["p_General"]+M["p_Implicit"]; M["p_tema"]=M["p_Dodging"]+M["p_Deflection"]; M["p_neaisku"]=1-M["p_Explicit"]
TIKS={"NUSISNEKA":[k for k in ["Implicit","General","Partial/half-answer","Dodging","Deflection","Claims ignorance","Declining to answer","Clarification"]],
      "KALBA TUSCIAI":["General","Implicit"],"KEICIA TEMA":["Dodging","Deflection"]}
ROD={"NUSISNEKA":[("p_neaisku",1),("zodziu",1),("temos_rangas",1)],
     "KALBA TUSCIAI":[("p_tuscia",1),("uzpildai_100",1),("kartojamos_frazes",1),("info_tankis",-1),("zodziu",1)],
     "KEICIA TEMA":[("p_tema",1),("temos_rangas",1),("n_asmenu",1),("zodziu",1)]}
L=["# NKA rodiklių patikra su žmonių žymėmis (AUC, 95 % bootstrap intervalas)\n","Tikslas = dauguma žmonių porai priskyrė šią grupę (≥50 % žymių). AUC 0,5 = kaip atsitiktinai.\n",
   "| Matas | Porų su šia grupe | Rodiklis | AUC |","|---|---|---|---|"]
for g,ks in TIKS.items():
    y=Z.assign(t=Z.zyme.isin(ks)).groupby("qa_id").t.mean().ge(0.5); ids=y.index; yv=y.values.astype(int)
    for r,zn in ROD[g]:
        x=zn*M.loc[ids,r].values.astype(float); ok=~np.isnan(x)
        a=roc_auc_score(yv[ok],x[ok]); b=[]
        for _ in range(1000):
            i=rng.integers(0,ok.sum(),ok.sum()); yy,xx=yv[ok][i],x[ok][i]
            if 0<yy.sum()<len(yy): b.append(roc_auc_score(yy,xx))
        lo,hi=np.percentile(b,[2.5,97.5]); L.append(f"| {g} | {yv.sum()} iš {len(yv)} | {r}{' (atvirkščiai)' if zn<0 else ''} | {a:.2f} [{lo:.2f}; {hi:.2f}] |")
txt="\n".join(L); (RES/"nka_patikra.md").write_text(txt,encoding="utf-8"); print(txt)