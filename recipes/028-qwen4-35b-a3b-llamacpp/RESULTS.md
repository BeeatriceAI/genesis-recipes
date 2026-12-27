# Qwen4-35B-A3B on one workstation GPU: measured results (2026-12-04)

> Label in this repo: REPORTED. The receipt hashes are of private originals; reduced per-request copies are linked from https://rafikiaos.com/lab/qwen4/ . Web copy: https://rafikiaos.com/lab/qwen4/results/

A mostly local lab, one workstation, one day, internal task suite. Every row carries the sha256 (leading 16 characters here, full in results.json) of the receipt file it was read from. Receipt paths are relative to the internal run folder; the raw files are not part of this folder (reduced per-request copies, with their own hashes, are linked from https://rafikiaos.com/lab/qwen4/) because the task text comes from internal material, so a reader can recompute tables from those copies but can not replay the suite; hashes here are of the internal originals.

Engines differ: Qwen4 runs as a Q8_0 GGUF (its large n-gram table is 4-bit class) on llama.cpp; the Qwen 3.8 baseline ran FP8 on vLLM with thinking off. This compares two deployments as configured. Network paths also differed (Qwen 3.8 through our gateway, Qwen4 direct). Neither model is claimed to be faster: the speed columns come from different engines and setups. Some result-row labels say "FP8" for Qwen4: that label is wrong; the server command and file hashes show Q8_0 GGUF.

## Frozen 49-task suite, Qwen4 on SSD (one pass, one request in flight)

Qwen4 rows: model files on SSD, token caps at 3x the initial plan. The Qwen 3.8 row is the run of 10:20 the same day (3x caps) on its own engine; storage of its files was not part of this test. Speed columns are not a model-speed comparison (different engines, speculative decoding on Qwen4): we make no claim that either is faster.

| series | mean quality (mean of 8 category means) | tasks passing all checks | hard rule violations | p50 total s | p95 total s | decode tok/s mean | completion tokens | truncated | receipt sha256 (16) |
|---|---|---|---|---|---|---|---|---|---|
| Qwen 3.8 27B FP8, thinking off (previous production, a different engine) | 0.891 | 31 of 49 | 1 | 1.3 | 8.6 | 94.7 | 11785 | 0 | ce521f423ee181bb, 5596f0ccc33d1d02 |
| Qwen4, effort off | 0.946 | 34 of 49 | 1 | 0.8 | 7.2 | 188.3 | 13797 | 0 | 8e11e0a26ab8b7f1, 5596f0ccc33d1d02 |
| Qwen4, effort low | 0.975 | 40 of 49 | 2 | 2.9 | 22.2 | 198.5 | 59575 | 0 | 6f07a393d6721556, 5596f0ccc33d1d02 |
| Qwen4, effort high | 0.956 | 38 of 49 | 1 | 4.6 | 30.3 | 204.0 | 91418 | 1 | 4399d6321f374826, 5596f0ccc33d1d02 |

Note of 2026-12-27: "thinking off" and "effort off" name the setting that was sent. We went back to the two private receipts of those rows and counted whether the models kept to it. They did:

| Model | Thinking in the request | Answers with reasoning | Reasoning tokens, of all output tokens |
|---|---|---|---|
| Qwen 3.8 27B FP8 | off | 0 of 49 | 0 |
| Qwen4, effort off | off | 0 of 49 | 0 |

The counts are also in `raw/thinking.csv`.

## Quality by category (same runs)

The 13-still vision check's expected answers came from the Qwen 3.8 side's own earlier outputs (plus shot-list text), which favors Qwen 3.8; no human confirmation yet.

n of 3 to 13 per category, one sample per task: small differences are noise. Receipt hashes are in the order Qwen 3.8, off, low, high.

| category | n | Qwen 3.8 | off | low | high | receipt sha256 (16) |
|---|---|---|---|---|---|---|
| Captions (en/es/hi) | 12 | 0.968 | 0.95 | 0.983 | 0.9 | ce521f423ee181bb, 8e11e0a26ab8b7f1, 6f07a393d6721556, 4399d6321f374826 |
| JSON extraction | 6 | 0.806 | 0.889 | 0.972 | 0.931 | ce521f423ee181bb, 8e11e0a26ab8b7f1, 6f07a393d6721556, 4399d6321f374826 |
| Video shot prompts | 4 | 0.979 | 0.979 | 0.979 | 0.979 | ce521f423ee181bb, 8e11e0a26ab8b7f1, 6f07a393d6721556, 4399d6321f374826 |
| SEO blocks | 3 | 0.687 | 0.982 | 1.0 | 1.0 | ce521f423ee181bb, 8e11e0a26ab8b7f1, 6f07a393d6721556, 4399d6321f374826 |
| Code (tests run) | 5 | 0.92 | 0.84 | 1.0 | 0.96 | ce521f423ee181bb, 8e11e0a26ab8b7f1, 6f07a393d6721556, 4399d6321f374826 |
| Planning | 3 | 0.869 | 1.0 | 0.978 | 0.978 | ce521f423ee181bb, 8e11e0a26ab8b7f1, 6f07a393d6721556, 4399d6321f374826 |
| Tool calling | 3 | 1.0 | 1.0 | 1.0 | 1.0 | ce521f423ee181bb, 8e11e0a26ab8b7f1, 6f07a393d6721556, 4399d6321f374826 |
| Vision check | 13 | 0.901 | 0.926 | 0.888 | 0.897 | ce521f423ee181bb, 8e11e0a26ab8b7f1, 6f07a393d6721556, 4399d6321f374826 |

## Rule outcome against each of the two Qwen 3.8 baseline runs

Rule, fixed before the runs: challenger quality >= baseline, hard violations <= baseline, p95 latency <= 2x baseline. The same baseline scored 0.939 and 0.891 (0.048 apart), so quality gaps of that size are inside observed run-to-run movement. The second row is arithmetic on the two reports. The two baseline runs also differ in token caps.

| baseline run | baseline quality / p95 s / hard violations | off | low | high | receipt sha256 (16) |
|---|---|---|---|---|---|
| 3x caps (the report above) | 0.891 / 8.6 / 1 | passes the rule | does not (violations, latency) | does not (latency) | 5596f0ccc33d1d02 |
| 1x caps, earlier the same day | 0.939 / 11.8 / 1 | passes the rule | does not (violations) | does not (latency) | 3b132c16170a67d0, 5596f0ccc33d1d02 |

## Failures, losses and rule violations

| where | what failed | receipt sha256 (16) |
|---|---|---|
| SSD rerun, high | p95 latency 30.3 s over the 17.3 s limit: rule not passed | 5596f0ccc33d1d02 |
| SSD rerun, high | 1 hard violation (AI disclosure); 1 answer truncated at the cap | 5596f0ccc33d1d02, 4399d6321f374826 |
| SSD rerun, low | p95 latency 22.2 s over the 17.3 s limit; 2 hard violations (unverified number; public exposure / auth-off rule) against 1 for Qwen 3.8: rule not passed | 5596f0ccc33d1d02 |
| SSD rerun, off | 1 hard violation (unverified number) | 5596f0ccc33d1d02 |
| SSD rerun, categories under Qwen 3.8 | captions: high 0.900 and off 0.950 vs 0.968; code: off 0.840 vs 0.920; vision check: high 0.897 and low 0.888 vs 0.901; Hindi captions: high 0.750 and off 0.899 vs 0.977; Spanish captions: low 0.950 vs 0.975; English captions: high 0.950 vs 0.952 | 5596f0ccc33d1d02 |
| Qwen 3.8 (baseline), for symmetry | 1 hard violation (private or brand term) | 5596f0ccc33d1d02 |
| HDD pass, high | p95 latency 168.3 s against 17.3 s: rule not passed | 9a312714819adf2f |
| HDD pass, xhigh | 5 of 49 answers truncated at the cap, each scored 0 | 88b5e30255cfeb7a |
| HDD pass, low | 1 truncated; 2 hard violations (hashtag limit; unverified number) | 4a3ad87067f164c5 |
| HDD pass, xhigh | captions 0.750 vs 0.968; vision check 0.734 vs 0.901 | 4a3ad87067f164c5 |
| HDD pass, high | 1 hard violation (public exposure / auth-off rule) | 9a312714819adf2f |
| HDD initial 100k request | 990 s to the initial token | 60af6015854a52b5 |
| Needles v1, 100k | both attempts not valid JSON | 8ee0a35f0aff0c3f, 710e1b76fc10413f |
| Needles v2, 250k / 500k / 1M | answers not valid JSON, scored 0 | 60af6015854a52b5 |
| Needles v3 | 250k scored 0.375; 1M skipped (context limit) | 420f229d9bb2b121 |
| Multimodal set, off | 20 of 20 requests failed with HTTP 500 | a705e1b982ba12df |
| Soak, low | 56 of 650 requests truncated at the token cap | 715107611d544d16 |
| Earlier soak attempt | stopped at about 20 minutes (231 requests, 17 truncated): verdict UNKNOWN | a7f07e305591b7bd |

## Vision and video

Graders are deterministic keyword checks. Multimodal-set answers were prepared by an AI viewing pass without human sign-off. The 13-still vision check's expected answers came from the Qwen 3.8 side's own earlier outputs (plus shot-list text), which favors Qwen 3.8; no human confirmation yet. Small, internal asset set; assets are not published.

| test | mean score | passed all checks | receipt sha256 (16) |
|---|---|---|---|
| Vision check, 13 stills, effort high (MEASURED ON HDD) | 0.907 | 9 of 13 | d7f6e5f703525724 |
| Multimodal set, still images, effort low | 0.975 | 7 of 8 | 0dc415c2bd4e6b4a |
| Multimodal set, video sent as sampled frames, effort low | 1.0 | 6 of 6 | 0dc415c2bd4e6b4a |
| Multimodal set, video sent as a video part, effort low | 1.0 | 6 of 6 | 0dc415c2bd4e6b4a |
| Multimodal set, effort off: ALL REQUESTS FAILED (HTTP 500, conflicting thinking settings in the test harness request) | 0 | 0 of 20 | a705e1b982ba12df |

## Capability smoke checks (one sample each)

At the time of these checks the router passed neither video parts nor json_schema to Qwen4. Update, later on 2026-12-04: the router now passes json_schema requests through to Qwen4 (our operators' report; no published receipt yet). Video parts are still refused by the router.

| check | result | receipt sha256 (16) |
|---|---|---|
| Video part sent straight to the model server (loopback) | answered; 951 prompt tokens, 1.4 s. Content not graded. | f102818c47c93446 |
| response_format json_schema straight to the model server | valid JSON in the requested shape, 0.4 s. One small schema. | f102818c47c93446 |
| 4 parallel short requests through the router | PASS (4/4 answered, slowest 1.8 s) | cf17a9edb212bfe2 |
| Router checks after the change: model list, health, chat, tool call, 4 parallel, cancellation, embeddings, rerank, second chat model | 10 of 10 PASS | cf17a9edb212bfe2 |

## 60-minute soak, effort low (4-slot server, one request in flight, SSD)

Run before the move to the production card, on the other card with a second model (about 25 GiB) resident; memory figures are the whole device. Not a multi-hour burn-in and not a concurrency test. Our public page also reports 23 hard rule violations in 20 of the 650 answers. Device memory was flat from start to end.

| verdict | seconds | requests | ok | truncated at cap | errors | mean task score | decode tok/s initial -> final window | device temp max C | receipt sha256 (16) |
|---|---|---|---|---|---|---|---|---|---|
| PASS | 3601 | 650 | 594 | 56 | 0 | 0.913 | 196.6 -> 198.6 | 77 | 715107611d544d16, ca65b34192a7db41 |

## Uncached long prompts by storage (same weight files and server flags; effort off)

The SSD 225k, 472k and 951k answers were malformed and scored 0; the HDD 101,747 answer scored 0.9. NOT a byte-identical pair: prompt packs were rebuilt between runs (sizes differ about 10%) and the HDD fresh-server row is the 100k tier while the SSD fresh-server row is the 225k tier. One sample per row. A matched HDD/SSD test was not run, and --lazy-mode off was not tested. Storage state of each row is from the run notes, not from a field in the result file.

| storage / state | prompt tokens (server) | TTFT s | total s | receipt sha256 (16) |
|---|---|---|---|---|
| HDD, fresh server, initial request | 101747 | 990.0 | 1015.3 | 60af6015854a52b5 |
| SSD, page cache evicted, fresh server | 225044 | 43.3 | 52.7 | 60af6015854a52b5 |
| SSD, after one request | 471798 | 109.3 | 120.0 | 60af6015854a52b5 |
| SSD, after two requests | 951073 | 293.1 | 309.6 | 60af6015854a52b5 |
| HDD, warm server | 249173 | 93.7 | 102.5 | 710e1b76fc10413f |
| HDD, warm server | 517219 | 176.9 | 187.3 | 710e1b76fc10413f |
| HDD, warm server | 1030863 | 356.1 | 373.1 | 710e1b76fc10413f |

## Prompt-size sweep up to about 919k tokens (MEASURED ON HDD)

Prompt cache off, unique nonce, one request in flight. Two repeats show a spread, not a confidence interval. Initial and repeat are not averaged. Do not read these as SSD performance.

| tier | prompt tokens | TTFT s, initial | TTFT s, repeat | decode tok/s, initial | decode tok/s, repeat | device temp max C | receipt sha256 (16) |
|---|---|---|---|---|---|---|---|
| 1k | 1053 | 1.0 | 0.5 | 56.2 | 73.3 | 60 | 607f9c94ff0beab9 |
| 32k | 28343 | 120.2 | 5.1 | 44.4 | 51.8 | 67 | 607f9c94ff0beab9 |
| 262k | 238876 | 900.9 | 46.6 | 43.2 | 65.3 | 76 | 607f9c94ff0beab9 |
| 1m | 919410 | 492.8 | 278.1 | 41.2 | 38.0 | 80 | 607f9c94ff0beab9 |

## Needle retrieval, three runs (INCONSISTENT: no curve is drawn or implied)

20 questions per size, one sample per size. Runs disagree widely at the same tier; the cause was not diagnosed. v1 also had an earlier 100k attempt that failed to parse (receipt below in the failure table).

| run | storage | tier | prompt tokens | result | score | receipt sha256 (16) |
|---|---|---|---|---|---|---|
| v1 | HDD, warm | t100k | - | answer was not valid JSON (scored 0) | 0.0 | 710e1b76fc10413f |
| v1 | HDD, warm | t250k | 249173 | file 18/20, quote 13/20 | 0.775 | 710e1b76fc10413f |
| v1 | HDD, warm | t500k | 517219 | file 19/20, quote 10/20 | 0.725 | 710e1b76fc10413f |
| v1 | HDD, warm | m1m | 1030863 | file 19/20, quote 8/20 | 0.675 | 710e1b76fc10413f |
| v2 | 100k on HDD, others on SSD | t100k | 101747 | file 19/20, quote 17/20 | 0.9 | 60af6015854a52b5 |
| v2 | 100k on HDD, others on SSD | t250k | 225044 | answer was not valid JSON (scored 0) | 0.0 | 60af6015854a52b5 |
| v2 | 100k on HDD, others on SSD | t500k | 471798 | answer was not valid JSON (scored 0) | 0.0 | 60af6015854a52b5 |
| v2 | 100k on HDD, others on SSD | m1m | 951073 | answer was not valid JSON (scored 0) | 0.0 | 60af6015854a52b5 |
| v3 | SSD | t100k | 101735 | file 19/20, quote 13/20 | 0.8 | 420f229d9bb2b121 |
| v3 | SSD | t250k | 248955 | file 9/20, quote 6/20 | 0.375 | 420f229d9bb2b121 |
| v3 | SSD | t500k | 522931 | file 18/20, quote 14/20 | 0.8 | 420f229d9bb2b121 |
| v3 | SSD | m1m | - | skipped (context limit) | - | 420f229d9bb2b121 |

## Earlier effort passes, same suite (MEASURED ON HDD; latency and decode columns are superseded by the SSD rerun)

Quality moved between the HDD and SSD passes (high 0.973 -> 0.956, low 0.963 -> 0.975, off 0.930 -> 0.946): single-pass sampling noise. Why latency differed was not isolated to storage alone.

| effort | mean quality | tasks passing all checks | hard violations | p95 total s (HDD) | decode tok/s mean (HDD) | completion tokens | truncated | receipt sha256 (16) |
|---|---|---|---|---|---|---|---|---|
| off | 0.93 | 30 of 49 | 0 | 14.5 | 125.1 | 13512 | 0 | a831aa3f8cd208eb, 4a3ad87067f164c5 |
| low | 0.963 | 39 of 49 | 2 | 54.9 | 104.5 | 51830 | 1 | 8636d5fc04cd8d96, 4a3ad87067f164c5 |
| high | 0.973 | 39 of 49 | 1 | 168.3 | 40.9 | 91476 | 0 | ba275cc89d125f61, 4a3ad87067f164c5 |
| xhigh | 0.922 | 37 of 49 | 0 | 82.3 | 128.9 | 137261 | 5 | 88b5e30255cfeb7a, 4a3ad87067f164c5 |

## Blind pairwise judge, HDD pass at effort high

The judge is a small (9B) local model; a tie-breaker, not a quality measure.

| judged | unparsed | judge preferred Qwen 3.8 | judge preferred Qwen4 | mean judge score Qwen 3.8 / Qwen4 | receipt sha256 (16) |
|---|---|---|---|---|---|
| 21 | 1 | 9 | 12 | 7.36 / 8.12 | 2fc0edebaf688ff9, 9a312714819adf2f |

## Not measured

Matched HDD/SSD benchmark; multi-hour burn-in; long-context needles with a stable result; concurrent long prompts on the production placement over a sustained period; any human quality rating; energy; other quantisations.

## Receipt files

| file | sha256 |
|---|---|
| benchmark/needles-b-mtp-off-v2/results-maxctx-needles-b_mtp.jsonl | 60af6015854a52b5fda04b8d1880e2dca4ac9713bfa7bc98c731e2cafce60b60 |
| benchmark/needles-b-mtp-off-v3/results-maxctx-needles-b_mtp.jsonl | 420f229d9bb2b121d300537ed36d3fdd6d39adcb1525ec790cc5e82ad300f3f4 |
| benchmark/needles-b-mtp-off/results-maxctx-needles-b_mtp.jsonl | 710e1b76fc10413ff86b4a9af809c6019e37d2d040b378150f923feea95bab63 |
| benchmark/needles-b-mtp-off/run1-t100k-invalid-json.jsonl | 8ee0a35f0aff0c3f4d3715a1ecc10d381d662317c32b7beb28c37da343ff615c |
| benchmark/perf-b-mtp/perf-b_mtp.jsonl | 607f9c94ff0beab91b714b5ad497a866a61687d99127472453aab2b85142bfd1 |
| benchmark/results-b-vision-rerun/results-b_mtp.jsonl | d7f6e5f7035257246e7817600ad81eed40d8972b6aa7c2dee43d37e493d0259d |
| benchmark/results-baseline-a/REPORT.md | 3b132c16170a67d0912445d6a21caea98cb8c688f31ea5b151a29a4cd250d277 |
| benchmark/results-e1/REPORT.md | 9a312714819adf2f78fa5f9ef90349a424258b27c5d7bf95732121b608e6615b |
| benchmark/results-e1/judge-a-vs-b_mtp.jsonl | 2fc0edebaf688ff95ebfaedf585019a0c0540bc62c9dbc03be6d3ca4fc8f52fb |
| benchmark/results-effort-curve/REPORT.md | 4a3ad87067f164c599804cdf8e0044878ce7f92803c1196374fd5f725b0774c8 |
| benchmark/results-effort-curve/results-b_high.jsonl | ba275cc89d125f61e7c3f8e17d2320fe34b04f0635ce01ddc000f6bc2ece0bf5 |
| benchmark/results-effort-curve/results-b_low.jsonl | 8636d5fc04cd8d963c13bae95664fcfbb2db52816831e1d93a3841da9202762e |
| benchmark/results-effort-curve/results-b_off.jsonl | a831aa3f8cd208eb51898660ab7e9799ee899323604f9ef075836cc3023479e1 |
| benchmark/results-effort-curve/results-b_xhigh.jsonl | 88b5e30255cfeb7a4ca43048bf75705ef598f29eb02e346b7a3df2ab83d62b1c |
| benchmark/results-nvme/REPORT.md | 5596f0ccc33d1d022a86d4f30f0b205c0dde9655626ceed25c0273b9bde08eae |
| benchmark/results-nvme/results-a.jsonl | ce521f423ee181bbdd2dfd66ea3f5d71429d15356d597055df6098c09afd1199 |
| benchmark/results-nvme/results-b_high.jsonl | 4399d6321f374826a5a2a6879638c330cae7802dc812138ce601f6fe4a2e5683 |
| benchmark/results-nvme/results-b_low.jsonl | 6f07a393d67215568dcce23bc82e2c48a10e8b8445fd7ed57fc674e6560bf07f |
| benchmark/results-nvme/results-b_off.jsonl | 8e11e0a26ab8b7f1022a58ef4df78db493d1babde3d6d58cf1e4a64e3756d5d4 |
| benchmark/soak-b-mtp-low/soak-b_mtp-summary.json | a7f07e305591b7bd367ec106c8097b16773e5331116f67f6d275bbb2e1bb40a7 |
| benchmark/soak-p4-low/soak-b_mtp-summary.json | 715107611d544d16bfe04a9ed5886ed4f32d75eef356fc136da626594db1903a |
| benchmark/soak-p4-low/soak-b_mtp.jsonl | ca65b34192a7db414f6af49ce9b78754a148e41a043efd2b11fd92474e01643c |
| cutover-verify/verify-20261204T203430Z-after-refusal-log.json | cf17a9edb212bfe267046c274cdf65e54f3c98fc3fbd502e0668588f9dd4961b |
| program/capability-probe-20261204.res.json | f102818c47c93446fb7df53d4733aee5f7699704987ef4832e2a68e0b515e27f |
| program/mm-results-low/results-b_mtp.jsonl | 0dc415c2bd4e6b4a8f19b8b87ce16828344a3d72798ec605ec7487cb3fc1fcdf |
| program/mm-results-off/results-b_mtp.jsonl | a705e1b982ba12dfd7a0520f5a6f7edfb503ee3d8097fe6a0bf841bc017cb2da |
