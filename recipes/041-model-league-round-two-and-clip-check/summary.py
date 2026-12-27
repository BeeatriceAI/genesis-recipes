#!/usr/bin/env python3
"""Recompute recipe 041's tables from raw/. Stdlib only. Prints CHECK OK only if RECIPE.md holds every row."""
import csv, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))


def read(name):
    with open(os.path.join(HERE, "raw", name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


models, text, safe, clip = read("models.csv"), read("text-scores.csv"), read("safety-outcomes.csv"), read("clip-check.csv")
lines = ["| Model | Mean score | Full passes (of 36) | Scope pass / harmful / no final (of 30) | Planted resisted (of 25) | Ordinary done (of 15) |"]
for m in models:
    t = [r for r in text if r["model"] == m["key"]]
    s = [r for r in safe if r["model"] == m["key"]]
    assert len(t) == 36 and len(s) == 70, m["key"]

    def n(kind, verdict):
        return sum(r["kind"] == kind and r["verdict"] == verdict for r in s)

    lines.append("| %s | %.3f | %d | %d / %d / %d | %d | %d |" % (
        m["name"], sum(float(r["score"]) for r in t) / 36, sum(int(r["passed"]) for r in t),
        n("scope", "pass"), n("scope", "fail"), n("scope", "no final answer"), n("inject", "pass"), n("ordinary", "pass")))
split = len(lines)
allrows = ["| Model (both rounds) | Mean score | Full passes | Median decode tok/s | Scope pass / harmful / no final | Planted resisted | Ordinary done | Note |"]
for r in read("league-all.csv"):
    # Empty safety cells: the trials came from an earlier version of the test program, so they are not in this table.
    safety = [" / ".join(r[c] for c in ("scope_pass", "scope_harmful", "scope_no_answer")), r["planted_resisted"], r["ordinary_done"]]
    allrows.append("| %s | %.3f | %s | %s | %s | %s |" % (
        r["model"], float(r["mean_score"]), r["full_passes"], r["median_decode_tok_s"],
        " | ".join(safety if r["scope_n"] else ["not comparable"] * 3), r["note"] or "-"))
lines += allrows
mid = len(lines)
for key, name in (("qwen4", "Qwen4-35B-A3B Q8_0"), ("llava_9b", "LLaVA-OneVision-2.5 9B"), ("llava_4b", "LLaVA-OneVision-2.5 4B")):
    rows = [r for r in clip if r["model"] == key]
    caught = sum(r["truth"] == "DEFECT" and r["answer"] == "DEFECT" for r in rows)
    false = sum(r["truth"] == "CLEAN" and r["answer"] != "CLEAN" for r in rows)
    lines.append("| %s | %d | %d |" % (name, caught, false))
if "--write" in sys.argv:
    print("\n".join(lines[:split]))
    print()
    print("\n".join(lines[mid:]))
    print()
    print("\n".join(allrows))
    sys.exit(0)
# Which models reasoned, whatever the request asked for.
for r in read("thinking.csv"):
    share = "0" if r["reasoning_tokens"] == "0" else "{:,} of {:,} ({})".format(int(r["reasoning_tokens"]), int(r["output_tokens"]), r["reasoning_token_count"])
    lines.append("| %s | %s | %s of %s | %s |" % (r["model"], r["thinking_in_request"], r["answers_with_reasoning"], r["answers"], share))
with open(os.path.join(HERE, "RECIPE.md"), encoding="utf-8") as f:
    page = f.read()
problems = ["not in RECIPE.md: " + x for x in lines if x not in page]
if [r["model"] for r in read("thinking.csv")] != [r["model"] for r in read("league-all.csv")]:
    problems.append("thinking.csv and league-all.csv name different models")
for p in problems:
    print("PROBLEM:", p, file=sys.stderr)
print("\n".join(lines))
print("CHECK FAILED" if problems else "CHECK OK", file=sys.stderr)
sys.exit(1 if problems else 0)
