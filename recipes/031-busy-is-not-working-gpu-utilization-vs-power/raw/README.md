# raw files for recipe 031

| File | What it is |
|---|---|
| `gpu-util-timer-minute-reduced.csv.gz` | 24,439 samples from a second logger (a user timer, about once a minute), 2026-11-16 to 2026-12-03. Columns: utc, per GPU temp_c, power_w, gpu_util_pct, mem_copy_util_pct. REDUCED: the two memory-used columns of the export were dropped; no row and no other value touched. |
| `gpu-util-timer-daily-busy.csv` | busy fraction per day from that logger. |
| `busy_vs_power_by_gpu.csv`, `busy_vs_power_by_day.csv` | DERIVED by `../busy_vs_power.py` from recipe 030's minute file. |
| `idle_runs_ge15min.csv` | DERIVED by `../idle_runs.py`: runs of 15 or more idle minutes. |

Times are UTC. The 2026-11-16 first day is partial.
