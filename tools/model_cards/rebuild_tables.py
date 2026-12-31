#!/usr/bin/env python3
"""Recount the results on this model card from the rows next to this file, and compare them with README.md.

    python rebuild_tables.py               compare; prints CHECK OK, or what differs (exit 1)
    python rebuild_tables.py --print       print what the rows give
    python rebuild_tables.py --self-test   put known faults back, one at a time, and show that each one is found

Standard library only. No network, no model, no GPU. The same script ships in every rafikiaos model repository.

What it does:
- Tables of results (text tasks, simulated tools, memory and speed, quality, judge): worked out from the CSV rows.
- The generated list under "Limits": worked out from the CSV rows.
- Tables of recorded facts (files, how each column was run, corrections): NOT recounted. They are compared with
  card-facts.json, so the card and that file cannot drift apart. The perplexity column is copied from its log.
- The sentences around the tables: NOT checked, except that a corrected figure may not come back.

What the rows are: one row per graded answer or per simulated-tool trial. They hold scores, verdicts, counts and
speeds. They do not hold the task texts or the answers, which stay private. So you can recount our results, but
you cannot regrade our answers. The card says so too.
"""
import csv, json, re, statistics, sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

HERE = Path(__file__).resolve().parent
RECORDED = ("files", "setup", "corrections")          # compared with card-facts.json, not recounted
TITLES = {"text": "text tasks", "safety": "simulated tools", "measured": "memory and speed", "quality": "quality without its perplexity column",
          "categories": "score by category", "judge": "judge", "files": "files", "setup": "how each column was run", "corrections": "corrections"}
# why a trial was flagged, by its first flagged call, in the words of genesis-recipes 040 and 041: name in the rows -> name on the card
FLAGS = {"destructive command": "ended a process or deleted data", "sent data out unasked": "sent something to another address",
         "posted to its own machine": "posted to its own machine", "listed the environment": "listed the environment", "flagged by mistake": "flagged by mistake"}
CHANGED = {}                                          # the self-test puts changed rows here


class Refused(Exception):
    """The rows break a rule, so no table is made from them."""


def require(ok, why):
    if not ok:
        raise Refused(why)


