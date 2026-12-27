#!/usr/bin/env python3
"""Recompute recipe 039's tables from raw/. Stdlib only. Usage: python3 summary.py [--markdown]
Medians of 3 requests per build and prompt size; [lowest-highest] of the same 3.
Ends with CHECK OK (on stderr) only if RECIPE.md prints both tables and the statements under them still hold.
The perplexity and task-score columns cannot be recomputed from this repository; only the overlap of the score ranges is checked."""
import csv, os, statistics, sys
RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw")
NAMES = {"q8_0": "Q8_0 (ggml-org)", "q6_k": "Q6_K", "q5_k_m": "Q5_K_M", "q4_k_m": "Q4_K_M", "iq4_xs": "IQ4_XS"}


def read(name):
    with open(os.path.join(RAW, name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


speed, load = read("speed-rows.csv"), read("load-and-quality.csv")


def cell(build, tier, col, digits):
    v = [float(r[col]) for r in speed if r["build"] == build and r["prompt_tier"] == tier]
    assert len(v) == 3, (build, tier)
    return "%.*f [%.*f-%.*f]" % (digits, statistics.median(v), digits, min(v), digits, max(v))


head = ["Build", "File GB", "GPU GiB", "Writing tok/s, 1k prompt", "Writing tok/s, 28k prompt", "Reading tok/s, 1k prompt", "Reading tok/s, 28k prompt"]
rows = [[NAMES[r["build"]], "%.1f" % (int(r["file_bytes"]) / 1e9),
         "%.1f" % ((int(r["gpu_mem_loaded_mib"]) - int(r["gpu_mem_before_mib"])) / 1024),
         cell(r["build"], "1k", "decode_tok_s", 1), cell(r["build"], "32k", "decode_tok_s", 1),
         cell(r["build"], "1k", "prefill_tok_s", 0), cell(r["build"], "32k", "prefill_tok_s", 0)] for r in load]
table = ["| " + " | ".join(r) + " |" for r in [head, ["---"] * len(head)] + rows]
if "--markdown" in sys.argv:
    print("\n".join(table))
else:
    for r in rows:
        print("; ".join("%s: %s" % p for p in zip(head, r)))


def values(build, tier, col):
    return [float(r[col]) for r in speed if r["build"] == build and r["prompt_tier"] == tier]


builds = [r["build"] for r in load]
gpu = {r["build"]: int(r["gpu_mem_loaded_mib"]) - int(r["gpu_mem_before_mib"]) for r in load}
WRITE, READ = "decode_tok_s", "prefill_tok_s"
changes = [("GPU memory", gpu)] + [
    (name, {b: statistics.median(values(b, tier, col)) for b in builds})
    for name, tier, col in (("Writing, 1k prompt", "1k", WRITE), ("Writing, 28k prompt", "32k", WRITE),
                            ("Reading, 1k prompt", "1k", READ), ("Reading, 28k prompt", "32k", READ))]
lines = table + ["| %s | %s |" % (name, " | ".join("%+.1f%%" % ((v[b] / v["q8_0"] - 1) * 100) for b in builds[1:])) for name, v in changes]
long = [int(r["prompt_tokens"]) for r in speed if r["prompt_tier"] == "32k"]
lines.append("the real prompts were {:,} to {:,} tokens".format(min(long), max(long)))
lines.append("(%s windows of 512 tokens)" % "/".join(sorted({r["perplexity_windows"] for r in load})))
# Which models reasoned, whatever the request asked for.
for r in read("thinking.csv"):
    share = "0" if r["reasoning_tokens"] == "0" else "{:,} of {:,} ({})".format(int(r["reasoning_tokens"]), int(r["output_tokens"]), r["reasoning_token_count"])
    lines.append("| %s | %s | %s of %s | %s |" % (r["model"], r["thinking_in_request"], r["answers_with_reasoning"], r["answers"], share))
with open(os.path.join(RAW, "..", "RECIPE.md"), encoding="utf-8") as f:
    page = f.read()
problems = ["not in RECIPE.md: " + x for x in lines if x not in page]
scores = [[float(r["task_score_pass%d" % i]) for i in (1, 2, 3)] for r in load]
for text, holds in (
        ("all five writing medians are within 1% of Q8_0", all(abs(v[b] / v["q8_0"] - 1) <= 0.01 for _, v in changes[1:3] for b in builds)),
        ("at 28k the slowest IQ4_XS and Q4_K_M run beat the fastest Q8_0 run", all(min(values(b, "32k", READ)) > max(values("q8_0", "32k", READ)) for b in ("iq4_xs", "q4_k_m"))),
        ("Q6_K was slower at 28k", changes[4][1]["q6_k"] < changes[4][1]["q8_0"]),
        ("256 output tokens in every request", all(r["completion_tokens"] == "256" for r in speed)),
        ("the task-score ranges of all five builds overlap", max(map(min, scores)) <= min(map(max, scores)))):
    if not holds:
        problems.append("no longer true: " + text)
for p in problems:
    print("PROBLEM:", p, file=sys.stderr)
print("CHECK FAILED" if problems else "CHECK OK", file=sys.stderr)
sys.exit(1 if problems else 0)
