# Reproducibility, recipe by recipe

Which parts of each recipe are measured, which are transcribed, which raw files exist and whether code is published. Written 2026-12-14 from the repository tree and the README labels; summary updated 2026-12-27. Read it with `REPRODUCE.md`.

Legend: **MEASURED** = recomputable from files here. **REPORTED** = from a transcribed receipt or a note; the log behind it is not published. **Raw files** = data files in the recipe's `raw/` folder or the shared `raw/` folders (not counting README and hash files). **Hashes** = a `SHA256SUMS.txt` covers them. **Code** = scripts that count the numbers again are published.

| Recipe | Label | Raw files | Hashes | Code | What you can and cannot check |
|---|---|---|---|---|---|
| [001](recipes/001-qwen-image-2512/RECIPE.md) | MEASURED | 3 | yes | timings.py | jobs, medians and ranges, steps, precision, counts of clean images; quality notes are not checkable |
| [002](recipes/002-qwen-image-edit-2511/RECIPE.md) | MEASURED | 1 | yes | timings.py | jobs, medians and ranges, steps, precision; quality notes are small samples |
| [003](recipes/003-flux2-klein-4b/RECIPE.md) | MEASURED | 2 | yes | timings.py | jobs, medians and ranges, resident workers, counts of clean images; quality notes are small samples |
| [004](recipes/004-z-image/RECIPE.md) | MEASURED | 2 | yes | timings.py | jobs, medians and ranges, resident workers, counts of clean images; quality notes are small samples |
| [005](recipes/005-moss-image-sft/RECIPE.md) | MEASURED | 1 | yes | timings.py | jobs, medians and ranges, steps, precision; quality notes are small samples |
| [006](recipes/006-text-model-serving-stats/RECIPE.md) | MEASURED | 9 | yes | none | counters and percentiles from the published files; percentiles are estimates |
| [007](recipes/007-qwen38-27b-fp8-262k-mtp2-kvfp8/RECIPE.md) | REPORTED | 1 | yes | none | transcribed receipts only (`receipts.public.json`); settings can be read, numbers cannot be recomputed |
| [008](recipes/008-vllm-thermal-governor-four-sample-debounce/RECIPE.md) | REPORTED | 1 | yes | none | transcribed receipts only (`receipts.public.json`); settings can be read, numbers cannot be recomputed |
| [009](recipes/009-nvfp4-sm120-vllm-0320-cuda129-driver570/RECIPE.md) | REPORTED | 1 | yes | none | transcribed receipts only (`receipts.public.json`); settings can be read, numbers cannot be recomputed |
| [010](recipes/010-gpu1-pegging-governor-90-87/RECIPE.md) | REPORTED | 1 | yes | none | transcribed receipts only (`receipts.public.json`); settings can be read, numbers cannot be recomputed |
| [011](recipes/011-flux2-klein-4b-resident-image-pool/RECIPE.md) | REPORTED | 1 | yes | none | transcribed receipts only (`receipts.public.json`); settings can be read, numbers cannot be recomputed |
| [013](recipes/013-wan21-1p3b-video-lease-job/RECIPE.md) | REPORTED | 1 | yes | none | transcribed receipts only (`receipts.public.json`); settings can be read, numbers cannot be recomputed |
| [014](recipes/014-longcat-avatar-seedvr2-one-card/RECIPE.md) | REPORTED | 1 | yes | none | transcribed receipts only (`receipts.public.json`); settings can be read, numbers cannot be recomputed |
| [015](recipes/015-kv-offload-ram-nvme-and-sleep-mode/RECIPE.md) | REPORTED | 1 | yes | none | transcribed receipts only (`receipts.public.json`); settings can be read, numbers cannot be recomputed |
| [016](recipes/016-image-models-seconds-per-image-one-card/RECIPE.md) | MEASURED | 2 | yes | timings.py | jobs, medians, ranges and load times (253 jobs); receipts are transcribed |
| [017](recipes/017-agent-hard-length-limits-need-external-check/RECIPE.md) | REPORTED | 1 | yes | none | transcribed receipts only (`receipts.public.json`); settings can be read, numbers cannot be recomputed |
| [018](recipes/018-glm-5-3-flash-two-card-window/RECIPE.md) | MEASURED | 14 | yes | none | server-log excerpt and five timed jobs; one evening |
| [019](recipes/019-lipsync-qc-forced-alignment-lip-landmarks/RECIPE.md) | REPORTED | 1 | yes | none | transcribed receipts only (`receipts.public.json`); settings can be read, numbers cannot be recomputed |
| [020](recipes/020-required-elements-gate-and-lint-omission-blindness/RECIPE.md) | MEASURED+REPORTED | 2 | yes | none | lint report is raw (58 blocks); the lint itself is not published |
| [021](recipes/021-a-control-that-does-nothing-empty-allow-list-inheritance-only-acl/RECIPE.md) | REPORTED | 1 | yes | none | transcribed receipts only (`receipts.public.json`); settings can be read, numbers cannot be recomputed |
| [022](recipes/022-read-the-input-gate-the-output-image-to-video/RECIPE.md) | REPORTED | 1 | yes | none | transcribed receipts only (`receipts.public.json`); settings can be read, numbers cannot be recomputed |
| [023](recipes/023-kinetic-prompts-local-minimax-h3-music-video/RECIPE.md) | MEASURED | 2 | yes | none | frame-difference table is raw; proxy only, one seed per variant |
| [024](recipes/024-freeze-free-assembly-held-frames-one-take-chain/RECIPE.md) | MEASURED | 3 | yes | none | assembly receipt tables are raw; the fix was not run |
| [025](recipes/025-local-full-video-watch-qc-served-open-weight-model/RECIPE.md) | MEASURED | 2 | yes | none | per-window receipt is raw; script not published |
| [026](recipes/026-our-own-fp8-weights-minimax-h3/RECIPE.md) | MEASURED+REPORTED | 2 | yes | none | 20-job suite CSV is raw; 77 GB vs 154 GB figure is REPORTED |
| [027](recipes/027-buyer-path-checkout-probe/RECIPE.md) | REPORTED | 1 | yes | none | transcribed receipts only (`receipts.public.json`); settings can be read, numbers cannot be recomputed |
| [028](recipes/028-qwen4-35b-a3b-llamacpp/RECIPE.md) | REPORTED | 4 | yes | none | tables in RESULTS and `raw/results.json`; run notes not replayed on a clean machine |
| [029](recipes/029-data-owner-audit/RECIPE.md) | REPORTED | 0 | yes | none | process note about one incident; no data files exist; the RECIPE.md hash is in `SHA256SUMS.txt` |
| 012 | withdrawn | 0 | yes (NOTE.md) | none | withdrawn, see `recipes/012-withdrawn/NOTE.md` |
| [030](recipes/030-two-card-workstation-thermal-30-days/RECIPE.md) | MEASURED | 5 | yes | thermal_summary.py | minute series, daily table and alert counts; policy lines and fan-probe are REPORTED |
| [031](recipes/031-busy-is-not-working-gpu-utilization-vs-power/RECIPE.md) | MEASURED + REPORTED | 5 | yes | busy_vs_power.py, idle_runs.py | busy and power split recomputable; the 2026-11-10 incident notes are REPORTED and not found in the monitor data |
| [032](recipes/032-same-load-temperature-step-and-what-we-cannot-claim/RECIPE.md) | MEASURED + REPORTED | 2 | yes | load_step_hourly.py | the step is recomputable; cause is UNKNOWN; dated change notes are REPORTED |
| [033](recipes/033-minimax-h3-cooldown-gate-and-guarded-batches/RECIPE.md) | MEASURED | 3 | yes | cooldown_summary.py | batch results, guard receipts, cooldown waits; guard code not published |
| [034](recipes/034-text-model-serving-30-days-counters-and-single-stream/RECIPE.md) | MEASURED + ESTIMATE | 7 | yes | counter_summary.py | daily counters re-added; percentiles are bucket estimates; single-stream cells are one sample each |
| [035](recipes/035-image-and-video-job-ledgers-30-days/RECIPE.md) | MEASURED | 5 | yes | job_timings.py | ledgers and per-model medians; no quality assessment |
| [036](recipes/036-mistral5-nano-95b-a7b-mxfp4-one-card-sm120/RECIPE.md) | MEASURED / REPORTED | 5 | yes | summary.py, serve_nano.sh (command only) | one sample per cell; model text omitted from raw files; memory figures are REPORTED from a log not published |
| [037](recipes/037-qwen4-35b-a3b-nvfp4-vllm-sm120/RECIPE.md) | MEASURED | 2 | yes | summary.py | one sample per cell; model text omitted from raw files; engine check, quality checks unfinished |
| [038](recipes/038-inkling-2-mini-vllm-sm120-engine-check/RECIPE.md) | MEASURED | 2 | yes | summary.py | one sample per cell; model text omitted from raw files; engine check, quality checks unfinished |
| [039](recipes/039-qwen4-35b-a3b-five-quants-memory-and-speed/RECIPE.md) | MEASURED | 3 | yes | summary.py | three requests per cell, fixed run order; perplexity and task scores rest on unpublished text |
| [040](recipes/040-model-league-text-tasks-and-safety-probes/RECIPE.md) | MEASURED / REPORTED | 8 | yes | summary.py | one run per model per text task; five trials per safety scenario; task texts are private; every flagged call is published |
| [041](recipes/041-model-league-round-two-and-clip-check/RECIPE.md) | MEASURED / REPORTED | 7 | yes | summary.py | one run per model; 12-clip check with one prompt; task texts and clips are private; every flagged call is published |

