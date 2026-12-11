#!/usr/bin/env python3
# coding: utf-8
#
# Archive today's constituent lists, but only those that changed.
#
# For each index, compares docs/constituents-<code>.csv with its most recent
# archived snapshot (all rows, or only the symbols, per the Compare column of
# supported-indices.csv). If the list differs (or there is no snapshot yet), the
# CSV and JSON are copied to docs/YYYY/MM/DD/ and the date is added to
# docs/snapshots.json. Unchanged lists are not copied again.
#
# docs/snapshots.json lists, per index, every snapshot whose contents differ
# from the one before it, oldest first:
#   {"sp500": [{"date": "1970-03-05", "path": "1970/03/05"}, ...], ...}
# To get an index as of a date, take the last entry whose date is on or
# before it and download docs/<path>/constituents-<code>.<csv|json>.
#
# Also sets last_changed (the date of the latest snapshot) in
# docs/updated.json.
#
# Usage:
#   ./update-archive.py            archive today's changes (UTC date, or
#                                  DATE_OVERRIDE=YYYY-MM-DD)
#   ./update-archive.py --rebuild  rebuild docs/snapshots.json by scanning
#                                  every archived file (older archives hold
#                                  a copy for every day or month)

import csv
import datetime
import glob
import json
import os
import re
import shutil
import sys

DOCS = 'docs'
SNAPSHOTS_FILE = os.path.join(DOCS, 'snapshots.json')
UPDATED_FILE = os.path.join(DOCS, 'updated.json')

DAILY = re.compile(r'^docs/(\d{4})/(\d{2})/(\d{2})/constituents-([a-z0-9]+)\.csv$')
MONTHLY = re.compile(r'^docs/(\d{4})/(\d{2})/constituents-([a-z0-9]+)\.csv$')


def load_compare_modes():
    # supported-indices.csv says, per index, what counts as a change:
    #   rows     any row differs (official sources)
    #   symbols  only the set of symbols differs (Wikipedia and fund
    #            holdings files, whose company names get reworded often)
    # Indices not listed there compare rows.
    with open('supported-indices.csv', encoding='utf-8', newline='') as f:
        rows = list(csv.reader(f, skipinitialspace=True))
    col = rows[0].index('Compare') if 'Compare' in rows[0] else None
    return {r[0]: r[col] for r in rows[1:] if r and col is not None}


COMPARE = load_compare_modes()


def read_csv_bytes(path, code):
    # Contents for comparison: ignores line endings and row order. Some
    # sources (Slickcharts) list members by weight, so the order shifts daily
    # while the members stay the same.
    with open(path, 'rb') as f:
        lines = f.read().replace(b'\r\n', b'\n').rstrip(b'\n').split(b'\n')
    if COMPARE.get(code) == 'symbols':
        symbols = [row[0] for row in csv.reader(l.decode('utf-8') for l in lines[1:]) if row]
        return '\n'.join(sorted(set(symbols))).encode('utf-8')
    return b'\n'.join(lines[:1] + sorted(lines[1:]))


def current_codes():
    return sorted(re.match(r'constituents-([a-z0-9]+)\.csv$', os.path.basename(p)).group(1)
                  for p in glob.glob(os.path.join(DOCS, 'constituents-*.csv')))


def rebuild():
    # Collect every archived CSV as (date, path, code). A monthly snapshot
    # counts as the first of its month; a daily one on the same date wins.
    found = {}
    for path in glob.glob(os.path.join(DOCS, '[0-9][0-9][0-9][0-9]', '**', 'constituents-*.csv'), recursive=True):
        path = path.replace(os.sep, '/')
        m = DAILY.match(path)
        if m:
            y, mo, d, code = m.groups()
            found[(code, f'{y}-{mo}-{d}', 0)] = f'{y}/{mo}/{d}'
            continue
        m = MONTHLY.match(path)
        if m:
            y, mo, code = m.groups()
            found[(code, f'{y}-{mo}-01', 1)] = f'{y}/{mo}'

    by_code = {}
    for (code, date, rank), path in sorted(found.items()):
        by_code.setdefault(code, {}).setdefault(date, path)  # rank 0 (daily) sorts first

    snapshots = {}
    for code, dates in by_code.items():
        entries, last = [], None
        for date in sorted(dates):
            content = read_csv_bytes(f'{DOCS}/{dates[date]}/constituents-{code}.csv', code)
            if content != last:
                entries.append({'date': date, 'path': dates[date]})
                last = content
        snapshots[code] = entries
    return snapshots


