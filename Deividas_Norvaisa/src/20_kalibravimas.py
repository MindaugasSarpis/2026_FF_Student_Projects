# 20 zingsnis: kalibravimas su zinomu issisukinejimo atveju: Paxman ir Howard (BBC Newsnight, 1997-05-13)
# Paxmanas 12 kartu is eiles klausia "Did you threaten to overrule him?", Howardas ne karto tiesiogiai neatsako
# Stenograma: Grenoblio universiteto (LIDILEM) korpusas, eilutes sunumeruotos, kalbetojai (mm:ss JP) ir (mm:ss MH)
import re, hashlib, pathlib, requests, pandas as pd, pdfplumber
ROOT=pathlib.Path(__file__).resolve().parents[1]; RAW=ROOT/"data"/"raw"/"kalibravimas"; OUT=ROOT/"data"/"processed"/"kalibravimas"
RAW.mkdir(parents=True,exist_ok=True); OUT.mkdir(parents=True,exist_ok=True)
URL="https://lidilem.univ-grenoble-alpes.fr/sites/default/files/2025-07/Corpus%20TLD%202025_Document%201.pdf"
F=RAW/"howard_1997-05-13.pdf"
if not F.exists():
    r=requests.get(URL,headers={"User-Agent":"Mozilla/5.0"},timeout=60); r.raise_for_status(); F.write_bytes(r.content)
print("SHA256",hashlib.sha256(F.read_bytes()).hexdigest())
with pdfplumber.open(F) as pdf: t="\n".join(p.extract_text() or "" for p in pdf.pages)
t=re.sub(r"\s+\d{1,3}\s*$","",t,flags=re.M)            # eiluciu numeriai gale
t=t[t.find("(00:00"):] if "(00:00" in t else t               # praleidziam antraste
t=re.sub(r"\(\d{1,2}\)"," ",t)                              # paklausimu skaitikliai, pvz. (4)
t=" ".join(t.split()); t=re.sub(r"(?<=\s)\d{1,3}(?=\s|$)","",t); t=" ".join(t.split())   # likę eiluciu numeriai teksto viduje
KAL=re.compile(r"\[?\(?(\d{1,2}:\d{2})\s+(?:[A-Za-z ]+\[)?(JP|MH)\]?\)?\s*")
dal=KAL.split(t)                                             # [pries, laikas, kas, tekstas, laikas, kas, tekstas, ...]
rep=[]
for i in range(1,len(dal)-2,3):
    kas,tx=dal[i+1],dal[i+2].strip().strip("[]").strip()
    if not tx: continue
    if rep and rep[-1]["kas"]==kas: rep[-1]["t"]+=" "+tx
    else: rep.append(dict(laikas=dal[i],kas=kas,t=tx))
P=[dict(sesija="newsnight 1997-05-13",laikas=a["laikas"],klausejas="Paxman",klausimas=q["t"],atsakymas=a["t"])
   for q,a in zip(rep,rep[1:]) if q["kas"]=="JP" and a["kas"]=="MH"]
D=pd.DataFrame(P); D.insert(0,"qa_id",range(len(D)))
D["kartotinis"]=D.klausimas.str.contains("threaten to overrule",case=False)
D.to_csv(OUT/"Howard.csv",index=False,encoding="utf-8")
print(f"Repliku: {len(rep)} | poru: {len(D)} | is ju 'Did you threaten to overrule him?': {D.kartotinis.sum()}")
print(D[["laikas","klausimas","atsakymas"]].head(8).to_string(max_colwidth=70))