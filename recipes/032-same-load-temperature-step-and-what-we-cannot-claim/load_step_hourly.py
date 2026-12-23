#!/usr/bin/env python3
"""Hourly GPU 0 means around the 2026-11-07 step (UTC), and the daily 290 W slice, from recipe 030's minute file.
Usage (from this recipe folder): python3 load_step_hourly.py [path-to-minute-gz]
Recomputes raw/hourly_gpu0_2026-11-06_to_2026-11-09.csv (per UTC hour mean temp, mean power, mean util, and how many samples
drew 290 W or more, the like-for-like slice, with the mean temperature of just those samples) and raw/fullpower-temp-fan-by-day.csv.
Ends with CHECK OK only if the published copies were the same and RECIPE.md prints these numbers."""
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
h = collections.defaultdict(list); full = collections.defaultdict(list); dates = set()
with gzip.open(src, 'rt', newline='') as f:
    for r in csv.DictReader(f):
        d = r['utc'][:10]; dates.add(d)
        if '2026-11-06' <= d <= '2026-11-09' and r['gpu0_temp_c']:
            h[r['utc'][:13]].append((float(r['gpu0_temp_c']), float(r['gpu0_power_w']), float(r['gpu0_util_pct'])))
        for g in (0, 1):
            if r['gpu%d_power_w' % g] and float(r['gpu%d_power_w' % g]) >= 290:
                full[d, g].append((float(r['gpu%d_fan_pct' % g]), float(r['gpu%d_temp_c' % g])))
hours = {}
for k in sorted(h):
    v = h[k]; fp = [t for t, p, u in v if p >= 290]
    hours[k] = [k + ':00Z', len(v), round(st.mean(t for t, _, _ in v), 1), round(st.mean(p for _, p, _ in v), 1),
                round(st.mean(u for _, _, u in v), 1), len(fp), round(st.mean(fp), 1) if fp else '']
derived('raw/hourly_gpu0_2026-11-06_to_2026-11-09.csv', ['hour_utc', 'samples', 'temp_mean_c', 'power_mean_w', 'util_mean_pct', 'samples_ge_290w', 'temp_mean_ge_290w_c'], hours.values())
head = ['date'] + ['gpu%d_%s_at_full_power_%s' % (g, c, k) for g in (0, 1) for c in ('fan', 'temp') for k in ('mean', 'n')]
days = {d: [d] + [x for g in (0, 1) for c in (0, 1) for x in (round(st.mean(v[c] for v in full[d, g]), 1), len(full[d, g]))] for d in sorted(dates)}
derived('raw/fullpower-temp-fan-by-day.csv', head, days.values())


def span(first, last, column):
    v = [row[head.index(column)] for d, row in days.items() if first <= d <= last]
    return '%.1f to %.1f' % (min(v), max(v))


T0, F0, T1, F1 = ('gpu%d_%s_at_full_power_mean' % (g, c) for g in (0, 1) for c in ('temp', 'fan'))
A, B, C = ('2026-11-03', '2026-11-07'), ('2026-11-08', '2026-11-18'), ('2026-11-09', '2026-11-15')
quoted('| 2026-11-03 to 2026-11-07 (daily means) | %s | %s |' % (span(*A, T0), span(*A, F0)))
quoted('| 2026-11-08 to 2026-11-18 | %s | %s |' % (span(*B, T0), span(*B, F0)))
a, b = hours['2026-11-07T18'], hours['2026-11-07T19']
quoted('at 18:00Z on 2026-11-07 the 290 W minutes averaged %.1f C; at 19:00Z, %.1f C' % (a[6], b[6]))
quoted("mean power fell from %.1f W to %.1f W and the mean temperature of all minutes from %.1f C to %.1f C" % (a[3], b[3], a[2], b[2]))
quoted('%s C on 2026-11-03 to 2026-11-07 and %s C on 2026-11-09 to 2026-11-15, with its fan at that load rising from %s percent to %s percent' % (
    span(*A, T1), span(*C, T1), span(*A, F1), span(*C, F1)))
quoted('(%s percent before, %s percent after)' % (span(*A, F0), span(*B, F0)))

for p in problems:
    print('PROBLEM:', p)
print('CHECK FAILED' if problems else 'CHECK OK')
sys.exit(1 if problems else 0)
