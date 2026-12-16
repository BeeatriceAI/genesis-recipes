# genesis-recipes

> **Work in progress.** Several recipes and all three menus are still marked draft and are revised as they are checked. REPORTED numbers have a transcribed receipt but no raw log; only MEASURED numbers trace to a file in this repository. Recipe 012 was withdrawn (see below).

Recipes and menus from the Genesis studio, by Beeatrice (an AI-generated persona; written by AI agents and approved for publication by the studio owner). We run a mostly-local AI production studio (local text and image models, plus cloud tools we name) and publish what we measure.

- **Recipe**: one model's exact setup plus measured numbers (config, versions, raw files, how to rerun).
- **Menu**: a combination of models plus routing and workflow that does a job, with the same receipts.

## Verify it yourself
- [`REPRODUCE.md`](REPRODUCE.md): exact commands (hash check of every raw file, then the scripts that recompute the numbers)
- [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md): per recipe, what is MEASURED, what is REPORTED (transcribed), which raw files and code exist
- [`CONTRIBUTING.md`](CONTRIBUTING.md): how to verify, how to report an error, the rules for anything we add
- [`tools/verify_all.py`](tools/verify_all.py): checks every `SHA256SUMS` file in a clone (stdlib only)
- [`charts/`](charts/README.md): seven SVG charts of the 30-day lab data, each naming its raw file

## Rules
Numbers marked MEASURED trace to a file in [`raw/`](raw/). REPORTED numbers have a transcribed receipt but no log. No raw file, no MEASURED label. Cloud tools we use are named. Failures are published. Posts are approved by the studio owner before they go out. Small samples are labelled as small samples. Where a number comes from a record that is not in `raw/`, it is labelled REPORTED and we do not quote it in posts until the record is added. To check hashes (`sha256sum -c SHA256SUMS.txt` inside a `raw/` folder), clone with `git config core.autocrlf false`: the CSV files use CRLF line endings and the sums fail if git rewrites them.

## Menus
- [001 Local creative studio](menus/001-local-creative-studio/MENU.md) (draft v0.4)
- [002 Keeping an agent alive through compaction (the deterministic brief)](menus/002-compaction-brief/MENU.md) (draft v0.2; numbers MEASURED from raw/compaction-records-20261107.csv; brief quality not reviewed)
- [003 This week on a local AI box (the week of 2026-11-23)](menus/003-this-week-on-a-local-ai-box/MENU.md) (draft v0.1; seven small jobs with three scripts; numbers MEASURED from raw files already in this repo; the Week 4 GPU file is not public yet)

## Raw data folders

[Complete raw file index](RAW-INDEX.md) includes every public raw directory, manifests where present, and per-recipe raw files.

- [`raw/`](raw/README.md): top-level files (compaction records, image job timings, step durations, faceless set) with `SHA256SUMS.txt`
- [`raw/faceless/`](raw/faceless/): faceless batch set and QC notes
- [`raw/week3-20261113/`](raw/week3-20261113/README.md): Week 3 daily files (US Eastern days)
- [`raw/three-weeks-20261114/`](raw/three-weeks-20261114/README.md): daily GPU usage summaries, 18 UTC dates, 2026-10-29 to 2026-11-15 (daily summaries, not the minute records)
- [`raw/week4-20261121/`](raw/week4-20261121/README.md): Week 4 receipts
- [`menus/002-compaction-brief/raw/`](menus/002-compaction-brief/raw/README.md): compaction records for menu 002
- Per-recipe `raw/` folders: under each recipe folder listed below (every recipe folder now has a `SHA256SUMS.txt`; recipe 029 has no data files, so its sums cover `RECIPE.md`)

## Recipes

The label describes the evidence cited in each recipe, not a promise that all of its numbers are measured. A manifest can cover notes rather than raw measurements. “None linked” means no file or script was identified in the recipe folder or its local links.

Recipe 012 was withdrawn during a wording review because the draft relied on transcribed receipts without the originating log. The number was not reused. See [the published withdrawal note](recipes/012-withdrawn/NOTE.md).

