"""ZSSK (Slowakei), predaj.zssk.sk: python skripte/zssk.py 2026-12-04 08:00

Die Trefferliste zeigt keine Preise. Pro Zug: „Kúpiť lístok“ → Reisende (1 Erwachsener, keine Ermäßigung) →
„Pokračovať“ → Angebotsseite mit „od 30.90 €“ (billigster Fahrschein 2. Klasse, ohne Platzkarte). Danach wieder
/search aufrufen: Die Seite merkt sich die Trefferliste in der Sitzung. Preise in EUR.
"""
import re
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium_basis import click_text, deep_text, route, run, type_slowly

START, ZIEL = route("Praha hl.n.", "Bratislava hl.st.")
SUCHE = "https://predaj.zssk.sk/search"
MAX_ZUEGE = 5  # so viele Verbindungen zeigt die erste Trefferseite
SET_VALUE = ("arguments[0].value = arguments[1];"
             "arguments[0].dispatchEvent(new Event('input', {bubbles: true}));"
             "arguments[0].dispatchEvent(new Event('change', {bubbles: true}));")


def kaufen_knoepfe(driver):
    """Ein „Kúpiť lístok“ je Verbindung (Id …eSalesConnectionLoop:<i>:…). Die Knöpfe stecken in eingeklappten
    Details und gelten Selenium als unsichtbar; geklickt wird deshalb per JavaScript."""
    knoepfe = {}
    for b in driver.find_elements(By.XPATH, "//*[@id='connections']//a[normalize-space()='Kúpiť lístok']"):
        m = re.search(r"eSalesConnectionLoop:(\d+):", b.get_attribute("id") or "")
        knoepfe.setdefault(int(m.group(1)) if m else len(knoepfe), b)
    return [knoepfe[i] for i in sorted(knoepfe)]


def sichtbarer_text(driver):
    """Trefferliste ohne die eingeklappten Zwischenhalte, eine Angabe pro Zeile."""
    text = driver.execute_script("return (document.getElementById('connections') || document.body).innerText")
    return "\n".join(z.strip() for z in re.split(r"[\t\n]", text) if z.strip())


def bahnhof(driver, feld, name):
    inp = driver.find_element(By.ID, feld)
    inp.click()
    inp.clear()
    type_slowly(inp, name)
    # Vorschlagsliste abwarten; der passende Bahnhof ist der erste Vorschlag
    WebDriverWait(driver, 15).until(lambda d: [o for o in d.find_elements(By.CSS_SELECTOR, "a.dropdown-item")
                                               if o.is_displayed()])
    time.sleep(0.5)
    inp.send_keys(Keys.ENTER)
    time.sleep(0.5)
    wert = inp.get_attribute("value")
    print(f"{feld} ->", wert)
    if wert.replace(" ", "").lower() != name.replace(" ", "").lower():
        raise RuntimeError(f"Bahnhof nicht gefunden: {name!r} (Feld zeigt {wert!r})")


