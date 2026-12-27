"""The facts on the front page are written by `tools/facts.py` and must be those of today's files.

If this fails after a change of yours, run `python tools/facts.py --write` and commit README.md."""
import contextlib
import glob
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import facts  # noqa: E402
import recount  # noqa: E402


def run(*args):
    """facts.py with these arguments, in this process: (exit code, what it printed)."""
    said = io.StringIO()
    with contextlib.redirect_stdout(said):
        try:
            code = facts.main(["facts.py"] + list(args))
        except SystemExit as stop:               # facts.py stops with a sentence when the files do not fit
            print(stop)
            code = 2
    return code, said.getvalue()


class FrontPage(unittest.TestCase):
    def test_the_readme_holds_the_facts_of_todays_files(self):
        p = subprocess.run([sys.executable, "-B", os.path.join(ROOT, "tools", "facts.py"), "--check"], stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, encoding="utf-8", errors="replace", timeout=300)
        self.assertEqual(p.returncode, 0, p.stdout)

    def test_each_fact_is_what_another_count_gives(self):
        """Counted a second way here, so that the generator is not its own witness."""
        f = facts.facts()
        methods = 0
        for path in glob.glob(os.path.join(ROOT, "tests", "test_*.py")):
            with open(path, encoding="utf-8") as page:
                methods += len(re.findall(r"(?m)^    def test_\w+\(self", page.read()))
        self.assertEqual(f["tests"], methods)
        with open(os.path.join(ROOT, "CORRECTIONS.md"), encoding="utf-8") as page:
            text = page.read()
        self.assertEqual(f["corrections"], text.count("- **We said:**"))
        without = len(re.findall(r"\*\*Recount:\*\* (?:not possible|nothing to recount)", text))
        self.assertEqual(f["with a command"], f["corrections"] - without)
        with open(os.path.join(ROOT, ".github", "workflows", "verify.yml"), encoding="utf-8") as page:
            flow = page.read()
        self.assertIn("--fail-under=%d" % f["floor"], flow)
        for version in re.findall(r"\d+\.\d+", f["platforms"]):
            self.assertIn('python: "%s"' % version, flow)
        self.assertEqual(("Linux" in f["platforms"], "Windows" in f["platforms"], "macOS" in f["platforms"]),
                         ("os: ubuntu" in flow, "os: windows" in flow, "os: macos" in flow))
        p = subprocess.run([sys.executable, "-B", os.path.join(ROOT, "tools", "verify_all.py"), ROOT], stdout=subprocess.PIPE, encoding="utf-8")
        self.assertIn(", %d files OK, 0 mismatched, 0 missing" % f["hashed"], p.stdout)
        with open(os.path.join(ROOT, "CHANGELOG.md"), encoding="utf-8") as page:
            self.assertIn("## %s - %s" % tuple(f["release"].split(" on ")), page.read())

    def test_the_recount_table_names_every_recipe_that_has_a_script(self):
        scripted = sorted({n for n, _ in recount.scripts()})
        f = facts.facts()
        block = facts.recount_block(f)
        self.assertEqual(re.findall(r"(?m)^\| \[(\d{3}) ", block), scripted)
        self.assertEqual(f["with scripts"], len(scripted))
        there = {os.path.basename(os.path.dirname(p))[:3] for p in glob.glob(os.path.join(ROOT, "recipes", "*", "RECIPE.md"))}
        self.assertEqual(sorted(scripted + f["no script"] + f["only reported"]), sorted(there))     # every write-up in one of the three
        for word, numbers in (("no script yet", f["no script"]), ("REPORTED only", f["only reported"])):
            self.assertRegex(block, r"(?m)^- .*%s.*: %s\.$" % (word, ", ".join(numbers)))

    def test_the_list_of_corrections_starts_with_the_newest(self):
        lines = facts.corrections_block(facts.facts()).splitlines()
        self.assertEqual(len(lines), facts.NEWEST + 1)
        days = re.findall(r"(?m)^- (\d{4}-\d{2}-\d{2}), `", "\n".join(lines))
        self.assertEqual(days, sorted(days, reverse=True))
        self.assertEqual(len(days), facts.NEWEST)


class StaleOrBroken(unittest.TestCase):
    """The same command on a copy of the repository that a change has made stale."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = os.path.join(self.tmp.name, "copy")
        names = []
        if os.path.exists(os.path.join(ROOT, ".git")):
            tracked = subprocess.run(["git", "-C", ROOT, "ls-files", "-z", "--cached", "--others", "--exclude-standard"], stdout=subprocess.PIPE)
            names = tracked.stdout.decode("utf-8").split("\0") if tracked.returncode == 0 else []
        if not names:                         # a zip download: take every file
            names = [os.path.relpath(os.path.join(d, f), ROOT) for d, _, files in os.walk(ROOT) for f in files if "__pycache__" not in d]
        for path in names:
            if path and os.path.isfile(os.path.join(ROOT, path)):
                os.makedirs(os.path.dirname(os.path.join(self.root, path)) or self.root, exist_ok=True)
                shutil.copy(os.path.join(ROOT, path), os.path.join(self.root, path))
        self.addCleanup(setattr, facts, "ROOT", facts.ROOT)
        facts.ROOT = self.root

    def readme(self, change):
        path = os.path.join(self.root, "README.md")
        with open(path, encoding="utf-8", newline="") as f:
            page = f.read()
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(change(page))

    def test_the_copy_is_up_to_date(self):
        self.assertEqual(run("--check"), (0, "README.md holds the facts of today's files\n"))
        self.assertEqual(run("--write"), (0, "README.md was up to date\n"))

    def test_a_number_typed_by_hand_is_stale(self):
        self.readme(lambda page: re.sub(r"(\d+) tests;", "9999 tests;", page, count=1))
        code, said = run("--check")
        self.assertEqual(code, 1, said)
        self.assertIn("README.md is stale", said)
        self.assertEqual(run("--write"), (0, "README.md updated\n"))
        self.assertEqual(run("--check")[0], 0)

    def test_a_new_test_makes_the_page_stale(self):
        with open(os.path.join(self.root, "tests", "test_one_more.py"), "w", encoding="utf-8") as f:
            f.write("import unittest\n\n\nclass T(unittest.TestCase):\n    def test_x(self):\n        pass\n")
        self.assertEqual(run("--check")[0], 1)

    def test_a_missing_marker_is_an_error_and_not_a_pass(self):
        self.readme(lambda page: page.replace("<!-- /facts -->", ""))
        code, said = run("--check")
        self.assertEqual(code, 2)
        self.assertIn("must hold each of these lines once", said)

    def test_a_recipe_without_a_row_in_reproducibility_is_an_error(self):
        os.makedirs(os.path.join(self.root, "recipes", "998-new"))
        with open(os.path.join(self.root, "recipes", "998-new", "RECIPE.md"), "w", encoding="utf-8") as f:
            f.write("# Recipe 998: new\n")
        code, said = run("--check")
        self.assertEqual(code, 2)
        self.assertIn("no row for recipe 998", said)

    def test_other_arguments_print_how_to_use_it(self):
        code, said = run("--help")
        self.assertEqual(code, 1)
        self.assertIn("python tools/facts.py --write", said)
        code, said = run()
        self.assertEqual(code, 0)
        self.assertIn("**Facts**, written by", said)


if __name__ == "__main__":
    unittest.main()
