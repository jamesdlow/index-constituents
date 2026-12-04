#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Build the "Supported indices" table from supported-indices.csv and
# docs/updated.json.
#   ./gen-supported-indices-md.py           print the table
#   ./gen-supported-indices-md.py --write   replace the table in README.md
#                                           (between the supported-indices
#                                           markers); update-daily.sh runs this

import json
import sys

import pandas as pd

RAW = 'https://raw.githubusercontent.com/jamesdlow/index-constituents/main/docs'
START = '<!-- supported-indices:start -->'
END = '<!-- supported-indices:end -->'

df = pd.read_csv('supported-indices.csv', skipinitialspace=True, dtype=str)

try:
    with open('docs/updated.json', encoding='utf-8') as f:
        updated = json.load(f)
except FileNotFoundError:
    updated = {}


def updated_cell(code):
    # Date the member list last changed (its newest archived snapshot);
    # flagged if the latest fetch attempt failed.
    info = updated.get(code, {})
    date = info.get('last_changed') or '–'
    if info.get('ok') is False:
        date += ' ⚠️'
    return date


table = pd.DataFrame({
    'Code': df['Code'],
    'Name': df['Name'],
    'Start': df['Start'],
    'Updated': df['Code'].map(updated_cell),
    'Source': [f'[{s}]({u})' for s, u in zip(df['Source'], df['Source URL'])],
    'Download': [' / '.join(f'[{fmt}]({RAW}/constituents-{c}.{fmt})' for fmt in ('json', 'csv')) for c in df['Code']],
}).to_markdown(index=False)

if '--write' not in sys.argv:
    print(table)
    sys.exit()

with open('README.md', encoding='utf-8') as f:
    readme = f.read()
before, rest = readme.split(START, 1)
_, after = rest.split(END, 1)
with open('README.md', 'w', encoding='utf-8') as f:
    f.write(f'{before}{START}\n{table}\n{END}{after}')
