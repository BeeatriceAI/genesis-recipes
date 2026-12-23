#!/usr/bin/env python3
"""Re-add the daily counter deltas, compare them with the published 30-day and 14-day totals, and check the single-stream table
against the raw timings. Stdlib only. Usage (from this recipe folder): python3 counter_summary.py
The percentiles are read from the published JSON, not recomputed: the histogram buckets are not in this repository.
Ends with CHECK OK only if the files agree and RECIPE.md prints these numbers."""
import collections, csv, json, sys

with open('RECIPE.md', encoding='utf-8') as f:
    page = f.read()
problems = []


def quoted(text):
    """Print a sentence built from the raw files; it must be on the page word for word."""
    print(text)
    if text not in page:
        problems.append('not in RECIPE.md: ' + text)


def table(name):
    with open('raw/' + name, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def load(name):
    with open('raw/' + name, encoding='utf-8') as f:
        return json.load(f)


def add_up(since):
    d = collections.defaultdict(collections.Counter)
    for r in table('vllm-counter-deltas-by-day.csv'):
        if r['date'] >= since:
            for k, v in r.items():
                if k not in ('date', 'model') and v != '': d[r['model']][k] += float(v)
    return d


ref = load('tokens-and-latency-30d-14d.json')
month, late = add_up('2026-11-03'), add_up('2026-11-19')
for name, sums in (('window_30d', month), ('window_14d', late)):
    for m, p in ref[name].items():
        if not isinstance(p, dict): continue            # no counters in this window
        for k, v in p.items():
            if k in sums[m] and abs(sums[m][k] - v) > 0.5:      # the JSON rounds large values to whole numbers
                problems.append('%s %s %s: published %s, daily rows add up to %s' % (name, m, k, v, sums[m][k]))
        c = sums[m]
        for k, top, bottom, digits in (('prefix_cache_hit_rate', 'prefix_cache_hits_total', 'prefix_cache_queries_total', 4),
                                       ('ttft_mean_s', 'time_to_first_token_seconds_sum', 'time_to_first_token_seconds_count', 3)):
            if c[bottom] and p[k] != round(c[top] / c[bottom], digits):
                problems.append('%s %s %s: published %s, recomputed %s' % (name, m, k, p[k], round(c[top] / c[bottom], digits)))
main, small = month['genesis-qwen'], month['genesis-mimo']
both = (main, small)
quoted('| Prompt tokens | %s | %s |' % tuple(format(int(c['prompt_tokens_total']), ',') for c in both))
quoted('| Generated tokens | %s | %s |' % tuple(format(int(c['generation_tokens_total']), ',') for c in both))
quoted('| Prefix-cache hit rate | %.1f percent | %.1f percent |' % tuple(100 * c['prefix_cache_hits_total'] / c['prefix_cache_queries_total'] for c in both))
quoted('| Requests finished (stop or length) | %s | %s |' % tuple(format(int(c['request_success_total|stop'] + c['request_success_total|length']), ',') for c in both))
quoted('| Aborts, errors | %d, %d | %d, %d |' % tuple(c['request_success_total|' + k] for c in both for k in ('abort', 'error')))
p, q, e = ref['window_30d']['genesis-qwen'], ref['window_30d']['genesis-mimo'], ref['window_14d']['genesis-qwen']
quoted('| Time to first token, mean / p50 / p95 (s) | %.1f / %.1f / %.1f | %.2f / %.2f / %.2f |' % tuple(
    x[k] for x in (p, q) for k in ('ttft_mean_s', 'ttft_p50_s_bucket_interp', 'ttft_p95_s_bucket_interp')))
c = late['genesis-qwen']
quoted('%.2f billion prompt tokens, %.1f million generated, hit rate %.1f percent, TTFT mean %.1f s, p50 %.1f s, p95 %.1f s' % (
    c['prompt_tokens_total'] / 1e9, c['generation_tokens_total'] / 1e6, 100 * c['prefix_cache_hits_total'] / c['prefix_cache_queries_total'],
    e['ttft_mean_s'], e['ttft_p50_s_bucket_interp'], e['ttft_p95_s_bucket_interp']))
quoted('about **%d prompt tokens in per token out**' % round(main['prompt_tokens_total'] / main['generation_tokens_total'], -1))
quoted('(histogram p99 about %.0f s)' % p['ttft_p99_s_bucket_interp'])
quoted('happened on %d model-days' % len(ref['resets_detected']))

raw = {}
for name in ('bench-raw.json', 'bench-raw-part2.json', 'bench-raw-part3.json'):
    for r in load(name)['runs']:
        raw[name, r.get('utc')] = r
for r in table('benchmarks-measured.csv'):
    run = raw.get((r['run_file'], r['utc']))
    if run is None:
        problems.append('no raw run for the row of ' + r['utc']); continue
    run = dict(run.get('usage', {}), e2e_s=run.get('latency_s'), **{k: v for k, v in run.items() if v is not None}) if 'latency_s' in run else run
    for k in ('prompt_tokens', 'completion_tokens', 'ttft_s', 'decode_tokens_per_s', 'e2e_s'):
        if r[k] and float(r[k]) != run.get(k):
            problems.append('benchmarks-measured.csv %s %s: %s, raw run %s' % (r['utc'], k, r[k], run.get(k)))
    if r['ttft_s']:
        speed = (int(r['completion_tokens']) - 1) / (float(r['e2e_s']) - float(r['ttft_s']))
        if abs(speed / float(r['decode_tokens_per_s']) - 1) > 0.001:        # the times are rounded to 1 ms
            problems.append('%s: decode rate %s does not fit the times (%.2f)' % (r['utc'], r['decode_tokens_per_s'], speed))
        quoted('| %s | %s | %.3f | %.1f' % ('main' if r['model'] == 'genesis-qwen' else 'small', format(int(r['prompt_tokens']), ','),
                                            float(r['ttft_s']), float(r['decode_tokens_per_s'])))

for p in problems:
    print('PROBLEM:', p)
print('CHECK FAILED' if problems else 'CHECK OK')
sys.exit(1 if problems else 0)
