# 27_sp500_patikra.py - ziurim S&P 500 skambuciu rinkinio struktura (be pilno parsisiuntimo)
from datasets import load_dataset
import itertools
for vardas in ["kurry/sp500_earnings_transcripts","vessel888/sp500_earnings_transcripts"]:
    try: ds=load_dataset(vardas,split="train",streaming=True); print("naudojam:",vardas); break
    except Exception as e: print(vardas,"nepavyko:",str(e)[:150])
eil=list(itertools.islice(ds,3))
print("stulpeliai:",list(eil[0].keys()))
for r in eil:
    print("\n=====",{k:(v if not isinstance(v,(str,list)) or len(str(v))<80 else str(v)[:80]+"...") for k,v in r.items()})
r=eil[0]
for k,v in r.items():
    if isinstance(v,list) and v: print("\nsarasas",k,"elementu:",len(v),"| pirmas:",str(v[0])[:400])
    if isinstance(v,str) and len(v)>2000:
        i=v.lower().find("question")
        print(f"\ntekstas {k} ilgis {len(v)} | 'question' vieta {i}:\n",v[max(i,0):max(i,0)+1500])