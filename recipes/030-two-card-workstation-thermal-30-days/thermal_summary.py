#!/usr/bin/env python3
"""Recompute the MEASURED figures of recipe 030 from raw/. Stdlib only.
Usage (from this recipe folder): python3 thermal_summary.py
From the minute file it recomputes raw/window-summary.json, the GPU temperature mean, p95 and max of raw/daily-summary-30d.csv and
the warning-line minutes in raw/monitor-alert-counts-by-day.csv, and ends with CHECK OK only if they agree and RECIPE.md
prints these numbers. A change to one minute that moves no rounded figure is not seen here; the hash files show it.
Percentiles: linear interpolation between order statistics, except in the daily file, which takes the lower sample. Busy = utilization above 5 percent."""
import collections, csv, datetime as dt, gzip, json, statistics as st, sys

with open('RECIPE.md', encoding='utf-8') as f:
    page = f.read()
problems = []


def quoted(text):
    """Print a sentence built from the raw files; it must be on the page word for word."""
    print(text)
    if text not in page:
        problems.append('not in RECIPE.md: ' + text)


def pct(v, p):
    v = sorted(v); k = (len(v) - 1) * p; f = int(k); c = min(f + 1, len(v) - 1)
    return v[f] + (v[c] - v[f]) * (k - f)


