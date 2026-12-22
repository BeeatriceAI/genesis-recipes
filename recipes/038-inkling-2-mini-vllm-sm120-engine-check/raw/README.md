# raw files for recipe 038

| File | What it is |
|---|---|
| `run1-no-tool-parser.redacted.json` | first run: no tool-call parser chosen (HTTP 400); throughput at 1/4/16 users |
| `run3-recipe-flags.redacted.json` | third run with the model card recipe flags (tool call passes); throughput again |

## Redaction (named, no number changed)
Each `*.redacted.json` is the harness output of one run with the `text` field of each check replaced by `[omitted: model output text]` (those texts describe a private image and are not needed for any number). Timings, token counts, pass flags and needle-recall fields are unchanged. The unredacted originals are not published; their SHA-256 values, for anyone we later show them to:

| Redacted file | SHA-256 of the unredacted original |
|---|---|
| `run1-no-tool-parser.redacted.json` | `dbeb333f8d7c20aac218c68579db1abf16530873774158807ff7aadc243c35fc` |
| `run3-recipe-flags.redacted.json` | `e1f87dd668c814e19b53ad8a592c99ffc2b6a632e9742c0997b50453fceb4617` |

