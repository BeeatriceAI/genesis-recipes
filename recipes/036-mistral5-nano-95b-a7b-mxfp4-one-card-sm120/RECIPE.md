# Recipe 036: Serving a 95B-A7B open-weight mixture-of-experts model (MXFP4) on one 96 GB-class workstation GPU (SM120 architecture, driver 580)

> Label in this repo: MEASURED for the throughput, recall and functional-check numbers (one run each, raw files in `raw/`), REPORTED for the memory figures and the engine details (taken from the engine start-up log, which is not published because it contains local paths). DRAFT v0.1.

Written 2026-12-21 from a run on 2026-12-18. The model is the publisher's `NemoChonk-Nano-95B-A7B-Preview` (Mistral 5 Nano). We did not record its licence; read the model card before any use. We publish no weights.

## What ran
- Weights: the publisher's official repo, 59.0 GiB, downloaded with a resumable script and sha256-checked.
- Engine: the publisher's vLLM fork at commit `16916ca` plus an open draft pull request (#7 on that fork, by a contributor, confirmed by other testers) that adds the SM12x architecture to three capability checks. We read the ten-line diff before applying it. Precompiled wheel, no compile; torch 2.14 with CUDA 13.
- Two workarounds were needed: `pip install runai-model-streamer` (the fork's config check imports it) and `--mm-encoder-attn-backend TORCH_SDPA` (the shipped FlashAttention-2 build for the image encoder failed here with "the provided PTX was compiled with an unsupported toolchain").
- Command: `raw/serve_nano.sh` (placeholder paths).

## Numbers (single run each, one machine, 600 requested output tokens)
| Concurrent users | Total tokens/s | Per user |
|---|---|---|
| 1 | 101.1 | 101.1 |
| 4 | 309.4 | 77.4 |
| 16 | 847.5 | 53.0 |

Source: `raw/nano-run2-throughput.redacted.json`. The model ran with its default low reasoning effort on an otherwise idle card.

Needle recall: a 125,023-token prompt, answered correctly in 12.1 s (`raw/nano-recall-125k.redacted.json`). We served a 262,144-token window in this run; the model card states a larger trained window, which we did not test.

Functional checks (`raw/nano-run1-functional.redacted.json`): tool call, image input, Spanish translation and JSON output all passed. Tool call 2.8 s, image 2.4 s, Spanish 4.3 s, JSON 1.4 s.

Memory (REPORTED, start-up log): weights 59.09 GiB, 20.48 GiB of KV cache at `--gpu-memory-utilization 0.90`, about 84 GB in use; load, warm-up and graph capture about 3 minutes from a cold page cache.

## Comparator, and why it is not a fair race
`raw/qwen4-llamacpp-comparator.redacted.json` is a different model (Qwen4-35B-A3B, Q8 GGUF) on a different engine (llama.cpp, four slots) on a card shared with three other models: 130.5 tokens/s with one user, 350.1 with four, 349.5 with sixteen (slot-limited). Do not read it as a model ranking. Its needle prompt was 130,925 tokens, not 125,023.

## Gotchas we hit
- Reasoning tokens count against `max_tokens`. With a small budget the reply content can be empty. Set it to 4,000 to 6,000 or more, or lower the reasoning effort per request. (REPORTED: one long-article run ended with no final text for this reason; the run is not in `raw/`.)
- The publisher's recommended sampling is temperature 1.0, top_p 1.0, min_p 0.005.

## What this does not show
Output quality beyond four pass/fail checks; any claim about the preview becoming a production default (we did not swap it in); more than one sample per cell; behaviour above 262,144 tokens.

## Reproduce
```bash
cd recipes/036-mistral5-nano-95b-a7b-mxfp4-one-card-sm120/raw && sha256sum -c SHA256SUMS.txt
python3 -c "import json;d=json.load(open('nano-run2-throughput.redacted.json'));print({k:d[k]['total_tok_s'] for k in ('tps1','tps4','tps16')})"
```
