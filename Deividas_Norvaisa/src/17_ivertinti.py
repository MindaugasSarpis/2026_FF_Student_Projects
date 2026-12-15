# 17 zingsnis: irankio patikra su zmoniu zymemis
# Lygiai: 2 klases (aiskiai ar ne), irankio grupes, 3 klases, 9 strategijos
# Zmoniu sutarimas: Krippendorffo alfa (leidzia skirtinga zymetoju skaiciu poroms) + sujungtas porinis kapa
# Modelis lyginamas su kiekvieno zmogaus zymemis taip pat, kaip zmones tarpusavyje; bazinis lygis: atsakymo ilgis
# Paleidimas: python src\17_ivertinti.py [autoriaus_vardas_formose] [pakartotinio_vertinimo_vardas]
import sys, pathlib, itertools, numpy as np, pandas as pd
from sklearn.metrics import cohen_kappa_score
ROOT=pathlib.Path(__file__).resolve().parents[1]; RES=ROOT/"results"; rng=np.random.default_rng(80085)
AUT=sys.argv[1] if len(sys.argv)>1 else "jonasBiliunas"; RETEST=sys.argv[2] if len(sys.argv)>2 else "autorius"
Z=pd.read_csv(RES/"zymes_visu.csv",dtype=str); M=pd.read_csv(RES/"profiliai"/"Johnson_atsakymai.csv"); M["qa_id"]=M.qa_id.astype(str)
EV2CL={"Explicit":"Clear Reply","Claims ignorance":"Clear Non-Reply","Declining to answer":"Clear Non-Reply","Clarification":"Clear Non-Reply"}
GR={"Explicit":"aiskiai","General":"tuscia kalba","Implicit":"tuscia kalba","Dodging":"keicia tema","Deflection":"keicia tema",
    "Claims ignorance":"nezino","Declining to answer":"atsisako","Partial/half-answer":"kita","Clarification":"kita"}
LYG={"2 klases (aiskiai ar ne)":lambda s:"aiskiai" if s=="Explicit" else "neaiskiai","Irankio grupes":GR.get,
     "3 klases (CLARITY)":lambda s:EV2CL.get(s,"Ambivalent"),"9 strategijos":lambda s:s}
R=Z[Z.zymetojas==RETEST]; H=Z[Z.zymetojas!=RETEST]; ids=sorted(H.qa_id.unique(),key=int)
vert=H[H.zyme!="nevertinama"]; U={i:g.set_index("zymetojas").zyme.to_dict() for i,g in vert.groupby("qa_id")}   # poros -> {zmogus: zyme}
mod=M.set_index("qa_id").reindex(ids)

def alfa(units):   # Krippendorffo alfa, nominalioji skale
    o={}; 
    for v in units:
        v=[x for x in v if x is not None]; m=len(v)
        if m<2: continue
        for a,b in itertools.permutations(range(m),2): o[(v[a],v[b])]=o.get((v[a],v[b]),0)+1/(m-1)
    if not o: return np.nan
    n=sum(o.values()); nc={}
    for (a,b),w in o.items(): nc[a]=nc.get(a,0)+w
    Do=1-sum(w for (a,b),w in o.items() if a==b)/n; De=1-sum(x*(x-1) for x in nc.values())/(n*(n-1))
    return 1-Do/De if De>0 else np.nan
def poros_zz(it,f):   # visos zmogus-zmogus poros (abiem kryptim)
    P=[(f(a),f(b)) for i in it for a,b in itertools.permutations(U[i].values(),2)]; return P
def poros_mz(it,f,stulp):
    return [(f(mod.at[i,stulp]) if stulp=="strategija" else mod.at[i,stulp],f(h)) for i in it for h in U[i].values()]
def kap(P):
    if len(P)<5: return np.nan,np.nan
    a,b=zip(*P); return cohen_kappa_score(a,b),np.mean(np.array(a)==np.array(b))
def bs(fn,B=1000):
    it=np.array(list(U)); v=[fn(rng.choice(it,len(it))) for _ in range(B)]; return np.nanpercentile(v,[2.5,97.5])
it0=list(U); L=[f"# Įrankio patikra su žmonių žymėmis\n",f"Porų: {len(ids)} | vertinamų bent 2 žmonių: {sum(len(v)>=2 for v in U.values())} | žymėtojų: {H.zymetojas.nunique()} | žymių: {len(H)}\n"]
# 1. ar pora vertinama
nv=H.assign(n=H.zyme.eq("nevertinama")).groupby("qa_id").n.mean(); fl=mod.vertinama.reindex(nv.index)
L+=[f"## 1. Ar pora vertinama\n",f"Bent vienas žmogus pažymėjo „negalima įvertinti“: {(nv>0).mean():.0%} porų, dauguma: {(nv>0.5).mean():.0%}. "
    f"Įrankio filtras sutampa su žmonių dauguma {((nv<=0.5)==fl.astype(bool)).mean():.0%} porų. "
    f"Sutarimas (alfa): {alfa([['n' if z=='nevertinama' else 'v' for z in g.zyme] for _,g in H.groupby('qa_id')]):.2f}\n"]
