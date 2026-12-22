# 1 zingsnis: atsisiunciam stenogramas i data/raw (situ failu niekada nekeiciam)
import requests, hashlib, pathlib
ROOT=pathlib.Path(__file__).resolve().parents[1]
RAW=ROOT/"data"/"raw"; RAW.mkdir(parents=True,exist_ok=True)
# kiekvienam failui keli adresai: bandom is eiles, kol vienas suveikia
SALTINIAI={
 # Privilegiju komitetas, B. Johnsono apklausa 2023-03-22
 "privileges_2023-03-22.html":["https://committees-api.parliament.uk/api/OralEvidence/12878/Document/Html",
                               "https://committees.parliament.uk/oralevidence/12878/html/"],
 # JK COVID-19 tyrimas, 2 modulis, B. Johnsono apklausa (2 dienos)
 "covid_2023-12-06.pdf":["https://covid19.public-inquiry.uk/wp-content/uploads/2023/12/13185005/C-19-Inquiry-6-December-2023-Module-2-Day-31-revised.pdf"],
 "covid_2023-12-07.pdf":["https://covid19.public-inquiry.uk/wp-content/uploads/2023/12/13184756/C-19-Inquiry-7-December-2023-Module-2-Day-31-2nd-rev.pdf"]}
hdr={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
     "Accept":"text/html,application/xhtml+xml,application/pdf,*/*;q=0.8","Accept-Language":"en-GB,en;q=0.9"}
sumos=[]; truksta=[]
for f,urls in SALTINIAI.items():
    p=RAW/f
    if p.exists(): print("jau yra:",f)
    else:
        for url in urls:
            try:
                r=requests.get(url,headers=hdr,timeout=60); r.raise_for_status()
                if len(r.content)<5000: raise ValueError("per mazas atsakymas")
                p.write_bytes(r.content); print("atsisiusta:",f,len(r.content)//1024,"KB is",url); break
            except Exception as e: print("  nepavyko",url,"->",e)
        else: truksta.append((f,urls[-1])); continue
    sumos.append(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {f}")
(RAW/"SHA256SUMS.txt").write_text("\n".join(sumos)+"\n")
for f,url in truksta:
    print(f"\nRANKINIS ATSISIUNTIMAS: atidaryk {url} narsykleje, Ctrl+S, issaugok kaip data\\raw\\{f}")
print("\nsumos irasytos i data/raw/SHA256SUMS.txt")