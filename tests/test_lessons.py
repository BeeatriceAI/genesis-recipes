"""Checks LESSONS.md: for each row the fix commit is in the history and of the day named, and today's test fails with the old files.

    python tests/test_lessons.py            # every row; prints PROVEN or NOT PROVEN

For one row it copies the tracked files to a temporary folder and runs the named test there (it has to pass), then puts
back the files of the third column that the fix commit changed, as they were just before it, and runs the test again. It
has to fail with an AssertionError that holds the text in the last column. Any other error, or a test that did not run,
is not proof.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
PAGE = os.path.join(ROOT, "LESSONS.md")
KEYS = ("id", "what", "day", "commit", "file", "test", "says")


def rows():
    with open(PAGE, encoding="utf-8") as f:
        found = [[c.strip() for c in x.strip().strip("|").split(" | ")] for x in f if x.startswith("| `")]
    return [dict(zip(KEYS, (c.strip("`") for c in cells))) for cells in found if len(cells) == len(KEYS)]


def git(*args):
    p = subprocess.run(["git", "-C", ROOT] + list(args), stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    return p.returncode, p.stdout


def run(folder, test):
    """(result, message): result is "passed", "failed" (an assertion) or "did not run"."""
    p = subprocess.run([sys.executable, "-B", "-m", "unittest", test], cwd=folder, stdout=subprocess.PIPE, timeout=300,
                       stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, encoding="utf-8", errors="replace",
                       env=dict(os.environ, PYTHONPATH=os.path.join(folder, "tests"), NO_COLOR="1"))
    if not re.search(r"(?m)^Ran 1 test in ", p.stdout) or "skipped=" in p.stdout:
        return "did not run", p.stdout[-300:]
    said = re.findall(r"(?m)^AssertionError: (.*)", p.stdout)
    if p.returncode == 0:
        return "passed", ""
    if said and re.search(r"(?m)^FAIL: ", p.stdout) and not re.search(r"(?m)^ERROR: ", p.stdout):
        return "failed", said[-1]
    return "did not run", p.stdout[-300:]


def problem(row):
    """None if the row is proven, else the reason why not."""
    commit, name = row["commit"], row["file"]
    if not row["says"].strip():
        return "no expected message"
    if git("merge-base", "--is-ancestor", commit, "HEAD")[0]:
        return "commit %s is not in the history of HEAD" % commit
    day = git("show", "-s", "--format=%ad", "--date=short", commit)[1].decode("utf-8").strip()
    if day != row["day"]:
        return "commit %s is of %s, the page says %s" % (commit, day, row["day"])
    changed = git("diff", "--name-only", "--diff-filter=M", "-z", commit + "^", commit, "--", name)[1].decode("utf-8")
    changed = [p for p in changed.split("\0") if p and os.path.isfile(os.path.join(ROOT, p))]
    if not changed:
        return "commit %s did not change %s" % (commit, name)
    with tempfile.TemporaryDirectory() as folder:
        for path in git("ls-files", "-z")[1].decode("utf-8").split("\0"):
            if path and os.path.isfile(os.path.join(ROOT, path)):
                os.makedirs(os.path.dirname(os.path.join(folder, path)), exist_ok=True)
                shutil.copy(os.path.join(ROOT, path), os.path.join(folder, path))
        result, said = run(folder, row["test"])
        if result != "passed":
            return "with today's files the test %s: %s" % (result, said)
        for path in changed:
            with open(os.path.join(folder, path), "wb") as f:
                f.write(git("show", "%s^:%s" % (commit, path))[1])
        result, said = run(folder, row["test"])
    if result != "failed":
        return "with the old files the test %s: %s" % (result, said)
    return None if row["says"] in said else "the test failed for another reason: " + said


def main():
    if no_history():
        print("no git history here: clone the repository to check the lessons")
        return 1
    bad, listed = 0, rows()
    for row in listed:
        why = problem(row)
        bad += why is not None
        print("%-11s %s%s" % ("NOT PROVEN" if why else "PROVEN", row["id"], ": " + why if why else ""), flush=True)
    return 1 if bad or not listed else 0


def own_history(root):
    """True if this folder is the top of a git checkout with more than one commit.

    A folder without `.git` can still sit inside some other repository; git then answers with that one's history."""
    if not os.path.exists(os.path.join(root, ".git")):
        return False
    p = subprocess.run(["git", "-C", root, "cat-file", "-e", "HEAD~1"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return p.returncode == 0


def no_history():
    if own_history(ROOT):
        return False
    if os.environ.get("CI"):
        raise AssertionError("CI has the full history, so this check must run there")
    return True                              # a zip download or a shallow clone


class Lessons(unittest.TestCase):
    def setUp(self):
        if no_history():
            self.skipTest("no git history here")

    def test_every_row_is_in_the_history_and_its_test_fails_with_the_old_files(self):
        self.assertGreater(len(rows()), 3)
        for row in rows():
            with self.subTest(row["id"]):
                self.assertIsNone(problem(row))

    def test_every_table_row_is_read(self):
        """A row with a missing cell must not drop out unseen."""
        with open(PAGE, encoding="utf-8") as f:
            self.assertEqual(sum(x.startswith("|") for x in f) - 2, len(rows()))

    def test_a_wrong_row_is_not_proven(self):
        good = next(r for r in rows() if r["id"] == "unlisted-file-passes")
        for change, why in (({"says": "no such text"}, "another reason"), ({"says": " "}, "no expected message"),
                            ({"test": good["test"] + "_gone"}, "did not run"),
                            ({"test": "test_verify_all.T.test_good_folder_passes"}, "old files the test passed"),
                            ({"commit": "0" * 40}, "not in the history"), ({"day": "2026-12-01"}, "the page says 2026-12-01"), ({"file": "LICENSE"}, "did not change")):
            with self.subTest(why):
                self.assertIn(why, str(problem(dict(good, **change))))


class OwnHistory(unittest.TestCase):
    def test_a_download_unpacked_inside_another_repository_has_no_history_of_its_own(self):
        """Else every row fails there with "not in the history", although nothing is wrong with the download."""
        with tempfile.TemporaryDirectory() as top:
            def commit(text):
                subprocess.run(["git", "-C", top, "-c", "user.name=t", "-c", "user.email=t@users.noreply.github.com", "commit", "-q",
                                "--allow-empty", "-m", text], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            subprocess.run(["git", "init", "-q", top], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            commit("one")
            self.assertFalse(own_history(top))          # one commit is what a shallow clone has
            commit("two")
            self.assertTrue(own_history(top))
            inside = os.path.join(top, "genesis-recipes-main")
            os.makedirs(inside)
            self.assertFalse(own_history(inside))


if __name__ == "__main__":
    sys.exit(main())
