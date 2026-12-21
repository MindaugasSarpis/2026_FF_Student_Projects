# Ar premjeras atsako į klausimą? Nusišnekėjimo matavimas JK premjero klausimų valandoje 1979–2016

**Autorius:** Deividas Norvaiša, VU MIF, Duomenų mokslas

*English version: [README_EN.md](README_EN.md)*

## 1. Tyrimo klausimas ir santrauka

Projekto tikslas – įrankis, kuris iš bet kokios stenogramos (klausimo ir atsakymo porų) įvertina, kokia dalis atsakymų **nėra tiesioginiai**: kalbama bendrybėmis, keičiama tema, „nežinoma“, atsisakoma atsakyti. Įrankis patikrinamas su žmonių vertinimais ir pritaikomas klausimui: **kuris Didžiosios Britanijos premjeras premjero klausimų valandoje (PMQs) labiausiai nusišneka?**

Įrankis yra kalbos modelis RoBERTa, apmokytas su viešu QEvasion (CLARITY) rinkiniu. Modelis kiekvienam atsakymui priskiria vieną iš 9 strategijų. Matas **NUSIŠNEKA** reiškia, kad atsakymo strategija nėra `Explicit` (tiesioginis atsakymas).

## 2. Duomenys

Duomenys į repozitoriją **nekeliami**: jie per dideli arba jų licencijos neleidžia platinti. Visus duomenis skriptai atsisiunčia patys.

