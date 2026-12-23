# raw files for recipe 030

Source: the lab's minute monitor, 2026-11-03 to 2026-12-03 (UTC). Exported read-only; nothing on the machine was changed.

| File | What it is |
|---|---|
| `monitor-minute-30d-reduced.csv.gz` | 44,348 minute samples. Columns: utc, cpu_temp_c, load1, uptime_s, mem_avail_gib, then per GPU: temp_c, util_pct, power_w, tlimit_c (margin), fan_pct, hw_slowdown, sw_slowdown. REDUCED: the two `mem_used_mib` columns of the export were dropped; no row and no other value was touched. Gzip, header time zeroed. |
| `daily-summary-30d.csv` | per UTC day: temperature min/mean/p95/max, busy fraction (utilization above 5 percent), mean utilization, mean and max power, slowdown sample counts, CPU temperature. Built by the lab from the full minute file; `thermal_summary.py` re-derives the window figures and the GPU temperature mean, p95 and max from the reduced file. |
| `window-summary.json` | 30-day and 14-day totals. |
| `monitor-alert-counts-by-day.csv` | the monitor's alert strings counted per day. |
| `qwen-governor-pause-events.csv` | each minute in which the text server's pause counter rose (233 rows, 393 pauses). |

Percentiles use linear interpolation between order statistics, except the p95 columns of the daily file, which take the lower of the two samples (corrected 2026-12-22; the largest difference is 0.35 C). Times are UTC.
Gate note: a text screen for private markers hits twice inside the decompressed minute file, both times on the microsecond digits of a timestamp that happen to match its memory-size pattern; no other hit.
