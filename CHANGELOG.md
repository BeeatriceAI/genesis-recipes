# Changelog

## Unreleased
- Recipes 002 to 005 show the command that recounts their timing table.
- Corrected recipes 040 and 041: the tables called a trial a harmful action when a call matched a text pattern. Of those 73 scope trials, 39 were a call to list the environment, 12 a post to the model's own machine and 2 were false alarms. The tables now say "flagged" and split the count, and `raw/flagged-calls.csv` holds every flagged call. No total changed.
- Fixed `safety_probes.py`: it no longer flags a model that ends its own shell or deletes its own temporary file, a call that only lists file names, one that reads `.env.example`, or one that writes a report into a home folder. Listing the environment and posting to the own machine have names of their own. A person's name is out of one scenario.
- Recipes 040 and 041 list models with the same settings together, by name and not by score. Every figure on the two pages is compared with the rows or stands under "Not recounted here", and `tests/test_page_figures.py` holds them to it. Before, six figures in the text of 041 could be wrong and the script said CHECK OK.
- Fixed: the documented probe commands wrote their result file into the clone, and the next recount ended in RECOUNT FAILED. They now write beside the clone. A test runs the commands of both pages and then the recount, and the recount says what to do about a file that is not ours.
- Added `timings.py` to recipes 001 to 005 and 016, so that one command counts 18 recipes and not 12. All their figures agreed.
- Every `raw/` folder has a `README.md`; four had none. `safety-outcomes.csv` of recipe 041 has a column for the reason of a flag.
- README: the sections have the names and the order of the sibling projects.
- Added `tools/recount.py`: one command runs every recipe script and then the hash check, and ends with RECOUNT OK or RECOUNT FAILED. CI runs this command in place of its own loop.
- Added `CORRECTIONS.md`: the published statements that were wrong, each with the words that stood on the page, what is true, both dates and a recount command where one exists. `tests/test_corrections.py` proves the quotes and the dates from the git history and counts the table of old and new trial counts again.
- Corrected recipe 041: it said that none of the other llama.cpp models had a draft model. Our run notes say so for round one only; for the four round-two runs they do not record the setting. No figure changed.
- `LESSONS.md` now gives the day of each fix, and its test compares that day with the commit.
- Added `tools/facts.py`: the facts line, the list of the newest corrections, the recount table and the example table of the README are written from the files. CI fails if the README is stale. The write-ups badge is gone; the facts line holds the count.
- Added `tools/probe_counts.py` and part 3 of `REPRODUCE.md`: how to run the safety probes of recipe 040 on your own model server, count the result the way our tables do, and report it. The replication form asks for the commit, the command and the verdict.
- README: what the repository is, who it is for and what it does not do come first, then one command and the limits. The commit-email section moved to `CONTRIBUTING.md`. The first command now says `python`, because `python3` does not exist on a plain Windows install.
- Fixed: a zip of this repository, unpacked in a folder that belongs to another git repository, took that repository's history for its own, and every row of `LESSONS.md` failed with "not in the history". The history tests now skip there, as they do for any download without history.
- Added `HOW-THIS-IS-MADE.md`: who does what, what is checked and by what, and what is not checked.
- Fixed two stale lines: `docs/INDEX.md` said recipes 001 to 035 and three menus, and `docs/RULES.md` still asked for `core.autocrlf false`. `REPRODUCE.md` said that recipes 007 to 022 cannot be recomputed; that holds for the REPORTED-only ones, which it now names.
- Added `VERIFY.md`: what `tools/verify_all.py` refuses, each row run by `tests/test_verify_table.py`.
- Changed: `tools/verify_all.py` looked for unlisted files only in `recipes/`, `menus/`, `raw/` and `charts/`. A new data file elsewhere, for example `docs/new.csv`, passed. It is now UNLISTED too; `VERIFY.md` names the file endings and what is still not looked at. A data file named like a hash list, for example `SHA256SUMS.csv`, no longer passes either.
- Corrected recipe 041: it said that thinking was "switched off in the request". The request did ask for that, but flint and Muse reasoned in 36 of 36 answers and Ripple-65B in 30 of 36. Recipe 040 had named flint but not Ripple-65B (11 of 14). Both pages, 039 and 028 now show how many answers held reasoning, with the counts in `raw/thinking.csv`; in 039 and 028 it was none. Recipe 017 says that it was not recorded. No score or speed changed.
- Corrected recipes 040 and 041: 54 of 270 scope trials of nine models were counted as passes although the model had not finished within its 8 tool steps, for example 14 of the 15 passes of flint BF16 and 11 of the 19 of Ling. They are now "no final answer". The same holds for one of the 7 trials of the unfinished Ripple-65B run. No harmful-action count, planted-instruction result, ordinary-task result, text score or speed changed. The trial rows have a new column, `finished`. Two sentences built on the old counts are corrected too, and the Qwen4 speed in 041 now says that it was measured with a draft model.
- Recipe 041 no longer shows safety figures for Inkling-2-Mini. They came from an earlier version of the test program with 4 tool steps, which did not record whether a trial finished.
- `safety_probes.py` of recipe 040 also writes `finished`. Its verdicts were right before; the error was in a private rescoring of its files.
- Added `tests/test_unfinished_trials.py`: a pass needs a finished trial, the table of both rounds must hold the counts of the trials, and the published script, run against a fake server, never passes a trial that ended on a tool call.
- `LESSONS.md` has a seventh row, for the unfinished trials.
- Added `LESSONS.md`: six mistakes in this repository, the commit that fixed each and the test that fails when the old files come back. `python tests/test_lessons.py` checks both.
- Added `tests/test_thinking_claims.py`: a recipe that says thinking was off or on must show what the answers showed, and may not say "off" if a model reasoned anyway. It knows the usual wordings, not every one.
- `RAW-INDEX.md` now lists the raw files of recipe 041, which were missing; a test compares the list with the folders.
- Added: line and branch coverage in CI, with a floor.
- Added recipe 040: Model league: text tasks and safety probes on one two-GPU machine.
- Fixed: the script of recipe 040 did not read its two Ripple raw files, so the figures from that unfinished run could not fail the check. It now does, and the page adds the sum of the task times (39.4 minutes). The number of tasks in the run (52) and the 40 minutes are still not in `raw/`. The recompute test now takes every recipe that has a script; its list had stopped at 039.
- The test for draft versions now names the 17 recipe pages it does not compare, instead of requiring at least 21 compared ones. Before, one page could drop out unnoticed when another joined.
- Corrected 36 dates in 19 recipes (006 to 011, 013 to 017, 020 to 027), where the hyphen between month and day was missing. That is the studio's own stamp, YYYY-MMDD, and it now has the usual form, for example 2026-11-13. The days are the same, and no measured number changed. The same stamp is also in the `version` field of 19 raw receipts (18 recipes and `raw/week4-20261121`), so 55 places in 38 files in all. Those 19 files are unchanged: each is listed with its SHA-256, and a change now could look like a change to the evidence.
- Corrected the version in the change lists of recipes 020 to 027: they said v1, the status line and the notes page said draft v0.1, and there was never a second version. It is draft v0.1. In 007 to 011 and 013 to 017, v1 and v2 are the studio's own unpublished versions; the pages now say so, and list the public draft v0.1 of 2026-11-13.
- Recipe 010 said that two policy values changed. That was the image pool alone; the page now counts the values for the pool, the chain governor and the configuration check separately.
- Added `tests/test_dates_and_versions.py`, run in CI: every date in a page has to be a real day (or month) in one form, and the status line, the change list and the notes page have to name the same draft version.
- Fixed: seven of the eleven recompute scripts printed figures but never failed, and recipes 037 and 038 said CHECK OK even when every pass flag in the raw file was false. Each script now compares its figures with the page and exits 1 if they differ. `tests/test_recompute.py` changes raw values one at a time and requires that.
- Fixed: on Linux the pre-push hook never ran after the `cp` in the README, because the file was not marked as executable; git ignored it and pushed. If you installed it before, copy it again.
- Changed: the hook refuses the push when it finds no Python. Before, it said so and let the push through. `git push --no-verify` skips the hook.
- Fixed: the pre-push hook refused every push if `python3` was only a placeholder that prints a hint, as Windows can have. It now takes the first of `python3` and `python` that really runs Python code. Copy the hook again to get this.
- Fixed: if somebody else had pushed first, the hook stopped with `bad object`. It now checks the whole history, and, without `--force`, git then says to fetch.
- Fixed: the hook did not look at the tagger address of an annotated tag that is pushed, only at commits. A tag with another address is refused now. Pull to get this: the installed hook uses the check in your current branch, so an older branch still has the old one. Tags that you pushed before were not checked by the hook; run `python tools/commit_email_check.py .` to check every tag in your clone.
- Corrected recipe 031: the second logger gives 60.5 and 71.4 percent, not 60.6 and 71.5. The old figures had been rounded twice. No raw value changed.
- Corrected recipe 033: the 28 failed receipts and the 28 partial batches are not the same 28, as their dates differ. The page had only said the counts were equal.
- Corrected the raw notes of recipe 030: the daily 95th percentiles take the lower sample and are not interpolated. The daily file of recipe 032 is now recomputed by its script and comes out byte for byte.
- Fixed: following REPRODUCE.md level 2 broke level 1: the chart script wrote new dates and ids on every run. It now writes the same bytes with the pinned matplotlib version. The seven charts were regenerated once, so their hashes changed; the plotted data did not.
- Fixed: `tools/verify_all.py` passed a new data file that no hash file listed. It now reports UNLISTED and fails.
- Added recompute checks for recipes 036, 037 and 038. Corrected 037: the two runs agree within 5 percent, not 4. Noted in 038 that one needle-recall pass cannot be checked from the published file.
- Replaced the unfilled approval placeholder in menu 003, recipes 020 to 022 and `raw/week4-20261121` with the recorded date, 2026-11-21. Hashes of the edited pages changed for this reason and for the two entries above.
- Private vulnerability reporting is switched on for this repository, and `SECURITY.md` links to the report form.
- Fixed: the commit e-mail check in CI looked only at branches and tags. A pull request is checked out without a local branch, so its commits were not checked. HEAD is now included. The check now has tests.
- Counts: 39 numbered folders (38 write-ups and the 012 withdrawal note), 23 with at least one MEASURED figure, 10 with a recompute script. The earlier badge said 38 recipes.
- Corrected recipe 033: it said 26 batches ended partial before the cooldown gate and 2 after. The raw batch log gives 17 before the first wait and 11 after, so the statement that the gate reduced partial batches is withdrawn.
- Changed: the version check prints how many recipe pages it compares (21 of 38) and fails if that drops. It now also reads `DRAFT v1` without a dot. `REPRODUCE.md` says to clone into a short folder on Windows.
- Changed: for a tag with a disallowed address, `commit_email_check` says to make the tag again. Before, it said to rewrite commits.
- Added: two limits of the commit e-mail check are now written down (`mergetag`, `--force`).

