# NUSISNEKEJIMO ANALIZES IRANKIS
# Ivestis: CSV su stulpeliais klausimas, atsakymas (nebutina: sesija). Isvestis: kalbetojo profilis (Markdown) + CSV kiekvienam atsakymui.
# Pagrindinis matas (patikrintas su zmonemis): NUSISNEKA. Kiti matai orientaciniai (patikra nepatvirtino):
#   1. NUSISNEKA (neatsako tiesiogiai): dalis atsakymu, kurie nera "Explicit"
#   2. KALBA TUSCIAI: strategijos General ir Implicit + uzpildai, kartojamos frazes, informacijos tankis
#   3. KEICIA TEMA:   strategijos Dodging ir Deflection + semantinis nutolimas nuo klausimo, nauji asmenys/organizacijos
# Paleidimas: python src\analizuoti.py data\processed\qa_poros.csv --vardas Johnson
import re, sys, argparse, pathlib, collections, numpy as np, pandas as pd
ROOT=pathlib.Path(__file__).resolve().parents[1]
EV2CL={"Explicit":"Clear Reply","Implicit":"Ambivalent","Dodging":"Ambivalent","General":"Ambivalent","Deflection":"Ambivalent",
       "Partial/half-answer":"Ambivalent","Declining to answer":"Clear Non-Reply","Claims ignorance":"Clear Non-Reply","Clarification":"Clear Non-Reply"}
GRUPES={"NUSISNEKA (neatsako tiesiogiai)":[k for k in EV2CL if k!="Explicit"],
        "KALBA TUSCIAI":["General","Implicit"],
        "KEICIA TEMA":["Dodging","Deflection"],
        "NEZINO / NEPRISIMENA":["Claims ignorance"],
        "ATSISAKO ATSAKYTI":["Declining to answer"]}
UZPILDAI=["i think","i mean","you know","look","frankly","to be honest","as i say","as i said","as i've said","basically","actually",
 "sort of","kind of","obviously","clearly","of course","absolutely","the reality is","the point is","what i would say","i would say","i'm afraid"]
def esme(t):
    s=[x for x in re.split(r"(?<=[.?!])\s+",str(t)) if x.strip()]; return " ".join(s[-3:])
# ar pora vertinama: apklausose klausimai daznai teiginio forma, todel ismetamos tik trumpos replikos be klausimo (zmoniu dauguma su tuo sutiko 90 % poru)
def vertinama(q):
    q=esme(q).strip(); return "?" in q or len(q.split())>=8
def sujungti(D):
    """klausimas, prasidedantis "--", yra pertraukto klausimo tasa: prijungiama ankstesnes tos pacios sesijos replikos pradzia"""
    K=D.klausimas.tolist(); S=D.sesija.tolist(); n=0
    for i in range(1,len(K)):
        if K[i].lstrip().startswith(("--","—")) and S[i]==S[i-1]: K[i]=K[i-1].rstrip(" -—")+" "+K[i].lstrip(" -—"); n+=1
    D["klausimas"]=K; print(f"Sujungta pertrauktu klausimu: {n}"); return D

def strategijos(Q,A,modelis,paketas=16):
    """CLARITY modelis: grazina 9 strategiju tikimybes (DataFrame)"""
    import torch
    from transformers import AutoTokenizer, AutoModelForSequenceClassification
    dev="cuda" if torch.cuda.is_available() else "cpu"; print("Modelis:",modelis.name,"| skaiciuojama su:",dev)
    tok=AutoTokenizer.from_pretrained(modelis); m=AutoModelForSequenceClassification.from_pretrained(modelis).to(dev).eval()
    vardai=[m.config.id2label[i] for i in range(m.config.num_labels)]; P=[]
    for i in range(0,len(Q),paketas):
        x=tok(Q[i:i+paketas],A[i:i+paketas],truncation="longest_first",max_length=512,padding=True,return_tensors="pt").to(dev)
        with torch.no_grad(): P.append(torch.softmax(m(**x).logits.float(),-1).cpu().numpy())
    return pd.DataFrame(np.vstack(P),columns=vardai)

def temos_nutolimas(Q,A,sesija,rng):
    """semantinis panasumas klausimo ir atsakymo bei rangas pries kitus tos pacios sesijos klausimus (permutacijos)"""
    from sentence_transformers import SentenceTransformer
    M=SentenceTransformer("all-MiniLM-L6-v2"); q=M.encode(Q,normalize_embeddings=True); a=M.encode(A,normalize_embeddings=True)
    sim=(q*a).sum(1); rang=np.zeros(len(Q))
    for s in np.unique(sesija):
        idx=np.where(sesija==s)[0]
        for i in idx:
            k=idx[idx!=i]; k=rng.choice(k,min(200,len(k)),replace=False) if len(k) else k
            rang[i]=(q[k]@a[i]>sim[i]).mean() if len(k) else np.nan
    return sim,rang

