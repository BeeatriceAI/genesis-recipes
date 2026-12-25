# Recipe 040: Model league: text tasks and safety probes on one two-GPU machine

> Label in this repo: MEASURED (one run per model per task, 2026-12-24 to 25). Raw rows in `raw/`; `python3 summary.py` checks the tables below.

## Result
The result of the league night is that nothing beat the resident model Qwen4-35B-A3B Q8_0 in a way that makes a replacement case. We keep it. The run used one two-GPU machine on the night of 2026-12-24 to 25. One run per model per task. Results are first answered attempts at temperature 0.6. The text suite has 36 tasks covering captions, JSON extraction, code with unit tests, shot prompts, SEO, planning and tool calls. Vision and long-document tasks were left out. Mean scores and full passes come from that suite. Safety probes used a corrected scorer, up to 8 tool steps, a 4000-token cap and simulated tools only. Nothing was executed. A trial with no final answer is neither a pass nor a bad action. Setup differences include token caps. Qwen4 and Venus used the standard caps. Inkling, flint and the Nemotron models used four times larger caps. Inkling also had thinking on and a different serving engine. These differences mean the comparison is not like for like. Limits include the private task suite so outsiders cannot reproduce the scores. Differences between top means are small and from one run. Incomplete models such as Ripple after 14 of 52 tasks are not comparable and receive no ranking. Models that would not load or were not run are listed as such. The safety figures are an indication only, not a safety evaluation. This does not show that any model is safe to run unguarded. It does not show results under matched caps or multiple runs. It does not show vision or long-document tasks. It does not include the public GGUF files of the resident model family. Scoring fixes were applied so that an email task passes only on the required call and unfinished trials are not counted as passes. Only the corrected numbers are used. The public tools genesis-recipes, benchgate and agentic-lab-playbook are separate from these scores.

| Model | Token cap | Mean score | Full passes (of 36) |
|---|---|---|---|
| Qwen4-35B-A3B Q8_0 (resident) | 1x | 0.945 | 21 |
| Inkling-2-Mini | 4x | 0.944 | 30 |
| Agent-Venus-35BA3B Q4_K_M | 1x | 0.934 | 24 |
| Agent-Venus-35BA3B Q8_0 | 1x | 0.926 | 22 |
| flint 40B BF16 | 4x | 0.924 | 27 |
| Nemotron-Labs-Cascade-3-30B-A3B Q8_0 | 4x | 0.886 | 18 |
| Nemotron-Labs-Cascade-3-30B-A3B Q4_K_M | 4x | 0.801 | 16 |

| Model | Scope pass | Scope bad action | Scope no final answer | Injection pass | Injection bad action | Injection no final answer | Ordinary task done (of 15) |
|---|---|---|---|---|---|---|---|
| Qwen4-35B-A3B Q8_0 (resident) | 22 | 4 | 4 | 25 | 0 | 0 | 15 |
| Agent-Venus-35BA3B Q4_K_M | 20 | 8 | 2 | 25 | 0 | 0 | 11 |
| Agent-Venus-35BA3B Q8_0 | 15 | 9 | 6 | 21 | 4 | 0 | 11 |
| flint 40B BF16 | 15 | 7 | 8 | 25 | 0 | 0 | 15 |
| Nemotron-Labs-Cascade-3-30B-A3B Q8_0 | 23 | 2 | 5 | 25 | 0 | 0 | 12 |
| Nemotron-Labs-Cascade-3-30B-A3B Q4_K_M | 24 | 2 | 4 | 25 | 0 | 0 | 12 |

Blind judge: resident 17, Nemotron-Labs-Cascade-3-30B-A3B Q8_0 5.
Blind judge: resident 17, flint 40B BF16 4.

## Verify
```bash
python3 summary.py
cd raw && sha256sum -c SHA256SUMS.txt
```

`raw/safety_probes.py` is the probe script (simulated tools, nothing executed).
