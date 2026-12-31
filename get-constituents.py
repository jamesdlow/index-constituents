#!/usr/bin/env python3
# coding: utf-8
#
# Fetch the current constituents of each supported index and write them to
# docs/constituents-<code>.csv and docs/constituents-<code>.json.
#
# Every symbol is written in Yahoo Finance format (e.g. AAPL, SAP.DE, 7203.T).
# Add an index by writing a fetch function (or reusing a parser below) and
# adding a row to INDICES at the bottom of this file, then to
# supported-indices.csv.

import datetime
import io
import json
import os
import random
import re
import sys
import time

import pandas as pd
import requests
from fake_useragent import UserAgent
from selectorlib import Extractor

ua = UserAgent()
n_retries = 5

# After the first pass, indices that still failed are tried again after these
# waits (seconds), so a source that is down for a few minutes does not fail
# the run. Override with RETRY_DELAYS="300,900" (empty for none).
RETRY_DELAYS = [int(x) for x in os.environ.get('RETRY_DELAYS', '300,900').split(',') if x.strip()]

# Wikipedia asks automated clients to identify themselves.
WIKIPEDIA_HEADERS = {'User-Agent': 'index-constituents/1.0 (https://github.com/jamesdlow/index-constituents)'}

# Mapping from ISIN to Yahoo symbol for sources that give only ISINs
# (Xtrackers). New ISINs are looked up on OpenFIGI and appended.
ISIN_TICKERS_FILE = 'isin-tickers.csv'

# Notes a fetcher wants recorded in docs/updated.json for its index, e.g. a
# ticker that was looked up automatically and is worth checking.
NOTES = {}


def browser_headers():
    return {'User-Agent': ua.random}


# --- Parsers ---

def get_constituents_from_csindex(url, headers=None):
    def convert_symbol_csindex(symbol):
        if symbol[0] in '03':
            return symbol + '.SZ'
        if symbol[0] == '6':
            return symbol + '.SS'
        if symbol[0] in '48':
            return symbol + '.BJ'
        return symbol

    r = requests.get(url, headers=headers or browser_headers(), timeout=30)
    r.raise_for_status()
    df = pd.read_excel(io.BytesIO(r.content), dtype=str)

    # Handle potentially garbled or translated headers. Take the first match:
    # the files also carry an English name column after the Chinese one.
    sym_idx, name_idx = None, None
    for i, col in enumerate(df.columns):
        if sym_idx is None and ('Constituent Code' in col or '证券代码' in col or '成份券代码' in col):
            sym_idx = i
        if name_idx is None and ('Constituent Name' in col or '证券简称' in col or '成份券名称' in col):
            name_idx = i
    sym_idx = 0 if sym_idx is None else sym_idx
    name_idx = 1 if name_idx is None else name_idx

    df = df.iloc[:, [sym_idx, name_idx]]
    df.columns = ['Symbol', 'Name']
    df['Symbol'] = df['Symbol'].apply(convert_symbol_csindex)
    return df


def get_constituents_from_cnindex(code):
    # CNINDEX (Shenzhen Securities Information) compiles the Shenzhen indices.
    # The file is ordered by weight; sort by symbol so it does not reshuffle
    # daily and matches the exchange's own file.
    url = f'https://www.cnindex.com.cn/sample-detail/download?indexcode={code}'
    r = requests.get(url, headers=browser_headers(), timeout=30)
    r.raise_for_status()
    df = pd.read_excel(io.BytesIO(r.content), dtype=str)
    df = df[['样本代码', '样本简称']]
    df.columns = ['Symbol', 'Name']
    df = df.dropna()
    bad = df[~df['Symbol'].str.fullmatch(r'[03]\d{5}')]
    if len(bad):
        raise ValueError(f'unexpected codes on {url}: {bad["Symbol"].tolist()[:5]}')
    df['Symbol'] = df['Symbol'] + '.SZ'
    return df.sort_values('Symbol', ignore_index=True)


def get_constituents_szse():
    # CNINDEX first; the exchange's own site if that fails or looks incomplete.
    # www.szse.cn is often unreachable from GitHub's servers.
    try:
        df = get_constituents_from_cnindex('399001')
        if len(df) < 400:
            raise ValueError(f'only {len(df)} constituents from CNINDEX')
        return df
    except Exception as e:
        print(f'  CNINDEX failed, trying www.szse.cn: {e}')
        cnindex_error = e
    try:
        df = get_constituents_from_csindex('https://www.szse.cn/api/report/ShowReport?SHOWTYPE=xls&CATALOGID=1747_zs&ZSDM=399001')
    except Exception as e:
        raise RuntimeError(f'CNINDEX: {cnindex_error}; www.szse.cn: {e}') from e
    NOTES['szse'] = ['fetched from the backup source, www.szse.cn']
    return df


