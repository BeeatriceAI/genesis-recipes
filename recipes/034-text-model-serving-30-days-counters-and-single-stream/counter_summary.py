#!/usr/bin/env python3
"""Re-add the daily counter deltas and compare with the published 30-day totals.
Usage (from this recipe folder): python3 counter_summary.py"""
import csv, json, collections
d = collections.defaultdict(lambda: collections.Counter())
for r in csv.DictReader(open('raw/vllm-counter-deltas-by-day.csv')):
    for k, v in r.items():
        if k not in ('date', 'model') and v != '': d[r['model']][k] += float(v)
ref = json.load(open('raw/tokens-and-latency-30d-14d.json'))['window_30d']
for m, c in d.items():
    q = c['prefix_cache_queries_total']
    print(m, 'prompt', int(c['prompt_tokens_total']), 'generated', int(c['generation_tokens_total']),
          'hit rate', round(c['prefix_cache_hits_total'] / q, 4) if q else None,
          'finished', int(c['request_success_total|stop'] + c['request_success_total|length']))
    r = ref.get('genesis-' + m.split('-')[-1]) or ref.get(m)
    if r: print('   published:', r['prompt_tokens_total'], r['generation_tokens_total'], r.get('prefix_cache_hit_rate'))