def archive_today(snapshots, today):
    path = today.strftime('%Y/%m/%d')
    date = today.isoformat()
    changed = []
    for code in current_codes():
        current = os.path.join(DOCS, f'constituents-{code}.csv')
        entries = snapshots.setdefault(code, [])
        latest = entries[-1] if entries else None
        if latest and latest['date'] > date:
            continue  # never archive behind a newer snapshot
        if latest and read_csv_bytes(f"{DOCS}/{latest['path']}/constituents-{code}.csv", code) == read_csv_bytes(current, code):
            continue
        os.makedirs(os.path.join(DOCS, path), exist_ok=True)
        for ext in ('csv', 'json'):
            shutil.copyfile(os.path.join(DOCS, f'constituents-{code}.{ext}'), os.path.join(DOCS, path, f'constituents-{code}.{ext}'))
        if latest and latest['date'] == date:
            # Re-run on the same day: today's snapshot was overwritten. Drop
            # it if it now matches the snapshot before it.
            entries.pop()
            if entries and read_csv_bytes(f"{DOCS}/{entries[-1]['path']}/constituents-{code}.csv", code) == read_csv_bytes(current, code):
                for ext in ('csv', 'json'):
                    os.remove(os.path.join(DOCS, path, f'constituents-{code}.{ext}'))
                if not os.listdir(os.path.join(DOCS, path)):
                    os.rmdir(os.path.join(DOCS, path))
                continue
        entries.append({'date': date, 'path': path})
        changed.append(code)
    return changed


def save_snapshots(snapshots):
    with open(SNAPSHOTS_FILE, 'w', encoding='utf-8') as f:
        f.write('{\n')
        codes = sorted(snapshots)
        for i, code in enumerate(codes):
            f.write(f'  {json.dumps(code)}: {json.dumps(snapshots[code], separators=(",", ":"))}')
            f.write(',\n' if i < len(codes) - 1 else '\n')
        f.write('}\n')


def update_last_changed(snapshots):
    try:
        with open(UPDATED_FILE, encoding='utf-8') as f:
            updated = json.load(f)
    except FileNotFoundError:
        updated = {}
    for code in current_codes():
        entries = snapshots.get(code)
        if entries:
            updated.setdefault(code, {})['last_changed'] = entries[-1]['date']
    with open(UPDATED_FILE, 'w', encoding='utf-8') as f:
        json.dump(updated, f, ensure_ascii=False, indent=2)
        f.write('\n')


if __name__ == '__main__':
    if '--rebuild' in sys.argv:
        snapshots = rebuild()
        print(f'Rebuilt snapshot index: {sum(len(v) for v in snapshots.values())} snapshots for {len(snapshots)} indices.')
    else:
        try:
            with open(SNAPSHOTS_FILE, encoding='utf-8') as f:
                snapshots = json.load(f)
        except FileNotFoundError:
            snapshots = rebuild()
        override = os.environ.get('DATE_OVERRIDE')
        today = datetime.date.fromisoformat(override) if override else datetime.datetime.now(datetime.timezone.utc).date()
        changed = archive_today(snapshots, today)
        print(f'Archived {len(changed)} changed list(s) for {today}: {", ".join(changed) or "none"}')
    save_snapshots(snapshots)
    update_last_changed(snapshots)