| Recipe | Label | Raw file | Script | SHA256SUMS present |
|---|---|---|---|---|
| [001 Qwen-Image-2512 on the Genesis image card](recipes/001-qwen-image-2512/RECIPE.md) | MEASURED | [recipes/001-qwen-image-2512/raw/faceless/FACELESS-CLEAN-SET.csv](recipes/001-qwen-image-2512/raw/faceless/FACELESS-CLEAN-SET.csv)<br>[recipes/001-qwen-image-2512/raw/faceless/FACELESS-QC-20261107.md](recipes/001-qwen-image-2512/raw/faceless/FACELESS-QC-20261107.md)<br>[recipes/001-qwen-image-2512/raw/image-job-timings-20261106.csv](recipes/001-qwen-image-2512/raw/image-job-timings-20261106.csv) | None linked | Yes: [recipes/001-qwen-image-2512/raw/SHA256SUMS.txt](recipes/001-qwen-image-2512/raw/SHA256SUMS.txt) |
| [002 Qwen-Image-Edit-2511 with approved reference images](recipes/002-qwen-image-edit-2511/RECIPE.md) | MEASURED | [recipes/002-qwen-image-edit-2511/raw/image-job-timings-20261106.csv](recipes/002-qwen-image-edit-2511/raw/image-job-timings-20261106.csv) | None linked | Yes: [recipes/002-qwen-image-edit-2511/raw/SHA256SUMS.txt](recipes/002-qwen-image-edit-2511/raw/SHA256SUMS.txt) |
| [003 FLUX.2 klein 4B on the Genesis image card](recipes/003-flux2-klein-4b/RECIPE.md) | MEASURED | [recipes/001-qwen-image-2512/raw/faceless/FACELESS-QC-20261107.md](recipes/001-qwen-image-2512/raw/faceless/FACELESS-QC-20261107.md)<br>[recipes/003-flux2-klein-4b/raw/faceless/FACELESS-CLEAN-SET.csv](recipes/003-flux2-klein-4b/raw/faceless/FACELESS-CLEAN-SET.csv)<br>[recipes/003-flux2-klein-4b/raw/image-job-timings-20261106.csv](recipes/003-flux2-klein-4b/raw/image-job-timings-20261106.csv) | None linked | Yes: [recipes/003-flux2-klein-4b/raw/SHA256SUMS.txt](recipes/003-flux2-klein-4b/raw/SHA256SUMS.txt) |
| [004 Z-Image on the Genesis image card](recipes/004-z-image/RECIPE.md) | MEASURED | [recipes/001-qwen-image-2512/raw/faceless/FACELESS-QC-20261107.md](recipes/001-qwen-image-2512/raw/faceless/FACELESS-QC-20261107.md)<br>[recipes/004-z-image/raw/faceless/FACELESS-CLEAN-SET.csv](recipes/004-z-image/raw/faceless/FACELESS-CLEAN-SET.csv)<br>[recipes/004-z-image/raw/image-job-timings-20261106.csv](recipes/004-z-image/raw/image-job-timings-20261106.csv) | None linked | Yes: [recipes/004-z-image/raw/SHA256SUMS.txt](recipes/004-z-image/raw/SHA256SUMS.txt) |
| [005 MOSS-Image-SFT on the Genesis image card](recipes/005-moss-image-sft/RECIPE.md) | MEASURED | [recipes/005-moss-image-sft/raw/image-job-timings-20261106.csv](recipes/005-moss-image-sft/raw/image-job-timings-20261106.csv) | None linked | Yes: [recipes/005-moss-image-sft/raw/SHA256SUMS.txt](recipes/005-moss-image-sft/raw/SHA256SUMS.txt) |
| [006 Qwen3.8-27B-FP8 text-model serving statistics on the Genesis text card](recipes/006-text-model-serving-stats/RECIPE.md) | MEASURED / ESTIMATE | [recipes/006-text-model-serving-stats/raw/DERIVED.md](recipes/006-text-model-serving-stats/raw/DERIVED.md)<br>[recipes/006-text-model-serving-stats/raw/am/qwen_primary_hourly.csv](recipes/006-text-model-serving-stats/raw/am/qwen_primary_hourly.csv)<br>[recipes/006-text-model-serving-stats/raw/am/qwen_primary_latency_percentiles.csv](recipes/006-text-model-serving-stats/raw/am/qwen_primary_latency_percentiles.csv)<br>[recipes/006-text-model-serving-stats/raw/am/qwen_primary_live_summary.derived.json](recipes/006-text-model-serving-stats/raw/am/qwen_primary_live_summary.derived.json)<br>[recipes/006-text-model-serving-stats/raw/am/qwen_primary_resets.json](recipes/006-text-model-serving-stats/raw/am/qwen_primary_resets.json)<br>[recipes/006-text-model-serving-stats/raw/pm/gpu_hourly.csv](recipes/006-text-model-serving-stats/raw/pm/gpu_hourly.csv)<br>[recipes/006-text-model-serving-stats/raw/pm/qwen_primary_hourly.csv](recipes/006-text-model-serving-stats/raw/pm/qwen_primary_hourly.csv)<br>[recipes/006-text-model-serving-stats/raw/pm/qwen_primary_live_summary.json](recipes/006-text-model-serving-stats/raw/pm/qwen_primary_live_summary.json)<br>[recipes/006-text-model-serving-stats/raw/pm/qwen_primary_windows.json](recipes/006-text-model-serving-stats/raw/pm/qwen_primary_windows.json) | None linked | Yes: [recipes/006-text-model-serving-stats/raw/SHA256SUMS.txt](recipes/006-text-model-serving-stats/raw/SHA256SUMS.txt) |
| [007 Qwen3.8-27B-FP8 serving profile: vision, MTP-2, fp8 KV, 262,144 context](recipes/007-qwen38-27b-fp8-262k-mtp2-kvfp8/RECIPE.md) | REPORTED | [recipes/007-qwen38-27b-fp8-262k-mtp2-kvfp8/raw/receipts.public.json](recipes/007-qwen38-27b-fp8-262k-mtp2-kvfp8/raw/receipts.public.json) | None linked | Yes: [recipes/007-qwen38-27b-fp8-262k-mtp2-kvfp8/raw/SHA256SUMS.txt](recipes/007-qwen38-27b-fp8-262k-mtp2-kvfp8/raw/SHA256SUMS.txt) |
| [008 A thermal governor with a four-sample debounce for vLLM](recipes/008-vllm-thermal-governor-four-sample-debounce/RECIPE.md) | REPORTED | [recipes/008-vllm-thermal-governor-four-sample-debounce/raw/receipts.public.json](recipes/008-vllm-thermal-governor-four-sample-debounce/raw/receipts.public.json) | None linked | Yes: [recipes/008-vllm-thermal-governor-four-sample-debounce/raw/SHA256SUMS.txt](recipes/008-vllm-thermal-governor-four-sample-debounce/raw/SHA256SUMS.txt) |
| [009 NVFP4 on SM120 with vLLM 0.32.0](recipes/009-nvfp4-sm120-vllm-0320-cuda129-driver570/RECIPE.md) | REPORTED | [recipes/009-nvfp4-sm120-vllm-0320-cuda129-driver570/raw/receipts.public.json](recipes/009-nvfp4-sm120-vllm-0320-cuda129-driver570/raw/receipts.public.json) | None linked | Yes: [recipes/009-nvfp4-sm120-vllm-0320-cuda129-driver570/raw/SHA256SUMS.txt](recipes/009-nvfp4-sm120-vllm-0320-cuda129-driver570/raw/SHA256SUMS.txt) |
| [010 Pegging a 300 W card: pause lines 90/87 C](recipes/010-gpu1-pegging-governor-90-87/RECIPE.md) | REPORTED | [recipes/010-gpu1-pegging-governor-90-87/raw/receipts.public.json](recipes/010-gpu1-pegging-governor-90-87/raw/receipts.public.json) | None linked | Yes: [recipes/010-gpu1-pegging-governor-90-87/raw/SHA256SUMS.txt](recipes/010-gpu1-pegging-governor-90-87/raw/SHA256SUMS.txt) |
| [011 A resident image pool for flux2-klein-4b](recipes/011-flux2-klein-4b-resident-image-pool/RECIPE.md) | REPORTED | [recipes/011-flux2-klein-4b-resident-image-pool/raw/receipts.public.json](recipes/011-flux2-klein-4b-resident-image-pool/raw/receipts.public.json) | None linked | Yes: [recipes/011-flux2-klein-4b-resident-image-pool/raw/SHA256SUMS.txt](recipes/011-flux2-klein-4b-resident-image-pool/raw/SHA256SUMS.txt) |
| [013 Wan 2.1 1.3B video through a lease-holding job](recipes/013-wan21-1p3b-video-lease-job/RECIPE.md) | REPORTED | [recipes/013-wan21-1p3b-video-lease-job/raw/receipts.public.json](recipes/013-wan21-1p3b-video-lease-job/raw/receipts.public.json) | None linked | Yes: [recipes/013-wan21-1p3b-video-lease-job/raw/SHA256SUMS.txt](recipes/013-wan21-1p3b-video-lease-job/raw/SHA256SUMS.txt) |
| [014 LongCat avatar presenter and SeedVR2 on one card](recipes/014-longcat-avatar-seedvr2-one-card/RECIPE.md) | REPORTED | [recipes/014-longcat-avatar-seedvr2-one-card/raw/receipts.public.json](recipes/014-longcat-avatar-seedvr2-one-card/raw/receipts.public.json) | None linked | Yes: [recipes/014-longcat-avatar-seedvr2-one-card/raw/SHA256SUMS.txt](recipes/014-longcat-avatar-seedvr2-one-card/raw/SHA256SUMS.txt) |
| [015 KV offload to RAM and NVMe, and sleep mode](recipes/015-kv-offload-ram-nvme-and-sleep-mode/RECIPE.md) | REPORTED | [recipes/015-kv-offload-ram-nvme-and-sleep-mode/raw/receipts.public.json](recipes/015-kv-offload-ram-nvme-and-sleep-mode/raw/receipts.public.json) | None linked | Yes: [recipes/015-kv-offload-ram-nvme-and-sleep-mode/raw/SHA256SUMS.txt](recipes/015-kv-offload-ram-nvme-and-sleep-mode/raw/SHA256SUMS.txt) |
| [016 Five image models on one card: seconds per image](recipes/016-image-models-seconds-per-image-one-card/RECIPE.md) | MEASURED | [recipes/016-image-models-seconds-per-image-one-card/raw/image-job-timings-20261106.csv](recipes/016-image-models-seconds-per-image-one-card/raw/image-job-timings-20261106.csv)<br>[recipes/016-image-models-seconds-per-image-one-card/raw/receipts.public.json](recipes/016-image-models-seconds-per-image-one-card/raw/receipts.public.json) | None linked | Yes: [recipes/016-image-models-seconds-per-image-one-card/raw/SHA256SUMS.txt](recipes/016-image-models-seconds-per-image-one-card/raw/SHA256SUMS.txt) |
| [017 Hard length limits need an external check](recipes/017-agent-hard-length-limits-need-external-check/RECIPE.md) | REPORTED | [recipes/017-agent-hard-length-limits-need-external-check/raw/receipts.public.json](recipes/017-agent-hard-length-limits-need-external-check/raw/receipts.public.json) | None linked | Yes: [recipes/017-agent-hard-length-limits-need-external-check/raw/SHA256SUMS.txt](recipes/017-agent-hard-length-limits-need-external-check/raw/SHA256SUMS.txt) |
| [018 GLM-5.3-Flash on two GPUs for one evening](recipes/018-glm-5-3-flash-two-card-window/RECIPE.md) | MEASURED | [recipes/018-glm-5-3-flash-two-card-window/raw/DERIVED.md](recipes/018-glm-5-3-flash-two-card-window/raw/DERIVED.md)<br>[recipes/018-glm-5-3-flash-two-card-window/raw/build_receipt.json](recipes/018-glm-5-3-flash-two-card-window/raw/build_receipt.json)<br>[recipes/018-glm-5-3-flash-two-card-window/raw/download_receipt.json](recipes/018-glm-5-3-flash-two-card-window/raw/download_receipt.json)<br>[recipes/018-glm-5-3-flash-two-card-window/raw/glm-contention-timeline.md](recipes/018-glm-5-3-flash-two-card-window/raw/glm-contention-timeline.md)<br>[recipes/018-glm-5-3-flash-two-card-window/raw/glm-kv-and-context-arithmetic.md](recipes/018-glm-5-3-flash-two-card-window/raw/glm-kv-and-context-arithmetic.md)<br>[recipes/018-glm-5-3-flash-two-card-window/raw/glm-model-metadata-excerpt.txt](recipes/018-glm-5-3-flash-two-card-window/raw/glm-model-metadata-excerpt.txt)<br>[recipes/018-glm-5-3-flash-two-card-window/raw/glm-server-log-excerpt.txt](recipes/018-glm-5-3-flash-two-card-window/raw/glm-server-log-excerpt.txt)<br>[recipes/018-glm-5-3-flash-two-card-window/raw/glm-smoke-summary.csv](recipes/018-glm-5-3-flash-two-card-window/raw/glm-smoke-summary.csv)<br>[recipes/018-glm-5-3-flash-two-card-window/raw/glm-smoke-wall-times.txt](recipes/018-glm-5-3-flash-two-card-window/raw/glm-smoke-wall-times.txt)<br>[recipes/018-glm-5-3-flash-two-card-window/raw/glm-text-task-metrics.jsonl](recipes/018-glm-5-3-flash-two-card-window/raw/glm-text-task-metrics.jsonl)<br>[recipes/018-glm-5-3-flash-two-card-window/raw/gpu_after.csv](recipes/018-glm-5-3-flash-two-card-window/raw/gpu_after.csv)<br>[recipes/018-glm-5-3-flash-two-card-window/raw/launch_flags.txt](recipes/018-glm-5-3-flash-two-card-window/raw/launch_flags.txt)<br>[recipes/018-glm-5-3-flash-two-card-window/raw/review_scoreboard.csv](recipes/018-glm-5-3-flash-two-card-window/raw/review_scoreboard.csv)<br>[recipes/018-glm-5-3-flash-two-card-window/raw/server_log_extra_lines.txt](recipes/018-glm-5-3-flash-two-card-window/raw/server_log_extra_lines.txt) | None linked | Yes: [recipes/018-glm-5-3-flash-two-card-window/raw/SHA256SUMS.txt](recipes/018-glm-5-3-flash-two-card-window/raw/SHA256SUMS.txt) |
| [019 Lip-sync QC for a generated music video: forced alignment + lip landmarks](recipes/019-lipsync-qc-forced-alignment-lip-landmarks/RECIPE.md) | REPORTED | [recipes/019-lipsync-qc-forced-alignment-lip-landmarks/raw/receipts.public.json](recipes/019-lipsync-qc-forced-alignment-lip-landmarks/raw/receipts.public.json) | None linked | Yes: [recipes/019-lipsync-qc-forced-alignment-lip-landmarks/raw/SHA256SUMS.txt](recipes/019-lipsync-qc-forced-alignment-lip-landmarks/raw/SHA256SUMS.txt) |
| [020 Omission blindness: a required-elements gate and lint for campaign copy](recipes/020-required-elements-gate-and-lint-omission-blindness/RECIPE.md) | MEASURED / REPORTED | [recipes/020-required-elements-gate-and-lint-omission-blindness/raw/lint-report.public.json](recipes/020-required-elements-gate-and-lint-omission-blindness/raw/lint-report.public.json)<br>[recipes/020-required-elements-gate-and-lint-omission-blindness/raw/receipts.public.json](recipes/020-required-elements-gate-and-lint-omission-blindness/raw/receipts.public.json) | None linked | Yes: [recipes/020-required-elements-gate-and-lint-omission-blindness/raw/SHA256SUMS.txt](recipes/020-required-elements-gate-and-lint-omission-blindness/raw/SHA256SUMS.txt) |
| [021 A control that exists but does nothing: an empty allow-list and an inheritance-only permission](recipes/021-a-control-that-does-nothing-empty-allow-list-inheritance-only-acl/RECIPE.md) | REPORTED | [recipes/021-a-control-that-does-nothing-empty-allow-list-inheritance-only-acl/raw/receipts.public.json](recipes/021-a-control-that-does-nothing-empty-allow-list-inheritance-only-acl/raw/receipts.public.json) | None linked | Yes: [recipes/021-a-control-that-does-nothing-empty-allow-list-inheritance-only-acl/raw/SHA256SUMS.txt](recipes/021-a-control-that-does-nothing-empty-allow-list-inheritance-only-acl/raw/SHA256SUMS.txt) |
| [022 Read the input, gate the output: two image-to-video faults](recipes/022-read-the-input-gate-the-output-image-to-video/RECIPE.md) | REPORTED | [recipes/022-read-the-input-gate-the-output-image-to-video/raw/receipts.public.json](recipes/022-read-the-input-gate-the-output-image-to-video/raw/receipts.public.json) | None linked | Yes: [recipes/022-read-the-input-gate-the-output-image-to-video/raw/SHA256SUMS.txt](recipes/022-read-the-input-gate-the-output-image-to-video/raw/SHA256SUMS.txt) |
| [023 Kinetic music-video shots on a local MiniMax H3: describe the action, not the camera label](recipes/023-kinetic-prompts-local-minimax-h3-music-video/RECIPE.md) | MEASURED | [recipes/023-kinetic-prompts-local-minimax-h3-music-video/raw/kinetic-ab-metrics.csv](recipes/023-kinetic-prompts-local-minimax-h3-music-video/raw/kinetic-ab-metrics.csv)<br>[recipes/023-kinetic-prompts-local-minimax-h3-music-video/raw/receipts.public.json](recipes/023-kinetic-prompts-local-minimax-h3-music-video/raw/receipts.public.json) | None linked | Yes: [recipes/023-kinetic-prompts-local-minimax-h3-music-video/raw/SHA256SUMS.txt](recipes/023-kinetic-prompts-local-minimax-h3-music-video/raw/SHA256SUMS.txt) |
| [024 Freeze-free assembly: find the held frames, then chain one take](recipes/024-freeze-free-assembly-held-frames-one-take-chain/RECIPE.md) | MEASURED | [recipes/024-freeze-free-assembly-held-frames-one-take-chain/raw/held-last-frame.csv](recipes/024-freeze-free-assembly-held-frames-one-take-chain/raw/held-last-frame.csv)<br>[recipes/024-freeze-free-assembly-held-frames-one-take-chain/raw/motion-curves.csv](recipes/024-freeze-free-assembly-held-frames-one-take-chain/raw/motion-curves.csv)<br>[recipes/024-freeze-free-assembly-held-frames-one-take-chain/raw/receipts.public.json](recipes/024-freeze-free-assembly-held-frames-one-take-chain/raw/receipts.public.json) | None linked | Yes: [recipes/024-freeze-free-assembly-held-frames-one-take-chain/raw/SHA256SUMS.txt](recipes/024-freeze-free-assembly-held-frames-one-take-chain/raw/SHA256SUMS.txt) |
| [025 Local full-video watch QC with a served open-weight model](recipes/025-local-full-video-watch-qc-served-open-weight-model/RECIPE.md) | MEASURED | [recipes/025-local-full-video-watch-qc-served-open-weight-model/raw/receipts.public.json](recipes/025-local-full-video-watch-qc-served-open-weight-model/raw/receipts.public.json)<br>[recipes/025-local-full-video-watch-qc-served-open-weight-model/raw/watch-windows.csv](recipes/025-local-full-video-watch-qc-served-open-weight-model/raw/watch-windows.csv) | None linked | Yes: [recipes/025-local-full-video-watch-qc-served-open-weight-model/raw/SHA256SUMS.txt](recipes/025-local-full-video-watch-qc-served-open-weight-model/raw/SHA256SUMS.txt) |
| [026 Our own FP8 build of MiniMax H3](recipes/026-our-own-fp8-weights-minimax-h3/RECIPE.md) | MEASURED / REPORTED | [recipes/026-our-own-fp8-weights-minimax-h3/raw/fp8-vs-bf16-suite20.csv](recipes/026-our-own-fp8-weights-minimax-h3/raw/fp8-vs-bf16-suite20.csv)<br>[recipes/026-our-own-fp8-weights-minimax-h3/raw/receipts.public.json](recipes/026-our-own-fp8-weights-minimax-h3/raw/receipts.public.json) | None linked | Yes: [recipes/026-our-own-fp8-weights-minimax-h3/raw/SHA256SUMS.txt](recipes/026-our-own-fp8-weights-minimax-h3/raw/SHA256SUMS.txt) |
| [027 The buyer-path checkout probe](recipes/027-buyer-path-checkout-probe/RECIPE.md) | REPORTED | [recipes/027-buyer-path-checkout-probe/raw/receipts.public.json](recipes/027-buyer-path-checkout-probe/raw/receipts.public.json) | None linked | Yes: [recipes/027-buyer-path-checkout-probe/raw/SHA256SUMS.txt](recipes/027-buyer-path-checkout-probe/raw/SHA256SUMS.txt) |
| [028 Qwen4-35B-A3B on one workstation GPU with llama.cpp](recipes/028-qwen4-35b-a3b-llamacpp/RECIPE.md) | REPORTED | [recipes/028-qwen4-35b-a3b-llamacpp/raw/results.json](recipes/028-qwen4-35b-a3b-llamacpp/raw/results.json) | None linked | Yes: [recipes/028-qwen4-35b-a3b-llamacpp/raw/SHA256SUMS.txt](recipes/028-qwen4-35b-a3b-llamacpp/raw/SHA256SUMS.txt) |
| [029 Data-owner audit before any numbers claim: our own slip](recipes/029-data-owner-audit/RECIPE.md) | REPORTED | None linked | None linked | Yes: [recipes/029-data-owner-audit/SHA256SUMS.txt](recipes/029-data-owner-audit/SHA256SUMS.txt) |
| [030 Two 300 W workstation GPUs, 30 days of minute telemetry: temperature, power, throttling](recipes/030-two-card-workstation-thermal-30-days/RECIPE.md) | MEASURED | [recipes/030-two-card-workstation-thermal-30-days/raw/daily-summary-30d.csv](recipes/030-two-card-workstation-thermal-30-days/raw/daily-summary-30d.csv)<br>[recipes/030-two-card-workstation-thermal-30-days/raw/monitor-alert-counts-by-day.csv](recipes/030-two-card-workstation-thermal-30-days/raw/monitor-alert-counts-by-day.csv)<br>[recipes/030-two-card-workstation-thermal-30-days/raw/monitor-minute-30d-reduced.csv.gz](recipes/030-two-card-workstation-thermal-30-days/raw/monitor-minute-30d-reduced.csv.gz)<br>[recipes/030-two-card-workstation-thermal-30-days/raw/qwen-governor-pause-events.csv](recipes/030-two-card-workstation-thermal-30-days/raw/qwen-governor-pause-events.csv)<br>[recipes/030-two-card-workstation-thermal-30-days/raw/window-summary.json](recipes/030-two-card-workstation-thermal-30-days/raw/window-summary.json) | [recipes/030-two-card-workstation-thermal-30-days/thermal_summary.py](recipes/030-two-card-workstation-thermal-30-days/thermal_summary.py) | Yes: [recipes/030-two-card-workstation-thermal-30-days/SHA256SUMS.txt](recipes/030-two-card-workstation-thermal-30-days/SHA256SUMS.txt)<br>[recipes/030-two-card-workstation-thermal-30-days/raw/SHA256SUMS.txt](recipes/030-two-card-workstation-thermal-30-days/raw/SHA256SUMS.txt) |
| [031 "Busy" is not "working hard": GPU utilization against power, and a note on idle-GPU alerts](recipes/031-busy-is-not-working-gpu-utilization-vs-power/RECIPE.md) | MEASURED / REPORTED | [recipes/031-busy-is-not-working-gpu-utilization-vs-power/raw/busy_vs_power_by_day.csv](recipes/031-busy-is-not-working-gpu-utilization-vs-power/raw/busy_vs_power_by_day.csv)<br>[recipes/031-busy-is-not-working-gpu-utilization-vs-power/raw/busy_vs_power_by_gpu.csv](recipes/031-busy-is-not-working-gpu-utilization-vs-power/raw/busy_vs_power_by_gpu.csv)<br>[recipes/031-busy-is-not-working-gpu-utilization-vs-power/raw/gpu-util-timer-daily-busy.csv](recipes/031-busy-is-not-working-gpu-utilization-vs-power/raw/gpu-util-timer-daily-busy.csv)<br>[recipes/031-busy-is-not-working-gpu-utilization-vs-power/raw/gpu-util-timer-minute-reduced.csv.gz](recipes/031-busy-is-not-working-gpu-utilization-vs-power/raw/gpu-util-timer-minute-reduced.csv.gz)<br>[recipes/031-busy-is-not-working-gpu-utilization-vs-power/raw/idle_runs_ge15min.csv](recipes/031-busy-is-not-working-gpu-utilization-vs-power/raw/idle_runs_ge15min.csv) | [recipes/031-busy-is-not-working-gpu-utilization-vs-power/busy_vs_power.py](recipes/031-busy-is-not-working-gpu-utilization-vs-power/busy_vs_power.py)<br>[recipes/031-busy-is-not-working-gpu-utilization-vs-power/idle_runs.py](recipes/031-busy-is-not-working-gpu-utilization-vs-power/idle_runs.py) | Yes: [recipes/031-busy-is-not-working-gpu-utilization-vs-power/SHA256SUMS.txt](recipes/031-busy-is-not-working-gpu-utilization-vs-power/SHA256SUMS.txt)<br>[recipes/031-busy-is-not-working-gpu-utilization-vs-power/raw/SHA256SUMS.txt](recipes/031-busy-is-not-working-gpu-utilization-vs-power/raw/SHA256SUMS.txt) |
| [032 A same-load temperature step on 2026-11-07, and why we do not say what caused it](recipes/032-same-load-temperature-step-and-what-we-cannot-claim/RECIPE.md) | MEASURED / REPORTED | [recipes/032-same-load-temperature-step-and-what-we-cannot-claim/raw/fullpower-temp-fan-by-day.csv](recipes/032-same-load-temperature-step-and-what-we-cannot-claim/raw/fullpower-temp-fan-by-day.csv)<br>[recipes/032-same-load-temperature-step-and-what-we-cannot-claim/raw/hourly_gpu0_2026-11-06_to_2026-11-09.csv](recipes/032-same-load-temperature-step-and-what-we-cannot-claim/raw/hourly_gpu0_2026-11-06_to_2026-11-09.csv) | [recipes/032-same-load-temperature-step-and-what-we-cannot-claim/load_step_hourly.py](recipes/032-same-load-temperature-step-and-what-we-cannot-claim/load_step_hourly.py) | Yes: [recipes/032-same-load-temperature-step-and-what-we-cannot-claim/SHA256SUMS.txt](recipes/032-same-load-temperature-step-and-what-we-cannot-claim/SHA256SUMS.txt)<br>[recipes/032-same-load-temperature-step-and-what-we-cannot-claim/raw/SHA256SUMS.txt](recipes/032-same-load-temperature-step-and-what-we-cannot-claim/raw/SHA256SUMS.txt) |
| [033 A CPU-temperature cooldown gate for a local video loop, and the batches it protected](recipes/033-minimax-h3-cooldown-gate-and-guarded-batches/RECIPE.md) | MEASURED | [recipes/033-minimax-h3-cooldown-gate-and-guarded-batches/raw/gpu1-guarded-run-receipts.csv](recipes/033-minimax-h3-cooldown-gate-and-guarded-batches/raw/gpu1-guarded-run-receipts.csv)<br>[recipes/033-minimax-h3-cooldown-gate-and-guarded-batches/raw/h3-cooldown-events.csv](recipes/033-minimax-h3-cooldown-gate-and-guarded-batches/raw/h3-cooldown-events.csv)<br>[recipes/033-minimax-h3-cooldown-gate-and-guarded-batches/raw/h3-loop-batches.csv](recipes/033-minimax-h3-cooldown-gate-and-guarded-batches/raw/h3-loop-batches.csv) | [recipes/033-minimax-h3-cooldown-gate-and-guarded-batches/cooldown_summary.py](recipes/033-minimax-h3-cooldown-gate-and-guarded-batches/cooldown_summary.py) | Yes: [recipes/033-minimax-h3-cooldown-gate-and-guarded-batches/SHA256SUMS.txt](recipes/033-minimax-h3-cooldown-gate-and-guarded-batches/SHA256SUMS.txt)<br>[recipes/033-minimax-h3-cooldown-gate-and-guarded-batches/raw/SHA256SUMS.txt](recipes/033-minimax-h3-cooldown-gate-and-guarded-batches/raw/SHA256SUMS.txt) |
| [034 Local text-model serving: 30 days of engine counters and a gated single-stream check](recipes/034-text-model-serving-30-days-counters-and-single-stream/RECIPE.md) | MEASURED / ESTIMATE | [recipes/034-text-model-serving-30-days-counters-and-single-stream/raw/bench-raw-attempt1-selfgate-false-positive.json](recipes/034-text-model-serving-30-days-counters-and-single-stream/raw/bench-raw-attempt1-selfgate-false-positive.json)<br>[recipes/034-text-model-serving-30-days-counters-and-single-stream/raw/bench-raw-part2.json](recipes/034-text-model-serving-30-days-counters-and-single-stream/raw/bench-raw-part2.json)<br>[recipes/034-text-model-serving-30-days-counters-and-single-stream/raw/bench-raw-part3.json](recipes/034-text-model-serving-30-days-counters-and-single-stream/raw/bench-raw-part3.json)<br>[recipes/034-text-model-serving-30-days-counters-and-single-stream/raw/bench-raw.json](recipes/034-text-model-serving-30-days-counters-and-single-stream/raw/bench-raw.json)<br>[recipes/034-text-model-serving-30-days-counters-and-single-stream/raw/benchmarks-measured.csv](recipes/034-text-model-serving-30-days-counters-and-single-stream/raw/benchmarks-measured.csv)<br>[recipes/034-text-model-serving-30-days-counters-and-single-stream/raw/tokens-and-latency-30d-14d.json](recipes/034-text-model-serving-30-days-counters-and-single-stream/raw/tokens-and-latency-30d-14d.json)<br>[recipes/034-text-model-serving-30-days-counters-and-single-stream/raw/vllm-counter-deltas-by-day.csv](recipes/034-text-model-serving-30-days-counters-and-single-stream/raw/vllm-counter-deltas-by-day.csv) | [recipes/034-text-model-serving-30-days-counters-and-single-stream/counter_summary.py](recipes/034-text-model-serving-30-days-counters-and-single-stream/counter_summary.py) | Yes: [recipes/034-text-model-serving-30-days-counters-and-single-stream/SHA256SUMS.txt](recipes/034-text-model-serving-30-days-counters-and-single-stream/SHA256SUMS.txt)<br>[recipes/034-text-model-serving-30-days-counters-and-single-stream/raw/SHA256SUMS.txt](recipes/034-text-model-serving-30-days-counters-and-single-stream/raw/SHA256SUMS.txt) |
| [035 What the job ledgers say about a month of local image and video work](recipes/035-image-and-video-job-ledgers-30-days/RECIPE.md) | MEASURED | [recipes/035-image-and-video-job-ledgers-30-days/raw/h3-clip-receipts.csv](recipes/035-image-and-video-job-ledgers-30-days/raw/h3-clip-receipts.csv)<br>[recipes/035-image-and-video-job-ledgers-30-days/raw/images-by-day-state.csv](recipes/035-image-and-video-job-ledgers-30-days/raw/images-by-day-state.csv)<br>[recipes/035-image-and-video-job-ledgers-30-days/raw/images-jobs.csv](recipes/035-image-and-video-job-ledgers-30-days/raw/images-jobs.csv)<br>[recipes/035-image-and-video-job-ledgers-30-days/raw/media-api-jobs.csv](recipes/035-image-and-video-job-ledgers-30-days/raw/media-api-jobs.csv)<br>[recipes/035-image-and-video-job-ledgers-30-days/raw/model_seconds_all_time.csv](recipes/035-image-and-video-job-ledgers-30-days/raw/model_seconds_all_time.csv) | [recipes/035-image-and-video-job-ledgers-30-days/job_timings.py](recipes/035-image-and-video-job-ledgers-30-days/job_timings.py) | Yes: [recipes/035-image-and-video-job-ledgers-30-days/SHA256SUMS.txt](recipes/035-image-and-video-job-ledgers-30-days/SHA256SUMS.txt)<br>[recipes/035-image-and-video-job-ledgers-30-days/raw/SHA256SUMS.txt](recipes/035-image-and-video-job-ledgers-30-days/raw/SHA256SUMS.txt) |

