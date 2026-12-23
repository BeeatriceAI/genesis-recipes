# Recipe 032: A same-load temperature step on 2026-11-07, and why we do not say what caused it

> Label in this repo: MEASURED for the temperatures, power and fan percentages (from files in this repo); REPORTED for the dated changes quoted from the lab's own notes (no file published); the cause is **UNKNOWN**. This is a recipe for how to look at a thermal step honestly, not a cooling result.

Written 2026-12-14. Data: recipe 030's minute file and `raw/fullpower-temp-fan-by-day.csv`.

## The observation
Fans and temperatures are easy to misread when the load changes at the same time. So we compare a like-for-like slice: only the minutes in which a card drew 290 W or more.

| GPU 0, minutes at 290 W or more | mean temperature (C) | mean fan (percent) |
|---|---|---|
| 2026-11-03 to 2026-11-07 (daily means) | 85.2 to 87.2 | 70.1 to 77.1 |
| 2026-11-08 to 2026-11-18 | 72.1 to 74.5 | 64.7 to 71.3 |

The step happened inside one UTC hour. GPU 0 hourly rows (`raw/hourly_gpu0_2026-11-06_to_2026-11-09.csv`): at 18:00Z on 2026-11-07 the 290 W minutes averaged 84.1 C; at 19:00Z, 74.2 C. In the same hour the card's mean power fell from 193.1 W to 166.2 W and the mean temperature of all minutes from 78.2 C to 68.3 C. GPU 1 at the same load: 83.2 to 86.1 C on 2026-11-03 to 2026-11-07 and 77.9 to 79.7 C on 2026-11-09 to 2026-11-15, with its fan at that load rising from 56.7 to 72.3 percent to 84.4 to 90.6 percent (consistent with the automatic curve responding to sustained load; we did not test that).

## What we know and what we do not
- **MEASURED:** the step, its hour, and that the GPU 0 fan was not higher afterwards (70.1 to 77.1 percent before, 64.7 to 71.3 percent after), so a faster fan does not explain it.
- **REPORTED (lab notes, dated 2026-11-07, files not published):** a policy was written that stops a synthetic filler load on the image/video card (reason recorded: useful work should replace throwaway heat), committed about 19:26 UTC, after the step. A separate heat analysis from the same day measured that the filler had raised that card's mean temperature from 55.9 C to 79.9 C over three days.
- **REPORTED:** no document records any hardware or cooling change (no fan swap, filter clean, paste, case or airflow change), and software could not set the fans. A recommended list of airflow checks has no recorded result.
- **UNKNOWN:** what changed at 19:00Z on 2026-11-07. The GPU 0 power dropped in the same hour, so a change in what ran on that card is the simplest reading, but we did not prove it. We do not state a cooling change as the reason, and we do not state the filler change as the reason for GPU 0.

## Reading rule we now use
When a temperature moves, check in this order: (1) the like-for-like power slice, (2) fan percent at that slice, (3) what ran, from the job and queue records, (4) only then physical causes. Write UNKNOWN if steps 1 to 3 do not decide it.

## Reproduce
```bash
cd recipes/032-same-load-temperature-step-and-what-we-cannot-claim
(cd raw && sha256sum -c SHA256SUMS.txt)
python3 load_step_hourly.py    # recomputes both files in raw/ (needs recipe 030's raw file); ends with CHECK OK
```
Chart: `charts/same-load-temperature-by-day.svg`. Days with few 290 W minutes (n columns in the daily file) are noisy.

## What this does not show
One machine, one event. The 290 W slice selects the heaviest minutes, which may differ in kind before and after. Daily means hide the within-day pattern; the hourly file shows it for four days only.

## Reproducibility notes
| Part | Status |
|---|---|
| Daily same-load slice | MEASURED, published, hashed (built by the lab from the full minute file; since 2026-12-22 re-derived byte for byte by published code from recipe 030's minute file) |
| Hourly rows | MEASURED, derived by published code from recipe 030's minute file |
| Dated change notes, fan-control probe, heat analysis | REPORTED, no file |
