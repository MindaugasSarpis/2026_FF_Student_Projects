# 15 zingsnis: zymejimas terminale pagal CLARITY schema (Thomas et al. 2024)
# klavisai 1-9 = strategija, n = nevertinama (fragmentas, ne klausimas), h = vadovas, k = komentaras, b = atgal, q = baigti
import pathlib, textwrap, os, pandas as pd
F=pathlib.Path(__file__).resolve().parents[1]/"results"/"zymejimas_clarity.csv"
z=pd.read_csv(F,sep=";",encoding="utf-8-sig",dtype=str).fillna("")
K={"1":"Explicit","2":"Implicit","3":"Dodging","4":"General","5":"Deflection","6":"Partial/half-answer",
   "7":"Declining to answer","8":"Claims ignorance","9":"Clarification","n":"nevertinama"}
VADOVAS="""AISKUS ATSAKYMAS (Clear Reply)
 1 Explicit    - atsako tiesiai, prasoma informacija pateikta aiskiai (ir "Yes"/"No" i taip/ne klausima)
DVIPRASMISKAS (Ambivalent)
 2 Implicit    - informacija yra, bet netiesiogiai, ja reikia issivesti
 3 Dodging     - klausima ignoruoja, kalba apie kita
 4 General     - atsako per bendrai, be klausimo prasomo konkretumo
 5 Deflection  - perkelia demesi: i kitus zmones, kita tema, kito kaltes
 6 Partial     - atsako tik i dali klausimo (kai klausimai keli)
AISKUS NEATSAKYMAS (Clear Non-Reply)
 7 Declining   - atvirai atsisako atsakyti
 8 Ignorance   - sako nezinas ar neprisimenas
 9 Clarification - praso patikslinti klausima
 n nevertinama - fragmentas, nutrukes, klausimas nera klausimas
Patarimas: vertink, ar atsakymas atsako i PASKUTINI klausima (po ilgos preambules)."""
def rodyti(t,w=100): return "\n".join(textwrap.fill(p,w) for p in str(t).split("\n"))
def saugoti(): z.to_csv(F,index=False,sep=";",encoding="utf-8-sig")
i=None; prev=None
while True:
    likusios=[j for j in range(len(z)) if z.zyme[j]==""]
    if not likusios: print("\nViskas pazymeta!"); break
    if i is None or z.zyme[i]!="": i=likusios[0]
    os.system("cls" if os.name=="nt" else "clear")
    r=z.iloc[i]
    print(f"[{len(z)-len(likusios)+1}/{len(z)}]  qa_id={r.qa_id}  {r.sesija}\n")
    print("KLAUSIMAS:\n"+rodyti(r.klausimas)+"\n"); print("ATSAKYMAS:\n"+rodyti(r.atsakymas)+"\n")
    if r.komentaras: print("komentaras:",r.komentaras)
    print("1 Explicit | 2 Implicit 3 Dodging 4 General 5 Deflection 6 Partial | 7 Declining 8 Ignorance 9 Clarification | n nevertinama")
    a=input("h vadovas | k komentaras | b atgal | q baigti > ").strip().lower()
    if a in K: z.loc[i,"zyme"]=K[a]; saugoti(); prev,i=i,None
    elif a=="h": print("\n"+VADOVAS); input("\nEnter - testi")
    elif a=="k": z.loc[i,"komentaras"]=input("komentaras: "); saugoti()
    elif a=="b" and prev is not None: z.loc[prev,"zyme"]=""; saugoti(); i,prev=prev,None
    elif a=="q": saugoti(); print("Issaugota. Testi: python src\\15_zymeti_clarity.py"); break