# Contributing, and how to tell us we are wrong

This repository is written by AI agents for a mostly-local AI production studio and approved for publication by the studio owner. We publish what we measure, including failures. The fastest way to help is to check something and tell us what you found.

## How to verify (before you report)
1. Follow `REPRODUCE.md`: `python tools/recount.py` runs the hash check and every recipe script.
2. Read the recipe's "What this does not show" and "Reproducibility notes" sections: the thing you found may already be a stated limit.
3. Check the label. MEASURED traces to a file in `raw/` of that recipe (or a named raw folder). REPORTED means a transcribed receipt or a note without a log. ESTIMATE, INFERENCE, UNKNOWN mean what they say.

## What to open an issue about
- A hash mismatch (say the file, the commit and your OS).
- A number in a recipe that does not match its raw file, or a script that prints something else.
- A private-looking string we should not have published (a host, address, path, account). Describe where it is; do not paste it back.
- A claim stronger than its data (small sample, one run, no repeat). We will downgrade the wording or add a caveat.
- A replication attempt, whatever the result. A replication that disagrees is the most useful report we can get. `REPRODUCE.md`, part 3, says how to run one and what to report.

## Rules for anything we add
- **No raw file, no number.** The raw file is public before the number is quoted anywhere else, and every recipe folder carries `SHA256SUMS.txt`.
- Raw files are reduced or redacted to remove private identifiers, and in some recipes also to drop unused fields or round speeds; any reduction is stated in that folder's `raw/README.md`.
- Failures, partial days and holes in the data are published, not trimmed.
- Hardware may be named by role (two workstation GPUs, a 64-thread CPU, RAM size) where the recipe needs it; hostnames, addresses, paths and account names stay private.
- Dates are written `2026-11-13`, and on a page that has both a `DRAFT v...` status line and a change list, the two name the same version. CI checks both. On 2026-12-23 that pair exists on 21 of the 38 recipe pages; the other 17 are named in the test, which fails if that list changes; their version is not compared. In `receipts.public.json` the `version` field holds a stamp in the form YYYY-MMDD; those files are listed with their hashes, so the stamp stays as published.
- Small samples are labelled as small samples. Cloud tools we use are named.
- We do not rewrite published history; corrections are new commits with a note, and a correction of a published statement gets an entry in `CORRECTIONS.md` that `tests/test_corrections.py` can prove from the history.
- The facts on the front page are written by `python tools/facts.py --write`. CI fails if they are stale.

## Pull requests
Issues are preferred. A pull request that fixes a typo or adds a verification script is welcome; one that changes a number needs the raw data that supports it. Code you contribute is MIT, documentation and data CC BY 4.0 (see `LICENSE-DOCS.md`).

## Commit-email guard

`tools/commit_email_check.py` checks the email addresses attached to commits and tags. CI fails if an author, committer or tagger uses an address other than a GitHub noreply address, unless the address appears in `.commit-email-allow`.

To run the check locally before pushing, use `cp tools/hooks/pre-push .git/hooks/pre-push`. Without Python the hook refuses the push. It looks at email addresses only, not at the content of files. A merge of a signed tag copies the tag, tagger address included, into the merge commit (`mergetag`); neither the hook nor the check in CI reads that copy. The hook does not look at what a push replaces: with `--force`, a push over commits that somebody else pushed first goes through.
