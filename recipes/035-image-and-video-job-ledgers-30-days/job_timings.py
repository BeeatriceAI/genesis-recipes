#!/usr/bin/env python3
"""Per-model generation seconds from the job ledgers. Usage (from this recipe folder): python3 job_timings.py
Writes raw/model_seconds_all_time.csv. Percentiles: linear interpolation. Image rows: succeeded jobs with generation_s only."""
import csv, collections, statistics as st
def pct(v, p):
    v = sorted(v); k = (len(v) - 1) * p; f = int(k); c = min(f + 1, len(v) - 1); return v[f] + (v[c] - v[f]) * (k - f)
by = collections.defaultdict(list); states = collections.defaultdict(collections.Counter)
for r in csv.DictReader(open('raw/images-jobs.csv')):
    states[r['model']][r['state']] += 1
    if r['state'] == 'succeeded' and r['generation_s']: by[r['model']].append(float(r['generation_s']))
rows = []
for m in sorted(states):
    v = by[m]; s = states[m]
    rows.append([m, sum(s.values()), s['succeeded'], s['cancelled'], s['refused'], s['interrupted'], round(st.median(v), 2) if v else '', round(pct(v, .95), 2) if v else ''])
h = [float(r['gen_s']) for r in csv.DictReader(open('raw/h3-clip-receipts.csv')) if r['gen_s']]
rows.append(['h3-video-clips', '', len(h), '', '', '', round(st.median(h), 2), round(pct(h, .95), 2)])
with open('raw/model_seconds_all_time.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['model', 'jobs', 'succeeded', 'cancelled', 'refused', 'interrupted', 'median_gen_s', 'p95_gen_s']); w.writerows(rows)
for r in rows: print(r)
