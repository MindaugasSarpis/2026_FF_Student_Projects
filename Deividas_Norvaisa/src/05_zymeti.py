# 5 zingsnis: rankinis zymejimas terminale (po viena pora, progresas issaugomas po kiekvienos)
# klavisai: 0 = atsake, 1 = nukrypo, ? = neaisku, k = prideti komentara, b = grizti atgal, q = baigti (testi galima veliau)
import pathlib, textwrap, os, pandas as pd
F=pathlib.Path(__file__).resolve().parents[1]/"results"/"zymejimas.csv"
z=pd.read_csv(F,sep=";",encoding="utf-8-sig",dtype=str).fillna("")
def rodyti(t,plotis=100): return "\n".join(textwrap.fill(p,plotis) for p in str(t).split("\n"))
def saugoti(): z.to_csv(F,index=False,sep=";",encoding="utf-8-sig")
i=None; prev=None
while True:
    likusios=[j for j in range(len(z)) if z.mano_zyme[j]==""]
    if not likusios: print("\nViskas pazymeta!"); break
    if i is None or z.mano_zyme[i]!="": i=likusios[0]
    os.system("cls" if os.name=="nt" else "clear")
    r=z.iloc[i]
    print(f"[{len(z)-len(likusios)+1}/{len(z)}]  qa_id={r.qa_id}  {r.sesija}\n")
    print("KLAUSIMAS:\n"+rodyti(r.klausimas)+"\n"); print("ATSAKYMAS:\n"+rodyti(r.atsakymas)+"\n")
    if r.komentaras: print("komentaras:",r.komentaras)
    a=input("0 = atsake | 1 = nukrypo | ? = neaisku | k = komentaras | b = atgal | q = baigti > ").strip().lower()
    if a in ("0","1","?"): z.loc[i,"mano_zyme"]=a; saugoti(); prev,i=i,None
    elif a=="k": z.loc[i,"komentaras"]=input("komentaras: "); saugoti()
    elif a=="b" and prev is not None: z.loc[prev,"mano_zyme"]=""; saugoti(); i,prev=prev,None
    elif a=="q": saugoti(); print("Issaugota. Testi: python src\\05_zymeti.py"); break