# raw files for recipe 032

| File | What it is |
|---|---|
| `fullpower-temp-fan-by-day.csv` | per UTC day, over the minutes in which the card drew 290 W or more: mean fan percent and mean temperature with the sample counts (n), both GPUs. Built by the lab from the full minute series; `../load_step_hourly.py` gives the same bytes from recipe 030's minute file. |
| `hourly_gpu0_2026-11-06_to_2026-11-09.csv` | DERIVED by `../load_step_hourly.py` from recipe 030's minute file: per UTC hour for GPU 0, mean temperature, power, utilization, and the 290 W slice. |

Times are UTC. See the recipe for what the data does not show.
