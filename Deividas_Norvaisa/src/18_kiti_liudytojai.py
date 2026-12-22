# 18 zingsnis: kiti COVID tyrimo (2 modulis) liudytojai -> klausimo-atsakymo poros kiekvienam liudytojui
# Isvestis: data/processed/kiti/<Vardas>.csv (stulpeliai: qa_id, sesija, klausejas, klausimas, atsakymas) -> toliau analizuoti.py
# Johnsono dienos imtos dar karta kaip skaitytuvo patikra: turi gautis beveik tiek pat poru kaip 02 zingsnyje
import re, hashlib, pathlib, requests, pandas as pd, pdfplumber
ROOT=pathlib.Path(__file__).resolve().parents[1]; RAW=ROOT/"data"/"raw"/"kiti"; OUT=ROOT/"data"/"processed"/"kiti"
RAW.mkdir(parents=True,exist_ok=True); OUT.mkdir(parents=True,exist_ok=True)
U="https://covid19.public-inquiry.uk/wp-content/uploads/"
DIENOS={"2023-11-20":U+"2023/11/20193335/2023-11-20-Module-2-Day-22-Transcript.pdf",          # Vallance
        "2023-11-21":U+"2023/11/21174834/C-19-Inquiry-21-November-2023-Module-2-Day-23.pdf",    # Whitty
        "2023-11-22":U+"2023/11/23180915/C-19-Inquiry-22-November-2023-Module-2-Day-24-Revised.pdf",  # Whitty
        "2023-11-28":U+"2023/11/28214340/C-19-Inquiry-28-November-23-Module-2-Day-27.pdf",      # Gove, Harries
        "2023-11-30":U+"2023/11/30195755/C-19-Inquiry-30-November-2023-Module-2-Day-29.pdf",    # Hancock
        "2023-12-01":U+"2023/12/01151451/C-19-Inquiry-01-December-2023-Module-2-Day-30.pdf",    # Hancock
        "2023-12-06":U+"2023/12/13185005/C-19-Inquiry-6-December-2023-Module-2-Day-31-revised.pdf",  # Johnson (patikra)
        "2023-12-07":U+"2023/12/13184756/C-19-Inquiry-7-December-2023-Module-2-Day-31-2nd-rev.pdf",  # Johnson (patikra)
        "2023-12-11":U+"2023/12/11230950/C-19-Inquiry-11-December-2023-Module-2-Day-33.pdf"}    # Sunak
VARDAI={"VALLANCE":"Vallance","WHITTY":"Whitty","GOVE":"Gove","HARRIES":"Harries","HANCOCK":"Hancock","SUNAK":"Sunak","JOHNSON":"Johnson_patikra"}
hdr={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"}
LAIKAS=re.compile(r"^\((\d{1,2}[\.:]\d{2}) ?(am|pm)\)")
DIDZ=re.compile(r"^((?:MR|MS|MRS|DR|LADY|LORD|SIR|PROFESSOR|BARONESS|THE CHAIR)(?: [A-Z][A-Z'\-]+)*):\s*(.*)")
PRIS=re.compile(r"^([A-Z][A-Z'\.\- ]+?)\s*\((sworn|affirmed|continued)\)\s*$")   # liudytojo antraste
QA=re.compile(r"^(Q|A)\.\s+(.*)"); NR=re.compile(r"^(\d{1,2})(?:\s+(.*))?$")
def blokai(t):
    bl=[]; pr=99
    for l in (t or "").splitlines():
        m=NR.match(l.strip())
        if not m or int(m.group(1))>25: continue
        n=int(m.group(1))
        if n<pr: bl.append([])
        pr=n; bl[-1].append((m.group(2) or "").strip())
    return [b for b in bl if len(b)>3]
def eilutes(p):   # 2x2 isdestymas (kaip Johnsono) arba vienas puslapis lape: atpazistama automatiskai
    eil=[]
    with pdfplumber.open(p) as pdf:
        for pg in pdf.pages:
            w,h=pg.width,pg.height; K=blokai(pg.within_bbox((0,0,w/2,h)).extract_text()); D=blokai(pg.within_bbox((w/2,0,w,h)).extract_text())
            if not D: K,D=blokai(pg.extract_text()),[]
            for i in range(max(len(K),len(D))):
                for b in (K[i:i+1]+D[i:i+1]): eil+=[x for x in b if x]
    return eil
def replikos(eil):
    rep=[]; kas=None; liud=None; klausejas="KLAUSEJAS"
    for l in eil:
        if (m:=LAIKAS.match(l)): l=l[m.end():].strip()
        if not l: continue
        if (m:=PRIS.match(l)):
            liud=next((v for k,v in VARDAI.items() if k in m.group(1)),m.group(1).split()[-1].title()); kas=None; continue
        if l.startswith("Questions from"): klausejas=re.sub(r"\s*\(continued\)","",l.replace("Questions from","")).strip(); continue
        nauja=True
        if (m:=QA.match(l)): kas=(klausejas if m.group(1)=="Q" else "LIUDYTOJAS"); l=m.group(2)
        elif (m:=DIDZ.match(l)): kas=m.group(1); l=m.group(2)
        elif kas is None: continue
        else: nauja=False
        if rep and (not nauja or rep[-1]["kas"]==kas and rep[-1]["liud"]==liud): rep[-1]["t"]+=" "+l
        else: rep.append(dict(kas=kas,liud=liud,t=l))
    return rep
if __name__=="__main__":
    sumos=[]; P=[]
    for d,url in DIENOS.items():
        f=RAW/f"covid_{d}.pdf"
        if not f.exists():
            try: r=requests.get(url,headers=hdr,timeout=120); r.raise_for_status(); f.write_bytes(r.content); print("atsisiusta",f.name)
            except Exception as e: print(f"NEPAVYKO {f.name}: {e}\n  atsisiusk ranka: {url} -> data\\raw\\kiti\\{f.name}"); continue
        sumos.append(f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.name}")
        rep=replikos(eilutes(f)); n0=len(P)
        for i in range(1,len(rep)):
            a,q=rep[i],rep[i-1]
            if a["kas"]=="LIUDYTOJAS" and q["kas"]!="LIUDYTOJAS" and a["liud"]:
                P.append(dict(liudytojas=a["liud"],sesija=f"covid_tyrimas {d}",klausejas=q["kas"],klausimas=q["t"],atsakymas=a["t"]))
        print(f"  {f.name}: {len(rep)} repliku, {len(P)-n0} poru, liudytojai: {sorted({x['liud'] for x in rep if x['liud']})}")
    (RAW/"SHA256SUMS.txt").write_text("\n".join(sumos)+"\n")
    D=pd.DataFrame(P); D.insert(0,"qa_id",range(len(D)))
    for v,g in D.groupby("liudytojas"):
        g.drop(columns="liudytojas").to_csv(OUT/f"{v}.csv",index=False,encoding="utf-8")
    print("\n",D.assign(zodz=D.atsakymas.str.split().str.len()).groupby("liudytojas").agg(poros=("qa_id","count"),vid_ats_zodziai=("zodz","mean")).round(1))
    print("\nPatikra: Johnson_patikra turi tureti ~850 poru (02 zingsnyje covid dienos: 446+407)")