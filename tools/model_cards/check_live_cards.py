#!/usr/bin/env python3
"""Check the rafikiaos model pages on Hugging Face from the outside. Standard library only.

    python tools/model_cards/check_live_cards.py            every page below
    python tools/model_cards/check_live_cards.py flint-Q8_0-GGUF

For each page it downloads README.md and the small files in results/ (never a model file) into a temporary folder.
The page's rebuild_tables.py must be byte for byte the copy beside this file; only then is it run, first as the check
of the page, then with --self-test. Exit code 0: every page passed. Exit code 1: a page failed, or has no results/ folder.
"""
import json
import re
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
HUB = "https://huggingface.co"
OWNER = "rafikiaos"
CARDS = ["Qwen4-35B-A3B-GGUF-noimatrix", "Nemotron-Labs-Cascade-3-30B-A3B-GGUF", "flint-Q8_0-GGUF",
         "Muse-Glimmer-1.5-30B-Q8_0-GGUF", "Ling-3.2-air-Q4_K_M-GGUF"]
SMALL = 1000000     # bytes; the files in results/ are far below this


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "model-card-check"}), timeout=60) as r:
        data = r.read(SMALL + 1)
    if len(data) > SMALL:
        raise ValueError("%s is larger than %d bytes" % (url, SMALL))
    return data


def check(card, hub=HUB):
    """Problems of one page. Empty list: it passed."""
    page = "%s/%s/raw/main/" % (hub, OWNER + "/" + card)
    try:
        listing = json.loads(get("%s/api/models/%s/%s/tree/main/results" % (hub, OWNER, card)))
        names = sorted(Path(x["path"]).name for x in listing if x["type"] == "file")
        with tempfile.TemporaryDirectory() as folder:
            results = Path(folder) / "results"
            results.mkdir()
            (Path(folder) / "README.md").write_bytes(get(page + "README.md"))
            for name in names:
                if not re.fullmatch(r"[\w-]+\.(csv|json|py)", name):
                    return ["results/ holds a file that does not belong there: %r" % name]
                (results / name).write_bytes(get(page + "results/" + name))
            script = results / "rebuild_tables.py"
            if not script.exists():
                return ["results/ holds no rebuild_tables.py"]
            if script.read_bytes() != (HERE / "rebuild_tables.py").read_bytes():
                return ["the page's rebuild_tables.py is not the copy in this repository; it was not run"]
            problems = []
            for extra in ([], ["--self-test"]):
                r = subprocess.run([sys.executable, "-I", "-B", str(script)] + extra, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
                if r.returncode != 0:
                    problems.append(" ".join(["rebuild_tables.py"] + extra) + " failed:\n" + r.stdout.decode("utf-8", "replace")[-1500:])
            return problems
    except urllib.error.HTTPError as e:
        return ["%s answered %d%s" % (e.url, e.code, " (the page has no results/ folder yet)" if "/tree/" in str(e.url) and e.code == 404 else "")]
    except (OSError, ValueError, KeyError, TypeError) as e:
        return ["could not be checked: %s: %s" % (type(e).__name__, e)]


def main(argv, hub=HUB):
    failed = 0
    for card in argv or CARDS:
        problems = check(card, hub)
        failed += bool(problems)
        print("%-4s %s" % ("FAIL" if problems else "OK", card))
        for p in problems:
            print("     " + p.replace("\n", "\n     "))
    print("%d of %d pages passed" % (len(argv or CARDS) - failed, len(argv or CARDS)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
