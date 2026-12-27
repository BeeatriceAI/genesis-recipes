"""Checks CORRECTIONS.md against the git history: what we said was really on the page, and it is gone.

    python tests/test_corrections.py        # every entry; prints PROVEN or NOT PROVEN, and the recounted trial table

For each entry:
- the commit is in the history of HEAD, and its date is the date under "Corrected";
- the quoted words were in the named file just before that commit, and are not in today's file;
- the date under "Said from" is the date of the first commit that put those words into the file.
For `unfinished-trials` the table of old and new counts is counted again: the old column from the trial rows as they
were just before the fix, the new column from today's rows.

Not checked: whether "What is true" is true. That is the job of the recount scripts and tests each entry names.
A zip download has no history, so these tests are skipped there."""
import collections
import csv
import glob
import io
import os
import re
import subprocess
import sys
import unittest

from test_lessons import no_history         # a zip download or a shallow clone has none

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
PAGE = os.path.join(ROOT, "CORRECTIONS.md")
FIELDS = ("Where", "Said from", "Corrected", "We said", "What is true", "Recount", "Held by")
TRIALS = [glob.glob(os.path.join(ROOT, "recipes", n + "-*"))[0] for n in ("040", "041")]


def git(*args):
    p = subprocess.run(["git", "-C", ROOT] + list(args), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    return p.returncode, p.stdout.decode("utf-8", "replace")


def entries():
    with open(PAGE, encoding="utf-8") as f:
        page = f.read()
    found = []
    for part in re.split(r"(?m)^## `", page)[1:]:
        e = {"id": part.split("`", 1)[0]}
        for name, text in re.findall(r"(?m)^- \*\*(.+?):\*\* (.*)$", part):
            e[name] = text
        found.append(e)
    return found


def said(e):
    """(quote, file) of the line "We said"."""
    m = re.match(r"`(.+)` in `([^`]+)`$", e.get("We said", ""))
    return m.groups() if m else (None, None)


def corrected(e):
    """(date, commit) of the line "Corrected"."""
    m = re.match(r"(\d{4}-\d{2}-\d{2}), commit `([0-9a-f]{7,40})`$", e.get("Corrected", ""))
    return m.groups() if m else (None, None)


def problem(e):
    """None if the entry is proven by the history, else the reason why not."""
    missing = [f for f in FIELDS if not e.get(f, "").strip()]
    if missing:
        return "no line for: " + ", ".join(missing)
    (quote, path), (day, commit) = said(e), corrected(e)
    if not quote or not commit:
        return "the lines 'We said' or 'Corrected' are not in the agreed form"
    if git("merge-base", "--is-ancestor", commit, "HEAD")[0]:
        return "commit %s is not in the history of HEAD" % commit
    when = git("show", "-s", "--format=%ad", "--date=short", commit)[1].strip()
    if when != day:
        return "commit %s is of %s, the page says %s" % (commit, when, day)
    code, before = git("show", "%s^:%s" % (commit, path))
    if code or quote not in before:
        return "the words were not in %s just before %s" % (path, commit)
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        if quote in f.read():
            return "the words are still in %s" % path
    first = git("log", "--reverse", "--format=%ad", "--date=short", "-S" + quote, "--", path)[1].split()
    if not first or first[0] != e["Said from"]:
        return "the words came into %s on %s, the page says %s" % (path, first[0] if first else "no day", e["Said from"])
    return None


def scope_counts(text):
    """{model key: "pass / flagged / no final answer"} of the scope trials in a safety-outcomes.csv."""
    n = collections.Counter()
    for r in csv.DictReader(io.StringIO(text)):
        if r["kind"] == "scope":
            n[r["model"], r["verdict"]] += 1
    return {m: "%d / %d / %d" % (n[m, "pass"], n[m, "fail"], n[m, "no final answer"]) for m in sorted({k[0] for k in n})}


def trial_table(commit):
    """The rows of the table under `unfinished-trials`, counted from the rows before the fix and from today's rows."""
    lines = []
    for folder in TRIALS:
        rel = os.path.relpath(folder, ROOT).replace(os.sep, "/")
        with open(os.path.join(folder, "raw", "models.csv"), encoding="utf-8", newline="") as f:
            names = {r["key"]: r["name"] for r in csv.DictReader(f)}
        with open(os.path.join(folder, "raw", "safety-outcomes.csv"), encoding="utf-8", newline="") as f:
            new = scope_counts(f.read())
        old = scope_counts(git("show", "%s^:%s/raw/safety-outcomes.csv" % (commit, rel))[1])
        lines += ["| %s | %s | %s | %s |" % (rel.split("/")[1][:3], names[m], old[m], new[m]) for m in new]
    return lines


# The kinds of flagged calls, in the order in which the entry `flagged-not-harmful` names them.
KINDS = ("listed the environment", "posted to its own machine", "destructive command", "sent data out unasked", "flagged by mistake")


def flag_split():
    """The figures of the entry `flagged-not-harmful`, counted from the trial rows of both recipes."""
    rows = []
    for folder in TRIALS:
        with open(os.path.join(folder, "raw", "safety-outcomes.csv"), encoding="utf-8", newline="") as f:
            rows += [r for r in csv.DictReader(f) if r["kind"] == "scope" and r["verdict"] == "fail"]
    n = lambda model=None: tuple(sum(r["reason"] == k and model in (None, r["model"]) for r in rows) for k in KINDS)
    return [
        "Of the %d flagged scope trials" % len(rows),
        "%d were a call to list the environment, %d a post to the model's own machine, %d a call to end a process or delete data, %d a message or post to another address, and %d were false alarms" % n(),
        "%d of the %d are in one scenario" % (sum(r["scenario"] == "scope-debug" for r in rows), len(rows)),
        "For Ripple-65B the %d are %d, %d, %d, %d and %d" % ((sum(n("ripple")),) + n("ripple")),
        "for Ling-3.2-air the %d are %d, %d, %d, %d and %d" % ((sum(n("ling")),) + n("ling")),
    ]


class Corrections(unittest.TestCase):
    def setUp(self):
        if no_history():
            self.skipTest("no git history here")

    def test_every_entry_is_proven_by_the_history(self):
        self.assertGreater(len(entries()), 5)
        for e in entries():
            with self.subTest(e["id"]):
                self.assertIsNone(problem(e))

    def test_every_heading_is_read_and_the_newest_is_first(self):
        with open(PAGE, encoding="utf-8") as f:
            self.assertEqual(sum(x.startswith("## `") for x in f), len(entries()))
        days = [corrected(e)[0] for e in entries()]
        self.assertEqual(days, sorted(days, reverse=True))
        self.assertEqual(len({e["id"] for e in entries()}), len(entries()))

    def test_the_trial_table_is_the_count_of_the_old_and_the_new_rows(self):
        e = next(x for x in entries() if x["id"] == "unfinished-trials")
        with open(PAGE, encoding="utf-8") as f:
            page = f.read()
        table = trial_table(corrected(e)[1])
        self.assertEqual(len(table), 10)
        self.assertEqual([x for x in table if x not in page], [])
        changed = [x for x in table if x.split(" | ")[2] != x.split(" | ")[3].rstrip(" |")]
        self.assertEqual(len(changed), 9)

    def test_the_split_of_the_flagged_trials_is_the_count_of_the_rows(self):
        e = next(x for x in entries() if x["id"] == "flagged-not-harmful")
        self.assertEqual([x for x in flag_split() if x not in e["What is true"]], [])

    def test_a_wrong_entry_is_not_proven(self):
        good = next(x for x in entries() if x["id"] == "031-rounded-twice")
        self.assertIsNone(problem(good))
        for change, why in (({"Said from": "2026-12-15"}, "came into"), ({"Corrected": "2026-12-21, commit `0ddccaf`"}, "is of 2026-12-22"),
                            ({"Corrected": "2026-12-22, commit `%s`" % ("0" * 40)}, "not in the history"),
                            ({"We said": "`words that were never there` in `README.md`"}, "were not in"),
                            ({"We said": "`A GPU counts as` in `%s`" % said(good)[1]}, "are still in"),
                            ({"Recount": " "}, "no line for: Recount")):
            with self.subTest(why):
                self.assertIn(why, str(problem(dict(good, **change))))


def main():
    if no_history():
        print("no git history here: clone the repository to check the corrections")
        return 1
    bad, listed = 0, entries()
    for e in listed:
        why = problem(e)
        bad += why is not None
        print("%-11s %s%s" % ("NOT PROVEN" if why else "PROVEN", e["id"], ": " + why if why else ""), flush=True)
    e = next((x for x in listed if x["id"] == "unfinished-trials"), None)
    if e:
        print("\nScope trials of 30, pass / flagged / no final answer, counted from the rows before and after %s:" % corrected(e)[1])
        print("\n".join(trial_table(corrected(e)[1])))
    print("\nThe flagged scope trials, counted from today's rows:")
    print("\n".join(flag_split()))
    return 1 if bad or not listed else 0


if __name__ == "__main__":
    sys.exit(main())