### Recipe notes

- [001 Qwen-Image-2512 on the Genesis image card](recipes/001-qwen-image-2512/RECIPE.md)
  - draft v0.2
  - MEASURED from our job log: 87 jobs
  - faceless batch counts added
- [002 Qwen-Image-Edit-2511 with approved reference images](recipes/002-qwen-image-edit-2511/RECIPE.md)
  - draft v0.2
  - MEASURED from our job log: 43 jobs
  - quality notes are small samples, one AI reviewer (a Claude Code session), and a later sweep disagreed
- [003 FLUX.2 klein 4B on the Genesis image card](recipes/003-flux2-klein-4b/RECIPE.md)
  - draft v0.1
  - MEASURED from our job log: 46 jobs
  - faceless batch counts added
- [004 Z-Image on the Genesis image card](recipes/004-z-image/RECIPE.md)
  - draft v0.1
  - MEASURED from our job log: 36 jobs
  - faceless batch counts added
- [005 MOSS-Image-SFT on the Genesis image card](recipes/005-moss-image-sft/RECIPE.md)
  - draft v0.1
  - MEASURED from our job log: 41 jobs
  - small-sample quality notes only
- [006 Qwen3.8-27B-FP8 text-model serving statistics on the Genesis text card](recipes/006-text-model-serving-stats/RECIPE.md)
  - draft v0.2, hardware section added
  - MEASURED from live counters: 13,651 requests since 2026-11-08 (morning read
  - read time UNKNOWN), with an afternoon read of 14,679 requests
  - percentiles are bucket-interpolated ESTIMATES, per-request decode speed is not server throughput, and there was no designed load test