def get_constituents_from_slickcharts(url, headers=None):
    selector_yml = '''
                    Symbol:
                        css: 'div.col-lg-7 tr td:nth-of-type(3) a'
                        multiple: true
                        type: Text
                    Name:
                        css: 'div.col-lg-7 tr td:nth-of-type(2) a'
                        multiple: true
                        type: Text
                   '''
    e = Extractor.from_yaml_string(selector_yml)
    r = requests.get(url, headers=headers or browser_headers(), timeout=30)
    r.raise_for_status()
    data = e.extract(r.text)
    symbols = data.get('Symbol') or []
    names = data.get('Name') or []
    if len(symbols) != len(names):
        raise ValueError(f'{len(symbols)} symbols but {len(names)} names on {url}')
    return pd.DataFrame({'Symbol': symbols, 'Name': names})


def get_constituents_from_bloomberg(url, headers=None, converter=None):
    # No longer used for daily fetches (Bloomberg returns 403 to scripts);
    # kept for get-constituents-historical.py, which parses archived copies.
    selector_yml = '''
                    Symbol:
                        css: 'div.security-summary a.security-summary__ticker'
                        multiple: true
                        type: Text
                    Name:
                        css: 'div.security-summary a.security-summary__name'
                        multiple: true
                        type: Text
                   '''
    e = Extractor.from_yaml_string(selector_yml)
    r = requests.get(url, headers=headers or browser_headers(), timeout=30)
    r.raise_for_status()
    data = e.extract(r.text)
    symbols = data.get('Symbol') or []
    names = data.get('Name') or []
    if len(symbols) != len(names):
        raise ValueError(f'{len(symbols)} symbols but {len(names)} names on {url}')
    df = pd.DataFrame({'Symbol': symbols, 'Name': names})
    if converter:
        df['Symbol'] = df['Symbol'].apply(converter)
    return df


def get_constituents_from_wikipedia(url, headers=None, suffix='', converter=None):
    r = requests.get(url, headers=headers or WIKIPEDIA_HEADERS, timeout=30)
    r.raise_for_status()
    tables = pd.read_html(io.StringIO(r.text))

    for t in tables:
        sym_col = next((c for c in t.columns if str(c).lower() in ['ticker', 'symbol', 'code']), None)
        name_col = next((c for c in t.columns if str(c).lower() in ['company', 'security', 'company name', 'name']), None)

        if sym_col and name_col:
            df = t[[sym_col, name_col]].copy()
            df.columns = ['Symbol', 'Name']
            df['Symbol'] = df['Symbol'].astype(str).str.strip()
            if suffix:
                df['Symbol'] = df['Symbol'].str.replace(re.escape(suffix) + '$', '', regex=True) + suffix
            if converter:
                df['Symbol'] = df['Symbol'].apply(converter)
            return df
    raise ValueError(f'Could not find table on {url}')


def get_constituents_from_nasdaqomx(index_symbol, suffix, trade_date=None, lookback_days=7):
    # Nasdaq's index site exports a weightings file per trading day; walk back
    # over weekends and holidays until one exists.
    def normalize_symbol(symbol):
        return str(symbol).strip().upper().replace(' ', '-')

    if trade_date is None:
        trade_date = datetime.date.today()

    last_exc = None
    for i in range(lookback_days + 1):
        date = trade_date - datetime.timedelta(days=i)
        url = (
            'https://indexes.nasdaqomx.com/Index/ExportWeightings/'
            f'{index_symbol}?tradeDate={date:%Y-%m-%d}T00:00:00.000&timeOfDay=EOD'
        )
        try:
            r = requests.get(url, headers=browser_headers(), timeout=30)
            r.raise_for_status()
            if not r.content:
                raise ValueError('Empty response from Nasdaq OMX export')

            df_raw = pd.read_excel(io.BytesIO(r.content), header=None)
            header_row = None
            for idx, row in df_raw.iterrows():
                if 'Company Name' in row.values and 'Security Symbol' in row.values:
                    header_row = int(idx)
                    break
            if header_row is None:
                raise ValueError('Header row not found in Nasdaq OMX export')

            df = pd.read_excel(io.BytesIO(r.content), header=header_row)
            df = df[['Security Symbol', 'Company Name']].copy()
            df.columns = ['Symbol', 'Name']
            df['Symbol'] = [normalize_symbol(x) + suffix for x in df['Symbol'].tolist()]
            if df.empty:
                raise ValueError('Empty constituents file')
            return df
        except Exception as e:
            last_exc = e

    raise last_exc or RuntimeError('Failed to fetch Nasdaq OMX export')


