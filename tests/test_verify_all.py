"""tools/verify_all.py must fail when a file is changed, missing, or when it checked nothing."""
import hashlib, os, subprocess, sys, tempfile, unittest
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))


def run(folder):
    p = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "verify_all.py"), folder], capture_output=True, text=True)
    return p.returncode, p.stdout


class T(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.d = t.name
        self.write("a.csv", b"x,y\r\n1,2\r\n")
        self.write("SHA256SUMS.txt", (hashlib.sha256(b"x,y\r\n1,2\r\n").hexdigest() + "  a.csv\n").encode())

    def write(self, name, data):
        with open(os.path.join(self.d, name), "wb") as f:
            f.write(data)

    def test_good_folder_passes(self):
        rc, out = run(self.d)
        self.assertEqual(rc, 0)
        self.assertIn("1 files OK, 0 mismatched, 0 missing", out)

    def test_changed_line_endings_fail(self):
        self.write("a.csv", b"x,y\n1,2\n")
        rc, out = run(self.d)
        self.assertEqual(rc, 1)
        self.assertIn("MISMATCH", out)

    def test_missing_file_fails(self):
        os.remove(os.path.join(self.d, "a.csv"))
        rc, out = run(self.d)
        self.assertEqual(rc, 1)
        self.assertIn("MISSING", out)

    def test_nothing_checked_is_not_a_pass(self):
        with tempfile.TemporaryDirectory() as empty:
            self.assertEqual(run(empty)[0], 1)
            self.assertEqual(run(os.path.join(empty, "no-such-folder"))[0], 1)


class Unlisted(unittest.TestCase):
    """A data file that no hash file lists must not pass."""
    setUp, write = T.setUp, T.write

    def test_unlisted_raw_file_fails(self):
        os.makedirs(os.path.join(self.d, "recipes", "001-x", "raw"))
        self.write(os.path.join("recipes", "001-x", "raw", "new-row.csv"), b"1,2\n")
        rc, out = run(self.d)
        self.assertEqual(rc, 1)
        self.assertIn("UNLISTED", out)

    def test_unlisted_data_file_beside_a_recipe_fails_but_markdown_does_not(self):
        os.makedirs(os.path.join(self.d, "recipes", "001-x"))
        self.write(os.path.join("recipes", "001-x", "NOTE.md"), b"note\n")
        self.assertEqual(run(self.d)[0], 0)
        self.write(os.path.join("recipes", "001-x", "extra.json"), b"{}\n")
        self.assertEqual(run(self.d)[0], 1)


class Repository(unittest.TestCase):
    def test_readme_table_is_what_recipe_039_computes(self):
        folder = next(n for n in os.listdir(os.path.join(ROOT, "recipes")) if n.startswith("039-"))
        out = subprocess.run([sys.executable, os.path.join(ROOT, "recipes", folder, "summary.py"), "--markdown"],
                             capture_output=True, text=True, check=True).stdout.strip()
        for page in ("README.md", os.path.join("recipes", folder, "RECIPE.md")):
            with open(os.path.join(ROOT, page), encoding="utf-8") as f:
                self.assertIn(out, f.read(), page)


if __name__ == "__main__":
    unittest.main()
