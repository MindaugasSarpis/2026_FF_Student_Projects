# 30b_patikra.py - ar teisingai nustatyta ivykio diena (tikrinama BE hipotezes: ataskaitu diena akcijos svyruoja stipriau)
import pandas as pd, numpy as np
S=pd.read_csv("results/skambuciai_su_car.csv",parse_dates=["laikas"])
C=pd.read_csv("data/external/kainos/sp500_close.csv",index_col=0,parse_dates=True); R=C.pct_change(fill_method=None); dn=R.index.values
print("skambuciu laikas (valanda):\n",S.laikas.dt.hour.value_counts().sort_index().to_string())
eil=[];pv=[]
for _,r in S.iterrows():
    d=r.laikas; d0=np.datetime64(d.normalize()+(pd.Timedelta(days=1) if d.hour>=16 else pd.Timedelta(0))); i=np.searchsorted(dn,d0)
    a=(R[r.simbolis]-R["SPY"]).values
    eil.append({k:abs(a[i+k]) if 0<=i+k<len(a) else np.nan for k in range(-5,6)})
    if len(pv)<8: pv.append((r.simbolis,str(d),str(pd.Timestamp(dn[i]).date()),round(a[i]*100,2)))
A=pd.DataFrame(eil); vis=(R[S.simbolis.unique()].sub(R["SPY"],axis=0)).abs().stack().mean()
print("\nvidutine |anormali graza| % pagal diena nuo skambucio (0 = musu ivykio diena):\n",(A.mean()*100).round(2).to_string())
print(f"\nvidutine |anormali graza| bet kuria diena: {vis*100:.2f} %")
print(f"dienos 0 santykis su iprasta diena: {A[0].mean()/vis:.1f} karto | piko diena: {A.mean().idxmax()}")
print("\npavyzdziai (simbolis, skambucio laikas, diena 0, anormali graza dienai 0 %):"); [print(p) for p in pv]