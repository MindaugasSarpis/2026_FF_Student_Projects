"""DSB (Dänemark), Auslandsfahrkarten: python skripte/dsb.py 2026-12-03 08:00

Die Suche steht ganz in der Adresse: /en/international/search/<von>/<nach>/<datum>/?timeOfDay=morning|noon|evening
(00-08, 08-16, 16-24 Uhr). Die Bahnhöfe brauchen dafür DSBs Kürzel (BAHNHOEFE); ein neues Kürzel findet man,
indem man auf dsb.dk/en/international/ von Hand sucht und die Adresse der Ergebnisseite abliest.
Preis = „From … kr.“ = Standard Class (Orange Europa 2. Klasse) ohne Sitzplatzreservierung, in DKK.
"""
import re
import time
from datetime import date
from selenium_basis import route, run

START, ZIEL = route("Hamburg Hbf", "København H")
BAHNHOEFE = {
    "Hamburg Hbf": "DEHGH",
    "Frankfurt (main) Hbf": "DEFRA",
    "København H": "DKKHX",
}
MONATE = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
LADEN = 120  # die Ergebnisse brauchten im Test 15-30 s


def sichtbarer_text(driver):
    """Nur sichtbarer Text, eine Angabe pro Zeile. Der Volltext samt versteckter Elemente (deep_text) ordnete
    am 16.11. headless die Züge teils der falschen Fahrt zu (11:39 mit „EC 396“ der Fahrt 10:53)."""
    text = driver.execute_script("return document.body.innerText") or ""
    return "\n".join(z.strip() for z in text.split("\n") if z.strip())


def tageszeit(uhrzeit):
    stunde = int(uhrzeit[:2])
    return "morning" if stunde < 8 else "noon" if stunde < 16 else "evening"


def fetch(driver, datum, uhrzeit):
    for name in (START, ZIEL):
        if name not in BAHNHOEFE:
            raise RuntimeError(f"Kein DSB-Kürzel für Bahnhof {name!r}; bekannt: {', '.join(BAHNHOEFE)}")
    url = (f"https://www.dsb.dk/en/international/search/{BAHNHOEFE[START]}/{BAHNHOEFE[ZIEL]}/{datum}/"
           f"?timeOfDay={tageszeit(uhrzeit)}")
    driver.get(url)
    # Erst stehen nur graue Platzhalter da; fertig, wenn Fahrten mit Preis oder eine Meldung erscheinen
    text, ende = sichtbarer_text(driver), time.time() + LADEN
    while time.time() < ende:
        text = sichtbarer_text(driver)
        if re.search(r"\n\d{1,2}:\d{2}\n-\n\d{1,2}:\d{2}\n", text) or re.search(r"no (journeys|departures)", text, re.I):
            # Die Karten werden noch eine Weile umgebaut (Preise, Züge); am 16.11. standen bei zu frühem Lesen
            # die Züge einer Fahrt bei der nächsten. Daher warten, bis sich der Text 2 x 3 s lang nicht ändert.
            gleich = 0
            while gleich < 2 and time.time() < ende:
                time.sleep(3)
                neu = sichtbarer_text(driver)
                gleich = gleich + 1 if neu == text else 0
                text = neu
            break
        time.sleep(2)
    else:
        print(f"Nach {LADEN} s keine Fahrten auf der Seite.")
    # Kopfzeile „Thu, Dec 3 , 1 adult“ (ohne Jahr; das Jahr steht in der Adresse)
    m = re.search(r"\b(" + "|".join(MONATE) + r") (\d{1,2})\s*,\s*\d+ adult", text)
    tag = date.fromisoformat(datum)
    shown = datum if m and (MONATE.index(m.group(1)) + 1, int(m.group(2))) == (tag.month, tag.day) else ""
    return text, shown


def parse(text):
    """Eine Fahrt: '10:53' / '-' / '15:38' / 'From' / '502' / 'kr.' / '4' / 'h' / '45' / 'min.' / '0' / 'changes' / 'EC' /
    'EC 396' (Zugart-Symbol, dann Zug).
    Ohne Preis steht statt 'From … kr.' später 'The requested journey is no longer possible. …'."""
    rows = []
    teile = re.split(r"\n(?=\d{1,2}:\d{2}\n-\n\d{1,2}:\d{2}\n)", text)
    for block in teile[1:]:
        lines = [l.strip() for l in block.split("\n") if l.strip()]
        abfahrt, ankunft = lines[0].zfill(5), lines[2].zfill(5)
        price = re.search(r"\nFrom\n([\d.,]+)\nkr\.", block)
        dauer = re.search(r"\n(?:(\d+)\s*h\s*)?(\d+)\s*min\.", block)
        changes = re.search(r"\n(\d+)\s*changes?\n", block)
        zuege = []
        if changes:
            for line in block[changes.end():].split("\n"):
                line = line.strip()
                if not line:
                    continue
                if re.fullmatch(r"[A-Za-z][A-Za-z -]{0,15}", line):
                    continue  # Zugart-Symbol ohne Nummer („EC“, „s-Bahn“)
                if not re.fullmatch(r"[A-Za-z][A-Za-z -]{0,15}\s?[A-Z]?\d+", line) or line in (START, ZIEL):
                    break  # Meldung, Suchformular oder Fahrtdetails nach der letzten Fahrt
                zuege.append(line)
        rows.append({
            "abfahrt": abfahrt, "ankunft": ankunft,
            "dauer_min": int(dauer.group(1) or 0) * 60 + int(dauer.group(2)) if dauer else "",
            "umstiege": int(changes.group(1)) if changes else "",
            # ganze Kronen; „1,234“ / „1.234“ sind Tausenderpunkte
            "tarif": "", "preis": re.sub(r"[.,](?=\d{3}$)", "", price.group(1)) if price else "",
            "bemerkung": "" if price else "kein Preis angezeigt",
            "zuege": " + ".join(z for z in zuege if re.search(r"\d", z)),
        })
    return rows


if __name__ == "__main__":
    run("dsb.dk", START, ZIEL, fetch, parse, waehrung="DKK")
