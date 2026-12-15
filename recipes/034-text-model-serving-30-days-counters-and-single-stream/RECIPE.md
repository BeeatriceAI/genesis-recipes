# Recipe 034: Local text-model serving, 30 days of engine counters and a gated single-stream check

> Label in this repo: MEASURED from engine counters (`raw/vllm-counter-deltas-by-day.csv` re-added by `counter_summary.py`) and from one gated set of single-stream requests (`raw/benchmarks-measured.csv`, raw timings in `raw/bench-raw*.json`). Percentiles from histogram buckets are ESTIMATES. Not a load test. Supersedes nothing: recipe 006 is the earlier, shorter window.

Written 2026-12-14. Window: 2026-11-03 to 2026-12-03 (the engine's own counters, sampled each minute; increases summed; a counter that fell by more than half was treated as a restart).

## 1. 30 days of production counters
| | main model (FP8 weights, FP8 KV cache, 262,144 context) | small second model |
|---|---|---|
| Prompt tokens | 8,202,918,044 | 2,585,900 |
| Generated tokens | 27,544,291 | 198,380 |
| Prefix-cache hit rate | 96.6 percent | 26.9 percent |
| Requests finished (stop or length) | 82,810 | 1,045 |
| Aborts, errors | 0, 0 | 0, 0 |
| Time to first token, mean / p50 / p95 (s) | 14.2 / 2.3 / 12.3 | 0.22 / 0.09 / 0.45 |

Last 14 days, main model: 2.39 billion prompt tokens, 11.3 million generated, hit rate 95.2 percent, TTFT mean 2.0 s, p50 1.8 s, p95 4.9 s (`raw/tokens-and-latency-30d-14d.json`).

Read the ratio: about **300 prompt tokens in per token out** for the main model. Most of the work was long, repeated context served from cache, not long answers. The 30-day mean TTFT (14.2 s) is dominated by a heavy tail (histogram p99 about 494 s) that is not present in the last 14 days; the percentiles are bucket-interpolated estimates, and we did not find the cause of the tail. Counter resets (restarts) happened on 15 model-days listed in the JSON, so the daily deltas near them are approximate. The embedding and rerank counters in the file end on 2026-11-07 (why they stop is not recorded here).

## 2. Single-stream check, 2026-12-03 (gated, one sample per cell)
One request at a time, streaming, 256 output tokens, temperature 0, a unique first line so the prefix cache could not help. Before every request a script checked the monitor and refused to send if another client had a request running or had sent more than about 1,500 prompt tokens. Times are first streamed token and decode rate after it.

| model | prompt tokens | TTFT (s) | decode tokens/s |
|---|---|---|---|
| main | 275 | 0.098 | 81.2 |
| main | 2,351 | 0.413 | 76.1 |
| main | 9,274 | 1.917 | 66.4 |
| small | 272 | 0.119 | 34.4 (single slow first request, unexplained) |
| small | 2,348 | 0.171 | 79.4 |
| small | 9,272 | 0.674 | 79.0 |

Single-stream TTFT here (0.1 to 1.9 s) is far below the production mean (2.0 s over the last 14 days) because production requests queue, carry far longer prompts and share the card with other work. These are different quantities and neither is a throughput figure. The first attempt of the check was kept in `raw/bench-raw-attempt1-selfgate-false-positive.json`: our own gate refused to send because it counted our own traffic as another client's; fixed, then rerun.

## 3. Served versus native context (REPORTED from the lab's config, no file)
Main model 262,144 served and 262,144 native; small model 262,144 and 262,144; embedding 32,768 of 40,960; rerank 8,192 of 40,960. Always compare the served limit with the trained limit before quoting a "context length".

## Reproduce
```bash
cd recipes/034-text-model-serving-30-days-counters-and-single-stream
(cd raw && sha256sum -c SHA256SUMS.txt)
python3 counter_summary.py     # prints totals per model; compare with tokens-and-latency-30d-14d.json
```
Chart: `charts/text-model-prompt-tokens-per-day.svg`.

## What this does not show
Per-request prompt and answer size distributions, per-client breakdown and reasoning versus visible tokens were not logged. "Generated tokens per summed decode second" in the JSON is a per-request rate, not server throughput. One lab, one card shared with other jobs, one month.

## Reproducibility notes
| Part | Status |
|---|---|
| Daily counter deltas and 30/14-day totals | MEASURED, published, re-added by published code |
| Percentiles | ESTIMATES (histogram buckets) |
| Single-stream cells | MEASURED, one sample each, raw timings published |
| Context table | REPORTED |
| Serving command line and engine version | not in this recipe; see recipe 007 (REPORTED) |
