#!/usr/bin/env python3
"""Recompute the speed table of recipe 036 from raw/ and check the pass results it states. Stdlib only.
Run from this folder: python3 summary.py
It reads each run's total tokens/s, checks it against total tokens / wall time (the raw files round the
wall time to 0.1 s, so this is a consistency check within that rounding, not an exact recomputation),
 and ends with CHECK OK only if RECIPE.md prints these numbers. One run per cell."""
import json
import re
import sys


def load(name):
    with open("raw/" + name, encoding="utf-8") as f:
        return json.load(f)


with open("RECIPE.md", encoding="utf-8") as f:
    page = f.read()
problems = []


def quoted(text):
    print(text)
    if text not in page:
        problems.append("not in RECIPE.md: " + text)


def speed(run, users):
    r = run["tps%d" % users]
    low, high = r["total_tokens"] / (r["wall_s"] + 0.05), r["total_tokens"] / (r["wall_s"] - 0.05)
    if not low - 0.05 <= r["total_tok_s"] <= high + 0.05:
        problems.append("tps%d: %s tok/s does not fit %s tokens in %s s" % (users, r["total_tok_s"], r["total_tokens"], r["wall_s"]))
    if r["users"] != users:
        problems.append("tps%d: the row says %s users" % (users, r["users"]))
    if abs(r["total_tok_s"] / users - r["per_user_tok_s"]) > 0.1:
        problems.append("tps%d: per-user figure does not fit the total" % users)
    return r


def passed(name, run, checks):
    """The page says these checks passed: each needs its pass flag, and a recall answer in the form of a code word."""
    for c in checks:
        if run[c]["pass_"] is not True:
            problems.append("%s: %s did not pass" % (name, c))
    if "recall125k" in checks and not re.fullmatch(r"lantern-[0-9]{4}", run["recall125k"]["answer"]):
        problems.append("%s: the recall answer is not a code word" % name)


run0 = load("nano-run2-throughput.redacted.json")
for users in (1, 4, 16):
    r = speed(run0, users)
    quoted("| %d | %s | %s |" % (users, r["total_tok_s"], r["per_user_tok_s"]))
recall = load("nano-recall-125k.redacted.json")["recall125k"]
quoted("a {:,}-token prompt, answered correctly in {} s".format(recall["prompt_tokens"], recall["latency_s"]))
checks = load("nano-run1-functional.redacted.json")
quoted("Tool call {} s, image {} s, Spanish {} s, JSON {} s".format(*(checks[k]["seconds"] for k in ("toolcall", "vision", "spanish", "json"))))
other = load("qwen4-llamacpp-comparator.redacted.json")
quoted("{} tokens/s with one user, {} with four, {} with sixteen".format(*(speed(other, u)["total_tok_s"] for u in (1, 4, 16))))
quoted("Its needle prompt was {:,} tokens, not {:,}".format(other["recall125k"]["prompt_tokens"], recall["prompt_tokens"]))
passed("recall run", {"recall125k": recall}, ["recall125k"])
passed("functional run", checks, ["toolcall", "vision", "spanish", "json"])
for p in problems:
    print("PROBLEM:", p)
print("CHECK FAILED" if problems else "CHECK OK")
sys.exit(1 if problems else 0)
