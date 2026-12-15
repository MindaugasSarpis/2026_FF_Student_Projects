"""Key figures of the report and the presentation, from daten/vergleich.csv -> grafiken/kennzahlen.md.
    python skripte/kennzahlen.py
Sellers in OHNE are left out of every figure: a train still counts if at least two other sellers remain.
"""
import csv
import statistics
from collections import Counter, defaultdict

from pfade import ABFRAGEN_LOG, BASIS, PREISE, VERGLEICH

# Left out of all figures, with the reason (shown in the output)
OHNE = {
    "ltglink.lt": "the scraper recorded only LTG Link's flexible fare, not its cheaper non-refundable one",
}
OHNE_KUERZEL = {"ltg"}  # the same sellers as named in abfragen_log.csv (column "seite")
# Lead-time groups: searches within two days of the four lead times that were queried
VORLAUF = {"1 day": (0, 2), "1 week": (5, 9), "3 weeks": (19, 23), "6 weeks": (40, 44)}
# Price-gap bands in euro (lower bound inclusive)
BAENDER = [("same price everywhere", 0, 0.005), ("less than €5", 0.005, 5), ("€5 to €10", 5, 10), ("€10 to €20", 10, 20),
           ("€20 to €40", 20, 40), ("€40 to €80", 40, 80), ("more than €80", 80, float("inf"))]
MIN_VERGLEICHE = 100  # sellers with fewer comparisons are not listed
ZIEL = BASIS / "grafiken" / "kennzahlen.md"


def eur(text):
    return float(text.replace(",", "."))


