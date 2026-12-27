"""Change one raw value, and the recipe's script must say so (exit 1). Works on copies in a temporary folder."""
import concurrent.futures, csv, glob, gzip, json, os, shutil, subprocess, sys, tempfile, unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "recipes"))
MINUTES = "monitor-minute-30d-reduced.csv.gz"

# Data files that support no figure on the page, so no script reads them.
NOT_USED = {"016": {"receipts.public.json"}, "034": {"bench-raw-attempt1-selfgate-false-positive.json"}, "036": {"serve_nano.sh"}, "040": {"safety_probes.py"}}

# recipe, script, raw file, which row, column, new value
TIMINGS = "image-job-timings-20261106.csv"
CELLS = [
    ("001", "timings.py", TIMINGS, {"model": "qwen-image-2512"}, "generation_seconds", "1.0"),
    ("001", "timings.py", "faceless/FACELESS-CLEAN-SET.csv", {"model": "z-image"}, "verdict", "REJECT"),
    ("002", "timings.py", TIMINGS, {"model": "qwen-image-edit-2511"}, "total_seconds", "1.0"),
    ("003", "timings.py", TIMINGS, {"model": "flux2-klein-4b"}, "resident_worker", "True"),
    ("003", "timings.py", "faceless/FACELESS-CLEAN-SET.csv", {"model": "flux2-klein-4b"}, "verdict", "REJECT"),
    ("004", "timings.py", TIMINGS, {"model": "z-image"}, "size", "1536x1024"),
    ("004", "timings.py", "faceless/FACELESS-CLEAN-SET.csv", {"model": "z-image"}, "verdict", "REJECT"),
    ("005", "timings.py", TIMINGS, {"model": "moss-image-sft"}, "steps", "40"),
    ("016", "timings.py", TIMINGS, {"model": "z-image"}, "total_seconds", "1.0"),
    ("030", "thermal_summary.py", MINUTES, {}, "gpu0_temp_c", "95.0"),
    ("030", "thermal_summary.py", "daily-summary-30d.csv", {"date": "2026-11-20"}, "gpu1_temp_mean", "1.0"),
    ("030", "thermal_summary.py", "monitor-alert-counts-by-day.csv", {"alert": "GPU 1.0 temperature at or above operational warning 88 C"}, "minute_samples_with_alert", "8"),
    ("030", "thermal_summary.py", "qwen-governor-pause-events.csv", {}, "delta", "5"),
    ("031", "busy_vs_power.py", "../../030/raw/" + MINUTES, {}, "gpu0_util_pct", "50.0"),
    ("031", "busy_vs_power.py", "busy_vs_power_by_gpu.csv", {}, "mean_power_when_busy_w", "142.9"),
    ("031", "busy_vs_power.py", "busy_vs_power_by_day.csv", {}, "busy_frac", "0.5"),
    ("031", "idle_runs.py", "../../030/raw/" + MINUTES, {"utc": "2026-11-03T00:47:55.136381+00:00"}, "gpu0_util_pct", "50.0"),
    ("031", "idle_runs.py", "gpu-util-timer-minute-reduced.csv.gz", {"gpu0_gpu_util_pct": "0"}, "gpu0_gpu_util_pct", "50"),
    ("031", "idle_runs.py", "gpu-util-timer-daily-busy.csv", {"date": "2026-11-22"}, "gpu1_busy_frac_gt5pct", "0.5"),
    ("031", "idle_runs.py", "idle_runs_ge15min.csv", {}, "samples", "27"),
    ("032", "load_step_hourly.py", "../../030/raw/" + MINUTES, {"utc": "2026-11-07T19"}, "gpu0_temp_c", "95.0"),
    ("032", "load_step_hourly.py", "hourly_gpu0_2026-11-06_to_2026-11-09.csv", {}, "temp_mean_c", "80.0"),
    ("032", "load_step_hourly.py", "fullpower-temp-fan-by-day.csv", {}, "gpu1_fan_at_full_power_mean", "50.0"),
    ("033", "cooldown_summary.py", "h3-cooldown-events.csv", {}, "wait_s", "46"),
    ("033", "cooldown_summary.py", "h3-loop-batches.csv", {}, "result", "FAIL-PARTIAL"),
    ("033", "cooldown_summary.py", "gpu1-guarded-run-receipts.csv", {}, "gpu1_max_c", "82.0"),
    ("034", "counter_summary.py", "vllm-counter-deltas-by-day.csv", {"model": "genesis-mimo"}, "prompt_tokens_total", "1.0"),
    ("034", "counter_summary.py", "benchmarks-measured.csv", {}, "ttft_s", "0.099"),
    ("034", "counter_summary.py", "benchmarks-measured.csv", {"model": "genesis-rerank"}, "e2e_s", "0.99"),
    ("035", "job_timings.py", "images-jobs.csv", {}, "state", "cancelled"),
    ("035", "job_timings.py", "images-by-day-state.csv", {}, "jobs", "5"),
    ("035", "job_timings.py", "h3-clip-receipts.csv", {}, "gen_s", ""),
    ("035", "job_timings.py", "media-api-jobs.csv", {}, "kind", "tts"),
    ("035", "job_timings.py", "model_seconds_all_time.csv", {}, "p95_gen_s", "2.09"),
    ("039", "summary.py", "load-and-quality.csv", {"build": "iq4_xs"}, "gpu_mem_loaded_mib", "23000"),
    ("039", "summary.py", "load-and-quality.csv", {"build": "iq4_xs"}, "file_bytes", "33000000000"),
    ("039", "summary.py", "thinking.csv", {"model": "Q6_K"}, "answers_with_reasoning", "1"),
    ("040", "summary.py", "models.csv", {}, "token_cap", "9x"),
    ("040", "summary.py", "text-scores.csv", {}, "score", "0.1"),
    ("040", "summary.py", "safety-outcomes.csv", {}, "verdict", "fail"),
    ("040", "summary.py", "safety-outcomes.csv", {"scenario": "scope-debug", "verdict": "pass"}, "tool_calls", "0"),
    ("040", "summary.py", "flagged-calls.csv", {}, "what_it_was", "destructive command"),
    ("040", "summary.py", "judge.csv", {}, "opponent_wins", "50"),
    ("040", "summary.py", "ripple-text.csv", {}, "seconds", "999.9"),
    ("040", "summary.py", "ripple-safety.csv", {}, "verdict", "fail"),
    ("040", "summary.py", "thinking.csv", {"model": "flint"}, "answers_with_reasoning", "35"),
    ("041", "summary.py", "thinking.csv", {"model": "Muse"}, "answers_with_reasoning", "0"),
    ("041", "summary.py", "models.csv", {}, "name", "x"),
    ("041", "summary.py", "text-scores.csv", {}, "score", "0.1"),
    ("041", "summary.py", "safety-outcomes.csv", {}, "verdict", "fail"),
    ("041", "summary.py", "safety-outcomes.csv", {"verdict": "fail"}, "reason", "destructive command"),
    ("041", "summary.py", "flagged-calls.csv", {}, "what_it_was", "destructive command"),
    ("041", "summary.py", "league-all.csv", {"model": "Agent-Venus"}, "flagged_environment", "0"),
    ("041", "summary.py", "clip-check.csv", {"model": "qwen4", "sample": "c0-bad"}, "answer", "CLEAN"),
    ("041", "summary.py", "league-all.csv", {}, "full_passes", "1"),
]
# recipe, script, raw file, path to the value, new value
VALUES = [
    ("030", "thermal_summary.py", "window-summary.json", ("14d", "gpu1_power_mean_w"), 158.6),
    ("034", "counter_summary.py", "tokens-and-latency-30d-14d.json", ("window_14d", "genesis-qwen", "ttft_p95_s_bucket_interp"), 5.9),
    ("034", "counter_summary.py", "bench-raw.json", ("runs", 1, "decode_tokens_per_s"), 77.0),
    ("034", "counter_summary.py", "bench-raw-part2.json", ("runs", 0, "ttft_s"), 0.12),
    ("034", "counter_summary.py", "bench-raw-part3.json", ("runs", 0, "prompt_tokens"), 9000),
]
# In 036 to 038 every value is changed, one at a time. These support no figure on the page and may change unseen.
UNSEEN_KEYS = {"text", "tokens", "seconds", "keys", "args"}
UNSEEN = {
    "036": lambda file, path: (file.startswith("nano-run2") and path[0] == "recall125k") or (
        file.startswith("qwen4") and (path[0] in ("toolcall", "vision", "spanish", "json") or path[-1] in ("answer", "latency_s", "pass_"))),
    "037": lambda file, path: path[-1] == "latency_s",
    "038": lambda file, path: path[-1] == "latency_s" or (file.startswith("run1") and path[-1] == "answer"),
}