VENGTI={"chair","committee","inquiry","lady","my","mr","ms","sir","covid","covid-19","cabinet","hallett","keith"}   # kreipiniai ir NER klaidos
def nka_rodikliai(Q,A,klausejai=()):
    """uzpildai, informacijos tankis, nauji asmenys/organizacijos (NER), kartojamos frazes"""
    import spacy
    from nltk import ngrams
    veng=VENGTI|{w.lower() for k in klausejai for w in str(k).replace(".","").split()}
    nlp=spacy.load("en_core_web_md"); Dq=list(nlp.pipe(Q,batch_size=64)); Da=list(nlp.pipe(A,batch_size=64)); R=[]
    st=nlp.Defaults.stop_words; kur=collections.defaultdict(set)
    for i,(dq,da) in enumerate(zip(Dq,Da)):
        w=[t.lower_ for t in da if t.is_alpha]; n=max(len(w),1); txt=" ".join(w)
        turinys={t.lemma_.lower() for t in da if t.pos_ in ("NOUN","PROPN","VERB","ADJ") and not t.is_stop and t.is_alpha}
        eq={e.text.lower() for e in dq.ents}; nauj=[e.text for e in da.ents if e.label_ in ("PERSON","ORG","NORP","EVENT") and e.text.lower() not in eq and e.text.lower() not in Q[i].lower() and not set(e.text.lower().replace(".","").split())<=veng]
        R.append(dict(zodziu=len(w),uzpildai_100=100*sum(len(re.findall(r"\b"+re.escape(f)+r"\b",txt)) for f in UZPILDAI)/n,
                      info_tankis=100*len(turinys)/n,nauji_asmenys="; ".join(sorted(set(nauj)))))
        for g in set(ngrams(w,4)):
            if sum(x not in st for x in g)>=2: kur[g].add(i)
    stock={g:s for g,s in kur.items() if len(s)>=3}
    R=pd.DataFrame(R); R["kartojamos_frazes"]=[sum(g in stock for g in set(ngrams([t.lower_ for t in d if t.is_alpha],4))) for d in Da]
    return R,sorted(((" ".join(g),len(s)) for g,s in stock.items()),key=lambda x:-x[1])[:10]

def ci(x,rng,B=2000):
    x=np.asarray(x,float); x=x[~np.isnan(x)]
    if len(x)==0: return np.nan,np.nan,np.nan
    b=[rng.choice(x,len(x)).mean() for _ in range(B)]; return x.mean(),*np.percentile(b,[2.5,97.5])

PATIKRA=("> **Patikra su žmonėmis** (107 Johnsono poros, 7 žymėtojai): NUSIŠNEKA dalis sutampa su žmonių vertinimu (modelis 63 %, žmonės 59 %); "
 "modelis su žmonėmis sutaria ne blogiau nei žmonės tarpusavyje (kapa 0,37 ir 0,26); atpažįsta neaiškius atsakymus geriau nei vien ilgis "
 "(AUC 0,77 ir 0,64; LR testas kontroliuojant ilgį p = 0,0004). Tuščios kalbos ir temos keitimo skirstymas NEPATVIRTINTAS: modelis su žmonėmis "
 "šiame lygyje nesutampa, o NKA rodikliai nelenkia atsakymo ilgio.\n")
def eil(D,ks,rng):
    cel=[]
    for s,d in list(D.groupby("sesija",sort=False))+[("Visos",D)]:
        m,lo,hi=ci(d.strategija.isin(ks),rng); cel.append(f"{m:.0%} [{lo:.0%}–{hi:.0%}]")
    return " | ".join(cel)
