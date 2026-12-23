#!/usr/bin/env python3
"""Per-model generation seconds and counts from the job ledgers. Stdlib only. Usage (from this recipe folder): python3 job_timings.py
Recomputes raw/model_seconds_all_time.csv, checks raw/images-by-day-state.csv against the job rows, and ends with CHECK OK only if
they agree and RECIPE.md prints these numbers. Percentiles: linear interpolation. Image rows: succeeded jobs with generation_s only.
A change to one job that moves no rounded figure is not seen here; the hash files show it."""
import collections, csv, io, os, statistics as st, sys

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


def pct(v, p):
    v = sorted(v); k = (len(v) - 1) * p; f = int(k); c = min(f + 1, len(v) - 1); return v[f] + (v[c] - v[f]) * (k - f)


def table(name):
    with open('raw/' + name, encoding='utf-8', newline='') as f:
        return list(csv.DictReader(f))


by = collections.defaultdict(list); states = collections.defaultdict(collections.Counter)
jobs = table('images-jobs.csv')
for r in jobs:
    states[r['model']][r['state']] += 1
    if r['state'] == 'succeeded' and r['generation_s']: by[r['model']].append(float(r['generation_s']))
rows = []
for m in sorted(states):
    v = by[m]; s = states[m]
    rows.append([m, sum(s.values()), s['succeeded'], s['cancelled'], s['refused'], s['interrupted'], round(st.median(v), 2) if v else '', round(pct(v, .95), 2) if v else ''])
    quoted('| %s | %s | %s | %d | %d | %d | %.2f | %.2f |' % (m, format(rows[-1][1], ','), format(rows[-1][2], ','), *rows[-1][3:]))
clips = table('h3-clip-receipts.csv')
h = [float(r['gen_s']) for r in clips if r['gen_s']]
rows.append(['h3-video-clips', '', len(h), '', '', '', round(st.median(h), 2), round(pct(h, .95), 2)])
derived('raw/model_seconds_all_time.csv', ['model', 'jobs', 'succeeded', 'cancelled', 'refused', 'interrupted', 'median_gen_s', 'p95_gen_s'], rows)

total = sum(states.values(), collections.Counter())
day = lambda rs, f: f(r['created_utc'][:10] for r in rs)
quoted('(%s jobs, %s to %s)' % (format(len(jobs), ','), day(jobs, min), day(jobs, max)))
quoted('Totals: %s jobs; %s succeeded, %d cancelled, %d refused' % (format(len(jobs), ','), format(total['succeeded'], ','), total['cancelled'], total['refused']))
quoted('%d interrupted by service restarts, %d still running at export' % (total['interrupted'], total['running']))
if {(r['date'], r['state']): int(r['jobs']) for r in table('images-by-day-state.csv')} != dict(collections.Counter((r['created_utc'][:10], r['state']) for r in jobs)):
    problems.append('raw/images-by-day-state.csv is not what the job rows give')
quoted('(%s receipts, %s with a generation time,' % (format(len(clips), ','), format(len(h), ',')))
quoted('%s clips with a generation time: median %.1f s, p95 %.1f s' % (format(len(h), ','), st.median(h), pct(h, .95)))
kind = lambda name: st.median(float(r['gen_s']) for r in clips if r['gen_s'] and r['recipe'] == name)
quoted('(filler clips about %.0f s median, locked-master image-to-video about %.0f s)' % (kind('RECIPE-09-creative-artist-clips'), kind('RECIPE-05-locked-master-i2v-bf16')))
media = table('media-api-jobs.csv')
n = collections.Counter((r['kind'], r['state']) for r in media); k = collections.Counter(r['kind'] for r in media)
quoted('(%d jobs, %s to %s)' % (len(media), day(media, min), day(media, max)))
if n['upscale', 'succeeded'] != k['upscale']: problems.append('an upscale job did not succeed')
quoted('%d Real-ESRGAN x4 upscales (all succeeded), %d video jobs (%d succeeded, %d cancelled), %d speech recognition and %d speech synthesis job' % (
    k['upscale'], k['video'], n['video', 'succeeded'], n['video', 'cancelled'], k['asr'], k['tts']))

for p in problems:
    print('PROBLEM:', p)
print('CHECK FAILED' if problems else 'CHECK OK')
sys.exit(1 if problems else 0)
