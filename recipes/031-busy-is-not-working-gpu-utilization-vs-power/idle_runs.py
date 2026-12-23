#!/usr/bin/env python3
"""(1) Cross-check the busy fraction from the second logger. (2) List runs of 15 or more consecutive minute
samples at or below 5 percent utilization per GPU, so a reported idle incident can be looked for in the data.
Usage (from this recipe folder): python3 idle_runs.py [path-to-minute-gz]
Recomputes raw/idle_runs_ge15min.csv. A run is broken by any sample above 5 percent or by a gap of more than 3 minutes.
Ends with CHECK OK only if the published copies agree and RECIPE.md prints these numbers."""
import collections, csv, datetime as dt, gzip, io, os, sys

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
T = lambda s: dt.datetime.fromisoformat(s)
late = [r for r in rows if r['utc'][:10] >= '2026-11-19']
n = len(late)
quoted('Last 14 days: %.1f and %.1f percent' % tuple(100 * sum(float(r['gpu%d_util_pct' % g]) > 5 for r in late) / n for g in (0, 1)))
with gzip.open('raw/gpu-util-timer-minute-reduced.csv.gz', 'rt', newline='') as f:
    timer = list(csv.DictReader(f))
busy = collections.defaultdict(list)
for r in timer: busy[r['utc'][:10]].append([float(r['gpu%d_gpu_util_pct' % g] or 0) > 5 for g in (0, 1)])
with open('raw/gpu-util-timer-daily-busy.csv', newline='') as f:
    published = [list(r) for r in csv.reader(f)][1:]
mine = [[d, len(v)] + [round(sum(x[g] for x in v) / len(v), 4) for g in (0, 1)] for d, v in sorted(busy.items())]
if [[d, int(k), float(a), float(b)] for d, k, a, b in published] != mine:
    problems.append('raw/gpu-util-timer-daily-busy.csv is not what the second logger gives')
tl = [x for d, v in busy.items() if d >= '2026-11-19' for x in v]
quoted('agrees from 2026-11-19 on: GPU 0 %.1f percent, GPU 1 %.1f percent' % tuple(100 * sum(x[g] for x in tl) / len(tl) for g in (0, 1)))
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
derived('raw/idle_runs_ge15min.csv', ['gpu', 'first_sample_utc', 'last_sample_utc', 'samples', 'mean_util_pct'], out)
def runs(g):
    o = [x for x in out if x[0] == g]; top = max(o, key=lambda x: x[3])
    return len(o), format(sum(x[3] for x in o), ','), top[3], top[1][:10]
quoted('GPU 0 had %d such runs (%s minutes in total, longest %d minutes, on %s)' % runs(0))
quoted('GPU 1 had %d (%s minutes, longest %d minutes, on %s)' % runs(1))
gap = [r for r in rows if '2026-11-10T07:15' <= r['utc'][:16] <= '2026-11-10T09:49']
u = [float(r['gpu1_util_pct']) for r in gap]
quoted('GPU 1 reads utilization %.0f to %.0f percent (mean %.1f, mean power %.1f W, %d of %d samples above 5 percent)' % (
    min(u), max(u), sum(u) / len(u), sum(float(r['gpu1_power_w']) for r in gap) / len(gap), sum(x > 5 for x in u), len(u)))
quoted('for 16:41 to 17:00 UTC the minimum is %.0f percent' % min(float(r['gpu1_util_pct']) for r in rows if '2026-11-10T16:41' <= r['utc'][:16] <= '2026-11-10T17:00'))

for p in problems:
    print('PROBLEM:', p)
print('CHECK FAILED' if problems else 'CHECK OK')
sys.exit(1 if problems else 0)