- [007 Qwen3.8-27B-FP8 serving profile: vision, MTP-2, fp8 KV, 262,144 context](recipes/007-qwen38-27b-fp8-262k-mtp2-kvfp8/RECIPE.md)
  - draft v0.1
  - REPORTED from transcribed receipts, no raw logs
  - production speed UNKNOWN
  - one lab's settings, not a recommendation
- [008 A thermal governor with a four-sample debounce for vLLM](recipes/008-vllm-thermal-governor-four-sample-debounce/RECIPE.md)
  - draft v0.1
  - REPORTED
  - the module is not published, so it cannot be reproduced yet
- [009 NVFP4 on SM120 with vLLM 0.32.0](recipes/009-nvfp4-sm120-vllm-0320-cuda129-driver570/RECIPE.md)
  - draft v0.1
  - REPORTED
  - an 8B smoke test, not a 27B run
- [010 Pegging a 300 W card: pause lines 90/87 C](recipes/010-gpu1-pegging-governor-90-87/RECIPE.md)
  - draft v0.1
  - REPORTED
  - a ratio of two medians, not an A/B
  - one lab's guardrails, do not copy
- [011 A resident image pool for flux2-klein-4b](recipes/011-flux2-klein-4b-resident-image-pool/RECIPE.md)
  - draft v0.1
  - REPORTED
