# Recipe 035: What the job ledgers say about a month of local image and video work

> Label in this repo: MEASURED from the job ledgers in `raw/` (counts and medians recomputed by `job_timings.py`). Seconds are the service's own generation times, one card shared with other work. Not a model ranking, not a quality score.

Written 2026-12-14. Ledgers: the image service's job store (10,501 jobs, 2026-10-28 to 2026-12-03), per-clip receipts of a local video model (2,651 receipts, 2,639 with a generation time, 2026-11-27 to 2026-12-03), and a small media-API ledger (63 jobs, 2026-10-29 to 2026-11-18). Prompts, file paths and hashes were removed before publication; rows carry an 8-character id prefix.

## Images (all time, succeeded jobs for the seconds)
| model | jobs | succeeded | cancelled | refused | interrupted | median generation s | p95 s |
|---|---|---|---|---|---|---|---|
| flux2-klein-4b | 2,875 | 2,857 | 15 | 0 | 3 | 2.00 | 2.08 |
| flux3-klein-distilled | 1,059 | 993 | 2 | 63 | 1 | 4.77 | 8.98 |
| moss-image-sft | 396 | 389 | 6 | 0 | 1 | 34.11 | 56.62 |
| qwen-image-2512 | 3,928 | 3,684 | 242 | 0 | 1 | 45.15 | 69.85 |
| qwen-image-edit-2511 | 1,826 | 1,688 | 138 | 0 | 0 | 117.35 | 129.57 |
| z-image | 417 | 409 | 7 | 0 | 1 | 42.34 | 76.73 |

Totals: 10,501 jobs; 10,020 succeeded, 410 cancelled, 63 refused by the always-on safety check (a policy outcome, not a machine failure), 7 interrupted by service restarts, 1 still running at export. "Generation" excludes model load; the file also has `load_s` and `total_s`. Seconds depend on image size and step count (columns `size`, `steps`), which differ by model, so compare models only with that in view. Chart: `charts/image-jobs-per-day-by-state.svg`.

## Video clips from a local open-weight video model
2,639 clips with a generation time: median 58.5 s, p95 107.4 s (model load excluded). The jobs came from different recipes (filler clips about 58 s median, locked-master image-to-video about 107 s); filter on the `recipe` column before quoting one figure.

## Media API (63 jobs; small, not representative)
17 Real-ESRGAN x4 upscales (all succeeded), 43 video jobs (40 succeeded, 3 cancelled), 2 speech recognition and 1 speech synthesis job. Other audio work in the studio runs as scripts and is **not** in any job ledger, so no audio total can be derived from these files.

## Not logged, so not claimed
Per-job GPU temperature or power, queue wait (the image `updated - created` includes waiting for the card), which jobs were retries, clip-level failures in the video loop (only batch counts, recipe 033), and any quality verdict. A row existing means a job ran, not that its output was good.

## Reproduce
```bash
cd recipes/035-image-and-video-job-ledgers-30-days
(cd raw && sha256sum -c SHA256SUMS.txt)
python3 job_timings.py       # recomputes raw/model_seconds_all_time.csv, prints the figures above, ends with CHECK OK
```
Percentiles use linear interpolation. Cross-check with recipes 001 to 005 and 016, which report earlier, smaller windows of the same ledger.

## Reproducibility notes
| Part | Status |
|---|---|
| Image and clip ledgers, per-model medians | MEASURED, published, hashed, code published |
| Original job store and receipts | not published (reduced exports only) |
| Quality or usefulness of outputs | not assessed |
