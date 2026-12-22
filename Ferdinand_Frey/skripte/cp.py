"""CP – Comboios de Portugal: python skripte/cp.py 2026-12-10 08:00

Ergebnisliste direkt über die Adresse /en/resultado-pesquisa?…&startDate=<datum>&departureStation=<code>
&arrivalStation=<code> (Codes in BAHNHOEFE; neuer Code: auf cp.pt/en von Hand suchen und die Adresse ablesen).
Mit deutscher Browsersprache leitet cp.pt endlos auf /de-DE/de-DE/… um, daher eigener Chrome mit en-US.
Liste: '02h42' / '2nd Class / Tourist' / 'Departure at' / '16:40' / 'Arrival at' / '19:22' / 'Service Alfa Pendular' /
… / 'Price' / '35.70€'. Keine Zugnummern, nur die Zugart (AP, IC, Celta). Preise in EUR, 2. Klasse.
"""
import re
import time
from datetime import date
from selenium import webdriver
from preise_csv import hide_window
from selenium_basis import limit_page_load, route, run

START, ZIEL = route("Porto Campanha", "Lisboa Oriente")
BAHNHOEFE = {
    "Porto Campanha": "94-2006",
    "Lisboa Oriente": "94-31039",
    "Lisboa Santa Apolonia": "94-30007",
    "Coimbra-B": "94-36004",
    "Braga": "94-29157",
    "Faro": "94-73007",
    "Vigo-Guixar": "71-22308",
}
MONATE = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]
LADEN = 60


def driver_en(headless):
    options = webdriver.ChromeOptions()
    if headless:
        options.add_argument("--headless=new")
    options.add_argument("--window-size=1280,900")
    hide_window(options)
    options.add_argument("--lang=en-US")
    return limit_page_load(webdriver.Chrome(options=options))


def sichtbarer_text(driver):
    return driver.execute_script("return document.body.innerText") or ""


def fetch(driver, datum, uhrzeit):
    for name in (START, ZIEL):
        if name not in BAHNHOEFE:
            raise RuntimeError(f"Kein CP-Code für Bahnhof {name!r}; bekannt: {', '.join(BAHNHOEFE)}")
    driver.get(f"https://www.cp.pt/en/resultado-pesquisa?passageiros=1&selectedClass=2&startDate={datum}"
               f"&departureStation={BAHNHOEFE[START]}&arrivalStation={BAHNHOEFE[ZIEL]}")
    text, ende, gleich = "", time.time() + LADEN, 0
    while time.time() < ende:
        time.sleep(3)
        neu = sichtbarer_text(driver)
        gleich = gleich + 1 if neu == text and "Departure at" in neu else 0
        text = neu
        if gleich >= 1 or re.search(r"no (trips|trains|results)|sem resultados", text, re.I):
            break
    tag = date.fromisoformat(datum)
    shown = datum if f"{MONATE[tag.month - 1]} {tag.day}, {tag.year}" in text else ""
    return text, shown


def parse(text):
    rows = []
    for m in re.finditer(r"\n(\d{2})h(\d{2})\n+[^\n]*Class[^\n]*\nDeparture at\n(\d{1,2}:\d{2})\nArrival at\n"
                         r"(\d{1,2}:\d{2})\n(.*?)(?=\n\d+x\n|\n\d{2}h\d{2}\n|\Z)", text, re.S):
        rest = m.group(5)
        # „Promo price 9.00€ / Price without promotion 26.30€“: der billigere zählt
        promo = re.search(r"Promo price\n+([\d.,]+)\s*€", rest)
        preis = promo or re.search(r"\nPrice\n+([\d.,]+)\s*€", rest)
        zug = re.search(r"\nService ([^\n]+)", rest)
        umstiege = re.search(r"(\d+) (?:change|transfer)", rest, re.I)
        rows.append({
            "abfahrt": m.group(3).zfill(5), "ankunft": m.group(4).zfill(5),
            "dauer_min": int(m.group(1)) * 60 + int(m.group(2)),
            "umstiege": int(umstiege.group(1)) if umstiege else 0,
            "tarif": "Promo" if promo else "", "preis": preis.group(1) if preis else "",
            "bemerkung": "" if preis else "kein Preis angezeigt",
            "zuege": zug.group(1).strip() if zug else "",
        })
    return rows


if __name__ == "__main__":
    run("cp.pt", START, ZIEL, fetch, parse, driver_factory=driver_en)