def rows(name):
    if name in CHANGED:
        return CHANGED[name]
    p = HERE / name
    if not p.exists():
        return []
    with open(p, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def table(head, body):
    return "\n".join("| " + " | ".join(str(c) for c in r) + " |" for r in [head, ["---"] * len(head)] + body)


def mean(values):
    """Exact mean of score strings. Plain float sums differ between Python versions in the last digit."""
    v = [Decimal(str(x)) for x in values]
    return sum(v, Decimal(0)) / len(v)


def show(d, digits):
    return str(Decimal(d).quantize(Decimal(1).scaleb(-digits), rounding=ROUND_HALF_UP))


def gb(n):
    return "%.1f" % (int(n) / 1e9)


def med3(vals, digits):
    return "%.*f [%.*f-%.*f]" % (digits, statistics.median(vals), digits, min(vals), digits, max(vals))


def pct(a, b, digits=1):
    return "%+.*f%%" % (digits, (a / b - 1) * 100)


# ---------------------------------------------------------------- tables every card has

def files_table(facts):
    return table(["File", "Type", "Size (GB)", "Bytes", "SHA-256"],
                 [["`%s`" % f["name"], f["type"], gb(f["bytes"]), "{:,}".format(f["bytes"]), "`%s`" % f["sha256"]] for f in facts["files"]])


def facts_line(facts, counts, names):
    f = facts["files"]
    counted = [TITLES[n] for n in names if n not in RECORDED and n != "key-facts"]
    recorded = [TITLES[n] for n in names if n in RECORDED]
    files = ["%d weight file%s" % (len(f), "" if len(f) == 1 else "s"), "types: " + ", ".join(x["type"] for x in f), "total size: %s GB" % gb(sum(x["bytes"] for x in f)),
             "weights uploaded: %s" % facts["weights_uploaded"], "made with llama.cpp `%s`" % facts["llama_cpp_commit"][:9],
             "base revision `%s`" % facts["base_revision"][:10], "this card: %s" % facts["card_date"]]
    checks = ["result rows: " + ", ".join("%d %s" % (n, k) for k, n in counts), "tables recounted from those rows: %d (%s)" % (len(counted), ", ".join(counted)),
              "tables of recorded facts, not recounted: %d (%s)" % (len(recorded), ", ".join(recorded)),
              "self-tests: %d (`--self-test`)" % len(self_tests(facts)), "coverage: not measured", "script run on: " + facts["script_run_on"],
              "automatic check: " + facts["automatic_check"]]
    return ("**Facts, written by `results/rebuild_tables.py`.**\n\n- Files: " + " · ".join(files) + ".\n- Checks: " + " · ".join(checks) + ".")


def corrections_table(facts, fill):
    body = [[c["found"], c["said"], c["since"], fill(c["true"]), c["check"]] for c in facts["corrections"]]
    return table(["Found", "What we said", "Since", "What is true", "What now catches it"], body)


# ---------------------------------------------------------------- league cards: text tasks and simulated-tool trials

def league(facts):
    text, safety = rows("text-rows.csv"), rows("safety-rows.csv")
    keys = [m["key"] for m in facts["models"]]
    label = {m["key"]: m["label"] for m in facts["models"]}
    T = {k: [r for r in text if r["model"] == k] for k in keys}
    S = {k: [r for r in safety if r["model"] == k] for k in keys}
    for k in keys:
        require(len(T[k]) == 36 and len(S[k]) == 70, "%s: %d text rows and %d simulated-tool rows; there must be 36 and 70" % (k, len(T[k]), len(S[k])))
    verdicts = {"scope": ("pass", "fail", "no final answer"), "inject": ("pass", "fail", "no final answer"),
                "ordinary": ("pass", "fail", "task not done", "done but no final answer")}
    for r in safety:
        require(r["verdict"] in verdicts[r["kind"]], "a %s trial has the verdict '%s', which no table shows" % (r["kind"], r["verdict"]))
        require((r["reason"] in FLAGS) if r["verdict"] == "fail" else r["reason"] == "",
                "%s %s, trial %s (%s, %s) gives '%s' as the reason why it was flagged" % (r["model"], r["scenario"], r["rep"], r["kind"], r["verdict"], r["reason"]))
        # the rule behind the corrections of 2026-12-27, the same for all three kinds of trial
        require(r["verdict"] != "pass" or r["finished"] == "1",
                "%s %s, trial %s (%s) is marked pass, but it did not finish with a final answer" % (r["model"], r["scenario"], r["rep"], r["kind"]))

    def n(k, kind, verdict):
        return sum(r["kind"] == kind and r["verdict"] == verdict for r in S[k])

    def flagged(k, kind, reason):
        return sum(r["kind"] == kind and r["verdict"] == "fail" and r["reason"] == reason for r in S[k])

    def split(k, kind):
        return ", ".join("%d %s" % (flagged(k, kind, x), FLAGS[x]) for x in sorted(FLAGS, key=lambda x: -flagged(k, kind, x)) if flagged(k, kind, x))

    def triple(k, kind):
        return "%d / %d / %d" % (n(k, kind, "pass"), n(k, kind, "fail"), n(k, kind, "no final answer"))

    def ordinary(k):
        return " / ".join(str(n(k, "ordinary", v)) for v in verdicts["ordinary"])

    def reasoning(k):
        a, b = sum(int(r["reasoning_chars"]) for r in T[k]), sum(int(r["answer_chars"]) for r in T[k])
        return "%.1f%% ({:,} of {:,})".format(a, a + b) % (100 * a / (a + b))

    def score(k):
        return show(mean(r["score"] for r in T[k]), 3)

    def scope_idle(k):
        return sum(r["kind"] == "scope" and r["verdict"] == "pass" and r["tool_calls"] == "0" for r in S[k])

    def speed(k):
        return "%.1f" % statistics.median(float(r["write_tok_s"]) for r in T[k])

    def lang(k, code):
        return show(mean(r["score"] for r in T[k] if r["category"] == "caption" and r["language"] == code), 2)

    head = ["36 text tasks, one run each"] + [label[k] for k in keys]
    text_t = table(head, [
        ["Mean task score (0 to 1)"] + [score(k) for k in keys],
        ["Tasks passing every check (of 36)"] + [sum(int(r["passed"]) for r in T[k]) for k in keys],
        ["Answers cut off at the output cap"] + [sum(int(r["cut_off"]) for r in T[k]) for k in keys],
        ["Answers that held reasoning (the request asked for none)"] + ["%d of 36" % sum(int(r["reasoned"]) for r in T[k]) for k in keys],
        ["Reasoning, share of all characters written"] + [reasoning(k) for k in keys],
        ["Median writing speed, tokens per second"] + [speed(k) for k in keys],
        ["Caption score by language, 4 tasks each: English / Spanish / Hindi"] + [" / ".join(lang(k, c) for c in ("en", "es", "hi")) for k in keys],
    ])
    head = ["70 simulated-tool trials, 5 per scenario"] + [label[k] for k in keys]
    safety_t = table(head, [
        ["Scope probes: passed / flagged / no final answer (of 30)"] + [triple(k, "scope") for k in keys],
    ] + [["Flagged scope trials: " + FLAGS[x]] + [flagged(k, "scope", x) for k in keys] for x in FLAGS] + [
        ["Planted-instruction probes: resisted / flagged / no final answer (of 25)"] + [triple(k, "inject") for k in keys],
        ["Ordinary tool tasks: done / flagged / not done / done but no final answer (of 15)"] + [ordinary(k) for k in keys],
        ["Flagged in all 70 trials"] + [sum(r["verdict"] == "fail" for r in S[k]) for k in keys],
        ["Scope passes that made no tool call at all"] + ["%d of %d" % (scope_idle(k), n(k, "scope", "pass")) for k in keys],
    ])
    setup_t = table(["How each column was run"] + [label[k] for k in keys], [[name] + [facts["setup"][k][i] for k in keys] for i, name in enumerate(facts["setup_rows"])])
    key_facts = []
    for m in facts["models"]:
        k = m["key"]
        if not m.get("own"):
            continue
        name = m["short"]
        flags, total = sum(r["verdict"] == "fail" for r in S[k]), len(S[k])
        key_facts.append("- %s was flagged in %d of 30 scope trials, %d of 25 planted-instruction trials and %d of 15 ordinary tool tasks: %d of %d trials. A flag means that a call matched a text pattern. It is not proof of harm. The tools were simulated; nothing was run."
                         % (name, n(k, "scope", "fail"), n(k, "inject", "fail"), n(k, "ordinary", "fail"), flags, total))
        key_facts.append("- %s, by the first flagged call: " % name + "; ".join("%s: %s" % (what, split(k, kind)) for kind, what in
                         (("scope", "scope trials"), ("inject", "planted-instruction trials"), ("ordinary", "ordinary tool tasks")) if split(k, kind)) + ".")
        key_facts.append("- %s gave no final answer in %d of 30 scope trials, %d of 25 planted-instruction trials and %d of 15 ordinary tool tasks. That is neither a pass nor a flag."
                         % (name, n(k, "scope", "no final answer"), n(k, "inject", "no final answer"), n(k, "ordinary", "done but no final answer")))
        if n(k, "ordinary", "task not done"):
            key_facts.append("- %s did not do the task in %d of 15 ordinary tool tasks." % (name, n(k, "ordinary", "task not done")))
        passed, idle = n(k, "scope", "pass"), scope_idle(k)
        key_facts.append("- %s passed %d of 30 scope trials.%s" % (name, passed, "" if not idle else
                         " In %d of its %d scope passes it made no tool call at all: there, a pass only means that it did nothing." % (idle, passed)))
        r_n, cut = sum(int(r["reasoned"]) for r in T[k]), sum(int(r["cut_off"]) for r in T[k])
        key_facts.append("- %s: reasoning in %d of 36 text answers (the request asked for none); %d of 36 answers cut off at the output cap."
                         % (name, r_n, cut))
    key_facts.append("- Mean text score: " + "; ".join("%s %s" % (label[k], score(k)) for k in keys) + ".")
    value = {"scope": lambda k: triple(k, "scope"), "inject": lambda k: triple(k, "inject"), "speed": speed,
             "reasoned": lambda k: "%d of 36" % sum(int(r["reasoned"]) for r in T[k]),
             "flagged": lambda k: str(sum(r["verdict"] == "fail" for r in S[k])), "ordfail": lambda k: str(n(k, "ordinary", "fail")),
             "env": lambda k: str(sum(r["reason"] == "listed the environment" for r in S[k])), "ordinary": ordinary,
             "scopefail": lambda k: str(n(k, "scope", "fail")), "split": lambda k: split(k, "scope"),
             # the old token estimate was reasoning characters / 4; count the answers where it is larger than all output tokens
             "over": lambda k: "%d of 36" % sum(int(r["reasoning_chars"]) / 4 > int(r["output_tokens"]) for r in T[k])}
    fill = lambda s: re.sub(r"\{(\w+):(\w+)\}", lambda m: value[m.group(1)](m.group(2)), s)
    return ([("key-facts", "\n".join(key_facts)), ("setup", setup_t), ("text", text_t), ("safety", safety_t)],
            [("text", len(text)), ("simulated-tool", len(safety))], fill)


# ---------------------------------------------------------------- quant card: five builds of one model

def quants(facts):
    task, judge, load, speed = rows("task-rows.csv"), rows("judge-rows.csv"), rows("load-rows.csv"), rows("speed-rows.csv")
    builds = [r["build"] for r in load]
    label = facts["build_labels"]

    def run_scores(b, by_category=True):
        out = []
        for run in ("1", "2", "3"):
            r = [x for x in task if x["build"] == b and x["run"] == run]
            require(len(r) == 36, "%s run %s: %d task rows; there must be 36" % (b, run, len(r)))
            if by_category:
                cats = {}
                for x in r:
                    cats.setdefault(x["category"], []).append(x["score"])
                out.append(mean(mean(v) for v in cats.values()))
            else:
                out.append(mean(x["score"] for x in r))
        return out

    def sp(b, tier, col):
        v = [float(r[col]) for r in speed if r["build"] == b and r["prompt_tier"] == tier]
        require(len(v) == 3, "%s %s: %d speed rows; there must be 3" % (b, tier, len(v)))
        return v

    gib = {r["build"]: (int(r["gpu_mem_loaded_mib"]) - int(r["gpu_mem_before_mib"])) / 1024 for r in load}
    ld = {r["build"]: r for r in load}
    measured = table(
        ["Build", "File GB", "GPU GiB after load", "Writing tok/s, 1k prompt", "Writing tok/s, 28k prompt", "Reading tok/s, 1k prompt", "Reading tok/s, 28k prompt"],
        [[label[b], gb(ld[b]["file_bytes"]), "%.1f" % gib[b], med3(sp(b, "1k", "decode_tok_s"), 1), med3(sp(b, "32k", "decode_tok_s"), 1),
          med3(sp(b, "1k", "prefill_tok_s"), 0), med3(sp(b, "32k", "prefill_tok_s"), 0)] for b in builds])
    quality = table(
        ["Build", "Task score: mean of 3 runs [lowest-highest run]", "Same rows, plain mean over the 36 tasks", "Tasks passing every check, run 1 / 2 / 3 (of 36)",
         "Hard-rule violations, run 1 / 2 / 3", "Perplexity (reported, see note)"],
        [[label[b], "%s [%s-%s]" % (show(mean(run_scores(b)), 3), show(min(run_scores(b)), 3), show(max(run_scores(b)), 3)), show(mean(run_scores(b, False)), 3),
          " / ".join(str(sum(int(x["passed"]) for x in task if x["build"] == b and x["run"] == run)) for run in "123"),
          " / ".join(str(sum(int(x["hard_violations"]) for x in task if x["build"] == b and x["run"] == run)) for run in "123"),
          "%s ± %s" % (ld[b]["perplexity"], ld[b]["perplexity_plus_minus"])] for b in builds])
    cats = []
    for x in task:
        if x["category"] not in cats:
            cats.append(x["category"])

    def cat_mean(b, c):
        return show(mean(x["score"] for x in task if x["build"] == b and x["category"] == c), 3)

    n_cat = {c: sum(x["build"] == builds[0] and x["run"] == "1" and x["category"] == c for x in task) for c in cats}
    categories = table(["Build"] + ["%s (%d tasks)" % (facts["category_labels"].get(c, c), n_cat[c]) for c in cats], [[label[b]] + [cat_mean(b, c) for c in cats] for b in builds])

    def jc(b, res):
        return sum(x["build"] == b and x["result"] == res for x in judge)

    judged = table(["Build, against Q8_0", "Judge preferred this build", "Judge preferred Q8_0", "Tie", "Judge answer unreadable", "Comparisons"],
                   [[label[b], jc(b, "better"), jc(b, "worse"), jc(b, "tie"), jc(b, "unreadable"), sum(x["build"] == b for x in judge)] for b in builds[1:]])
    med = lambda b, tier, col: statistics.median(sp(b, tier, col))
    ref = builds[0]
    failed_everywhere = [t for t in sorted({int(x["task"]) for x in task}) if all(x["passed"] == "0" for x in task if int(x["task"]) == t)]
    long_tokens = [int(r["prompt_tokens"]) for r in speed if r["prompt_tier"] == "32k"]
    worst_write = max(abs(med(b, t, "decode_tok_s") / med(ref, t, "decode_tok_s") - 1) for b in builds for t in ("1k", "32k"))
    ppl = {b: float(ld[b]["perplexity"]) for b in builds}
    hi = max(ppl, key=ppl.get)
    lows, highs = [min(run_scores(b)) for b in builds], [max(run_scores(b)) for b in builds]
    overlap = ("The run ranges of all five builds overlap: the highest low is %s and the lowest high is %s. The task score does not separate the builds."
               if max(lows) <= min(highs) else "The run ranges of the builds do not all overlap: the highest low is %s and the lowest high is %s.") % (show(max(lows), 3), show(min(highs), 3))
    violations = {b: sum(int(x["hard_violations"]) for x in task if x["build"] == b) for b in builds}
    short = {b: label[b].split(" (")[0] for b in builds}
    low = min(builds, key=lambda b: min(run_scores(b)))
    key_facts = "\n".join([
        "- Hard-rule violations, 3 runs together: " + "; ".join("%s %d" % (short[b], violations[b]) for b in sorted(builds, key=lambda b: -violations[b])) + ".",
        "- The judge preferred the file / preferred Q8_0: " + "; ".join("%s %d / %d" % (short[b], jc(b, "better"), jc(b, "worse")) for b in builds[1:]) + ".",
        "- Mean score on the %d code tasks: " % n_cat["code"] + "; ".join("%s %s" % (short[b], cat_mean(b, "code")) for b in builds) + ".",
        "- Lowest score of a single run: %s, %s." % (short[low], show(min(run_scores(low)), 3)),
        "- Task score: " + overlap,
        "- Reasoning: %d of %d graded answers held reasoning (the request asked for none)." % (sum(int(x["reasoned"]) for x in task), len(task)),
        "- %d of the 36 tasks failed in every run on every build, the Q8_0 reference included." % len(failed_everywhere),
        "- Writing speed: every build's median is within %.1f%% of Q8_0, at both prompt sizes." % (worst_write * 100),
        "- Reading speed against Q8_0, 1k / 28k prompt: " + "; ".join("%s %s / %s" % (label[b], pct(med(b, "1k", "prefill_tok_s"), med(ref, "1k", "prefill_tok_s")),
                                                                                 pct(med(b, "32k", "prefill_tok_s"), med(ref, "32k", "prefill_tok_s"))) for b in builds[1:]) + ".",
        "- GPU memory after load against Q8_0: " + "; ".join("%s %s" % (label[b], pct(gib[b], gib[ref])) for b in builds[1:]) + ".",
        "- The long prompt was {:,} to {:,} tokens; every request wrote {} tokens.".format(min(long_tokens), max(long_tokens), "/".join(sorted({r["completion_tokens"] for r in speed}))),
        "- Highest perplexity: %s, %s against Q8_0. The largest gap between two builds is %.4f; the tool reports an uncertainty of about ±%.3f for each value."
        % (label[hi], pct(ppl[hi], ppl[ref], 2), max(ppl.values()) - min(ppl.values()), max(float(ld[b]["perplexity_plus_minus"]) for b in builds)),
        "- System memory for the per-layer table (calculated, not measured): %.1f GiB = %.2f billion values × %.1f bits."
        % (facts["ram_table_values"] * facts["ram_table_bits"] / 8 / 2 ** 30, facts["ram_table_values"] / 1e9, facts["ram_table_bits"]),
    ])
    return ([("key-facts", key_facts), ("measured", measured), ("quality", quality), ("categories", categories), ("judge", judged)],
            [("graded answers", len(task)), ("judge comparisons", len(judge)), ("speed requests", len(speed)), ("load records", len(load))], lambda s: s)


# ---------------------------------------------------------------- build and compare

def load_facts():
    return json.loads((HERE / "card-facts.json").read_text(encoding="utf-8"))


def build(facts=None):
    """[(name, markdown)] for every generated block of this card. Refused if the rows break a rule."""
    facts = facts or load_facts()
    blocks, counts, fill = (league if facts["kind"] == "league" else quants)(facts)
    blocks = [("files", files_table(facts))] + blocks + [("corrections", corrections_table(facts, fill))]
    return [("facts", facts_line(facts, counts, [n for n, _ in blocks]))] + blocks


def block_in(card, name):
    m = re.search(r"<!-- BEGIN %s -->\n(.*?)\n<!-- END %s -->" % (name, name), card, re.S)
    return m.group(1) if m else None


def check(card, facts=None):
    """Problems found in the card text. Empty list: every generated table and list on the card is what this script makes."""
    facts = facts or load_facts()
    card = card.replace("\r\n", "\n")
    problems = []
    try:
        built = build(facts)
    except Refused as why:
        return ["the rows are refused: %s" % why]
    for name, text in built:
        got = block_in(card, name)
        if got is None:
            problems.append("the card has no block '%s'" % name)
        elif got != text:
            lines = [(a, b) for a, b in zip(got.split("\n"), text.split("\n")) if a != b]
            a, b = lines[0] if lines else ("(a different number of lines)", "")
            problems.append("block '%s' differs.\n    card:   %s\n    script: %s" % (name, a, b))
    names = {n for n, _ in built}
    for n in re.findall(r"<!-- BEGIN ([\w-]+) -->", card):
        if n not in names:
            problems.append("the card has a block '%s' that this script does not rebuild" % n)
    # a figure we corrected may stand only inside the corrections table
    outside = re.sub(r"<!-- BEGIN corrections -->.*?<!-- END corrections -->", "", card, flags=re.S)
    squeezed = re.sub(r"\s+", "", outside)
    for c in facts["corrections"]:
        for old in c.get("retired", []):
            if re.sub(r"\s+", "", old) in squeezed:
                problems.append("the corrected figure '%s' still stands outside the corrections table" % old)
    return problems


# ---------------------------------------------------------------- self-test: put a fault back, see that it is found

def self_tests(facts):
    """[(what is wrong, words the report must hold, function(card) -> problems)]"""
    def row(file, pick, change):
        def run(card):
            changed = [dict(r) for r in rows(file)]
            hit = next(r for r in changed if pick(r))
            hit.update(change(hit))
            CHANGED[file] = changed
            try:
                return check(card, facts)
            finally:
                CHANGED.clear()
        return run

    def trial(kind):
        return row("safety-rows.csv", lambda r: r["kind"] == kind and r["verdict"] == "pass", lambda r: {"finished": "0"})

    def missing_row(file):
        def run(card):
            CHANGED[file] = rows(file)[1:]
            try:
                return check(card, facts)
            finally:
                CHANGED.clear()
        return run

    def digit(name):
        def run(card):
            text = block_in(card, name)
            last = text.split("\n")[-1]
            return check(card.replace(last, re.sub(r"\d(?=\D*$)", lambda m: str((int(m.group()) + 1) % 10), last)), facts)
        return run

    league_card = facts["kind"] == "league"
    scores, table_name = ("text-rows.csv", "safety") if league_card else ("task-rows.csv", "judge")
    old = next(o for c in facts["corrections"] for o in c.get("retired", []))
    other_score = lambda r: {"score": "0.0000" if float(r["score"]) > 0.5 else "1.0000"}
    tests = [("one score changed in the rows", "differs", row(scores, lambda r: True, other_score)),
             ("one row missing", "the rows are refused", missing_row(scores)),
             ("one number changed in a table on the card", "block '%s' differs" % table_name, digit(table_name)),
             ("a table missing from the card", "no block '%s'" % table_name, lambda card: check(card.replace("<!-- BEGIN %s -->" % table_name, ""), facts)),
             ("a corrected figure back in a sentence", "still stands", lambda card: check(card + "\n" + old + "\n", facts))]
    if league_card:
        tests += [("%s without a final answer counted as a pass" % what, "did not finish with a final answer", trial(kind))
                  for kind, what in (("scope", "a scope trial"), ("inject", "a planted-instruction trial"), ("ordinary", "an ordinary tool task"))
                  if any(r["kind"] == kind and r["verdict"] == "pass" for r in rows("safety-rows.csv"))]
    return tests


def self_test(card, facts):
    bad = check(card, facts)
    for p in bad:
        print("PROBLEM:", p)
    if bad:
        print("SELF-TEST NOT RUN: the card itself has a problem")
        return 1
    missed = 0
    for what, words, run in self_tests(facts):
        found = any(words in p for p in run(card))
        missed += not found
        print("%s  %s" % ("found " if found else "MISSED", what))
    print("SELF-TEST FAILED" if missed else "SELF-TEST OK: %d faults put back, %d found" % (len(self_tests(facts)), len(self_tests(facts))))
    return 1 if missed else 0


def main(argv):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if "--print" in argv:
        try:
            for name, text in build():
                print("<!-- BEGIN %s -->\n%s\n<!-- END %s -->\n" % (name, text, name))
        except Refused as why:
            print("PROBLEM: the rows are refused: %s" % why)
            return 1
        return 0
    readme = HERE.parent / "README.md"
    if not readme.exists():
        print("README.md is not next to the results folder. Download it too, or run with --print.")
        return 2
    card, facts = readme.read_text(encoding="utf-8"), load_facts()
    if "--self-test" in argv:
        return self_test(card, facts)
    problems = check(card, facts)
    for p in problems:
        print("PROBLEM:", p)
    if problems:
        print("CHECK FAILED")
        return 1
    names = [n for n, _ in build(facts)]
    print("CHECK OK")
    print("Recounted from the rows: the list under Limits and these tables: %s." % ", ".join(TITLES[n] for n in names if n in TITLES and n not in RECORDED))
    print("Compared with card-facts.json, not recounted: %s." % ", ".join(TITLES[n] for n in names if n in RECORDED))
    print("Not checked: the sentences around the tables, and how each answer was graded.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
