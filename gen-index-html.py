#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Regenerate docs/index.html from supported-indices.csv.
# Run after adding an index:  ./gen-index-html.py
# (update-timestamp.sh later replaces the last five lines, the footer.)

import html
import json
import subprocess
import sys

import pandas as pd

SITE = 'https://jamesdlow.github.io/index-constituents'
REPO = 'https://github.com/jamesdlow/index-constituents'

df = pd.read_csv('supported-indices.csv', skipinitialspace=True, dtype=str)

rows = []
for _, r in df.iterrows():
    code = html.escape(r['Code'])
    links = ' / '.join(f'<a href="{SITE}/constituents-{code}.{fmt}">{fmt}</a>' for fmt in ('json', 'csv'))
    rows.append(
        '      <tr>'
        f'<td>{code}</td><td>{html.escape(r["Name"])}</td><td>{html.escape(r["Start"])}</td><td>{links}</td>'
        '</tr>'
    )

index_data = json.dumps(
    [{'code': r['Code'], 'name': r['Name'], 'start': r['Start']} for _, r in df.iterrows()],
    ensure_ascii=False, indent=6,
)

page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Get index constituents</title>
<style>
body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; max-width: 960px; margin: 2em auto; padding: 0 1em; line-height: 1.5; }}
table, th, td {{ border: 1px solid #999; border-collapse: collapse; padding: 4px 8px; text-align: left; }}
code {{ background: #f3f3f3; padding: 1px 4px; }}
</style>
</head>
<body>
  <h1>Get index constituents</h1>

  <p>Current and historical constituents of popular stock indices, updated daily. All symbols use <a href="https://finance.yahoo.com/">Yahoo Finance</a> format.</p>

  <h2>Supported indices</h2>
  <table>
    <thead>
      <tr><th>Code</th><th>Name</th><th>Start</th><th>Download</th></tr>
    </thead>
    <tbody>
{chr(10).join(rows)}
    </tbody>
  </table>

  <h2 id="historical-data">Historical data</h2>

  <select id="code" onchange="updateButtonState()">
    <option selected disabled value="">--- select index ---</option>
  </select>
  <label for="date">Date:</label>
  <input type="date" id="date" onchange="updateButtonState()">
  <br><br>
  <button id="btn-daily-json" onclick="downloadFile('daily', 'json')">Daily JSON</button>
  <button id="btn-daily-csv" onclick="downloadFile('daily', 'csv')">Daily CSV</button>
  <button id="btn-monthly-json" onclick="downloadFile('monthly', 'json')">Monthly JSON</button>
  <button id="btn-monthly-csv" onclick="downloadFile('monthly', 'csv')">Monthly CSV</button>

  <script>
    const SITE = "{SITE}";
    const indexData = {index_data};

    const codeSelect = document.getElementById("code");
    const dateInput = document.getElementById("date");
    dateInput.max = new Date().toISOString().slice(0, 10);
    dateInput.value = dateInput.max;

    indexData.forEach(index => {{
      const opt = document.createElement("option");
      opt.value = index.code;
      opt.textContent = index.name;
      codeSelect.appendChild(opt);
    }});

    function updateButtonState() {{
      const index = indexData.find(i => i.code === codeSelect.value);
      const valid = index && dateInput.value &&
        dateInput.value.replaceAll("-", "/") >= index.start.padEnd(10, "/01").slice(0, 10);
      document.querySelectorAll("button").forEach(b => b.disabled = !valid);
    }}

    async function downloadFile(kind, format) {{
      const [year, month, day] = dateInput.value.split("-");
      const fileName = `constituents-${{codeSelect.value}}.${{format}}`;
      const path = kind === "daily" ? `${{year}}/${{month}}/${{day}}` : `${{year}}/${{month}}`;
      const url = `${{SITE}}/${{path}}/${{fileName}}`;
      try {{
        const response = await fetch(url);
        if (!response.ok) throw new Error(url);
        const blobUrl = URL.createObjectURL(await response.blob());
        const link = document.createElement("a");
        link.href = blobUrl;
        link.download = fileName;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        URL.revokeObjectURL(blobUrl);
      }} catch (err) {{
        alert("No file for that index and date. Historical data for an index starts from its Start date, and daily snapshots only exist for days the update ran.");
      }}
    }}

    updateButtonState();
  </script>

  <p>Or use these URLs directly:</p>
  <ul>
    <li>Current: <code>{SITE}/constituents-$CODE.$FORMAT</code></li>
    <li>Daily: <code>{SITE}/$YYYY/$MM/$DD/constituents-$CODE.$FORMAT</code></li>
    <li>Monthly (first snapshot of the month): <code>{SITE}/$YYYY/$MM/constituents-$CODE.$FORMAT</code></li>
  </ul>

  <p>Data sources and caveats for each index are listed in the <a href="{REPO}#data-sources">README</a>.</p>

  <h2>Source code</h2>
  <ul>
    <li><a href="{REPO}">{REPO.replace('https://', '')}</a>, combining
      <a href="https://github.com/yfiua/index-constituents">yfiua/index-constituents</a> and
      <a href="https://github.com/jcoffi/index-constituents">jcoffi/index-constituents</a></li>
  </ul>

  <!-- Do not change anything below, it is updated by GitHub Actions to track the last build time -->
'''

footer = subprocess.run([sys.executable, 'gen-footer.py'], capture_output=True, text=True, check=True).stdout

with open('docs/index.html', 'w', encoding='utf-8') as f:
    f.write(page + footer)
