#!/usr/bin/env python3
"""For each GPU: how much of the 'busy' time (utilization above 5 percent) drew little power?
Usage (from this recipe folder): python3 busy_vs_power.py [path-to-minute-gz]
Default input: ../030-two-card-workstation-thermal-30-days/raw/monitor-minute-30d-reduced.csv.gz
Writes raw/busy_vs_power_by_gpu.csv (30-day totals) and raw/busy_vs_power_by_day.csv."""
import csv, gzip, statistics as st, sys, collections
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
with open('raw/busy_vs_power_by_gpu.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(tot[0])); w.writeheader(); w.writerows(tot)
with open('raw/busy_vs_power_by_day.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['date', 'gpu', 'samples', 'busy_frac', 'mean_util_pct', 'mean_power_w', 'busy_below_100w_frac'])
    for (g, d), v in sorted(day.items(), key=lambda kv: (kv[0][1], kv[0][0])):
        b = [(u, p) for u, p in zip(v['u'], v['p']) if u > 5]
        w.writerow([d, g, len(v['u']), round(len(b) / len(v['u']), 4), round(st.mean(v['u']), 1), round(st.mean(v['p']), 1),
                    round(sum(p < 100 for _, p in b) / len(b), 4) if b else ''])
for t in tot: print(t)
