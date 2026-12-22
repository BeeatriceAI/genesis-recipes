# charts

Seven SVG charts for the new 30-day lab data (recipes 030 to 035). Each one names its source file in its footer, and every plotted value is a row in a raw file in this repository: nothing is estimated or smoothed.

| Chart | Source |
|---|---|
| `gpu-temperature-daily-30d.svg` | recipe 030, `daily-summary-30d.csv` |
| `warning-minutes-by-day.svg` | recipe 030, `monitor-alert-counts-by-day.csv` |
| `busy-fraction-vs-low-power-daily.svg` | recipe 031, `busy_vs_power_by_day.csv` |
| `same-load-temperature-by-day.svg` | recipe 032, `fullpower-temp-fan-by-day.csv` |
| `h3-cooldown-and-batch-results.svg` | recipe 033, `h3-cooldown-events.csv`, `h3-loop-batches.csv` |
| `text-model-prompt-tokens-per-day.svg` | recipe 034, `vllm-counter-deltas-by-day.csv` |
| `image-jobs-per-day-by-state.svg` | recipe 035, `images-by-day-state.csv` |

Regenerate from the repository root with `python3 charts/make_charts.py` (`pip install -r charts/requirements.txt` first). With that matplotlib version a second run writes the same bytes, and CI checks it on Linux and Windows. Another version may write different bytes, which `tools/verify_all.py` will report; `git checkout -- charts` restores the published files. Reading rules: one sample per minute, UTC days unless stated, 2026-12-03 is a partial day, and the charts show what happened, not why. Licence: CC BY 4.0 like the rest of the documentation; the script is MIT.
