#!/usr/bin/env python3
"""(1) Cross-check the busy fraction from the second logger. (2) List runs of 15 or more consecutive minute
samples at or below 5 percent utilization per GPU, so a reported idle incident can be looked for in the data.
Usage (from this recipe folder): python3 idle_runs.py [path-to-minute-gz]
Writes raw/idle_runs_ge15min.csv. A run is broken by any sample above 5 percent or by a gap of more than 3 minutes."""
import csv, gzip, sys, datetime as dt
src = sys.argv[1] if len(sys.argv) > 1 else '../030-two-card-workstation-thermal-30-days/raw/monitor-minute-30d-reduced.csv.gz'
rows = list(csv.DictReader(gzip.open(src, 'rt', newline='')))
T = lambda s: dt.datetime.fromisoformat(s)
late = [r for r in rows if r['utc'][:10] >= '2026-11-19']
print('minute monitor, 2026-11-19 on: GPU0 busy', round(sum(float(r['gpu0_util_pct']) > 5 for r in late) / len(late), 4), 'GPU1 busy', round(sum(float(r['gpu1_util_pct']) > 5 for r in late) / len(late), 4))
tm = [r for r in csv.DictReader(open('raw/gpu-util-timer-daily-busy.csv')) if r['date'] >= '2026-11-19']
n = sum(int(r['samples']) for r in tm)
print('util timer, 2026-11-19 on: GPU0 busy', round(sum(int(r['samples']) * float(r['gpu0_busy_frac_gt5pct']) for r in tm) / n, 4), 'GPU1 busy', round(sum(int(r['samples']) * float(r['gpu1_busy_frac_gt5pct']) for r in tm) / n, 4))
out = []
for g in (0, 1):
    run = []
    def flush():
        if len(run) >= 15: out.append([g, run[0][0], run[-1][0], len(run), round(sum(u for _, u in run) / len(run), 1)])
    prev = None
    for r in rows:
        if not r[f'gpu{g}_util_pct']: continue
        t = T(r['utc']); u = float(r[f'gpu{g}_util_pct'])
        if u <= 5 and (prev is None or (t - prev).total_seconds() <= 180): run.append((r['utc'], u))
        else:
            flush(); run = [(r['utc'], u)] if u <= 5 else []
        prev = t
    flush()
with open('raw/idle_runs_ge15min.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['gpu', 'first_sample_utc', 'last_sample_utc', 'samples', 'mean_util_pct']); w.writerows(out)
for g in (0, 1):
    o = [x for x in out if x[0] == g]; print('GPU', g, 'runs of 15+ idle minutes:', len(o), 'total minutes:', sum(x[3] for x in o), 'longest:', max((x[3] for x in o), default=0))
