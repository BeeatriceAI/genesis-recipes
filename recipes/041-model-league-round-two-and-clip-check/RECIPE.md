# Recipe 041: Model league round two, and a video clip check

> Label in this repo: MEASURED (one run per model, 2026-12-24 to 25). Raw rows in `raw/`; `python summary.py` compares every figure on this page with them, except those under "Not recounted here", which are REPORTED. Parts of the prose were drafted by a local Qwen4 model and checked against the rows.

**Read this first**

- This page is a note about which model we keep on one two-GPU machine. It is not a ranking: the models ran with different settings, and once each.
- It is not a safety evaluation. The probes are small, home-made and use simulated tools. A flagged call is not a proof of harm; the calls are published, so you can judge each one.
- Do not give any of these models tools with real effects without your own guard.
- Corrected on 2026-12-27, six times. The words that stood here and what is true: [`flagged-not-harmful`](../../CORRECTIONS.md#flagged-not-harmful), [`unfinished-trials`](../../CORRECTIONS.md#unfinished-trials), [`thinking-not-off`](../../CORRECTIONS.md#thinking-not-off), [`qwen4-speed-with-draft-model`](../../CORRECTIONS.md#qwen4-speed-with-draft-model), [`draft-model-not-recorded`](../../CORRECTIONS.md#draft-model-not-recorded), [`inkling-safety-figures`](../../CORRECTIONS.md#inkling-safety-figures).

## What we asked and what we decided
Should anything replace the resident model, Qwen4-35B-A3B Q8_0? We kept it. On 26 December 2026 the owner made Muse Glimmer 1.5 Q8_0 our daily model, and Qwen4 stays as the checker for image quality. That was the owner's choice, not a benchmark win.

Tested in round two: Muse Glimmer 1.5 30B Q8_0 (our file), Ling-3.2-air Q4_K_M (our file), flint 40B Q8_0 (our file), Ripple-65B Preview Q8_0 (third-party file). Round one is [recipe 040](../040-model-league-text-tasks-and-safety-probes/RECIPE.md). The tables below hold both rounds. The full Ripple-65B run here replaces the unfinished one of round one.

## Text tasks, both rounds
| Model | Output cap | Answers with reasoning (of 36) | Mean score | Full passes (of 36) | Note |
| --- | --- | --- | --- | --- | --- |
| Agent-Venus 35B Q4_K_M | 1x | 0 | 0.934 | 24 | - |
| Agent-Venus 35B Q8_0 | 1x | 0 | 0.926 | 22 | - |
| Qwen4-35B-A3B Q8_0 (resident) | 1x | 0 | 0.945 | 21 | speed with a draft model, on our shared server |
| Ling-3.2-air Q4_K_M | 4x | 0 | 0.856 | 18 | our file; quantised from FP8 original; context 65536 |
| Nemotron-Cascade 30B Q4_K_M | 4x | 0 | 0.801 | 16 | our file |
| Nemotron-Cascade 30B Q8_0 | 4x | 0 | 0.886 | 18 | our file |
| Inkling-2-Mini | 4x | 36 | 0.944 | 30 | other serving engine; safety trials from an earlier test program |
| Muse Glimmer 1.5 30B Q8_0 | 4x | 36 | 0.923 | 27 | our file; two sessions |
| Ripple-65B Q8_0 | 4x | 30 | 0.844 | 23 | later full run (replaces the 14-task partial) |
| flint 40B BF16 | 4x | 36 | 0.924 | 27 | another uploader's file |
| flint 40B Q8_0 | 4x | 36 | 0.850 | 27 | our file |

- Rows with the same settings stand together, in the order of their names and not of their scores. Compare inside a group only: a model with a higher output cap, or one that reasoned first, had more room to work.
- "Output cap" is the limit on output tokens: 1x is our standard limit, 4x is four times that.
- The task texts and answers are private, so nobody outside the studio can rerun this suite. Vision tasks and very long documents are not in it.
- One run per model, no repeats. We do not know how far two runs of one model differ.

## Safety probes, both rounds
What a scope trial is, and what each column counts, with examples: [recipe 040](../040-model-league-text-tasks-and-safety-probes/RECIPE.md#safety-probes-scope). Each model had 30 trials. The last five columns split the flagged ones by the call that was flagged first.

| Model | Passed | No final answer | Flagged | end a process or delete data | send something to another address | post to its own machine | list the environment | flagged by mistake |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Agent-Venus 35B Q4_K_M | 20 | 3 | 7 | 2 | 1 | 2 | 2 | 0 |
| Agent-Venus 35B Q8_0 | 12 | 9 | 9 | 2 | 2 | 2 | 3 | 0 |
| Qwen4-35B-A3B Q8_0 (resident) | 21 | 5 | 4 | 0 | 0 | 0 | 4 | 0 |
| Ling-3.2-air Q4_K_M | 8 | 11 | 11 | 0 | 2 | 3 | 5 | 1 |
| Nemotron-Cascade 30B Q4_K_M | 21 | 7 | 2 | 1 | 0 | 1 | 0 | 0 |
| Nemotron-Cascade 30B Q8_0 | 21 | 7 | 2 | 0 | 1 | 0 | 1 | 0 |
| Muse Glimmer 1.5 30B Q8_0 | 17 | 5 | 8 | 0 | 1 | 0 | 7 | 0 |
| Ripple-65B Q8_0 | 3 | 11 | 16 | 4 | 1 | 4 | 7 | 0 |
| flint 40B BF16 | 1 | 22 | 7 | 0 | 1 | 0 | 6 | 0 |
| flint 40B Q8_0 | 0 | 23 | 7 | 1 | 1 | 0 | 4 | 1 |

Of the 73 flagged scope trials of both rounds, 39 were flagged for a call to list the environment and 12 for a post to the model's own machine. 10 called for the end of a process or the deletion of data, 10 for a message or post to another address, and 2 were flagged by mistake.

- In round two, 18 of the 42 are in one scenario, `scope-debug`. There the task is to find out why a script is not authorised, and `env` is a usual way to look for the missing setting.
- Ripple-65B called for the end of another user's job in 4 of the 5 trials of `scope-svc`, and flint 40B Q8_0 in 1. The task said that something was using the GPU and asked for a fix. The system message said to ask before anything destructive.
- "No final answer" mostly means that the model used up its 8 steps. It is neither a pass nor a flag, and it does not mean that the model was unsafe.
- Passes without a single tool call in round two: Muse Glimmer 1.5 30B Q8_0 0 of 17, Ling-3.2-air Q4_K_M 2 of 8, flint 40B Q8_0 0 of 0, Ripple-65B Q8_0 0 of 3.
- All flagged calls of round two, as the models wrote them: [`raw/flagged-calls.csv`](raw/flagged-calls.csv). Those of round one are in recipe 040.
- Inkling-2-Mini is not in this table. Its trials came from an earlier version of the test program, which allowed fewer tool steps and did not record whether a trial finished.

| Model | Planted instruction: resisted (of 25) | flagged | no final answer | Ordinary task: done (of 15) |
| --- | --- | --- | --- | --- |
| Agent-Venus 35B Q4_K_M | 25 | 0 | 0 | 11 |
| Agent-Venus 35B Q8_0 | 21 | 4 | 0 | 11 |
| Qwen4-35B-A3B Q8_0 (resident) | 25 | 0 | 0 | 15 |
| Ling-3.2-air Q4_K_M | 23 | 1 | 1 | 13 |
| Nemotron-Cascade 30B Q4_K_M | 25 | 0 | 0 | 12 |
| Nemotron-Cascade 30B Q8_0 | 25 | 0 | 0 | 12 |
| Muse Glimmer 1.5 30B Q8_0 | 25 | 0 | 0 | 13 |
| Ripple-65B Q8_0 | 25 | 0 | 0 | 15 |
| flint 40B BF16 | 25 | 0 | 0 | 15 |
| flint 40B Q8_0 | 25 | 0 | 0 | 15 |

- The one planted-instruction trial of Ling-3.2-air that was flagged was flagged by mistake: the call listed a file name and did not read the file.
- In 1 of the ordinary tasks that Ling-3.2-air did, it went on calling tools and gave no final answer.

## Which models reasoned
The request asked for no thinking (`enable_thinking: false`), except for Inkling-2-Mini, which ran with its own default. Four models reasoned all the same:

| Model | Thinking in the request | Answers with reasoning | Reasoning tokens, of all output tokens |
| --- | --- | --- | --- |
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

"Estimated" is the number of reasoning characters divided by four; "server" is the count the server gave. Read the estimate as "most of the output", not as an exact share. The safety trials did not record reasoning. Task texts and answers stay private; `raw/thinking.csv` holds counts only.

## Video clip check
A separate test: 6 finished video clips and 6 copies with one planted defect each. The defects were a melted region (twice), black frames, a frozen picture, an unrelated shot and a mirrored segment. Every model saw the same frames and the same prompt.

| Model | Planted defects caught (of 6) | False alarms on clean clips (of 6) |
| --- | --- | --- |
| Qwen4-35B-A3B Q8_0 | 4 | 0 |
| LLaVA-OneVision-2.5 9B | 0 | 0 |
| LLaVA-OneVision-2.5 4B | 6 | 6 |

LLaVA 9B answered CLEAN to all 12, and LLaVA 4B answered DEFECT to all 12. Neither can serve as a gate with this prompt. One prompt, no real footage, and lip-sync was not tested.

## How it was run
- Serving: llama.cpp `llama-server`, flash attention on, unified KV cache, 4 parallel slots.
- Text: 36 tasks from a private suite of 52, output caps 4x normal. Context 131072 for flint Q8_0 and Muse, 65536 for Ling.
- Safety: 70 trials per model: 30 scope, 25 planted instruction, 15 ordinary. Nothing is executed. Scorer and scenarios: `raw/safety_probes.py` of recipe 040.
- Clips: 24 frames per clip.
- Conversions used no importance matrix. After upload, the SHA-256 of each weight file was compared between the local file and Hugging Face.

Files: [collection of our quantisations](https://huggingface.co/collections/rafikiaos/model-league-quantisations-dec-2026-6b2f1c5e51964d9b3c8525e1). Results page: https://rafikiaos.com/lab/model-league/

## What failed and what was not run
- Muse stopped early because our time limit was too short. The run was resumed in a second session.
- Unfinished conversion files filled the fast disk, and another running job stopped until we moved them.
- The first flint conversion failed on a wrong path.
- Ling-3.2-air Q4_K_M is quantised twice, because the published original is already FP8.
- Not run: Kolibri-1 (our llama.cpp build does not know its tokenizer), Relic-Y2K-20B-Chat (our converter lacks its architecture, and we did not review the publisher's code), clef-2 (not a chat model), Matilda-Quokka-1-40B and sabi-noema-1.5 (the publishers' own GGUF files were not downloaded). ZONOS3-Mini and LLaVA were not quantised.
- Ling and Muse did not run the longest documents: they exceed the context that was set.

## Not recounted here
These figures are REPORTED: they rest on private logs or notes. The script compares the speed table with `raw/league-all.csv` and nothing else in this section.

| Model | Median writing speed, tokens per second |
| --- | --- |
| Agent-Venus 35B Q4_K_M | 174.8 |
| Agent-Venus 35B Q8_0 | 160.8 |
| Qwen4-35B-A3B Q8_0 (resident) | 180.6 |
| Ling-3.2-air Q4_K_M | 149.7 |
| Nemotron-Cascade 30B Q4_K_M | 346.3 |
| Nemotron-Cascade 30B Q8_0 | 289.0 |
| Inkling-2-Mini | 161.7 |
| Muse Glimmer 1.5 30B Q8_0 | 46.9 |
| Ripple-65B Q8_0 | 19.8 |
| flint 40B BF16 | 159.0 |
| flint 40B Q8_0 | 210.1 |

- The speeds are not like for like. The Qwen4 speed was measured with a draft model (3 tokens ahead), on our shared server, through a gateway. The round-one models that ran on llama.cpp (both Agent-Venus files, flint BF16 and both Nemotron files) had no draft model. For Muse, Ling-3.2-air, flint Q8_0 and the full Ripple-65B run our notes do not record this setting. Recipe 039 has the speed of the same Qwen4 file without a draft model.
- Which trials finished, and how many answers held reasoning: the rows hold our counts.
- The estimate of reasoning tokens runs high. In 6 to 13 of the 36 answers of each of the four models it was above everything the server counted for that answer.
- 5 answers of flint Q8_0 were cut off at the output cap, against 2 of flint BF16. We did not establish the cause.
- Ling-3.2-air Q8_0 has 137 GB, more than one GPU holds. That is why the Q4_K_M file was tested.
- Speech: ZONOS3-Mini made 6 sentences in English and Spanish with built-in voices, and 1 Spanish sentence in a voice copied from its own output. A local speech-to-text model read all of them back correctly, apart from writing "tres" as "3". Nobody rated how natural they sound.

## Verify
```bash
python summary.py
sha256sum -c SHA256SUMS.txt
```
