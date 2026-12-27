# How this is made

The studio owner, a person, directs the work and decides what is published. AI agents, Anthropic Claude models in coding sessions, run measurements on our machine and write code, tests, tables, and the structure of the pages. On newer pages a local open-weight model (Qwen4) words sentences from facts, and an agent checks each against the facts. Raw files are reduced only to remove private details, and each `raw/README.md` says what was removed.

Changes come as pull requests, and CI checks hashes, runs recount scripts, and runs tests on Linux and Windows. Separate agent sessions review changes and audit figures, and on 2026-12-27 one audit found unfinished safety trials counted as passes. An AI review is not a human review, and no one outside the studio has reviewed code or measurements. As of 2026-12-27 nobody outside the studio has filed a report of repeating a recipe. We state AI help because it is true, not as a claim about quality, and readers can run the checks.

## What is checked, and by what

| What | Checked by | When |
|---|---|---|
| A published file is unchanged | `tools/verify_all.py` against the SHA-256 lists | every pull request, Linux and Windows |
| A figure on a page follows from the raw files | the recipe scripts, run by `tools/recount.py` | every pull request, Linux and Windows |
| A script notices a changed raw value | `tests/test_recompute.py` | every pull request |
| The facts on the front page are those of the files | `tools/facts.py --check` | every pull request |
| A correction quotes words that were really published | `tests/test_corrections.py`, from the git history | every pull request |
| A past fault in a check would be noticed today | `tests/test_lessons.py`, with the old files | every pull request |

## What is not checked

- Whether a measurement was right. Only a run on another machine can show that; see `REPRODUCE.md`, part 3.
- Figures labelled REPORTED. Their logs are not published.
- The private files behind some published counts, for example which safety trials finished and which answers held reasoning. The pages name these.
- Anything by a person outside the studio.

## Who worded what

- Recipe 041 says at its top that its prose was drafted by a local Qwen4 model.
- On 2026-12-27 the same local model worded these passages from lists of facts: the opening and third paragraph of the README, its sections "Corrections" and "Run one recipe on your own machine, and tell us" (first paragraph each), the opening of `CORRECTIONS.md`, and the two paragraphs at the top of this page. An agent compared each sentence with the facts and changed two places where the wording said more than the facts.
- Older pages were worded by the agents that wrote them.
- The studio owner first approved the repository for publication on 2026-11-13.
