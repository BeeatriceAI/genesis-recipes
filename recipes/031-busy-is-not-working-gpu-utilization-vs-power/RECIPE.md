# Recipe 031: "Busy" is not "working hard": GPU utilization against power, and a note on idle-GPU alerts

> Label in this repo: MEASURED for the utilization and power figures (recomputed by `busy_vs_power.py` and `idle_runs.py` from files in this repo); REPORTED for the 2026-11-10 incident notes (no log published); one reported incident could not be found in the data (section 3).

Written 2026-12-14. Same 30-day window and cards as recipe 030.

## 1. The number everyone quotes, and what it hides
A GPU counts as "busy" in a minute when its utilization reading at that minute is above 5 percent. Over 30 days that gives GPU 0 (text) 75.5 percent and GPU 1 (image/video) 80.4 percent. Last 14 days: 61.4 and 71.1 percent. A second, independent logger (a user timer, 17 days, from 2026-11-16) agrees from 2026-11-19 on: GPU 0 60.5 percent, GPU 1 71.4 percent (`idle_runs.py`; corrected 2026-12-22, this page said 60.6 and 71.5 because the figures had been rounded twice).

But the same minutes, read against power draw (`raw/busy_vs_power_by_gpu.csv`):

| | GPU 0 | GPU 1 |
|---|---|---|
| Busy minutes drawing under 100 W | 35.7 percent | 41.3 percent |
| Busy minutes drawing under 150 W | 52.4 percent | 44.1 percent |
| Mean power in busy minutes | 142.8 W | 195.3 W |
| Mean power in idle minutes | 33.6 W | 43.2 W |
| Mean power when utilization is 90 percent or more | 208.4 W (21,251 minutes) | 291.7 W (19,293 minutes) |

So "busy" covered a very wide range: from a card doing little (tens of watts, a model keeping a request alive) to one pinned at its 300 W limit. The first days show it sharply: on 2026-11-03 GPU 1 was "busy" 31 percent of minutes and 92 percent of those minutes drew under 100 W (`raw/busy_vs_power_by_day.csv`). Utilization measures time with a kernel running, not useful work, energy or throughput. Chart: `charts/busy-fraction-vs-low-power-daily.svg`.

## 2. Long idle stretches that do exist
`idle_runs.py` lists runs of 15 or more consecutive minutes at or below 5 percent (`raw/idle_runs_ge15min.csv`): GPU 0 had 169 such runs (4,531 minutes in total, longest 111 minutes, on 2026-11-04), GPU 1 had 86 (2,037 minutes, longest 71 minutes, on 2026-11-03). GPU 0 is the text card, so quiet hours with no requests are expected; the same measure for the image/video card is where an idle card means lost work.

## 3. The idle-GPU incident note (REPORTED) and a gap we could not close
Two idle incidents on the image/video card on 2026-11-10 were written up the same day (a transcribed note, not a log):
1. About 2.5 hours idle (07:15 to 09:49 UTC): chain waiters used a process-name search that also matched their own launching shell, so they waited forever. Fix: wait on pid files or a liveness check, never a name search.
2. About 20 minutes idle (from about 16:41 UTC): a training smoke test and the render queued behind it both failed within seconds, the chain ended, and nothing was queued. The watchdog stayed silent by design (it only alerted when queued work existed). Cause: a pinned trainer looked for processor files in a folder where the downloaded base did not have them.

What changed: the watchdog now also alerts when the card idles 15 minutes with an **empty** queue and names the last non-completed receipt; before the first GPU run of a never-run pipeline, every `from_pretrained` subfolder is checked on CPU; a failed chain step must leave fallback work in the queue.

General lesson (INFERENCE from two incidents): alert on idle with queued work and on idle with an empty queue, and always include the last failing receipt.

**Gap:** the minute monitor does not show either window as idle. For 07:15 to 09:49 UTC on 2026-11-10, GPU 1 reads utilization 12 to 100 percent (mean 31.2, mean power 95.6 W, 155 of 155 samples above 5 percent); for 16:41 to 17:00 UTC the minimum is 12 percent. Possible reasons (none tested): the note's times were in another clock, the note's "GPU 1" was a different device index, or the watchdog read a different counter. We publish the mismatch instead of the story. No claim here depends on that incident being in the monitor data.

## Reproduce
```bash
cd recipes/031-busy-is-not-working-gpu-utilization-vs-power
(cd raw && sha256sum -c SHA256SUMS.txt)
python3 busy_vs_power.py   # recomputes raw/busy_vs_power_by_gpu.csv and by_day.csv (needs recipe 030's raw file)
python3 idle_runs.py       # recomputes raw/idle_runs_ge15min.csv and prints the cross-check
```
Both end with CHECK OK if the derived CSVs come out byte for byte as published and this page prints the same figures.

## What this does not show
Power is a per-minute snapshot; a card can draw little power at 100 percent utilization when the work is memory-bound text decoding, so low power while busy is not by itself a fault. It also says nothing about whether the work was useful or finished.

## Reproducibility notes
| Part | Status |
|---|---|
| Busy fractions, power split, idle runs | MEASURED, `raw/` plus recipe 030's minute file, code published |
| Second-logger cross-check | MEASURED, `raw/gpu-util-timer-*` |
| 2026-11-10 incident notes and the fixes | REPORTED, transcribed, no file |
| The watchdog | not published |
