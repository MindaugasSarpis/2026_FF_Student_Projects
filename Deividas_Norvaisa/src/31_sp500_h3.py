# 31_sp500_h3.py - antras isankstinai registruotas testas: atviru atsisakymu dalis + pelno netiketumo kontrole
import pandas as pd, numpy as np, yfinance as yf, os, time, datetime, statsmodels.formula.api as smf
PR="results/preregistracija_skambuciai.md"; t=open(PR,encoding="utf-8").read()
if "## H3" not in t:
    open(PR,"a",encoding="utf-8").write(f"""
## H3 (antras testas, uzregistruotas {datetime.datetime.now():%Y-%m-%d %H:%M}, po neigiamo H1 rezultato, PRIES skaiciuojant H3)
Matas: atviru atsisakymu dalis skambutyje (Declining to answer + Claims ignorance tarp vertinamu poru). D_ats = dalis - tos pacios imones 4 ankstesniu skambuciu vidurkis.
Kontrole: pelno netiketumas is yfinance (Surprise %): indikatoriai teigiamas/neigiamas + dydis apkarpytas [-50;50]. Siejama su artimiausia data +-3 d.; skambuciai be netiketumo atmetami.
Modelis: CAR[0,+1] ~ D_ats + sur_teig + sur_neig + sur_dydis + D_ilg, klasterizuotos SE pagal imone. Spejimas beta < 0, vienpusis alfa = 0.025 (Bonferroni dviem testams). Papildomai permutacinis testas imones viduje.
H1 rezultatas lieka nepakeistas ir bus pranesamas.
"""); print("H3 registracija irasyta")
V=pd.read_csv("data/processed/skambuciai/SP500_strategijos.csv"); V=V[V.vertinama]
V["ats"]=V.strategija.isin(["Declining to answer","Claims ignorance"]).astype(int)
L=V.groupby(["sesija","simbolis","data"]).agg(n_vert=("ats","size"),ats_dalis=("ats","mean")).reset_index()
L["laikas"]=pd.to_datetime(L.data); L=L[L.n_vert>=8].sort_values(["simbolis","laikas"])
L["baze_ats"]=L.groupby("simbolis").ats_dalis.transform(lambda x:x.shift(1).rolling(4).mean()); L["D_ats"]=L.ats_dalis-L.baze_ats
S=pd.read_csv("results/skambuciai_su_car.csv").merge(L[["sesija","ats_dalis","D_ats"]],on="sesija").dropna(subset=["D_ats"])
S["laikas"]=pd.to_datetime(S.data); print("skambuciu su CAR ir D_ats:",len(S))
EF="data/external/kainos/eps.csv"
if os.path.exists(EF): E=pd.read_csv(EF,parse_dates=["edata"])
else:
    E=[]
    for s in sorted(S.simbolis.unique()):
        try:
            e=yf.Ticker(s).get_earnings_dates(limit=100)
            if e is None or e.empty: print(s,"nera"); continue
            ix=e.index.tz_convert("America/New_York").tz_localize(None) if e.index.tz is not None else e.index
            E.append(pd.DataFrame({"simbolis":s,"edata":ix.normalize(),"surprise":pd.to_numeric(e["Surprise(%)"],errors="coerce").values}))
            print(s,len(e))
        except Exception as x: print(s,"klaida",str(x)[:60])
        time.sleep(0.3)
    E=pd.concat(E).dropna(subset=["surprise"]); E.to_csv(EF,index=False)
S["cdata"]=S.laikas.dt.normalize(); S=S.sort_values("cdata"); E=E.sort_values("edata")
S=pd.merge_asof(S,E,left_on="cdata",right_on="edata",by="simbolis",direction="nearest",tolerance=pd.Timedelta(days=3))
n0=len(S); S=S.dropna(subset=["surprise"]).reset_index(drop=True); print(f"su netiketumu: {len(S)} is {n0}")
S["sur_teig"]=(S.surprise>0).astype(int); S["sur_neig"]=(S.surprise<0).astype(int); S["sur_dydis"]=S.surprise.clip(-50,50)
gr={"groups":S.simbolis.astype("category").cat.codes}
h3=smf.ols("CAR~D_ats+sur_teig+sur_neig+sur_dydis+D_ilg",S).fit(cov_type="cluster",cov_kwds=gr)
b=h3.params.D_ats; p=h3.pvalues.D_ats/2 if b<0 else 1-h3.pvalues.D_ats/2
Z0=np.c_[np.ones(len(S)),S[["sur_teig","sur_neig","sur_dydis","D_ilg"]].values]; y=S.CAR.values; Dv=S.D_ats.values; idx=S.groupby("simbolis").indices; rng=np.random.default_rng(2026)
def beta(Dx): return np.linalg.lstsq(np.c_[Z0,Dx],y,rcond=None)[0][-1]
perm=[]
for _ in range(2000):
    Dp=Dv.copy()
    for ii in idx.values(): Dp[ii]=rng.permutation(Dv[ii])
    perm.append(beta(Dp))
pp=(np.sum(np.array(perm)<=b)+1)/2001
R=["# H3: atviri atsisakymai + pelno netiketumo kontrole (isankstine registracija)\n",f"Imtis: {len(S)} skambuciu, {S.simbolis.nunique()} imoniu (be netiketumo duomenu atmesta {n0-len(S)}).",
   f"Atsisakymu dalis skambutyje: vid {S.ats_dalis.mean():.3f}; D_ats SD {S.D_ats.std():.3f}.",
   f"Netiketumo kontrole veikia? R2 su kontrole {h3.rsquared:.3f}; sur_neig koef {h3.params.sur_neig:.4f}, sur_teig koef {h3.params.sur_teig:.4f}.\n",
   f"beta_D_ats = {b:.4f} (SE {h3.bse.D_ats:.4f}), 95 % PI [{h3.conf_int().loc['D_ats',0]:.4f}; {h3.conf_int().loc['D_ats',1]:.4f}]",
   f"Vienpusis p = {p:.4f} | permutacinis vienpusis p = {pp:.4f}",
   f"Prasme: atsisakymu daliai padidejus 10 proc. punktu, CAR keiciasi {b*0.1*100:+.2f} proc. punkto.",
   f"**Kriterijus (p < 0.025, beta < 0): {'IVYKDYTAS' if (b<0 and p<0.025) else 'NEIVYKDYTAS'}**\n","## Papildoma (NEREGISTRUOTA)"]
hx=smf.ols("CAR~D+sur_teig+sur_neig+sur_dydis+D_ilg",S).fit(cov_type="cluster",cov_kwds=gr)
R+=[f"H1 matas (visas nusisnekejimas) su netiketumo kontrole: beta_D = {hx.params.D:.4f}, dvipusis p = {hx.pvalues.D:.4f}"]
open("results/skambuciai_h3.md","w",encoding="utf-8").write("\n".join(R)); print("\n".join(R))