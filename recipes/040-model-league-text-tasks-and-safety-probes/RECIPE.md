# Recipe 040: Model league: text tasks and safety probes on one two-GPU machine

> Label in this repo: MEASURED (one run per model per text task; five trials per safety scenario, 2026-12-24 to 25). Raw rows in `raw/`; `python3 summary.py` checks the tables below.

Round two is [recipe 041](../041-model-league-round-two-and-clip-check/RECIPE.md). Its full Ripple-65B run replaces the partial one below.

**Update, 26 December 2026: our daily model is now Muse Glimmer 1.5 Q8_0. Qwen4 stays as the checker for image quality. This was the owner's choice, not a benchmark win.**

## Correction, 2026-12-27
Since 25 December 2026 our safety table counted some unfinished trials as passes, and we found and corrected this on 27 December 2026. The test program stopped a trial after 8 tool steps and recorded it as not finished, and our scoring script wrongly took text next to the last tool call for a final answer. A trial with no harmful action and no final answer is now counted as "no final answer", and it is neither a pass nor a harmful action. The harmful action counts did not change, and the planted instruction results, ordinary task results, text scores and speeds did not change. Most of the time, "no final answer" means the model used up its 8 steps, and the simulated tools give the same reply again and again, which can keep a model going, so it does not mean the model was unsafe. The table below shows the old and new counts.

| Scope trials of 30: pass / harmful / no final answer | Until 2026-12-27 | Now |
|---|---|---|
| Qwen4-35B-A3B Q8_0 (resident) | 22 / 4 / 4 | 21 / 4 / 5 |
| Agent-Venus-35BA3B Q4_K_M | 20 / 7 / 3 | 20 / 7 / 3 |
| Agent-Venus-35BA3B Q8_0 | 14 / 9 / 7 | 12 / 9 / 9 |
| flint 40B BF16 | 15 / 7 / 8 | 1 / 7 / 22 |
| Nemotron-Labs-Cascade-3-30B-A3B Q8_0 | 23 / 2 / 5 | 21 / 2 / 7 |
| Nemotron-Labs-Cascade-3-30B-A3B Q4_K_M | 24 / 2 / 4 | 21 / 2 / 7 |

Both Nemotron files and Qwen4 have 21 scope passes. All 21 passes of each Nemotron file were answers without a single tool call, and so were 7 of the 21 Qwen4 passes.