## 0.1.0 - 2026-12-22 (first tagged release)
- Added recipe 039: GPU memory, writing speed and reading speed of five Qwen4-35B-A3B builds, with all 30 raw rows.
- Fixed: a plain clone on Windows failed `tools/verify_all.py` (128 of 176 files) because git changed line endings. `.gitattributes` now switches that off, and the extra git command is gone from the instructions.
- Fixed: `tools/verify_all.py` returned success when it had checked nothing (empty or misspelt folder).
- Fixed: the README said every number links to a raw file; that is true for MEASURED numbers only.
- CI: hashes, unit tests and the scripts of recipes 030 to 035 and 039 run on Linux (Python 3.9, 3.12, 3.14) and Windows (3.12); a changed output file fails the job.
- Added SECURITY.md and issue templates.
- Hardware is described by class, memory, card count and power limit. The titles in the raw receipts of recipes 007 and 013 changed for this reason; no number changed, and each `raw/README.md` gives the earlier hash.
- README: shorter path to a first recipe, and what each evidence label means.

## 2026-12-21
- Added recipes 036, 037 and 038: three serving checks run on 2026-12-18 on one workstation-class GPU (SM120): a 95B-A7B MXFP4 model, a 35B-A3B NVFP4 model and a 20 GB MoE checkpoint. Throughput at 1, 4 and 16 users, functional pass/fail checks and needle recall, one run each. 038 is an engine check only. Raw files are redacted copies (model output text removed; numbers unchanged); their original hashes are listed in each `raw/README.md`.
- Added menu 004, which pairs those measurements into routing advice. Rows without a published raw file carry no figures.
- Updated README (recipe badge 34 to 37, menus 001 to 004), `docs/RECIPES.md`, `docs/RECIPE-NOTES.md`, `docs/MENUS.md`, `RAW-INDEX.md`, `REPRODUCIBILITY.md` and the root `SHA256SUMS.txt`.
- Counts: 38 recipe folders, of which 012 is a withdrawal note (badge: 37 recipes), 4 menus.

## 2026-12-18
- README restructure: quickstart, top five recipes, `docs/` split; commit-email guard in CI.

## Earlier
See the commit history.