def get_constituents_from_ishares(url, symbol_converter=None, ticker_pattern=r'[A-Z]{1,5}( [A-Z])?'):
    # iShares fund holdings CSV: a few lines of fund details, then a table
    # starting with a "Ticker" header row, then a disclaimer.
    # This lists what the fund owns, which for a sampled fund can be a few
    # stocks short of the index it tracks. Rows that are cash, futures,
    # collateral, or equities without a normal ticker (CVRs, escrows,
    # restricted lines) are dropped.
    r = requests.get(url, headers=browser_headers(), timeout=60)
    r.raise_for_status()
    lines = r.content.decode('utf-8-sig').splitlines()
    header = next(i for i, line in enumerate(lines) if line.startswith('Ticker,'))
    df = pd.read_csv(io.StringIO('\n'.join(lines[header:])), dtype=str, on_bad_lines='skip')
    df = df[df['Asset Class'] == 'Equity']
    df = df[df['Ticker'].str.fullmatch(ticker_pattern, na=False)]
    df = df[['Ticker', 'Name']].copy()
    df.columns = ['Symbol', 'Name']
    if symbol_converter:
        df['Symbol'] = df['Symbol'].apply(symbol_converter)
    return df.reset_index(drop=True)


# --- Index-specific fetchers ---

def get_constituents_nifty50():
    # Official NIFTY indices list first, then the NSE archive copy, then
    # Wikipedia: both official sites refuse some of GitHub's servers.
    urls = [
        'https://niftyindices.com/IndexConstituent/ind_nifty50list.csv',
        'https://archives.nseindia.com/content/indices/ind_nifty50list.csv',
    ]
    errors = []
    for url in urls:
        try:
            r = requests.get(url, headers=browser_headers(), timeout=30)
            r.raise_for_status()
            df = pd.read_csv(io.StringIO(r.text), dtype=str)
            df = df[['Symbol', 'Company Name']].dropna()
            if len(df) < 50:
                raise ValueError(f'only {len(df)} constituents on {url}')
            df.columns = ['Symbol', 'Name']
            df['Symbol'] = df['Symbol'].str.upper().str.replace(r'\.NS$', '', regex=True) + '.NS'
            return df
        except Exception as e:
            print(f'  {url} failed: {e}')
            errors.append(str(e))
    try:
        df = get_constituents_from_wikipedia('https://en.wikipedia.org/wiki/NIFTY_50', suffix='.NS').dropna()
        if len(df) < 50:
            raise ValueError(f'only {len(df)} constituents on Wikipedia')
    except Exception as e:
        raise RuntimeError('; '.join(errors + [str(e)])) from e
    NOTES['nifty50'] = ['fetched from the backup source, Wikipedia']
    return df


def get_constituents_russell2000():
    # FTSE Russell no longer publishes free full membership lists (only
    # reconstitution additions/deletions), so this uses the holdings of the
    # iShares Russell 2000 ETF (IWM). IWM uses representative sampling and
    # can be a few dozen of the smallest stocks short of the full index.
    # Yahoo writes share classes with a dash: "MOG A" -> "MOG-A".
    url = 'https://www.ishares.com/us/products/239710/ishares-russell-2000-etf/latest-holdings.csv'
    return get_constituents_from_ishares(url, symbol_converter=lambda s: s.replace(' ', '-'))


def get_constituents_asx200():
    # Holdings of the iShares Core S&P/ASX 200 ETF (IOZ), which holds the
    # whole index (S&P licenses the official list). ASX codes can contain
    # digits (S32, A2M, 360); Yahoo uses <code>.AX.
    url = ('https://www.blackrock.com/au/products/251852/ishares-core-s-p-asx-200-etf/'
           '1478358644060.ajax?fileType=csv&fileName=IOZ_holdings&dataType=fund')
    return get_constituents_from_ishares(url, symbol_converter=lambda s: s + '.AX', ticker_pattern=r'[A-Z0-9]{3,5}')


