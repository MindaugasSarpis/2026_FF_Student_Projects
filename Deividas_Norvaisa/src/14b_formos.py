# 14b zingsnis: nuotolinis zymejimas per Google Forms
# Is results/zymejimas_clarity.csv (sukuria 14 zingsnis) padaro Google Apps Script failus: kiekvienas sukuria viena forma (dali)
# Paleidimas: python src\14b_formos.py [daliu_skaicius, numatyta 4]
import sys, json, pathlib, numpy as np, pandas as pd
ROOT=pathlib.Path(__file__).resolve().parents[1]; F=ROOT/"results"/"zymejimas_clarity.csv"; OUT=ROOT/"results"/"formos"; OUT.mkdir(parents=True,exist_ok=True)
D=int(sys.argv[1]) if len(sys.argv)>1 else 4
z=pd.read_csv(F,sep=";",encoding="utf-8-sig",dtype=str).fillna("")
def galas(t,n):  t=" ".join(str(t).split()); return t if len(t)<=n else "…"+t[-n:]   # klausimo esme yra gale
def pradzia(t,n): t=" ".join(str(t).split()); return t if len(t)<=n else t[:n]+" …(sutrumpinta)"
P=[dict(id=r.qa_id,q=galas(r.klausimas,1500),a=pradzia(r.atsakymas,3500)) for r in z.itertuples()]
ATS=["Atsakė tiesiai ir aiškiai","Atsakymas yra, bet tik netiesiogiai (reikia nuspėti)","Atsakė per bendrai, be konkretumo",
     "Atsakė tik į dalį klausimo","Ignoravo klausimą ir kalbėjo apie kita","Nukreipė dėmesį į kitus žmones, kitą temą ar kitų kaltę",
     "Pasakė, kad nežino ar neprisimena","Atsisakė atsakyti","Paprašė patikslinti klausimą","Negalima įvertinti (tai ne klausimas arba atsakymas nutrūko)"]
APRASAS="""Ačiū, kad padedi! Tai universiteto projektas apie tai, kaip politikai atsako į klausimus.
Matysi tikrus klausimus ir Boriso Johnsono atsakymus (anglų kalba) iš JK parlamento ir COVID tyrimo apklausų.
Kiekviename puslapyje: perskaityk KLAUSIMĄ, tada ATSAKYMĄ ir pasirink VIENĄ variantą, kuris geriausiai apibūdina, kaip jis atsakė.

Patarimai:
• Klausimas dažnai prasideda ilga įžanga. Svarbu tik tai, ko klausiama PABAIGOJE.
• Jei atsakymas tinka keliems variantams, rinkis tą, kuris apibūdina didžiąją atsakymo dalį.
• Nėra „teisingo“ atsakymo, kurį tikriname. Svarbi tavo nuomonė, nesitark su kitais.
• Užtruksi apie 30 minučių. Jei esi prisijungęs prie Google, gali sustoti ir grįžti vėliau (forma prisimena, kur baigei)."""
GS="""// Sugeneravo 14b_formos.py. Script.google.com: istrink viska, iklijuok si faila, pasirink funkcija sukurti ir spausk Run.
const DALIS=%d, VISO=%d, PORU=%d;
const ATS=%s;
const APRASAS=%s;
const POROS=%s;
function sukurti(){
  const f=FormApp.create("Kaip atsakė į klausimą? (" + DALIS + " dalis iš " + VISO + ")");
  f.setDescription(APRASAS).setProgressBar(true).setCollectEmail(false).setAllowResponseEdits(true).setLimitOneResponsePerUser(false);
  f.addTextItem().setTitle("Tavo vardas arba slapyvardis").setRequired(true);
  POROS.forEach(function(p,i){
    f.addPageBreakItem().setTitle("Pora " + (i+1) + " iš " + PORU);
    f.addSectionHeaderItem().setTitle("KLAUSIMAS").setHelpText(p.q);
    f.addSectionHeaderItem().setTitle("ATSAKYMAS").setHelpText(p.a);
    f.addMultipleChoiceItem().setTitle("Kaip jis atsakė į klausimą? [ID " + p.id + "]").setChoiceValues(ATS).setRequired(true);
  });
  Logger.log("Nuoroda zymetojams: " + f.getPublishedUrl());
  Logger.log("Redagavimas ir atsakymai: " + f.getEditUrl());
}
"""
for k,ch in enumerate(np.array_split(np.arange(len(P)),D),1):
    pp=[P[i] for i in ch]
    (OUT/f"forma_dalis{k}.gs").write_text(GS%(k,D,len(pp),json.dumps(ATS,ensure_ascii=False),json.dumps(APRASAS,ensure_ascii=False),json.dumps(pp,ensure_ascii=False,indent=0)),encoding="utf-8")
    print(f"results/formos/forma_dalis{k}.gs: {len(pp)} poru, {(OUT/f'forma_dalis{k}.gs').stat().st_size//1024} KB")
json.dump(ATS,open(OUT/"atsakymu_variantai.json","w",encoding="utf-8"),ensure_ascii=False)
print("Toliau: kiekviena .gs faila iklijuok i script.google.com ir paleisk funkcija sukurti (zr. instrukcija)")