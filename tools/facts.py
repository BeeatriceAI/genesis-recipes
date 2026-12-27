#!/usr/bin/env python3
"""Write the facts on the front page from the repository itself, so that nobody types them. Stdlib only.

    python tools/facts.py            # print the blocks
    python tools/facts.py --write    # put them into README.md, between the marker comments
    python tools/facts.py --check    # exit code 1 if README.md does not hold them (CI runs this)

Where each fact comes from:
- recipes, write-ups, scripts: the folders under `recipes/`
- MEASURED or REPORTED: the label column of REPRODUCIBILITY.md
- files under SHA-256: the lines of every SHA256SUMS*.txt (tools/verify_all.py checks them)
- corrections, lessons: the entries of CORRECTIONS.md and the rows of LESSONS.md
- tests: what `unittest` collects in `tests/`
- coverage floor, systems and Python versions: `.github/workflows/verify.yml`
- last release: the newest version heading of CHANGELOG.md; `main` is ahead of it if the heading "Unreleased" has entries
The table lists every recipe that has a script, and under it the recipes that have none, with the column "What you can and cannot check" of REPRODUCIBILITY.md.
The list of corrections holds the newest headings of CORRECTIONS.md. The example table is printed by the script of recipe 039.

It states what is in the files. It does not run the tests or measure coverage; CI does that."""
import glob
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARKS = {name: ("<!-- %s: written by tools/facts.py, do not edit by hand -->" % name, "<!-- /%s -->" % name)
         for name in ("facts", "corrections", "recount", "example")}
NEWEST = 5
SYSTEMS = (("ubuntu", "Linux"), ("windows", "Windows"), ("macos", "macOS"))


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return f.read()


def recipes():
    """{number: folder} of the write-ups, and the number of numbered folders."""
    folders = sorted(glob.glob(os.path.join(ROOT, "recipes", "[0-9][0-9][0-9]-*")))
    return {os.path.basename(d)[:3]: d for d in folders if os.path.exists(os.path.join(d, "RECIPE.md"))}, len(folders)


def reproducibility():
    """{number: (label, code, what you can check)} from the table of REPRODUCIBILITY.md."""
    rows = re.findall(r"(?m)^\| \[(\d{3})\]\([^)]*\) \| ([^|]+?) \| [^|]* \| [^|]* \| ([^|]+?) \| ([^|]+?) \|$", read("REPRODUCIBILITY.md"))
    return {n: (label, code, what) for n, label, code, what in rows}


def platforms():
    """"Linux (Python 3.9, 3.12, 3.14) and Windows (Python 3.12)" from the matrix of the job `verify`."""
    job = read(".github", "workflows", "verify.yml").split("\n  charts:")[0]
    seen = {}
    for system, version in re.findall(r'(?m)^\s*- \{os: ([a-z]+)[^,]*, python: "([0-9.]+)"\}', job):
        seen.setdefault(dict(SYSTEMS)[system], []).append(version)
    return " and ".join("%s (Python %s)" % (name, ", ".join(sorted(v, key=lambda x: [int(i) for i in x.split(".")]))) for name, v in seen.items())


def tests():
    code = "import sys, unittest; print(unittest.TestLoader().discover(sys.argv[1]).countTestCases())"
    p = subprocess.run([sys.executable, "-B", "-c", code, os.path.join(ROOT, "tests")], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                       stdin=subprocess.DEVNULL, encoding="utf-8", cwd=ROOT)
    return int(p.stdout.strip())


def hashed():
    n = 0
    for folder, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d != ".git"]
        for f in files:
            if f.upper().startswith("SHA256SUMS") and f.lower().endswith(".txt"):
                with open(os.path.join(folder, f), encoding="utf-8", errors="replace") as lines:
                    n += sum(1 for line in lines if line.strip())
    return n


def facts():
    written, folders = recipes()
    table = reproducibility()
    missing = sorted(set(written) - set(table))
    if missing:
        raise SystemExit("REPRODUCIBILITY.md has no row for recipe " + ", ".join(missing))
    measured = [n for n in written if "MEASURED" in table[n][0]]
    scripted = [n for n, d in written.items() if glob.glob(os.path.join(d, "*.py"))]
    checks = re.search(r"(?m)^\| Agent and publishing checks \| ([^|]+) \|", read("README.md"))
    checks = len(checks.group(1).split(",")) if checks else 0
    log = read("CHANGELOG.md")
    release = re.search(r"(?m)^## (\d+\.\d+\.\d+) - (\d{4}-\d{2}-\d{2})", log)
    floor = re.search(r"--fail-under=(\d+)", read(".github", "workflows", "verify.yml"))
    return {
        "no script": sorted(set(measured) - set(scripted)), "only reported": sorted(set(written) - set(measured)),
        "folders": folders, "write-ups": len(written), "withdrawal": folders - len(written),
        "about models or the machine": len(written) - checks, "about checks": checks,
        "measured": len(measured), "reported only": len(written) - len(measured), "with scripts": len(scripted),
        "scripts": sum(len(glob.glob(os.path.join(written[n], "*.py"))) for n in scripted),
        "hashed": hashed(), "tests": tests(), "floor": int(floor.group(1)), "platforms": platforms(),
        "release": "%s on %s" % release.groups(),
        "ahead": bool(re.search(r"(?m)^- ", log[log.index("## Unreleased"):release.start()])) if "## Unreleased" in log else False,
        "corrections": len(re.findall(r"(?m)^## `", read("CORRECTIONS.md"))),
        "with a command": len(re.findall(r"(?m)^- \*\*Recount:\*\* `python ", read("CORRECTIONS.md"))),
        "lessons": len(re.findall(r"(?m)^\| `", read("LESSONS.md"))),
    }


