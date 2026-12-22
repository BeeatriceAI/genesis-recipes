# raw files for recipe 036

| File | What it is |
|---|---|
| `nano-run1-functional.redacted.json` | four functional checks (tool call, image input, Spanish, JSON): pass flags, tokens, seconds |
| `nano-run2-throughput.redacted.json` | 1, 4 and 16 concurrent users, 600 requested output tokens each, plus a 53,623-token needle check |
| `nano-recall-125k.redacted.json` | needle recall at 125,023 prompt tokens, 12.1 s |
| `qwen4-llamacpp-comparator.redacted.json` | the comparison run: a different model, a different engine, a shared card (see recipe) |
| `serve_nano.sh` | the serve command with placeholder paths |

## Redaction (named, no number changed)
Each `*.redacted.json` is the harness output of one run with the `text` field of each check replaced by `[omitted: model output text]` (those texts describe a private image and are not needed for any number). Timings, token counts, pass flags and needle-recall fields are unchanged. The unredacted originals are not published; their SHA-256 values, for anyone we later show them to:

| Redacted file | SHA-256 of the unredacted original |
|---|---|
| `nano-run1-functional.redacted.json` | `057c5705bc44162335325addb375fc435fbd8007d41fb7491a959011530f15b5` |
| `nano-run2-throughput.redacted.json` | `4342e6893c83014cac55c0cf7304e6c7d36d33bd1fcf078357adea092705094c` |
| `nano-recall-125k.redacted.json` | `41e18639a48632b09c1091a7558b014c9f45ef56d54110b5968ffc0226133fa8` |
| `qwen4-llamacpp-comparator.redacted.json` | `fbf90ee3aa90aba61bbe4af5dfc1df32b485b9d794749c6a14a184a15d8d39c0` |

`serve_nano.sh` was rewritten with `$WEIGHTS_DIR` and `$VENV` in place of our local paths; the flags are the ones we ran, plus `--mm-encoder-attn-backend TORCH_SDPA` which our run needed (see the recipe).