def lesen(pfad):
    with open(pfad, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def main():
    zeilen = [z for z in lesen(VERGLEICH) if z["verkaeufer"] not in OHNE]
    zuege = defaultdict(list)
    for z in zeilen:
        zuege[(z["reise_datum"], z["nr"], z["abfahrt"], z["ankunft"])].append(z)
    zuege = {k: v for k, v in zuege.items() if len({z["verkaeufer"] for z in v}) >= 2}
    preise = {k: [eur(z["preis_eur"]) for z in v] for k, v in zuege.items()}
    abstand = {k: max(p) - min(p) for k, p in preise.items()}
    n = len(zuege)
    anders = sum(a > 0.005 for a in abstand.values())
    doppelt = sum(max(p) > 2 * min(p) for p in preise.values())
    paarung = Counter(v[0]["paarung"] for v in zuege.values())

    # Aufschlag jeder Preiszeile gegenüber dem billigsten verbliebenen Verkäufer desselben Zuges
    aufschlag = []
    for k, v in zuege.items():
        billigst = min(preise[k])
        for z in v:
            aufschlag.append((z["verkaeufer"], z["rolle"], (eur(z["preis_eur"]) - billigst) / billigst * 100 if billigst else 0.0))

    vorlauf = defaultdict(list)
    for k, v in zuege.items():
        tage = int(v[0]["vorlauf_tage"])
        for name, (von, bis) in VORLAUF.items():
            if von <= tage <= bis:
                vorlauf[name].append(abstand[k])

    roh = [z for z in lesen(PREISE) if z["quelle"] not in OHNE]
    log = [z for z in lesen(ABFRAGEN_LOG) if z["seite"] not in OHNE_KUERZEL]

    zeilen_md = [
        "# Key figures",
        "",
        "Written by `skripte/kennzahlen.py` from `daten/vergleich.csv`; do not edit by hand.",
        "",
        "Left out: " + "; ".join(f"{s} ({grund})" for s, grund in OHNE.items()) + ".",
        "",
        "## Data",
        "",
        f"- Searches: {len(log):,}",
        f"- Prices saved: {len(roh):,}",
        f"- Websites (without the ones left out): {len({z['quelle'] for z in roh})}",
        f"- Routes: {len({z['strecke_nr'] for z in roh})}",
        f"- Search days: {min(z['abfrage_datum'] for z in roh)} to {max(z['abfrage_datum'] for z in roh)}",
        "",
        "## Matching",
        "",
        f"- Same departure and arrival time: {paarung['gleiche Zeiten']:,}",
        f"- Shared train number: {paarung['gleiche Zugnummer']:,}",
        f"- Trains with prices from at least two websites: {n:,}",
        "",
        "## Price gap per train (most expensive minus cheapest website)",
        "",
        f"- Trains with different prices: {anders:,} ({anders / n:.0%})",
        f"- Median gap: €{statistics.median(abstand.values()):.2f}",
        f"- Largest gap: €{max(abstand.values()):.2f}",
        f"- One website more than twice as expensive as another: {doppelt:,} ({doppelt / n:.0%})",
        "",
        "| Gap | Trains |",
        "|---|---:|",
    ]
    for name, von, bis in BAENDER:
        zeilen_md.append(f"| {name} | {sum(von <= a < bis for a in abstand.values()):,} |")

    zeilen_md += ["", "## How often each website was cheapest (ties included)", "",
                  "| Website | Comparisons | Cheapest | Median markup |", "|---|---:|---:|---:|"]
    anzahl = Counter(a[0] for a in aufschlag)
    liste = []
    for s, c in anzahl.items():
        if c < MIN_VERGLEICHE:
            continue
        werte = [a[2] for a in aufschlag if a[0] == s]
        liste.append((sum(w < 0.5 for w in werte) / c, s, c, statistics.median(werte)))
    for anteil, s, c, median in sorted(liste, reverse=True):
        zeilen_md.append(f"| {s} | {c:,} | {anteil:.0%} | {median:.0f} % |")

    zeilen_md += ["", "## By role of the seller", "", "| Role | Prices | Cheapest |", "|---|---:|---:|"]
    for rolle in ("Start/Ziel", "Durchgang", "kein Bezug", "Vermittler"):
        werte = [a[2] for a in aufschlag if a[1] == rolle]
        if werte:
            zeilen_md.append(f"| {rolle} | {len(werte):,} | {sum(w < 0.5 for w in werte) / len(werte):.0%} |")

    zeilen_md += ["", "## Booking ahead (search within two days of each lead time)", "",
                  "| Booked ahead | Trains | Median gap | Different prices |", "|---|---:|---:|---:|"]
    for name in VORLAUF:
        w = vorlauf[name]
        zeilen_md.append(f"| {name} | {len(w):,} | €{statistics.median(w):.2f} | {sum(a > 0.005 for a in w) / len(w):.0%} |")

    # Foreign railways: trains offered both by a railway of the start or destination country (home) and by another
    # railway (role Durchgang or kein Bezug; Omio is not a railway). "Cheaper" = at least 1 cent below the cheapest
    # home railway. The cheapest price over all remaining websites shows how prices change with the lead time.
    ausland = {}
    for k, v in zuege.items():
        heim = [eur(z["preis_eur"]) for z in v if z["rolle"] == "Start/Ziel"]
        fremd = [eur(z["preis_eur"]) for z in v if z["rolle"] in ("Durchgang", "kein Bezug")]
        if heim and fremd:
            ausland[k] = min(fremd) < min(heim) - 0.005
    zeilen_md += ["", "## Foreign railways and price by lead time", "",
                  f"Trains offered by a railway of the start or destination country and by another railway: "
                  f"{len(ausland):,}; the other railway was cheaper for {sum(ausland.values()):,} "
                  f"({sum(ausland.values()) / len(ausland):.0%}).", "",
                  "| Booked ahead | Trains | Median cheapest price | Both kinds of railway | Other railway cheaper |",
                  "|---|---:|---:|---:|---:|"]
    for name, (von, bis) in VORLAUF.items():
        ks = [k for k, v in zuege.items() if von <= int(v[0]["vorlauf_tage"]) <= bis]
        fa = [ausland[k] for k in ks if k in ausland]
        zeilen_md.append(f"| {name} | {len(ks):,} | €{statistics.median(min(preise[k]) for k in ks):.2f} | {len(fa):,} | "
                         f"{sum(fa) / len(fa):.0%} |")
    zeilen_md.append("")

    ZIEL.parent.mkdir(exist_ok=True)
    ZIEL.write_text("\n".join(zeilen_md), encoding="utf-8")
    print(f"{n:,} trains, {anders / n:.0%} with different prices, median gap €{statistics.median(abstand.values()):.2f} -> {ZIEL}")


if __name__ == "__main__":
    main()
