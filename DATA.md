# Data sources and terms

The [MIT License](LICENSE) covers the code. It does not cover third-party data. Each series keeps the terms of its source, and anyone reusing it must check those terms. Checked on 2 January 2027.

| Files | Source | Terms |
|---|---|---|
| `history/iran_daily.csv`, `theaters.csv.gz`, `coercion_labels.csv` | [The GDELT Project](https://www.gdeltproject.org/) | Free to use and redistribute with a citation and link |
| `history/us_aircraft.csv` | Derived from [adsb.lol](https://www.adsb.lol) | [Open Database License](https://opendatacommons.org/licenses/odbl/1-0/); this file is shared under the same license |
| `history/sources.csv`: `ovx` | Chicago Board Options Exchange, CBOE Crude Oil ETF Volatility Index (OVXCLS), retrieved from [FRED, Federal Reserve Bank of St. Louis](https://fred.stlouisfed.org/series/OVXCLS) | Copyright, 2016, Chicago Board Options Exchange, Inc. Reprinted with permission. Citation required; no commercial redistribution without the owner's permission |
| `history/sources.csv`: `brent` | U.S. Energy Information Administration, Brent (DCOILBRENTEU), retrieved from [FRED](https://fred.stlouisfed.org/series/DCOILBRENTEU) | Cite the source and FRED |
| `history/sources.csv`: `usd_ils` | [Bank of Israel](https://www.boi.org.il/), representative exchange rate | Terms of the source |
| `history/sources.csv`: `wiki_*` | [Wikimedia pageviews](https://wikimedia.org/api/rest_v1/) | Terms of the source |
| `history/sources.csv`: `gps_*` | Daily regional sums computed from [GPSJAM](https://gpsjam.org) | No reuse license found; credited, removed on request |
| `history/sources.csv`: `iran_networks` | Daily minimum computed from [IODA, Georgia Tech](https://ioda.inetintel.cc.gatech.edu/) | Copyright Georgia Tech Research Corporation; no reuse license found; credited, removed on request |
| `history/markets.csv` | [Polymarket](https://polymarket.com) public price history | Terms of the source; not checked in detail |
| `history/events.csv`, `indications.csv` | Compiled for this project from the linked public reports | Facts with links; the reports belong to their publishers |
| `data` branch: `articles.db` and reports | Public RSS feeds and GDELT | Headlines, links and summaries of at most 300 characters. They belong to their publishers and are kept for research and attribution |

The project uses this data for non-commercial research. If you own material here and want it removed or credited differently, [open an issue](https://github.com/guyshalom1/osint-news-monitor/issues).
