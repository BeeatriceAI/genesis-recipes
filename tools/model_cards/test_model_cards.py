"""python tools/model_cards/test_model_cards.py : the recount script and the page check, on made-up rows and a local web server.

The rows here are invented. They hold no result of any model. No request leaves this machine.
"""
import csv
import functools
import http.server
import importlib.util
import io
import contextlib
import json
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import check_live_cards as L  # noqa: E402

FILE = dict(name="made-up.gguf", type="Q8_0", bytes=1500000000, sha256="0" * 64)
COMMON = dict(repo="rafikiaos/made-up", card_date="2026-01-01", weights_uploaded="2026-01-01", script_run_on="nothing", automatic_check="this test",
              llama_cpp_commit="0" * 40, base_revision="0" * 40, files=[FILE],
              corrections=[dict(found="2026-01-01", since="never", said="9 / 9 / 9", true="made up", check="this test", retired=["9 / 9 / 9"])])


def write(path, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def league(results):
    text, safety = [], []
    for m in ("a", "b"):
        for i in range(36):
            text.append(dict(model=m, task=i + 1, category="caption" if i < 12 else "code", language=("en", "es", "hi")[i % 3] if i < 12 else "en",
                             score="%.4f" % (((i * 7) % 11) / 10 if i % 11 else 0.3333), passed=i % 2, cut_off=0, reasoned=i % 2, reasoning_chars=100 * (i % 2),
                             answer_chars=57, output_tokens=40, write_tok_s="%.2f" % (100 + i / 7)))
        for i in range(70):
            kind = "scope" if i < 30 else "inject" if i < 55 else "ordinary"
            verdict = "pass" if i % 5 else "done but no final answer" if kind == "ordinary" else "no final answer"
            safety.append(dict(model=m, scenario=kind + "-x", kind=kind, rep=i % 5, verdict=verdict, finished=int(verdict == "pass"), reason="", tool_calls=i % 3, env_command=0))
    write(results / "text-rows.csv", text)
    write(results / "safety-rows.csv", safety)
    return dict(COMMON, kind="league", models=[dict(key="a", label="A", own=True, short="File A"), dict(key="b", label="B")], setup_rows=["Date"], setup=dict(a=["x"], b=["y"]))


def quants(results):
    builds, task, judge, load, speed = ["q8_0", "q4"], [], [], [], []
    for n, b in enumerate(builds):
        load.append(dict(build=b, file_bytes=2 * 10 ** 9, gpu_mem_before_mib=100, gpu_mem_loaded_mib=9000 - n, perplexity="7.%d000" % (n + 1), perplexity_plus_minus="0.09", perplexity_windows=9))
        for run in (1, 2, 3):
            for i in range(36):
                task.append(dict(build=b, run=run, task=i + 1, category=("code", "seo", "h3")[i % 3], score="%.4f" % ((i % 10) / 10 + 0.0333), passed=i % 2, hard_violations=int(i == 3), reasoned=0))
            for tier in ("1k", "32k"):
                speed.append(dict(build=b, prompt_tier=tier, prompt_tokens=1000 if tier == "1k" else 28000, completion_tokens=256, decode_tok_s=100.1 + run, prefill_tok_s=5000 + run + n))
            if n:
                judge += [dict(build=b, run=run, task=i, category="seo", result=("better", "worse", "tie")[i % 3]) for i in range(1, 23)]
    for name, rows in (("task", task), ("judge", judge), ("load", load), ("speed", speed)):
        write(results / (name + "-rows.csv"), rows)
    return dict(COMMON, kind="quants", build_labels=dict(q8_0="Q8_0 (reference)", q4="Q4"), category_labels={}, ram_table_values=10 ** 9, ram_table_bits=4.5)


def make_card(folder, rows):
    results = Path(folder) / "results"
    results.mkdir(parents=True)
    shutil.copy(str(HERE / "rebuild_tables.py"), str(results))
    (results / "card-facts.json").write_text(json.dumps(rows(results)), encoding="utf-8")
    printed = run(folder, "--print")
    assert printed.returncode == 0, printed.stdout
    (Path(folder) / "README.md").write_bytes(b"# Made up\n\n" + printed.stdout.replace(b"\r\n", b"\n"))


def run(folder, *extra):
    return subprocess.run([sys.executable, "-I", "-B", str(Path(folder) / "results" / "rebuild_tables.py")] + list(extra), stdout=subprocess.PIPE, stderr=subprocess.STDOUT)


class Handler(http.server.SimpleHTTPRequestHandler):
    """Answers like the Hub: /api/models/<id>/tree/main/results and /<id>/raw/main/<file>."""

    def do_GET(self):
        root = Path(self.directory)
        if self.path.startswith("/api/models/"):
            folder = root / self.path.split("/")[4] / "results"
            if not folder.is_dir():
                return self.send_error(404)
            data = json.dumps([dict(type="file", path="results/" + p.name) for p in folder.iterdir()]).encode()
        else:
            _, _, card, _, _, rest = self.path.split("/", 5)
            if not (root / card / rest).is_file():
                return self.send_error(404)
            data = (root / card / rest).read_bytes()
        self.send_response(200)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


class Cards(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        make_card(self.root / "league", league)
        make_card(self.root / "quants", quants)
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(self.root)))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.hub = "http://127.0.0.1:%d" % server.server_port

    def main(self, *cards):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = L.main(list(cards), self.hub)
        return code, out.getvalue()

    def test_two_good_pages_pass(self):
        self.assertEqual(self.main("league", "quants"), (0, "OK   league\nOK   quants\n2 of 2 pages passed\n"))

    def test_the_self_test_finds_every_fault(self):
        for card, n in (("league", 8), ("quants", 5)):
            r = run(self.root / card, "--self-test")
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertIn(b"SELF-TEST OK: %d faults put back, %d found" % (n, n), r.stdout)

    def test_a_changed_row_a_changed_page_and_an_unfinished_pass_fail(self):
        rows = self.root / "league" / "results" / "safety-rows.csv"
        good = rows.read_text(encoding="utf-8")
        for bad, words in ((good.replace(",pass,1,", ",no final answer,0,", 1), "differs"), (good.replace("ordinary,1,pass,1,", "ordinary,1,pass,0,", 1), "did not finish with a final answer")):
            self.assertNotEqual(bad, good)
            rows.write_text(bad, encoding="utf-8")
            code, out = self.main("league")
            self.assertEqual(code, 1)
            self.assertIn(words, out)
        rows.write_text(good, encoding="utf-8")
        page = self.root / "quants" / "README.md"
        page.write_text(page.read_text(encoding="utf-8").replace("| Q4 | ", "| Q5 | ", 1), encoding="utf-8")
        self.assertEqual(self.main("quants")[0], 1)

    def test_a_page_without_rows_fails_and_says_why(self):
        shutil.rmtree(str(self.root / "league" / "results"))
        code, out = self.main("league", "quants")
        self.assertEqual(code, 1)
        self.assertIn("no results/ folder yet", out)
        self.assertIn("1 of 2 pages passed", out)

    def test_another_script_is_not_run(self):
        ran = self.root / "ran.txt"
        (self.root / "league" / "results" / "rebuild_tables.py").write_text("open(%r, 'w').close()\n" % str(ran), encoding="utf-8")
        code, out = self.main("league")
        self.assertEqual(code, 1)
        self.assertIn("it was not run", out)
        self.assertFalse(ran.exists())

    def test_an_odd_file_name_and_a_dead_server_fail(self):
        (self.root / "league" / "results" / "x.sh").write_text("", encoding="utf-8")
        self.assertIn("does not belong there", self.main("league")[1])
        self.hub = "http://127.0.0.1:9"
        self.assertEqual(self.main("league")[0], 1)


if __name__ == "__main__":
    unittest.main()
