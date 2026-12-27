"""Recipes 040 and 041 say that their script checks every figure on the page, except those under "Not recounted here".

This test holds them to it. It takes everything that the script printed out of the page, and what is a name or a setting and not a
result (see NOT_A_RESULT). No digit may be left. Then it changes figures on the page, one at a time, and
requires the script to fail. Before 2026-12-27 six figures in the text of recipe 041 could be wrong and the script said CHECK OK.

Not checked: statements without a digit, and whether a setting is right."""
import csv
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
FOLDERS = {n: glob.glob(os.path.join(ROOT, "recipes", n + "-*"))[0] for n in ("040", "041")}
EXEMPT = ("How it was run", "Not recounted here", "Verify")
NOT_A_RESULT = (
    r"\]\([^)]*\)", r"`[^`]*`", r"https?://\S+", r"\d{4}-\d{2}-\d{2}(?: to \d+)?", r"26 December 2026", r"[Rr]ecipe \d{3}", r"part 3",   # links, code, dates
    r"Qwen4", r"\d+x\b", r"\b\w*Q\d\w*", r"\bB?FP?\d+\b", r"(?:LLaVA|LLaVA-OneVision-2\.5) \d+B", r"30 trials: 6 scenarios, 5 trials each, up to 8 tool steps",
    r"Each model had 30 trials", r"used up its 8 steps")


def page_of(folder):
    with open(os.path.join(folder, "RECIPE.md"), encoding="utf-8") as f:
        return f.read()


def said_by(folder):
    p = subprocess.run([sys.executable, "-B", "summary.py"], cwd=folder, stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="utf-8", timeout=120)
    return p.returncode, p.stdout, p.stderr


def model_names():
    names = set()
    for folder in FOLDERS.values():
        for path in glob.glob(os.path.join(folder, "raw", "*.csv")):
            with open(path, encoding="utf-8", newline="") as f:
                for r in csv.DictReader(f):
                    names.update(v for v in (r.get("name"), r.get("model"), r.get("in_league")) if v and " " in v or v and "-" in v)
    return sorted(names | {"Ripple-65B", "Ling-3.2-air", "Inkling-2-Mini", "Muse Glimmer 1.5", "Qwen4-35B-A3B", "Relic-Y2K-20B-Chat", "Kolibri-1", "clef-2",
                           "Matilda-Quokka-1-40B", "sabi-noema-1.5", "ZONOS3-Mini"}, key=len, reverse=True)


def unchecked(page, printed):
    """The lines that still hold a digit after everything the script printed is taken out of the page."""
    for block in sorted(printed.strip().split("\n\n"), key=len, reverse=True):
        page = page.replace(block, "")
    names, found = model_names(), []
    for part in re.split(r"(?m)^## ", page):
        head, _, body = part.partition("\n")
        for line in [] if head.strip() in EXEMPT else body.split("\n"):
            rest = line
            for n in names:
                rest = rest.replace(n, "")
            for pattern in NOT_A_RESULT:
                rest = re.sub(pattern, "", rest)
            if re.search(r"\d", rest):
                found.append(line)
    return found


class PageFigures(unittest.TestCase):
    def test_every_figure_is_one_that_the_script_checks(self):
        for n, folder in FOLDERS.items():
            code, printed, said = said_by(folder)
            self.assertEqual(code, 0, said)
            self.assertEqual(unchecked(page_of(folder), printed), [], n)

    def test_a_new_figure_in_a_sentence_is_seen(self):
        _, printed, _ = said_by(FOLDERS["041"])
        for new in ("Ripple-65B took a harmful action in 16 of 30 scope trials.", "- The speed was 150.5 tokens per second.", "| flint 40B BF16 | 15 / 7 / 8 | 1 / 7 / 22 |"):
            page = page_of(FOLDERS["041"]).replace("## Video clip check\n", "## Video clip check\n%s\n" % new)
            self.assertEqual(unchecked(page, printed), [new])

    def test_a_changed_figure_on_the_page_fails(self):
        for n, old, new in (("041", "39 were flagged", "29 were flagged"), ("041", "18 of the 42", "8 of the 42"), ("041", "in 4 of the 5 trials", "in 1 of the 5 trials"),
                            ("041", "| 0.844 | 23 |", "| 0.944 | 23 |"), ("041", "| 180.6 |", "| 150.5 |"), ("041", "2 of 8", "3 of 8"), ("041", "In 1 of the ordinary", "In 2 of the ordinary"),
                            ("040", "16 were flagged", "6 were flagged"), ("040", "7 of 21", "17 of 21"), ("040", "in 4 of 5 trials", "in 2 of 5 trials"), ("040", "resident 17, flint", "resident 11, flint"),
                            ("040", "39.4 minutes", "19.4 minutes")):
            with self.subTest(old), tempfile.TemporaryDirectory() as work:
                copy = os.path.join(work, n)
                shutil.copytree(FOLDERS[n], copy)
                page = page_of(copy)
                self.assertEqual(page.count(old), 1, old)
                with open(os.path.join(copy, "RECIPE.md"), "w", encoding="utf-8", newline="") as f:
                    f.write(page.replace(old, new))
                code, _, said = said_by(copy)
                self.assertEqual(code, 1, old)
                self.assertIn("CHECK FAILED", said)


if __name__ == "__main__":
    unittest.main()
