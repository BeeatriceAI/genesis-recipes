# raw files for recipe 034

| File | What it is |
|---|---|
| `vllm-counter-deltas-by-day.csv` | per UTC day and model: increases of the serving engine's own counters (tokens, cache hits and queries, request outcomes, latency sums and counts). |
| `tokens-and-latency-30d-14d.json` | 30-day and 14-day totals and bucket-interpolated percentiles derived from the same counters, with the reset log. |
| `benchmarks-measured.csv` | the 12 single-stream cells (one sample each). |
| `bench-raw.json`, `bench-raw-part2.json`, `bench-raw-part3.json` | raw timings behind those cells. |
| `bench-raw-attempt1-selfgate-false-positive.json` | the first attempt, kept for transparency (our own gate refused to send). |

Edit: the text `LAN gateway /v1 (host omitted)` in the four `bench-raw*.json` files was changed to `local gateway (host omitted)`. No number changed.