# 2. sutarimas pagal lygius
L+=["## 2. Sutarimas pagal lygį (tik vertinamos poros, 95 % bootstrap intervalai)\n",
    "| Lygis | Žmonių alfa | Žmonės tarpusavyje: kapa / sutampa | Modelis su žmonėmis: kapa / sutampa | Ilgis su žmonėmis: kapa / sutampa |","|---|---|---|---|---|"]
for lv,f in LYG.items():
    a=alfa([[f(x) for x in U[i].values()] for i in it0]); alo,ahi=bs(lambda it:alfa([[f(x) for x in U[i].values()] for i in it]))
    kz,sz=kap(poros_zz(it0,f)); kzl,kzh=bs(lambda it:kap(poros_zz(it,f))[0])
    km,sm=kap(poros_mz(it0,f,"strategija")); kml,kmh=bs(lambda it:kap(poros_mz(it,f,"strategija"))[0])
    il=""
    if lv.startswith("2"):
        mod["ilgis"]=np.where(mod.zodziu>10,"neaiskiai","aiskiai"); ki,si=kap(poros_mz(it0,f,"ilgis")); kil,kih=bs(lambda it:kap(poros_mz(it,f,"ilgis"))[0]); il=f"{ki:.2f} [{kil:.2f}; {kih:.2f}] / {si:.0%}"
    L.append(f"| {lv} | {a:.2f} [{alo:.2f}; {ahi:.2f}] | {kz:.2f} [{kzl:.2f}; {kzh:.2f}] / {sz:.0%} | {km:.2f} [{kml:.2f}; {kmh:.2f}] / {sm:.0%} | {il} |")
d=lambda it:kap(poros_mz(it,LYG["2 klases (aiskiai ar ne)"],"strategija"))[0]-kap(poros_zz(it,LYG["2 klases (aiskiai ar ne)"]))[0]
dl,dh=bs(d); L.append(f"\nModelio ir žmonių kapos skirtumas nuo žmonių tarpusavio kapos (2 klasės): {d(it0):+.2f} [{dl:+.2f}; {dh:+.2f}]. Jei intervalas apima 0, modelis sutaria su žmonėmis tiek pat, kiek žmonės tarpusavyje.\n")
# 3. dalys (prevalencija): zmones vs modelis (labiausiai tiketina klase ir p)
L+=["## 3. Kiek kartų nusišnekama: žmonės ir modelis tose pačiose porose\n","| Matas | Žmonės | Modelis: labiausiai tikėtina klasė | Modelis: vidutinė tikimybė p̄ |","|---|---|---|---|"]
for g,ks in [("NUSISNEKA",[k for k in GR if k!="Explicit"]),("KALBA TUSCIAI",["General","Implicit"]),("KEICIA TEMA",["Dodging","Deflection"]),("NEZINO",["Claims ignorance"])]:
    zm=lambda it:np.mean([np.mean([x in ks for x in U[i].values()]) for i in it]); arg=lambda it:np.mean([mod.at[i,"strategija"] in ks for i in it])
    pb=lambda it:np.mean([sum(mod.at[i,"p_"+k] for k in ks) for i in it])
    c=[f"{fn(it0):.0%} [{bs(fn)[0]:.0%}–{bs(fn)[1]:.0%}]" for fn in (zm,arg,pb)]; L.append(f"| {g} | "+" | ".join(c)+" |")
# 4. pakartotinis vertinimas ir zymetojai
L.append("\n## 4. Pakartotinis vertinimas ir atskiri žymėtojai\n")
if len(R):
    x=R.merge(Z[Z.zymetojas==AUT],on="qa_id"); x=x[(x.zyme_x!="nevertinama")&(x.zyme_y!="nevertinama")]
    L.append(f"{AUT} pats su savimi ({RETEST}), n={len(x)}: "+", ".join(f"{lv} kapa {cohen_kappa_score(x.zyme_x.map(f),x.zyme_y.map(f)):.2f}" for lv,f in LYG.items())+"\n")
L+=["| Žymėtojas | Porų | Neaiškių dalis | Kapa su modeliu (2 klasės) |","|---|---|---|---|"]
for z,g in vert.groupby("zymetojas"):
    f=LYG["2 klases (aiskiai ar ne)"]; k=cohen_kappa_score(g.zyme.map(f),mod.loc[g.qa_id,"strategija"].map(f)) if len(g)>=5 else np.nan
    L.append(f"| {z} | {len(g)} | {g.zyme.ne('Explicit').mean():.0%} | {k:.2f} |")
txt="\n".join(L); (RES/"ivertinimas.md").write_text(txt,encoding="utf-8"); print(txt); print("\nIssaugota: results/ivertinimas.md")