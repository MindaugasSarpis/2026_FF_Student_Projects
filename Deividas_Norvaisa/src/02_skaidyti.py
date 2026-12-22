# 2 zingsnis: stenogramos -> repliku lentele ir klausimo-atsakymo poros
# isvestis: data/processed/replikos.csv ir data/processed/qa_poros.csv
import re, json, base64, pathlib, pandas as pd, pdfplumber
from bs4 import BeautifulSoup
ROOT=pathlib.Path(__file__).resolve().parents[1]
RAW,OUT=ROOT/"data"/"raw",ROOT/"data"/"processed"; OUT.mkdir(parents=True,exist_ok=True)
LIUDYTOJAS="johnson"   # kieno atsakymus analizuojam

# ---------- Privilegiju komitetas (HTML) ----------
# formatas: "Q12 Chair: ..." arba "Mr Johnson: ...", tesiniai be vardo priklauso ankstesniam kalbetojui
VARDAS=re.compile(r"^(?:Q(\d+)\s+)?((?:[A-Z][\w'\.\-]*\s?){1,4}):\s+(.*)",re.S)
def skaityti_html(p):
    raw=p.read_text(encoding="utf-8",errors="ignore")
    if raw.lstrip().startswith("{"): raw=base64.b64decode(json.loads(raw)["data"]).decode("utf-8","ignore")  # API: JSON su base64
    soup=BeautifulSoup(raw,"html.parser")
    rep=[]; kas=None; qnr=None; pradeta=False
    for el in soup.find_all("p"):
        t=" ".join(el.get_text(" ").split())
        if not t: continue
        if not pradeta:   # praleidziam antraste iki "Examination of witness"
            if "Examination of witness" in t or t.startswith("Chair:"): pradeta=True
            if not t.startswith("Chair:"): continue
        m=VARDAS.match(t)
        if m and len(m.group(2))<40:
            if m.group(1): qnr=int(m.group(1))
            kas=m.group(2).strip(); t=m.group(3)
        if kas is None: continue
        if rep and rep[-1]["kalbetojas"]==kas: rep[-1]["tekstas"]+=" "+t
        else: rep.append(dict(kalbetojas=kas,tekstas=t,q_nr=qnr,laikas=None))
    return rep

# ---------- COVID tyrimas (PDF: 4 stenogramos puslapiai viename lape, 2x2) ----------
# kiekviena turinio eilute prasideda numeriu 1-25; antrastes ir puslapiu nr. jo neturi
# skaitymo tvarka: virsus kaire, virsus desine, apacia kaire, apacia desine
LAIKAS=re.compile(r"^\((\d{1,2}[\.:]\d{2}) ?(am|pm)\)")
DIDZ=re.compile(r"^((?:MR|MS|MRS|DR|LADY|LORD|SIR|PROFESSOR|BARONESS|THE CHAIR)(?: [A-Z][A-Z'\-]+)*):\s*(.*)")
QA=re.compile(r"^(Q|A)\.\s+(.*)")
NR=re.compile(r"^(\d{1,2})(?:\s+(.*))?$")
def blokai(tekstas):   # suskaido puse lapo i stenogramos puslapius pagal eiluciu numeracija
    bl=[]; pr=99
    for l in (tekstas or "").splitlines():
        m=NR.match(l.strip())
        if not m: continue                 # antrastes be numerio
        n=int(m.group(1))
        if n>25: continue
        if n<pr: bl.append([])
        pr=n; bl[-1].append((m.group(2) or "").strip())
    return [b for b in bl if len(b)>3]     # atmetam puslapiu numerius ("13", "14")
def skaityti_pdf(p):
    eil=[]
    with pdfplumber.open(p) as pdf:
        for pg in pdf.pages:
            w,h=pg.width,pg.height
            K=blokai(pg.within_bbox((0,0,w/2,h)).extract_text())
            D=blokai(pg.within_bbox((w/2,0,w,h)).extract_text())
            for i in range(max(len(K),len(D))):
                for b in (K[i:i+1]+D[i:i+1]): eil+= [x for x in b if x]
    rep=[]; kas=None; laikas=None; klausejas="KLAUSEJAS"
    for l in eil:
        m=LAIKAS.match(l)
        if m: laikas=m.group(1).replace(":",".")+" "+m.group(2); l=l[m.end():].strip()
        if not l or re.search(r"\((sworn|affirmed|continued)\)$",l): continue
        if l.startswith("Questions from"): klausejas=l.replace("Questions from","").strip(); continue
        nauja=True
        if (m:=QA.match(l)): kas=klausejas if m.group(1)=="Q" else "MR JOHNSON"; l=m.group(2)
        elif (m:=DIDZ.match(l)): kas=m.group(1); l=m.group(2)
        elif kas is None: continue
        else: nauja=False
        if rep and not nauja: rep[-1]["tekstas"]+=" "+l
        else: rep.append(dict(kalbetojas=kas,tekstas=l,q_nr=None,laikas=laikas))
    sj=[]   # sujungiam gretimas to paties kalbetojo replikas
    for r in rep:
        if sj and sj[-1]["kalbetojas"]==r["kalbetojas"]: sj[-1]["tekstas"]+=" "+r["tekstas"]
        else: sj.append(r)
    return sj

# ---------- viskas i viena lentele ----------
visos=[]
for p in sorted(RAW.iterdir()):
    if p.suffix==".html": rep,saltinis=skaityti_html(p),"privilegiju_komitetas"
    elif p.suffix==".pdf": rep,saltinis=skaityti_pdf(p),"covid_tyrimas"
    else: continue
    data=re.search(r"\d{4}-\d{2}-\d{2}",p.name).group()
    for i,r in enumerate(rep): visos.append(dict(saltinis=saltinis,data=data,eil_nr=i,**r))
    print(f"{p.name}: {len(rep)} repliku")
df=pd.DataFrame(visos)
df["liudytojas"]=df.kalbetojas.str.lower().str.contains(LIUDYTOJAS)
df["zodziai"]=df.tekstas.str.split().str.len()
df.to_csv(OUT/"replikos.csv",index=False,encoding="utf-8")

# klausimo-atsakymo poros: ne liudytojo replika, po kurios eina liudytojo replika
poros=[]
for (s,d),g in df.groupby(["saltinis","data"],sort=False):
    g=g.reset_index(drop=True)
    for i in range(1,len(g)):
        if g.liudytojas[i] and not g.liudytojas[i-1]:
            poros.append(dict(saltinis=s,data=d,eil_nr=int(g.eil_nr[i]),q_nr=g.q_nr[i-1],laikas=g.laikas[i],
                klausejas=g.kalbetojas[i-1],klausimas=g.tekstas[i-1],atsakymas=g.tekstas[i],ats_zodziai=int(g.zodziai[i])))
qa=pd.DataFrame(poros)
if qa.empty: raise SystemExit("Nerasta nei vienos klausimo-atsakymo poros: tikrink skaidyma")
qa.insert(0,"qa_id",range(len(qa)))
qa.to_csv(OUT/"qa_poros.csv",index=False,encoding="utf-8")
print(f"\nIs viso: {len(df)} repliku, {len(qa)} klausimo-atsakymo poru")
print(qa.groupby(["saltinis","data"]).agg(poros=("qa_id","count"),vid_ats_zodziai=("ats_zodziai","mean")).round(1))