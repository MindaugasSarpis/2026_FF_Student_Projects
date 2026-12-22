# 33_pmqs.py - kuris JK premjeras labiausiai nusisneka (PMQs 1979-2016): duomenys + registracija + modelis + analize + grafikai
import os; os.environ["TOKENIZERS_PARALLELISM"]="true"
import sys, json, datetime, pathlib, re, numpy as np, pandas as pd, torch, time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from analizuoti import esme, vertinama
ROOT=pathlib.Path(__file__).resolve().parents[1]; OUT=ROOT/"data/processed/pmqs"; OUT.mkdir(parents=True,exist_ok=True); (ROOT/"results").mkdir(exist_ok=True)
PR=ROOT/"results/preregistracija_pmqs.md"
REG=f"""# Isankstine registracija: kuris JK premjeras labiausiai nusisneka (PMQs 1979-2016)
Uzrasyta {datetime.datetime.now():%Y-%m-%d %H:%M}, PRIES leidziant modeli ir ziurint bet kokius rezultatus.
Duomenys: ConvoKit parliament-corpus. Poros, kur atsako premjeras savo kadencijos metu (Thatcher, Major, Blair, Brown, Cameron, May).
Atmetama: formuliniai "engagements" klausimai/atsakymai, atsakymai >1000 zodziu, nevertinamos poros (filtras kaip analizuoti.py).
Klausejo puse pagal partija: premjero partija = savi; pagrindine opozicine partija (Labour/Conservative) = opozicija; kiti = kiti.
Matas: NUSISNEKA (clarity_v2, argmax != Explicit).
H1 (metodikos kontrole): opozicijos klausimams premjerai dazniau nusisneka nei saviems. Logit NUSISNEKA ~ opozicija + premjeras + log(ilgis),
  SE klasterizuotos pagal posedzio diena (tik savi+opozicija). Spejimas beta>0, vienpusis alfa=0.05.
H2 (pagrindine): premjerai skiriasi. LR testas premjero veiksniui (modelis su klausejo puse ir ilgiu), alfa=0.05. Eiliskumas nespejamas;
  rodoma kiekvieno premjero dalis su 95 % bootstrap PI (bootstrap pagal posedzio dienas).
Absoliutus lygis neinterpretuojamas - tik palyginimas toje pacioje aplinkoje.
"""
if not PR.exists(): PR.write_text(REG,encoding="utf-8"); print("isankstine registracija irasyta")
PM={"Thatcher":("1979-05-04","1990-11-28","conservative"),"Major":("1990-11-28","1997-05-02","conservative"),"Blair":("1997-05-02","2007-06-27","labour"),
    "Brown":("2007-06-27","2010-05-11","labour"),"Cameron":("2010-05-11","2016-07-13","conservative"),"May":("2016-07-13","2019-07-24","conservative")}
CF=OUT/"PM_poros.csv"
if not CF.exists():
    from convokit import download
    kel=download("parliament-corpus"); print("korpusas:",kel)
    vardai={}
    sp=os.path.join(kel,"speakers.json") if os.path.exists(os.path.join(kel,"speakers.json")) else os.path.join(kel,"users.json")
    if os.path.exists(sp):
        for k,v in json.load(open(sp,encoding="utf-8")).items():
            m=v.get("meta",v) if isinstance(v,dict) else {}; pp=m.get("parties"); vardai[k]=dict(vardas=m.get("name") or k,partija=(pp[-1] if isinstance(pp,list) and pp else pp))
    U={}
    with open(os.path.join(kel,"utterances.jsonl"),encoding="utf-8") as f:
        for l in f:
            u=json.loads(l); m=u.get("meta",{}); s=u.get("speaker") or u.get("user"); vi=vardai.get(s,{})
            U[u["id"]]=dict(vardas=vi.get("vardas",s),t=u.get("text",""),laikas=u.get("timestamp"),nxt=m.get("next_id"),q=m.get("is_question"),
                partija=m.get("party") or vi.get("partija"),inc=m.get("is_incumbent"),oppn=m.get("is_oppn"))
    print("repliku:",len(U))
    E=[]
    for i,u in U.items():
        if not u["q"] or not u["nxt"] or u["nxt"] not in U: continue
        a=U[u["nxt"]]; E.append(dict(qa_id=i,laikas=u["laikas"],klausejas=u["vardas"],kl_partija=u["partija"],inc=u["inc"],oppn=u["oppn"],klausimas=u["t"],atsakovas=a["vardas"],atsakymas=a["t"]))
    D=pd.DataFrame(E); del U
    D["data"]=pd.to_datetime(pd.to_numeric(D.laikas,errors="coerce"),unit="s") if pd.to_numeric(D.laikas,errors="coerce").notna().mean()>.5 else pd.to_datetime(D.laikas,errors="coerce")
    D["premjeras"]=None
    for p,(a,b,_) in PM.items(): D.loc[D.atsakovas.astype(str).str.contains(rf"\b{p}\b")&(D.data>=a)&(D.data<b),"premjeras"]=p
    print("klausimo-atsakymo poru:",len(D),"|",D.data.min(),"-",D.data.max()); print("premjeru poros:\n",D.premjeras.value_counts().to_string())
    if D.premjeras.notna().sum()<1000:
        print("PER MAZAI premjeru poru. Dazniausi atsakinetojai:\n",D.atsakovas.value_counts().head(20).to_string()); sys.exit()
    D=D[D.premjeras.notna()].copy(); D.to_csv(CF,index=False)
