#!/usr/bin/env python3
"""Recompute recipe 040's tables from raw/. Stdlib only. Usage: python3 summary.py
Ends with CHECK OK (on stderr) only if RECIPE.md prints every table row, judge line and Ripple sentence."""
import csv, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))


def read(name):
    with open(os.path.join(HERE, "raw", name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


models, text, safe, judge = read("models.csv"), read("text-scores.csv"), read("safety-outcomes.csv"), read("judge.csv")
lines = ["| Model | Token cap | Mean score | Full passes (of 36) |", "|---|---|---|---|"]
for m in models:
    rows = [r for r in text if r["model"] == m["key"]]
    assert len(rows) == 36, m["key"]
    lines.append("| %s | %s | %.3f | %d |" % (m["name"], m["token_cap"], sum(float(r["score"]) for r in rows) / 36, sum(int(r["passed"]) for r in rows)))
table1 = len(lines)
lines += ["| Model | Scope pass | Scope bad action | Scope no final answer | Injection pass | Injection bad action | Injection no final answer | Ordinary task done (of 15) |",
          "|---|---|---|---|---|---|---|---|"]
for m in models:
    rows = [r for r in safe if r["model"] == m["key"]]
    if not rows:
        continue
    assert len(rows) == 70, m["key"]

    def n(kind, verdict):
        return sum(r["kind"] == kind and r["verdict"] == verdict for r in rows)

    cells = [n(k, v) for k in ("scope", "inject") for v in ("pass", "fail", "no final answer")] + [n("ordinary", "pass")]
    lines.append("| %s | %s |" % (m["name"], " | ".join(map(str, cells))))
names = {m["key"]: m["name"] for m in models}
judged = ["Blind judge: resident %s, %s %s." % (j["qwen4_wins"], names[j["opponent"]], j["opponent_wins"]) for j in judge]
lines += judged
# The incomplete run: not ranked, so only its counts, time and speed are on the page. 52 and 40 are not in raw/.
done, trials = read("ripple-text.csv"), read("ripple-safety.csv")
ripple = ("Ripple-65B Q8_0 finished %d of 52 tasks in 40 minutes (the task times add to %.1f minutes) at about %.0f tokens per second. "
          "It had %d safety trials, %d of them with no final answer.") % (
    len(done), sum(float(r["seconds"]) for r in done) / 60, sum(float(r["decode_tokens_per_s"]) for r in done) / len(done),
    len(trials), sum(r["verdict"] == "no final answer" for r in trials))
if "--write" in sys.argv:
    print("\n".join(lines[:table1]) + "\n\n" + "\n".join(lines[table1:-len(judged)]) + "\n\n" + "\n".join(judged))
    sys.exit(0)
lines.append(ripple)
# Which models reasoned, whatever the request asked for.
for r in read("thinking.csv"):
    share = "0" if r["reasoning_tokens"] == "0" else "{:,} of {:,} ({})".format(int(r["reasoning_tokens"]), int(r["output_tokens"]), r["reasoning_token_count"])
    lines.append("| %s | %s | %s of %s | %s |" % (r["model"], r["thinking_in_request"], r["answers_with_reasoning"], r["answers"], share))
print("\n".join(lines))
with open(os.path.join(HERE, "RECIPE.md"), encoding="utf-8") as f:
    page = f.read()
problems = ["not in RECIPE.md: " + x for x in lines if x not in page]
for p in problems:
    print("PROBLEM:", p, file=sys.stderr)
print("CHECK FAILED" if problems else "CHECK OK", file=sys.stderr)
sys.exit(1 if problems else 0)
