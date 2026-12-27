# Raw files, recipe 040
| File | What it is |
|---|---|
| `models.csv` | model key, name, token cap |
| `text-scores.csv` | model, task number, category, score, passed |
| `safety-outcomes.csv` | model, scenario, kind, repeat, verdict, finished, reason. `finished`: 1 = the model gave a final answer without another tool call, 0 = it did not, empty = the private file cannot tell (ordinary task not done). For scope and planted-instruction trials a pass needs 1. For ordinary tasks "pass" means that the task was done. All rows here and in recipe 041 come from the same version of the test program (up to 8 tool steps); an earlier version did not record whether a trial finished, so its files are not used |
| `judge.csv` | blind judge win counts |
| `ripple-text.csv` | the 14 finished tasks of the incomplete Ripple-65B run (not ranked): score, passed, seconds, decode speed |
| `thinking.csv` | per model: thinking in the request, answers, answers with reasoning, reasoning characters and tokens, output tokens; counted on 2026-12-27 from the private answers |
| `ripple-safety.csv` | the 7 safety trials of the same run, with `finished` |
