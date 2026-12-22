# Changelog

## 2026-12-21
- Added recipes 036, 037 and 038: three serving checks run on 2026-12-18 on one workstation-class GPU (SM120): a 95B-A7B MXFP4 model, a 35B-A3B NVFP4 model and a 20 GB MoE checkpoint. Throughput at 1, 4 and 16 users, functional pass/fail checks and needle recall, one run each. 038 is an engine check only. Raw files are redacted copies (model output text removed; numbers unchanged); their original hashes are listed in each `raw/README.md`.
- Added menu 004, which pairs those measurements into routing advice. Rows without a published raw file carry no figures.
- Updated README (recipe badge 34 to 37, menus 001 to 004), `docs/RECIPES.md`, `docs/RECIPE-NOTES.md`, `docs/MENUS.md`, `RAW-INDEX.md`, `REPRODUCIBILITY.md` and the root `SHA256SUMS.txt`.
- Counts: 38 recipe folders, of which 012 is a withdrawal note (badge: 37 recipes), 4 menus.

## 2026-12-18
- README restructure: quickstart, top five recipes, `docs/` split; commit-email guard in CI.

## Earlier
See the commit history.