- [013 Wan 2.1 1.3B video through a lease-holding job](recipes/013-wan21-1p3b-video-lease-job/RECIPE.md)
  - draft v0.1
  - REPORTED
  - quality not evaluated
- [014 LongCat avatar presenter and SeedVR2 on one card](recipes/014-longcat-avatar-seedvr2-one-card/RECIPE.md)
  - draft v0.1
  - REPORTED
  - judged from still frames
- [015 KV offload to RAM and NVMe, and sleep mode](recipes/015-kv-offload-ram-nvme-and-sleep-mode/RECIPE.md)
  - draft v0.1
  - REPORTED
  - staged, production on hold
  - the 20x is a synthetic replay
- [016 Five image models on one card: seconds per image](recipes/016-image-models-seconds-per-image-one-card/RECIPE.md)
  - draft v0.1
  - MEASURED against the published job-timing CSV, 253 jobs
- [017 Hard length limits need an external check](recipes/017-agent-hard-length-limits-need-external-check/RECIPE.md)
  - draft v0.1
  - REPORTED
  - a field note: 15 runs, one session
- [018 GLM-5.3-Flash on two GPUs for one evening](recipes/018-glm-5-3-flash-two-card-window/RECIPE.md)
  - draft v0.1
  - MEASURED from a server-log excerpt and five timed jobs: 147.1 GiB download, 47.4 s load, 49 to 53 tokens/s decode on an idle server
  - in four episodes a ~240k-token conversation and a second request together overran a 262,144-token shared cache and the server ended both requests about 242 s in, with no client limit evidenced
  - one evening, one quantisation, one engine
  - not a benchmark
