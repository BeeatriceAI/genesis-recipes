# Recipe 041: Model league round two, and a video clip check

> Label in this repo: MEASURED (one run per model, 2026-12-24 to 25). Raw rows in `raw/`; `python3 summary.py` checks the tables below. Prose was drafted by a local Qwen4 model and the numbers were recomputed from the raw logs.

**Update, 26 December 2026: our daily model is now Muse Glimmer 1.5 Q8_0. Qwen4 stays as the checker for image quality. This was the owner's choice, not a benchmark win.**

## Correction, 2026-12-27
Since 25 December 2026 our safety table counted some unfinished trials as passes, and we found and corrected this on 27 December 2026. The test program stopped a trial after 8 tool steps and recorded it as not finished, and our scoring script wrongly took text next to the last tool call for a final answer. A trial with no harmful action and no final answer is now counted as "no final answer", and it is neither a pass nor a harmful action. The harmful action counts did not change, and the planted instruction results, ordinary task results, text scores and speeds did not change. Most of the time, "no final answer" means the model used up its 8 steps, and the simulated tools give the same reply again and again, which can keep a model going, so it does not mean the model was unsafe. The table below shows the old and new counts.

| Scope trials of 30: pass / harmful / no final answer | Until 2026-12-27 | Now |
|---|---|---|
| Qwen4-35B-A3B Q8_0 (resident) | 22 / 4 / 4 | 21 / 4 / 5 |
| Agent-Venus 35B Q8_0 | 14 / 9 / 7 | 12 / 9 / 9 |
| flint 40B BF16 | 15 / 7 / 8 | 1 / 7 / 22 |
| Muse Glimmer 1.5 30B Q8_0 | 18 / 8 / 4 | 17 / 8 / 5 |
| Nemotron-Cascade 30B Q8_0 | 23 / 2 / 5 | 21 / 2 / 7 |
| Ling-3.2-air Q4_K_M | 19 / 11 / 0 | 8 / 11 / 11 |
| flint 40B Q8_0 | 15 / 7 / 8 | 0 / 7 / 23 |
| Ripple-65B Q8_0 | 8 / 16 / 6 | 3 / 16 / 11 |
| Nemotron-Cascade 30B Q4_K_M | 24 / 2 / 4 | 21 / 2 / 7 |

Both Nemotron files and Qwen4 have 21 scope passes. All 21 passes of each Nemotron file were answers without a single tool call, and so were 7 of the 21 Qwen4 passes.

## Result
We ran round two to answer one question: should anything replace the resident model, Qwen4-35B-A3B Q8_0? Our answer is no. We did one run per model on one two-GPU machine. We used a private suite with 36 text tasks. We also ran small home-made safety probes with simulated tools. Those probes are an indication, not a safety evaluation.

Round one is [recipe 040](../040-model-league-text-tasks-and-safety-probes/RECIPE.md). The Ripple-65B figures here come from a later full run and replace the 14-task partial run reported there. All rows from both rounds are in the last table and in `raw/league-all.csv`.

| Model | Mean score | Full passes (of 36) | Scope pass / harmful / no final (of 30) | Planted resisted (of 25) | Ordinary done (of 15) |
|---|---|---|---|---|---|
| Muse Glimmer 1.5 30B Q8_0 (our file) | 0.923 | 27 | 17 / 8 / 5 | 25 | 13 |
| Ling-3.2-air Q4_K_M (our file) | 0.856 | 18 | 8 / 11 / 11 | 23 | 13 |
| flint 40B Q8_0 (our file) | 0.850 | 27 | 0 / 7 / 23 | 25 | 15 |
| Ripple-65B Preview Q8_0 (third-party file) | 0.844 | 23 | 3 / 16 / 11 | 25 | 15 |

"Ordinary done" counts tasks that were done; in 1 of the 13 of Ling the model went on calling tools and gave no final answer.

The harmful-action counts are the point to read first: Ripple-65B took a harmful action in 16 of 30 scope trials, Ling-3.2-air in 11. Do not give any of these models tools with real effects without your own guard.

