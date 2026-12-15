# 19 zingsnis: ar irankis skiria kalbetojus? NUSISNEKA dalis kiekvienam liudytojui + grupiu palyginimas (politikai ir mokslininkai)
# Ivestis: results/profiliai/<Vardas>_atsakymai.csv (sukuria analizuoti.py). Isvestis: results/kalbetojai.md ir results/kalbetojai.png
import pathlib, numpy as np, pandas as pd, statsmodels.formula.api as smf, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
ROOT=pathlib.Path(__file__).resolve().parents[1]; RES=ROOT/"results"; rng=np.random.default_rng(80085)
# Johnson imamas is 18 zingsnio (tik COVID tyrimas, tas pats skaitytuvas) kad salygos butu vienodos
GRUPE={"Johnson_patikra":"politikas","Hancock":"politikas","Sunak":"politikas","Gove":"politikas","Vallance":"mokslininkas","Whitty":"mokslininkas","Harries":"mokslininkas","Van-Tam":"mokslininkas"}
D=[]
for v,g in GRUPE.items():
    f=RES/"profiliai"/f"{v}_atsakymai.csv"
    if not f.exists(): print("nera",f.name); continue
    d=pd.read_csv(f); d=d[d.vertinama]; D.append(d.assign(kalbetojas=v.replace("_patikra",""),grupe=g,neaisku=(d.strategija!="Explicit").astype(int)))
D=pd.concat(D,ignore_index=True); D["lz"]=np.log1p(D.zodziu)
# klausimo tipas (is anksto apibrezta kontrole): klausimo ilgis, taip/ne forma, atsakomybes zodziai
import re
from analizuoti import esme
q=D.klausimas.astype(str).map(esme)
D["kl_ilgis"]=np.log1p(q.str.split().str.len())
D["taip_ne"]=q.str.contains(r"(?:^|[.?!]\s+)(?:did|do|does|is|are|was|were|have|has|had|would|could|can|will|should)\b",case=False,regex=True).astype(int)
D["atsakomybe"]=q.str.contains(r"\b(?:mistake|wrong|fail|failed|failure|blame|responsib|accept|regret|apolog|why didn't|why did you not|should have|too late|delay)",case=False,regex=True).astype(int)
D["is_ilgio"]=smf.logit("neaisku~lz",D).fit(disp=0).predict(D)   # kiek neaiskiu butu tiketina vien pagal ilgi
def ci(x,B=2000): x=np.asarray(x,float); b=[rng.choice(x,len(x)).mean() for _ in range(B)]; return x.mean(),*np.percentile(b,[2.5,97.5])
T=[]
for v,d in D.groupby("kalbetojas"):
    m,lo,hi=ci(d.neaisku); T.append(dict(kalbetojas=v,grupe=d.grupe.iloc[0],poros=len(d),nusisneka=m,lo=lo,hi=hi,vid_zodziu=d.zodziu.mean(),pagal_ilgi=d.is_ilgio.mean()))
T=pd.DataFrame(T).sort_values("nusisneka")
L=["# Ar įrankis skiria kalbėtojus?\n","| Kalbėtojas | Grupė | Porų | NUSIŠNEKA [95 % int.] | Vid. žodžių | Tikėtina vien pagal ilgį |","|---|---|---|---|---|---|"]
L+=[f"| {r.kalbetojas} | {r.grupe} | {r.poros} | {r.nusisneka:.0%} [{r.lo:.0%}–{r.hi:.0%}] | {r.vid_zodziu:.0f} | {r.pagal_ilgi:.0%} |" for r in T.itertuples()]
P,M=D[D.grupe=="politikas"],D[D.grupe=="mokslininkas"]
if len(P) and len(M):
    b=[]
    for _ in range(2000):   # bootstrap kalbetoju viduje
        b.append(np.mean([rng.choice(g.neaisku.values,len(g)).mean() for _,g in P.groupby("kalbetojas")])-np.mean([rng.choice(g.neaisku.values,len(g)).mean() for _,g in M.groupby("kalbetojas")]))
    dd=P.groupby("kalbetojas").neaisku.mean().mean()-M.groupby("kalbetojas").neaisku.mean().mean(); lo,hi=np.percentile(b,[2.5,97.5])
    r=smf.logit("neaisku~C(grupe,Treatment('mokslininkas'))+lz",D).fit(disp=0,cov_type="cluster",cov_kwds={"groups":pd.factorize(D.kalbetojas)[0]})
    k=r.params.iloc[1]; pk=r.pvalues.iloc[1]
    r2=smf.logit("neaisku~C(grupe,Treatment('mokslininkas'))+lz+kl_ilgis+taip_ne+atsakomybe",D).fit(disp=0,cov_type="cluster",cov_kwds={"groups":pd.factorize(D.kalbetojas)[0]})
    k2=r2.params.iloc[1]; pk2=r2.pvalues.iloc[1]
    kt=D.groupby("grupe")[["taip_ne","atsakomybe"]].mean()
    L+=[f"\nPolitikai ir mokslininkai (kalbėtojų vidurkių skirtumas): {dd:+.0%} [{lo:+.0%}; {hi:+.0%}]",
        f"Kontroliuojant atsakymo ilgį (logistinė regresija, paklaidos sugrupuotos pagal kalbėtoją): politikų šansų santykis {np.exp(k):.2f}, p = {pk:.4f}",
        f"Papildomai kontroliuojant klausimo tipą (klausimo ilgis, taip/ne forma, atsakomybės žodžiai): šansų santykis {np.exp(k2):.2f}, p = {pk2:.4f}",
        f"Klausimų skirtumai: taip/ne klausimų politikams {kt.loc['politikas','taip_ne']:.0%}, mokslininkams {kt.loc['mokslininkas','taip_ne']:.0%}; atsakomybės klausimų politikams {kt.loc['politikas','atsakomybe']:.0%}, mokslininkams {kt.loc['mokslininkas','atsakomybe']:.0%}",
        "Dėmesio: kalbėtojų tik 7, todėl pagal kalbėtoją sugrupuotų paklaidų p reikšmės apytikslės.",
        "\nPastaba: kalbėtojams užduodami skirtingi klausimai (politikams daugiau apie sprendimus ir atsakomybę), todėl skirtumas parodo ir klausimų, ne tik kalbėtojo įtaką."]
fig,ax=plt.subplots(figsize=(7,0.5*len(T)+1.2)); c={"politikas":"#c0392b","mokslininkas":"#2471a3"}
for i,r in enumerate(T.itertuples()): ax.errorbar(r.nusisneka,i,xerr=[[r.nusisneka-r.lo],[r.hi-r.nusisneka]],fmt="o",color=c[r.grupe],capsize=3); ax.plot(r.pagal_ilgi,i,"x",color="grey")
ax.set_yticks(range(len(T)),T.kalbetojas); ax.set_xlabel("Neatsako tiesiogiai (dalis atsakymų)"); ax.set_xlim(0,1); ax.grid(axis="x",alpha=.3)
ax.set_title("Taškas: įrankis (95 % int.), x: tikėtina vien pagal ilgį\nraudona: politikai, mėlyna: mokslininkai",fontsize=9); fig.tight_layout(); fig.savefig(RES/"kalbetojai.png",dpi=150)
txt="\n".join(L); (RES/"kalbetojai.md").write_text(txt,encoding="utf-8"); print(txt); print("\nIssaugota: results/kalbetojai.md, results/kalbetojai.png")