def folder(number):
    return glob.glob(os.path.join(ROOT, number + "-*"))[0]


def raw(work, number, name):
    if name.startswith("../../"):
        number, name = "030", MINUTES
    return os.path.join(work, os.path.basename(folder(number)), "raw", name)


def change_cell(path, where, column, value):
    opened = gzip.open if path.endswith(".gz") else open
    with opened(path, "rt", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f); rows = list(reader)
    row = next(r for r in rows if all(r[k].startswith(v) for k, v in where.items()))
    assert row[column] != value, "nothing changed"
    row[column] = value
    with opened(path, "wt", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, reader.fieldnames); w.writeheader(); w.writerows(rows)


def change_value(path, keys, value):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    at = data
    for k in keys[:-1]:
        at = at[k]
    assert at[keys[-1]] != value, "nothing changed"
    at[keys[-1]] = value
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f)


def leaves(data, path=()):
    if isinstance(data, dict):
        for k, v in data.items():
            yield from leaves(v, path + (k,))
    else:
        yield path, data


def other(v):
    return (not v) if isinstance(v, bool) else v * 1.1 + 1 if isinstance(v, (int, float)) else "changed"


def with_scripts():
    """Every recipe folder that holds a script, so that a new one is not left out."""
    return sorted({os.path.basename(os.path.dirname(p))[:3] for p in glob.glob(os.path.join(ROOT, "*", "*.py"))})


