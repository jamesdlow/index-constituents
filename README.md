# index-constituents

[![update-daily](https://github.com/jamesdlow/index-constituents/actions/workflows/update-daily.yml/badge.svg)](https://github.com/jamesdlow/index-constituents/actions/workflows/update-daily.yml)
[![Website](https://img.shields.io/badge/Visit-Website-blue?logo=github)](https://jamesdlow.github.io/index-constituents/)

Current and historical constituents of popular stock indices, as CSV and JSON files, updated daily.
All symbols use [Yahoo Finance](https://finance.yahoo.com/) format (for example `AAPL`, `SAP.DE`, `7203.T`, `BHP.AX`).

## About this fork

This repository combines two projects and extends them:

* **[yfiua/index-constituents](https://github.com/yfiua/index-constituents)**, the original. It publishes monthly snapshots and is still maintained. From it we take the current scraper code, its fixes (Slickcharts parser, Wikipedia support, broken symbols) and the historical backfill tool `get-constituents-historical.py`.
* **[jcoffi/index-constituents](https://github.com/jcoffi/index-constituents)**, a fork that stopped updating in February 2026. From it we take the **daily** schedule and daily archive (`docs/YYYY/MM/DD/`), the long backfilled histories (S&P 500 from 1970, Dow from 1982, NASDAQ 100 from 1995, DAX from 1987, FTSE 100 from 1984, NIFTY 50 from 2008), the official NIFTY 50 source, and the Nasdaq OMX indices (OMXS30 and Nasdaq's Brazil, Canada, Mexico and global indices).

On top of both, this fork adds:

* **Russell 2000, EURO STOXX 50, Nikkei 225 and TOPIX.**
* **IBEX 35 and S&P/ASX 200** actually published. They were in the original's code, but Wikipedia rejected its generic user agent, so the files were never written.
* A **minimum row count** for each index, so a broken or blocked source page never overwrites good data with a short or empty list.
* A website and README table generated from `supported-indices.csv`.

The goal is a free, dependable list of index members for stock screening apps. It is not a licensed data feed: see [Data sources](#data-sources) for where each list comes from and its limits.

## Supported indices

| Code        | Name                          | Start      | Download                                                                                                                                                                  |
|:------------|:------------------------------|:-----------|:--------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| csi300      | CSI 300 (沪深300)               | 2023/07    | [json](https://jamesdlow.github.io/index-constituents/constituents-csi300.json) / [csv](https://jamesdlow.github.io/index-constituents/constituents-csi300.csv)           |
| csi500      | CSI 500 (中证500)               | 2024/02    | [json](https://jamesdlow.github.io/index-constituents/constituents-csi500.json) / [csv](https://jamesdlow.github.io/index-constituents/constituents-csi500.csv)           |
| csi1000     | CSI 1000 (中证1000)             | 2024/02    | [json](https://jamesdlow.github.io/index-constituents/constituents-csi1000.json) / [csv](https://jamesdlow.github.io/index-constituents/constituents-csi1000.csv)         |
| sse         | SSE (上证综指)                    | 2023/07    | [json](https://jamesdlow.github.io/index-constituents/constituents-sse.json) / [csv](https://jamesdlow.github.io/index-constituents/constituents-sse.csv)                 |
| szse        | SZSE (深证成指)                   | 2023/07    | [json](https://jamesdlow.github.io/index-constituents/constituents-szse.json) / [csv](https://jamesdlow.github.io/index-constituents/constituents-szse.csv)               |
| nasdaq100   | NASDAQ 100                    | 1995/01/27 | [json](https://jamesdlow.github.io/index-constituents/constituents-nasdaq100.json) / [csv](https://jamesdlow.github.io/index-constituents/constituents-nasdaq100.csv)     |
| sp500       | S&P 500                       | 1970/03/05 | [json](https://jamesdlow.github.io/index-constituents/constituents-sp500.json) / [csv](https://jamesdlow.github.io/index-constituents/constituents-sp500.csv)             |
| dowjones    | Dow Jones                     | 1982/08/30 | [json](https://jamesdlow.github.io/index-constituents/constituents-dowjones.json) / [csv](https://jamesdlow.github.io/index-constituents/constituents-dowjones.csv)       |
| russell2000 | Russell 2000                  | 2026/12    | [json](https://jamesdlow.github.io/index-constituents/constituents-russell2000.json) / [csv](https://jamesdlow.github.io/index-constituents/constituents-russell2000.csv) |
| dax         | DAX                           | 1987/12/30 | [json](https://jamesdlow.github.io/index-constituents/constituents-dax.json) / [csv](https://jamesdlow.github.io/index-constituents/constituents-dax.csv)                 |
| hsi         | HSI (恒生指数)                    | 2024/01    | [json](https://jamesdlow.github.io/index-constituents/constituents-hsi.json) / [csv](https://jamesdlow.github.io/index-constituents/constituents-hsi.csv)                 |
| ftse100     | FTSE 100                      | 1984/01/03 | [json](https://jamesdlow.github.io/index-constituents/constituents-ftse100.json) / [csv](https://jamesdlow.github.io/index-constituents/constituents-ftse100.csv)         |
| ftsemib     | FTSE MIB                      | 2026/04    | [json](https://jamesdlow.github.io/index-constituents/constituents-ftsemib.json) / [csv](https://jamesdlow.github.io/index-constituents/constituents-ftsemib.csv)         |
| eurostoxx50 | EURO STOXX 50                 | 2026/12    | [json](https://jamesdlow.github.io/index-constituents/constituents-eurostoxx50.json) / [csv](https://jamesdlow.github.io/index-constituents/constituents-eurostoxx50.csv) |
| ibex35      | IBEX 35                       | 2026/12    | [json](https://jamesdlow.github.io/index-constituents/constituents-ibex35.json) / [csv](https://jamesdlow.github.io/index-constituents/constituents-ibex35.csv)           |
| omxs30      | OMXS30                        | 2009/06/11 | [json](https://jamesdlow.github.io/index-constituents/constituents-omxs30.json) / [csv](https://jamesdlow.github.io/index-constituents/constituents-omxs30.csv)           |
| nikkei225   | Nikkei 225                    | 2026/12    | [json](https://jamesdlow.github.io/index-constituents/constituents-nikkei225.json) / [csv](https://jamesdlow.github.io/index-constituents/constituents-nikkei225.csv)     |
| topix       | TOPIX                         | 2026/12    | [json](https://jamesdlow.github.io/index-constituents/constituents-topix.json) / [csv](https://jamesdlow.github.io/index-constituents/constituents-topix.csv)             |
| asx200      | S&P/ASX 200                   | 2026/12    | [json](https://jamesdlow.github.io/index-constituents/constituents-asx200.json) / [csv](https://jamesdlow.github.io/index-constituents/constituents-asx200.csv)           |
| nifty50     | NIFTY 50                      | 2008/01    | [json](https://jamesdlow.github.io/index-constituents/constituents-nifty50.json) / [csv](https://jamesdlow.github.io/index-constituents/constituents-nifty50.csv)         |
| nqglci      | NASDAQ Global Large Cap Index | 2012/12/12 | [json](https://jamesdlow.github.io/index-constituents/constituents-nqglci.json) / [csv](https://jamesdlow.github.io/index-constituents/constituents-nqglci.csv)           |
| nqbr        | NASDAQ Brazil Index           | 2012/12/03 | [json](https://jamesdlow.github.io/index-constituents/constituents-nqbr.json) / [csv](https://jamesdlow.github.io/index-constituents/constituents-nqbr.csv)               |
| nqbrlc      | NASDAQ Brazil Large Cap Index | 2012/12/03 | [json](https://jamesdlow.github.io/index-constituents/constituents-nqbrlc.json) / [csv](https://jamesdlow.github.io/index-constituents/constituents-nqbrlc.csv)           |
| nqca        | NASDAQ Canada Index           | 2012/12/03 | [json](https://jamesdlow.github.io/index-constituents/constituents-nqca.json) / [csv](https://jamesdlow.github.io/index-constituents/constituents-nqca.csv)               |
| nqcalc      | NASDAQ Canada Large Cap Index | 2012/12/03 | [json](https://jamesdlow.github.io/index-constituents/constituents-nqcalc.json) / [csv](https://jamesdlow.github.io/index-constituents/constituents-nqcalc.csv)           |
| nqmx        | NASDAQ Mexico Index           | 2012/12/03 | [json](https://jamesdlow.github.io/index-constituents/constituents-nqmx.json) / [csv](https://jamesdlow.github.io/index-constituents/constituents-nqmx.csv)               |
| nqmxlc      | NASDAQ Mexico Large Cap Index | 2012/12/03 | [json](https://jamesdlow.github.io/index-constituents/constituents-nqmxlc.json) / [csv](https://jamesdlow.github.io/index-constituents/constituents-nqmxlc.csv)           |

## Usage

### Direct download
Use the links above. The URLs follow one pattern:

```sh
wget https://jamesdlow.github.io/index-constituents/constituents-$CODE.$FORMAT
```

### Use in your program

```python
import pandas as pd

df = pd.read_csv("https://jamesdlow.github.io/index-constituents/constituents-sp500.csv")
```

Each file has two columns, `Symbol` and `Name`.

### Build it yourself
Python 3.10 or later. Install [requirements.txt](./requirements.txt), then:

```sh
./get-constituents.py                 # every index
./get-constituents.py topix nikkei225 # only some
```

This writes `docs/constituents-<code>.csv` and `.json`. An index whose source fails, or returns fewer rows than expected, keeps its previous file and makes the script exit with status 1.

## Historical data

```sh
# daily snapshot
https://jamesdlow.github.io/index-constituents/$YYYY/$MM/$DD/constituents-$CODE.$FORMAT
# monthly snapshot (the first of each month)
https://jamesdlow.github.io/index-constituents/$YYYY/$MM/constituents-$CODE.$FORMAT
```

The GitHub Action runs `update-daily.sh` every day at 22:00 UTC. It fetches every index, copies the results into the daily folder and, on the first run of a month, into the monthly folder.

History for an index starts at its **Start** date above. Dates before this repository began collecting were backfilled by jcoffi's fork from published change lists; those reconstructions are useful for research but are less reliable than the snapshots taken on the day.

### Historical tools
* `get-constituents-historical.py` (from yfiua) backfills snapshots from Wikipedia page revisions and the Wayback Machine, for example `python get-constituents-historical.py --indices nifty50`.
* `scripts/` (from jcoffi) holds the one-off backfill and audit scripts used to build the older histories, with their inputs in `sources/`.

## Data sources

| Index | Source | Notes |
|:--|:--|:--|
| S&P 500, NASDAQ 100, Dow Jones | [Slickcharts](https://www.slickcharts.com/) | |
| Russell 2000 | [iShares Russell 2000 ETF (IWM) holdings](https://www.ishares.com/us/products/239710/ishares-russell-2000-etf) | FTSE Russell no longer posts free full membership lists. IWM samples the index, so a few dozen of its smallest members can be missing. Cash, futures, CVRs and other non-stock lines are removed. |
| DAX, FTSE 100, Hang Seng | [Bloomberg](https://www.bloomberg.com/) | Bloomberg blocks many non-cloud IP addresses; it works from GitHub Actions. |
| EURO STOXX 50, IBEX 35, FTSE MIB, S&P/ASX 200 | Wikipedia | STOXX shows only the top 10 members without registering. Wikipedia lists are community maintained and can lag an index change by a few days. |
| OMXS30, Nasdaq Brazil / Canada / Mexico / Global | [Nasdaq OMX index site](https://indexes.nasdaqomx.com/) | Daily weightings export. |
| Nikkei 225 | [Nikkei Indexes](https://indexes.nikkei.co.jp/en/nkave/) | Official weights file, English names. |
| TOPIX | [JPX](https://www.jpx.co.jp/markets/indices/topix/) | Official weights file, updated monthly; names are in Japanese. |
| NIFTY 50 | [NIFTY Indices](https://www.niftyindices.com/), NSE archive as fallback | Official list. |
| CSI 300 / 500 / 1000, SSE | [中证指数](http://www.csindex.com.cn/) | Official lists. |
| SZSE | [深交所](http://www.szse.cn/) | Official list. |

Index providers own their indices and usually license constituent data commercially. Check the provider's terms before relying on these files in a commercial product.

## Adding an index

1. Add a row to `INDICES` in `get-constituents.py`: code, name, fetch function, minimum rows. Reuse a parser (`wikipedia(...)`, `nasdaqomx(...)`, `get_constituents_from_ishares(...)`) where one fits.
2. Add the index to `supported-indices.csv`.
3. Run `./get-constituents.py <code>` and check the output.
4. Regenerate the docs: `./gen-index-html.py`, and paste the output of `./gen-supported-indices-md.py` into this README.

## Credits
* [yfiua](https://github.com/yfiua), original author
* [jcoffi](https://github.com/jcoffi), daily archive, backfilled history and Nasdaq OMX indices