def fetch(driver, datum, uhrzeit):
    driver.get(SUCHE)
    WebDriverWait(driver, 30).until(lambda d: d.find_elements(By.ID, "fromInput"))
    time.sleep(2)
    if click_text(driver, r"^(Odmietnuť|Odmietnuť všetko|Iba nevyhnutné|Reject all|Decline)"):
        print("cookies: abgelehnt")
    bahnhof(driver, "fromInput", START)
    bahnhof(driver, "toInput", ZIEL)
    j, m, t = datum.split("-")
    driver.execute_script(SET_VALUE, driver.find_element(By.ID, "departDate"), f"{t}. {m}. {j}")
    driver.execute_script(SET_VALUE, driver.find_element(By.ID, "departTime"), uhrzeit)
    driver.find_element(By.ID, "actionSearchConnectionButton").click()
    WebDriverWait(driver, 60).until(lambda d: kaufen_knoepfe(d) or "nenašli" in sichtbarer_text(d))
    time.sleep(1)
    liste = sichtbarer_text(driver)
    shown = re.search(r"\n(\d{2})\.(\d{2})\.(\d{4})\n", liste)
    shown = f"{shown.group(3)}-{shown.group(2)}-{shown.group(1)}" if shown else ""
    if not shown and "nenašli žiadne spojenia" in liste:
        # „Na tento dátum sme nenašli žiadne spojenia“: z. B. nach dem Fahrplanwechsel noch kein Fahrplan oder
        # Strecke nicht im Verkauf (Berlin – Bratislava). Gilt als „keine Verbindungen“, nicht als Fehler.
        print("Seite: Na tento dátum sme nenašli žiadne spojenia (keine Verbindungen)")
        return liste, datum

    teile = [liste]
    for i in range(min(MAX_ZUEGE, len(kaufen_knoepfe(driver)))):
        try:
            if i:
                driver.get(SUCHE)
                WebDriverWait(driver, 30).until(lambda d: len(kaufen_knoepfe(d)) > i)
            driver.execute_script("arguments[0].click()", kaufen_knoepfe(driver)[i])
            WebDriverWait(driver, 30).until(lambda d: "/passenger" in d.current_url or "Pokračovať" in d.page_source)
            time.sleep(1)
            if not click_text(driver, r"^Pokračovať$"):
                raise RuntimeError("Knopf „Pokračovať“ nicht gefunden")
            WebDriverWait(driver, 30).until(lambda d: "Celková suma" in deep_text(d))
            time.sleep(1)
            teile.append(f"=== ANGEBOT {i} ===\n" + deep_text(driver))
        except Exception as e:
            print(f"Zug {i + 1}: kein Angebot ({type(e).__name__}: {str(e).splitlines()[0] if str(e) else ''})")
            teile.append(f"=== ANGEBOT {i} ===\nFEHLER {type(e).__name__}")
    return "\n".join(teile), shown


def parse(text):
    """Trefferliste: '09:37' / 'Praha hl.n.' / 'rj 277' / '14:02' / 'Bratislava hl.st.' / '4 hod. 25 min.' / '396 km',
    bei Umstieg mehr Zeiten und Züge dazwischen. Danach je Zug ein Abschnitt '=== ANGEBOT i ===' mit 'od 30.90 €'."""
    liste, *angebote = re.split(r"\n?=== ANGEBOT \d+ ===\n", text)
    # die Verbindungen stehen zwischen dem Datum und „Ďalšie spojenia“ und enden je mit der Entfernung „396 km“
    m = re.search(r"\n\d{2}\.\d{2}\.\d{4}\n(.*?)(?:Ďalšie spojenia|$)", liste, re.S)
    rows = []
    for i, block in enumerate(re.findall(r".*?\n\d+ km(?:\n|$)", m.group(1) if m else "", re.S)):
        zeiten = re.findall(r"^(\d{1,2}:\d{2})$", block, re.M)
        if i >= len(angebote):
            break  # Preis nicht abgefragt
        if len(zeiten) < 2:
            continue
        zuege = re.findall(r"^([A-Za-z]{1,4} \d{1,6})$", block, re.M)
        dauer = re.search(r"(?:(\d+) hod\.)?\s*(?:(\d+) min\.)?\n\d+ km", block)
        # mehrere Tarife möglich (z. B. EUROPA EXPRES nur für diesen Zug, EUROPA STANDARD); der billigste zählt
        tarife = [(float(p.replace(",", ".")), p, name.strip()) for name, p in
                  re.findall(r"\n([^\n]{3,40})\nod\s*([\d.,]+)\s*€", angebote[i])]
        tarif = min(tarife)[2] if tarife else ""
        preis = (re.search(r"()([\d.,]+)", min(tarife)[1]) if tarife
                 else re.search(r"Celková suma\n()([\d.,]+)\s*€", angebote[i]))
        rows.append({
            "abfahrt": zeiten[0].zfill(5), "ankunft": zeiten[-1].zfill(5),
            "dauer_min": int(dauer.group(1) or 0) * 60 + int(dauer.group(2) or 0) if dauer else "",
            "umstiege": max(len(zuege) - 1, 0), "tarif": tarif,
            "preis": preis.group(2) if preis else "",
            "bemerkung": "" if preis else "kein Preis angezeigt",
            # „rj 277“ wie bei den anderen Seiten groß schreiben
            "zuege": " + ".join(z.upper() if z.split()[0] == "rj" else z for z in zuege),
        })
    return rows


if __name__ == "__main__":
    run("zssk.sk", START, ZIEL, fetch, parse)
