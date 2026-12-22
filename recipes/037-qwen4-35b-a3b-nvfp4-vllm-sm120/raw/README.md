# raw files for recipe 037

| File | What it is |
|---|---|
| `run1-no-tool-parser.redacted.json` | first run: server started WITHOUT a tool-call parser (tool call returns HTTP 400); throughput at 1/4/16 users |
| `run2-tool-parser-on.redacted.json` | rerun with the tool-call and reasoning parsers on (tool call passes); throughput again |

## Redaction (named, no number changed)
Each `*.redacted.json` is the harness output of one run with the `text` field of each check replaced by `[omitted: model output text]` (those texts describe a private image and are not needed for any number). Timings, token counts, pass flags and needle-recall fields are unchanged. The unredacted originals are not published; their SHA-256 values, for anyone we later show them to:

| Redacted file | SHA-256 of the unredacted original |
|---|---|
| `run1-no-tool-parser.redacted.json` | `ddd8a9b2f1a5f1568ea32ac6d2f264d9cd86e9498a1fef799f22dc1fc5c835fa` |
| `run2-tool-parser-on.redacted.json` | `8bd1c65052f3217db0607ece59e87504c44dd3eb8254b01860ddaa22b3373d6d` |