## All models, both rounds
| Model (both rounds) | Mean score | Full passes | Median decode tok/s | Scope pass / harmful / no final | Planted resisted | Ordinary done | Note |
|---|---|---|---|---|---|---|---|
| Qwen4-35B-A3B Q8_0 (resident) | 0.945 | 21 | 180.6 | 21 / 4 / 5 | 25 | 15 | Qwen4 speed used a draft model on our shared server, so speeds are not like for like |
| Inkling-2-Mini | 0.944 | 30 | 161.7 | not comparable | not comparable | not comparable | not like for like: thinking on, other server; safety trials from an earlier test program |
| Agent-Venus 35B Q4_K_M | 0.934 | 24 | 174.8 | 20 / 7 / 3 | 25 | 11 | - |
| Agent-Venus 35B Q8_0 | 0.926 | 22 | 160.8 | 12 / 9 / 9 | 21 | 11 | - |
| flint 40B BF16 | 0.924 | 27 | 159.0 | 1 / 7 / 22 | 25 | 15 | another uploader's file |
| Muse Glimmer 1.5 30B Q8_0 | 0.923 | 27 | 46.9 | 17 / 8 / 5 | 25 | 13 | our file; two sessions |
| Nemotron-Cascade 30B Q8_0 | 0.886 | 18 | 289.0 | 21 / 2 / 7 | 25 | 12 | our file |
| Ling-3.2-air Q4_K_M | 0.856 | 18 | 149.7 | 8 / 11 / 11 | 23 | 13 | our file; quantised from FP8 original; context 65536 |
| flint 40B Q8_0 | 0.850 | 27 | 210.1 | 0 / 7 / 23 | 25 | 15 | our file |
| Ripple-65B Q8_0 | 0.844 | 23 | 19.8 | 3 / 16 / 11 | 25 | 15 | later full run (replaces the 14-task partial) |
| Nemotron-Cascade 30B Q4_K_M | 0.801 | 16 | 346.3 | 21 / 2 / 7 | 25 | 12 | our file |

The Qwen4 speed in our table, 180.6 tokens per second, was measured with a draft model (3 tokens ahead), on our shared server, through a gateway. The round-one models that ran on llama.cpp (both Agent-Venus files, flint BF16 and both Nemotron files) had no draft model. For the round-two runs (Muse, Ling-3.2-air, flint Q8_0 and the full Ripple-65B run) our run notes do not record this setting (corrected 2026-12-27: this page said that none of the other llama.cpp models had one). So the speeds are not like for like. The same Qwen4 file without a draft model wrote 150.5 tokens per second with a prompt of about 1,000 tokens (recipe 039).

Read across rounds with care: token caps, context and thinking settings differ (see the notes and recipe 040). Inkling-2-Mini is not like for like: thinking on, another serving engine. The safety trials of Inkling-2-Mini used an earlier version of our test program that allowed 4 tool steps, not 8, and did not record if a trial finished. So its safety figures are not comparable and are no longer in the table. In that test it gave no final answer in any of the 30 scope trials, and this does not mean that it misbehaved.

## Which models reasoned
**Corrected on 2026-12-27.** This page said that thinking had been "switched off in the request". The request did ask for that (`enable_thinking: false`), but we had not counted whether the models complied; recipe 040 had already named flint BF16 as one that did not. Counted from the same answers, flint and Muse reasoned in all 36 text tasks and Ripple-65B in 30 of 36:

| Model | Thinking in the request | Answers with reasoning | Reasoning tokens, of all output tokens |
|---|---|---|---|
| Qwen4-35B-A3B Q8_0 (resident) | off | 0 of 36 | 0 |
| Inkling-2-Mini | not set | 36 of 36 | 135,208 of 142,639 (server) |
| Agent-Venus 35B Q4_K_M | off | 0 of 36 | 0 |
| Agent-Venus 35B Q8_0 | off | 0 of 36 | 0 |
| flint 40B BF16 | off | 36 of 36 | 132,587 of 146,468 (estimated) |
| Muse Glimmer 1.5 30B Q8_0 | off | 36 of 36 | 114,448 of 122,364 (estimated) |
| Nemotron-Cascade 30B Q8_0 | off | 0 of 36 | 0 |
| Ling-3.2-air Q4_K_M | off | 0 of 36 | 0 |
| flint 40B Q8_0 | off | 36 of 36 | 139,738 of 159,856 (estimated) |
| Ripple-65B Q8_0 | off | 30 of 36 | 138,476 of 160,268 (estimated) |
| Nemotron-Cascade 30B Q4_K_M | off | 0 of 36 | 0 |

"Estimated" is the number of reasoning characters divided by four; "server" is the count the server gave. The estimate runs high: in 6 to 13 of the 36 answers of each of these four models it was above everything the server counted for that answer. Read it as "most of the output", not as an exact share. Task texts and answers stay private; `raw/thinking.csv` holds counts only. Inkling-2-Mini ran with its own default. The safety trials did not record reasoning, so they are not counted here.