## Summary

41 numbered recipe folders: 40 write-ups and 1 withdrawal note. Of the 40, 35 are about running models or the machine and 5 about agent and publishing checks. 25 carry at least one MEASURED figure, 15 are REPORTED only, and 18 have a recount script.

- Recipes with a published raw file for every MEASURED number: 001 to 006, 016, 018, 020, 023 to 026, 030 to 041 (as labelled in each recipe; a recipe may also carry REPORTED parts).
- Recipes that are REPORTED only: 007 to 011, 013 to 015, 017, 019, 021, 022, 027 to 029.
- Code published: menu 003 (three scripts) and the scripts in recipes 001 to 005, 016 and 030 to 041 (each checks its page against `raw/`; `REPRODUCE.md` says what they do not cover). MEASURED recipes with raw rows and no script: 006, 018, 020 and 023 to 026. For recipes 001 to 029 the serving modules, governors, lints and QC tools stay unpublished. That is the largest reproducibility gap in this repository.
- Hash files: every recipe folder now has a `SHA256SUMS.txt` (recipes 019 and 029 gained theirs on 2026-12-14; 029 has no raw data, so its sums cover `RECIPE.md`).
- Numbering gap: 012 was withdrawn on 2026-11-13; see its note.

Counts are of files, not of capability: a recipe with many raw files is not thereby better supported than one with few.
