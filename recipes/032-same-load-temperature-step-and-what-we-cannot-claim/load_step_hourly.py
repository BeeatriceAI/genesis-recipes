#!/usr/bin/env python3
"""Hourly GPU 0 means around the 2026-11-07 step (UTC), from the minute file.
Usage (from this recipe folder): python3 load_step_hourly.py [path-to-minute-gz]
Writes raw/hourly_gpu0_2026-11-06_to_2026-11-09.csv: per UTC hour mean temp, mean power, mean util, and how many
samples drew 290 W or more (the like-for-like slice) with the mean temperature of just those samples."""
import csv, gzip, statistics as st, sys, collections
src = sys.argv[1] if len(sys.argv) > 1 else '../030-two-card-workstation-thermal-30-days/raw/monitor-minute-30d-reduced.csv.gz'
h = collections.defaultdict(list)
for r in csv.DictReader(gzip.open(src, 'rt', newline='')):
    d = r['utc'][:10]
    if '2026-11-06' <= d <= '2026-11-09' and r['gpu0_temp_c']:
        h[r['utc'][:13]].append((float(r['gpu0_temp_c']), float(r['gpu0_power_w']), float(r['gpu0_util_pct'])))
with open('raw/hourly_gpu0_2026-11-06_to_2026-11-09.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['hour_utc', 'samples', 'temp_mean_c', 'power_mean_w', 'util_mean_pct', 'samples_ge_290w', 'temp_mean_ge_290w_c'])
    for k in sorted(h):
        v = h[k]; fp = [t for t, p, u in v if p >= 290]
        w.writerow([k + ':00Z', len(v), round(st.mean(t for t, _, _ in v), 1), round(st.mean(p for _, p, _ in v), 1),
                    round(st.mean(u for _, _, u in v), 1), len(fp), round(st.mean(fp), 1) if fp else ''])
print('rows', len(h))
