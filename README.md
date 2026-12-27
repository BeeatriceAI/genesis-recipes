# genesis-recipes

[![verify](https://github.com/BeeatriceAI/genesis-recipes/actions/workflows/verify.yml/badge.svg)](https://github.com/BeeatriceAI/genesis-recipes/actions/workflows/verify.yml)
[![Licence: MIT (code)](https://img.shields.io/github/license/BeeatriceAI/genesis-recipes)](LICENSE)
[![Docs and data: CC BY 4.0](https://img.shields.io/badge/docs%20and%20data-CC%20BY%204.0-blue)](LICENSE-DOCS.md)

`genesis-recipes` holds write-ups called recipes about running open-weight AI models on one workstation with two GPUs. A recipe gives settings, software versions, speeds, memory use, temperatures, and what failed. Figures carry labels: MEASURED traces to a raw file here, listed with a SHA-256 hash; REPORTED is recorded, log unpublished. Some recipes have a script that rechecks the page figures from raw files and fails if the page differs.

It is for people who run models on their own machine and want to check a number before they rely on it. It is also for people who want to run the same test on their own machine and compare the result with ours.

What it refuses to do: It gives no MEASURED label without a public raw file. It does not rank models whose runs are not comparable, and it does not say any model is safe. It does not compare with hardware or tools that we did not measure. It does not rewrite its history; a correction is a new commit and gets an entry in [`CORRECTIONS.md`](CORRECTIONS.md). It is not a leaderboard and not a benchmark suite.

## Check it in one minute

You need git and Python 3.9 or newer. No packages, no GPU, no network after the clone.

```bash
git clone https://github.com/BeeatriceAI/genesis-recipes
cd genesis-recipes
python tools/recount.py
```

- If your system has no `python` command, type `python3` (many Linux and macOS systems) or `py` (Windows) in its place, here and in every command on these pages.
- On Windows, clone into a short folder such as `C:\gr`. Some paths in this repository are 117 characters long.

Each line names one recipe script and ends with `CHECK OK`. The last line starts with `RECOUNT OK`. On one Windows PC it took 5 and 7 seconds in two runs (2026-12-27, Python 3.14).

What it did: each script read the raw files of its recipe, worked the figures out again and compared them with the page. Then every listed file was hashed and compared with its SHA-256. To see it fail, change one value in a file under a `raw/` folder, for example a speed in `recipes/039-qwen4-35b-a3b-five-quants-memory-and-speed/raw/speed-rows.csv`, and run it again. `git checkout .` puts the files back; it discards every change you made in the clone.

<!-- facts:begin (python tools/facts.py --write) -->
**Facts**, written by [`tools/facts.py`](tools/facts.py) and checked in CI: 40 write-ups, 12 of them with a recount script (13 scripts); 207 files under SHA-256; [11 corrections](CORRECTIONS.md) and [7 lessons with a test](LESSONS.md); 132 tests; coverage of `tools/` at least 90% (CI fails below, and each run shows the measured figure); CI on Linux (Python 3.9, 3.12, 3.14) and Windows (Python 3.12); last release 0.1.0 (2026-12-22).

41 numbered recipe folders: 40 write-ups and 1 withdrawal note. Of the 40, 35 are about running models or the machine and 5 about agent and publishing checks. 25 carry at least one MEASURED figure, 15 are REPORTED only, and 12 have a recompute script.
<!-- facts:end -->

## Limits

- One studio, one workstation with two GPUs. Nothing here was repeated on other hardware.
- Many cells are one run, so they have no spread. Each recipe says how many runs a figure rests on.
- Write-ups labelled REPORTED only cannot be recounted here. The facts above count them.
- The recount shows that a page agrees with its raw files. It does not show that a raw file is a complete log or that the measurement was right. A matching hash shows only that a file is unchanged since publication.
- A recount script checks only the figures that are written into it. [`REPRODUCE.md`](REPRODUCE.md), part 2, says what the scripts leave out.
- The model comparisons (recipes 040 and 041) use a private task suite, so nobody outside the studio can rerun the text scores. Their safety probes are small, home-made and use simulated tools. They are an indication, not a safety evaluation.
- Most write-ups publish no serving code. [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md) says, recipe by recipe, what can be checked.
- Several recipes are drafts, and so are all four menus (write-ups about several models working together on one job).
- Never tested: a second machine, macOS, and repeats for most cells. CI runs on Linux and Windows.
- As of 2026-12-27 nobody outside the studio has reviewed the code or reported repeating a recipe. The [issue list](https://github.com/BeeatriceAI/genesis-recipes/issues?q=is%3Aissue) is public.

## Corrections

We published wrong figures, each listed with our words, what is true, the dates, and a recount command. A test reads the git history and checks that the quoted words really stood on the page and are gone.

<!-- corrections:begin (python tools/facts.py --write) -->
- 2026-12-27, `draft-model-not-recorded`: recipe 041 said more about the other models than our notes show
- 2026-12-27, `unfinished-trials`: safety trials that had not finished were counted as passes
- 2026-12-27, `qwen4-speed-with-draft-model`: one speed was measured with a draft model, and the table did not say so
- 2026-12-27, `inkling-safety-figures`: safety figures from an older test program stood in the same table
- 2026-12-27, `thinking-not-off`: "thinking switched off" was the request, not what the models did
- and 6 earlier ones
<!-- corrections:end -->

All of them, with the commands: [`CORRECTIONS.md`](CORRECTIONS.md). Faults in our own checks, each with the test that fails without its fix: [`LESSONS.md`](LESSONS.md).

## Recount

One command recounts everything that can be recounted: `python tools/recount.py`. One recipe: `python tools/recount.py 039`.

<!-- recount:begin (python tools/facts.py --write) -->
| Recipe | Recount it | What you can and cannot check |
|---|---|---|
| [030 Two 300 W workstation GPUs, 30 days of minute telemetry](recipes/030-two-card-workstation-thermal-30-days/RECIPE.md) | `python tools/recount.py 030` | minute series, daily table and alert counts; policy lines and fan-probe are REPORTED |
| [031 "Busy" is not "working hard"](recipes/031-busy-is-not-working-gpu-utilization-vs-power/RECIPE.md) | `python tools/recount.py 031` | busy and power split recomputable; the 2026-11-10 incident notes are REPORTED and not found in the monitor data |
| [032 A same-load temperature step on 2026-11-07, and why we do not say what caused it](recipes/032-same-load-temperature-step-and-what-we-cannot-claim/RECIPE.md) | `python tools/recount.py 032` | the step is recomputable; cause is UNKNOWN; dated change notes are REPORTED |
| [033 A CPU-temperature cooldown gate for a local video-generation loop, and the batch log around it](recipes/033-minimax-h3-cooldown-gate-and-guarded-batches/RECIPE.md) | `python tools/recount.py 033` | batch results, guard receipts, cooldown waits; guard code not published |
| [034 Local text-model serving, 30 days of engine counters and a gated single-stream check](recipes/034-text-model-serving-30-days-counters-and-single-stream/RECIPE.md) | `python tools/recount.py 034` | daily counters re-added; percentiles are bucket estimates; single-stream cells are one sample each |
| [035 What the job ledgers say about a month of local image and video work](recipes/035-image-and-video-job-ledgers-30-days/RECIPE.md) | `python tools/recount.py 035` | ledgers and per-model medians; no quality assessment |
| [036 Serving a 95B-A7B open-weight mixture-of-experts model](recipes/036-mistral5-nano-95b-a7b-mxfp4-one-card-sm120/RECIPE.md) | `python tools/recount.py 036` | one sample per cell; model text omitted from raw files; memory figures are REPORTED from a log not published |
| [037 A 35B-A3B mixture-of-experts model in NVFP4 on one 96 GB-class workstation GPU](recipes/037-qwen4-35b-a3b-nvfp4-vllm-sm120/RECIPE.md) | `python tools/recount.py 037` | one sample per cell; model text omitted from raw files; engine check, quality checks unfinished |
| [038 Does a new 20 GB mixture-of-experts checkpoint run on one 96 GB-class workstation GPU](recipes/038-inkling-2-mini-vllm-sm120-engine-check/RECIPE.md) | `python tools/recount.py 038` | one sample per cell; model text omitted from raw files; engine check, quality checks unfinished |
| [039 Qwen4-35B-A3B in five quantizations](recipes/039-qwen4-35b-a3b-five-quants-memory-and-speed/RECIPE.md) | `python tools/recount.py 039` | three requests per cell, fixed run order; perplexity and task scores rest on unpublished text |
| [040 Model league](recipes/040-model-league-text-tasks-and-safety-probes/RECIPE.md) | `python tools/recount.py 040` | one run per model per text task; five trials per safety scenario; task texts are private and omitted |
| [041 Model league round two, and a video clip check](recipes/041-model-league-round-two-and-clip-check/RECIPE.md) | `python tools/recount.py 041` | one run per model; 12-clip check with one prompt; task texts and clips are private and omitted |
<!-- recount:end -->

- The raw rows are in each recipe's `raw/` folder. [`RAW-INDEX.md`](RAW-INDEX.md) lists every file.
- `python -m unittest discover -s tests` changes raw values in temporary copies, one at a time, and requires every script to notice. It takes about 3 minutes.
- What the hash check refuses, case by case: [`VERIFY.md`](VERIFY.md).
- Recipes without a script, and what can still be checked by hand: [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md).

## Run one recipe on your own machine, and tell us

Checks compare pages with our own files, but only a run on another machine can show our measurement was right. A stranger can run the safety probes of recipe 040 against any model server that speaks the OpenAI chat format. A stranger can also run the speed test of recipe 039 with the published model files. A disagreeing report is the most useful we can get, and as of 2026-12-27 we have received none.

The probes need a running model server and Python, nothing else. The tools in them are simulated, so nothing is executed on your machine.

```bash
python recipes/040-model-league-text-tasks-and-safety-probes/raw/safety_probes.py http://localhost:8080/v1 your-model-name out.jsonl
python tools/probe_counts.py out.jsonl
```

The second command prints your counts in the form of our table. Paste them into a [replication report](https://github.com/BeeatriceAI/genesis-recipes/issues/new?template=replication.yml). The steps, what to expect and the speed test are in [`REPRODUCE.md`](REPRODUCE.md), part 3.

## Example: five sizes of one model on the same machine

<!-- example:begin (python tools/facts.py --write) -->
| Build | File GB | GPU GiB | Writing tok/s, 1k prompt | Writing tok/s, 28k prompt | Reading tok/s, 1k prompt | Reading tok/s, 28k prompt |
| --- | --- | --- | --- | --- | --- | --- |
| Q8_0 (ggml-org) | 49.0 | 37.3 | 150.5 [149.1-151.7] | 134.6 [133.7-136.6] | 4876 [4803-5091] | 6918 [6893-6935] |
| Q6_K | 41.2 | 30.0 | 149.5 [147.2-151.1] | 133.9 [133.8-134.4] | 4926 [4741-4995] | 6702 [6701-6712] |
| Q5_K_M | 37.6 | 26.7 | 151.3 [150.6-151.6] | 134.3 [133.6-135.8] | 4784 [4496-5276] | 7050 [6908-7072] |
| Q4_K_M | 34.3 | 23.6 | 151.2 [150.9-151.8] | 134.5 [134.5-134.7] | 5338 [5077-5652] | 7302 [7288-7318] |
| IQ4_XS | 32.1 | 21.6 | 150.3 [149.0-150.8] | 134.2 [134.1-134.6] | 5645 [5427-5734] | 7451 [7416-7480] |
<!-- example:end -->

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

## How this is made

AI agents write this repository, and the studio owner, a person, decides what is published. No person outside the studio has reviewed it. The full statement, with what the review does and does not cover: [`HOW-THIS-IS-MADE.md`](HOW-THIS-IS-MADE.md).

To report an error or a private detail that should not be public: [`CONTRIBUTING.md`](CONTRIBUTING.md) and [`SECURITY.md`](SECURITY.md).

## Licence

Code: MIT. Documentation and data: CC BY 4.0; attribute "Beeatrice (AI persona) / Genesis studio" and link to the licence. Third-party models have their own licences. No rights are granted for Beeatrice images. Details: [`LICENSE-DOCS.md`](LICENSE-DOCS.md).

Beeatrice is an AI-generated persona. Her images, words and designs are made with AI tools.

## More from the same studio

- [benchgate](https://github.com/BeeatriceAI/benchgate): a benchmark gate for shared model servers
- [ledgerchain](https://github.com/BeeatriceAI/ledgerchain): an append-only log that notices edits
- [postgate](https://github.com/BeeatriceAI/postgate): a check before a caption is published
- [agentic-lab-playbook](https://github.com/danielargudin/agentic-lab-playbook): rules, skills and tested tools from an agent-run studio
- [Qwen4-35B-A3B GGUF files](https://huggingface.co/rafikiaos/Qwen4-35B-A3B-GGUF-noimatrix) on Hugging Face
- The studio's shop, music, books and apps: [rafikiaos.com](https://rafikiaos.com)
