# 22 zingsnis: neigiama kontrole - interviu, kuriuose zmonems nera priezasties issisukineti
# NASA Johnson Space Center Oral History Project: inzinieriai, astronautai pasakoja apie savo karjera (vieši PDF nasa.gov)
# Jei irankis cia rodo tiek pat "nusisnekejimo" kiek politikams, jis matuoja ne issisukinejima, o pasakojimo stiliu
# Nauja interviu prideti: i INTERVIU irasyk (PAVARDE DIDZIOSIOMIS, data): "PDF nuoroda" is https://www.nasa.gov/history/history-publications-and-resources/oral-histories/nasa-list
import re, hashlib, pathlib, requests, pandas as pd, pdfplumber
ROOT=pathlib.Path(__file__).resolve().parents[1]; RAW=ROOT/"data"/"raw"/"kontrole"; OUT=ROOT/"data"/"processed"/"kontrole"
RAW.mkdir(parents=True,exist_ok=True); OUT.mkdir(parents=True,exist_ok=True)
INTERVIU={("BOWERS","2020-02-20"):"https://www.nasa.gov/wp-content/uploads/2026/11/bowerswh-2-20-20.pdf",   # William H. Bowers, astronautas
          ("JUE","2021-08-04"):"https://www.nasa.gov/wp-content/uploads/2026/11/juej-8-4-21.pdf"}         # Josephine Jue, matematike programuotoja
KAL=re.compile(r"^([A-Z][A-Z\-']{1,25}):\s*(.*)")
ANTR=re.compile(r"Oral History Project|^\d{1,2} [A-Z][a-z]+ \d{4}(\s+\d+)?$")   # puslapiu antrastes
P=[]; sumos=[]
for (liud,d),url in INTERVIU.items():
    f=RAW/f"nasa_{liud.title()}_{d}.pdf"
    if not f.exists():
        try:
            r=requests.get(url,headers={"User-Agent":"Mozilla/5.0"},timeout=60); r.raise_for_status()
            if not r.content.startswith(b"%PDF"): raise ValueError("gautas ne PDF (nukreipta i kita puslapi)")
            f.write_bytes(r.content); print("atsisiusta",f.name)
        except Exception as e: print(f"NEPAVYKO {f.name}: {e}\n  atsisiusk ranka: {url} -> data\\raw\\kontrole\\{f.name}"); continue
    sumos.append(f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.name}")
    with pdfplumber.open(f) as pdf: eil=[l.strip() for p in pdf.pages for l in (p.extract_text() or "").splitlines()]
    rep=[]
    for t in eil:
        if not t or ANTR.search(t): continue
        if (m:=KAL.match(t)): rep.append(dict(kas=m.group(1),t=m.group(2)))
        elif rep: rep[-1]["t"]+=" "+t
    sj=[]
    for r in rep:
        if sj and sj[-1]["kas"]==r["kas"]: sj[-1]["t"]+=" "+r["t"]
        else: sj.append(r)
    if not sj: print(f"  {f.name}: kalbetoju nerasta. Teksto pradzia:\n","\n".join(eil[:25])); continue
    n0=len(P)
    for q,a in zip(sj,sj[1:]):
        if a["kas"]==liud and q["kas"]!=liud: P.append(dict(sesija=f"NASA {liud.title()} {d}",klausejas=q["kas"],klausimas=q["t"],atsakymas=a["t"]))
    print(f"  {f.name}: {len(sj)} repliku, {len(P)-n0} poru, kalbetojai: {sorted({r['kas'] for r in sj})}")
(RAW/"SHA256SUMS.txt").write_text("\n".join(sumos)+"\n")
if not P: raise SystemExit("Poru nerasta - atsiusk man sia isvesti")
D=pd.DataFrame(P); D.insert(0,"qa_id",range(len(D))); D.to_csv(OUT/"NASA.csv",index=False,encoding="utf-8")
print(f"\nIs viso: {len(D)} poru | vid. atsakymo zodziu: {D.atsakymas.str.split().str.len().mean():.0f}")
print(D.groupby("sesija").size().to_string())