"""Tests for charts/make_charts.py — runs offline on a read-only checkout."""

import csv
import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

# ---------------------------------------------------------------------------
# Locate repo root from this test file
# ---------------------------------------------------------------------------
REPO_ROOT = Path(__file__).resolve().parent.parent

SCRIPT = REPO_ROOT / "charts" / "make_charts.py"

# Every raw CSV the script reads (relative to repo root)
RAW_FILES = [
    "recipes/030-two-card-workstation-thermal-30-days/raw/daily-summary-30d.csv",
    "recipes/030-two-card-workstation-thermal-30-days/raw/monitor-alert-counts-by-day.csv",
    "recipes/031-busy-is-not-working-gpu-utilization-vs-power/raw/busy_vs_power_by_day.csv",
    "recipes/032-same-load-temperature-step-and-what-we-cannot-claim/raw/fullpower-temp-fan-by-day.csv",
    "recipes/033-minimax-h3-cooldown-gate-and-guarded-batches/raw/h3-cooldown-events.csv",
    "recipes/033-minimax-h3-cooldown-gate-and-guarded-batches/raw/h3-loop-batches.csv",
    "recipes/034-text-model-serving-30-days-counters-and-single-stream/raw/vllm-counter-deltas-by-day.csv",
    "recipes/035-image-and-video-job-ledgers-30-days/raw/images-by-day-state.csv",
]

EXPECTED_SVGS = [
    "busy-fraction-vs-low-power-daily.svg",
    "gpu-temperature-daily-30d.svg",
    "h3-cooldown-and-batch-results.svg",
    "image-jobs-per-day-by-state.svg",
    "same-load-temperature-by-day.svg",
    "text-model-prompt-tokens-per-day.svg",
    "warning-minutes-by-day.svg",
]

# ---------------------------------------------------------------------------
# Guard: matplotlib availability
# ---------------------------------------------------------------------------
_HAS_MATPLOTLIB = importlib.util.find_spec("matplotlib") is not None


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _copy_repo(tmp_path):
    """Copy the script, all raw data, and the charts folder into *tmp_path*."""
    charts_dst = Path(tmp_path) / "charts"
    charts_dst.mkdir()
    shutil.copy2(SCRIPT, charts_dst / "make_charts.py")

    for rel in RAW_FILES:
        src = REPO_ROOT / rel
        dst = Path(tmp_path) / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)

    # Copy existing SVGs so the script can overwrite them
    for svg in EXPECTED_SVGS:
        src = REPO_ROOT / "charts" / svg
        if src.exists():
            shutil.copy2(src, charts_dst / svg)

    return Path(tmp_path)


def _run_script(cwd):
    """Run make_charts.py from *cwd* and return the CompletedProcess."""
    result = subprocess.run(
        [sys.executable, str(Path(cwd) / "charts" / "make_charts.py")],
        cwd=str(cwd),
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=120,
    )
    return result


def _read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


# ---------------------------------------------------------------------------
# Base class with setUp / tearDown for temp dir and script execution
# ---------------------------------------------------------------------------

class _ChartTestBase(unittest.TestCase):
    """Provides a writable copy of the repo and a pre-run script result."""

    def setUp(self):
        self._tmpdir_obj = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmpdir_obj.cleanup)
        self.tmp_path = Path(self._tmpdir_obj.name)
        self.repo_copy = _copy_repo(self.tmp_path)
        self.proc = _run_script(self.repo_copy)
        self.assertEqual(
            self.proc.returncode, 0,
            f"Script failed:\n{self.proc.stderr}",
        )


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

@unittest.skipUnless(_HAS_MATPLOTLIB, "needs matplotlib")
class TestScriptRunsSuccessfully(_ChartTestBase):
    """Basic smoke: the script exits 0 and prints the chart listing."""

    def test_exit_code_zero(self):
        self.assertEqual(self.proc.returncode, 0)

    def test_prints_sorted_chart_listing(self):
        # The script ends with print(sorted(os.listdir('charts')))
        printed = self.proc.stdout.strip()
        self.assertIn("gpu-temperature-daily-30d.svg", printed)
        self.assertIn("warning-minutes-by-day.svg", printed)

    def test_all_seven_svgs_created(self):
        charts_dir = self.repo_copy / "charts"
        svg_files = sorted(f.name for f in charts_dir.glob("*.svg"))
        self.assertEqual(svg_files, sorted(EXPECTED_SVGS))


