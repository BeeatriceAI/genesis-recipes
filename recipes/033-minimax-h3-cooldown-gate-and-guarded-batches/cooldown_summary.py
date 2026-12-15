#!/usr/bin/env python3
"""Summaries of the cooldown waits and guarded batches. Usage (from this recipe folder): python3 cooldown_summary.py"""
import csv, collections, statistics as st
w = list(csv.DictReader(open('raw/h3-cooldown-events.csv')))
secs = [float(r['wait_s']) for r in w]
print('cooldown waits:', len(w), 'total s:', sum(secs), 'hours:', round(sum(secs) / 3600, 2), 'median s:', st.median(secs), 'max s:', max(secs))
per = collections.Counter(r['ts_local'][:10] for r in w); print('waits per local day:', dict(sorted(per.items())))
b = list(csv.DictReader(open('raw/h3-loop-batches.csv')))
print('batch results:', collections.Counter(r['result'] for r in b))
made = sum(int(r['clips_made']) for r in b if r['clips_made'] and r['clips_expected'])
exp = sum(int(r['clips_expected']) for r in b if r['clips_made'] and r['clips_expected'])
print('clips made / expected where both stated:', made, '/', exp, 'missing', exp - made)
r = list(csv.DictReader(open('raw/gpu1-guarded-run-receipts.csv')))
t = [x for x in r if x['trip']]
print('receipts:', len(r), 'with trip:', len(t), 'min CPU at trip:', min(float(x['cpu_max_c']) for x in t) if t else None,
      'max GPU 1 temp over all receipts:', max(float(x['gpu1_max_c']) for x in r if x['gpu1_max_c']))
