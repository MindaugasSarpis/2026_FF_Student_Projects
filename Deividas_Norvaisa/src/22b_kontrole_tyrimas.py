# 22b zingsnis: neigiama kontrole tame paciame COVID tyrime - liudytojai, kurie nebuvo sprendimu priemejai
# (tyrimo paskirti nepriklausomi ekspertai ir organizaciju atstovai). Ta pati vieta, tas pats formatas, tie patys advokatai
# Naudoja 18 zingsnio skaitytuva (funkcijos eilutes ir replikos)
import importlib.util, hashlib, pathlib, requests, pandas as pd
ROOT=pathlib.Path(__file__).resolve().parents[1]; RAW=ROOT/"data"/"raw"/"kontrole"; OUT=ROOT/"data"/"processed"/"kontrole_tyrimas"
RAW.mkdir(parents=True,exist_ok=True); OUT.mkdir(parents=True,exist_ok=True)
s=importlib.util.spec_from_file_location("s18",ROOT/"src"/"18_kiti_liudytojai.py"); s18=importlib.util.module_from_spec(s); s.loader.exec_module(s18)
U="https://covid19.public-inquiry.uk/wp-content/uploads/"
DIENOS={"2023-06-16":U+"2023/06/16185854/C-19-Inquiry-16-June-23-Module-1-Day-4.pdf",   # 1 modulis: nepriklausomi ekspertai Marmot ir Bambra (sveikatos nelygybe)
        "2023-10-05":U+"2023/10/05193250/2023-10-05-Module-2-Day-3-Transcript.pdf"}     # 2 modulis: organizaciju atstovai ir ekspertai
# kai du liudytojai prisiekia kartu, stenogramoje ju atsakymai pazymeti pavardemis (PROFESSOR MARMOT:), ne "A."
KARTU={"MARMOT":"Marmot","BAMBRA":"Bambra"}
NEIMTI={"Hammond"}   # Katharine Hammond - Kabineto biuro pareigune, atsakinga uz pasirengima pandemijai (sprendimu priemeja), ne kontrole
P=[]; sumos=[]
for d,url in DIENOS.items():
    f=RAW/f"covid_{d}.pdf"
    if not f.exists():
        try: r=requests.get(url,headers=s18.hdr,timeout=120); r.raise_for_status(); f.write_bytes(r.content); print("atsisiusta",f.name)
        except Exception as e: print(f"NEPAVYKO {f.name}: {e}\n  atsisiusk ranka: {url} -> data\\raw\\kontrole\\{f.name}"); continue
    sumos.append(f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.name}")
    rep=s18.replikos(s18.eilutes(f)); n0=len(P)
    for r in rep:
        k=next((v for x,v in KARTU.items() if r["kas"] and x in r["kas"]),None)
        if k: r["kas"],r["liud"]="LIUDYTOJAS",k
    for i in range(1,len(rep)):
        a,q=rep[i],rep[i-1]
        if a["kas"]=="LIUDYTOJAS" and q["kas"]!="LIUDYTOJAS" and a["liud"] and a["liud"] not in NEIMTI:
            P.append(dict(liudytojas=a["liud"],sesija=f"covid_tyrimas {d}",klausejas=q["kas"],klausimas=q["t"],atsakymas=a["t"]))
    print(f"  {f.name}: {len(rep)} repliku, {len(P)-n0} poru, liudytojai: {sorted({x['liud'] for x in rep if x['liud']})}")
(RAW/"SHA256SUMS_tyrimas.txt").write_text("\n".join(sumos)+"\n")
if not P: raise SystemExit("Poru nerasta - atsiusk man sia isvesti")
D=pd.DataFrame(P); D.insert(0,"qa_id",range(len(D)))
D.drop(columns="liudytojas").to_csv(OUT/"Tyrimo_kontrole.csv",index=False,encoding="utf-8")   # visi kartu: kontroles grupe
print("\n",D.assign(zodz=D.atsakymas.str.split().str.len()).groupby("liudytojas").agg(poros=("qa_id","count"),vid_ats_zodziai=("zodz","mean")).round(1))
print(f"\nIs viso: {len(D)} poru -> data/processed/kontrole_tyrimas/Tyrimo_kontrole.csv")