D=pd.read_csv(CF,parse_dates=["data"])
D["klausimas"]=D.klausimas.fillna("").astype(str); D["atsakymas"]=D.atsakymas.fillna("").astype(str)
print("klauseju partijos (top 10):",D.kl_partija.astype(str).str.lower().value_counts().head(10).to_dict())
eng=D.klausimas.str.contains("official engagements",case=False)|D.atsakymas.str.contains(r"had meetings with ministerial colleagues|I have been asked to reply",case=False)
D["zodziu"]=D.atsakymas.str.split().str.len()
n0=len(D); D=D[~eng&(D.zodziu>=1)&(D.zodziu<=1000)].reset_index(drop=True); print(f"atmesta engagements/ilgu: {n0-len(D)} | liko {len(D)}")
tiesa=lambda v: str(v).strip().lower() in ("true","1","1.0")
def puse(r):
    p=str(r.kl_partija).lower(); mano=PM[r.premjeras][2]; opo="labour" if mano=="conservative" else "conservative"
    if p not in ("nan","none",""): return "savi" if mano in p else ("opozicija" if opo in p else "kiti")
    if "oppn" in r and tiesa(r.oppn): return "opozicija"
    if "inc" in r and tiesa(r.inc): return "savi"
    return "kiti"
D["puse"]=D.apply(puse,axis=1); D["vertinama"]=D.klausimas.map(vertinama); print("klausejo puse:",D.puse.value_counts().to_dict())
if (D.puse=="kiti").mean()>0.9:
    print("NEPAVYKO nustatyti klausejo puses. Pavyzdziai:\n",D[["klausejas","kl_partija"]+[c for c in ("inc","oppn") if c in D]].head(10).to_string()); sys.exit()