def facts_block(f):
    return (
        "**Facts**, written by `python tools/facts.py` and checked by the tests: %(tests)d tests; "
        "CI fails under %(floor)d%% line and branch coverage of `tools/`; CI runs the tests on %(platforms)s; last release %(release)s; " % f
        + ("`main` has changes that are not in a release; " if f["ahead"] else "")
        + "%(write-ups)d write-ups: %(with scripts)d are recounted by the command below, " % f
        + "%d more have raw rows and no script, and %d are REPORTED only; " % (len(f["no script"]), len(f["only reported"]))
        + "%(hashed)d files under SHA-256; %(corrections)d published statements corrected, %(with a command)d of them with a recount command; "
          "%(lessons)d defects of our own checks listed, each held by a test." % f)


def title(folder):
    """The heading of a recipe, cut at its first colon or bracket."""
    with open(os.path.join(folder, "RECIPE.md"), encoding="utf-8") as f:
        head = f.readline().strip()
    head = re.sub(r"^# Recipe \d{3}: ", "", head)
    return re.split(r": | \(", head)[0]


def recount_block(f):
    written, _ = recipes()
    table = reproducibility()
    lines = ["| Recipe | What you can and cannot check |", "|---|---|"]
    for n, folder in sorted(written.items()):
        if glob.glob(os.path.join(folder, "*.py")):
            rel = os.path.relpath(folder, ROOT).replace(os.sep, "/")
            lines.append("| [%s %s](%s/RECIPE.md) | %s |" % (n, title(folder), rel, table[n][2]))
    return "\n".join(lines + ["", "- Raw rows and no script yet, so you count by hand: %s." % ", ".join(f["no script"]),
                              "- REPORTED only, so nothing can be recounted: %s." % ", ".join(f["only reported"])])


def corrections_block():
    """The newest entries of CORRECTIONS.md: day, id and heading."""
    found = re.findall(r"(?m)^## `([^`]+)`: (.+)$\n(?:.*\n)*?- \*\*Corrected:\*\* (\d{4}-\d{2}-\d{2})", read("CORRECTIONS.md"))
    lines = ["- %s, `%s`: %s" % (day, name, text) for name, text, day in found[:NEWEST]]
    return "\n".join(lines + ["- and %d earlier ones" % (len(found) - NEWEST)] if len(found) > NEWEST else lines)


def example_block():
    """The result table of recipe 039, printed by its own script from the 30 raw rows."""
    written, _ = recipes()
    p = subprocess.run([sys.executable, "-B", "summary.py", "--markdown"], cwd=written["039"], stdout=subprocess.PIPE,
                       stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL, encoding="utf-8")
    if p.returncode:
        raise SystemExit("the script of recipe 039 does not agree with its page; run python tools/recount.py 039")
    return p.stdout.strip()


def blocks():
    f = facts()
    return {"facts": facts_block(f), "corrections": corrections_block(), "recount": recount_block(f), "example": example_block()}


def put(page, name, text):
    begin, end = MARKS[name]
    if page.count(begin) != 1 or page.count(end) != 1:
        raise SystemExit("README.md must hold each of these lines once: %s and %s" % (begin, end))
    head, rest = page.split(begin)
    return head + begin + "\n" + text + "\n" + end + rest.split(end)[1]


def main(argv):
    made = blocks()
    if len(argv) == 1:
        print("\n\n".join(made[k] for k in MARKS))
        return 0
    if argv[1:] not in (["--write"], ["--check"]):
        print(__doc__)
        return 1
    with open(os.path.join(ROOT, "README.md"), encoding="utf-8", newline="") as f:
        page = f.read()
    new = page
    for name in MARKS:
        new = put(new, name, made[name])
    if argv[1] == "--write":
        with open(os.path.join(ROOT, "README.md"), "w", encoding="utf-8", newline="") as f:
            f.write(new)
        print("README.md " + ("updated" if new != page else "was up to date"))
        return 0
    if new != page:
        print("README.md is stale. Run: python tools/facts.py --write")
        return 1
    print("README.md holds the facts of today's files")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
