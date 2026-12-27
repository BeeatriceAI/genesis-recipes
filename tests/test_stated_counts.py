"""The counts the pages state must be the counts in the folders and in REPRODUCIBILITY.md."""
import glob
import os
import re
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return f.read()


def facts():
    folders = sorted(glob.glob(os.path.join(ROOT, "recipes", "[0-9][0-9][0-9]-*")))
    written = {os.path.basename(d)[:3]: d for d in folders if os.path.exists(os.path.join(d, "RECIPE.md"))}
    labels = dict(re.findall(r"(?m)^\| \[(\d{3})\]\([^)]*\) \| ([^|]+?) \|", read("REPRODUCIBILITY.md")))
    checks = re.search(r"(?m)^\| Agent and publishing checks \| ([^|]+) \|", read("README.md")).group(1)
    checks = [n.strip() for n in checks.split(",")]
    measured = [n for n in written if "MEASURED" in labels[n]]
    return {
        "folders": len(folders),
        "write-ups": len(written),
        "withdrawal": len(folders) - len(written),
        "about models or the machine": len(written) - len(checks),
        "about checks": len(checks),
        "measured": len(measured),
        "reported only": len(written) - len(measured),
        "with scripts": sum(1 for d in written.values() if glob.glob(os.path.join(d, "*.py"))),
    }


SENTENCE = ("%(folders)d numbered recipe folders: %(write-ups)d write-ups and %(withdrawal)d withdrawal note. "
            "Of the %(write-ups)d, %(about models or the machine)d are about running models or the machine and "
            "%(about checks)d about agent and publishing checks. %(measured)d carry at least one MEASURED figure, "
            "%(reported only)d are REPORTED only, and %(with scripts)d have a recount script.")


class StatedCounts(unittest.TestCase):
    def test_every_write_up_has_a_row(self):
        self.assertEqual(facts()["folders"], len(glob.glob(os.path.join(ROOT, "recipes", "*"))))

    def test_reproducibility_states_the_real_counts(self):
        """The counts on the front page are written by tools/facts.py; tests/test_facts.py checks them."""
        self.assertIn(SENTENCE % facts(), read("REPRODUCIBILITY.md"))

    def test_the_raw_index_lists_every_raw_file_of_the_recipes(self):
        index = read("RAW-INDEX.md")
        there = [os.path.relpath(p, ROOT).replace(os.sep, "/") for p in glob.glob(os.path.join(ROOT, "recipes", "*", "raw", "**", "*"), recursive=True)
                 if os.path.isfile(p) and not p.endswith((".md", ".pyc", "SHA256SUMS.txt"))]
        self.assertGreater(len(there), 80)
        self.assertEqual([p for p in there if "](%s)" % p not in index], [])

    def test_every_raw_folder_says_what_is_in_it_and_what_is_not(self):
        """HOW-THIS-IS-MADE.md says so. Until 2026-12-27 four folders had no README.md."""
        folders = glob.glob(os.path.join(ROOT, "**", "raw", ""), recursive=True)
        self.assertGreater(len(folders), 35)
        self.assertEqual([os.path.relpath(d, ROOT) for d in folders if not os.path.exists(os.path.join(d, "README.md"))], [])


if __name__ == "__main__":
    unittest.main()
