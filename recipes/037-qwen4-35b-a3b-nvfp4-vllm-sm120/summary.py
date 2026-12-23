#!/usr/bin/env python3
"""Recompute the speed table of recipe 037 from raw/ and check the pass results it states. Stdlib only.
Run from this folder: python3 summary.py
It reads each run's total tokens/s, checks it against total tokens / wall time (the raw files round the
wall time to 0.1 s, so this is a consistency check within that rounding, not an exact recomputation),
prints the largest difference between the two runs, and ends with CHECK OK only if RECIPE.md prints these numbers. One run per cell."""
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


run0 = load("run1-no-tool-parser.redacted.json")
run1 = load("run2-tool-parser-on.redacted.json")
for users in (1, 4, 16):
    a, b = speed(run0, users), speed(run1, users)
    quoted("| {} | {:,} | {:,} | {} |".format(users, a["total_tok_s"], b["total_tok_s"], b["per_user_tok_s"]))
spread = max(abs(run0[k]["total_tok_s"] - run1[k]["total_tok_s"]) / run0[k]["total_tok_s"] * 100 for k in ("tps1", "tps4", "tps16"))
print("largest difference between runs: %.1f percent of run 1" % spread)
four = abs(run0["tps4"]["total_tok_s"] - run1["tps4"]["total_tok_s"]) / run0["tps4"]["total_tok_s"] * 100
quoted("The two runs agree within %d percent (the 4-user figures differ by %.1f percent" % (int(spread) + 1, four))
for name, run in (("run 1", run0), ("run 2", run1)):
    quoted("harness prompt was {:,} tokens".format(run["recall125k"]["prompt_tokens"]))
    passed(name, run, ["vision", "spanish", "json", "recall125k"])
passed("run 2", run1, ["toolcall"])
if run0["toolcall"]["pass_"] is not False or "HTTPError 400" not in run0["toolcall"]["error"]:
    problems.append("run 1: the page says the tool call returned HTTP 400")
for p in problems:
    print("PROBLEM:", p)
print("CHECK FAILED" if problems else "CHECK OK")
sys.exit(1 if problems else 0)