def table(name):
    with open('raw/' + name, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


def col(rows, c):
    return [float(r[c]) for r in rows if r[c] not in ('', 'None')]


def window(rows):
    out = {'rows': len(rows), 'first': rows[0]['utc'], 'last': rows[-1]['utc']}
    for g in (0, 1):
        t, u, p = (col(rows, 'gpu%d_%s' % (g, c)) for c in ('temp_c', 'util_pct', 'power_w'))
        out['gpu%d_busy_frac' % g] = round(sum(x > 5 for x in u) / len(u), 4)
        out['gpu%d_temp_mean' % g] = round(st.mean(t), 1); out['gpu%d_temp_p95' % g] = pct(t, .95); out['gpu%d_temp_max' % g] = max(t)
        out['gpu%d_power_mean_w' % g] = round(st.mean(p), 1)
    c = col(rows, 'cpu_temp_c')
    out['cpu_temp_mean'] = round(st.mean(c), 1); out['cpu_temp_p95'] = pct(c, .95); out['cpu_temp_max'] = max(c)
    return out


with gzip.open('raw/monitor-minute-30d-reduced.csv.gz', 'rt', newline='') as f:
    rows = list(csv.DictReader(f))
with open('raw/window-summary.json', encoding='utf-8') as f:
    published = json.load(f)
windows = {'30d': window(rows), '14d': window([r for r in rows if r['utc'][:10] >= '2026-11-19'])}
for name, w in windows.items():
    if w != published[name]:
        problems += ['window-summary.json %s %s: %s, recomputed %s' % (name, k, published[name].get(k), v)
                     for k, v in w.items() if published[name].get(k) != v] or ['window-summary.json %s has other keys' % name]
d, late = windows['30d'], windows['14d']


def trio(w, g):
    return '%.1f / %.0f / %.0f' % tuple(w['gpu%d_temp_%s' % (g, k)] for k in ('mean', 'p95', 'max'))


first, last = (dt.datetime.fromisoformat(r['utc']) for r in (rows[0], rows[-1]))
minutes = int((last - first).total_seconds() // 60) + 1
quoted('%.1f days, %s minute samples, about %.1f percent of the minutes' % (
    minutes / 1440, format(len(rows), ','), 100 * len({r['utc'][:16] for r in rows}) / minutes))
quoted('| Temperature mean / p95 / max (C) | %s | %s |' % (trio(d, 0), trio(d, 1)))
quoted('| Mean power (W, stock 300 W limit) | %.1f | %.1f |' % (d['gpu0_power_mean_w'], d['gpu1_power_mean_w']))
quoted('| Minutes with utilization above 5 percent | %.1f percent | %.1f percent |' % (100 * d['gpu0_busy_frac'], 100 * d['gpu1_busy_frac']))
quoted('| Hardware or software thermal-slowdown flag set | %d minutes | %d minutes |' % tuple(
    sum(any(r['gpu%d_%s_slowdown' % (g, f)] not in ('Not Active', '') for f in ('hw', 'sw')) for r in rows) for g in (0, 1)))
cpu = [(float(r['cpu_temp_c']), r['utc'][:10]) for r in rows if r['cpu_temp_c'] not in ('', 'None')]
hot = [day for t, day in cpu if t >= 85]
quoted('CPU package temperature: mean %.1f C, p95 %.1f C, max %.1f C (on %s). CPU minutes at or above the 85 C warning line: %d, from %s on.' % (
    d['cpu_temp_mean'], d['cpu_temp_p95'], d['cpu_temp_max'], max(cpu)[1], len(hot), min(hot)))

days = collections.defaultdict(list)
for r in rows:
    days[r['utc'][:10]].append(r)
daily = table('daily-summary-30d.csv')
if [r['date'] for r in daily] != sorted(days):
    problems.append('daily-summary-30d.csv does not have the days of the minute file')
for r in daily:
    for g in (0, 1):
        t = col(days[r['date']], 'gpu%d_temp_c' % g)
        for k, v in (('mean', round(st.mean(t), 1)), ('p95', sorted(t)[int((len(t) - 1) * .95)]), ('max', max(t))):
            if float(r['gpu%d_temp_%s' % (g, k)]) != v:
                problems.append('daily-summary-30d.csv %s gpu%d %s: %s, recomputed %s' % (r['date'], g, k, r['gpu%d_temp_%s' % (g, k)], v))
E5 = daily[:5]
quoted('| 2026-11-03 to 2026-11-07 (daily file) | daily p95 %s on all five days; daily max %s to %s | daily p95 %s; daily max %s |' % (
    '/'.join(sorted({'%.0f' % float(r['gpu0_temp_p95']) for r in E5})), '%.0f' % min(float(r['gpu0_temp_max']) for r in E5),
    '%.0f' % max(float(r['gpu0_temp_max']) for r in E5), ', '.join('%.0f' % float(r['gpu1_temp_p95']) for r in E5),
    '/'.join(sorted({'%.0f' % float(r['gpu1_temp_max']) for r in E5}))))
quoted('| last 14 days (2026-11-19 on, `window-summary.json`) | %s | %s |' % (trio(late, 0), trio(late, 1)))

warm = {g: collections.Counter(r['utc'][:10] for r in rows if r['gpu%d_temp_c' % g] and float(r['gpu%d_temp_c' % g]) >= 88) for g in (0, 1)}
alerts = table('monitor-alert-counts-by-day.csv')
for g in (0, 1):
    line = {r['date']: int(r['minute_samples_with_alert']) for r in alerts if r['alert'] == 'GPU %d.0 temperature at or above operational warning 88 C' % g}
    if line != dict(warm[g]):
        problems.append('GPU %d warning minutes differ: alert file %s, minute file %s' % (g, line, dict(warm[g])))
quoted('GPU 0 %d, GPU 1 %d, **all between %s and %s, none since**' % (
    sum(warm[0].values()), sum(warm[1].values()), min(list(warm[0]) + list(warm[1])), max(list(warm[0]) + list(warm[1]))))
pauses = collections.Counter()
for r in table('qwen-governor-pause-events.csv'):
    pauses[r['utc'][:10]] += int(r['delta'])
quoted('paused work %d times, all %s to %s (%s per day' % (sum(pauses.values()), min(pauses), max(pauses), ', '.join(str(pauses[k]) for k in sorted(pauses))))

for p in problems:
    print('PROBLEM:', p)
print('CHECK FAILED' if problems else 'CHECK OK')
sys.exit(1 if problems else 0)
