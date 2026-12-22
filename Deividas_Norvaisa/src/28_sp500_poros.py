# 28_sp500_poros.py - S&P 500 skambuciai -> klausimo/atsakymo poros (Q&A dalis), + isankstine registracija
# greita versija: lygiagretus parquet parsisiuntimas, tik reikalingi stulpeliai, skaidymas visais branduoliais
import pandas as pd, ast, hashlib, os, glob, datetime
from multiprocessing import Pool
PR="results/preregistracija_skambuciai.md"
TEKSTAS=f"""# Isankstine registracija: ar vadovu nusisnekejimas prognozuoja akciju reakcija
Uzrasyta {datetime.datetime.now():%Y-%m-%d %H:%M}, PRIES skaiciuojant bet kokius rezultatus.
Imtis: kurry/sp500_earnings_transcripts, imones kuriu md5(simbolis)%5==0, 2010-2024 m.
Matas: skambucio NUSISNEKA dalis (vertinamos Q&A poros, clarity_v2, argmax != Explicit).
Signalas D = skambucio dalis - tos pacios imones 4 ankstesniu skambuciu vidurkis.
Rezultatas CAR[0,+1] = akcijos graza - SPY graza; diena 0 = pirma prekybos diena, prasidedanti po skambucio (jei skambutis po 16:00 - kita diena).
Atmetami: skambuciai su <8 vertinamu poru; pirmi 4 imones skambuciai (nera bazes).
H1 (pagrindine): CAR ~ D + D_log_ilgio, klasterizuotos SE pagal imone; spejimas beta_D < 0; vienpusis alfa = 0.05. Papildomai permutacinis testas (D maisoma tarp tos pacios imones skambuciu).
H2 (antrine): |CAR| ~ D, spejimas beta_D > 0.
Neigiamas rezultatas bus pranesamas taip pat kaip teigiamas.
"""
imti=lambda s: isinstance(s,str) and int(hashlib.md5(s.encode()).hexdigest(),16)%5==0
op=lambda s: s.lower().startswith("operator")
def poros(sc):
    try: sc=ast.literal_eval(sc) if isinstance(sc,str) else list(sc)
    except Exception: return []
    sp=[(x.get("speaker") or "").strip() for x in sc]; tx=[(x.get("text") or "").strip() for x in sc]
    st=next((i for i in range(1,len(sc)) if op(sp[i]) and "question" in tx[i].lower()),None)
    if st is None: return []
    vad={s for s in sp[:st] if not op(s)}; P=[]; i=st
    while i<len(sp):
        if not op(sp[i]): i+=1; continue
        otx=tx[i].lower(); j=i+1; blokas=[]
        while j<len(sp) and not op(sp[j]): blokas.append((sp[j],tx[j])); j+=1
        i=j
        if not blokas: continue
        an=next((s for s,_ in blokas if s.split() and s.split()[-1].lower() in otx),None)
        if an is None: an=next((s for s,_ in blokas if s not in vad),None)
        if an is None: continue
        kl=[];ats=[];kas=[]
        for s,t in blokas:
            if s==an:
                if kl and ats: P.append((an," ".join(kl)," ".join(ats),"; ".join(dict.fromkeys(kas)))); kl=[];ats=[];kas=[]
                kl.append(t)
            elif kl: ats.append(t); kas.append(s)
        if kl and ats: P.append((an," ".join(kl)," ".join(ats),"; ".join(dict.fromkeys(kas))))
    return P
def apdoroti(r):
    s,m,q,d,sc=r; ses=f"{s} {str(d)[:10]}"
    return [dict(qa_id=f"{ses} {k}",sesija=ses,simbolis=s,data=d,metai=m,ketv=q,klausejas=an,klausimas=kl,atsakymas=at,atsakovas=kas) for k,(an,kl,at,kas) in enumerate(poros(sc))]
if __name__=="__main__":
    os.makedirs("data/processed/skambuciai",exist_ok=True); os.makedirs("results",exist_ok=True)
    if not os.path.exists(PR): open(PR,"w",encoding="utf-8").write(TEKSTAS); print("isankstine registracija irasyta:",PR)
    from huggingface_hub import snapshot_download
    print("siunciu parquet failus (lygiagreciai)...")
    kel=snapshot_download("kurry/sp500_earnings_transcripts",repo_type="dataset",allow_patterns=["*.parquet"],local_dir="data/external/sp500",max_workers=16)
    F=sorted(glob.glob(os.path.join(kel,"**","*.parquet"),recursive=True)); print("failu:",len(F))
    R=[]
    for f in F:
        x=pd.read_parquet(f,columns=["symbol","year","quarter","date","structured_content"])
        x=x[x.symbol.map(imti)&x.year.between(2010,2024)]
        R+=list(x.itertuples(index=False,name=None)); print(os.path.basename(f),"atrinkta skambuciu:",len(x))
    print("skambuciu imtyje:",len(R),"| branduoliu:",os.cpu_count())
    with Pool(os.cpu_count()) as p: rez=p.map(apdoroti,R,chunksize=20)
    be_qa=sum(1 for z in rez if not z); D=pd.DataFrame([e for z in rez for e in z])
    D.to_csv("data/processed/skambuciai/SP500.csv",index=False)
    print("\nskambuciu:",len(R),"| be Q&A:",be_qa,"| imoniu:",D.simbolis.nunique(),"| poru:",len(D))
    k=D.groupby("simbolis").sesija.nunique(); print("skambuciu vienai imonei:",k.describe().round(1).to_dict())
    print("poru skambutyje:",D.groupby("sesija").size().describe().round(1).to_dict())
    for _,x in D.sample(3,random_state=1).iterrows():
        print("\n---",x.sesija,"| klausia:",x.klausejas,"| atsako:",x.atsakovas,"\nK:",x.klausimas[:300],"\nA:",x.atsakymas[:300])