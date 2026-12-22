# Key figures

Written by `skripte/kennzahlen.py` from `daten/vergleich.csv`; do not edit by hand.

Left out: ltglink.lt (the scraper recorded only LTG Link's flexible fare, not its cheaper non-refundable one).

## Data

- Searches: 36,365
- Prices saved: 181,030
- Websites (without the ones left out): 23
- Routes: 304
- Search days: 2026-10-13 to 2026-12-06

## Matching

- Same departure and arrival time: 23,500
- Shared train number: 2,702
- Trains with prices from at least two websites: 26,202

## Price gap per train (most expensive minus cheapest website)

- Trains with different prices: 24,504 (94%)
- Median gap: €10.98
- Largest gap: €289.11
- One website more than twice as expensive as another: 2,001 (8%)

| Gap | Trains |
|---|---:|
| same price everywhere | 1,698 |
| less than €5 | 5,826 |
| €5 to €10 | 4,768 |
| €10 to €20 | 5,202 |
| €20 to €40 | 4,963 |
| €40 to €80 | 2,523 |
| more than €80 | 1,222 |

## How often each website was cheapest (ties included)

| Website | Comparisons | Cheapest | Median markup |
|---|---:|---:|---:|
| cfl.lu | 715 | 100% | 0 % |
| eurostar.com | 4,074 | 100% | 0 % |
| vr.fi | 1,251 | 99% | 0 % |
| regiojet.com | 265 | 99% | 0 % |
| cp.pt | 1,223 | 98% | 0 % |
| renfe.com | 1,442 | 98% | 0 % |
| nsinternational.com | 945 | 93% | 0 % |
| mav.hu | 1,868 | 77% | 0 % |
| b-europe.com | 2,797 | 76% | 0 % |
| bahn.de | 13,314 | 73% | 0 % |
| sj.se | 981 | 70% | 0 % |
| trenitalia.com | 1,560 | 67% | 0 % |
| intercity.pl | 540 | 55% | 0 % |
| cd.cz | 3,768 | 55% | 0 % |
| oebb.at | 4,449 | 49% | 3 % |
| sbb.ch | 1,759 | 27% | 4 % |
| dsb.dk | 306 | 16% | 2 % |
| omio.com | 16,293 | 3% | 16 % |

## By role of the seller

| Role | Prices | Cheapest |
|---|---:|---:|
| Start/Ziel | 36,235 | 74% |
| Durchgang | 2,602 | 56% |
| kein Bezug | 2,522 | 61% |
| Vermittler | 16,293 | 3% |

## Booking ahead (search within two days of each lead time)

| Booked ahead | Trains | Median gap | Different prices |
|---|---:|---:|---:|
| 1 day | 8,338 | €16.27 | 93% |
| 1 week | 5,059 | €13.81 | 93% |
| 3 weeks | 6,393 | €9.81 | 94% |
| 6 weeks | 6,209 | €7.01 | 94% |

## Foreign railways and price by lead time

Trains offered by a railway of the start or destination country and by another railway: 3,992; the other railway was cheaper for 1,296 (32%).

| Booked ahead | Trains | Median cheapest price | Both kinds of railway | Other railway cheaper |
|---|---:|---:|---:|---:|
| 1 day | 8,338 | €80.00 | 1,408 | 23% |
| 1 week | 5,059 | €69.99 | 772 | 41% |
| 3 weeks | 6,393 | €58.75 | 935 | 36% |
| 6 weeks | 6,209 | €45.00 | 806 | 36% |
