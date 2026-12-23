#!/usr/bin/env python3
"""Recompute the MEASURED figures of recipe 033 from raw/. Stdlib only. Usage (from this recipe folder): python3 cooldown_summary.py
Ends with CHECK OK only if RECIPE.md prints these numbers."""
import ast, collections, csv, statistics as st, sys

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


w = table('h3-cooldown-events.csv')
secs = [float(r['wait_s']) for r in w]
quoted('From %s to %s (server local time)' % (w[0]['ts_local'][:16], w[-1]['ts_local'][:16]))
quoted('**%d cooldown waits totalling %s s (%.1f hours)**; median wait %.0f s, longest %s s' % (
    len(w), format(int(sum(secs)), ','), sum(secs) / 3600, st.median(secs), format(int(max(secs)), ',')))
per = collections.Counter(r['ts_local'][:10] for r in w); p = [str(per[k]) for k in sorted(per)]
quoted('Waits per local day: %s and %s (%s to %s;' % (', '.join(p[:-1]), p[-1], min(per), max(per)))

b = table('h3-loop-batches.csv')
results = collections.Counter(r['result'] for r in b)
quoted('Between %s and %s the loop ran %d batches' % (b[0]['ts_local'][:10], b[-1]['ts_local'][:10], len(b)))
quoted('**%d ended DONE and %d ended FAIL-PARTIAL**' % (results['DONE'], results['FAIL-PARTIAL']))
both = [r for r in b if r['clips_made'] and r['clips_expected']]
made, exp = sum(int(r['clips_made']) for r in both), sum(int(r['clips_expected']) for r in both)
quoted('%s of %s expected clips were made (%d missing)' % (format(made, ','), format(exp, ','), exp - made))
partial = [r['ts_local'] for r in b if r['result'] == 'FAIL-PARTIAL']
c = collections.Counter(t[:10] for t in partial); c = ['%s (%d)' % x for x in sorted(c.items())]
quoted('The FAIL-PARTIAL batches fall on %s and %s' % (', '.join(c[:-1]), c[-1]))
gate = w[0]['ts_local']
quoted('%d batches logged before the first cooldown wait (%s) ended partial, and %d logged after it' % (
    sum(t < gate for t in partial), gate, sum(t >= gate for t in partial)))

r = table('gpu1-guarded-run-receipts.csv')
t = [x for x in r if x['trip']]
at = [ast.literal_eval(x['trip']) for x in t]
quoted('%d rows): %d carry a trip, all on %s, all with the host CPU at %.1f C or more at the trip (maximum %.1f C)' % (
    len(r), len(t), ' and '.join(sorted({x['mtime_utc'][:10] for x in t})), min(x['cpu'] for x in at), max(x['cpu'] for x in at)))
quoted('the hottest GPU reading in any receipt is %.0f C, and the highest GPU temperature recorded at a trip is %.0f C' % (
    max(float(x['gpu1_max_c']) for x in r if x['gpu1_max_c']), max(x['gpu1'] for x in at)))
failed = [x for x in r if x['receipt_file_kind'] == 'failed']
quoted('%d receipts are named `failed`' % len(failed))
c = collections.Counter(x['mtime_utc'][:10] for x in failed); c = ['%s (%d)' % x for x in sorted(c.items())]
quoted('the failed receipts are dated %s and %s' % (', '.join(c[:-1]), c[-1]))
quoted('%d of the %d failed receipts carry none' % (sum(not x['trip'] for x in failed), len(failed)))

for p in problems:
    print('PROBLEM:', p)
print('CHECK FAILED' if problems else 'CHECK OK')
sys.exit(1 if problems else 0)
