"""Tests for menus/003-this-week-on-a-local-ai-box/compaction_summary.py"""

import csv
import importlib.util
import statistics
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "menus" / "003-this-week-on-a-local-ai-box" / "compaction_summary.py"
MENU_DIR = REPO_ROOT / "menus" / "003-this-week-on-a-local-ai-box"


def _find_data_file() -> Path:
    """Locate the compaction records CSV anywhere under the repo root."""
    candidates = list(REPO_ROOT.rglob("compaction-records-20261107.csv"))
    if not candidates:
        raise FileNotFoundError(
            f"Cannot find compaction-records-20261107.csv under {REPO_ROOT}"
        )
    return candidates[0]


DATA_FILE = _find_data_file()


def _run_script(csv_path: Path) -> str:
    """Run compaction_summary.py on the given CSV and return stdout."""
    result = subprocess.run(
        [sys.executable, str(SCRIPT), str(csv_path)],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert result.returncode == 0, f"Script failed:\n{result.stderr}"
    return result.stdout


def _write_csv(path: Path, rows: list) -> None:
    """Write a list of dicts as a CSV file."""
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["session_masked", "seconds", "status"])
        writer.writeheader()
        writer.writerows(rows)


class TestCompactionSummaryOriginalData(unittest.TestCase):
    """Tests that run the script on the real repo data file."""

    def setUp(self):
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self._tmpdir.name)

    def tearDown(self):
        self._tmpdir.cleanup()

    def test_script_runs_and_produces_three_lines(self):
        """The script should produce exactly 3 output lines on the real data."""
        csv_copy = self.tmp_path / "compaction-records-20261107.csv"
        csv_copy.write_bytes(DATA_FILE.read_bytes())
        output = _run_script(csv_copy)
        lines = output.strip().splitlines()
        self.assertEqual(len(lines), 3)

    def test_record_count_matches_file(self):
        """First line should report the correct number of records from the CSV."""
        csv_copy = self.tmp_path / "compaction-records-20261107.csv"
        csv_copy.write_bytes(DATA_FILE.read_bytes())

        with open(DATA_FILE, encoding="utf-8") as f:
            reader = csv.DictReader(f)
            expected_count = sum(1 for _ in reader)

        output = _run_script(csv_copy)
        first_line = output.strip().splitlines()[0]
        self.assertTrue(first_line.startswith(f"{expected_count} records:"))

    def test_status_dict_in_output(self):
        """The status counter in line 1 should reflect actual statuses in the CSV."""
        csv_copy = self.tmp_path / "compaction-records-20261107.csv"
        csv_copy.write_bytes(DATA_FILE.read_bytes())

        with open(DATA_FILE, encoding="utf-8") as f:
            rows = list(csv.DictReader(f))

        expected_status = Counter(r["status"] for r in rows)

        output = _run_script(csv_copy)
        first_line = output.strip().splitlines()[0]
        for status_val, count in expected_status.items():
            self.assertIn(f"'{status_val}'", first_line)
            self.assertIn(str(count), first_line)

    def test_median_completed_seconds(self):
        """Second line should report the correct median of completed seconds."""
        csv_copy = self.tmp_path / "compaction-records-20261107.csv"
        csv_copy.write_bytes(DATA_FILE.read_bytes())

        with open(DATA_FILE, encoding="utf-8") as f:
            rows = list(csv.DictReader(f))

        done = [float(r["seconds"]) for r in rows if r["status"] == "completed"]
        expected_median = statistics.median(done)

        output = _run_script(csv_copy)
        second_line = output.strip().splitlines()[1]
        self.assertIn(f"median completed seconds: {expected_median:.1f}", second_line)

    def test_largest_session_line(self):
        """Third line should report the largest session count and total records."""
        csv_copy = self.tmp_path / "compaction-records-20261107.csv"
        csv_copy.write_bytes(DATA_FILE.read_bytes())

        with open(DATA_FILE, encoding="utf-8") as f:
            rows = list(csv.DictReader(f))

        sessions = Counter(r["session_masked"] for r in rows)
        expected_max_count = sessions.most_common(1)[0][1]
        expected_total = len(rows)

        output = _run_script(csv_copy)
        third_line = output.strip().splitlines()[2]
        self.assertIn(
            f"largest single session: {expected_max_count} of {expected_total} records",
            third_line,
        )


