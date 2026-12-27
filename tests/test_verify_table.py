"""Every row of the table in VERIFY.md, run through the command."""
import hashlib, os, re, subprocess, sys, tempfile, unittest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
DATA = b"a,b\r\n1,2\r\n"


def put(folder, name, data):
    path = os.path.join(folder, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)


CASES = {
    "nothing changed": lambda d: None,
    "a listed file changed by one byte": lambda d: put(d, "raw/x.csv", DATA.replace(b"2", b"3")),
    "a listed file rewritten with other line endings": lambda d: put(d, "raw/x.csv", DATA.replace(b"\r\n", b"\n")),
    "a listed file deleted": lambda d: os.remove(os.path.join(d, "raw", "x.csv")),
    "a CSV file that no sums file lists, in `raw/`": lambda d: put(d, "raw/new.csv", DATA),
    "the same file in `docs/`, or at the top of the repository": [lambda d: put(d, "docs/new.csv", DATA),
                                                                  lambda d: put(d, "new.csv", DATA)],
    "the same file in a `__pycache__` folder": [lambda d: put(d, "raw/__pycache__/new.csv", DATA),
                                                 lambda d: put(d, "docs/__pycache__/new.csv", DATA)],
    "a CSV file with a name like `SHA256SUMS.csv`": lambda d: put(d, "raw/SHA256SUMS.csv", DATA),
    "a script that no sums file lists, in `recipes/`": lambda d: put(d, "recipes/001-x/new.py", b"pass\n"),
    "a script that no sums file lists, in `tools/`": lambda d: put(d, "tools/new.py", b"pass\n"),
    "a Markdown file that no sums file lists": [lambda d: put(d, "raw/new.md", b"x\n"), lambda d: put(d, "docs/new.md", b"x\n")],
    "data files in a Python environment or a folder like `.cache` at the top": [
        lambda d: (put(d, "env/pyvenv.cfg", b"x\n"), put(d, "env/lib/x.json", b"{}\n")),
        lambda d: put(d, ".cache/x.json", b"{}\n")],
    "a folder with nothing to check": lambda d: (os.remove(os.path.join(d, "raw", "x.csv")),
                                                 os.remove(os.path.join(d, "raw", "SHA256SUMS.txt"))),
}


class Table(unittest.TestCase):
    def test_every_row(self):
        with open(os.path.join(ROOT, "VERIFY.md"), encoding="utf-8") as f:
            rows = re.findall(r"^\| ([a-z][^|]+?) \| (\d) \| `([^`]+)` \|$", f.read(), re.M)
        self.assertEqual(sorted(r[0] for r in rows), sorted(CASES))
        steps = [(case, step, code, word) for case, code, word in rows
                 for step in (CASES[case] if isinstance(CASES[case], list) else [CASES[case]])]
        for n, (case, step, code, word) in enumerate(steps):
            with self.subTest(case=case, step=n), tempfile.TemporaryDirectory() as folder:
                put(folder, "raw/x.csv", DATA)
                put(folder, "raw/SHA256SUMS.txt", (hashlib.sha256(DATA).hexdigest() + "  x.csv\n").encode())
                step(folder)
                run = subprocess.run([sys.executable, "-B", os.path.join(ROOT, "tools", "verify_all.py"), folder],
                                     capture_output=True, text=True)
                self.assertEqual(run.returncode, int(code), run.stdout + run.stderr)
                self.assertIn(word, run.stdout)

    def test_every_ending_on_the_page_is_reported_and_there_are_no_others(self):
        with open(os.path.join(ROOT, "VERIFY.md"), encoding="utf-8") as f:
            named = re.findall(r"`(\.[a-z]+)`", f.read().split("known by their ending:")[1].split("\n\n")[0])
        with open(os.path.join(ROOT, "tools", "verify_all.py"), encoding="utf-8") as f:
            self.assertEqual(sorted(named), sorted(re.findall(r"'(\.[a-z]+)'", re.search(r"(?s)DATA = \((.*?)\)", f.read()).group(1))))
        with tempfile.TemporaryDirectory() as folder:
            put(folder, "raw/x.csv", DATA)
            put(folder, "raw/SHA256SUMS.txt", (hashlib.sha256(DATA).hexdigest() + "  x.csv\n").encode())
            for ending in named:
                put(folder, "docs/new" + ending, DATA)
            out = subprocess.run([sys.executable, "-B", os.path.join(ROOT, "tools", "verify_all.py"), folder],
                                 capture_output=True, text=True).stdout
            self.assertEqual(out.count("UNLISTED"), len(named), out)


if __name__ == "__main__":
    unittest.main()