@unittest.skipUnless(_HAS_MATPLOTLIB, "needs matplotlib")
class TestSvgContent(_ChartTestBase):
    """Each SVG is valid and contains expected text derived from real data."""

    def test_gpu_temperature_svg_contains_source(self):
        svg = (self.repo_copy / "charts" / "gpu-temperature-daily-30d.svg").read_text(
            encoding="utf-8"
        )
        self.assertIn("recipes/030 raw/daily-summary-30d.csv", svg)
        self.assertIn("MEASURED", svg)

    def test_gpu_temperature_svg_has_title(self):
        svg = (self.repo_copy / "charts" / "gpu-temperature-daily-30d.svg").read_text(
            encoding="utf-8"
        )
        self.assertIn("GPU 0 temperature by UTC day", svg)
        self.assertIn("GPU 1 temperature by UTC day", svg)

    def test_warning_minutes_svg_contains_source(self):
        svg = (self.repo_copy / "charts" / "warning-minutes-by-day.svg").read_text(
            encoding="utf-8"
        )
        self.assertIn("recipes/030 raw/monitor-alert-counts-by-day.csv", svg)

    def test_busy_fraction_svg_contains_source(self):
        svg = (self.repo_copy / "charts" / "busy-fraction-vs-low-power-daily.svg").read_text(
            encoding="utf-8"
        )
        self.assertIn("recipes/031 raw/busy_vs_power_by_day.csv", svg)

    def test_same_load_svg_contains_source(self):
        svg = (self.repo_copy / "charts" / "same-load-temperature-by-day.svg").read_text(
            encoding="utf-8"
        )
        self.assertIn("recipes/032 raw/fullpower-temp-fan-by-day.csv", svg)

    def test_h3_cooldown_svg_contains_source(self):
        svg = (self.repo_copy / "charts" / "h3-cooldown-and-batch-results.svg").read_text(
            encoding="utf-8"
        )
        self.assertIn("recipes/033 raw/h3-cooldown-events.csv", svg)

    def test_image_jobs_svg_contains_source(self):
        svg = (self.repo_copy / "charts" / "image-jobs-per-day-by-state.svg").read_text(
            encoding="utf-8"
        )
        self.assertIn("recipes/035 raw/images-by-day-state.csv", svg)

    def test_tokens_svg_contains_source(self):
        svg = (self.repo_copy / "charts" / "text-model-prompt-tokens-per-day.svg").read_text(
            encoding="utf-8"
        )
        self.assertIn("recipes/034 raw/vllm-counter-deltas-by-day.csv", svg)


@unittest.skipUnless(_HAS_MATPLOTLIB, "needs matplotlib")
class TestRealDataValues(_ChartTestBase):
    """Verify that values from the raw CSVs actually appear in the SVGs."""

    def test_gpu_temp_dates_in_svg(self):
        """Dates from daily-summary-30d.csv appear as tick labels in the SVG."""
        rows = _read_csv(
            self.repo_copy / "recipes/030-two-card-workstation-thermal-30-days/raw/daily-summary-30d.csv"
        )
        # The script uses date[5:] (MM-DD) for tick labels every 3rd day
        expected_dates = [r["date"][5:] for r in rows][::3]
        svg = (self.repo_copy / "charts" / "gpu-temperature-daily-30d.svg").read_text(
            encoding="utf-8"
        )
        for d in expected_dates:
            self.assertIn(d, svg, f"Expected date label {d!r} not found in SVG")

    def test_alert_dates_in_svg(self):
        """Dates from monitor-alert-counts-by-day.csv appear in warning SVG."""
        rows = _read_csv(
            self.repo_copy / "recipes/030-two-card-workstation-thermal-30-days/raw/monitor-alert-counts-by-day.csv"
        )
        dates = sorted(set(r["date"] for r in rows))
        expected_labels = [d[5:] for d in dates][::3]
        svg = (self.repo_copy / "charts" / "warning-minutes-by-day.svg").read_text(
            encoding="utf-8"
        )
        for d in expected_labels:
            self.assertIn(d, svg, f"Expected date label {d!r} not found in SVG")

    def test_image_job_states_in_svg(self):
        """State names from images-by-day-state.csv appear as legend entries."""
        rows = _read_csv(
            self.repo_copy / "recipes/035-image-and-video-job-ledgers-30-days/raw/images-by-day-state.csv"
        )
        states = sorted(set(r["state"] for r in rows))
        svg = (self.repo_copy / "charts" / "image-jobs-per-day-by-state.svg").read_text(
            encoding="utf-8"
        )
        for st in states:
            self.assertIn(st, svg, f"Expected state {st!r} not found in SVG")

    def test_batch_results_in_svg(self):
        """Result labels from h3-loop-batches.csv appear in the H3 SVG."""
        rows = _read_csv(
            self.repo_copy / "recipes/033-minimax-h3-cooldown-gate-and-guarded-batches/raw/h3-loop-batches.csv"
        )
        results = sorted(set(r["result"] for r in rows))
        svg = (self.repo_copy / "charts" / "h3-cooldown-and-batch-results.svg").read_text(
            encoding="utf-8"
        )
        for res in results:
            self.assertIn(res, svg, f"Expected result {res!r} not found in SVG")

    def test_model_name_in_tokens_svg(self):
        """The model filter 'genesis-qwen' is used; title mentions 'text model'."""
        svg = (self.repo_copy / "charts" / "text-model-prompt-tokens-per-day.svg").read_text(
            encoding="utf-8"
        )
        self.assertIn("prompt tokens per day", svg)
        self.assertIn("prefix-cache hit rate", svg)

    def test_gpu_temp_values_are_plotted(self):
        """The SVG contains path elements (the plotted lines), not empty."""
        svg = (self.repo_copy / "charts" / "gpu-temperature-daily-30d.svg").read_text(
            encoding="utf-8"
        )
        # matplotlib SVG output uses <path> for lines
        self.assertIn("<path", svg)
        # The 90°C pause line annotation
        self.assertIn("software pause line 90 C", svg)


