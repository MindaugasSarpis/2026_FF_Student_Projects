"""CFL (Luxemburg), Auslandsfahrkarten: python skripte/cfl.py 2026-12-05 08:00

CFL verkauft Auslandsfahrkarten über travel.b-europe.com/cfl – dieselbe Buchungsplattform wie SNCB (b-europe.com),
aber unter CFL-Marke und mit eigener Startseite. Bahnhöfe wie bei SNCB mit Länderkürzel aus der Vorschlagsliste
(„Luxembourg (Lu)“, „Bruxelles-Midi (Be)“). Uhrzeit = Zweistunden-Fenster (8:00 - 10:00 usw.), Datum im Kalender.
Preis = „2nd class from € 21,3“. Keine Zugnummern.
"""
import re
import time
from datetime import date
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium_basis import click_text, route, run
from sncb import choose_station

START, ZIEL = route("Luxembourg (Lu)", "Bruxelles-Midi (Be)")
MONATE = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def sichtbarer_text(driver):
    return driver.execute_script("return document.body.innerText") or ""


def datum_waehlen(driver, tag):
    driver.find_element(By.ID, "departure-date").click()
    time.sleep(1)
    sel = (f"button.pika-button[data-pika-year='{tag.year}'][data-pika-month='{tag.month - 1}']"
           f"[data-pika-day='{tag.day}']")
    for _ in range(14):
        knopf = [b for b in driver.find_elements(By.CSS_SELECTOR, sel) if b.is_displayed()]
        if knopf:
            knopf[0].click()
            return
        weiter = [b for b in driver.find_elements(By.CSS_SELECTOR, ".pika-next") if b.is_displayed()]
        if not weiter:
            break
        weiter[-1].click()
        time.sleep(0.5)
    raise RuntimeError(f"Datum {tag} nicht im Kalender")


def zeit_waehlen(driver, uhrzeit):
    stunde = int(uhrzeit[:2])
    wert = stunde + 1 if stunde % 2 == 0 else stunde  # 8:00 -> Fenster „8:00 - 10:00“ (Wert 9)
    driver.find_element(By.ID, "departure-time-label").click()
    time.sleep(1)
    feld = driver.find_elements(By.CSS_SELECTOR, f"#pref-id-departure label[data-travel-time='{wert}']")
    if feld:
        driver.execute_script("arguments[0].click()", feld[0])
        print("Zeitfenster:", feld[0].text)
    time.sleep(0.5)


def fetch(driver, datum, uhrzeit):
    driver.get("https://travel.b-europe.com/cfl/travel/booking")
    time.sleep(6)
    click_text(driver, "^(Reject all|Decline all|Tout refuser|Alle ablehnen|Only necessary)", "button,a")
    choose_station(driver, "departure-station", START)
    choose_station(driver, "return-station", ZIEL)
    tag = date.fromisoformat(datum)
    datum_waehlen(driver, tag)
    zeit_waehlen(driver, uhrzeit)
    driver.find_element(By.ID, "ShowOutboundActionId").click()
    WebDriverWait(driver, 60).until(lambda d: "Choose your outbound journey" in sichtbarer_text(d)
                                    or "no train" in sichtbarer_text(d).lower())
    # Preise kommen nach den Zeiten; warten, bis sich der Text nicht mehr ändert
    text, gleich = sichtbarer_text(driver), 0
    for _ in range(15):
        time.sleep(2)
        neu = sichtbarer_text(driver)
        gleich = gleich + 1 if neu == text else 0
        text = neu
        if gleich >= 2:
            break
    m = re.search(r"\n\w+day (\d{1,2}) (" + "|".join(MONATE) + r") (\d{4})\n", text)
    shown = f"{m.group(3)}-{MONATE.index(m.group(2)) + 1:02d}-{int(m.group(1)):02d}" if m else ""
    return text, shown


def parse(text):
    """Eine Verbindung: '07:11' / '10:28' / 'direct train' oder 'changes: 1' / '3:17' / '2nd class from' / '€ 21,3' /
    '1st class from' / '€ 37'."""
    rows = []
    for m in re.finditer(r"\n(\d{1,2}:\d{2})\n(\d{1,2}:\d{2})\n(direct train|changes: (\d+))\n(\d{1,2}):(\d{2})\n"
                         r"(?:2nd class from\n€ ([\d.,]+)\n)?", text):
        preis = m.group(7)
        rows.append({
            "abfahrt": m.group(1).zfill(5), "ankunft": m.group(2).zfill(5),
            "dauer_min": int(m.group(5)) * 60 + int(m.group(6)),
            "umstiege": int(m.group(4)) if m.group(4) else 0,
            "tarif": "", "preis": f"{float(preis.replace('.', '').replace(',', '.')):.2f}".replace(".", ",") if preis else "",
            "bemerkung": "" if preis else "kein Preis angezeigt", "zuege": "",
        })
    return rows


if __name__ == "__main__":
    run("cfl.lu", START, ZIEL, fetch, parse)
