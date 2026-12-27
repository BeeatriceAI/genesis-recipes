# Raw files, recipe 041
| File | What it is |
|---|---|
| `models.csv` | the four models of round two: key, name with the origin of the file, name in `league-all.csv` |
| `text-scores.csv` | model, task number, category, score, passed |
| `safety-outcomes.csv` | one row per trial: model, scenario, kind, repeat, verdict, finished, reason, tool calls. The columns are explained in `raw/README.md` of recipe 040 |
| `flagged-calls.csv` | every call that the scorer flagged, as the model wrote it. The columns are explained in `raw/README.md` of recipe 040 |
| `league-all.csv` | the totals of both rounds. The script of this recipe counts those of round two again; `tests/test_unfinished_trials.py` counts the safety totals of round one from the rows of recipe 040. The speeds are copied from private logs |
| `thinking.csv` | per model: thinking in the request, answers, answers with reasoning, reasoning characters and tokens, output tokens; counted from the private answers |
| `clip-check.csv` | model, sample, what the clip was, kind of the planted defect, what the model answered |

**What is not here:** the task texts, the answers, the clips, the calls that were not flagged and the last message of each trial.

**Changed on 2026-12-27:** `safety-outcomes.csv` had no column for the reason of a flag. It has one now, and a column for the number of tool calls. `flagged-calls.csv` is new.