@unittest.skipUnless(_HAS_MATPLOTLIB, "needs matplotlib")
class TestModifiedInputChangesOutput(unittest.TestCase):
    """Change an input CSV in the copy and verify the output changes."""

    def setUp(self):
        self._tmpdir_obj = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmpdir_obj.cleanup)
        self.tmp_path = Path(self._tmpdir_obj.name)

    def test_modifying_temp_data_changes_svg(self):
        """Alter a GPU temperature value and confirm the SVG differs."""
        cwd = _copy_repo(self.tmp_path)

        # First run — baseline
        proc1 = _run_script(cwd)
        self.assertEqual(proc1.returncode, 0, proc1.stderr)
        svg1 = (cwd / "charts" / "gpu-temperature-daily-30d.svg").read_text(
            encoding="utf-8"
        )

        # Modify the raw data: bump gpu0_temp_mean by +50 for every row
        csv_path = (
            cwd
            / "recipes/030-two-card-workstation-thermal-30-days/raw/daily-summary-30d.csv"
        )
        rows = _read_csv(csv_path)
        for r in rows:
            r["gpu0_temp_mean"] = str(float(r["gpu0_temp_mean"]) + 50)
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)

        # Second run — modified
        proc2 = _run_script(cwd)
        self.assertEqual(proc2.returncode, 0, proc2.stderr)
        svg2 = (cwd / "charts" / "gpu-temperature-daily-30d.svg").read_text(
            encoding="utf-8"
        )

        self.assertNotEqual(svg1, svg2, "SVG did not change after modifying input data")

    def test_removing_raw_file_causes_failure(self):
        """Delete a required raw CSV and confirm the script fails."""
        cwd = _copy_repo(self.tmp_path)

        # Remove one of the required files
        target = (
            cwd
            / "recipes/030-two-card-workstation-thermal-30-days/raw/daily-summary-30d.csv"
        )
        target.unlink()

        proc = _run_script(cwd)
        self.assertNotEqual(proc.returncode, 0, "Script should fail when a raw file is missing")
        self.assertTrue(
            "FileNotFoundError" in proc.stderr or "no such file" in proc.stderr.lower(),
            f"Expected FileNotFoundError or 'no such file' in stderr, got:\n{proc.stderr}",
        )

    def test_modifying_image_jobs_changes_svg(self):
        """Add a new state to images-by-day-state.csv and see the SVG change."""
        cwd = _copy_repo(self.tmp_path)

        proc1 = _run_script(cwd)
        self.assertEqual(proc1.returncode, 0, proc1.stderr)
        svg1 = (cwd / "charts" / "image-jobs-per-day-by-state.svg").read_text(
            encoding="utf-8"
        )

        # Modify: change job counts dramatically
        csv_path = (
            cwd
            / "recipes/035-image-and-video-job-ledgers-30-days/raw/images-by-day-state.csv"
        )
        rows = _read_csv(csv_path)
        for r in rows:
            r["jobs"] = str(int(r["jobs"]) * 100 + 1)
        with open(csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)

        proc2 = _run_script(cwd)
        self.assertEqual(proc2.returncode, 0, proc2.stderr)
        svg2 = (cwd / "charts" / "image-jobs-per-day-by-state.svg").read_text(
            encoding="utf-8"
        )

        self.assertNotEqual(svg1, svg2, "SVG did not change after modifying image job data")


@unittest.skipUnless(_HAS_MATPLOTLIB, "needs matplotlib")
class TestDeterminism(unittest.TestCase):
    """Two runs on the same data produce identical SVGs."""

    def setUp(self):
        self._tmpdir_obj = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmpdir_obj.cleanup)
        self.tmp_path = Path(self._tmpdir_obj.name)
        self.repo_copy = _copy_repo(self.tmp_path)

    def test_two_runs_produce_identical_output(self):
        proc1 = _run_script(self.repo_copy)
        self.assertEqual(proc1.returncode, 0, proc1.stderr)
        svgs_run1 = {}
        for svg in EXPECTED_SVGS:
            svgs_run1[svg] = (self.repo_copy / "charts" / svg).read_bytes()

        proc2 = _run_script(self.repo_copy)
        self.assertEqual(proc2.returncode, 0, proc2.stderr)
        for svg in EXPECTED_SVGS:
            svg2 = (self.repo_copy / "charts" / svg).read_bytes()
            self.assertEqual(
                svgs_run1[svg], svg2, f"{svg} differs between runs"
            )


if __name__ == "__main__":
    unittest.main()
