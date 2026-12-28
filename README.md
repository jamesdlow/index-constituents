# index-constituents

[![update-daily](https://github.com/jamesdlow/index-constituents/actions/workflows/update-daily.yml/badge.svg)](https://github.com/jamesdlow/index-constituents/actions/workflows/update-daily.yml)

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
* A README table (and optional GitHub Pages site) generated from `supported-indices.csv`.

The goal is a free, dependable list of index members for stock screening apps. It is not a licensed data feed: see [Data sources](#data-sources) for where each list comes from and its limits.

## Supported indices

Download links point at the files in this repository via `raw.githubusercontent.com`. GitHub caches them for about 5 minutes, so a new update can take a few minutes to appear.

**Updated** is the date the member list last changed, that is, the date of its newest snapshot in the [historical data](#historical-data). Lists are checked every day; a date weeks back just means no members have been added or removed since. ⚠️ means the latest daily check failed, so the list may be out of date: see `last_fetched` and `error` in [updated.json](#freshness-updatedjson). **Source** is where the list comes from; see [Data sources](#data-sources) for caveats.

<!-- supported-indices:start -->
| Code        | Name                          | Start      | Updated       | Source                                                                                              | Download                                                                                                                                                                                                                      |
|:------------|:------------------------------|:-----------|:--------------|:----------------------------------------------------------------------------------------------------|:------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| csi300      | CSI 300 (沪深300)               | 2023/07    | 2026-12-14    | [CSI](https://www.csindex.com.cn/en/indices/index-detail/000300)                                    | [json](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-csi300.json) / [csv](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-csi300.csv)           |
| csi500      | CSI 500 (中证500)               | 2024/02    | 2026-12-27    | [CSI](https://www.csindex.com.cn/en/indices/index-detail/000905)                                    | [json](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-csi500.json) / [csv](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-csi500.csv)           |
| csi1000     | CSI 1000 (中证1000)             | 2024/02    | 2026-12-23    | [CSI](https://www.csindex.com.cn/en/indices/index-detail/000852)                                    | [json](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-csi1000.json) / [csv](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-csi1000.csv)         |
| sse         | SSE (上证综指)                    | 2023/07    | 2026-12-25    | [CSI](https://www.csindex.com.cn/en/indices/index-detail/000001)                                    | [json](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-sse.json) / [csv](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-sse.csv)                 |
| szse        | SZSE (深证成指)                   | 2023/07    | 2026-12-21    | [CNINDEX](https://www.cnindex.com.cn/module/index-detail.html?act_menu=1&indexCode=399001)          | [json](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-szse.json) / [csv](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-szse.csv)               |
| nasdaq100   | NASDAQ 100                    | 1995/01/27 | 2026-12-21    | [Slickcharts](https://www.slickcharts.com/nasdaq100)                                                | [json](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-nasdaq100.json) / [csv](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-nasdaq100.csv)     |
| sp500       | S&P 500                       | 1970/03/05 | 2026-12-22    | [Slickcharts](https://www.slickcharts.com/sp500)                                                    | [json](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-sp500.json) / [csv](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-sp500.csv)             |
| dowjones    | Dow Jones                     | 1982/08/30 | 2026-12-01    | [Slickcharts](https://www.slickcharts.com/dowjones)                                                 | [json](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-dowjones.json) / [csv](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-dowjones.csv)       |
| russell2000 | Russell 2000                  | 2026/12    | 2026-12-22    | [iShares IWM holdings](https://www.ishares.com/us/products/239710/ishares-russell-2000-etf)         | [json](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-russell2000.json) / [csv](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-russell2000.csv) |
| dax         | DAX                           | 1987/12/30 | 2026-12-06    | [Xtrackers DAX holdings](https://etf.dws.com/en-gb/LU0274211480-dax-ucits-etf-1c/)                  | [json](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-dax.json) / [csv](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-dax.csv)                 |
| hsi         | HSI (恒生指数)                    | 2024/01    | 2026-12-04    | [Hang Seng Indexes](https://www.hsi.com.hk/en-hk/indexes/all-indexes/index-details/?seriesCode=hsi) | [json](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-hsi.json) / [csv](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-hsi.csv)                 |
| ftse100     | FTSE 100                      | 1984/01/03 | 2026-12-18    | [Wikipedia](https://en.wikipedia.org/wiki/FTSE_100_Index)                                           | [json](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-ftse100.json) / [csv](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-ftse100.csv)         |
| ftsemib     | FTSE MIB                      | 2026/04    | 2026-12-04    | [Wikipedia](https://en.wikipedia.org/wiki/FTSE_MIB)                                                 | [json](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-ftsemib.json) / [csv](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-ftsemib.csv)         |
| cac40       | CAC 40                        | 2026/12    | 2026-12-04    | [Wikipedia](https://en.wikipedia.org/wiki/CAC_40)                                                   | [json](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-cac40.json) / [csv](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-cac40.csv)             |
| eurostoxx50 | EURO STOXX 50                 | 2026/12    | 2026-12-04    | [Wikipedia](https://en.wikipedia.org/wiki/EURO_STOXX_50)                                            | [json](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-eurostoxx50.json) / [csv](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-eurostoxx50.csv) |
| ibex35      | IBEX 35                       | 2026/12    | 2026-12-04    | [Wikipedia](https://en.wikipedia.org/wiki/IBEX_35)                                                  | [json](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-ibex35.json) / [csv](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-ibex35.csv)           |
| omxs30      | OMXS30                        | 2009/06/11 | 2026-12-15    | [Nasdaq](https://indexes.nasdaqomx.com/Index/Overview/OMXS30)                                       | [json](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-omxs30.json) / [csv](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-omxs30.csv)           |
| nikkei225   | Nikkei 225                    | 2026/12    | 2026-12-04    | [Nikkei](https://indexes.nikkei.co.jp/en/nkave/index/component?idx=nk225)                           | [json](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-nikkei225.json) / [csv](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-nikkei225.csv)     |
| topix       | TOPIX                         | 2026/12    | 2026-12-04    | [JPX](https://www.jpx.co.jp/english/markets/indices/topix/)                                         | [json](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-topix.json) / [csv](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-topix.csv)             |
| asx200      | S&P/ASX 200                   | 2026/12    | 2026-12-23    | [iShares IOZ holdings](https://www.blackrock.com/au/products/251852/ishares-core-sp-asx-200-etf)    | [json](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-asx200.json) / [csv](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-asx200.csv)           |
| nifty50     | NIFTY 50                      | 2008/01    | 2026-12-04 ⚠️ | [NIFTY Indices](https://www.niftyindices.com/indices/equity/broad-based-indices/nifty--50)          | [json](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-nifty50.json) / [csv](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-nifty50.csv)         |
| nqglci      | NASDAQ Global Large Cap Index | 2012/12/12 | 2026-12-19    | [Nasdaq](https://indexes.nasdaqomx.com/Index/Overview/NQGLCI)                                       | [json](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-nqglci.json) / [csv](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-nqglci.csv)           |
| nqbr        | NASDAQ Brazil Index           | 2012/12/03 | 2026-12-04    | [Nasdaq](https://indexes.nasdaqomx.com/Index/Overview/NQBR)                                         | [json](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-nqbr.json) / [csv](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-nqbr.csv)               |
| nqbrlc      | NASDAQ Brazil Large Cap Index | 2012/12/03 | 2026-12-04    | [Nasdaq](https://indexes.nasdaqomx.com/Index/Overview/NQBRLC)                                       | [json](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-nqbrlc.json) / [csv](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-nqbrlc.csv)           |
| nqca        | NASDAQ Canada Index           | 2012/12/03 | 2026-12-23    | [Nasdaq](https://indexes.nasdaqomx.com/Index/Overview/NQCA)                                         | [json](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-nqca.json) / [csv](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-nqca.csv)               |
| nqcalc      | NASDAQ Canada Large Cap Index | 2012/12/03 | 2026-12-08    | [Nasdaq](https://indexes.nasdaqomx.com/Index/Overview/NQCALC)                                       | [json](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-nqcalc.json) / [csv](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-nqcalc.csv)           |
| nqmx        | NASDAQ Mexico Index           | 2012/12/03 | 2026-12-16    | [Nasdaq](https://indexes.nasdaqomx.com/Index/Overview/NQMX)                                         | [json](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-nqmx.json) / [csv](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-nqmx.csv)               |
| nqmxlc      | NASDAQ Mexico Large Cap Index | 2012/12/03 | 2026-12-16    | [Nasdaq](https://indexes.nasdaqomx.com/Index/Overview/NQMXLC)                                       | [json](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-nqmxlc.json) / [csv](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-nqmxlc.csv)           |
<!-- supported-indices:end -->

## Usage

### Direct download
Use the links above. The URLs follow one pattern:

```sh
wget https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-$CODE.$FORMAT
```

### Use in your program

```python
import pandas as pd

df = pd.read_csv("https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/constituents-sp500.csv")
```

Each file has two columns, `Symbol` and `Name`.

For heavier use, cache the files in your own backend, or use the jsDelivr CDN, which serves the same paths (its branch cache can lag by up to about 12 hours):

```sh
https://cdn.jsdelivr.net/gh/jamesdlow/index-constituents@main/docs/constituents-$CODE.$FORMAT
```

### Build it yourself
Python 3.10 or later. Install [requirements.txt](./requirements.txt), then:

```sh
./get-constituents.py                 # every index
./get-constituents.py topix nikkei225 # only some
```

This writes `docs/constituents-<code>.csv` and `.json`. An index whose source fails, or returns fewer rows than expected, keeps its previous file and makes the script exit with status 1.

## Freshness: updated.json

[`docs/updated.json`](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/updated.json) says, for each index, how current its list is:

```json
"sp500": {
  "name": "S&P 500",
  "last_attempt": "2026-12-05T22:04:11Z",
  "ok": true,
  "error": null,
  "last_fetched": "2026-12-05T22:04:11Z",
  "count": 503,
  "last_changed": "2026-09-22"
}
```

* `last_fetched`: the last time the list was fetched successfully. If it is old, the source has been failing and the list may be stale.
* `ok` and `error`: whether the latest attempt worked, and why not. A failing source is retried within the run after 5 and 20 minutes before it counts as failed; the previous list is kept.
* `last_changed`: the date membership last changed, which is the date of the newest archived snapshot.
* `note` (only when present): something worth checking from the latest fetch, such as a ticker that was looked up automatically or a list that came from a backup source.

## Historical data

A snapshot is archived only on days an index's list **changes**, at:

```sh
https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/$PATH/constituents-$CODE.$FORMAT
```

[`docs/snapshots.json`](https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs/snapshots.json) lists every snapshot of each index, oldest first, with its date and `$PATH`:

```json
"sp500": [{"date":"1957-03-04","path":"1957/03/04"}, ... ,{"date":"2026-09-22","path":"2026/09/22"}]
```

To get an index **as of a date**, take the last entry whose `date` is on or before that date, and download that `path`. For example, in Python:

```python
import pandas as pd, requests

BASE = "https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs"
snapshots = requests.get(f"{BASE}/snapshots.json").json()["sp500"]
path = [s for s in snapshots if s["date"] <= "2024-06-30"][-1]["path"]
df = pd.read_csv(f"{BASE}/{path}/constituents-sp500.csv")
```

The GitHub Action runs `update-daily.sh` every day at 22:00 UTC: `get-constituents.py` fetches every index and records the result in `updated.json`, then `update-archive.py` copies each list that differs from its latest snapshot into `docs/YYYY/MM/DD/` and adds it to `snapshots.json`.

Snapshots from before this fork come from jcoffi's daily archive (`$PATH` like `2024/06/24`) and yfiua's monthly archive (`$PATH` like `2023/07`, taken on the 1st). A new snapshot is kept only when the list differs from the one before it, ignoring row order (Slickcharts reorders by weight daily). For lists from Wikipedia and fund holdings files (Slickcharts, iShares, Xtrackers), where company names get reworded often, only the symbols are compared, so a name-only edit shows up in the current file but does not create a snapshot; this is the `Compare` column of `supported-indices.csv`. SZSE and NIFTY 50 are compared the same way because their backup sources write some names differently. Copies that matched the snapshot before them were removed; they remain in git history. To rebuild `snapshots.json` from the files: `./update-archive.py --rebuild`.

History for an index starts at its **Start** date above. Dates before this repository began collecting were backfilled by jcoffi's fork from published change lists; those reconstructions are useful for research but are less reliable than the snapshots taken on the day.

**Gap in CSI 500:** there are no snapshots between February 2024 and 27 December 2026. The ones from April 2025 on held a different index and were removed, so a lookup for a date in that gap returns the February 2024 list.

### Historical tools
* `get-constituents-historical.py` (from yfiua) backfills snapshots from Wikipedia page revisions and the Wayback Machine, for example `python get-constituents-historical.py --indices nifty50`.
* `scripts/` (from jcoffi) holds the one-off backfill and audit scripts used to build the older histories, with their inputs in `sources/`.

## Data sources

| Index | Source | Notes |
|:--|:--|:--|
| S&P 500, NASDAQ 100, Dow Jones | [Slickcharts](https://www.slickcharts.com/) | |
| Russell 2000 | [iShares Russell 2000 ETF (IWM) holdings](https://www.ishares.com/us/products/239710/ishares-russell-2000-etf) | FTSE Russell no longer posts free full membership lists. IWM samples the index, so a few dozen of its smallest members can be missing. Cash, futures, CVRs and other non-stock lines are removed. |
| DAX | [Xtrackers DAX UCITS ETF holdings](https://etf.dws.com/en-gb/LU0274211480-dax-ucits-etf-1c/) | The fund holds the whole index. Its file lists ISINs, mapped to Yahoo tickers (`.DE`, Xetra) through [`isin-tickers.csv`](isin-tickers.csv). An ISIN not in that file is looked up on [OpenFIGI](https://www.openfigi.com/), added to it, and flagged in `note` in updated.json; if the lookup fails, the previous list is kept and `error` says which ISIN needs adding. Wikipedia's DAX table had lagged index changes by months. |
| FTSE 100 | [Wikipedia](https://en.wikipedia.org/wiki/FTSE_100_Index) | Bloomberg, the source before, blocks scripts. Updated within days of each quarterly review, and matched the Xtrackers FTSE 100 fund's holdings in Dec 2026. |
| Hang Seng | [Hang Seng Indexes](https://www.hsi.com.hk/) | The JSON feed behind its constituents page. |
| S&P/ASX 200 | [iShares Core S&P/ASX 200 ETF (IOZ) holdings](https://www.blackrock.com/au/products/251852/ishares-core-sp-asx-200-etf) | S&P licenses the official list. IOZ holds the full index; its file can lag an index change by a day. Cash and futures lines are removed. |
| EURO STOXX 50, CAC 40, IBEX 35, FTSE MIB | Wikipedia | STOXX shows only the top 10 members without registering. Euronext's CAC 40 composition feed is encrypted. Wikipedia lists are community maintained and can lag an index change by a few days. |
| OMXS30, Nasdaq Brazil / Canada / Mexico / Global | [Nasdaq OMX index site](https://indexes.nasdaqomx.com/) | Daily weightings export. |
| Nikkei 225 | [Nikkei Indexes](https://indexes.nikkei.co.jp/en/nkave/) | Official weights file, English names. |
| TOPIX | [JPX](https://www.jpx.co.jp/markets/indices/topix/) | Official weights file, updated monthly; names are in Japanese. |
| NIFTY 50 | [NIFTY Indices](https://www.niftyindices.com/), NSE archive as fallback | Official list. [Wikipedia](https://en.wikipedia.org/wiki/NIFTY_50) is the backup when both refuse the request. |
| CSI 300 / 500 / 1000, SSE | [中证指数](http://www.csindex.com.cn/) | Official lists. |
| SZSE | [CNINDEX](https://www.cnindex.com.cn/) | Official list from the index's publisher. [深交所](http://www.szse.cn/) (the exchange) is the backup. |

Index providers own their indices and usually license constituent data commercially. Check the provider's terms before relying on these files in a commercial product.

## Adding an index

1. Add a row to `INDICES` in `get-constituents.py`: code, name, fetch function, minimum rows. Reuse a parser (`wikipedia(...)`, `nasdaqomx(...)`, `get_constituents_from_ishares(...)`) where one fits.
2. Add the index to `supported-indices.csv`, with its source name and URL, and `Compare`: `rows` for an official source, `symbols` for Wikipedia, a fund holdings file or an index with a backup source.
3. Run `./get-constituents.py <code>` and check the output.
4. Run `./gen-supported-indices-md.py --write` to rebuild the table in this README (the daily run also does this). If you publish the GitHub Pages site, also run `./gen-index-html.py`.

## Credits
* [yfiua](https://github.com/yfiua), original author
* [jcoffi](https://github.com/jcoffi), daily archive, backfilled history and Nasdaq OMX indices
