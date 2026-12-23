# Recipe 030: Two 300 W workstation GPUs, 30 days of minute telemetry: temperature, power, throttling

> Label in this repo: MEASURED. The numbers in the tables and lists below are recomputed from `raw/` by `thermal_summary.py` (the pause counts from their own file, the rest from the minute file); the lines marked REPORTED are not. Not a benchmark and not a cooling guide: one lab, one box, one month.

Written 2026-12-14. Window: 2026-11-03T00:00Z to 2026-12-03T20:01Z (30.8 days, 44,348 minute samples, about 99.7 percent of the minutes; one reboot on 2026-11-25).

## What was measured
The lab runs two 300 W workstation GPUs in one tower (a 64-logical-CPU host with about 251 GiB of RAM). GPU 0 serves the text models; GPU 1 serves the image and video lab. A small monitor wrote one record a minute: per GPU temperature, utilization, power, temperature margin, fan percent, and the hardware and software thermal-slowdown flags; plus CPU package temperature. Nothing was changed to take these readings.

## Headline (30 days; each value recomputed by `thermal_summary.py`)
| Quantity | GPU 0 (text) | GPU 1 (image/video) |
|---|---|---|
| Temperature mean / p95 / max (C) | 60.6 / 87 / 90 | 67.2 / 84 / 89 |
| Mean power (W, stock 300 W limit) | 116.0 | 165.5 |
| Minutes with utilization above 5 percent | 75.5 percent | 80.4 percent |
| Hardware or software thermal-slowdown flag set | 0 minutes | 0 minutes |

CPU package temperature: mean 71.1 C, p95 81.9 C, max 93.1 C (on 2026-11-30). CPU minutes at or above the 85 C warning line: 97, from 2026-11-07 on.

## The early days and the later days are different
| Window | GPU 0 temp mean / p95 / max | GPU 1 temp mean / p95 / max |
|---|---|---|
| 2026-11-03 to 2026-11-07 (daily file) | daily p95 88 on all five days; daily max 89 to 90 | daily p95 62, 87, 88, 88, 88; daily max 89 |
| last 14 days (2026-11-19 on, `window-summary.json`) | 53.6 / 73 / 81 | 65.9 / 80 / 83 |

- Minutes at or above the 88 C warning line (`monitor-alert-counts-by-day.csv`): GPU 0 976, GPU 1 602, **all between 2026-11-03 and 2026-11-07, none since**.
- The software governor on the main text server paused work 393 times, all 2026-11-03 to 2026-11-07 (71, 124, 186, 8, 4 per day; sum of the `delta` column in `raw/qwen-governor-pause-events.csv`), none since.
- Why the temperatures dropped is **not established**. See recipe 032: the step coincides with a dated change in how the cards were loaded, and no hardware or cooling change is recorded.

## Lines in force (REPORTED: policy values read from the lab's config, file not published)
Admission at 85 C, warning at 88 C (margin 3 C), governor pause at 90 C and resume at 86 C, stop at 91 C. Hardware: 92 C maximum operating, slowdown at margin -2. Fan control was not available to the software user (REPORTED from a probe receipt that is not published), so the fan percentages in the series are the driver's automatic curve.

## What this does not show
- One reading a minute is a snapshot, not an integral; short spikes between samples are missed.
- "Busy" means utilization above 5 percent at the sample. It does not say how hard the card worked (recipe 031).
- No fan RPM series exists (percent only). 2026-12-03 is a partial day.
- Two cards in one tower heat each other; this is not a result for a single card or a different case.
- `mem_used` columns were removed from the published minute file (see `raw/README.md`); the other columns are unchanged.

## Reproduce
```bash
cd recipes/030-two-card-workstation-thermal-30-days
(cd raw && sha256sum -c SHA256SUMS.txt)
python3 thermal_summary.py      # prints the figures above and ends with: CHECK OK
```
Chart: `charts/gpu-temperature-daily-30d.svg`, `charts/warning-minutes-by-day.svg` (made by `charts/make_charts.py`).

## Reproducibility notes
| Part | Status |
|---|---|
| Minute series, daily summary, alert counts, governor events | MEASURED, published in `raw/` with hashes |
| Summary method | code published (`thermal_summary.py`, stdlib only) |
| Policy lines, fan-control probe | REPORTED, no file |
| The monitor itself | not published |
