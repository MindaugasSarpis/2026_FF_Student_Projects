"""Wie oft eine Strecke abgefragt wird (listen/takt.csv, geschrieben von skripte/strecken_gewichten.py).

Eine Strecke läuft, wenn (Tagesnummer + versatz) durch alle_tage teilbar ist. Dieser Takt ist bewusst nie 7: Bei
festem Wochentag der Abfrage läge auch der Reisetag immer auf denselben Wochentagen (Vorlauf 1, 7, 21, 42).
"""
import csv
import os
from datetime import date

from pfade import LISTEN

TAKT = LISTEN / "takt.csv"
TAKT_NEU = 8  # Strecken, die noch nicht in takt.csv stehen (nach der Anlaufzeit)
IMMER_TAEGLICH = LISTEN / "immer_taeglich.csv"
# Anlaufzeit (seit 19.11.2026, Wunsch des Nutzers): Neue Strecken laufen ihre ersten ANLAUF_TAGE Tage alle ANLAUF_TAKT
# Tage, damit sie schneller genug Daten für die Website haben; danach gilt takt.csv bzw. TAKT_NEU. Eine Strecke, die
# weder in takt.csv noch in neue_strecken.csv steht, wird beim ersten Aufruf mit dem Lauftag eingetragen.
NEUE_STRECKEN = LISTEN / "neue_strecken.csv"
ANLAUF_TAGE, ANLAUF_TAKT = 14, 2


def lauftag():
    """Der Tag, für den der Takt gilt: taeglich.py hält ihn fest, damit ein Lauf über Mitternacht einheitlich bleibt."""
    return date.fromisoformat(os.environ.get("BAHN_LAUFTAG") or date.today().isoformat())


def takt_lesen():
    """nr -> (alle_tage, versatz); leer, wenn es keine Liste gibt (dann läuft alles täglich)."""
    if not TAKT.exists():
        return {}
    with open(TAKT, encoding="utf-8-sig", newline="") as f:
        return {r["nr"]: (int(r["alle_tage"]), int(r["versatz"])) for r in csv.DictReader(f, delimiter=";")}


def immer_taeglich():
    """Strecken aus listen/immer_taeglich.csv laufen auf Wunsch des Nutzers jeden Tag, egal was die Gewichtung sagt."""
    if not IMMER_TAEGLICH.exists():
        return set()
    with open(IMMER_TAEGLICH, encoding="utf-8-sig", newline="") as f:
        return {r["nr"] for r in csv.DictReader(f, delimiter=";")}


def neu_seit(nr, takt):
    """Seit wann die Strecke dabei ist (aus neue_strecken.csv), oder None für alte Strecken aus takt.csv."""
    seit = {}
    if NEUE_STRECKEN.exists():
        with open(NEUE_STRECKEN, encoding="utf-8-sig", newline="") as f:
            seit = {r["nr"]: date.fromisoformat(r["seit"]) for r in csv.DictReader(f, delimiter=";")}
    if nr in seit:
        return seit[nr]
    if nr in takt:
        return None
    try:  # neue Strecke: ab heute (Lauftag) eintragen
        neu = not NEUE_STRECKEN.exists()
        with open(NEUE_STRECKEN, "a", encoding="utf-8", newline="") as f:
            if neu:
                f.write("nr;seit\n")
            f.write(f"{nr};{lauftag().isoformat()}\n")
    except OSError:
        pass
    return lauftag()


def faellig(nr, takt, tag=None):
    """Ist die Strecke an diesem Tag dran? Ohne Liste immer."""
    if not takt or nr in immer_taeglich():
        return True
    tag = tag or lauftag()
    alle_tage, versatz = takt.get(nr, (TAKT_NEU, int(nr) % TAKT_NEU))
    seit = neu_seit(nr, takt)
    if seit and 0 <= (tag - seit).days < ANLAUF_TAGE and alle_tage > ANLAUF_TAKT:
        alle_tage, versatz = ANLAUF_TAKT, int(nr) % ANLAUF_TAKT
    return (tag.toordinal() + versatz) % alle_tage == 0
