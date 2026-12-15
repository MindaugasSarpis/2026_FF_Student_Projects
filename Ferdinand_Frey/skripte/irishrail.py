"""Irish Rail (Iarnród Éireann): python skripte/irishrail.py 2026-12-10 08:00

Fahrplan und Preise im Reiseplaner journeyplanner.irishrail.ie, direkt über die Adresse mit Bahnhofsnamen
(REQ0JourneyStopsS0G/Z0G, z. B. „Dublin Heuston“, „Cork (Kent)“, „Dublin Connolly“, „Belfast Lanyon Place“),
Datum TT/MM/JJJJ und outTime_select=allday (die Uhrzeit in der Adresse wird sonst ignoriert, Standard „jetzt“).
Je Fahrt Tarife Low / Medium / Full / First Class; der billigste der 2. Klasse zählt („Ticket sold out“ fällt weg).
Keine Zugnummern. Preise in EUR. Auch der Enterprise Dublin – Belfast (mit NI Railways).
"""
import re
import time
from datetime import date
from urllib.parse import quote
from selenium_basis import route, run

START, ZIEL = route("Dublin Heuston", "Cork (Kent)")
LADEN = 60
KOPF = re.compile(r"Connection (\d+) From, .*? departure at (\d{1,2}:\d{2}) From, .*? departure at (\d{1,2}:\d{2}) "
                  r"Transfers, (Direct|(\d+) changes?)[^\n]*?duration, (\d+):(\d{2})")
MONATE = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def sichtbarer_text(driver):
    return driver.execute_script("return document.body.innerText") or ""


def fetch(driver, datum, uhrzeit):
    j, m, t = datum.split("-")
    driver.get("https://journeyplanner.irishrail.ie/webapp/?language=en_GB&P=TP&start=1"
               f"&REQ0JourneyStopsS0G={quote(START)}&REQ0JourneyStopsZ0G={quote(ZIEL)}"
               f"&REQ0JourneyDate={t}%2F{m}%2F{j}&outTime_select=allday&journey_mode=single&Number_adults=1")
    text, ende, gleich = "", time.time() + LADEN, 0
    while time.time() < ende:
        time.sleep(3)
        neu = sichtbarer_text(driver)
        gleich = gleich + 1 if neu == text and KOPF.search(neu) else 0
        text = neu
        if gleich >= 1 or re.search(r"no (connections|journeys) (were )?found", text, re.I):
            break
    tag = date.fromisoformat(datum)
    # Tagesleiste „Thu 10 Dec / from €21.49“; der gesuchte Tag steht in der Mitte, Fahrten gehören zu ihm
    shown = datum if re.search(rf"\n\w{{3}} {tag.day} {MONATE[tag.month - 1]}\n", text) and KOPF.search(text) else ""
    return text, shown


def parse(text):
    koepfe, gesehen = [], set()
    for m in KOPF.finditer(text):
        if m.group(1) not in gesehen:  # jede Kopfzeile steht zweimal da
            gesehen.add(m.group(1))
            koepfe.append(m)
    rows = []
    for i, m in enumerate(koepfe):
        block = text[m.end(): koepfe[i + 1].start() if i + 1 < len(koepfe) else len(text)]
        block = block.split("First Class")[0]
        tarife = [(float(p.replace(",", "")), name) for name, p in
                  re.findall(r"\n(Low|Medium|Full)\n€([\d.,]+)", block)]
        preis = min(tarife) if tarife else None
        rows.append({
            "abfahrt": m.group(2).zfill(5), "ankunft": m.group(3).zfill(5),
            "dauer_min": int(m.group(6)) * 60 + int(m.group(7)),
            "umstiege": int(m.group(5)) if m.group(5) else 0,
            "tarif": preis[1] if preis else "", "preis": f"{preis[0]:.2f}" if preis else "",
            "bemerkung": "" if preis else ("ausverkauft" if "sold out" in block else "kein Preis angezeigt"),
            "zuege": "",
        })
    return rows


if __name__ == "__main__":
    run("irishrail.ie", START, ZIEL, fetch, parse)
