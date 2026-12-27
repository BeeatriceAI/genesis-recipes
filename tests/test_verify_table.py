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
    "a data file that no sums file lists": lambda d: put(d, "raw/new.csv", DATA),
    "a folder with nothing to check": lambda d: (os.remove(os.path.join(d, "raw", "x.csv")),
                                                 os.remove(os.path.join(d, "raw", "SHA256SUMS.txt"))),
}


class Table(unittest.TestCase):
    def test_every_row(self):
        with open(os.path.join(ROOT, "VERIFY.md"), encoding="utf-8") as f:
            rows = re.findall(r"^\| ([a-z][^|]+?) \| (\d) \| `([^`]+)` \|$", f.read(), re.M)
        self.assertEqual(sorted(r[0] for r in rows), sorted(CASES))
        for case, code, word in rows:
            with self.subTest(case=case), tempfile.TemporaryDirectory() as folder:
                put(folder, "raw/x.csv", DATA)
                put(folder, "raw/SHA256SUMS.txt", (hashlib.sha256(DATA).hexdigest() + "  x.csv\n").encode())
                CASES[case](folder)
                run = subprocess.run([sys.executable, "-B", os.path.join(ROOT, "tools", "verify_all.py"), folder],
                                     capture_output=True, text=True)
                self.assertEqual(run.returncode, int(code), run.stdout + run.stderr)
                self.assertIn(word, run.stdout)


if __name__ == "__main__":
    unittest.main()