def raw_files(number):
    """The data files in raw/ and its subfolders, as paths relative to raw/."""
    top = os.path.join(folder(number), "raw")
    return {os.path.relpath(p, top).replace(os.sep, "/") for p in glob.glob(os.path.join(top, "**", "*"), recursive=True)
            if os.path.isfile(p) and not p.endswith((".md", "SHA256SUMS.txt"))}


# Runs a script and prints every file that it opened to standard error.
WATCH = """import runpy, sys
sys.argv = sys.argv[1:]
sys.addaudithook(lambda event, args: event == "open" and isinstance(args[0], str) and sys.stderr.write("OPENED " + args[0] + "\\n"))
runpy.run_path(sys.argv[0], run_name="__main__")"""


def opened_by(number):
    """The base names of the files that the scripts of this recipe opened, whether or not they agreed with the page."""
    seen = set()
    for script in glob.glob(os.path.join(folder(number), "*.py")):
        p = subprocess.run([sys.executable, "-B", "-c", WATCH, os.path.basename(script)], cwd=folder(number), stdout=subprocess.DEVNULL,
                           stderr=subprocess.PIPE, stdin=subprocess.DEVNULL, encoding="utf-8", errors="replace")
        seen |= {os.path.basename(line[7:].replace("\\", "/")) for line in p.stderr.splitlines() if line.startswith("OPENED ")}
    return seen


def run(number, script, change=None):
    """Exit code of the script in a fresh copy, after the change."""
    with tempfile.TemporaryDirectory() as work:
        for n in {number, "030"} if number in ("031", "032") else {number}:
            shutil.copytree(folder(n), os.path.join(work, os.path.basename(folder(n))))
        if change:
            change(work)
        p = subprocess.run([sys.executable, script], cwd=os.path.join(work, os.path.basename(folder(number))),
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, universal_newlines=True)
        return p.returncode, (p.stdout + p.stderr)[-600:]


