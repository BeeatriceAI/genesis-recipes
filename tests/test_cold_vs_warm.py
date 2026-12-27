"""Tests for menus/003-this-week-on-a-local-ai-box/cold_vs_warm.py"""

import csv
import importlib.util
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "menus" / "003-this-week-on-a-local-ai-box" / "cold_vs_warm.py"
REAL_CSV = REPO_ROOT / "raw" / "image-job-timings-20261106.csv"


def _write_csv(path, rows):
    """Write a list of dicts as CSV with the expected columns."""
    fieldnames = ["model", "load_seconds", "generation_seconds"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _run(csv_path):
    result = subprocess.run(
        [sys.executable, str(SCRIPT), str(csv_path)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=30,
    )
    return result


class TestColdVsWarm(unittest.TestCase):

    # -------------------------------------------------------------------
    # Test 1: Run against the real repo CSV and verify structural properties
    #         and that output lines are well-formed with plausible values.
    # -------------------------------------------------------------------
    def test_real_csv_output_structure(self):
        self.assertTrue(REAL_CSV.exists(), f"Expected data file not found: {REAL_CSV}")
        result = _run(REAL_CSV)
        self.assertEqual(result.returncode, 0, f"Script failed:\n{result.stderr}")

        lines = result.stdout.strip().splitlines()
        self.assertGreater(len(lines), 0, "No output produced")

        pattern = re.compile(
            r"^(.+): (\d+) jobs, median generation ([\d.]+) s, (\d+) cold, median cold load ([\d.]+|n/a) s$"
        )
        for line in lines:
            m = pattern.match(line)
            self.assertIsNotNone(m, f"Unexpected output line: {line!r}")
            model, n_jobs, med_gen, n_cold, med_load = m.groups()
            self.assertGreater(int(n_jobs), 0)
            self.assertGreaterEqual(float(med_gen), 0)
            self.assertGreaterEqual(int(n_cold), 0)
            self.assertLessEqual(int(n_cold), int(n_jobs))
            if med_load != "n/a":
                self.assertGreater(float(med_load), 0)

    # -------------------------------------------------------------------
    # Test 2: Verify actual computed values against a small hand-crafted CSV.
    # -------------------------------------------------------------------
    def test_known_values_small_csv(self):
        with tempfile.TemporaryDirectory() as tmp_path:
            csv_file = os.path.join(tmp_path, "test_timings.csv")
            rows = [
                # model-alpha: 3 jobs, all cold
                {"model": "model-alpha", "load_seconds": "2.0", "generation_seconds": "10.0"},
                {"model": "model-alpha", "load_seconds": "4.0", "generation_seconds": "20.0"},
                {"model": "model-alpha", "load_seconds": "6.0", "generation_seconds": "30.0"},
                # model-beta: 4 jobs, 2 cold, 2 warm (load_seconds=0)
                {"model": "model-beta", "load_seconds": "0", "generation_seconds": "5.0"},
                {"model": "model-beta", "load_seconds": "0", "generation_seconds": "7.0"},
                {"model": "model-beta", "load_seconds": "3.0", "generation_seconds": "9.0"},
                {"model": "model-beta", "load_seconds": "5.0", "generation_seconds": "11.0"},
            ]
            _write_csv(csv_file, rows)

            result = _run(csv_file)
            self.assertEqual(result.returncode, 0, f"Script failed:\n{result.stderr}")

            lines = result.stdout.strip().splitlines()
            self.assertEqual(len(lines), 2, f"Expected 2 model lines, got {len(lines)}")

            # Models are sorted alphabetically
            self.assertTrue(lines[0].startswith("model-alpha:"))
            self.assertTrue(lines[1].startswith("model-beta:"))

            # model-alpha: 3 jobs, median generation = 20.0, 3 cold, median cold load = 4.0
            self.assertIn("3 jobs", lines[0])
            self.assertIn("median generation 20.0 s", lines[0])
            self.assertIn("3 cold", lines[0])
            self.assertIn("median cold load 4.0 s", lines[0])

            # model-beta: 4 jobs, median generation = median(5,7,9,11) = 8.0, 2 cold, median cold load = median(3,5) = 4.0
            self.assertIn("4 jobs", lines[1])
            self.assertIn("median generation 8.0 s", lines[1])
            self.assertIn("2 cold", lines[1])
            self.assertIn("median cold load 4.0 s", lines[1])

    # -------------------------------------------------------------------
    # Test 3: Model with no cold jobs shows "n/a" for median cold load.
    # -------------------------------------------------------------------
    def test_no_cold_jobs_shows_na(self):
        with tempfile.TemporaryDirectory() as tmp_path:
            csv_file = os.path.join(tmp_path, "warm_only.csv")
            rows = [
                {"model": "warm-model", "load_seconds": "0", "generation_seconds": "3.0"},
                {"model": "warm-model", "load_seconds": "0", "generation_seconds": "5.0"},
            ]
            _write_csv(csv_file, rows)

            result = _run(csv_file)
            self.assertEqual(result.returncode, 0, f"Script failed:\n{result.stderr}")

            line = result.stdout.strip()
            self.assertIn("0 cold", line)
            self.assertIn("median cold load n/a s", line)

    # -------------------------------------------------------------------
    # Test 4: Modify input data in a copy and observe different output.
    # -------------------------------------------------------------------
    def test_modified_input_changes_output(self):
        with tempfile.TemporaryDirectory() as tmp_path:
            csv_file = os.path.join(tmp_path, "modified.csv")
            # Original: one model, one job, cold load 10s, generation 5s
            rows = [
                {"model": "test-model", "load_seconds": "10.0", "generation_seconds": "5.0"},
            ]
            _write_csv(csv_file, rows)

            result_before = _run(csv_file)
            self.assertEqual(result_before.returncode, 0)
            self.assertIn("median generation 5.0 s", result_before.stdout)
            self.assertIn("median cold load 10.0 s", result_before.stdout)

            # Modify: change generation to 99s and load to 1s
            rows[0]["generation_seconds"] = "99.0"
            rows[0]["load_seconds"] = "1.0"
            _write_csv(csv_file, rows)

            result_after = _run(csv_file)
            self.assertEqual(result_after.returncode, 0)
            self.assertIn("median generation 99.0 s", result_after.stdout)
            self.assertIn("median cold load 1.0 s", result_after.stdout)

            # Outputs must differ
            self.assertNotEqual(result_before.stdout, result_after.stdout)

    # -------------------------------------------------------------------
    # Test 5: Script fails gracefully (non-zero exit) on a missing file.
    # -------------------------------------------------------------------
    def test_missing_file_causes_failure(self):
        with tempfile.TemporaryDirectory() as tmp_path:
            nonexistent = os.path.join(tmp_path, "does_not_exist.csv")
            result = _run(nonexistent)
            self.assertNotEqual(result.returncode, 0)

    # -------------------------------------------------------------------
    # Test 6: Empty CSV (header only) produces no output lines.
    # -------------------------------------------------------------------
    def test_empty_csv_no_output(self):
        with tempfile.TemporaryDirectory() as tmp_path:
            csv_file = os.path.join(tmp_path, "empty.csv")
            _write_csv(csv_file, [])

            result = _run(csv_file)
            self.assertEqual(result.returncode, 0)
            self.assertEqual(result.stdout.strip(), "")


if __name__ == "__main__":
    unittest.main()
