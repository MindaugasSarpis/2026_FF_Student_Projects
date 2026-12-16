"""VR (Finnland): python skripte/vr.py 2026-12-10 08:00

Ergebnisliste direkt über /en/single-ticket-outbound-search-results?from=HKI&to=TPE&outboundDate=JJJJ-MM-TT
(„date=“ wird ignoriert). Bahnhofskürzel in BAHNHOEFE (stehen auch in den Links „Popular routes“ auf vr.fi/en).
Seit 26.11.2026 lehnt vr.fi die Suche des automatischen Browsers mit 403 „Request blocked“ ab (angezeigt wird
„Failed to load connections“): Bot-Schutz, wird nicht umgangen. alle_strecken.py setzt VR danach 20 h aus.
Liste: '19:00' / 'Departure time 19:00' / '20:53' / 'Arrival time 20:53' / '1h 53min' / 'Travel time: 1h 53min' /
',' / 'Direct' / ',' / 'InterCity 149' / '€22.90'. Nur Inland; Preise in EUR, billigste Klasse.
"""
import re
import time
from datetime import date
from selenium_basis import route, run

START, ZIEL = route("Helsinki", "Tampere")
BAHNHOEFE = {"Helsinki": "HKI", "Tampere": "TPE", "Turku": "TKU", "Oulu": "OL", "Rovaniemi": "ROI"}
LADEN = 60
FEHLERSEITE = "Failed to load connections"
# HTTP-Status der letzten Suche (0, wenn unbekannt)
SUCHSTATUS = """const e = performance.getEntriesByType('resource')
    .filter(x => x.name.includes('journey.searchJourney')); return e.length ? (e[e.length - 1].responseStatus || 0) : 0;"""


def sichtbarer_text(driver):
    return driver.execute_script("return document.body.innerText") or ""


def fetch(driver, datum, uhrzeit):
    for name in (START, ZIEL):
        if name not in BAHNHOEFE:
            raise RuntimeError(f"Kein VR-Kürzel für Bahnhof {name!r}; bekannt: {', '.join(BAHNHOEFE)}")
    driver.get(f"https://www.vr.fi/en/single-ticket-outbound-search-results?from={BAHNHOEFE[START]}"
               f"&to={BAHNHOEFE[ZIEL]}&outboundDate={datum}")
    text, ende, gleich = "", time.time() + LADEN, 0
    while time.time() < ende:
        time.sleep(3)
        neu = sichtbarer_text(driver)
        gleich = gleich + 1 if neu == text and "Departure time" in neu else 0
        text = neu
        if gleich >= 1 or FEHLERSEITE in text or re.search(r"no (journeys|connections|trains)", text, re.I):
            break
    if FEHLERSEITE in text:  # bis 29.11.2026 als „keine Verbindungen“ gezählt
        status = driver.execute_script(SUCHSTATUS)
        if status == 403:
            print("BLOCKIERT: vr.fi lehnt die Suche ab (403), AUTOMATIK GESPERRT.", flush=True)
        else:  # Störung: zählt als fehler und wird wiederholt
            raise RuntimeError(f"vr.fi: {FEHLERSEITE} (Status {status or 'unbekannt'})")
    tag = date.fromisoformat(datum)
    shown = datum if re.search(rf"Outbound: \w+ {tag.day}\.{tag.month}\.", text) else ""
    return text, shown


def parse(text):
    rows = []
    for m in re.finditer(r"\nDeparture time (\d{1,2}:\d{2})\n[^\n]*\nArrival time (\d{1,2}:\d{2})\n(.*?)"
                         r"(?=\n\d{1,2}:\d{2}\nDeparture time|\Z)", text, re.S):
        rest = m.group(3)
        dauer = re.search(r"Travel time: (?:(\d+)h)?\s*(?:(\d+)min)?", rest)
        changes = re.search(r"(\d+) changes?", rest)
        preis = re.search(r"€\s?([\d.,]+)", rest)
        zuege = re.findall(r"^((?:InterCity|Pendolino|Night train|Commuter train|Regional train|IC|S|H)\b[^\n,]*?)$",
                           rest, re.M)
        rows.append({
            "abfahrt": m.group(1).zfill(5), "ankunft": m.group(2).zfill(5),
            "dauer_min": int(dauer.group(1) or 0) * 60 + int(dauer.group(2) or 0) if dauer else "",
            "umstiege": int(changes.group(1)) if changes else (0 if "\nDirect\n" in rest else ""),
            "tarif": "", "preis": preis.group(1) if preis else "",
            "bemerkung": "" if preis else "kein Preis angezeigt",
            "zuege": " + ".join(z.strip() for z in zuege),
        })
    return rows


if __name__ == "__main__":
    run("vr.fi", START, ZIEL, fetch, parse)
