# Raw files, recipe 006
| File | What it is |
|---|---|
| `am/qwen_primary_live_summary.derived.json` | morning export of 2026-11-13: totals since the process start |
| `am/qwen_primary_hourly.csv` | morning export: counters per hour |
| `am/qwen_primary_latency_percentiles.csv` | morning export: latency percentiles, estimated from histogram buckets |
| `am/qwen_primary_resets.json` | morning export: counter resets |
| `pm/qwen_primary_live_summary.json`, `pm/qwen_primary_windows.json`, `pm/qwen_primary_hourly.csv` | afternoon export of the same day |
| `pm/gpu_hourly.csv` | afternoon export: GPU figures per hour |

**What was removed or changed:** the text `source` in one file, and one column of `pm/gpu_hourly.csv`. [`DERIVED.md`](DERIVED.md) gives both, with the hash of the original, and names what was left out. No request text is here.
