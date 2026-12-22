# PMQs: dar izvalgos (TYRINEJAMOSIOS, neregistruotos)

Vertinamu poru: 20111. Visur kontroliuojama: premjeras, klausejo puse, atsakymo ilgis; SE klasterizuotos pagal posedzio diena.

## 1. Medaus menuo: pirmi 6 kadencijos menesiai

OR = 0.97 [0.82; 1.15], p = 0.77
- Thatcher: pirmi 6 men. 82.1% (n=262), veliau 78.4%
- Major: pirmi 6 men. 78.1% (n=315), veliau 76.0%
- Blair: pirmi 6 men. 67.9% (n=196), veliau 78.7%
- Brown: pirmi 6 men. 89.8% (n=266), veliau 90.3%
- Cameron: pirmi 6 men. 83.7% (n=239), veliau 84.7%

## 2. Brown: ar suolis del krizes? (iki ir po 2008-09-15)

Iki krizes 89.6% (n=682), po krizes 90.7% (n=778)
OR = 1.14 [0.79; 1.64], p = 0.49
Palyginimui Blair paskutiniai 6 men. pries pasitraukima: 78.2%

## 3. Ar pries rinkimus nusisnekama daugiau? (paskutiniai 6 men.)

Pries rinkimus 79.8% (n=1996), kitu metu 80.5%
OR = 0.93 [0.83; 1.05], p = 0.24

## 4. Ar premjeras 'pavargsta' per posedi? (kelintas klausimas tos dienos posedyje)

```
poz_gr  poru  nusisneka
   1-3  4813      0.781
   4-6  4652      0.794
  7-10  4452      0.804
   11+  6194      0.830
```
OR pozicijos logaritmui = 1.08 [1.03; 1.13], p = 0.0011

## 5. Ar klausimas su priesiskais zodziais (shambles, failed, misled...) sulaukia maziau atsakymo?

Priesisku klausimu: 6.7%. Nusisneka: priesiskiems 84.4%, kitiems 80.1%
OR = 1.24 [1.07; 1.45], p = 0.0058
- savi: priesiski 76.1% vs kiti 75.7%
- opozicija: priesiski 91.2% vs kiti 86.9%

## 6. Kuriems parlamentarams premjerai atsako maziausiai tiesiogiai (>=25 klausimu)

Daugiausiai nusisnekejimo:
```
      klausejas       kl_partija  klausimu  nusisneka
  Andrew George liberal-democrat        34      1.000
     Nick Clegg liberal-democrat        63      0.968
     Peter Bone     conservative        26      0.962
     Paul Flynn           labour        26      0.962
Brian H Donohoe           labour        26      0.962
Willie Hamilton        <UNKNOWN>        32      0.938
  Jeremy Corbyn           labour        63      0.937
   Graham Brady     conservative        31      0.935
     Tom Clarke           labour        43      0.930
   Chris Mullin           labour        27      0.926
```
Maziausiai:
```
            klausejas   kl_partija  klausimu  nusisneka
        William Clark    <UNKNOWN>        31      0.323
              Tim Yeo conservative        26      0.538
       Cranley Onslow    <UNKNOWN>        40      0.550
        Ivan Lawrence    <UNKNOWN>        26      0.615
        Anthony Grant    <UNKNOWN>        29      0.621
    Fergus Montgomery    <UNKNOWN>        48      0.625
        Peter Hordern    <UNKNOWN>        27      0.630
Anthony Beaumont-Dark    <UNKNOWN>        27      0.630
       Michael Latham    <UNKNOWN>        48      0.646
 Robin Maxwell-Hyslop    <UNKNOWN>        36      0.667
```

## 7. Nusisnekejimo stilius (ORIENTACINIS - subkategorijos su zmonemis nepatvirtintos) ir vid. atsakymo ilgis

```
           Tiesioginis  Bendrybes / netiesiogiai  Keicia tema  Nezino / atsisako  Prasymas patikslinti   zodziu
premjeras                                                                                                      
Thatcher         0.215                     0.161        0.571              0.053                 0.000   68.974
Major            0.237                     0.216        0.496              0.050                 0.000   83.620
Blair            0.216                     0.379        0.351              0.053                 0.001  113.814
Brown            0.098                     0.492        0.394              0.016                 0.000  114.015
Cameron          0.154                     0.400        0.432              0.013                 0.001  108.541
May              0.135                     0.460        0.377              0.028                 0.000  111.119
```

## Suvestine (Holmo pataisa 5 testams)

```
                          analize     OR  pi_ap  pi_vir      p  p_holm
      Medaus menuo (pirmi 6 men.) 0.9750 0.8246  1.1528 0.7670  0.9798
         Brown: po finansu krizes 1.1371 0.7896  1.6374 0.4899  0.9798
Paskutiniai 6 men. pries rinkimus 0.9313 0.8276  1.0481 0.2378  0.7134
     Posedzio eiga (log pozicija) 1.0779 1.0305  1.1273 0.0011  0.0053
       Priesiski zodziai klausime 1.2431 1.0650  1.4509 0.0058  0.0232
```