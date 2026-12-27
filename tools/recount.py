#!/usr/bin/env python3
"""Recount every published figure that this repository can recount. Stdlib only, no GPU, no network.

    python tools/recount.py          # every recipe script, then every SHA-256
    python tools/recount.py 033      # the scripts of one recipe, then every SHA-256

A recipe script reads the files in its `raw/` folder, works the figures out again and compares them with its RECIPE.md.
This command runs each one and wants two things from it: exit code 0 and the words CHECK OK. Then it runs
`tools/verify_all.py`, so a script that rewrote a published file is seen as a changed hash.
Exit code 0 only if every script agreed with its page and every listed file matches. The last line says which.

Not recounted: figures marked REPORTED or ESTIMATE, recipes without a script (REPRODUCIBILITY.md lists them), and
anything that rests on files we do not publish. A script can only compare what its author told it to compare."""
import glob
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def scripts(only=None):
    """[(recipe number, path)] of the scripts at the top of each recipe folder."""
    found = []
    for path in sorted(glob.glob(os.path.join(ROOT, "recipes", "[0-9][0-9][0-9]-*", "*.py"))):
        number = os.path.basename(os.path.dirname(path))[:3]
        if only is None or number == only:
            found.append((number, path))
    return found


def run(path):
    """(agreed, seconds, what the script said when it did not agree)."""
    start = time.time()
    p = subprocess.run([sys.executable, "-B", os.path.basename(path)], cwd=os.path.dirname(path), stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, encoding="utf-8", errors="replace")
    said = p.stdout.splitlines()
    agreed = p.returncode == 0 and any(line.strip() == "CHECK OK" for line in said)
    if agreed:
        return True, time.time() - start, []
    why = [x for x in said if x.startswith(("PROBLEM", "CHECK", "Traceback"))] or said[-3:]
    if p.returncode == 0:
        why.append("the script ended with exit code 0 but did not say CHECK OK")
    return False, time.time() - start, why[:8]


def main(argv):
    only = argv[1] if len(argv) > 1 else None
    todo = scripts(only)
    if not todo:
        print("NOTHING RECOUNTED: no recipe script found" + (" for " + only if only else ""))
        return 1
    failed = []
    for number, path in todo:
        agreed, seconds, why = run(path)
        print("%s  %-22s %-12s %4.1f s" % (number, os.path.basename(path), "CHECK OK" if agreed else "CHECK FAILED", seconds), flush=True)
        for line in why:
            print("       " + line)
        if not agreed:
            failed.append(number)
    p = subprocess.run([sys.executable, "-B", os.path.join(HERE, "verify_all.py"), ROOT], stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, encoding="utf-8", errors="replace")
    lines = p.stdout.splitlines()
    for line in lines:
        if line.startswith(("MISMATCH", "MISSING", "UNLISTED", "NOTHING CHECKED")):
            print("       " + line)
    if any(line.startswith("UNLISTED") for line in lines):
        print("       An UNLISTED file is not one of ours. If you made it, move it out of this folder and run the command again.")
    print("files  " + next((x for x in lines if " files OK" in x), "the hash check printed no result"))
    recipes = len({n for n, _ in todo})
    if failed or p.returncode:
        print("RECOUNT FAILED: %s" % ", ".join(sorted(set(failed)) + (["the hash check"] if p.returncode else [])))
        return 1
    print("RECOUNT OK: %d script%s in %d recipe%s: the checked figures agree with the page, and every listed file matches its SHA-256"
          % (len(todo), "s" * (len(todo) != 1), recipes, "s" * (recipes != 1)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