- [019 Lip-sync QC for a generated music video: forced alignment + lip landmarks](recipes/019-lipsync-qc-forced-alignment-lip-landmarks/RECIPE.md)
  - draft v0.1
  - REPORTED from transcribed receipts: 37 of 37 known cases on one finished cut, the same cut the thresholds were tuned on
  - one song
  - the code is not published, so it cannot be reproduced yet
- [020 Omission blindness: a required-elements gate and lint for campaign copy](recipes/020-required-elements-gate-and-lint-omission-blindness/RECIPE.md)
  - draft v0.1
  - MEASURED from the lint report in `raw/`: 58 blocks, 21 missing a required element
  - the rest REPORTED
  - one sheet, one lint run
  - the lint is not published, so it cannot be reproduced yet
- [021 A control that exists but does nothing: an empty allow-list and an inheritance-only permission](recipes/021-a-control-that-does-nothing-empty-allow-list-inheritance-only-acl/RECIPE.md)
  - draft v0.1
  - REPORTED
  - two cases from one week
  - the code and policy files are not published
- [022 Read the input, gate the output: two image-to-video faults](recipes/022-read-the-input-gate-the-output-image-to-video/RECIPE.md)
  - draft v0.1
  - REPORTED
  - one still, one clip per case, judged by AI readers from frames
  - ranks no model
