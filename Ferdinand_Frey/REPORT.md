# Same train, different price

Ferdinand Frey, Best Research and Data Analysis Practices from CERN, Vilnius, December 2026

## Question

On a trip from Augsburg to Vilnius I found the same train between Warsaw and Vilnius at very different prices,
depending on the website. I wanted to know which booking website is usually the cheapest for a given train in
Europe, and whether that changes when you book earlier.

## Data

From 13 October to 1 November 2026 a set of Python scripts with Selenium searched 99 routes on 17 booking websites
every day: the railways' own websites and the reseller Omio. Each search covered a travel date 1, 7, 21 and 42 days
ahead, 2nd class, one adult, no rail card. Every connection found became one row in `daten/preise.csv`
(10,737 searches, 42,463 prices).

## Method

`skripte/auswertung.py` matches offers for the same train: same route and travel date, and either the same departure
and arrival time (5,657 trains) or a shared train number with similar times (429 trains). Prices in other currencies are converted to euro at the ECB rate of the search day,
prices that cover only part of the route are dropped, and Omio's booking fee is added as an estimate.
`skripte/kennzahlen.py` then computes the figures below. LTG Link is left out of all figures: the scraper recorded
only its flexible fare, not the cheaper non-refundable one.

## Results

6,086 trains could be compared on at least two websites. For 90 % of them the websites asked different prices.
The median gap between the cheapest and the most expensive website was €14.00, the largest €243; for 11 % of the
trains one website asked more than twice as much as another.

No website was always the cheapest. The railway of the country where the train starts or ends was the cheapest
(or tied) for 68 % of its prices, other railways for about half. SNCB Europe (91 %), NS International (88 %) and
MÁV (77 %) were cheapest most often, SBB least often among the railways (30 %). The reseller Omio was the cheapest for
5 % of its trains and typically asked 13 % more than the cheapest website.

Booking earlier made the gap smaller but did not remove it: the median gap was €20.30 one day and €21.01 one week ahead,
€11.01 three weeks and €8.39 six weeks ahead, and in every group about 90 % of trains still had different prices.
The groups contain different trains.

## Limits

Twenty days of searches and one fare type only. Prices with a rail card or non-refundable fares can rank the
websites differently. Searches blocked by bot checks (skipped, not bypassed) and the estimated Omio fee add uncertainty.

## Reproducing

`python rebuild.py` rebuilds `daten/vergleich.csv`, `daten/billigste_fahrt.csv`, `grafiken/kennzahlen.md` and both
figures from `daten/preise.csv`, identical to the committed files. The data are on Zenodo
([10.5281/zenodo.23669337](https://doi.org/10.5281/zenodo.23669337), CC BY 4.0), and the results are updated daily at
[sametrain.eu](https://sametrain.eu), which had 2,260 visits by 14 December 2026.
