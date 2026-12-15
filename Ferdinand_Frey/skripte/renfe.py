"""Renfe (Spanien): python skripte/renfe.py 2026-12-12 08:00

Die Ergebnisliste lässt sich direkt über venta.renfe.com/vol/buscarTren.do mit Renfes Bahnhofscodes aufrufen
(BAHNHOEFE; weitere Codes stehen in
https://www.renfe.com/content/dam/renfe/es/General/buscadores/javascript/estacionesEstaticas.js, Feld cdgoEstacion).
Renfe verkauft auch die eigenen AVE-Züge nach Frankreich (Lyon, Marseille) und den Celta Vigo – Porto mit CP.
Liste: '08:14 h' / '5 horas 6 minutos' / '13:20 h' / ['Más rápido'] / 'Precio desde' / '49,00 €'. Sie zeigt den
ganzen Tag ohne Zugnummern; gespeichert werden Züge ab der Uhrzeit. Preise in EUR.
"""
import re
import time
from datetime import date
from selenium_basis import route, run

START, ZIEL = route("Madrid-Puerta de Atocha", "Barcelona-Sants")
BAHNHOEFE = {
    "Madrid-Puerta de Atocha": "60000",
    "Barcelona-Sants": "71801",
    "Sevilla-Santa Justa": "51003",
    "Málaga María Zambrano": "54413",
    "Vigo-Guixar": "22308",
    "Porto Campanha": "94346",
    "Lyon Part Dieu": "87303",
    "Marseille St Charles": "87089",
}
LADEN = 60
MONATE = [("enero", "januar"), ("febrero", "februar"), ("marzo", "märz"), ("abril", "april"), ("mayo", "mai"),
          ("junio", "juni"), ("julio", "juli"), ("agosto", "august"), ("septiembre", "september"),
          ("octubre", "oktober"), ("noviembre", "november"), ("diciembre", "dezember")]
FAHRT = re.compile(r"^(\d{1,2}:\d{2}) h\n(?:(\d+) horas?)?\s*(?:(\d+) minutos?)?\n(\d{1,2}:\d{2}) h\n(.*?)(?=^\d{1,2}:\d{2} h\n|"
                   r"^Viaje de Ida|\Z)", re.M | re.S)


def sichtbarer_text(driver):
    return driver.execute_script("return document.body.innerText") or ""


def fetch(driver, datum, uhrzeit):
    for name in (START, ZIEL):
        if name not in BAHNHOEFE:
            raise RuntimeError(f"Kein Renfe-Code für Bahnhof {name!r}; bekannt: {', '.join(BAHNHOEFE)}")
    j, m, t = datum.split("-")
    driver.get("https://venta.renfe.com/vol/buscarTren.do?tipoBusqueda=autocomplete&currenLocation=menuBusqueda"
               f"&vengoderenfecom=SI&cdgoOrigen={BAHNHOEFE[START]}&cdgoDestino={BAHNHOEFE[ZIEL]}&idiomaBusqueda=ES"
               f"&FechaIdaSel={t}/{m}/{j}&_fechaIdaVisual={t}/{m}/{j}&adultos_=1&ninos_=0&ninosMenores=0"
               "&tipoOperacion=IND")
    text, ende = "", time.time() + LADEN
    while time.time() < ende:
        time.sleep(3)
        text = sichtbarer_text(driver)
        if "Viaje de Ida" in text and (FAHRT.search(text) or re.search(r"no hay trenes|sin disponibilidad", text, re.I)):
            # Preise kommen nach den Zeiten (Test 02.12.: Madrid – Sevilla ganz ohne Preise gelesen);
            # warten, bis sich die Zahl der „Precio desde“ zweimal nicht mehr ändert
            gleich, anzahl = 0, -1
            while gleich < 2 and time.time() < ende:
                time.sleep(3)
                text = sichtbarer_text(driver)
                gleich = gleich + 1 if text.count("Precio desde") == anzahl else 0
                anzahl = text.count("Precio desde")
            break
    tag = date.fromisoformat(datum)
    k = re.search(r"Viaje de Ida\n\w+,? (\d{1,2})\.? (?:de )?(\w+)", text)
    shown = datum if k and int(k.group(1)) == tag.day and k.group(2).lower() in MONATE[tag.month - 1] else ""
    return text, shown


def parse(text):
    rows = []
    # Liste zwischen den Filtern („Tarde (desde las 18:00h.)“ …) und der Zusammenfassung „Viaje de Ida“ unten
    liste = text.rsplit("Viaje de Ida", 1)[0]
    liste = liste.split("Tarde (desde", 1)[-1]
    for m in FAHRT.finditer(liste):
        preis = re.search(r"Precio desde\n([\d.]+,\d{2}) €", m.group(5))
        voll = re.search(r"Completo|Agotado", m.group(5), re.I)
        # „Este tren no se encuentra disponible para la venta en estos momentos“ (z. B. Bauarbeiten, Störung)
        gesperrt = re.search(r"no se encuentra disponible para la venta|No disponible", m.group(5), re.I)
        rows.append({
            "abfahrt": m.group(1).zfill(5), "ankunft": m.group(4).zfill(5),
            "dauer_min": int(m.group(2) or 0) * 60 + int(m.group(3) or 0),
            "umstiege": 1 if re.search(r"transbordo|enlace", m.group(5), re.I) else 0,
            "tarif": "", "preis": preis.group(1).replace(".", "") if preis else "",
            "bemerkung": "" if preis else ("ausverkauft" if voll else "nicht im Verkauf" if gesperrt
                                           else "kein Preis angezeigt"), "zuege": "",
        })
    return rows


if __name__ == "__main__":
    run("renfe.com", START, ZIEL, fetch, parse)
