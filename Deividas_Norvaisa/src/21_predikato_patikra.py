# 21 zingsnis: klausimo ir atsakymo predikato patikra taip/ne klausimams (sintaksine analize, spaCy)
# Pvz. "Did you threaten to overrule him?" -> grandine threaten -> overrule; "I did not overrule Derek Lewis" = pakeistas predikatas
# Taisykle ir kriterijus uzregistruoti plane pries paleidziant. Testas: 107 Johnsono poros su zmoniu zymemis
# Paleidimas: python src\21_predikato_patikra.py
import re, sys, pathlib, itertools, numpy as np, pandas as pd, spacy
from sklearn.metrics import cohen_kappa_score
ROOT=pathlib.Path(__file__).resolve().parents[1]; RES=ROOT/"results"; rng=np.random.default_rng(80085)
nlp=spacy.load("en_core_web_md")
AUX={"did","do","does","is","are","was","were","have","has","had","would","could","can","will","should"}
LENG={"be","have","do","get","make","say","think","go"}   # lengvieji veiksmazodziai nelaikomi predikatu
TN=re.compile(r"^\W*(?:(?:well|look|i mean|sorry)\W+)?(yes|no|yeah|correct|that's right|that is right|certainly|absolutely|of course|not at all|definitely)\b",re.I)
def grandine(d):   # pagrindinis veiksmazodis ir jo xcomp/ccomp veiksmazodziu grandine
    r=[t for t in d if t.dep_=="ROOT"]
    if not r: return []
    ch=[r[0]]; cur=r[0]
    while (n:=[c for c in cur.children if c.dep_ in("xcomp","ccomp") and c.pos_ in("VERB","AUX")]): cur=n[0]; ch.append(cur)
    return [t.lemma_.lower() for t in ch if t.lemma_.lower() not in LENG]
def patikra(q,a):
    s=[x for x in nlp(str(q)).sents]; k=[x for x in s if x.text.strip().endswith("?")] or s
    if not k: return "ne taip/ne",""
    kq=k[-1]; pirmas=[t for t in kq if not t.is_punct]
    if not pirmas or pirmas[0].lower_ not in AUX: return "ne taip/ne",""
    G=grandine(kq.as_doc()); ats=" ".join(x.text for x in list(nlp(str(a)).sents)[:2])
    if TN.match(ats): return "atsako taip/ne","→".join(G)
    al={t.lemma_.lower() for t in nlp(ats) if t.pos_ in("VERB","AUX")}
    if not G: return "predikato nera",""
    if G[0] in al: return "tas pats predikatas","→".join(G)
    if any(p in al for p in G[1:]): return "PAKEISTAS PREDIKATAS","→".join(G)
    return "predikato nera","→".join(G)
def pritaikyti(D):
    R=[patikra(q,a) for q,a in zip(D.klausimas,D.atsakymas)]
    D=D.assign(patikra=[r[0] for r in R],grandine=[r[1] for r in R]); D["neaisku"]=(D.strategija!="Explicit").astype(int)
    D["neaisku_A"]=D.neaisku|(D.patikra=="PAKEISTAS PREDIKATAS").astype(int); return D
if __name__=="__main__":
    M=pritaikyti(pd.read_csv(RES/"profiliai"/"Johnson_atsakymai.csv")); M["qa_id"]=M.qa_id.astype(str); M=M.set_index("qa_id")
    Z=pd.read_csv(RES/"zymes_visu.csv",dtype=str); Z=Z[(Z.zymetojas!="autorius")&(Z.zyme!="nevertinama")]
    U={i:(g.zyme!="Explicit").astype(int).tolist() for i,g in Z.groupby("qa_id")}; it0=list(U)
    def kap(it,st):
        P=[(M.at[i,st],h) for i in it for h in U[i]]; a,b=zip(*P); return cohen_kappa_score(a,b)
    k0,kA=kap(it0,"neaisku"),kap(it0,"neaisku_A"); b=[]
    for _ in range(2000):
        it=rng.choice(it0,len(it0)); b.append(kap(it,"neaisku_A")-kap(it,"neaisku"))
    lo,hi=np.percentile(b,[2.5,97.5]); T=M.loc[it0]
    L=["# Predikato patikra: rezultatai\n","## Johnsono poros su žmonių žymėmis (registruotas testas)\n",
       f"Porų: {len(it0)} | taip/ne klausimų: {(T.patikra!='ne taip/ne').sum()} | taisyklė suveikė (pakeistas predikatas): {(T.patikra=='PAKEISTAS PREDIKATAS').sum()} | iš jų modelis buvo pažymėjęs kaip aiškius: {((T.patikra=='PAKEISTAS PREDIKATAS')&(T.neaisku==0)).sum()}\n",
       f"Kapa su žmonėmis (2 klasės): be taisyklės {k0:.3f}, su taisykle {kA:.3f}, skirtumas {kA-k0:+.3f} [{lo:+.3f}; {hi:+.3f}]",
       f"Kriterijus (intervalas virš 0): {'ĮVYKDYTAS' if lo>0 else 'NEĮVYKDYTAS'}\n","Taisyklės rezultatų pasiskirstymas:\n",T.patikra.value_counts().to_string(),
       "\nPoros, kuriose taisyklė suveikė (žmonių neaiškių dalis):\n"]
    for i,r in T[T.patikra=="PAKEISTAS PREDIKATAS"].iterrows():
        L.append(f"- [{r.grandine}] žmonės neaiškiu laikė {np.mean(U[i]):.0%} | modelis: {r.strategija} | A: {str(r.atsakymas)[:150]}")
    L.append("\n## Kiti kalbėtojai (tik aprašymas)\n"); L+=["| Kalbėtojas | Taip/ne klausimų | Pakeistas predikatas | Iš jų modelio „aiškūs“ | NUSIŠNEKA be / su taisykle |","|---|---|---|---|---|"]
    for v in ["Howard","Johnson_patikra","Hancock","Sunak","Gove","Vallance","Whitty","Harries","Van-Tam"]:
        f=RES/"profiliai"/f"{v}_atsakymai.csv"
        if not f.exists(): continue
        d=pritaikyti(pd.read_csv(f)); d=d[d.vertinama]; pk=d.patikra=="PAKEISTAS PREDIKATAS"
        L.append(f"| {v} | {(d.patikra!='ne taip/ne').sum()} | {pk.sum()} | {(pk&(d.neaisku==0)).sum()} | {d.neaisku.mean():.0%} / {d.neaisku_A.mean():.0%} |")
    h=RES/"profiliai"/"Howard_atsakymai.csv"
    if h.exists():
        d=pritaikyti(pd.read_csv(h)); k=d[d.klausimas.str.contains(r"threat\w*\b.{0,40}overrul",case=False,regex=True)]
        L.append(f"\nHoward (iliustracija, ne testas): „threaten“ klausimų neaiškių be taisyklės {k.neaisku.sum()} iš {len(k)}, su taisykle {k.neaisku_A.sum()} iš {len(k)}")
    txt="\n".join(L); (RES/"predikato_patikra.md").write_text(txt,encoding="utf-8"); print(txt)