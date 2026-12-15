# 15c zingsnis: zymetoju vardus pakeicia Z1, Z2, ... (kad zymes butu galima skelbti)
# originalas su vardais issaugomas kaip results/zymes_visu_vardai.csv (jis NEkeliamas i git)
# autoriaus zymes: "autorius_1" (pirmas zymejimas) ir "autorius" (pakartotinis) - 17 skriptas paleidziamas: python src/17_ivertinti.py autorius_1 autorius
import pathlib, pandas as pd
RES=pathlib.Path(__file__).resolve().parents[1]/"results"; F=RES/"zymes_visu.csv"; O=RES/"zymes_visu_vardai.csv"
if not O.exists(): F.rename(O); print("originalas ->",O.name)
Z=pd.read_csv(O,dtype=str); AUT="jonasBiliunas"
kiti=sorted(v for v in Z.zymetojas.unique() if v not in ("autorius",AUT)); M={v:f"Z{i+1}" for i,v in enumerate(kiti)}; M.update({"autorius":"autorius",AUT:"autorius_1"})
Z["zymetojas"]=Z.zymetojas.map(M); Z["failas"]=Z.failas.astype(str).map(lambda s:"15_zymeti_clarity" if s=="15_zymeti_clarity" else "google_forma")
Z.to_csv(F,index=False); print("anonimizuota:",F.name,"| zymetojai:",sorted(Z.zymetojas.unique()))