| Duomenys | Šaltinis | Kaip gaunami |
|---|---|---|
| Modelio mokymo duomenys | Hugging Face [`ailsntua/QEvasion`](https://huggingface.co/datasets/ailsntua/QEvasion), licencija CC BY-NC-ND 4.0 | automatiškai, `src/12_apmokyti_modeli.py` |
| JK premjero klausimų valanda 1979–2016 | Cornell ConvoKit [`parliament-corpus`](https://convokit.cornell.edu/documentation/parliament.html) (Hansard) | automatiškai, `src/33_pmqs.py` (atsisiunčiamas ~370 MB archyvas, išarchyvuotas užima ~3,1 GB aplanke `~/.convokit`; patikrinkite laisvą vietą diske) |
| B. Johnsono apklausos (žmonių patikrai) | JK parlamento ir COVID-19 tyrimo viešos stenogramos | automatiškai, `src/01_atsisiusti.py` |
| Žmonių žymės (107 atsakymai, 7 žymėtojai) | surinkta Google Forms | **įtraukta**: `results/zymes_visu.csv` (žymėtojų vardai pakeisti į Z1–Z6) |

## 3. Kaip paleisti

Visos komandos vykdomos šiame aplanke (`Deividas_Norvaisa/`). Visi keliai yra santykiniai.

### 3.1. Aplinka

Reikia Python 3.11. Modelio mokymui labai rekomenduojama NVIDIA vaizdo plokštė, nes procesoriumi mokymas truktų daug valandų.

```
conda create -n nusisnekejimas python=3.11 -y
conda activate nusisnekejimas
pip install torch==2.14.1 --index-url https://download.pytorch.org/whl/cu126
pip install -r requirements.txt
python -m spacy download en_core_web_md
```

Be vaizdo plokštės praleiskite antrą eilutę su `--index-url`. Tada `torch` bus įdiegtas iš `requirements.txt` (CPU versija).

### 3.2. Pagrindinė analizė (būtina, paleisti šia tvarka)

| Nr. | Komanda | Ką daro | Laikas (RTX 2060) |
|---|---|---|---|
| 1 | `python src/12_atsisiusti_modeli.py` | atsisiunčia projekte naudotą modelį iš [Hugging Face](https://huggingface.co/edizfer/clarity_v2) į `models/clarity_v2` | ~2 min |
| 2 | `python src/33_pmqs.py` | PMQs duomenys, modelis, 1 ir 2 spėjimų testai | ~3 min |
| 3 | `python src/34_pmqs_izvalgos.py` | klausėjo pusė, dvikovos, temos, laikas | <1 min |
| 4 | `python src/35_pmqs_izvalgos2.py` | „medaus mėnuo“, krizė, rinkimai, posėdžio eiga, tonas, stilius | <1 min |
| 5 | `python src/36_pmqs_pavyzdziai.py` | citatų pavyzdžiai | <1 min |
| 6 | `python src/37_pmqs_zodynas.py` | žodynas, atviri ir uždari klausimai, klaidų pavyzdžiai | <1 min |

### 3.3. Įrankio patikra su žmonėmis (paleisti šia tvarka)

| Nr. | Komanda | Ką daro |
|---|---|---|
| 7 | `python src/01_atsisiusti.py` | atsisiunčia Johnsono apklausų stenogramas |
| 8 | `python src/02_skaidyti.py` | suskaido į klausimo ir atsakymo poras |
| 9 | `python src/analizuoti.py data/processed/qa_poros.csv --vardas Johnson` | pritaiko įrankį |
| 10 | `python src/17_ivertinti.py autorius_1 autorius` | modelio ir žmonių sutarimas |
| 11 | `python src/17b_nka_patikra.py` | papildomų rodiklių patikra |
| 12 | `python src/17c_ar_daugiau_nei_ilgis.py` | ar modelis žino daugiau nei atsakymo ilgis |

### 3.4. Pristatymas

`pristatymas/pristatymas.pdf` jau sukompiliuotas. Norint sukompiliuoti iš naujo, reikia [Tectonic](https://tectonic-typesetting.github.io/) (`conda install -c conda-forge tectonic`):
```
cd pristatymas
tectonic pristatymas.tex
```

### 3.5. Papildomos analizės (nebūtinos)

Šie skriptai duomenis siunčiasi iš svetainių, kurios laikui bėgant gali pasikeisti. Jų rezultatai jau yra `results/`:
- `src/18–19`: JK COVID tyrimo liudytojai, politikų ir mokslininkų palyginimas;
- `src/20–23`: kontrolinės grupės (Howardo interviu, NASA, tyrimo liudytojai, CNBC interviu);
- `src/25*`: patikra su SubjECTive-QA (reikia Hugging Face paskyros ir sutikimo su rinkinio sąlygomis);
- `src/26–31`: S&P 500 ataskaitų pokalbiai ir akcijų kainos.

Skriptai `03–08`, `10–11`, `13–16` yra ankstesni projekto etapai: pirminė Johnsono analizė, bazinis modelis ir žymėjimo formų paruošimas.

### Pastaba dėl atkartojamumo

Visi rezultatai gauti su modeliu `edizfer/clarity_v2` (1 žingsnis). Skriptas `src/12_apmokyti_modeli.py` leidžia apmokyti modelį iš naujo iš viešų QEvasion duomenų, tačiau toks modelis duoda kitokius absoliučius procentus (apie 20 procentinių punktų žemesnius). Pagrindinės išvados išlieka: opozicijai atsakoma mažiau tiesiogiai (OR 2,3), premjerai statistiškai skiriasi, Brownas nusišneka dažniausiai.

## 4. Rezultatai

Pristatymas: [`pristatymas/pristatymas.pdf`](pristatymas/pristatymas.pdf)

**Įrankio patikra** ([`results/ivertinimas.md`](results/ivertinimas.md)):
- 7 žmonės įvertino 107 atsakymų. Modelis su žmonėmis sutaria ne prasčiau nei žmonės tarpusavyje (Cohen κ: modelis–žmogus 0,37, žmogus–žmogus 0,26).

**PMQs 1979–2016** (20 111 klausimų ir atsakymų, 1605 posėdžiai; [`results/pmqs_rezultatai.md`](results/pmqs_rezultatai.md), [`results/pmqs.png`](results/pmqs.png)):

| Premjeras | Netiesioginių atsakymų dalis |
|---|---|
| Brown (2007–2010) | 90 % |
| May (2016, tik 11 posėdžių) | 87 % |
| Cameron (2010–2016) | 85 % |
| Thatcher (1979–1990) | 79 % |
| Blair (1997–2007) | 78 % |
| Major (1990–1997) | 76 % |

- **Opozicijai atsakoma mažiau tiesiogiai nei savai partijai** (87 % ir 76 %), ir taip yra visiems 6 premjerams. Spėjimas užrašytas prieš skaičiavimus: [`results/preregistracija_pmqs.md`](results/preregistracija_pmqs.md).
- Į atvirus klausimus („Kodėl…?“) tiesiogiai neatsakoma 92 % atvejų, į uždarus („Ar…?“) 77 % ([`results/pmqs_zodynas.md`](results/pmqs_zodynas.md)).
- Iš 14 temų patikimai išsiskiria tik ekonomika ir mokesčiai ([`results/pmqs_izvalgos.md`](results/pmqs_izvalgos.md), [`results/pmqs_izvalgos.png`](results/pmqs_izvalgos.png)).
- Posėdžio pabaigoje ir į priešiškus opozicijos klausimus atsakoma migločiau. Browno aukšto lygio nelėmė 2008 m. finansų krizė ([`results/pmqs_izvalgos2.md`](results/pmqs_izvalgos2.md)).
- Laiko juosta: [`results/pmqs_laikas.png`](results/pmqs_laikas.png). Stilius: [`results/pmqs_stilius.png`](results/pmqs_stilius.png).

**Ribotumai:**
- Premjeras ir laikotarpis sutampa, todėl dalis skirtumų gali būti susijusi su laikotarpiu.
- 26 % klausėjų partija nežinoma.
- Hansard stenogramos redaguotos.
- Modelis apmokytas su interviu, o ne parlamento debatais.
- Temų, posėdžio eigos ir klausimo tipo analizės yra tyrinėjamosios, t. y. neužregistruotos iš anksto.
