# Recipe 033: A CPU-temperature cooldown gate for a local video-generation loop, and the batch log around it

> Label in this repo: MEASURED from the three files in `raw/` (counts recomputed by `cooldown_summary.py`); the guard's code and thresholds beyond those quoted are not published. Server times in the batch files are local (US Eastern); the receipts are UTC.

Written 2026-12-14. Setting: one workstation GPU generating short video clips with a local open-weight model in a batch loop, with a guard that stops a batch when the host CPU gets too hot.

## What happened
Between 2026-11-28 and 2026-12-03 the loop ran 336 batches (`raw/h3-loop-batches.csv`): **308 ended DONE and 28 ended FAIL-PARTIAL** (the guard tripped or the child process exited non-zero). Where a batch stated its clip counts, 1,750 of 1,926 expected clips were made (176 missing). A guarded batch with a trip is logged FAIL-PARTIAL and never counted as done.

Guard receipts (`raw/gpu1-guarded-run-receipts.csv`, 336 rows): 25 carry a trip, all on 2026-11-29 and 2026-11-30, all with the host CPU at 85.2 C or more at the trip (maximum 92.1 C). The GPU was not the problem: the hottest GPU reading in any receipt is 81 C, and the highest GPU temperature recorded at a trip is 78 C. 28 receipts are named `failed`, the same count as the FAIL-PARTIAL batches, but they are not the same 28 (added 2026-12-22): the failed receipts are dated 2026-11-28 (3), 2026-11-29 (2) and 2026-11-30 (23), and none is from December. We have not matched the two files by batch id and do not know why they differ. The FAIL-PARTIAL batches fall on 2026-11-29 (3), 2026-11-30 (23), 2026-12-02 (1) and 2026-12-03 (1).

On 2026-11-30 the loop got a **cooldown gate**: before starting a batch it waits until the CPU is cool. From 2026-11-30 12:21 to 2026-12-03 14:52 (server local time) the loop logged **140 cooldown waits totalling 24,814 s (6.9 hours)**; median wait 75 s, longest 1,802 s (`raw/h3-cooldown-events.csv`). Waits per local day: 19, 50, 56 and 15 (2026-11-30 to 2026-12-03; 2026-12-03 is partial). In the same window the host CPU peaked at 93.1 C on 2026-11-30 (recipe 030).

## What we take from it (INFERENCE from one lab and four days)
1. A video loop on a shared tower can be limited by the **CPU**, not the GPU: the guard that mattered watched the CPU.
2. In `raw/h3-loop-batches.csv`, 17 batches logged before the first cooldown wait (2026-11-30 12:21:29) ended partial, and 11 logged after it. These logs therefore do not show that the gate reduced partial batches; the waits cost 6.9 hours. We did not run both designs on the same load, so this is a lab note and not a measured comparison.
3. Count the missing clips. Batches that end "partial" hide lost work unless expected and made clips are both logged.

## Reproduce
```bash
cd recipes/033-minimax-h3-cooldown-gate-and-guarded-batches
(cd raw && sha256sum -c SHA256SUMS.txt)
python3 cooldown_summary.py     # stdlib only; prints the counts above and ends with CHECK OK
```
Chart: `charts/h3-cooldown-and-batch-results.svg`.

## What this does not show
The trip threshold and the gate's wait rule are described only by what the logs show (CPU at 85 C or more); the guard module is not published. We do not know how the 140 waits would have gone with a different cooler or case. 25 guard receipts carry a thermal trip; 3 of the 28 failed receipts carry none. This recipe does not assess the model or video quality. Character or title names in batch identifiers were replaced by neutral labels (`ARTIST`).

## Reproducibility notes
| Part | Status |
|---|---|
| Batch results, cooldown waits, guard receipts | MEASURED, published, hashed |
| Summary method | code published (`cooldown_summary.py`) |
| Guard and gate code, exact thresholds | not published |
