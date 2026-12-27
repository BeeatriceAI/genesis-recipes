"""Tests for menus/003-this-week-on-a-local-ai-box/idle_hours.py"""

import csv
import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

# ---------------------------------------------------------------------------
# Locate the script relative to this test file
# ---------------------------------------------------------------------------
REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "menus" / "003-this-week-on-a-local-ai-box" / "idle_hours.py"

# ---------------------------------------------------------------------------
# Helper: build a small CSV and run the script, returning stdout
# ---------------------------------------------------------------------------


def _make_csv(tmp_path, rows):
    """Write a gpu_daily_usage_UTC.csv with the given list of dicts."""
    csv_path = tmp_path / "gpu_daily_usage_UTC.csv"
    fieldnames = ["date_utc", "gpu_index", "samples", "minutes_util_ge_50"]
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    return csv_path


def _run(csv_path, gpu, first, last):
    """Run idle_hours.py and return the CompletedProcess."""
    result = subprocess.run(
        [sys.executable, str(SCRIPT), str(csv_path), gpu, first, last],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    return result


# ---------------------------------------------------------------------------
# Known dataset
# ---------------------------------------------------------------------------

KNOWN_ROWS = [
    # GPU 0, three days in range
    {"date_utc": "2026-11-01", "gpu_index": "0", "samples": "1440", "minutes_util_ge_50": "1200"},
    {"date_utc": "2026-11-02", "gpu_index": "0", "samples": "1440", "minutes_util_ge_50": "1380"},
    {"date_utc": "2026-11-03", "gpu_index": "0", "samples": "1440", "minutes_util_ge_50": "600"},
    # GPU 0, outside date range (should be excluded)
    {"date_utc": "2026-10-31", "gpu_index": "0", "samples": "1440", "minutes_util_ge_50": "0"},
    {"date_utc": "2026-11-04", "gpu_index": "0", "samples": "1440", "minutes_util_ge_50": "0"},
    # GPU 1, inside date range (should be excluded by gpu filter)
    {"date_utc": "2026-11-02", "gpu_index": "1", "samples": "1440", "minutes_util_ge_50": "1440"},
]

# Expected for GPU 0, 2026-11-01 to 2026-11-03:
#   under = [1440-1200, 1440-1380, 1440-600] = [240, 60, 840]
#   len(rows) = 3
#   sum(under) = 1140
#   mean hours = 1140 / 60 / 3 = 6.333... -> "6.33"
#   lowest = 60/60 = 1.00 h
#   highest = 840/60 = 14.00 h


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------


class TestIdleHoursBasic(unittest.TestCase):
    """Verify the script produces correct output for a known dataset."""

    def setUp(self):
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self._tmpdir.name)
        self.csv_file = _make_csv(self.tmp_path, KNOWN_ROWS)

    def tearDown(self):
        self._tmpdir.cleanup()

    def test_exit_code_zero(self):
        result = _run(self.csv_file, "0", "2026-11-01", "2026-11-03")
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_output_line_count(self):
        result = _run(self.csv_file, "0", "2026-11-01", "2026-11-03")
        lines = result.stdout.strip().splitlines()
        self.assertEqual(len(lines), 4)

    def test_dates_line(self):
        result = _run(self.csv_file, "0", "2026-11-01", "2026-11-03")
        first_line = result.stdout.strip().splitlines()[0]
        self.assertEqual(first_line, "GPU 0, 2026-11-01 to 2026-11-03: 3 dates")

    def test_minutes_under_line(self):
        result = _run(self.csv_file, "0", "2026-11-01", "2026-11-03")
        second_line = result.stdout.strip().splitlines()[1]
        self.assertEqual(second_line, "minutes under 50 percent: 1140")

    def test_mean_hours_line(self):
        result = _run(self.csv_file, "0", "2026-11-01", "2026-11-03")
        third_line = result.stdout.strip().splitlines()[2]
        # 1140 / 60 / 3 = 6.3333... -> 6.33
        self.assertEqual(third_line, "mean hours per day under 50 percent: 6.33")

    def test_lowest_highest_line(self):
        result = _run(self.csv_file, "0", "2026-11-01", "2026-11-03")
        fourth_line = result.stdout.strip().splitlines()[3]
        # lowest = 60/60 = 1.00, highest = 840/60 = 14.00
        self.assertEqual(fourth_line, "lowest day 1.00 h, highest day 14.00 h")


class TestIdleHoursFiltering(unittest.TestCase):
    """Verify GPU and date filtering."""

    def setUp(self):
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self._tmpdir.name)
        self.csv_file = _make_csv(self.tmp_path, KNOWN_ROWS)

    def tearDown(self):
        self._tmpdir.cleanup()

    def test_gpu_filter_excludes_other_gpu(self):
        # GPU 1 has one row with 0 under-50 minutes
        result = _run(self.csv_file, "1", "2026-11-01", "2026-11-03")
        self.assertEqual(result.returncode, 0)
        lines = result.stdout.strip().splitlines()
        self.assertIn("1 dates", lines[0])
        self.assertIn("minutes under 50 percent: 0", lines[1])

    def test_narrow_date_range(self):
        # Only 2026-11-02 for GPU 0: under = 60
        result = _run(self.csv_file, "0", "2026-11-02", "2026-11-02")
        self.assertEqual(result.returncode, 0)
        lines = result.stdout.strip().splitlines()
        self.assertIn("1 dates", lines[0])
        self.assertIn("minutes under 50 percent: 60", lines[1])
        # mean = 60/60/1 = 1.00
        self.assertIn("mean hours per day under 50 percent: 1.00", lines[2])
        # lowest = highest = 1.00
        self.assertIn("lowest day 1.00 h, highest day 1.00 h", lines[3])


class TestIdleHoursModifiedInput(unittest.TestCase):
    """Change an input in a copy and verify the output changes."""

    def setUp(self):
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self._tmpdir.name)
        self.csv_file = _make_csv(self.tmp_path, KNOWN_ROWS)

    def tearDown(self):
        self._tmpdir.cleanup()

    def test_changing_samples_changes_output(self):
        # Start with a copy of the known data
        modified_rows = [dict(r) for r in KNOWN_ROWS]
        # Change GPU 0, 2026-11-01: samples from 1440 to 1000
        modified_rows[0]["samples"] = "1000"
        modified_rows[0]["minutes_util_ge_50"] = "800"
        csv_path = _make_csv(self.tmp_path, modified_rows)

        result = _run(csv_path, "0", "2026-11-01", "2026-11-03")
        self.assertEqual(result.returncode, 0)
        lines = result.stdout.strip().splitlines()
        # under = [1000-800, 60, 840] = [200, 60, 840], sum = 1100
        self.assertIn("minutes under 50 percent: 1100", lines[1])
        # mean = 1100 / 60 / 3 = 6.111... -> 6.11
        self.assertIn("mean hours per day under 50 percent: 6.11", lines[2])
        # lowest = 60/60 = 1.00, highest = 840/60 = 14.00
        self.assertIn("lowest day 1.00 h, highest day 14.00 h", lines[3])

    def test_nonexistent_gpu_gives_error(self):
        # GPU 99 has no rows -> len(rows) == 0 -> ZeroDivisionError
        result = _run(self.csv_file, "99", "2026-11-01", "2026-11-03")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("ZeroDivisionError", result.stderr)


if __name__ == "__main__":
    unittest.main()