class TestCompactionSummaryModifiedInput(unittest.TestCase):
    """Tests that modify input data and verify the output changes accordingly."""

    def setUp(self):
        self._tmpdir = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self._tmpdir.name)

    def tearDown(self):
        self._tmpdir.cleanup()

    def test_changing_status_changes_median(self):
        """Adding a completed row with a known seconds value changes the median."""
        rows = [
            {"session_masked": "aaa", "seconds": "10", "status": "completed"},
            {"session_masked": "bbb", "seconds": "20", "status": "completed"},
            {"session_masked": "ccc", "seconds": "30", "status": "completed"},
            {"session_masked": "ddd", "seconds": "100", "status": "failed"},
        ]
        csv_file = self.tmp_path / "test.csv"
        _write_csv(csv_file, rows)

        output = _run_script(csv_file)
        # median of [10, 20, 30] = 20.0
        self.assertIn("median completed seconds: 20.0", output)
        self.assertIn("4 records:", output)

    def test_removing_completed_rows_changes_median(self):
        """If we remove a completed row, the median shifts."""
        rows = [
            {"session_masked": "aaa", "seconds": "5", "status": "completed"},
            {"session_masked": "bbb", "seconds": "15", "status": "completed"},
            {"session_masked": "ccc", "seconds": "25", "status": "completed"},
            {"session_masked": "ddd", "seconds": "35", "status": "completed"},
            {"session_masked": "eee", "seconds": "45", "status": "completed"},
        ]
        csv_file = self.tmp_path / "test.csv"
        _write_csv(csv_file, rows)

        # Original median of [5,15,25,35,45] = 25.0
        output = _run_script(csv_file)
        self.assertIn("median completed seconds: 25.0", output)

        # Now remove the row with seconds=15
        rows_modified = rows[:1] + rows[2:]
        csv_file2 = self.tmp_path / "test2.csv"
        _write_csv(csv_file2, rows_modified)

        # New data: [5, 25, 35, 45] -> median = (25+35)/2 = 30.0
        output2 = _run_script(csv_file2)
        self.assertIn("median completed seconds: 30.0", output2)

    def test_all_failed_status_no_completed(self):
        """If no rows are completed, median of empty list should cause an error."""
        rows = [
            {"session_masked": "aaa", "seconds": "10", "status": "failed"},
            {"session_masked": "bbb", "seconds": "20", "status": "timeout"},
        ]
        csv_file = self.tmp_path / "test.csv"
        _write_csv(csv_file, rows)

        result = subprocess.run(
            [sys.executable, str(SCRIPT), str(csv_file)],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        # statistics.median([]) raises StatisticsError
        self.assertNotEqual(result.returncode, 0)

    def test_single_session_dominates(self):
        """When one session has most records, it should be reported as largest."""
        rows = [
            {"session_masked": "big_session", "seconds": "10", "status": "completed"},
            {"session_masked": "big_session", "seconds": "20", "status": "completed"},
            {"session_masked": "big_session", "seconds": "30", "status": "completed"},
            {"session_masked": "small_session", "seconds": "40", "status": "completed"},
        ]
        csv_file = self.tmp_path / "test.csv"
        _write_csv(csv_file, rows)

        output = _run_script(csv_file)
        # largest session: 3 of 4 records
        self.assertIn("largest single session: 3 of 4 records", output)

    def test_modified_record_count_reflected(self):
        """Adding rows should increase the record count in output."""
        rows = [
            {"session_masked": "aaa", "seconds": "10", "status": "completed"},
        ]
        csv_file = self.tmp_path / "test.csv"
        _write_csv(csv_file, rows)

        output = _run_script(csv_file)
        self.assertIn("1 records:", output)

        rows.append({"session_masked": "bbb", "seconds": "20", "status": "failed"})
        csv_file2 = self.tmp_path / "test2.csv"
        _write_csv(csv_file2, rows)

        output2 = _run_script(csv_file2)
        self.assertIn("2 records:", output2)


if __name__ == "__main__":
    unittest.main()
