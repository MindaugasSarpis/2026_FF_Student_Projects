# 30_sp500_hipoteze.py - isankstines registracijos testas: ar vadovu nusisnekejimas (lyginant su ju norma) prognozuoja akciju reakcija
import pandas as pd, numpy as np, yfinance as yf, os, statsmodels.formula.api as smf, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
S=pd.read_csv("results/skambuciai_lygis.csv"); S["laikas"]=pd.to_datetime(S.data); S=S[S.n_vert>=8].sort_values(["simbolis","laikas"]).reset_index(drop=True)
g=S.groupby("simbolis")
S["baze"]=g.nus_dalis.transform(lambda x:x.shift(1).rolling(4).mean()); S["baze_ilg"]=g.log_ilgis.transform(lambda x:x.shift(1).rolling(4).mean())
S["D"]=S.nus_dalis-S.baze; S["D_ilg"]=S.log_ilgis-S.baze_ilg; S=S.dropna(subset=["D","D_ilg"]).reset_index(drop=True)
print("skambuciu su baze:",len(S),"| imoniu:",S.simbolis.nunique())
KF="data/external/kainos/sp500_close.csv"; os.makedirs("data/external/kainos",exist_ok=True)
if os.path.exists(KF): C=pd.read_csv(KF,index_col=0,parse_dates=True)
else:
    C=yf.download(sorted(S.simbolis.unique())+["SPY"],start="2009-12-01",end="2025-02-28",auto_adjust=True,progress=True,threads=True)["Close"]; C.to_csv(KF)
truksta=[s for s in S.simbolis.unique() if s not in C or C[s].notna().sum()==0]; print("be kainu:",len(truksta),truksta)
R=C.pct_change(fill_method=None); dienos=R.index.values
def car(r):
    d=r.laikas; d0=np.datetime64(d.normalize()+(pd.Timedelta(days=1) if d.hour>=16 else pd.Timedelta(0)))
    i=np.searchsorted(dienos,d0)
    if r.simbolis not in R or i+1>=len(dienos): return np.nan
    a=R[r.simbolis].iloc[i:i+2]; m=R["SPY"].iloc[i:i+2]
    if a.isna().any(): return np.nan
    return (1+a).prod()-(1+m).prod()
S["CAR"]=S.apply(car,axis=1); S=S.dropna(subset=["CAR"]).reset_index(drop=True); S["absCAR"]=S.CAR.abs()
print("galutine imtis:",len(S),"skambuciu,",S.simbolis.nunique(),"imoniu")
L=["# Ar vadovu nusisnekejimas prognozuoja akciju reakcija (isankstines registracijos testas)\n",f"Imtis: {len(S)} skambuciu, {S.simbolis.nunique()} imoniu. Be kainu: {len(truksta)} imoniu.\n",
   f"D (nusisnekejimas - imones norma): vid {S.D.mean():.3f}, SD {S.D.std():.3f}. CAR[0,+1]: vid {S.CAR.mean():.4f}, SD {S.CAR.std():.4f}.\n"]
h1=smf.ols("CAR~D+D_ilg",S).fit(cov_type="cluster",cov_kwds={"groups":S.simbolis.astype("category").cat.codes})
b=h1.params.D; p1=h1.pvalues.D/2 if b<0 else 1-h1.pvalues.D/2
rng=np.random.default_rng(2026); X=np.c_[np.ones(len(S)),S.D_ilg.values]; y=S.CAR.values; Dv=S.D.values; idx=S.groupby("simbolis").indices
def beta(Dx): Z=np.c_[np.ones(len(S)),Dx,S.D_ilg.values]; return np.linalg.lstsq(Z,y,rcond=None)[0][1]
perm=[]
for _ in range(2000):
    Dp=Dv.copy()
    for ii in idx.values(): Dp[ii]=rng.permutation(Dv[ii])
    perm.append(beta(Dp))
pp=(np.sum(np.array(perm)<=b)+1)/2001
L+=["\n## H1 (pagrindine): CAR ~ D + D_ilg, klasterizuotos SE pagal imone, spejimas beta_D < 0\n",
    f"beta_D = {b:.4f} (SE {h1.bse.D:.4f}), 95 % PI [{h1.conf_int().loc['D',0]:.4f}; {h1.conf_int().loc['D',1]:.4f}]",
    f"Vienpusis p = {p1:.4f} | permutacinis vienpusis p = {pp:.4f} (2000 permutaciju imones viduje)",
    f"Prasme: D padidejus 10 proc. punktu, CAR keiciasi {b*0.1*100:+.2f} proc. punkto.",
    f"**Kriterijus (p < 0.05, beta_D < 0): {'IVYKDYTAS' if (b<0 and p1<0.05) else 'NEIVYKDYTAS'}**\n"]
h2=smf.ols("absCAR~D",S).fit(cov_type="cluster",cov_kwds={"groups":S.simbolis.astype("category").cat.codes})
p2=h2.pvalues.D/2 if h2.params.D>0 else 1-h2.pvalues.D/2
L+=["## H2 (antrine): |CAR| ~ D, spejimas beta_D > 0\n",f"beta_D = {h2.params.D:.4f} (SE {h2.bse.D:.4f}), vienpusis p = {p2:.4f}",
    f"**Kriterijus: {'IVYKDYTAS' if (h2.params.D>0 and p2<0.05) else 'NEIVYKDYTAS'}**\n"]
lo,hi=S.CAR.quantile([.01,.99]); W=S.assign(CAR=S.CAR.clip(lo,hi))
hw=smf.ols("CAR~D+D_ilg",W).fit(cov_type="cluster",cov_kwds={"groups":W.simbolis.astype("category").cat.codes})
L+=["## Papildoma (NEREGISTRUOTA, tik tyrinejimui)\n",f"CAR apkarpytas 1-99 %: beta_D = {hw.params.D:.4f}, dvipusis p = {hw.pvalues.D:.4f}",
    f"Absoliutus lygis vietoj D (CAR ~ nus_dalis): beta = {smf.ols('CAR~nus_dalis',S).fit(cov_type='cluster',cov_kwds={'groups':S.simbolis.astype('category').cat.codes}).params.nus_dalis:.4f}"]
S["decilis"]=pd.qcut(S.D,10,labels=False)+1; T=S.groupby("decilis").agg(D=("D","mean"),CAR=("CAR","mean"),se=("CAR",lambda x:x.std()/np.sqrt(len(x))),n=("CAR","size"))
L+=["\nVidutinis CAR pagal D decilius (1 = daug mazesnis nusisnekejimas nei iprastai, 10 = daug didesnis):\n","```",T.round(4).to_string(),"```"]
fig,ax=plt.subplots(figsize=(7,4)); ax.errorbar(T.index,T.CAR*100,yerr=1.96*T.se*100,fmt="o-",capsize=3); ax.axhline(0,color="grey",lw=.8)
ax.set_xlabel("D decilis (1 = aiskiau nei iprastai, 10 = labiau nusisneka nei iprastai)"); ax.set_ylabel("CAR[0,+1], %"); ax.set_title(f"Akciju reakcija po skambucio pagal nusisnekejimo pokyti (n={len(S)})")
plt.tight_layout(); plt.savefig("results/skambuciai_decilai.png",dpi=150)
S.to_csv("results/skambuciai_su_car.csv",index=False); open("results/skambuciai_rezultatai.md","w",encoding="utf-8").write("\n".join(L)); print("\n".join(L))