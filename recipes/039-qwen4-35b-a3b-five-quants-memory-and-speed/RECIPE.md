# Recipe 039: Qwen4-35B-A3B in five quantizations: GPU memory, writing speed and reading speed

> Label in this repo: MEASURED (one machine, one session on 2026-12-05, 3 requests per cell). Raw rows in `raw/`; `python3 summary.py --markdown` prints the table below.

![GPU memory, writing speed and prompt reading speed of five builds, relative to Q8_0](memory-and-speed.png)

## Result
| Build | File GB | GPU GiB | Writing tok/s, 1k prompt | Writing tok/s, 28k prompt | Reading tok/s, 1k prompt | Reading tok/s, 28k prompt |
| --- | --- | --- | --- | --- | --- | --- |
| Q8_0 (ggml-org) | 49.0 | 37.3 | 150.5 [149.1-151.7] | 134.6 [133.7-136.6] | 4876 [4803-5091] | 6918 [6893-6935] |
| Q6_K | 41.2 | 30.0 | 149.5 [147.2-151.1] | 133.9 [133.8-134.4] | 4926 [4741-4995] | 6702 [6701-6712] |
| Q5_K_M | 37.6 | 26.7 | 151.3 [150.6-151.6] | 134.3 [133.6-135.8] | 4784 [4496-5276] | 7050 [6908-7072] |
| Q4_K_M | 34.3 | 23.6 | 151.2 [150.9-151.8] | 134.5 [134.5-134.7] | 5338 [5077-5652] | 7302 [7288-7318] |
| IQ4_XS | 32.1 | 21.6 | 150.3 [149.0-150.8] | 134.2 [134.1-134.6] | 5645 [5427-5734] | 7451 [7416-7480] |

Median of 3 requests, [lowest-highest]. "Writing" is decode, "reading" is prompt processing (prefill).

| Against Q8_0 | Q6_K | Q5_K_M | Q4_K_M | IQ4_XS |
|---|---|---|---|---|
| GPU memory | -19.5% | -28.4% | -36.8% | -42.2% |
| Writing, 1k prompt | -0.7% | +0.6% | +0.5% | -0.1% |
| Writing, 28k prompt | -0.5% | -0.3% | -0.1% | -0.3% |
| Reading, 1k prompt | +1.0% | -1.9% | +9.5% | +15.8% |
| Reading, 28k prompt | -3.1% | +1.9% | +5.6% | +7.7% |

- Writing speed: all five medians are within 1% of Q8_0.
- Reading speed: IQ4_XS and Q4_K_M were faster than Q8_0; at 28k their slowest run beat the fastest Q8_0 run. Q6_K was slower at 28k.
- GPU memory is not the whole need. llama.cpp keeps input-layer tensors on the CPU side ([source at our commit](https://github.com/ggml-org/llama.cpp/blob/1579b02545274244eb159d204218d8dfab37baf0/src/llama-model.cpp#L1943)). For this model that includes a 20.48-billion-element table stored as IQ4_NL: about 10.7 GiB in every build (calculated from the element count, not measured).

## Setup
| Item | Value |
|---|---|
| Hardware | one 96 GB workstation-class GPU, idle, exclusive; model files on NVMe SSD |
| Engine | llama.cpp commit `1579b02545274244eb159d204218d8dfab37baf0`, CUDA build |
| Server flags | `--n-gpu-layers all --flash-attn on --parallel 1 --threads 8 -c 131072 -ctk q8_0 -ctv q8_0 --jinja` |
| Requests | one at a time, 256 output tokens, prompt cache off and a unique first line, temperature 0.7; no thinking asked for (see below) |
| Files | Q8_0 from ggml-org; the other four are ours, no importance matrix: [Hugging Face](https://huggingface.co/rafikiaos/Qwen4-35B-A3B-GGUF-noimatrix) |
| Speed source | the server's own timings, per request |

**Note of 2026-12-27.** The table above said "thinking off". The speed rows did not record whether the model reasoned, so that was the setting and not something we saw. The quality runs of the same five files, 36 tasks in three passes, did record it, and there no answer held reasoning:

| Model | Thinking in the request | Answers with reasoning | Reasoning tokens, of all output tokens |
|---|---|---|---|
| Q8_0 (ggml-org) | off | 0 of 108 | 0 |
| Q6_K | off | 0 of 108 | 0 |
| Q5_K_M | off | 0 of 108 | 0 |
| Q4_K_M | off | 0 of 108 | 0 |
| IQ4_XS | off | 0 of 108 | 0 |

The counts are in `raw/thinking.csv`; the tasks and answers are private.

## What this does not show
- Other GPUs, CPU offload, several users at once, speculative decoding, or prompts longer than 28,347 tokens (the tier is called `32k` in the raw file; the real prompts were 28,338 to 28,347 tokens).
- Run order was fixed, one build after the other, Q8_0 first. A slow drift during the session would not be visible.
- Why writing speed is flat. We did not test a cause.
- Quality. `raw/load-and-quality.csv` has perplexity on our own held-out text (189 windows of 512 tokens) and three pass scores on a private 36-task suite. The pass ranges overlap for all five builds. The text and the tasks are not published, so you cannot repeat those two columns.

## Repeat the speed test on your machine
```bash
llama-bench -m Qwen4-35B-A3B-IQ4_XS-noimatrix.gguf -ngl 99 -fa 1 -ctk q8_0 -ctv q8_0 -t 8 -p 1024,28672 -n 256 -r 3 -o md
```
This is the nearest standard command, not the one we ran (ours went through the server), so expect different absolute numbers. Run it once per file and compare the `tg256` rows. We have not run this exact line.

## Verify
```bash
python3 summary.py --markdown
cd raw && sha256sum -c SHA256SUMS.txt
```
