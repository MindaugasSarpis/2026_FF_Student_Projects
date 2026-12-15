# Key figures

Written by `skripte/kennzahlen.py` from `daten/vergleich.csv`; do not edit by hand.

Left out: ltglink.lt (the scraper recorded only LTG Link's flexible fare, not its cheaper non-refundable one).

## Data

- Searches: 10,737
- Prices saved: 42,463
- Websites: 17
- Routes: 99
- Search days: 2026-10-13 to 2026-11-01

## Matching

- Same departure and arrival time: 5,657
- Shared train number: 429
- Trains with prices from at least two websites: 6,086

## Price gap per train (most expensive minus cheapest website)

- Trains with different prices: 5,505 (90%)
- Median gap: €14.00
- Largest gap: €243.00
- One website more than twice as expensive as another: 673 (11%)

| Gap | Trains |
|---|---:|
| same price everywhere | 581 |
| less than €5 | 1,119 |
| €5 to €10 | 793 |
| €10 to €20 | 1,149 |
| €20 to €40 | 1,531 |
| €40 to €80 | 503 |
| more than €80 | 410 |

## How often each website was cheapest (ties included)

| Website | Comparisons | Cheapest | Median markup |
|---|---:|---:|---:|
| eurostar.com | 1,219 | 100% | 0 % |
| b-europe.com | 664 | 91% | 0 % |
| nsinternational.com | 192 | 88% | 0 % |
| mav.hu | 630 | 77% | 0 % |
| bahn.de | 3,196 | 66% | 0 % |
| intercity.pl | 230 | 61% | 0 % |
| trenitalia.com | 786 | 58% | 0 % |
| oebb.at | 1,883 | 53% | 0 % |
| cd.cz | 996 | 52% | 0 % |
| sbb.ch | 977 | 30% | 3 % |
| omio.com | 2,630 | 5% | 13 % |

## By role of the seller

| Role | Prices | Cheapest |
|---|---:|---:|
| Start/Ziel | 9,056 | 68% |
| Durchgang | 562 | 49% |
| kein Bezug | 1,212 | 53% |
| Vermittler | 2,630 | 5% |

## Booking ahead (search within two days of each lead time)

| Booked ahead | Trains | Median gap | Different prices |
|---|---:|---:|---:|
| 1 day | 1,537 | €20.30 | 91% |
| 1 week | 1,312 | €21.01 | 92% |
| 3 weeks | 1,708 | €11.01 | 90% |
| 6 weeks | 1,458 | €8.39 | 89% |