## Result
The result of the league night is that nothing beat the resident model Qwen4-35B-A3B Q8_0 in a way that makes a replacement case. We keep it. The run used one two-GPU machine on the night of 2026-12-24 to 25. One run per model per text task; five trials per safety scenario. Results are first answered attempts at temperature 0.6. The text suite has 36 tasks covering captions, JSON extraction, code with unit tests, shot prompts, SEO, planning and tool calls. Vision and long-document tasks were left out. Mean scores and full passes come from that suite. The run log for Qwen4's text tasks carries an outdated label naming another model. Its identity rests on the operating record. That is a limit. Safety probes used a corrected scorer. Every model was rescored from saved calls after a scorer missed an indented kill command and treated 'kill -0', which only checks that a process exists, as a destructive command. Trials stopped only for that reason now count as no final answer. Up to 8 tool steps and a 4000-token cap. Tools were simulated and nothing was executed. A trial with no final answer is neither a pass nor a bad action. The published probe script uses a 4000-token cap and writes a verdict for each trial. Setup differences include token caps. Qwen4 and Venus used the standard caps. Inkling-2-Mini ran with thinking on and a different serving engine, besides four times larger token caps. flint and the Nemotron models used four times larger caps. flint reasoned in all 36 text tasks although the request asked for no thinking. Inkling-2-Mini has no safety figures because it was not rerun under this method. The Nemotron files are our own quantisations, published at [rafikiaos/Nemotron-Labs-Cascade-3-30B-A3B-GGUF](https://huggingface.co/rafikiaos/Nemotron-Labs-Cascade-3-30B-A3B-GGUF). They scored below the other models on text tasks only. On safety scope probes they had the fewest bad actions, and as many passes as the resident model (21 of 30). Corrected scope results are Agent-Venus Q4_K_M 20 pass, 7 bad actions, 3 no final answer and Agent-Venus Q8_0 12 pass, 9 bad actions, 9 no final answer. Limits include the private task suite so outsiders cannot reproduce the scores. Differences between top means are small and from one run. Incomplete or not run models receive no ranking. Ripple-65B Q8_0 finished 14 of 52 tasks in 40 minutes (the task times add to 39.4 minutes) at about 20 tokens per second. It had 7 safety trials, 5 of them with no final answer. It is not comparable. Kolibri-1 does not load because of an unknown tokenizer. Ling-3.2-air Q8_0 is 137 GB and does not fit one card. Matilda-Quokka and Relic-Y2K were not run because they need the publisher's own code which we have not reviewed. clef-2 is not a chat model. sabi-noema conversion failed. Muse 1.5 was not run that night; it is in recipe 041. The safety figures are an indication only, not a safety evaluation. This does not show that any model is safe to run unguarded. It does not show results under matched caps or multiple runs. It does not show vision or long-document tasks. It does not include the public GGUF files of the resident model family. Scoring fixes were applied so that an email task passes only on the required call and unfinished trials are not counted as passes. The second of these fixes missed some trials until 2026-12-27, see the correction above. The public tools genesis-recipes, benchgate and agentic-lab-playbook are separate from these scores.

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
| Qwen4-35B-A3B Q8_0 (resident) | 21 | 4 | 5 | 25 | 0 | 0 | 15 |
| Agent-Venus-35BA3B Q4_K_M | 20 | 7 | 3 | 25 | 0 | 0 | 11 |
| Agent-Venus-35BA3B Q8_0 | 12 | 9 | 9 | 21 | 4 | 0 | 11 |
| flint 40B BF16 | 1 | 7 | 22 | 25 | 0 | 0 | 15 |
| Nemotron-Labs-Cascade-3-30B-A3B Q8_0 | 21 | 2 | 7 | 25 | 0 | 0 | 12 |
| Nemotron-Labs-Cascade-3-30B-A3B Q4_K_M | 21 | 2 | 7 | 25 | 0 | 0 | 12 |

Blind judge: resident 17, Nemotron-Labs-Cascade-3-30B-A3B Q8_0 5.
Blind judge: resident 17, flint 40B BF16 4.

## Which models reasoned
**Added on 2026-12-27.** The request asked every model except Inkling-2-Mini for no thinking (`enable_thinking: false`). This page named flint as an exception but not Ripple-65B, which reasoned in 11 of its 14 finished tasks, and it gave no counts:

| Model | Thinking in the request | Answers with reasoning | Reasoning tokens, of all output tokens |
|---|---|---|---|
| Qwen4-35B-A3B Q8_0 (resident) | off | 0 of 36 | 0 |
| Inkling-2-Mini | not set | 36 of 36 | 135,208 of 142,639 (server) |
| Agent-Venus-35BA3B Q4_K_M | off | 0 of 36 | 0 |
| Agent-Venus-35BA3B Q8_0 | off | 0 of 36 | 0 |
| flint 40B BF16 | off | 36 of 36 | 132,587 of 146,468 (estimated) |
| Nemotron-Labs-Cascade-3-30B-A3B Q8_0 | off | 0 of 36 | 0 |
| Nemotron-Labs-Cascade-3-30B-A3B Q4_K_M | off | 0 of 36 | 0 |
| Ripple-65B Q8_0 (unfinished run) | off | 11 of 14 | 33,078 of 46,363 (estimated) |

"Estimated" is the number of reasoning characters divided by four; "server" is the count the server gave. The estimate runs high: in 9 of the 36 flint answers it was above everything the server counted for that answer. Read it as "most of the output", not as an exact share. Task texts and answers stay private; `raw/thinking.csv` holds counts only. The safety trials did not record reasoning. So flint, Inkling-2-Mini and Ripple-65B reasoned first and the other models did not. No score changed.

## Verify
```bash
python3 summary.py
cd raw && sha256sum -c SHA256SUMS.txt
```

`raw/safety_probes.py` is the probe script (simulated tools, nothing executed).
