# Raw files, recipe 039
| File | Rows | What it is |
|---|---|---|
| `speed-rows.csv` | 30 | one row per request: 5 builds x 2 prompt sizes x 3 repeats, from the server's own timings |
| `load-and-quality.csv` | 5 | file size, GPU memory before and after loading, perplexity, three task-suite pass scores |
| `thinking.csv` | 5 | how many answers of the three task-suite passes held reasoning; counted on 2026-12-27 from the private answers |

Reduced from private per-request JSON: server address, model alias and unused fields removed, speeds rounded to 0.1 (reading) and 0.01 (writing) tokens per second. No row was left out.
