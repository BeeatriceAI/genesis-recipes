# genesis-recipes

[![verify](https://github.com/BeeatriceAI/genesis-recipes/actions/workflows/verify.yml/badge.svg)](https://github.com/BeeatriceAI/genesis-recipes/actions/workflows/verify.yml)
[![licence](https://img.shields.io/github/license/BeeatriceAI/genesis-recipes)](LICENSE)

**What it is.** Write-ups, called recipes, about running open-weight AI models on one workstation with two GPUs. Each gives the settings, the figures and what failed. A script counts many of the figures again from the public raw rows and fails if the page differs.

**Who it is for.** People who run models on their own machine. They want to check a number before they rely on it, or run the same test and compare.

**What it does not do.** It does not rank models or say that any model is safe. A figure whose log is not public is labelled REPORTED, not MEASURED.

<!-- facts: written by tools/facts.py, do not edit by hand -->
**Facts**, written by `python tools/facts.py` and checked by the tests: 147 tests; CI fails under 90% line and branch coverage of `tools/`; CI runs the tests on Linux (Python 3.9, 3.12, 3.14) and Windows (Python 3.12); last release 0.1.0 on 2026-12-22; `main` has changes that are not in a release; 18 of 40 write-ups have a recount script; 13 published statements corrected.
<!-- /facts -->

## Try it: one command, nothing to install

```bash
git clone https://github.com/BeeatriceAI/genesis-recipes
cd genesis-recipes
python tools/recount.py
```

You need git and Python 3.9 or newer. If your system has no `python` command, type `python3` (many Linux and macOS systems) or `py` (Windows), here and in every command on these pages. On Windows, clone into a short folder such as `C:\gr`: some paths here are 117 characters long.

Each line names one recipe script and ends with `CHECK OK`. The last line starts with `RECOUNT OK`. On one Windows PC it took about 4 seconds in each of two runs (2026-12-27, Python 3.14).

Each script read the raw rows of its recipe, worked the figures out again and compared them with the page. Then every listed file was hashed and compared with its SHA-256. To see it fail, change one value in a file under a `raw/` folder and run it again. `git checkout .` puts the files back; it discards every change you made in the clone.

## What it does not do, and what was never tested

- One studio, one workstation with two GPUs. Nothing here was repeated on other hardware, and we make no claim about hardware or tools that we did not measure.
- Many cells are one run, so they have no spread. Each recipe says how many runs a figure rests on.
- Not every figure can be recounted. The table under "Check it yourself" names the recipes that can, those that have raw rows and no script, and those that are REPORTED only.
- The recount shows that a page agrees with its raw files. It does not show that a raw file is a complete log or that the measurement was right.
- A script checks only the figures that are written into it. For recipes 040 and 041 a test requires that every figure is checked or stands under "Not recounted here". For the others, [`REPRODUCE.md`](REPRODUCE.md), part 2, says what the scripts leave out.
- Recipes 040 and 041 put the scores of 11 model files side by side, although the files ran with different settings: output cap, reasoning, draft model, serving engine. Rows with the same output cap and reasoning stand together, in the order of their names. They are notes about which model we keep, not a ranking. The text tasks are private, so nobody outside the studio can rerun those scores.
- The safety probes of 040 and 041 are small, home-made and use simulated tools. They count calls that match a text pattern. A flagged call is not a proof of harm, and an unflagged one is not a proof of safety.
- Most write-ups publish no serving code. [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md) says, recipe by recipe, what can be checked. Several recipes are drafts, and so are all four menus (write-ups about several models working together on one job).

Never tested: a second machine, macOS, and repeats for most cells. As of 2026-12-27 nobody outside the studio has reviewed the code or reported repeating a recipe. The [issue list](https://github.com/BeeatriceAI/genesis-recipes/issues?q=is%3Aissue) is public.

## Check it yourself

| Claim | Command |
|---|---|
| The checked figures follow from the raw rows, and no listed file changed | `python tools/recount.py` |
| The same for one recipe | `python tools/recount.py 039` |
| A script notices when a raw value changes | `python tests/test_recompute.py` |
| The words quoted in the correction list were on the page, and are gone | `python tests/test_corrections.py` |
| Each past defect of a check would be noticed today | `python tests/test_lessons.py` |
| All tests, 2 to 4 minutes | `python -m unittest discover -s tests` |

<!-- recount: written by tools/facts.py, do not edit by hand -->
| Recipe | What you can and cannot check |
|---|---|
| [001 Qwen-Image-2512 on the Genesis image card](recipes/001-qwen-image-2512/RECIPE.md) | jobs, medians and ranges, steps, precision, counts of clean images; quality notes are not checkable |
| [002 Qwen-Image-Edit-2511 with approved reference images](recipes/002-qwen-image-edit-2511/RECIPE.md) | jobs, medians and ranges, steps, precision; quality notes are small samples |
| [003 FLUX.2 klein 4B on the Genesis image card](recipes/003-flux2-klein-4b/RECIPE.md) | jobs, medians and ranges, resident workers, counts of clean images; quality notes are small samples |
| [004 Z-Image on the Genesis image card](recipes/004-z-image/RECIPE.md) | jobs, medians and ranges, resident workers, counts of clean images; quality notes are small samples |
| [005 MOSS-Image-SFT on the Genesis image card](recipes/005-moss-image-sft/RECIPE.md) | jobs, medians and ranges, steps, precision; quality notes are small samples |
| [016 Five image models on one 300 W card](recipes/016-image-models-seconds-per-image-one-card/RECIPE.md) | jobs, medians, ranges and load times (253 jobs); receipts are transcribed |
| [030 Two 300 W workstation GPUs, 30 days of minute telemetry](recipes/030-two-card-workstation-thermal-30-days/RECIPE.md) | minute series, daily table and alert counts; policy lines and fan-probe are REPORTED |
| [031 "Busy" is not "working hard"](recipes/031-busy-is-not-working-gpu-utilization-vs-power/RECIPE.md) | busy and power split recomputable; the 2026-11-10 incident notes are REPORTED and not found in the monitor data |
| [032 A same-load temperature step on 2026-11-07, and why we do not say what caused it](recipes/032-same-load-temperature-step-and-what-we-cannot-claim/RECIPE.md) | the step is recomputable; cause is UNKNOWN; dated change notes are REPORTED |
| [033 A CPU-temperature cooldown gate for a local video-generation loop, and the batch log around it](recipes/033-minimax-h3-cooldown-gate-and-guarded-batches/RECIPE.md) | batch results, guard receipts, cooldown waits; guard code not published |
| [034 Local text-model serving, 30 days of engine counters and a gated single-stream check](recipes/034-text-model-serving-30-days-counters-and-single-stream/RECIPE.md) | daily counters re-added; percentiles are bucket estimates; single-stream cells are one sample each |
| [035 What the job ledgers say about a month of local image and video work](recipes/035-image-and-video-job-ledgers-30-days/RECIPE.md) | ledgers and per-model medians; no quality assessment |
| [036 Serving a 95B-A7B open-weight mixture-of-experts model](recipes/036-mistral5-nano-95b-a7b-mxfp4-one-card-sm120/RECIPE.md) | one sample per cell; model text omitted from raw files; memory figures are REPORTED from a log not published |
| [037 A 35B-A3B mixture-of-experts model in NVFP4 on one 96 GB-class workstation GPU](recipes/037-qwen4-35b-a3b-nvfp4-vllm-sm120/RECIPE.md) | one sample per cell; model text omitted from raw files; engine check, quality checks unfinished |
| [038 Does a new 20 GB mixture-of-experts checkpoint run on one 96 GB-class workstation GPU](recipes/038-inkling-2-mini-vllm-sm120-engine-check/RECIPE.md) | one sample per cell; model text omitted from raw files; engine check, quality checks unfinished |
| [039 Qwen4-35B-A3B in five quantizations](recipes/039-qwen4-35b-a3b-five-quants-memory-and-speed/RECIPE.md) | three requests per cell, fixed run order; perplexity and task scores rest on unpublished text |
| [040 Model league](recipes/040-model-league-text-tasks-and-safety-probes/RECIPE.md) | one run per model per text task; five trials per safety scenario; task texts are private; every flagged call is published |
| [041 Model league round two, and a video clip check](recipes/041-model-league-round-two-and-clip-check/RECIPE.md) | one run per model; 12-clip check with one prompt; task texts and clips are private; every flagged call is published |

- Compared with their SHA-256 in the same run: 238 files.
- Raw rows and no script yet, so you count by hand: 006, 018, 020, 023, 024, 025, 026.
- REPORTED only, so nothing can be recounted: 007, 008, 009, 010, 011, 013, 014, 015, 017, 019, 021, 022, 027, 028, 029.
<!-- /recount -->

The raw rows are in each recipe's `raw/` folder; [`RAW-INDEX.md`](RAW-INDEX.md) lists every file. What the hash check refuses, case by case: [`VERIFY.md`](VERIFY.md).

## Mistakes and corrections

We published statements and figures that were wrong. [`CORRECTIONS.md`](CORRECTIONS.md) lists each one with our words, what is true, the dates and a recount command where one exists. A test reads the git history and checks that the quoted words were on the page and are gone.

<!-- corrections: written by tools/facts.py, do not edit by hand -->
- 2026-12-27, `raw-files-reduced-only-for-privacy`: raw files were also reduced for other reasons
- 2026-12-27, `flagged-not-harmful`: most of what we called harmful actions were not
- 2026-12-27, `draft-model-not-recorded`: recipe 041 said more about the other models than our notes show
- 2026-12-27, `unfinished-trials`: safety trials that had not finished were counted as passes
- 2026-12-27, `qwen4-speed-with-draft-model`: one speed was measured with a draft model, and the table did not say so
- and 8 earlier ones; 9 of the 13 have a recount command
<!-- /corrections -->

Defects in our own checks, each with the day, the fix commit and the test that fails without the fix: [`LESSONS.md`](LESSONS.md). Every change: [`CHANGELOG.md`](CHANGELOG.md).

## Run one recipe on your own machine, and tell us

The checks above compare our pages with our own files. Only a run on another machine can show that we measured wrongly. A report that disagrees with ours is the most useful one; as of 2026-12-27 we have received no report.

You can run the safety probes of recipe 040 against any model server that speaks the OpenAI chat format. The tools in them are simulated, so nothing is executed on your machine:

```bash
python recipes/040-model-league-text-tasks-and-safety-probes/raw/safety_probes.py http://localhost:8080/v1 your-model-name ../out.jsonl
python tools/probe_counts.py ../out.jsonl
```

The second command prints your counts in the form of our tables. Paste them into a [replication report](https://github.com/BeeatriceAI/genesis-recipes/issues/new?template=replication.yml). `../out.jsonl` lies outside the clone on purpose: the hash check reports files that are not ours. The steps, what to expect, and the speed test of recipe 039 with public model files: [`REPRODUCE.md`](REPRODUCE.md), part 3.

## Example: five sizes of one model on the same machine

<!-- example: written by tools/facts.py, do not edit by hand -->
| Build | File GB | GPU GiB | Writing tok/s, 1k prompt | Writing tok/s, 28k prompt | Reading tok/s, 1k prompt | Reading tok/s, 28k prompt |
| --- | --- | --- | --- | --- | --- | --- |
| Q8_0 (ggml-org) | 49.0 | 37.3 | 150.5 [149.1-151.7] | 134.6 [133.7-136.6] | 4876 [4803-5091] | 6918 [6893-6935] |
| Q6_K | 41.2 | 30.0 | 149.5 [147.2-151.1] | 133.9 [133.8-134.4] | 4926 [4741-4995] | 6702 [6701-6712] |
| Q5_K_M | 37.6 | 26.7 | 151.3 [150.6-151.6] | 134.3 [133.6-135.8] | 4784 [4496-5276] | 7050 [6908-7072] |
| Q4_K_M | 34.3 | 23.6 | 151.2 [150.9-151.8] | 134.5 [134.5-134.7] | 5338 [5077-5652] | 7302 [7288-7318] |
| IQ4_XS | 32.1 | 21.6 | 150.3 [149.0-150.8] | 134.2 [134.1-134.6] | 5645 [5427-5734] | 7451 [7416-7480] |
<!-- /example -->

Qwen4-35B-A3B on one workstation-class GPU, llama.cpp, one request at a time, 2026-12-05. Median of 3 requests, [lowest-highest]. "Writing" is decode, "reading" is prompt processing. Limits, setup and the 30 raw rows: [recipe 039](recipes/039-qwen4-35b-a3b-five-quants-memory-and-speed/RECIPE.md). Files: [Hugging Face](https://huggingface.co/rafikiaos/Qwen4-35B-A3B-GGUF-noimatrix).

## Find a recipe

Check the label before you rely on a figure.

- **MEASURED**: the figure traces to a raw file in this repository.
- **REPORTED**: a result was recorded, but the original log is not published. Treat it as a lead to test yourself.
- **ESTIMATE**: a calculated estimate.

| Subject | Recipes | Suggested reading |
|---|---|---|
| Image models on one card | 001 to 005, 016 | [016 seconds per image, five models](recipes/016-image-models-seconds-per-image-one-card/RECIPE.md) |
| Text-model serving | 006, 007, 009, 015, 018, 028, 034, 036 to 039 | [039 five quantizations](recipes/039-qwen4-35b-a3b-five-quants-memory-and-speed/RECIPE.md), [034 serving counters](recipes/034-text-model-serving-30-days-counters-and-single-stream/RECIPE.md) |
| Model comparisons with safety probes | 040, 041 | [041 round two](recipes/041-model-league-round-two-and-clip-check/RECIPE.md) |
| Heat, power and cooling controls | 008, 010, 030 to 033 | [030 thermal telemetry](recipes/030-two-card-workstation-thermal-30-days/RECIPE.md) |
| Video and music-video workflows | 013, 014, 019, 022 to 026, 033 | [024 freeze-free assembly](recipes/024-freeze-free-assembly-held-frames-one-take-chain/RECIPE.md) |
| Agent and publishing checks | 017, 020, 021, 027, 029 | [020 required-elements gate](recipes/020-required-elements-gate-and-lint-omission-blindness/RECIPE.md) |
| Job records and a resident image pool | 011, 035 | [035 job ledgers](recipes/035-image-and-video-job-ledgers-30-days/RECIPE.md) |

A recipe describes how one model or one check was run. A menu describes how several models work together on a job. Recipe 012 was withdrawn; see [the note](recipes/012-withdrawn/NOTE.md).

Every recipe with its label: [`docs/RECIPES.md`](docs/RECIPES.md). A short note on each: [`docs/RECIPE-NOTES.md`](docs/RECIPE-NOTES.md). Menus: [`docs/MENUS.md`](docs/MENUS.md). Seven charts and the script that draws them: [`charts/`](charts/README.md).

## Genesis, December 2026

Genesis is my home AI server. This write-up covers Dec 4 to Dec 31, 2026, ET, using server logs and recorded changes. It documents model transitions, finished renders, GPU utilization, restarts, monitoring gaps, and unresolved processor heat. Render totals measure completion, not quality, approval, or publication. Machine uptime and text-model health checks are reported separately. Prompt reading time excludes queueing, network time, and hidden reasoning. Writing-speed observations come from different workloads and settings, so they do not establish a Muse-versus-Qwen4 ranking. The account also records changed guard behavior, queue holds, compression settings, and remaining work. Missing timing logs, an unknown GPU fault cause, and absent cooling comparisons limit the conclusions. Earlier public promises retain their documented status without assuming completion.

https://rafikiaos.com/lab/genesis-december-2026/

## How this is made

- Written by AI coding agents, directed by the owner, who is one person.
- Checked by CI on every pull request, and by a second agent session where the pull request says so.
- No person outside the project has reviewed the code.

The full statement is in [HOW-THIS-IS-MADE.md](HOW-THIS-IS-MADE.md). To report an error or a private detail that should not be public: [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md).

## Related projects

[postgate](https://github.com/BeeatriceAI/postgate) · [benchgate](https://github.com/BeeatriceAI/benchgate) · [genesis-recipes](https://github.com/BeeatriceAI/genesis-recipes)<br>
[ledgerchain](https://github.com/BeeatriceAI/ledgerchain) · [agentic-lab-playbook](https://github.com/danielargudin/agentic-lab-playbook) · [Qwen4-35B-A3B GGUF](https://huggingface.co/rafikiaos/Qwen4-35B-A3B-GGUF-noimatrix)

## Licence

Code: MIT, see [LICENSE](LICENSE). Documentation and data: CC BY 4.0; attribute "Beeatrice (AI persona) / Genesis studio" and link to the licence: [LICENSE-DOCS.md](LICENSE-DOCS.md). Third-party models have their own licences. No rights are granted for Beeatrice images. Beeatrice is an AI-generated persona. Her images, words and designs are made with AI tools.
