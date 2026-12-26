"""Dates are written YYYY-MM-DD and exist, and a page names one draft version.

Versions are compared only on a page that has both a "DRAFT v" status line in its first five lines and
a "Changelog" section; the test prints which recipe pages have no such pair.

Not checked: a status line without the word draft, the date in the status line against the change list,
whether a date is the true one, dates in another shape (13.11.2026), and dates inside
file names, paths and links. In data files the only other form is the stamp YYYY-MMDD in the `version`
field of `receipts.public.json`. Those files are listed with their hashes and stay as published."""
import datetime
import glob
import json
import os
import re
import sys
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
DATE = re.compile(r"(?<![\w./-])20[1-3]\d-\d[\d-]*")
STATUS = re.compile(r"\bdraft v(\d+(?:\.\d+)*)", re.I)


def bad_dates(text):
    """Everything that starts like a date and is not a day, a month (2026-11) or a pair of years (2026-2027)."""
    bad = []
    for found in DATE.findall(text):
        found = found.rstrip("-")
        try:
            if not re.fullmatch(r"20\d\d-20\d\d|\d{4}-\d\d(-\d\d)?", found):
                raise ValueError(found)
            if not re.fullmatch(r"20\d\d-20\d\d", found):
                datetime.date(*[int(x) for x in (found + "-01").split("-")[:3]])
        except ValueError:
            bad.append(found)
    return bad


def both_parts(text):
    """(status line version, change list), or None if the page does not have both."""
    status = STATUS.search("\n".join(text.splitlines()[:5]))
    changes = re.search(r"(?ms)^## [\d. ]*Changelog\n(.*)", text)
    return (status, changes) if status and changes else None


def version_problems(text):
    """The status line at the top against the change list at the bottom, if the page has both."""
    if both_parts(text) is None:
        return []
    status, changes = both_parts(text)
    entries = re.findall(r"(?m)^- (?:(\S+) )?((?:[a-z]+ )?v\d[\d.]*)", changes.group(1))
    drafts = [e[1].split("v")[-1].rstrip(".") for e in entries if not e[1].startswith("studio ")]
    if not drafts:
        return ["the change list has no entry for draft v" + status.group(1)]
    newest = max(drafts, key=lambda v: [int(x) for x in v.split(".")])
    return [] if newest == status.group(1) else ["status says v%s, change list says v%s" % (status.group(1), newest)]


def pages():
    for path in sorted(glob.glob(os.path.join(ROOT, "**", "*.md"), recursive=True)):
        with open(path, encoding="utf-8") as f:
            yield os.path.relpath(path, ROOT).replace(os.sep, "/"), f.read()

# recipe pages without a status line and change list to compare
NOT_COMPARED = ("001 002 003 004 005 028 029 030 031 032 033 034 035 036 037 038 039 040 041").split()


class TheCheckItself(unittest.TestCase):
    def test_dates(self):
        self.assertEqual(bad_dates("2026-1113 v1, (2026-1129; 2026-13-01 2026-02-30 2026-11-3 2026-00"),
                         ["2026-1113", "2026-1129", "2026-13-01", "2026-02-30", "2026-11-3", "2026-00"])
        self.assertEqual(bad_dates("2026-11-13, 2026-12-04T20:34Z, 2026-11, 2028-02-29, 2026-2027, raw/week4-20261121, "
                                   "x-2026-1108-y, 2048-4096 tokens, 12026-1"), [])

    def test_versions(self):
        page = "# T\n\n**Status: DRAFT v%s, x**\n\n## 12. Changelog\n\n%s"
        for n, changes, want in ((1, "- 2026-11-29 v1: x", 1), ("1 and", "- 2026-11-29 draft v0.1: x", 1), (1, "- 2026-11-29 draft v0.1: x", 0), (1, "- v0.1: x", 0),
                                 (1, "- 2026-11-05 studio v1: x", 1), (1, "- 2026-11-05 studio v1: x\n- 2026-11-13 draft v0.1: x", 0),
                                 (2, "- 2026-11-13 draft v0.1: x", 1), (10, "- a v0.10: x\n- a v0.9: x", 0)):
            status = "1" if n == "1 and" else "0.%s" % n
            self.assertEqual(len(version_problems(page % (status, changes))), want, (status, changes))


class ThePages(unittest.TestCase):
    def test_every_date_is_a_real_day_in_one_form(self):
        self.assertEqual(["%s: %s" % (p, d) for p, text in pages() for d in bad_dates(text)], [])

    def test_status_line_and_change_list_name_the_same_version(self):
        self.assertEqual(["%s: %s" % (p, x) for p, text in pages() for x in version_problems(text)], [])

    def test_only_the_named_recipes_are_left_out_of_the_version_check(self):
        """A renamed heading or status line would drop a page from the check above without a word.
        A new recipe without the pair has to be added to NOT_COMPARED, where a reviewer sees it."""
        found = {p.split("/")[1][:3]: both_parts(text) is not None
                 for p, text in pages() if re.fullmatch(r"recipes/[^/]+/RECIPE\.md", p)}
        compared = sorted(n for n, both in found.items() if both)
        print("\nversion check: status line and change list compared on %d of %d recipe pages; not compared: %s"
              % (len(compared), len(found), " ".join(sorted(set(found) - set(compared)))), file=sys.stderr)
        self.assertEqual(sorted(set(found) - set(compared)), NOT_COMPARED)

    def test_the_notes_page_names_the_same_version_as_the_recipe(self):
        text = dict(pages())
        notes = re.findall(r"\]\(\.\./(\S+?)\)\n  - (.*)", text["docs/RECIPE-NOTES.md"])
        notes += re.findall(r"\]\(\.\./(\S+?)\) (\(draft .*)", text["docs/MENUS.md"])
        self.assertGreater(len(notes), 40)
        for page, note in notes:
            here, there = STATUS.search(note), STATUS.search("\n".join(text[page].splitlines()[:5]))
            if here and there:
                self.assertEqual(here.group(1), there.group(1), page)

    def test_the_stamp_in_the_receipts_is_a_day_in_the_change_list(self):
        seen = 0
        for path in glob.glob(os.path.join(ROOT, "recipes", "*", "raw", "receipts.public.json")):
            with open(path, encoding="utf-8") as f:
                stamp = json.load(f).get("version")
            if stamp is None:
                continue
            day = "%s-%s-%s" % re.fullmatch(r"(\d{4})-(\d\d)(\d\d)", stamp).groups()
            with open(os.path.join(os.path.dirname(os.path.dirname(path)), "RECIPE.md"), encoding="utf-8") as f:
                self.assertRegex(f.read(), r"(?m)^- %s " % day, path)
            seen += 1
        self.assertGreater(seen, 15)

    def test_in_data_files_only_that_stamp_has_another_form(self):
        stamps = 0
        for kind in ("json", "jsonl", "csv", "txt"):
            for path in glob.glob(os.path.join(ROOT, "**", "*." + kind), recursive=True):
                with open(path, encoding="utf-8", errors="replace") as f:
                    text = f.read()
                if os.path.basename(path) == "receipts.public.json":
                    text, n = re.subn(r'(?m)^( *"version": ")(\d{4})-(\d\d)(\d\d)(",?)$', r"\1\2-\3-\4\5", text)
                    stamps += n
                self.assertEqual(bad_dates(text), [], path)          # the day in the stamp is checked too
        self.assertEqual(stamps, 19)


if __name__ == "__main__":
    unittest.main()