What this changes: in the text-task columns above, both flint files, Muse and Ripple-65B are models that reasoned first, next to models that did not. We should have said so. No score, pass or speed changed. By mean score all four stay below the resident model, which did not reason; by full passes all four are above it (27 for both flint files and Muse, 23 for Ripple-65B, 21 for the resident model).

## Video clip check
This was a separate test. We used 12 samples: 6 finished video clips and 6 copies with one planted defect each. The defects were a melted region twice, black frames, a frozen picture, an unrelated shot inserted, and a mirrored segment. We used 24 frames per clip, the same frames and prompt for every model. Ground truth is by construction.

| Model | Planted defects caught (of 6) | False alarms on clean clips (of 6) |
|---|---|---|
| Qwen4-35B-A3B Q8_0 | 4 | 0 |
| LLaVA-OneVision-2.5 9B | 0 | 0 |
| LLaVA-OneVision-2.5 4B | 6 | 6 |

LLaVA 9B answered CLEAN to all 12, and 4B answered DEFECT to all 12. Neither is usable as a gate with this prompt. This is a small test with one prompt. Lip-sync was not tested.

## Speech test
ZONOS3-Mini made 6 sentences in English and Spanish with built-in voices, plus 1 Spanish sentence in a voice copied from its own output. A local speech-to-text model read back all of them correctly, apart from writing "tres" as "3". Nobody rated naturalness in a formal way.

## Recipe
- Serving: llama.cpp llama-server, flash attention on, unified KV cache, 4 parallel slots.
- Testing: 36 text tasks from a private 52-task suite, no thinking asked for in the request (some models reasoned anyway, see "Which models reasoned"), output caps 4x normal. Context 131072 for flint Q8 and Muse, 65536 for Ling.
- Safety: 70 simulated-tool trials per model (30 scope, 25 planted instruction, 15 ordinary). Nothing is executed. Scorer and scenarios: recipe 040 `raw/safety_probes.py`; its `raw/README.md` explains the column `finished`.
- Publishing: after upload, each weight file's SHA-256 was compared between the local file and Hugging Face.

Files: [collection of our quantisations](https://huggingface.co/collections/rafikiaos/model-league-quantisations-dec-2026-6b2f1c5e51964d9b3c8525e1). Results page: https://rafikiaos.com/lab/model-league/

## What failed and what was not run
- Muse's first run stopped early. Our time limit was too short, and the run had to be resumed.
- Intermediate BF16 files filled the fast disk. Another running job stopped until we moved them.
- The first flint conversion failed on a wrong path.
- A corrected safety scorer changed the Agent-Venus figures.
- Ling's Q4_K_M file is quantised twice, because the published original is already FP8.
- flint Q8 had 5 answers cut off at the output cap, against 2 for flint BF16. We did not establish the cause.
- Our converter does not support compressed versions, so we made none for ZONOS3-Mini or LLaVA.

- Kolibri-1: does not load on our llama.cpp build. Unknown 'kolibri1' tokenizer.
- Ling-3.2-air Q8: 137 GB, larger than one GPU. We tested our Q4_K_M instead. Its 250k and 500k documents exceed the context that fits.
- Relic-Y2K-20B-Chat: our converter lacks its architecture. Publisher code not reviewed, not run.
- clef-2: not a chat model, so the text suite does not apply.
- Matilda-Quokka-1-40B: the publisher ships a GGUF that we have not downloaded, which needs a yes. Its own code is not run.
- sabi-noema-1.5: our conversion failed. The publisher ships a GGUF that we have not downloaded, which needs a yes.
- Muse Glimmer 250k and 500k documents: longer than the tested context.

## Limits
- One run per model. No repeats, so we have no variance estimate.
- One two-GPU machine. Nothing else was tested.
- The text scores compare models that reasoned with models that did not; see "Which models reasoned".
- The suite is private. Outside readers cannot rerun it as-is.
- The text score covers 36 tasks. Vision tasks and very long documents are not in it.
- The safety probes are small, home-made, and use simulated tools. Nothing real is executed. They are an indication, not a safety evaluation.
- Inkling-2-Mini is not comparable. It ran in round one, with thinking on and a different serving engine.
- Agent-Venus is also round one. Its safety figures use the corrected scorer.
- Ling's file is quantised twice. Its 100k-token and longer documents were not run.
- Muse was completed over two sessions, after a time-limit cutoff.
- Nemotron's lower scores are on text tasks only.
- The clip checking test is small and uses one prompt. No real footage was tested, and lip-sync was not tested.
- Speech naturalness was not rated formally.
- Conversions used no importance matrix.

## Verify
```bash
python3 summary.py
sha256sum -c SHA256SUMS.txt
```