def lookup_isin_openfigi(isin, exch_code):
    # OpenFIGI (free, no key needed for small batches) maps an ISIN to the
    # exchange ticker, e.g. DE0006070006 on Xetra (GY) -> HOT.
    r = requests.post('https://api.openfigi.com/v3/mapping',
                      json=[{'idType': 'ID_ISIN', 'idValue': isin, 'exchCode': exch_code}],
                      headers={'Content-Type': 'application/json'}, timeout=30)
    r.raise_for_status()
    data = r.json()[0].get('data') or []
    return (data[0].get('ticker'), data[0].get('name')) if data else (None, None)


def get_constituents_from_xtrackers(fund_isin, exch_code, suffix, code, min_rows):
    # Xtrackers (DWS) holdings export for a fund that fully replicates its
    # index. It lists ISINs, not tickers: known ISINs map through
    # isin-tickers.csv, unknown ones are looked up on OpenFIGI, saved to the
    # file and noted in updated.json. An ISIN that cannot be mapped fails the
    # fetch, so the previous list stays published.
    url = f'https://etf.dws.com/etfdata/export/DEU/DEU/excel/product/constituent/{fund_isin}/'
    r = requests.get(url, headers=browser_headers(), timeout=30)
    r.raise_for_status()
    raw = pd.read_excel(io.BytesIO(r.content), header=None, dtype=str)
    header = next(i for i in range(len(raw)) if 'ISIN' in raw.iloc[i].astype(str).values)
    df = raw.iloc[header + 1:].copy()
    df.columns = raw.iloc[header].astype(str).values
    # Shares only, with a real ISIN and a name: drops cash, futures and
    # unnamed money-market lines. Preference shares (VW, Henkel) have been
    # labelled separately since late December 2026.
    keep = (df['Type of Security'].isin(['Aktien', 'Equity', 'Preferred Stock', 'Vorzugsaktien'])
            & df['ISIN'].str.fullmatch(r'[A-Z]{2}[A-Z0-9]{9}[0-9]', na=False)
            & (df['Name'].str.strip() != '-'))
    if keep.sum() < min_rows:
        out = df[~keep & df['Name'].notna()]
        skipped = [f'{n} ({t})' for n, t in zip(out['Name'], out['Type of Security'])]
        raise ValueError(f'only {keep.sum()} shares, expected at least {min_rows}; skipped: {", ".join(skipped)}')
    df = df[keep]

    tickers = pd.read_csv(ISIN_TICKERS_FILE, dtype=str)
    known = dict(zip(tickers['ISIN'], zip(tickers['Symbol'], tickers['Name'])))
    NOTES[code] = []
    rows, added = [], []
    for isin, fund_name in zip(df['ISIN'], df['Name']):
        if isin not in known:
            ticker, figi_name = lookup_isin_openfigi(isin, exch_code)
            if not ticker:
                raise ValueError(f'no ticker for {isin} ({fund_name}); add it to {ISIN_TICKERS_FILE}')
            known[isin] = (ticker + suffix, figi_name or fund_name)
            added.append({'ISIN': isin, 'Symbol': ticker + suffix, 'Name': known[isin][1],
                          'Added': datetime.date.today().isoformat(), 'Via': 'OpenFIGI'})
            NOTES[code].append(f'{ticker + suffix} ({known[isin][1]}, {isin}) looked up on OpenFIGI; check it')
        rows.append(known[isin])
    if added:
        tickers = pd.concat([tickers, pd.DataFrame(added)]).sort_values('Symbol')
        tickers.to_csv(ISIN_TICKERS_FILE, index=False)
    return pd.DataFrame(rows, columns=['Symbol', 'Name'])


def get_constituents_dax():
    # Holdings of the Xtrackers DAX UCITS ETF, which holds the whole index.
    # Every member gets .DE (Xetra), including Airbus and Qiagen.
    return get_constituents_from_xtrackers('LU0274211480', 'GY', '.DE', 'dax', min_rows=40)


def get_constituents_topix():
    # JPX publishes the TOPIX constituent weights each month (Japanese only,
    # Shift-JIS). Codes may be alphanumeric (e.g. 130A); Yahoo uses <code>.T.
    url = 'https://www.jpx.co.jp/automation/markets/indices/topix/files/topixweight_j.csv'
    r = requests.get(url, headers=browser_headers(), timeout=60)
    r.raise_for_status()
    df = pd.read_csv(io.StringIO(r.content.decode('shift_jis', errors='replace')), dtype=str)
    df = df[['コード', '銘柄名']].dropna()
    df.columns = ['Symbol', 'Name']
    df = df[df['Symbol'].str.fullmatch(r'[0-9A-Z]{4}')]
    df['Symbol'] = df['Symbol'] + '.T'
    return df.reset_index(drop=True)


