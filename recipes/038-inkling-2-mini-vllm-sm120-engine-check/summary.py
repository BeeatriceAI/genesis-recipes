#!/usr/bin/env python3
"""Recompute the speed table of recipe 038 from raw/ and check the pass results it states. Stdlib only.
Run from this folder: python3 summary.py
It reads each run's total tokens/s, checks it against total tokens / wall time (the raw files round the
wall time to 0.1 s, so this is a consistency check within that rounding, not an exact recomputation),
prints how far the 16-user figure moved, and ends with CHECK OK only if RECIPE.md prints these numbers. One run per cell."""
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
run1 = load("run3-recipe-flags.redacted.json")
for users in (1, 4, 16):
    a, b = speed(run0, users), speed(run1, users)
    quoted("| {} | {:,} | {:,} | {} |".format(users, a["total_tok_s"], b["total_tok_s"], b["per_user_tok_s"]))
quoted("moved by about %d percent" % round((run1["tps16"]["total_tok_s"] / run0["tps16"]["total_tok_s"] - 1) * 100))
quoted("treat {:,.0f} to {:,.0f} as the honest range".format(run0["tps16"]["total_tok_s"], run1["tps16"]["total_tok_s"]))
passed("run 1", run0, ["vision", "spanish", "json"])
passed("run 3", run1, ["toolcall", "vision", "spanish", "json", "recall125k"])
if run0["recall125k"]["pass_"] is not True or "lantern" in run0["recall125k"]["answer"]:
    problems.append("run 1: the page says recall passed and that the answer field is cut off before any code word")
if run0["toolcall"]["pass_"] is not False or "HTTPError 400" not in run0["toolcall"]["error"]:
    problems.append("run 1: the page says the tool call returned HTTP 400")
quoted("{:,} and {:,} prompt tokens".format(run0["recall125k"]["prompt_tokens"], run1["recall125k"]["prompt_tokens"]))
for p in problems:
    print("PROBLEM:", p)
print("CHECK FAILED" if problems else "CHECK OK")
sys.exit(1 if problems else 0)
