# 26_skambuciai_patikra.py - kiek SubjECTive-QA skambuciu galima susieti su akciju kainomis
import pandas as pd, yfinance as yf, os, time
D=pd.read_csv("data/external/subjective/SubjQA.csv")
S=D.imone.str.extract(r"^(\S+)\s+(\d{4})\s+Q(\d)$"); S.columns=["tick","metai","q"]
D=pd.concat([D,S],axis=1); D["metai"]=D.metai.astype(float); D["q"]=D.q.astype(float)
print("poru:",len(D),"| neatpazinta imone:",D.tick.isna().sum())
sk=D.groupby(["tick","metai","q"]).size().reset_index(name="poru")
print("skambuciu:",len(sk),"| imoniu:",sk.tick.nunique())
print("metai:",sk.metai.min(),"-",sk.metai.max())
k=sk.groupby("tick").size()
print("skambuciu vienai imonei:",k.describe().round(1).to_dict())
print("imoniu su >=3 skambuciais:",(k>=3).sum(),"| su >=5:",(k>=5).sum())
print("poru viename skambutyje:",sk.poru.describe().round(1).to_dict())
os.makedirs("data/external/kainos",exist_ok=True); eil=[]
for t in sorted(sk.tick.unique()):
    m=sk[sk.tick==t]; a,b=int(m.metai.min()),int(m.metai.max())
    try: p=yf.download(t,start=f"{a}-01-01",end=f"{b+1}-12-31",progress=False,auto_adjust=True)
    except Exception as e: p=pd.DataFrame()
    n=len(p)
    if n: p.to_csv(f"data/external/kainos/{t}.csv")
    try: ed=yf.Ticker(t).get_earnings_dates(limit=100); nd=0 if ed is None else (ed.index.year<=b).sum()
    except Exception: nd=0
    eil.append(dict(tick=t,skambuciu=len(m),nuo=a,iki=b,kainu_dienu=n,datu_iki_b=nd))
    print(t,len(m),a,b,"kainos:",n,"datos:",nd); time.sleep(0.3)
R=pd.DataFrame(eil); R.to_csv("results/skambuciai_patikra.csv",index=False)
print("\nimoniu su kainomis:",(R.kainu_dienu>0).sum(),"/",len(R))
print("skambuciu su kainomis:",R[R.kainu_dienu>0].skambuciu.sum(),"/",R.skambuciu.sum())
print("imoniu su skambuciu datomis:",(R.datu_iki_b>0).sum())