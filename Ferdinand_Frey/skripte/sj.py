"""SJ (Schweden): python skripte/sj.py 2026-12-05 08:00

Die Suche steht in der Adresse: /en/search-journey/choose-journey/<von>/<nach>/<datum> mit SJs Bahnhofsnamen
(z. B. „Stockholm Central“, „Oslo S“, „Göteborg Central“, „Köpenhamn H“). Jede Fahrt hat eine Zusammenfassung
„Departure time 07:33, Arrival time 13:23, price from 855 Swedish kronor, 0 changes, …, operated by SJ InterCity,
train 653“. „price from“ = billigste angebotene Klasse (meist 2. Klasse), in SEK. Fahrten mit Bus werden ausgelassen.
"""
import re
import time
from datetime import date
from urllib.parse import quote
from selenium_basis import route, run

START, ZIEL = route("Stockholm Central", "Oslo S")
LADEN = 90
MONATE = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]
ZEILE = re.compile(r"^Departure time (\d{1,2}:\d{2}), Arrival time (\d{1,2}:\d{2}), (.*)$", re.M)


def sichtbarer_text(driver):
    return driver.execute_script("return (document.querySelector('main') || document.body).innerText") or ""


def fetch(driver, datum, uhrzeit):
    driver.get(f"https://www.sj.se/en/search-journey/choose-journey/{quote(START)}/{quote(ZIEL)}/{datum}")
    # Erst „Loading price“, dann „price from …“. Preise laden erst, wenn die Fahrt ins Bild kommt: deshalb
    # schrittweise nach unten scrollen, bis keine Fahrt mehr lädt
    text, ende = "", time.time() + LADEN
    while time.time() < ende:
        time.sleep(2)
        text = sichtbarer_text(driver)
        if ZEILE.search(text) and "Loading price" not in text:
            break
        if re.search(r"no (journeys|departures)|could not find", text, re.I):
            break
        if ZEILE.search(text):
            driver.execute_script("window.scrollBy(0, 600)")
    tag = date.fromisoformat(datum)
    m = re.search(r"Matching journeys \w+ (\d{1,2}) (\w+)", text)
    shown = datum if m and (int(m.group(1)), m.group(2)) == (tag.day, MONATE[tag.month - 1]) else ""
    if not shown and re.search(r"no (journeys|departures)", text, re.I):
        shown = datum
    return text, shown


def parse(text):
    rows = []
    for m in ZEILE.finditer(text):
        rest = m.group(3)
        if re.search(r"\bbus\b", rest, re.I):
            continue  # Teil der Fahrt mit dem Bus
        price = re.search(r"price from ([\d\s,.]+) Swedish kronor", rest)
        changes = re.search(r"(\d+) changes?", rest)
        zuege = re.findall(r"train (\d+)", rest)
        betreiber = re.search(r"(?:operated by|first) ([^,.]+)", rest)
        # Dauer steht nur unten im Kasten („Travel time 5 h 50 min“): erste nach dieser Zeile
        dauer = re.search(r"Travel time (?:(\d+) h)?\s*(?:(\d+) min)?", text[m.end():])
        rows.append({
            "abfahrt": m.group(1).zfill(5), "ankunft": m.group(2).zfill(5),
            "dauer_min": int(dauer.group(1) or 0) * 60 + int(dauer.group(2) or 0) if dauer else "",
            "umstiege": int(changes.group(1)) if changes else "",
            "tarif": "", "preis": re.sub(r"\D", "", price.group(1)) if price else "",
            "bemerkung": "" if price else "kein Preis angezeigt",
            "zuege": " + ".join(f"SJ {z}" for z in zuege) or (betreiber.group(1).strip() if betreiber else ""),
        })
    return rows


if __name__ == "__main__":
    run("sj.se", START, ZIEL, fetch, parse, waehrung="SEK")
