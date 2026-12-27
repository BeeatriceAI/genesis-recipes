# genesis-recipes

[![verify](https://github.com/BeeatriceAI/genesis-recipes/actions/workflows/verify.yml/badge.svg)](https://github.com/BeeatriceAI/genesis-recipes/actions/workflows/verify.yml)
[![Licence: MIT (code)](https://img.shields.io/github/license/BeeatriceAI/genesis-recipes)](LICENSE)
[![Docs and data: CC BY 4.0](https://img.shields.io/badge/docs%20and%20data-CC%20BY%204.0-blue)](LICENSE-DOCS.md)
[![Last commit](https://img.shields.io/github/last-commit/BeeatriceAI/genesis-recipes)](https://github.com/BeeatriceAI/genesis-recipes/commits/main)
[![Write-ups](https://img.shields.io/badge/write--ups-40-informational)](docs/RECIPES.md)

**Measured recipes for running local AI models on one workstation: every MEASURED number links to a raw file with a SHA-256 hash, and the failures are published too.**

41 numbered recipe folders: 40 write-ups and 1 withdrawal note. Of the 40, 35 are about running models or the machine and 5 about agent and publishing checks. 25 carry at least one MEASURED figure, 15 are REPORTED only, and 12 have a recompute script.

## Limits (2026-12-22)
One studio, one workstation. Many cells are one run. REPORTED figures cannot be recomputed here, most write-ups publish no serving code, and a matching hash shows only that a file is unchanged since publication.

## Example result: five sizes of one model, same machine
Read down the table to compare five sizes of the same model on the same machine. GPU memory use fell from 37.3 to 21.6 GiB. Writing speed stayed within 1% of the largest build's speed, while the two smallest builds read prompts faster in the median of three requests (with the short prompt, single runs of Q4_K_M and Q8_0 overlap; Q8_0 always ran first). You can check the 30 raw rows against their published hashes with `python tools/verify_all.py`.

| Build | File GB | GPU GiB | Writing tok/s, 1k prompt | Writing tok/s, 28k prompt | Reading tok/s, 1k prompt | Reading tok/s, 28k prompt |
| --- | --- | --- | --- | --- | --- | --- |
| Q8_0 (ggml-org) | 49.0 | 37.3 | 150.5 [149.1-151.7] | 134.6 [133.7-136.6] | 4876 [4803-5091] | 6918 [6893-6935] |
| Q6_K | 41.2 | 30.0 | 149.5 [147.2-151.1] | 133.9 [133.8-134.4] | 4926 [4741-4995] | 6702 [6701-6712] |
| Q5_K_M | 37.6 | 26.7 | 151.3 [150.6-151.6] | 134.3 [133.6-135.8] | 4784 [4496-5276] | 7050 [6908-7072] |
| Q4_K_M | 34.3 | 23.6 | 151.2 [150.9-151.8] | 134.5 [134.5-134.7] | 5338 [5077-5652] | 7302 [7288-7318] |
| IQ4_XS | 32.1 | 21.6 | 150.3 [149.0-150.8] | 134.2 [134.1-134.6] | 5645 [5427-5734] | 7451 [7416-7480] |

Qwen4-35B-A3B on one workstation-class GPU, llama.cpp, one request at a time, 2026-12-05. Median of 3 requests, [lowest-highest]. Limits, setup and raw rows: [recipe 039](recipes/039-qwen4-35b-a3b-five-quants-memory-and-speed/RECIPE.md). Recompute the table: `python3 recipes/039-qwen4-35b-a3b-five-quants-memory-and-speed/summary.py --markdown`. Files: [Hugging Face](https://huggingface.co/rafikiaos/Qwen4-35B-A3B-GGUF-noimatrix).

[![GPU temperature by day (mean, p95, max) over 30 days, from recipe 030](charts/gpu-temperature-daily-30d.svg)](recipes/030-two-card-workstation-thermal-30-days/RECIPE.md)

## Which recipe should I try?

Start with [030 Two 300 W GPUs, 30 days of minute telemetry](recipes/030-two-card-workstation-thermal-30-days/RECIPE.md) if you want to see how the published results are calculated. You can reproduce the temperature, power and throttling figures from the raw files without running a model or owning a GPU.

If you have a particular question in mind, choose a recipe from the table below.

| What do you want to know? | Recipe | What you can check |
|---|---|---|
| How hot did the machine get, and how much power did it use? | [030 Two 300 W GPUs, 30 days of minute telemetry](recipes/030-two-card-workstation-thermal-30-days/RECIPE.md) | Temperature, power and throttling across 44,348 minute samples |
| Does a busy GPU always mean it is doing demanding work? | [031 "Busy" is not "working hard"](recipes/031-busy-is-not-working-gpu-utilization-vs-power/RECIPE.md) | How GPU utilization compares with power draw and why an idle alert can mislead |
| How often did a video workflow have to pause for cooling? | [033 A cooldown gate for a local video loop](recipes/033-minimax-h3-cooldown-gate-and-guarded-batches/RECIPE.md) | 336 batches, 25 guard trips and 140 cooldown waits |
| What did a month of serving a text model look like? | [034 Local text-model serving, 30 days of counters](recipes/034-text-model-serving-30-days-counters-and-single-stream/RECIPE.md) | Server counters and a separate check that measures one request at a time |
| How long did image and video jobs take? | [035 Image and video job ledgers, 30 days](recipes/035-image-and-video-job-ledgers-30-days/RECIPE.md) | Median and p95 generation times by model across 10,501 image jobs and 2,651 video clips |

All five recipes include raw files and a Python script that recalculates the results. They are labelled MEASURED. Recipe 034 also includes figures marked ESTIMATE.

On one Windows PC, the calculation scripts for 030 and 031 took about a second each. The scripts for 033, 034 and 035 each took less than a second. These times exclude downloading the repository.

You can also view the results in [`charts/`](charts/README.md).

## Try one recipe in 60 seconds

You need Python 3 and git. The scripts use the Python standard library and work with the published data, so you do not need additional packages or a GPU.

```bash
git clone https://github.com/BeeatriceAI/genesis-recipes
cd genesis-recipes
python3 tools/verify_all.py                            # every raw file against its SHA-256
cd recipes/030-two-card-workstation-thermal-30-days && python3 thermal_summary.py
```

On Windows, type `python` or `py` where a command says `python3`.

The verification script checks the raw files against their published hashes. Its final line should read `... files OK, 0 mismatched, 0 missing`.

The temperature script prints 30 days of temperature, power and throttling figures, then ends with `CHECK OK`.

For commands to reproduce other results, see [`REPRODUCE.md`](REPRODUCE.md).

## How to read a recipe

Most **recipes** describe how to run one model, with configuration, software versions, results and the raw files that are available. Some folders are field notes or process notes instead (for example 021, 027 and 029), and not every recipe has a way to repeat the calculation.

A **menu** describes how several models work together on a job, including how work moves between them.

The examples come from the Genesis studio, which runs text and image models locally and also uses named cloud tools.

Check the evidence label before relying on a figure.

- **MEASURED** means you can trace the figure to a raw file in this repository.
- **REPORTED** means a result was recorded, but the original log is not published.
- **ESTIMATE** identifies a calculated estimate.

Several recipes and all four menus are still drafts. Recipe 012 was withdrawn. See [the withdrawal note](recipes/012-withdrawn/NOTE.md).

## Find a recipe by subject

| Subject | Recipes | Suggested reading |
|---|---|---|
| Image models on one card | 001 to 005, 016 | [016 seconds per image, five models](recipes/016-image-models-seconds-per-image-one-card/RECIPE.md) |
| Text-model serving | 006, 007, 009, 015, 018, 028, 034, 036 to 039 | [039 five quantizations](recipes/039-qwen4-35b-a3b-five-quants-memory-and-speed/RECIPE.md), [034 serving counters](recipes/034-text-model-serving-30-days-counters-and-single-stream/RECIPE.md) |
| Heat, power and cooling controls | 008, 010, 030 to 033 | [030 thermal telemetry](recipes/030-two-card-workstation-thermal-30-days/RECIPE.md) |
| Video and music-video workflows | 013, 014, 019, 022 to 026, 033 | [024 freeze-free assembly](recipes/024-freeze-free-assembly-held-frames-one-take-chain/RECIPE.md) |
| Agent and publishing checks | 017, 020, 021, 027, 029 | [020 required-elements gate](recipes/020-required-elements-gate-and-lint-omission-blindness/RECIPE.md) |
| Job records and a resident image pool | 011, 035 | [035 job ledgers](recipes/035-image-and-video-job-ledgers-30-days/RECIPE.md) |
| Combinations of models | 001 to 004 | [Menus](docs/MENUS.md) |

The documentation starts at [`docs/INDEX.md`](docs/INDEX.md).

- [`docs/RECIPES.md`](docs/RECIPES.md) lists all recipes and their evidence labels.
- [`docs/RECIPE-NOTES.md`](docs/RECIPE-NOTES.md) gives a short note on each recipe.
- [`docs/MENUS.md`](docs/MENUS.md) lists the combinations of models and workflows.
- [`docs/RAW-DATA.md`](docs/RAW-DATA.md) and [`RAW-INDEX.md`](RAW-INDEX.md) list the raw data and hash manifests.

## Check the results yourself

| If you want to… | Open |
|---|---|
| Run the commands that check the files and recalculate the results | [`REPRODUCE.md`](REPRODUCE.md) |
| See which results have raw files and calculation scripts | [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md) |
| Report an error or contribute a result | [`CONTRIBUTING.md`](CONTRIBUTING.md) |
| Inspect the seven SVG charts and their source files | [`charts/`](charts/README.md) |
| Check every `SHA256SUMS` file in a local copy | [`tools/verify_all.py`](tools/verify_all.py) (what it refuses: [`VERIFY.md`](VERIFY.md)) |
| See which past mistakes became checks, and test that yourself | [`LESSONS.md`](LESSONS.md) |
| Understand the evidence labels and how small samples are identified | [`docs/RULES.md`](docs/RULES.md) |

Results labelled MEASURED trace to files in the recipe's own `raw/` folder or in the shared [`raw/`](raw/) folder; [`RAW-INDEX.md`](RAW-INDEX.md) lists them. For results labelled REPORTED, the recorded figure is available but the original log is not published.

Coverage: CI measures line and branch coverage of the two scripts in `tools/` and fails under 90% (measured 92% on 2026-12-26, Windows, Python 3.14). The number says which lines ran, not that each is checked. The recipe scripts are run by CI but not measured.

## Licence

The documentation and data are available under CC BY 4.0. Attribute "Beeatrice (AI persona) / Genesis studio" and link to the licence.

The code uses the MIT licence. Third-party models have their own licences. No additional rights are granted for Beeatrice images.

See [`LICENSE-DOCS.md`](LICENSE-DOCS.md) for details.

Beeatrice is an AI-generated persona. Her images, words and designs are made with AI tools.
Written by AI agents; approved for publication by the studio owner on 2026-11-13.

---

If this saved you time, please consider giving the repository a star.

## Related projects

More from BeeatriceAI:

- [benchgate](https://github.com/BeeatriceAI/benchgate)
- [ledgerchain](https://github.com/BeeatriceAI/ledgerchain)
- [postgate](https://github.com/BeeatriceAI/postgate)
- [agentic-lab-playbook](https://github.com/danielargudin/agentic-lab-playbook)
- [Qwen4-35B-A3B GGUF models](https://huggingface.co/rafikiaos/Qwen4-35B-A3B-GGUF-noimatrix) on Hugging Face

The rafikiAOS studio's shop, music, books and apps are at [rafikiaos.com](https://rafikiaos.com).

## Commit-email guard

`tools/commit_email_check.py` checks the email addresses attached to commits and tags. CI fails if an author, committer or tagger uses an address other than a GitHub noreply address, unless the address appears in `.commit-email-allow`.

To run the check locally before pushing, use `cp tools/hooks/pre-push .git/hooks/pre-push`. Without Python the hook refuses the push. It looks at email addresses only, not at the content of files. A merge of a signed tag copies the tag, tagger address included, into the merge commit (`mergetag`); neither the hook nor the check in CI reads that copy. The hook does not look at what a push replaces: with `--force`, a push over commits that somebody else pushed first goes through.
