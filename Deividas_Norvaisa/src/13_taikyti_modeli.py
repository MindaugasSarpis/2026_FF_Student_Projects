# 13 zingsnis: apmokyto CLARITY modelio taikymas Johnsono stenogramoms + patikrinimas su rankinemis zymemis
# 1) kiekvienam atsakymui: Clear Reply / Ambivalent / Clear Non-Reply ir tikimybes
# 2) kalbetojo profilis pagal sesija su bootstrap intervalais, palyginimas su Bullo atskaitos taskais
# 3) kitos srities patikrinimas: ar modelis sutampa su mano 47 zymemis (0 = atsake, 1 = nukrypo)
import re, pathlib, numpy as np, pandas as pd, torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from sklearn.metrics import cohen_kappa_score
ROOT=pathlib.Path(__file__).resolve().parents[1]; RES=ROOT/"results"; RES.mkdir(exist_ok=True)
MODELIS=ROOT/"models"/"clarity_deberta"; SEED=80085; rng=np.random.default_rng(SEED)
LAB=["Clear Reply","Ambivalent","Clear Non-Reply"]

def esme(t):   # ilgose preambulese tikras klausimas buna gale: 3 paskutiniai sakiniai
    s=[x for x in re.split(r"(?<=[.?!])\s+",str(t)) if x.strip()]; return " ".join(s[-3:])
def prognozuoti(Q,A,paketas=16):
    dev="cuda" if torch.cuda.is_available() else "cpu"; print("Skaiciuojama su:",dev)
    tok=AutoTokenizer.from_pretrained(MODELIS); m=AutoModelForSequenceClassification.from_pretrained(MODELIS).to(dev).eval()
    P=[]
    for i in range(0,len(Q),paketas):
        x=tok(Q[i:i+paketas],A[i:i+paketas],truncation="longest_first",max_length=512,padding=True,return_tensors="pt").to(dev)
        with torch.no_grad(): P.append(torch.softmax(m(**x).logits.float(),-1).cpu().numpy())
    return np.vstack(P)

if __name__=="__main__":
    qa=pd.read_csv(ROOT/"data"/"processed"/"qa_poros.csv"); qa["sesija"]=qa.saltinis+" "+qa.data
    qa=qa[qa.ats_zodziai<=1000].reset_index(drop=True)   # be is anksto paruostu pareiskimu
    P=prognozuoti(qa.klausimas.map(esme).tolist(),qa.atsakymas.astype(str).tolist())
    for j,l in enumerate(LAB): qa["p_"+l]=P[:,j]
    qa["spejimas"]=[LAB[k] for k in P.argmax(1)]
    qa.to_csv(RES/"clarity_spejimai.csv",index=False,encoding="utf-8")

    def ci(x,B=2000): x=np.asarray(x,float); b=[rng.choice(x,len(x)).mean() for _ in range(B)]; return x.mean(),*np.percentile(b,[2.5,97.5])
    print("\n=== Profilis pagal sesija: kokia dalis atsakymu kiekvienoje klaseje [95% bootstrap] ===")
    for s,g in list(qa.groupby("sesija"))+[("VISOS SESIJOS",qa)]:
        print(f"\n {s} (n={len(g)})")
        for l in LAB: m,lo,hi=ci(g.spejimas==l); print(f"   {l:16s} {m:.1%}  [{lo:.1%}, {hi:.1%}]")
    print("\nAtskaitos taskas (Bull, 2003): politikai TV interviu aiskiai atsako i 39-46% klausimu, ne politikai i 70-89%")
    print("Pastaba: palyginimas apytikslis, nes CLARITY 'Clear Reply' apibrezimas nebutinai sutampa su Bullo")

    # ---------- patikrinimas su rankinemis zymemis (svertinis, nes imtis sluoksniuota) ----------
    z=pd.read_csv(RES/"zymejimas.csv",sep=";",encoding="utf-8-sig",dtype={"mano_zyme":str})
    k=pd.read_csv(RES/"zymejimo_raktas.csv")[["qa_id","sluoksnis","svoris"]]
    V=z[["qa_id","mano_zyme"]].merge(k,on="qa_id").merge(qa[["qa_id","spejimas","ats_zodziai"]],on="qa_id")
    N=V.groupby("sluoksnis").svoris.first()*V.groupby("sluoksnis").size()
    V=V[V.mano_zyme.isin(["0","1"])].copy(); V["svoris"]=V.sluoksnis.map(N)/V.sluoksnis.map(V.sluoksnis.value_counts())
    V["zmogus"]=V.mano_zyme=="1"; V["modelis"]=V.spejimas!="Clear Reply"   # neaiskus = Ambivalent arba Clear Non-Reply
    V["ilgis_bazinis"]=V.ats_zodziai>10   # palyginimui: "neaiskus", jei atsakymas ilgesnis nei 10 zodziu
    def met(d,col="modelis"):
        w=d.svoris; p,y=d[col],d.zmogus
        tp,fp,fn,tn=[w[a&b].sum() for a,b in [(p,y),(p,~y),(~p,y),(~p,~y)]]; n=tp+fp+fn+tn; po=(tp+tn)/n
        pe=((tp+fp)*(tp+fn)+(fn+tn)*(fp+tn))/n**2
        return dict(tikslumas=po,precision=tp/(tp+fp) if tp+fp else np.nan,recall=tp/(tp+fn) if tp+fn else np.nan,kapa=(po-pe)/(1-pe))
    for col,pav in [("modelis","MODELIS"),("ilgis_bazinis","TIK ILGIS (>10 zodziu)")]:
        est=met(V,col); bs=pd.DataFrame([met(pd.concat([g.sample(len(g),replace=True,random_state=int(rng.integers(1e9))) for _,g in V.groupby("sluoksnis")]),col) for _ in range(2000)])
        print(f"\n=== {pav} prieš mano žymes (n={len(V)}; 'neaiškus' prieš 'nukrypo'; svertiniai įverčiai, 95% sluoksninis bootstrap) ===")
        for kk,v in est.items(): lo,hi=bs[kk].quantile([.025,.975]); print(f"  {kk:10s} {v:.3f}  [{lo:.3f}, {hi:.3f}]")
    print("  Nesvertinė Coheno kapa:",round(cohen_kappa_score(V.zmogus,V.modelis),3))
    print("\nTrumpi (<=10 zodziu) ir ilgi atsakymai:")
    print(V.assign(trumpas=V.ats_zodziai<=10).groupby("trumpas").agg(n=("zmogus","size"),zmogus_nukrypo=("zmogus","mean"),modelis_neaiskus=("modelis","mean")).round(2).to_string())
    print("\nKryzmine lentele (eilutes = mano zyme, stulpeliai = modelio klase):")
    print(pd.crosstab(V.mano_zyme.map({"0":"atsake","1":"nukrypo"}),V.spejimas))
    print("\nRezultatai: results/clarity_spejimai.csv")