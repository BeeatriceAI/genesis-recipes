"""`tools/recount.py` is the one command behind "recount it yourself". It must fail when a figure no longer follows.

Each case builds a small repository in a temporary folder: the tools, one real recipe and its hash lists."""
import glob
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
R033 = os.path.basename(glob.glob(os.path.join(ROOT, "recipes", "033-*"))[0])


class Recount(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = self.tmp.name
        shutil.copytree(os.path.join(ROOT, "tools"), os.path.join(self.root, "tools"), ignore=shutil.ignore_patterns("__pycache__", "hooks"))
        shutil.copytree(os.path.join(ROOT, "recipes", R033), os.path.join(self.root, "recipes", R033), ignore=shutil.ignore_patterns("__pycache__"))

    def recount(self, *args):
        p = subprocess.run([sys.executable, "-B", os.path.join(self.root, "tools", "recount.py")] + list(args), stdout=subprocess.PIPE,
                           stderr=subprocess.STDOUT, encoding="utf-8", errors="replace", cwd=self.root, timeout=120)
        return p.returncode, p.stdout

    def fake_recipe(self, body):
        folder = os.path.join(self.root, "recipes", "999-fake")
        os.makedirs(folder)
        with open(os.path.join(folder, "summary.py"), "wb") as f:
            f.write(body.encode("utf-8"))
        # the hash check wants every script under recipes/ in a list
        with open(os.path.join(folder, "SHA256SUMS.txt"), "w", encoding="utf-8") as f:
            f.write("%s  summary.py\n" % hashlib.sha256(body.encode("utf-8")).hexdigest())

    def test_the_published_files_recount(self):
        code, said = self.recount()
        self.assertEqual(code, 0, said)
        self.assertIn("033  cooldown_summary.py    CHECK OK", said)
        self.assertIn("RECOUNT OK: 1 script in 1 recipe agreed with the page", said.splitlines()[-1])

    def test_one_changed_raw_value_fails_and_names_the_recipe(self):
        path = os.path.join(self.root, "recipes", R033, "raw", "h3-loop-batches.csv")
        with open(path, "rb") as f:
            data = f.read()
        self.assertIn(b"FAIL-PARTIAL", data)
        with open(path, "wb") as f:
            f.write(data.replace(b"FAIL-PARTIAL", b"OK", 1))
        code, said = self.recount()
        self.assertEqual(code, 1, said)
        self.assertIn("CHECK FAILED", said)
        self.assertIn("MISMATCH", said)
        self.assertEqual(said.splitlines()[-1], "RECOUNT FAILED: 033, the hash check")

    def test_a_changed_figure_on_the_page_fails(self):
        path = os.path.join(self.root, "recipes", R033, "RECIPE.md")
        with open(path, encoding="utf-8", newline="") as f:
            page = f.read()
        self.assertIn("17 batches", page)
        with open(path, "w", encoding="utf-8", newline="") as f:
            f.write(page.replace("17 batches", "16 batches"))
        code, said = self.recount("033")
        self.assertEqual(code, 1, said)
        self.assertIn("PROBLEM: not in RECIPE.md: 17 batches", said)
        self.assertEqual(said.splitlines()[-1], "RECOUNT FAILED: 033, the hash check")

    def test_a_script_that_ends_well_without_check_ok_does_not_count(self):
        self.fake_recipe("print('all fine')\n")
        code, said = self.recount("999")
        self.assertEqual(code, 1, said)
        self.assertIn("did not say CHECK OK", said)
        self.assertEqual(said.splitlines()[-1], "RECOUNT FAILED: 999")

    def test_a_script_that_says_check_ok_but_fails_does_not_count(self):
        self.fake_recipe("import sys\nprint('CHECK OK')\nsys.exit(3)\n")
        code, said = self.recount("999")
        self.assertEqual(code, 1, said)
        self.assertEqual(said.splitlines()[-1], "RECOUNT FAILED: 999")

    def test_an_unknown_recipe_is_no_success(self):
        code, said = self.recount("998")
        self.assertEqual(code, 1, said)
        self.assertIn("NOTHING RECOUNTED", said)


if __name__ == "__main__":
    unittest.main()