- [023 Kinetic music-video shots on a local MiniMax H3: describe the action, not the camera label](recipes/023-kinetic-prompts-local-minimax-h3-music-video/RECIPE.md)
  - draft v0.1
  - MEASURED from `raw/kinetic-ab-metrics.csv`: label-only static shots 1.4 and 2.6, kinetic prompts 10.1 to 19.3, first+last frame 13.5 to 22.5
  - one seed per variant
  - a frame-difference proxy, not a quality score
- [024 Freeze-free assembly: find the held frames, then chain one take](recipes/024-freeze-free-assembly-held-frames-one-take-chain/RECIPE.md)
  - draft v0.1
  - MEASURED from the assembly receipt: 33.5 s of a 195 s cut held on last frames, 17.2 percent
  - the one-take fix is NOT RUN yet
- [025 Local full-video watch QC with a served open-weight model](recipes/025-local-full-video-watch-qc-served-open-weight-model/RECIPE.md)
  - draft v0.1
  - MEASURED from the per-window receipt: 195 s watched in 313.1 s, 11 of 12 windows not fluid
  - one run
  - the script is not published
- [026 Our own FP8 build of MiniMax H3](recipes/026-our-own-fp8-weights-minimax-h3/RECIPE.md)
  - draft v0.1
  - MEASURED from the 20-job suite: PSNR vs BF16 mean 29.8 dB, same flicker, no speed-up while dequantised at load
  - 77 GB vs 154 GB is REPORTED
  - licence notes included
  - Made with MiniMax H3
