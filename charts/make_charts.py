#!/usr/bin/env python3
"""Regenerate every chart in this folder from the raw files in recipes/*/raw/.
Usage (from the repository root): python3 charts/make_charts.py     (needs matplotlib; SVG output)
With the matplotlib version in charts/requirements.txt, a second run writes the same bytes.
Each chart names its source file in the footer. Nothing here is estimated: every plotted value is a row in a raw file."""
import csv, gzip, collections, os
import matplotlib
matplotlib.use('Agg')
matplotlib.rcParams.update({'svg.fonttype': 'none', 'svg.hashsalt': 'genesis-recipes', 'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False})
import matplotlib.pyplot as plt
R = 'recipes/'
P30 = R + '030-two-card-workstation-thermal-30-days/raw/'
P31 = R + '031-busy-is-not-working-gpu-utilization-vs-power/raw/'
P32 = R + '032-same-load-temperature-step-and-what-we-cannot-claim/raw/'
P33 = R + '033-minimax-h3-cooldown-gate-and-guarded-batches/raw/'
P34 = R + '034-text-model-serving-30-days-counters-and-single-stream/raw/'
P35 = R + '035-image-and-video-job-ledgers-30-days/raw/'
C0, C1, GREY = '#1f5fa8', '#d95f02', '#666666'
os.makedirs('charts', exist_ok=True)
def rd(p): return list(csv.DictReader(open(p, newline='')))
def save(fig, name, src, note=''):
    fig.text(0.01, 0.005, 'Source: ' + src + '. MEASURED. ' + note, fontsize=7, color=GREY, ha='left', va='bottom')
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    with open('charts/' + name + '.svg', 'w', encoding='utf-8', newline='\n') as out:  # same bytes on every system
        fig.savefig(out, format='svg', metadata={'Date': None})
    plt.close(fig)
days = rd(P30 + 'daily-summary-30d.csv'); d = [r['date'][5:] for r in days]; x = range(len(d))
def ticks(ax):
    ax.set_xticks(list(x)[::3]); ax.set_xticklabels(d[::3], rotation=45, ha='right')
# 1 temperatures
fig, ax = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
for g, a, c in ((0, ax[0], C0), (1, ax[1], C1)):
    a.plot(x, [float(r[f'gpu{g}_temp_mean']) for r in days], color=c, label='daily mean')
    a.plot(x, [float(r[f'gpu{g}_temp_p95']) for r in days], color=c, ls='--', label='daily p95')
    a.plot(x, [float(r[f'gpu{g}_temp_max']) for r in days], color=c, ls=':', label='daily max')
    a.axhline(90, color=GREY, lw=.8); a.text(0, 90.4, 'software pause line 90 C', fontsize=7, color=GREY)
    a.set_title(f'GPU {g} temperature by UTC day (C)'); ticks(a); a.legend(frameon=False, fontsize=8, loc='lower left')
save(fig, 'gpu-temperature-daily-30d', 'recipes/030 raw/daily-summary-30d.csv', 'One reading per minute. 2026-12-03 is a partial day.')
# 2 busy fraction and busy-but-low-power
bd = rd(P31 + 'busy_vs_power_by_day.csv')
fig, ax = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
for g, a, c in ((0, ax[0], C0), (1, ax[1], C1)):
    rows = [r for r in bd if r['gpu'] == str(g)]
    a.plot(range(len(rows)), [float(r['busy_frac']) * 100 for r in rows], color=c, label='minutes with utilization above 5 percent')
    a.plot(range(len(rows)), [float(r['busy_below_100w_frac']) * 100 if r['busy_below_100w_frac'] else float('nan') for r in rows], color=c, ls='--', label='of those, share drawing under 100 W')
    a.set_title(f'GPU {g}: busy is not the same as working hard (percent)'); a.set_xticks(range(0, len(rows), 3)); a.set_xticklabels([r['date'][5:] for r in rows][::3], rotation=45, ha='right'); a.legend(frameon=False, fontsize=8, loc='lower left')
save(fig, 'busy-fraction-vs-low-power-daily', 'recipes/031 raw/busy_vs_power_by_day.csv', 'Script: recipes/031/busy_vs_power.py.')
# 3 same-load slice
fp = rd(R + '032-same-load-temperature-step-and-what-we-cannot-claim/raw/fullpower-temp-fan-by-day.csv')
fig, ax = plt.subplots(figsize=(8.5, 4))
for g, c in ((0, C0), (1, C1)):
    ax.plot(range(len(fp)), [float(r[f'gpu{g}_temp_at_full_power_mean']) if r[f'gpu{g}_temp_at_full_power_mean'] else float('nan') for r in fp], color=c, marker='o', ms=3, label=f'GPU {g}')
i = [r['date'] for r in fp].index('2026-11-08'); ax.axvline(i - .5, color=GREY, lw=.8); ax.text(i - .3, 70.5, 'load policy change dated 2026-11-07;\ncause of the step NOT recorded', fontsize=7, color=GREY)
ax.set_title('Mean temperature of the minutes drawing 290 W or more (C)'); ax.set_xticks(range(0, len(fp), 3)); ax.set_xticklabels([r['date'][5:] for r in fp][::3], rotation=45, ha='right'); ax.legend(frameon=False)
save(fig, 'same-load-temperature-by-day', 'recipes/032 raw/fullpower-temp-fan-by-day.csv', 'Days with few such minutes are noisy (see the n columns).')
# 4 alerts
al = rd(P30 + 'monitor-alert-counts-by-day.csv'); byd = collections.defaultdict(lambda: collections.Counter())
for r in al: byd[r['date']][r['alert']] += int(r['minute_samples_with_alert'])
dd = sorted(byd); fig, ax = plt.subplots(figsize=(10, 4))
a0 = [byd[k]['GPU 0.0 temperature at or above operational warning 88 C'] for k in dd]; a1 = [byd[k]['GPU 1.0 temperature at or above operational warning 88 C'] for k in dd]
ax.bar(range(len(dd)), a0, color=C0, label='GPU 0, minutes at or above 88 C'); ax.bar(range(len(dd)), a1, bottom=a0, color=C1, label='GPU 1, minutes at or above 88 C')
ax.set_xticks(range(0, len(dd), 3)); ax.set_xticklabels([k[5:] for k in dd][::3], rotation=45, ha='right'); ax.set_title('Minutes per UTC day at or above the 88 C warning line'); ax.legend(frameon=False)
save(fig, 'warning-minutes-by-day', 'recipes/030 raw/monitor-alert-counts-by-day.csv')
# 5 H3 cooldown
cw = rd(P33 + 'h3-cooldown-events.csv'); sec = collections.Counter()
for r in cw: sec[r['ts_local'][:10]] += float(r['wait_s'])
bt = rd(P33 + 'h3-loop-batches.csv'); res = collections.defaultdict(collections.Counter)
for r in bt: res[r['ts_local'][:10]][r['result']] += 1
dk = sorted(set(sec) | set(res)); fig, ax = plt.subplots(1, 2, figsize=(11, 4))
ax[0].bar(range(len(dk)), [sec[k] / 3600 for k in dk], color=C1); ax[0].set_title('Cooldown wait before batches (hours per local day)')
ax[1].bar(range(len(dk)), [res[k]['DONE'] for k in dk], color=C0, label='DONE'); ax[1].bar(range(len(dk)), [res[k]['FAIL-PARTIAL'] for k in dk], bottom=[res[k]['DONE'] for k in dk], color='#b2182b', label='FAIL-PARTIAL'); ax[1].set_title('Batch results per local day'); ax[1].legend(frameon=False)
for a in ax: a.set_xticks(range(len(dk))); a.set_xticklabels([k[5:] for k in dk], rotation=45, ha='right')
save(fig, 'h3-cooldown-and-batch-results', 'recipes/033 raw/h3-cooldown-events.csv and h3-loop-batches.csv', 'Server local time. Cooldown logging starts 2026-11-30.')
# 6 images per day
im = rd(P35 + 'images-by-day-state.csv'); byd = collections.defaultdict(collections.Counter)
for r in im: byd[r['date']][r['state']] += int(r['jobs'])
dk = sorted(byd); fig, ax = plt.subplots(figsize=(10, 4)); bot = [0] * len(dk)
for st_, c in (('succeeded', C0), ('cancelled', '#999999'), ('refused', C1), ('interrupted', '#b2182b'), ('running', '#7a7a7a')):
    v = [byd[k][st_] for k in dk]; ax.bar(range(len(dk)), v, bottom=bot, color=c, label=st_); bot = [a + b for a, b in zip(bot, v)]
ax.set_xticks(range(0, len(dk), 4)); ax.set_xticklabels([k[5:] for k in dk][::4], rotation=45, ha='right'); ax.set_title('Image jobs per day by final state (all models)'); ax.legend(frameon=False, ncol=5, fontsize=8)
save(fig, 'image-jobs-per-day-by-state', 'recipes/035 raw/images-by-day-state.csv', 'Dates are the job created date, UTC.')
# 7 tokens per day
vd = [r for r in rd(P34 + 'vllm-counter-deltas-by-day.csv') if r['model'] == 'genesis-qwen']
fig, ax = plt.subplots(figsize=(10, 4)); ax2 = ax.twinx()
ax.bar(range(len(vd)), [float(r['prompt_tokens_total']) / 1e6 for r in vd], color=C0, alpha=.8)
ax2.plot(range(len(vd)), [float(r['prefix_cache_hits_total']) / float(r['prefix_cache_queries_total']) * 100 if float(r['prefix_cache_queries_total']) else float('nan') for r in vd], color=C1)
ax.set_ylabel('prompt tokens per day (millions)'); ax2.set_ylabel('prefix-cache hit rate (percent)', color=C1); ax.set_title('Main text model: prompt tokens per day and prefix-cache hit rate')
ax.set_xticks(range(0, len(vd), 3)); ax.set_xticklabels([r['date'][5:] for r in vd][::3], rotation=45, ha='right')
save(fig, 'text-model-prompt-tokens-per-day', 'recipes/034 raw/vllm-counter-deltas-by-day.csv', 'Counter deltas summed per UTC day; restarts handled as documented in the recipe.')
print(sorted(os.listdir('charts')))
