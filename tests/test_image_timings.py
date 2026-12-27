"""`timings.py` lies in six recipe folders, so that each folder can be checked alone. The six copies must be equal."""
import glob
import os
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))


class Copies(unittest.TestCase):
    def test_the_six_copies_are_equal(self):
        found = {}
        for path in glob.glob(os.path.join(ROOT, "recipes", "*", "timings.py")):
            with open(path, "rb") as f:
                found[os.path.basename(os.path.dirname(path))[:3]] = f.read()
        self.assertEqual(sorted(found), ["001", "002", "003", "004", "005", "016"])
        self.assertEqual(len(set(found.values())), 1)


if __name__ == "__main__":
    unittest.main()
