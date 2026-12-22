# 23 zingsnis: ilgi interviu su zmonemis, zinomais kaip kalbantys tiesiai ir glaustai
# CNBC "Squawk Box" 3 valandu interviu su Warrenu Buffettu (Charlie Munger, Bill Gates) Berkshire susirinkimo savaitgali
# Kiekvienas pasnekovas atskirai: data/processed/kontrole/<Vardas>.csv
import re, hashlib, pathlib, requests, pandas as pd
from bs4 import BeautifulSoup
ROOT=pathlib.Path(__file__).resolve().parents[1]; RAW=ROOT/"data"/"raw"/"kontrole"; OUT=ROOT/"data"/"processed"/"kontrole"
RAW.mkdir(parents=True,exist_ok=True); OUT.mkdir(parents=True,exist_ok=True)
# 2012 ir 2013 m. puslapiuose stenogramos tekstas nebepasiekiamas (tik PDF nuoroda), todel imami 2014 ir 2018 m.
INTERVIU={"2014-05-05":"https://www.cnbc.com/id/101642613",
          "2018-05-07":"https://www.cnbc.com/2018/05/07/full-transcript-billionaire-investor-warren-buffett-speaks-with-cnbcs-becky-quick-on-squawk-box-today.html"}
ANTRASTES={"FULL TRANSCRIPT","WHEN","WHERE"}
PASNEK={"BUFFETT":"Buffett","MUNGER":"Munger","GATES":"Gates"}
KAL=re.compile(r"^([A-Z][A-Z\.\-' ]{2,30}?)\s*(?:,\s*[A-Z]+)?\s*:\s*(.*)")   # "WARREN BUFFETT:", "BECKY QUICK, CNBC:", "BECKY:"
hdr={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"}
P=[]; sumos=[]
for d,url in INTERVIU.items():
    f=RAW/f"cnbc_buffett_{d}.html"
    if not f.exists():
        try: r=requests.get(url,headers=hdr,timeout=60); r.raise_for_status(); f.write_bytes(r.content); print("atsisiusta",f.name)
        except Exception as e: print(f"NEPAVYKO {f.name}: {e}\n  atidaryk {url} narsykleje, Ctrl+S ('Webpage, HTML only') -> data\\raw\\kontrole\\{f.name}"); continue
    sumos.append(f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.name}")
    soup=BeautifulSoup(f.read_bytes(),"html.parser")
    for s in soup(["script","style"]): s.decompose()
    # 2014 m. puslapyje vardas atskiroje zymeje (<strong>BUFFETT</strong>: tekstas), todel imam pastraipas <p>, o vardas ir dvitaskis gali buti atskirti tarpu
    pastr=[" ".join(p.get_text(" ").split()) for p in soup.find_all("p")]
    rep=[]
    for t in pastr:
        if not t: continue
        if (m:=KAL.match(t)): rep.append(dict(kas=m.group(1).strip(),t=m.group(2)))
        elif rep: rep[-1]["t"]+=" "+t
    sj=[]
    for r in rep:
        if sj and sj[-1]["kas"]==r["kas"]: sj[-1]["t"]+=" "+r["t"]
        else: sj.append(r)
    if not sj: print(f"  {f.name}: kalbetoju nerasta. Teksto pradzia:\n",soup.get_text(" ")[:600]); continue
    kas_pas=lambda k: next((v for x,v in PASNEK.items() if x in k),None)
    n0=len(P); kl=None
    for r in sj:
        if r["kas"] in ANTRASTES: kl=None; continue          # pranesimo spaudai antrastes, ne kalbetojai
        v=kas_pas(r["kas"])
        if v is None: kl=r; continue                       # zurnalistas (Becky Quick, Joe Kernen...) - klausimas
        if kl is not None: P.append(dict(pasnekovas=v,sesija=f"CNBC {d}",klausejas=kl["kas"],klausimas=kl["t"],atsakymas=r["t"]))
    print(f"  {f.name}: {len(sj)} repliku, {len(P)-n0} poru, kalbetojai: {sorted({r['kas'] for r in sj})[:12]}")
(RAW/"SHA256SUMS_cnbc.txt").write_text("\n".join(sumos)+"\n")
if not P: raise SystemExit("Poru nerasta - atsiusk man sia isvesti")
D=pd.DataFrame(P); D.insert(0,"qa_id",range(len(D)))
for v,g in D.groupby("pasnekovas"): g.drop(columns="pasnekovas").to_csv(OUT/f"{v}.csv",index=False,encoding="utf-8")
print("\n",D.assign(zodz=D.atsakymas.str.split().str.len()).groupby("pasnekovas").agg(poros=("qa_id","count"),vid_ats_zodziai=("zodz","median")).to_string())