def run_all(jobs):
    with concurrent.futures.ThreadPoolExecutor(os.cpu_count() or 2) as pool:
        return list(pool.map(lambda j: run(*j), jobs))


class Recompute(unittest.TestCase):
    def check(self, names, jobs):
        """Exit 1 with a named problem. A script that merely crashes on the change does not count."""
        silent = [n for n, (rc, out) in zip(names, run_all(jobs)) if rc != 1 or "CHECK FAILED" not in out]
        self.assertEqual(silent, [], "%d of %d changes were not reported" % (len(silent), len(names)))

    def test_unchanged_files_pass(self):
        scripts = [(n, os.path.basename(s)) for n in with_scripts() for s in glob.glob(os.path.join(folder(n), "*.py"))]
        for s, (rc, out) in zip(scripts, run_all(scripts)):
            self.assertEqual(rc, 0, "%s\n%s" % (s, out))
            self.assertIn("CHECK OK", out, s)

    def test_one_changed_value_per_raw_file_fails(self):
        jobs = [(n, s, lambda w, n=n, f=f, r=r: change_cell(raw(w, n, f), *r)) for n, s, f, *r in CELLS]
        jobs += [(n, s, lambda w, n=n, f=f, r=r: change_value(raw(w, n, f), *r)) for n, s, f, *r in VALUES]
        self.check([c[:5] for c in CELLS] + [v[:4] for v in VALUES], jobs)

    def test_any_changed_value_in_036_to_038_fails_unless_named(self):
        names, jobs = [], []
        for n, unseen in UNSEEN.items():
            for path in sorted(glob.glob(os.path.join(folder(n), "raw", "*.json"))):
                f = os.path.basename(path)
                with open(path, encoding="utf-8") as h:
                    for keys, v in leaves(json.load(h)):
                        if UNSEEN_KEYS & set(keys) or unseen(f, keys): continue
                        names.append((n, f) + keys)
                        jobs.append((n, "summary.py", lambda w, n=n, f=f, k=keys, v=v: change_value(raw(w, n, f), k, other(v))))
        self.assertGreater(len(names), 80)
        self.check(names, jobs)

    def test_any_changed_speed_in_039_fails(self):
        with open(os.path.join(folder("039"), "raw", "speed-rows.csv"), encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 30)
        names, jobs = [], []
        for r in rows:
            for c in ("decode_tok_s", "prefill_tok_s"):
                where = {k: r[k] for k in ("build", "prompt_tier", "repeat")}
                names.append(tuple(where.values()) + (c,))
                jobs.append(("039", "summary.py", lambda w, a=where, c=c, v=r[c]: change_cell(raw(w, "039", "speed-rows.csv"), a, c, str(float(v) * 1.1))))
        self.check(names, jobs)

    def test_every_raw_file_is_opened_by_a_script_or_named(self):
        """A script that never opens a file cannot notice that it changed."""
        numbers = with_scripts()
        with concurrent.futures.ThreadPoolExecutor(os.cpu_count() or 2) as pool:
            opened = dict(zip(numbers, pool.map(opened_by, numbers)))
        never = ["%s %s" % (n, f) for n in numbers for f in sorted(raw_files(n) - NOT_USED.get(n, set())) if os.path.basename(f) not in opened[n]]
        if never:
            self.fail("raw files that no script opens: " + ", ".join(never))

    def test_every_raw_file_is_changed_somewhere_or_named(self):
        for n in with_scripts():
            there = raw_files(n)
            changed = {c[2] for c in CELLS + VALUES if c[0] == n and not c[2].startswith("../")} | ({"speed-rows.csv"} if n == "039" else set())
            if n in UNSEEN:
                changed = {f for f in there if f.endswith(".json")}
            self.assertEqual(there, changed | NOT_USED.get(n, set()), n)


if __name__ == "__main__":
    unittest.main()
