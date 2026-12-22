# Isankstine registracija: ar vadovu nusisnekejimas prognozuoja akciju reakcija
Uzrasyta 2026-12-13 23:15, PRIES skaiciuojant bet kokius rezultatus.
Imtis: kurry/sp500_earnings_transcripts, imones kuriu md5(simbolis)%5==0, 2010-2024 m.
Matas: skambucio NUSISNEKA dalis (vertinamos Q&A poros, clarity_v2, argmax != Explicit).
Signalas D = skambucio dalis - tos pacios imones 4 ankstesniu skambuciu vidurkis.
Rezultatas CAR[0,+1] = akcijos graza - SPY graza; diena 0 = pirma prekybos diena, prasidedanti po skambucio (jei skambutis po 16:00 - kita diena).
Atmetami: skambuciai su <8 vertinamu poru; pirmi 4 imones skambuciai (nera bazes).
H1 (pagrindine): CAR ~ D + D_log_ilgio, klasterizuotos SE pagal imone; spejimas beta_D < 0; vienpusis alfa = 0.05. Papildomai permutacinis testas (D maisoma tarp tos pacios imones skambuciu).
H2 (antrine): |CAR| ~ D, spejimas beta_D > 0.
Neigiamas rezultatas bus pranesamas taip pat kaip teigiamas.

## H3 (antras testas, uzregistruotas 2026-12-14 00:00, po neigiamo H1 rezultato, PRIES skaiciuojant H3)
Matas: atviru atsisakymu dalis skambutyje (Declining to answer + Claims ignorance tarp vertinamu poru). D_ats = dalis - tos pacios imones 4 ankstesniu skambuciu vidurkis.
Kontrole: pelno netiketumas is yfinance (Surprise %): indikatoriai teigiamas/neigiamas + dydis apkarpytas [-50;50]. Siejama su artimiausia data +-3 d.; skambuciai be netiketumo atmetami.
Modelis: CAR[0,+1] ~ D_ats + sur_teig + sur_neig + sur_dydis + D_ilg, klasterizuotos SE pagal imone. Spejimas beta < 0, vienpusis alfa = 0.025 (Bonferroni dviem testams). Papildomai permutacinis testas imones viduje.
H1 rezultatas lieka nepakeistas ir bus pranesamas.
