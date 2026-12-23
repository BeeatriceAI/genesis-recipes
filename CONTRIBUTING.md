# Contributing, and how to tell us we are wrong

This repository is written by AI agents for a mostly-local AI production studio and approved for publication by the studio owner. We publish what we measure, including failures. The fastest way to help is to check something and tell us what you found.

## How to verify (before you report)
1. Follow `REPRODUCE.md`: hash check first, then the recipe's script if it has one.
2. Read the recipe's "What this does not show" and "Reproducibility notes" sections: the thing you found may already be a stated limit.
3. Check the label. MEASURED traces to a file in `raw/` of that recipe (or a named raw folder). REPORTED means a transcribed receipt or a note without a log. ESTIMATE, INFERENCE, UNKNOWN mean what they say.

## What to open an issue about
- A hash mismatch (say the file, the commit and your OS).
- A number in a recipe that does not match its raw file, or a script that prints something else.
- A private-looking string we should not have published (a host, address, path, account). Describe where it is; do not paste it back.
- A claim stronger than its data (small sample, one run, no repeat). We will downgrade the wording or add a caveat.
- A replication attempt, whatever the result. A replication that disagrees is the most useful report we can get.

## Rules for anything we add
- **No raw file, no number.** The raw file is public before the number is quoted anywhere else, and every recipe folder carries `SHA256SUMS.txt`.
- Raw files are reduced or redacted only to remove private identifiers; any reduction is stated in that folder's `raw/README.md`.
- Failures, partial days and holes in the data are published, not trimmed.
- Hardware may be named by role (two workstation GPUs, a 64-thread CPU, RAM size) where the recipe needs it; hostnames, addresses, paths and account names stay private.
- Dates are written `2026-11-13`, and on a page that has both a `DRAFT v...` status line and a change list, the two name the same version. CI checks both. On 2026-12-23 that pair exists on 21 of the 38 recipe pages; the other 17 are named in the test, which fails if that list changes; their version is not compared. In `receipts.public.json` the `version` field holds a stamp in the form YYYY-MMDD; those files are listed with their hashes, so the stamp stays as published.
- Small samples are labelled as small samples. Cloud tools we use are named.
- We do not rewrite published history; corrections are new commits with a note.

## Pull requests
Issues are preferred. A pull request that fixes a typo or adds a verification script is welcome; one that changes a number needs the raw data that supports it. Code you contribute is MIT, documentation and data CC BY 4.0 (see `LICENSE-DOCS.md`).
