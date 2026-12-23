# Recipe 038: Does a new 20 GB mixture-of-experts checkpoint run on one 96 GB-class workstation GPU (SM120 architecture, driver 580)? An engine check

> Label in this repo: MEASURED for throughput and the functional checks (two runs, raw files in `raw/`). DRAFT v0.1, PARTIAL and honest: this is an engine check, not a quality verdict. Two quality checks (lettering OCR) failed or were unresolved and are not published.

Written 2026-12-21 from runs on 2026-12-18. Model: `thinkingmachines/Inkling-2-Mini`, ungated, Apache-2.0 per its card (recorded before serving), 20.2 GB mixed NVFP4 and MXFP8 safetensors, trained context 1,048,576 tokens. We publish no weights.

## What ran
The same official vLLM nightly environment as recipe 037. The architecture resolved with no workaround on SM120. Exclusive card lease, CPU-temperature gate (CPU peak 78.2 C).

## Numbers (single run each, 600 requested output tokens)
| Users | Run 1 total tok/s | Run 3 total tok/s | Run 3 per user |
|---|---|---|---|
| 1 | 162.8 | 162.6 | 162.6 |
| 4 | 456.2 | 458.4 | 114.6 |
| 16 | 970.0 | 1,200.8 | 75.0 |

Sources: `raw/run1-no-tool-parser.redacted.json`, `raw/run3-recipe-flags.redacted.json`. The 16-user figure moved by about 24 percent between runs (the flags changed between them: run 3 used the model card's reasoning and tool parsers and a larger batched-token limit); treat 970 to 1,201 as the honest range from two samples.

## Functional checks
Run 1 (no tool parser): tool call HTTP 400, other checks passed. Run 3 (recipe flags): tool call, image input, Spanish and JSON passed. Needle recall passed at 61,422 and 61,423 prompt tokens, so it is not a 125K test. In run 1 the published answer field is cut off before any code word, so that one pass cannot be checked from the file.

## What this does not show
Output quality. With the recipe flags the lettering-OCR check still returned empty content (unresolved; cause not found). Not a replacement decision; nothing here ran in production.

## Reproduce
```bash
cd recipes/038-inkling-2-mini-vllm-sm120-engine-check/raw && sha256sum -c SHA256SUMS.txt && cd .. && python3 summary.py
```