def ataskaita(D,stock,vardas,modelis,rng):
    ses=list(D.sesija.unique()); hd="| Matas | "+" | ".join(ses+["Visos"])+" |"; sep="|---|"+"---|"*(len(ses)+1)
    L=[f"# Nusišnekėjimo profilis: {vardas}\n",f"Atsakymų: {len(D)} | modelis: `{modelis}` | sesijos: {', '.join(ses)}\n",PATIKRA,
       "## Pagrindinis matas (dalis atsakymų, 95 % bootstrap intervalas)\n",hd,sep,
       f"| **NUSIŠNEKA (neatsako tiesiogiai)** | {eil(D,GRUPES['NUSISNEKA (neatsako tiesiogiai)'],rng)} |",
       "\nAtskaitos taškas (Bull, 2003): politikai TV interviu aiškiai atsako į 39–46 % klausimų, ne politikai į 70–89 %. "
       "Palyginimas apytikslis, nes apibrėžimai nevisiškai sutampa.\n",
       "## Orientaciniai matai (nepatvirtinti, nenaudoti išvadoms)\n",hd,sep]
    for g in ["KALBA TUSCIAI","KEICIA TEMA","NEZINO / NEPRISIMENA","ATSISAKO ATSAKYTI"]: L.append(f"| {g} | {eil(D,GRUPES[g],rng)} |")
    L.append("\nPatikroje žmonės tuščia kalba laikė 34 % atsakymų, modelis 4 %; temos keitimu žmonės 14 %, modelis 47 %. "
             "Nežino ar neprisimena: žmonės 3 %, modelis 8 %.\n")
    L.append("## Aprašomoji informacija\n"); L.append("Dažniausiai kartojamos frazės:\n"); L+=[f"- „{f}“ ({k} atsakymuose)" for f,k in stock] or ["- nerasta"]
    ent=collections.Counter(x for t in D.nauji_asmenys for x in t.split("; ") if x)
    L.append("\nDažniausiai atsakymuose įvedami asmenys ir organizacijos, kurių nebuvo klausime:\n"); L+=[f"- {k} ({v})" for k,v in ent.most_common(10)] or ["- nerasta"]
    L.append("\n## Neaiškių atsakymų pavyzdžiai (didžiausia modelio tikimybė)\n")
    D=D.assign(p_neaisku=1-D.p_Explicit)
    for _,r in D[D.zodziu>=20].sort_values("p_neaisku",ascending=False).head(4).iterrows():
        L.append(f"- **K:** {esme(r.klausimas)[:300]}\n  **A:** {str(r.atsakymas)[:400]}{'…' if len(str(r.atsakymas))>400 else ''} *(neaiškus, p={r.p_neaisku:.2f})*\n")
    L.append("## Aiškių atsakymų pavyzdžiai\n")
    for _,r in D[D.zodziu>=10].sort_values("p_neaisku").head(2).iterrows():
        L.append(f"- **K:** {esme(r.klausimas)[:300]}\n  **A:** {str(r.atsakymas)[:400]}{'…' if len(str(r.atsakymas))>400 else ''} *(aiškus, p={1-r.p_neaisku:.2f})*\n")
    return "\n".join(L)

if __name__=="__main__":
    ap=argparse.ArgumentParser(); ap.add_argument("csv"); ap.add_argument("--vardas",default="kalbetojas"); ap.add_argument("--modelis",default="clarity_v2")
    a=ap.parse_args(); rng=np.random.default_rng(80085); MOD=ROOT/"models"/a.modelis
    D=pd.read_csv(a.csv)
    if "sesija" not in D: D["sesija"]=(D.saltinis+" "+D.data.astype(str)) if "saltinis" in D else "visa"
    D["atsakymas"]=D.atsakymas.fillna("").astype(str); D["klausimas"]=D.klausimas.fillna("").astype(str)
    n0=len(D); D=D[D.atsakymas.str.split().str.len()<=1000].reset_index(drop=True); print(f"Ismesta paruostu pareiskimu (>1000 zodziu): {n0-len(D)}")
    D=sujungti(D); Q=D.klausimas.map(esme).tolist(); A=D.atsakymas.tolist()
    P=strategijos(Q,A,MOD)
    if "Explicit" not in P.columns: sys.exit(f"Modelis {a.modelis} neturi 9 strategiju ({list(P.columns)}), naudok clarity_v2")
    D["strategija"]=P.idxmax(1).values; D["tikimybe"]=P.max(axis=1).values; D["aiskumas"]=D.strategija.map(EV2CL)
    D=pd.concat([D,P.add_prefix("p_")],axis=1)
    D["temos_panasumas"],D["temos_rangas"]=temos_nutolimas(Q,A,D.sesija.values,rng)
    N,stock=nka_rodikliai(Q,A,D.klausejas.dropna().unique() if "klausejas" in D else ()); D=pd.concat([D,N],axis=1)
    out=ROOT/"results"/"profiliai"; out.mkdir(parents=True,exist_ok=True)
    D["vertinama"]=D.klausimas.map(vertinama); D["nutrauktas"]=D.atsakymas.str.rstrip().str.endswith(("--","—"))
    D.to_csv(out/f"{a.vardas}_atsakymai.csv",index=False,encoding="utf-8")
    V=D[D.vertinama].reset_index(drop=True); print(f"Vertinama {len(V)} is {len(D)} poru")
    md=ataskaita(V,stock,a.vardas,a.modelis,rng).replace("\n> **Patikra",f"\nNevertinta {len(D)-len(V)} porų (replikoje nėra klausimo). Nutrauktų atsakymų tarp vertinamų: {V.nutrauktas.mean():.0%}.\n\n> **Patikra",1)
    (out/f"{a.vardas}_profilis.md").write_text(md,encoding="utf-8")
    print(md[:2500]); print(f"\nPilna ataskaita: results/profiliai/{a.vardas}_profilis.md")