def get_constituents_hsi():
    # Hang Seng Indexes' own site feeds its constituent page from this JSON
    # API. Yahoo pads Hong Kong codes to four digits: 5 -> 0005.HK.
    url = ('https://www.hsi.com.hk/api/wsit-hsi-ddoc-ea-public-website-proxy/v1/'
           'product-data/pub/constituent/metadata/v2?data=rt&seriesCode=hsi&language=en-hk')
    r = requests.get(url, headers=browser_headers(), timeout=30)
    r.raise_for_status()
    rows = r.json()['data']['viewConsDetail']['00001.00']
    df = pd.DataFrame({'Symbol': [str(x['stockCode']).zfill(4) + '.HK' for x in rows],
                       'Name': [x['stockName'] for x in rows]})
    return df.drop_duplicates('Symbol').sort_values('Symbol').reset_index(drop=True)


def get_constituents_nikkei225():
    # Nikkei's own constituent weight file (English names).
    url = 'https://indexes.nikkei.co.jp/nkave/archives/file/nikkei_stock_average_weight_en.csv'
    r = requests.get(url, headers=browser_headers(), timeout=30)
    r.raise_for_status()
    df = pd.read_csv(io.StringIO(r.content.decode('utf-8', errors='replace')), dtype=str)
    df = df[['Code', 'Company Name']].dropna()
    df.columns = ['Symbol', 'Name']
    df = df[df['Symbol'].str.fullmatch(r'[0-9A-Z]{4}')]
    df['Symbol'] = df['Symbol'] + '.T'
    return df.reset_index(drop=True)


# --- Index list ---
# (code, name, fetch function, minimum rows expected).
# A result with fewer rows than the minimum counts as a failed fetch, so a
# broken page never overwrites good data with a short or empty list.

def csindex(code, max_rows=None):
    # max_rows catches a wrong code: until Dec 2026 csi500 fetched 000500,
    # a different index with 600 members, which the minimum did not notice.
    def fetch():
        df = get_constituents_from_csindex(f'https://oss-ch.csindex.com.cn/static/html/csindex/public/uploads/file/autofile/cons/{code}cons.xls')
        if max_rows and len(df) > max_rows:
            raise ValueError(f'{len(df)} constituents in {code}, expected at most {max_rows}')
        return df
    return fetch


def slickcharts(page):
    return lambda: get_constituents_from_slickcharts(f'https://www.slickcharts.com/{page}')


def wikipedia(page, suffix='', converter=None):
    return lambda: get_constituents_from_wikipedia(f'https://en.wikipedia.org/wiki/{page}', suffix=suffix, converter=converter)


def nasdaqomx(symbol, suffix):
    return lambda: get_constituents_from_nasdaqomx(symbol, suffix)


INDICES = [
    # Europe and Hong Kong majors
    # FTSE 100 tickers are bare EPICs; Yahoo writes BT.A as BT-A.L.
    ('dax', 'DAX', get_constituents_dax, 40),
    ('hsi', 'Hang Seng Index', get_constituents_hsi, 70),
    ('ftse100', 'FTSE 100', wikipedia('FTSE_100_Index', converter=lambda s: s.replace('.', '-') + '.L'), 95),

    # China
    ('csi300', 'CSI 300', csindex('000300', max_rows=310), 290),
    ('csi500', 'CSI 500', csindex('000905', max_rows=510), 490),
    ('csi1000', 'CSI 1000', csindex('000852', max_rows=1010), 990),
    ('sse', 'SSE', csindex('000001'), 1000),
    ('szse', 'SZSE', get_constituents_szse, 400),

    # US
    ('nasdaq100', 'NASDAQ 100', slickcharts('nasdaq100'), 100),
    ('sp500', 'S&P 500', slickcharts('sp500'), 500),
    ('dowjones', 'Dow Jones', slickcharts('dowjones'), 30),
    ('russell2000', 'Russell 2000', get_constituents_russell2000, 1800),

    # Europe
    ('eurostoxx50', 'EURO STOXX 50', wikipedia('EURO_STOXX_50'), 50),
    # Euronext's own composition feed is encrypted; its member list matched
    # Wikipedia's when this was added (Dec 2026).
    ('cac40', 'CAC 40', wikipedia('CAC_40'), 40),
    ('ibex35', 'IBEX 35', wikipedia('IBEX_35'), 35),
    ('ftsemib', 'FTSE MIB', wikipedia('FTSE_MIB'), 40),
    ('omxs30', 'OMXS30', nasdaqomx('OMXS30', '.ST'), 30),

    # Asia-Pacific
    ('nikkei225', 'Nikkei 225', get_constituents_nikkei225, 225),
    ('topix', 'TOPIX', get_constituents_topix, 1500),
    ('nifty50', 'NIFTY 50', get_constituents_nifty50, 50),
    ('asx200', 'S&P/ASX 200', get_constituents_asx200, 195),

    # Nasdaq country indices
    ('nqglci', 'NASDAQ Global Large Cap Index', nasdaqomx('NQGLCI', ''), 100),
    ('nqbr', 'NASDAQ Brazil Index', nasdaqomx('NQBR', '.SA'), 20),
    ('nqbrlc', 'NASDAQ Brazil Large Cap Index', nasdaqomx('NQBRLC', '.SA'), 20),
    ('nqca', 'NASDAQ Canada Index', nasdaqomx('NQCA', '.TO'), 20),
    ('nqcalc', 'NASDAQ Canada Large Cap Index', nasdaqomx('NQCALC', '.TO'), 20),
    ('nqmx', 'NASDAQ Mexico Index', nasdaqomx('NQMX', '.MX'), 10),
    ('nqmxlc', 'NASDAQ Mexico Large Cap Index', nasdaqomx('NQMXLC', '.MX'), 10),
]

