#!/usr/bin/env python3
"""Recompute the 30-day thermal/power/busy summary from the minute file.
Usage (from this recipe folder): python3 thermal_summary.py
Reads raw/monitor-minute-30d-reduced.csv.gz, prints the window summary and checks it
against raw/window-summary.json, then recomputes raw/daily-summary-30d.csv rows for GPU temps.
Percentiles: linear interpolation between order statistics. Busy = utilization above 5 percent."""
import csv, gzip, json, statistics as st, sys
def pct(v, p):
    v = sorted(v); k = (len(v) - 1) * p; f = int(k); c = min(f + 1, len(v) - 1)
    return v[f] + (v[c] - v[f]) * (k - f)
rows = list(csv.DictReader(gzip.open('raw/monitor-minute-30d-reduced.csv.gz', 'rt', newline='')))
def col(c): return [float(r[c]) for r in rows if r[c] not in ('', 'None')]
out = {'rows': len(rows), 'first': rows[0]['utc'], 'last': rows[-1]['utc']}
for g in (0, 1):
    t, u, p = col(f'gpu{g}_temp_c'), col(f'gpu{g}_util_pct'), col(f'gpu{g}_power_w')
    out[f'gpu{g}_busy_frac'] = round(sum(x > 5 for x in u) / len(u), 4)
    out[f'gpu{g}_temp_mean'] = round(st.mean(t), 1); out[f'gpu{g}_temp_p95'] = pct(t, .95); out[f'gpu{g}_temp_max'] = max(t)
    out[f'gpu{g}_power_mean_w'] = round(st.mean(p), 1)
c = col('cpu_temp_c')
out['cpu_temp_mean'] = round(st.mean(c), 1); out['cpu_temp_p95'] = pct(c, .95); out['cpu_temp_max'] = max(c)
ref = json.load(open('raw/window-summary.json'))['30d']
bad = 0
for k, v in out.items():
    if k in ref and isinstance(v, (int, float)) and abs(ref[k] - v) > 1e-9:
        bad += 1; print('MISMATCH', k, v, ref[k])
    print(f'{k}: {v}')
slow = sum(1 for r in rows for g in (0, 1) for f in ('hw', 'sw') if r[f'gpu{g}_{f}_slowdown'] not in ('Not Active', ''))
print('slowdown flag samples (hw or sw, any GPU):', slow)
print('CHECK', 'OK: matches window-summary.json' if not bad else f'{bad} mismatches')
sys.exit(1 if bad else 0)
