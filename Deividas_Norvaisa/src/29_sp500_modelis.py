# 29_sp500_modelis.py - clarity_v2 per visas S&P 500 Q&A poras (greita versija RTX 2060)
# tas pats klausimo apdorojimas ir filtras kaip analizuoti.py; akciju kainu dar NELIECIAM (akla analize)
# greitis: tokenizavimas dalimis visais branduoliais, paketai pagal zetonu biudzeta, fp16 + SDPA, issaugojimas dalimis
import os; os.environ["TOKENIZERS_PARALLELISM"]="true"
import sys, pathlib, numpy as np, pandas as pd, torch, time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from analizuoti import esme, vertinama
from transformers import AutoTokenizer, AutoModelForSequenceClassification
ROOT=pathlib.Path(__file__).resolve().parents[1]; MOD=ROOT/"models"/"clarity_v2"
TMP=ROOT/"data"/"processed"/"skambuciai"/"tmp"; TMP.mkdir(parents=True,exist_ok=True)
D=pd.read_csv(ROOT/"data/processed/skambuciai/SP500.csv")
D["atsakymas"]=D.atsakymas.fillna("").astype(str); D["klausimas"]=D.klausimas.fillna("").astype(str)
D["zodziu"]=D.atsakymas.str.split().str.len(); D=D[(D.zodziu>=1)&(D.zodziu<=1000)].reset_index(drop=True)
D["vertinama"]=D.klausimas.map(vertinama); Q=D.klausimas.map(esme).tolist(); A=D.atsakymas.tolist()
print("poru:",len(D),"| vertinama:",D.vertinama.sum())
dev="cuda" if torch.cuda.is_available() else "cpu"; print("skaiciuojama su:",dev,torch.cuda.get_device_name(0) if dev=="cuda" else "")
tok=AutoTokenizer.from_pretrained(MOD)
def ikelti(fp16):
    try: m=AutoModelForSequenceClassification.from_pretrained(MOD,attn_implementation="sdpa")
    except Exception: m=AutoModelForSequenceClassification.from_pretrained(MOD)
    if fp16 and dev=="cuda": m=m.half()
    return m.to(dev).eval()
m=ikelti(True); vardai=[m.config.id2label[i] for i in range(m.config.num_labels)]; K=len(vardai)
if "Explicit" not in vardai: sys.exit("modelis neturi 9 strategiju")
BUD=[32768 if dev=="cuda" else 4096]; MAXB=512
def prognoze(idx,mod):
    enc=tok([Q[j] for j in idx],[A[j] for j in idx],truncation="longest_first",max_length=512)
    L=np.array([len(x) for x in enc["input_ids"]]); o=np.argsort(L); R=np.zeros((len(idx),K),np.float32); i=0
    while i<len(o):
        n=min(MAXB,len(o)-i)
        while n>1 and n*L[o[i+n-1]]>BUD[0]: n//=2
        b=o[i:i+n]
        x=tok.pad({k:[enc[k][j] for j in b] for k in enc.keys()},return_tensors="pt")
        x={k:v.to(dev,non_blocking=True) for k,v in x.items()}
        try:
            with torch.inference_mode(): R[b]=torch.softmax(mod(**x).logits.float(),-1).cpu().numpy()
        except torch.cuda.OutOfMemoryError:
            torch.cuda.empty_cache(); BUD[0]//=2; print("truko atminties, biudzetas ->",BUD[0]); continue
        i+=n
    return R
# patikra: ar fp16 duoda tuos pacius rezultatus kaip fp32
if dev=="cuda":
    s=np.random.default_rng(1).choice(len(D),500,replace=False); t=time.time(); R16=prognoze(s,m); t16=time.time()-t
    m32=ikelti(False); t=time.time(); R32=prognoze(s,m32); t32=time.time()-t; del m32; torch.cuda.empty_cache()
    print(f"fp16 vs fp32: argmax sutampa {np.mean(R16.argmax(1)==R32.argmax(1)):.1%} | max |dp_Explicit| {np.abs(R16[:,vardai.index('Explicit')]-R32[:,vardai.index('Explicit')]).max():.4f} | greitis fp16 {t16:.1f}s, fp32 {t32:.1f}s")
tv=np.array([len(q)+len(a) for q,a in zip(Q,A)]); tvarka=np.argsort(tv)
DAL=10000; P=np.zeros((len(D),K),dtype=np.float32); t0=time.time()
for d0 in range(0,len(D),DAL):
    f=TMP/f"dalis_{d0}.npy"; idx=tvarka[d0:d0+DAL]
    if f.exists(): P[idx]=np.load(f); continue
    R=prognoze(idx,m); np.save(f,R); P[idx]=R
    print(f"{min(d0+DAL,len(D))}/{len(D)} poru | {time.time()-t0:.0f} s")
P=pd.DataFrame(P,columns=vardai)
D["strategija"]=P.idxmax(1).values; D["p_Explicit"]=P["Explicit"].values
D["nusisneka"]=(D.strategija!="Explicit").astype(int); D["p_neaisku"]=1-D.p_Explicit
D.drop(columns=["klausimas","atsakymas"]).join(P.add_prefix("p9_")).to_csv(ROOT/"data/processed/skambuciai/SP500_strategijos.csv",index=False)
V=D[D.vertinama].copy(); V["log_ilgis"]=np.log(V.zodziu)
S=V.groupby(["sesija","simbolis","data"]).agg(n_vert=("nusisneka","size"),nus_dalis=("nusisneka","mean"),p_neaisku=("p_neaisku","mean"),log_ilgis=("log_ilgis","mean")).reset_index()
S.to_csv(ROOT/"results/skambuciai_lygis.csv",index=False)
print("\nskambuciu:",len(S),"| su >=8 vertinamu poru:",(S.n_vert>=8).sum())
print("NUSISNEKA dalis skambutyje:",S.nus_dalis.describe().round(3).to_dict())
print("strategiju pasiskirstymas (vertinamos):\n",V.strategija.value_counts(normalize=True).round(3).to_string())
print("koreliacija nus_dalis ir log_ilgis:",round(S[["nus_dalis","log_ilgis"]].corr().iloc[0,1],3))