# Recipe 037: A 35B-A3B mixture-of-experts model in NVFP4 on one 96 GB-class workstation GPU (SM120 architecture, driver 580), with the official vLLM nightly

> Label in this repo: MEASURED for throughput and the functional checks (two runs, raw files in `raw/`), REPORTED for the engine and load details. DRAFT v0.1, PARTIAL: some quality checks are not finished.

Written 2026-12-21 from runs on 2026-12-18. Model: `nvidia/Qwen4-35B-A3B-NVFP4`, Apache-2.0 per its card (recorded before serving), 46.9 GB mixed NVFP4, FP8 and BF16 checkpoint, trained context 1,048,576 tokens. We publish no weights.

## What ran
Official vLLM nightly `0.36.0rc1.dev394` in an isolated virtual environment, torch 2.14 with CUDA 13, no kernel workaround needed on SM120. Cold load 620 s. One card, idle, exclusive lease with a CPU-temperature gate (CPU peak 84 C in the first run, 78.4 C in the rerun with two loader threads and a low-priority process).

## Numbers (single run each, 600 requested output tokens)
| Users | Run 1 total tok/s | Run 2 total tok/s | Run 2 per user |
|---|---|---|---|
| 1 | 170.5 | 164.4 | 164.4 |
| 4 | 602.7 | 575.4 | 143.9 |
| 16 | 1,599.7 | 1,577.0 | 98.6 |

Sources: `raw/run1-no-tool-parser.redacted.json`, `raw/run2-tool-parser-on.redacted.json`. The two runs agree within 5 percent (the 4-user figures differ by 4.5 percent; an earlier version of this page said 4).

## Functional checks
- Run 1 started the server without a tool-call parser: the tool call returned HTTP 400. That was our flag choice, not a model verdict.
- Run 2 added `--enable-auto-tool-choice --tool-call-parser qwen4 --reasoning-parser qwen4`: tool call, image input, Spanish and JSON passed (`raw/run2-tool-parser-on.redacted.json`).
- Needle recall passed, but the harness prompt was 56,125 tokens on this tokenizer. That is not a 125K test and is not comparable with recipe 036.

## Compare, carefully
Against recipe 036 (a different model, same harness, 600 output tokens): this run is faster at every user count. Engines, models and card load differ, so the table shows what each setup did here, not which model is better.

## What this does not show
Quality beyond the checks above; a production replacement decision (we kept our production serving unchanged); the output-quality jobs we ran (article, listing, extraction) are not published, so no numbers from them are quoted here.

## Reproduce
```bash
cd recipes/037-qwen4-35b-a3b-nvfp4-vllm-sm120/raw && sha256sum -c SHA256SUMS.txt && cd .. && python3 summary.py
```
