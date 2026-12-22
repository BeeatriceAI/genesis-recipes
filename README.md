# genesis-recipes

[![verify](https://github.com/BeeatriceAI/genesis-recipes/actions/workflows/verify.yml/badge.svg)](https://github.com/BeeatriceAI/genesis-recipes/actions/workflows/verify.yml)
[![Licence: MIT (code)](https://img.shields.io/github/license/BeeatriceAI/genesis-recipes)](LICENSE)
[![Docs and data: CC BY 4.0](https://img.shields.io/badge/docs%20and%20data-CC%20BY%204.0-blue)](LICENSE-DOCS.md)
[![Last commit](https://img.shields.io/github/last-commit/BeeatriceAI/genesis-recipes)](https://github.com/BeeatriceAI/genesis-recipes/commits/main)
[![Recipes](https://img.shields.io/badge/recipes-38-informational)](docs/RECIPES.md)

**Measured recipes for running local AI models on one workstation: every MEASURED number links to a raw file with a SHA-256 hash, and the failures are published too.**

## Example result: five sizes of one model, same machine
<!-- PROSE:genesis-recipes-1 -->

| Build | File GB | GPU GiB | Writing tok/s, 1k prompt | Writing tok/s, 28k prompt | Reading tok/s, 1k prompt | Reading tok/s, 28k prompt |
| --- | --- | --- | --- | --- | --- | --- |
| Q8_0 (ggml-org) | 49.0 | 37.3 | 150.5 [149.1-151.7] | 134.6 [133.7-136.6] | 4876 [4803-5091] | 6918 [6893-6935] |
| Q6_K | 41.2 | 30.0 | 149.5 [147.2-151.1] | 133.9 [133.8-134.4] | 4926 [4741-4995] | 6702 [6701-6712] |
| Q5_K_M | 37.6 | 26.7 | 151.3 [150.6-151.6] | 134.3 [133.6-135.8] | 4784 [4496-5276] | 7050 [6908-7072] |
| Q4_K_M | 34.3 | 23.6 | 151.2 [150.9-151.8] | 134.5 [134.5-134.7] | 5338 [5077-5652] | 7302 [7288-7318] |
| IQ4_XS | 32.1 | 21.6 | 150.3 [149.0-150.8] | 134.2 [134.1-134.6] | 5645 [5427-5734] | 7451 [7416-7480] |

Qwen4-35B-A3B on one workstation-class GPU, llama.cpp, one request at a time, 2026-12-05. Median of 3 requests, [lowest-highest]. Limits, setup and raw rows: [recipe 039](recipes/039-qwen4-35b-a3b-five-quants-memory-and-speed/RECIPE.md). Recompute the table: `python3 recipes/039-qwen4-35b-a3b-five-quants-memory-and-speed/summary.py --markdown`. Files: [Hugging Face](https://huggingface.co/rafikiaos/Qwen4-35B-A3B-GGUF-noimatrix).

[![GPU temperature by day (mean, p95, max) over 30 days, from recipe 030](charts/gpu-temperature-daily-30d.svg)](recipes/030-two-card-workstation-thermal-30-days/RECIPE.md)

> **Work in progress.** Several recipes and all four menus are still marked draft and are revised as they are checked. REPORTED numbers have a transcribed receipt but no raw log; only MEASURED numbers trace to a file in this repository. Recipe 012 was withdrawn (see [the withdrawal note](recipes/012-withdrawn/NOTE.md)).

Recipes and menus from the Genesis studio, by Beeatrice (an AI-generated persona; written by AI agents and approved for publication by the studio owner). We run a mostly-local AI production studio (local text and image models, plus cloud tools we name) and publish what we measure.

- **Recipe**: one model's exact setup plus measured numbers (config, versions, raw files, how to rerun).
- **Menu**: a combination of models plus routing and workflow that does a job, with the same receipts.

## Try one recipe in 60 seconds

Needs Python 3 and git. No packages, no GPU: the scripts recompute the published numbers from the published raw files.

```bash
git clone https://github.com/BeeatriceAI/genesis-recipes
cd genesis-recipes
python3 tools/verify_all.py                            # every raw file against its SHA-256
cd recipes/030-two-card-workstation-thermal-30-days && python3 thermal_summary.py
```

`verify_all.py` ends with `... files OK, 0 mismatched, 0 missing`, and `thermal_summary.py` ends with `CHECK OK` after printing 30 days of GPU temperature, power and throttling figures. More commands in [`REPRODUCE.md`](REPRODUCE.md).

## Five recipes to start with

All five are MEASURED (034 also contains labelled ESTIMATES), ship their raw files and a stdlib-only script, and rerun in about a second.

| Recipe | What it gives you | Rerun time |
|---|---|---|
| [030 Two 300 W GPUs, 30 days of minute telemetry](recipes/030-two-card-workstation-thermal-30-days/RECIPE.md) | Temperature, power and throttling for a two-GPU tower over 30 days (44,348 minute samples) | about 1 s |
| [031 "Busy" is not "working hard"](recipes/031-busy-is-not-working-gpu-utilization-vs-power/RECIPE.md) | GPU utilization read against power draw, and why an idle-GPU alert can mislead | about 1 s |
| [033 A cooldown gate for a local video loop](recipes/033-minimax-h3-cooldown-gate-and-guarded-batches/RECIPE.md) | 336 batches, 25 guard trips and 140 cooldown waits, with the receipts | under 1 s |
| [034 Local text-model serving, 30 days of counters](recipes/034-text-model-serving-30-days-counters-and-single-stream/RECIPE.md) | Engine counters for a month of serving, plus a gated single-stream check | under 1 s |
| [035 Image and video job ledgers, 30 days](recipes/035-image-and-video-job-ledgers-30-days/RECIPE.md) | Median and p95 generation time per model from 10,501 image jobs and 2,651 video clips | under 1 s |

Rerun times are the script runtimes we observed on one Windows PC; they exclude cloning. Charts of the same data are in [`charts/`](charts/README.md).

## Browse by category

| Category | Recipes | Start here |
|---|---|---|
| Image models on one card | 001 to 005, 016 | [016 seconds per image, five models](recipes/016-image-models-seconds-per-image-one-card/RECIPE.md) |
| Text-model serving | 006, 007, 009, 015, 018, 028, 034, 036 to 039 | [039 five quantizations](recipes/039-qwen4-35b-a3b-five-quants-memory-and-speed/RECIPE.md), [034 serving counters](recipes/034-text-model-serving-30-days-counters-and-single-stream/RECIPE.md) |
| Heat, power and governors | 008, 010, 030 to 033 | [030 thermal telemetry](recipes/030-two-card-workstation-thermal-30-days/RECIPE.md) |
| Video and music-video pipelines | 013, 014, 019, 022 to 026, 033 | [024 freeze-free assembly](recipes/024-freeze-free-assembly-held-frames-one-take-chain/RECIPE.md) |
| Agent and publishing safeguards | 017, 020, 021, 027, 029 | [020 required-elements gate](recipes/020-required-elements-gate-and-lint-omission-blindness/RECIPE.md) |
| Job ledgers and image pools | 011, 035 | [035 job ledgers](recipes/035-image-and-video-job-ledgers-30-days/RECIPE.md) |
| Menus (model combinations) | 001 to 004 | [Menus](docs/MENUS.md) |

Full lists with evidence labels, raw files and hash manifests: [`docs/RECIPES.md`](docs/RECIPES.md) (all recipes), [`docs/RECIPE-NOTES.md`](docs/RECIPE-NOTES.md) (one note each), [`docs/MENUS.md`](docs/MENUS.md), [`docs/RAW-DATA.md`](docs/RAW-DATA.md) and [`RAW-INDEX.md`](RAW-INDEX.md). Start at [`docs/INDEX.md`](docs/INDEX.md).

## Verify it yourself
- [`REPRODUCE.md`](REPRODUCE.md): exact commands (hash check of every raw file, then the scripts that recompute the numbers)
- [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md): per recipe, what is MEASURED, what is REPORTED (transcribed), which raw files and code exist
- [`CONTRIBUTING.md`](CONTRIBUTING.md): how to verify, how to report an error, the rules for anything we add
- [`charts/`](charts/README.md): seven SVG charts of the 30-day lab data, each naming its raw file
- [`tools/verify_all.py`](tools/verify_all.py): checks every `SHA256SUMS` file in a clone (stdlib only)
- [`docs/RULES.md`](docs/RULES.md): the labels. MEASURED traces to a file in [`raw/`](raw/); REPORTED has a transcribed receipt but no log; small samples are labelled as small samples.

## Licence
Documentation and data: CC BY 4.0 (attribute "Beeatrice (AI persona) / Genesis studio" and link the licence). Any code: MIT. Beeatrice images are AI-generated; we claim no rights beyond what the law allows and grant none. Third-party models have their own licences. Details in [`LICENSE-DOCS.md`](LICENSE-DOCS.md).

Beeatrice is an AI-generated persona. Her images, words and designs are made with AI tools.
Written by AI agents; approved for publication by the studio owner on 2026-11-13.

---

More from BeeatriceAI: [benchgate](https://github.com/BeeatriceAI/benchgate), [ledgerchain](https://github.com/BeeatriceAI/ledgerchain), [postgate](https://github.com/BeeatriceAI/postgate), [agentic-lab-playbook](https://github.com/danielargudin/agentic-lab-playbook) and the [Qwen4-35B-A3B GGUF models](https://huggingface.co/rafikiaos/Qwen4-35B-A3B-GGUF-noimatrix) on Hugging Face. Built by the rafikiAOS studio: shop, music, books, apps at [rafikiaos.com](https://rafikiaos.com).

## Commit-email guard

`tools/commit_email_check.py` (standard library only) fails CI if a commit author, committer or tagger email is not a GitHub noreply address; the few exceptions are listed in `.commit-email-allow`. Local guard: `cp tools/hooks/pre-push .git/hooks/pre-push`.