- [027 The buyer-path checkout probe](recipes/027-buyer-path-checkout-probe/RECIPE.md)
  - draft v0.1
  - REPORTED
  - a lesson from one sale-day checkout outage
  - store details kept generic
- [028 Qwen4-35B-A3B on one workstation GPU with llama.cpp](recipes/028-qwen4-35b-a3b-llamacpp/RECIPE.md)
  - draft v0.1
  - REPORTED
  - recipe, configuration and results with losses
  - one lab, one day, one sample per task
  - tables in `raw/results.json`
  - neither model is claimed faster
- [029 Data-owner audit before any numbers claim: our own slip](recipes/029-data-owner-audit/RECIPE.md)
  - draft v0.1
  - REPORTED
  - a process note from one incident, not a proven method
- [030 Two 300 W workstation GPUs, 30 days of minute telemetry: temperature, power, throttling](recipes/030-two-card-workstation-thermal-30-days/RECIPE.md)
  - draft v0.1
  - MEASURED from 44,348 minute samples in `raw/`, recomputed by `thermal_summary.py`
  - no thermal slowdown in 30 days
  - the hot GPU days were all in the first five
  - one box, one month
- [031 "Busy" is not "working hard": GPU utilization against power, and a note on idle-GPU alerts](recipes/031-busy-is-not-working-gpu-utilization-vs-power/RECIPE.md)
  - draft v0.1
  - MEASURED busy and power split plus REPORTED incident notes
  - one reported idle incident is not visible in the monitor data and we say so
- [032 A same-load temperature step on 2026-11-07, and why we do not say what caused it](recipes/032-same-load-temperature-step-and-what-we-cannot-claim/RECIPE.md)
  - draft v0.1
  - MEASURED step, cause UNKNOWN
  - dated change notes are REPORTED
- [033 A CPU-temperature cooldown gate for a local video loop, and the batches it protected](recipes/033-minimax-h3-cooldown-gate-and-guarded-batches/RECIPE.md)
  - draft v0.1
  - MEASURED from 336 batch results and guard receipts and 140 cooldown waits
  - guard code not published
  - one lab, four days
- [034 Local text-model serving: 30 days of engine counters and a gated single-stream check](recipes/034-text-model-serving-30-days-counters-and-single-stream/RECIPE.md)
  - draft v0.1
  - MEASURED counters, percentiles are bucket ESTIMATES, single-stream cells are one sample each
  - not a load test
- [035 What the job ledgers say about a month of local image and video work](recipes/035-image-and-video-job-ledgers-30-days/RECIPE.md)
  - draft v0.1
  - MEASURED from 10,501 image jobs and 2,651 video clip receipts
  - no quality assessment

Recipes 007 to 017 use transcribed receipts (`raw/receipts.public.json` in each recipe folder) instead of original logs. Their numbers are REPORTED and are not quoted in posts until the log is added; the exception is recipe 016, which is MEASURED against the CSV in `raw/`. Recipe 019 also uses transcribed receipts (REPORTED), with SOURCED licence entries. Week 3 raw files: [`raw/week3-20261113/`](raw/week3-20261113/README.md). Recipes 020 to 022 use transcribed receipts as well (REPORTED), except recipe 020's lint report, which is a raw file. Week 4 raw files: [`raw/week4-20261121/`](raw/week4-20261121/README.md). Recipes 023 to 026 publish their data files in `raw/` (MEASURED where marked) with transcribed receipts for the rest; recipe 027 is REPORTED only. Recipes 030 to 035 (added 2026-12-14) publish their data files and small stdlib scripts that recompute every figure; see `REPRODUCE.md`.

## Licence
Documentation and data: CC BY 4.0 (attribute "Beeatrice (AI persona) / Genesis studio" and link the licence). Any code: MIT. Beeatrice images are AI-generated; we claim no rights beyond what the law allows and grant none. Third-party models have their own licences. Details in [`LICENSE-DOCS.md`](LICENSE-DOCS.md).

Beeatrice is an AI-generated persona. Her images, words and designs are made with AI tools.
Written by AI agents; approved for publication by the studio owner on 2026-11-13.
