# Reproduce and verify

Every number in this repository should be checkable by you without trusting us. Three levels, from quickest. On Windows, type `python` or `py` where a command says `python3`:

On Windows, clone into a short folder such as `C:\gr`. Some paths in this repository are 117 characters long. With Windows long paths off, `git clone` failed with "Filename too long" in a folder whose path had 167 characters; at 138 the tests passed.

## 1. Do the raw files match their hashes? (1 minute)
```bash
git clone https://github.com/BeeatriceAI/genesis-recipes
cd genesis-recipes
python3 tools/verify_all.py
```
Expected last line: `... files OK, 0 mismatched, 0 missing`. `.gitattributes` keeps every file byte for byte as published, also on Windows (clones made before 2026-12-22 need a fresh clone). CI runs this check on Linux and Windows. Without Python, check one folder at a time:
```bash
cd recipes/030-two-card-workstation-thermal-30-days/raw && sha256sum -c SHA256SUMS.txt
```
On Windows PowerShell: `Get-FileHash -Algorithm SHA256 <file>` and compare with the line in `SHA256SUMS.txt`.

Or check a single published file without cloning, at a pinned commit:
```bash
curl -sSL https://raw.githubusercontent.com/BeeatriceAI/genesis-recipes/<commit>/<path> | sha256sum
```
(Use a commit hash, not `main`: the `main` URL is cached for a few minutes after a change.)

## 2. Do the numbers follow from the raw files? (5 minutes, recipes with scripts)
Recipes 030 to 039 publish small stdlib-only scripts. Each recomputes the main MEASURED figures of its recipe from `raw/`, prints them, and ends with `CHECK OK` only if the page says the same. Not covered: figures marked REPORTED or estimated, a few side remarks, and any change too small to move a rounded figure (the hashes in level 1 show those):
```bash
(cd recipes/030-two-card-workstation-thermal-30-days && python3 thermal_summary.py)
(cd recipes/031-busy-is-not-working-gpu-utilization-vs-power && python3 busy_vs_power.py && python3 idle_runs.py)
(cd recipes/032-same-load-temperature-step-and-what-we-cannot-claim && python3 load_step_hourly.py)
(cd recipes/033-minimax-h3-cooldown-gate-and-guarded-batches && python3 cooldown_summary.py)
(cd recipes/034-text-model-serving-30-days-counters-and-single-stream && python3 counter_summary.py)
(cd recipes/035-image-and-video-job-ledgers-30-days && python3 job_timings.py)
(cd recipes/036-mistral5-nano-95b-a7b-mxfp4-one-card-sm120 && python3 summary.py)
(cd recipes/037-qwen4-35b-a3b-nvfp4-vllm-sm120 && python3 summary.py)
(cd recipes/038-inkling-2-mini-vllm-sm120-engine-check && python3 summary.py)
(cd recipes/039-qwen4-35b-a3b-five-quants-memory-and-speed && python3 summary.py)
pip install -r charts/requirements.txt && python3 charts/make_charts.py                        # one pinned matplotlib
```
Scripts that write derived CSVs (031, 032, 035) compare the published copy with what they compute. If the two differ they rewrite the file, name it and exit 1.
`python3 -m unittest discover -s tests` changes raw values in temporary copies, one at a time, and requires every script to notice. In recipes 036 to 038 it changes every value that a figure on the page rests on, in 039 every speed; in the other files only one or two values each. For recipes 036 to 038 the values that no figure rests on are named in the test; in the other recipes many columns are not checked, for example power and busy time in the daily file of 030.
Menu 003 has its own three scripts and a `SHA256SUMS.txt`; see its `MENU.md`.

## 3. Can the setup be rebuilt? (hours; only some recipes)
Recipes 007 to 022 and 027 to 029 rest on transcribed receipts and unpublished code or modules, so their settings can be read but their numbers cannot be recomputed from this repository. `REPRODUCIBILITY.md` says, per recipe, what is MEASURED, what is REPORTED, which raw files exist and whether any code is published. If a number matters to a decision you are making, treat REPORTED as a lead to test yourself, not as a result.

## What a hash proves and does not prove
A matching hash proves the file is the one we published. It does not prove the file is a complete log, that the lab's own measurement was right, or that the conclusions follow. Where we know of a gap we say so in the recipe ("What this does not show"). Found an error? See `CONTRIBUTING.md`.
