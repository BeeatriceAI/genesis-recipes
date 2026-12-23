#!/usr/bin/env python3
"""For each GPU: how much of the 'busy' time (utilization above 5 percent) drew little power?
Usage (from this recipe folder): python3 busy_vs_power.py [path-to-minute-gz]
Default input: ../030-two-card-workstation-thermal-30-days/raw/monitor-minute-30d-reduced.csv.gz
Recomputes raw/busy_vs_power_by_gpu.csv (30-day totals) and raw/busy_vs_power_by_day.csv, and ends with CHECK OK only if
the published copies were the same and RECIPE.md prints these numbers."""
import collections, csv, gzip, io, os, statistics as st, sys

with open('RECIPE.md', encoding='utf-8') as f:
    page = f.read()
problems = []


def quoted(text):
    """Print a sentence built from the raw files; it must be on the page word for word."""
    print(text)
    if text not in page:
        problems.append('not in RECIPE.md: ' + text)


def derived(path, head, rows):
    """Write a derived table. A published copy that differs from the recomputed one is a problem."""
    out = io.StringIO(newline='')
    w = csv.writer(out); w.writerow(head); w.writerows(rows)
    new = out.getvalue().encode('utf-8')
    old = open(path, 'rb').read() if os.path.exists(path) else b''
    if old != new:
        problems.append(path + ' was not what the raw files give; it has been rewritten')
        with open(path, 'wb') as f:
            f.write(new)


src = sys.argv[1] if len(sys.argv) > 1 else '../030-two-card-workstation-thermal-30-days/raw/monitor-minute-30d-reduced.csv.gz'
rows = list(csv.DictReader(gzip.open(src, 'rt', newline='')))
tot = []; day = collections.defaultdict(lambda: collections.defaultdict(list))
for g in (0, 1):
    pts = [(r['utc'][:10], float(r[f'gpu{g}_util_pct']), float(r[f'gpu{g}_power_w'])) for r in rows if r[f'gpu{g}_util_pct'] and r[f'gpu{g}_power_w']]
    busy = [x for x in pts if x[1] > 5]; idle = [x for x in pts if x[1] <= 5]; hi = [x for x in busy if x[1] >= 90]
    tot.append({'gpu': g, 'samples': len(pts), 'busy_samples': len(busy), 'busy_frac': round(len(busy) / len(pts), 4),
      'busy_below_100w_frac': round(sum(p < 100 for _, _, p in busy) / len(busy), 4),
      'busy_below_150w_frac': round(sum(p < 150 for _, _, p in busy) / len(busy), 4),
      'mean_power_when_busy_w': round(st.mean(p for _, _, p in busy), 1),
      'mean_power_when_idle_w': round(st.mean(p for _, _, p in idle), 1),
      'util_ge90_samples': len(hi), 'mean_power_when_util_ge90_w': round(st.mean(p for _, _, p in hi), 1)})
    for d, u, p in pts: day[(g, d)]['u'].append(u); day[(g, d)]['p'].append(p)
derived('raw/busy_vs_power_by_gpu.csv', list(tot[0]), [list(t.values()) for t in tot])
by_day = []
for (g, d), v in sorted(day.items(), key=lambda kv: (kv[0][1], kv[0][0])):
    b = [(u, p) for u, p in zip(v['u'], v['p']) if u > 5]
    by_day.append([d, g, len(v['u']), round(len(b) / len(v['u']), 4), round(st.mean(v['u']), 1), round(st.mean(v['p']), 1),
                   round(sum(p < 100 for _, p in b) / len(b), 4) if b else ''])
derived('raw/busy_vs_power_by_day.csv', ['date', 'gpu', 'samples', 'busy_frac', 'mean_util_pct', 'mean_power_w', 'busy_below_100w_frac'], by_day)
a, b = tot
quoted('GPU 0 (text) %.1f percent and GPU 1 (image/video) %.1f percent' % (100 * a['busy_frac'], 100 * b['busy_frac']))
for name, key in (('Busy minutes drawing under 100 W', 'busy_below_100w_frac'), ('Busy minutes drawing under 150 W', 'busy_below_150w_frac')):
    quoted('| %s | %.1f percent | %.1f percent |' % (name, 100 * a[key], 100 * b[key]))
for name, key in (('Mean power in busy minutes', 'mean_power_when_busy_w'), ('Mean power in idle minutes', 'mean_power_when_idle_w')):
    quoted('| %s | %.1f W | %.1f W |' % (name, a[key], b[key]))
quoted('| Mean power when utilization is 90 percent or more | %.1f W (%s minutes) | %.1f W (%s minutes) |' % tuple(
    x for t in tot for x in (t['mean_power_when_util_ge90_w'], format(t['util_ge90_samples'], ','))))
first = next(r for r in by_day if r[0] == '2026-11-03' and r[1] == 1)
quoted('on 2026-11-03 GPU 1 was "busy" %.0f percent of minutes and %.0f percent of those minutes drew under 100 W' % (100 * first[3], 100 * first[6]))

for p in problems:
    print('PROBLEM:', p)
print('CHECK FAILED' if problems else 'CHECK OK')
sys.exit(1 if problems else 0)