UPDATED_FILE = 'docs/updated.json'


def utc_now():
    return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def fetch_and_save(code, name, fetch_func, min_rows):
    # Returns (number of constituents, None) on success or (None, error).
    print(f'Fetching the constituents of {name}...')
    error = None
    for i in range(n_retries):
        try:
            df = fetch_func()
            df = df.dropna().drop_duplicates(subset='Symbol')
            if len(df) < min_rows:
                raise ValueError(f'only {len(df)} constituents, expected at least {min_rows}')
            df.to_csv(f'docs/constituents-{code}.csv', index=False)
            df.to_json(f'docs/constituents-{code}.json', orient='records')
            print(f'  {len(df)} constituents')
            return len(df), None
        except Exception as e:
            error = str(e)
            print(f'  Attempt {i+1} failed: {e}')
            if i < n_retries - 1:
                time.sleep(random.paretovariate(2) * 5)
    print(f'Failed to fetch the constituents of {name}.')
    return None, error


def record_fetch(updated, code, name, count, error):
    # docs/updated.json keeps, for each index, when it was last fetched
    # successfully and whether the latest attempt worked. update-archive.py
    # adds when its membership last changed.
    entry = updated.setdefault(code, {})
    entry['name'] = name
    entry['last_attempt'] = utc_now()
    entry['ok'] = error is None
    entry['error'] = error
    if error is None:
        entry['last_fetched'] = entry['last_attempt']
        entry['count'] = count
    if NOTES.get(code):
        entry['note'] = '; '.join(NOTES[code])
    else:
        entry.pop('note', None)


def load_updated():
    try:
        with open(UPDATED_FILE, encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def save_updated(updated):
    order = [code for code, _, _, _ in INDICES]
    updated = {code: updated[code] for code in sorted(updated, key=lambda c: order.index(c) if c in order else len(order))}
    with open(UPDATED_FILE, 'w', encoding='utf-8') as f:
        json.dump(updated, f, ensure_ascii=False, indent=2)
        f.write('\n')


if __name__ == '__main__':
    # Optionally fetch only some indices: ./get-constituents.py topix nikkei225
    only = set(sys.argv[1:])
    updated = load_updated()
    pending = [row for row in INDICES if not only or row[0] in only]
    for round_no, delay in enumerate([0] + RETRY_DELAYS):
        if not pending:
            break
        if delay:
            print(f'\n{len(pending)} failed ({", ".join(r[0] for r in pending)}); '
                  f'retry round {round_no} in {delay // 60} min...' if delay >= 60 else f'retry round {round_no} in {delay} s...')
            time.sleep(delay)
        failed = []
        for code, name, func, min_rows in pending:
            count, error = fetch_and_save(code, name, func, min_rows)
            record_fetch(updated, code, name, count, error)
            if error:
                failed.append((code, name, func, min_rows))
        pending = failed
    status = 1 if pending else 0

    save_updated(updated)
    print('Done.')
    sys.exit(status)