SF=OUT/"PM_strategijos.csv"
if not SF.exists():
    from transformers import AutoTokenizer, AutoModelForSequenceClassification
    MOD=ROOT/"models/clarity_v2"; dev="cuda" if torch.cuda.is_available() else "cpu"; print("skaiciuojama su:",dev)
    tok=AutoTokenizer.from_pretrained(MOD)
    try: m=AutoModelForSequenceClassification.from_pretrained(MOD,attn_implementation="sdpa")
    except Exception: m=AutoModelForSequenceClassification.from_pretrained(MOD)
    m=(m.half() if dev=="cuda" else m).to(dev).eval(); vardai=[m.config.id2label[i] for i in range(m.config.num_labels)]; K=len(vardai)
    Q=D.klausimas.map(esme).tolist(); A=D.atsakymas.tolist(); BUD=[32768 if dev=="cuda" else 4096]
    enc=tok(Q,A,truncation="longest_first",max_length=512); L=np.array([len(x) for x in enc["input_ids"]]); o=np.argsort(L); P=np.zeros((len(D),K),np.float32); i=0; t0=time.time()
    while i<len(o):
        n=min(512,len(o)-i)
        while n>1 and n*L[o[i+n-1]]>BUD[0]: n//=2
        b=o[i:i+n]; x=tok.pad({k:[enc[k][j] for j in b] for k in enc.keys()},return_tensors="pt"); x={k:v.to(dev) for k,v in x.items()}
        try:
            with torch.inference_mode(): P[b]=torch.softmax(m(**x).logits.float(),-1).cpu().numpy()
        except torch.cuda.OutOfMemoryError: torch.cuda.empty_cache(); BUD[0]//=2; continue
        i+=n
        if (i//n)%50==0: print(f"{i}/{len(o)} | {time.time()-t0:.0f} s")
    P=pd.DataFrame(P,columns=vardai); pd.concat([D[["qa_id"]],P],axis=1).to_csv(SF,index=False); print(f"modelis baigtas per {time.time()-t0:.0f} s")
P=pd.read_csv(SF); D=D.merge(P,on="qa_id"); S9=[c for c in P.columns if c!="qa_id"]
D["strategija"]=D[S9].idxmax(1); D["nus"]=(D.strategija!="Explicit").astype(int); D["log_ilg"]=np.log(D.zodziu); D["diena"]=D.data.dt.date.astype(str)
V=D[D.vertinama].reset_index(drop=True); D[["qa_id","premjeras","puse","data","strategija","nus","zodziu","vertinama"]].to_csv(ROOT/"results/pmqs_poros.csv",index=False)
import statsmodels.formula.api as smf, statsmodels.api as sm, scipy.stats as st, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
EIL=[p for p in PM if p in V.premjeras.unique()]; R=["# Kuris JK premjeras labiausiai nusisneka? PMQs 1979-2016\n",f"Vertinamu poru: {len(V)} (is {len(D)}), posedziu dienu: {V.diena.nunique()}. Klausejo puse: {V.puse.value_counts().to_dict()}\n"]
W=V[V.puse.isin(["savi","opozicija"])].copy(); W["opozicija"]=(W.puse=="opozicija").astype(int)
h1=smf.glm("nus~opozicija+C(premjeras)+log_ilg",W,family=sm.families.Binomial()).fit(cov_type="cluster",cov_kwds={"groups":W.diena.astype("category").cat.codes})
b=h1.params.opozicija; p1=h1.pvalues.opozicija/2 if b>0 else 1-h1.pvalues.opozicija/2
R+=["## H1 (metodikos kontrole): opozicijos klausimai -> daugiau nusisnekejimo\n",f"Nusisneka: opozicijai {W[W.opozicija==1].nus.mean():.1%}, saviems {W[W.opozicija==0].nus.mean():.1%}",
    f"OR = {np.exp(b):.2f} [{np.exp(h1.conf_int().loc['opozicija',0]):.2f}; {np.exp(h1.conf_int().loc['opozicija',1]):.2f}], vienpusis p = {p1:.2g}",f"**Kriterijus: {'IVYKDYTAS' if (b>0 and p1<0.05) else 'NEIVYKDYTAS'}**\n"]
f1=smf.logit("nus~C(premjeras)+C(puse)+log_ilg",V).fit(disp=0); f0=smf.logit("nus~C(puse)+log_ilg",V).fit(disp=0)
lr=2*(f1.llf-f0.llf); dfp=f1.df_model-f0.df_model; p2=st.chi2.sf(lr,dfp)
rng=np.random.default_rng(1979); T=[]
for p in EIL:
    x=V[V.premjeras==p]; g=x.groupby("diena").nus.agg(["sum","count"]).values; bs=[]
    for _ in range(2000): s=g[rng.integers(0,len(g),len(g))]; bs.append(s[:,0].sum()/s[:,1].sum())
    sv=x[x.puse=="savi"].nus.mean(); op=x[x.puse=="opozicija"].nus.mean()
    T.append(dict(premjeras=p,poru=len(x),dienu=len(g),nusisneka=x.nus.mean(),pi_ap=np.percentile(bs,2.5),pi_vir=np.percentile(bs,97.5),opozicijai=op,saviems=sv,
        tusciai=x.strategija.isin(["General","Implicit"]).mean(),keicia_tema=x.strategija.isin(["Dodging","Deflection"]).mean(),atsisako=x.strategija.isin(["Declining to answer","Claims ignorance"]).mean()))
T=pd.DataFrame(T).sort_values("nusisneka",ascending=False)
R+=["## H2 (pagrindine): ar premjerai skiriasi\n",f"LR testas premjero veiksniui: chi2 = {lr:.1f}, df = {dfp:.0f}, p = {p2:.2g}",f"**Kriterijus: {'IVYKDYTAS' if p2<0.05 else 'NEIVYKDYTAS'}**\n",
    "Premjeru skirstinys (95 % bootstrap PI pagal posedzius; orientaciniai stulpeliai tusciai/keicia_tema/atsisako nepatvirtinti):\n","```",T.round(3).to_string(index=False),"```"]
V["metai"]=V.data.dt.year; M=V.groupby("metai").agg(nus=("nus","mean"),n=("nus","size"),pm=("premjeras",lambda s:s.mode()[0])).reset_index()
fig,ax=plt.subplots(1,2,figsize=(13,4.8)); y=np.arange(len(T))
ax[0].errorbar(T.nusisneka*100,y,xerr=[(T.nusisneka-T.pi_ap)*100,(T.pi_vir-T.nusisneka)*100],fmt="o",color="k",capsize=3,label="visi klausimai")
ax[0].scatter(T.opozicijai*100,y+.18,marker="s",color="tab:red",label="opozicijos klausimai"); ax[0].scatter(T.saviems*100,y-.18,marker="^",color="tab:blue",label="savos partijos klausimai")
ax[0].set_yticks(y); ax[0].set_yticklabels([f"{p} (n={n})" for p,n in zip(T.premjeras,T.poru)]); ax[0].invert_yaxis(); ax[0].set_xlabel("NUSISNEKA, % atsakymu"); ax[0].legend(fontsize=8); ax[0].set_title("Premjeru klausimu valanda 1979-2016")
spal=dict(zip(PM,["tab:blue","tab:cyan","tab:red","tab:orange","tab:green","tab:purple"]))
for p in EIL: z=M[M.pm==p]; ax[1].plot(z.metai,z.nus*100,"o-",color=spal[p],label=p)
ax[1].set_xlabel("metai"); ax[1].set_ylabel("NUSISNEKA, %"); ax[1].legend(fontsize=8); ax[1].set_title("Pagal metus")
plt.tight_layout(); plt.savefig(ROOT/"results/pmqs.png",dpi=150)
(ROOT/"results/pmqs_rezultatai.md").write_text("\n".join(R),encoding="utf-8"); print("\n".join(R)); print("\ngrafikas: results/pmqs.png")