# Isankstine registracija: kuris JK premjeras labiausiai nusisneka (PMQs 1979-2016)
Uzrasyta 2026-12-14 00:22, PRIES leidziant modeli ir ziurint bet kokius rezultatus.
Duomenys: ConvoKit parliament-corpus. Poros, kur atsako premjeras savo kadencijos metu (Thatcher, Major, Blair, Brown, Cameron, May).
Atmetama: formuliniai "engagements" klausimai/atsakymai, atsakymai >1000 zodziu, nevertinamos poros (filtras kaip analizuoti.py).
Klausejo puse pagal partija: premjero partija = savi; pagrindine opozicine partija (Labour/Conservative) = opozicija; kiti = kiti.
Matas: NUSISNEKA (clarity_v2, argmax != Explicit).
H1 (metodikos kontrole): opozicijos klausimams premjerai dazniau nusisneka nei saviems. Logit NUSISNEKA ~ opozicija + premjeras + log(ilgis),
  SE klasterizuotos pagal posedzio diena (tik savi+opozicija). Spejimas beta>0, vienpusis alfa=0.05.
H2 (pagrindine): premjerai skiriasi. LR testas premjero veiksniui (modelis su klausejo puse ir ilgiu), alfa=0.05. Eiliskumas nespejamas;
  rodoma kiekvieno premjero dalis su 95 % bootstrap PI (bootstrap pagal posedzio dienas).
Absoliutus lygis neinterpretuojamas - tik palyginimas toje pacioje aplinkoje.
