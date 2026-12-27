#!/usr/bin/env python3
"""Work out the timing table of an image recipe from raw/ and compare it with RECIPE.md. Stdlib only.

    python timings.py            the last line is CHECK OK or CHECK FAILED

The same file lies in recipes 001 to 005 and 016, so that each folder can be checked alone; tests/test_image_timings.py
requires the six copies to be equal. The recipe number comes from the folder name.

Checked: every row of the result table (jobs, medians, lowest and highest, resident workers), the steps and the precision,
and, where the folder holds the verdicts on images without people, the counts of clean ones.
Not checked: the notes on quality, the settings, and `receipts.public.json` of recipe 016 (a transcription)."""
import collections, csv, os, statistics, sys
HERE = os.path.dirname(os.path.abspath(__file__))
NUMBER = os.path.basename(HERE)[:3]
MODELS = {"001": ("qwen-image-2512", 50), "002": ("qwen-image-edit-2511", 40), "003": ("flux2-klein-4b", 4), "004": ("z-image", 50), "005": ("moss-image-sft", 50)}
NAMES = {"FLUX.2-klein-4B": "flux2-klein-4b", "Z-Image": "z-image", "MOSS-Image-SFT": "moss-image-sft", "Qwen-Image-2512": "qwen-image-2512", "Qwen-Image-Edit-2511": "qwen-image-edit-2511"}


def read(*parts):
    with open(os.path.join(HERE, "raw", *parts), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def spread(rows, column):
    v = [float(r[column]) for r in rows]
    return "%.1f s" % statistics.median(v), "(%.1f-%.1f)" % (min(v), max(v))


def one_model(jobs):
    """The table of recipes 001 to 005. Recipes 001 and 002 have no column for resident workers: they had none."""
    model, steps = MODELS[NUMBER]
    mine = [r for r in jobs if r["model"] == model]
    sizes = collections.defaultdict(list)
    for r in mine:
        sizes[r["size"]].append(r)
    resident = lambda rows: sum(r["resident_worker"] == "True" for r in rows)
    lines = ["| Steps | %d | MEASURED" % steps, "(%d succeeded jobs for this model, " % len(mine)]
    for size, rows in sorted(sizes.items()):
        line = "| %s | %d | %s | %s |" % (size, len(rows), " ".join(spread(rows, "generation_seconds")), " ".join(spread(rows, "total_seconds")))
        lines.append(line + ("" if NUMBER in ("001", "002") else " %d of %d |" % (resident(rows), len(rows))))
    wrong = ["a job with other steps or another precision"] if {(r["steps"], r["dtype"]) for r in mine} != {(str(steps), "bfloat16")} else []
    if NUMBER in ("001", "002") and resident(mine):
        wrong.append("the page says that no job ran on a resident worker")
    return lines, wrong


def all_models(jobs):
    """The two tables of recipe 016."""
    five = [r for r in jobs if r["model"] in NAMES.values()]
    lines = ["MEASURED FROM %d SUCCEEDED JOBS" % len(five)]
    for name, model in NAMES.items():
        for size in ("1024x1024", "1024x1536", "1536x1024"):
            rows = [r for r in five if r["model"] == model and r["size"] == size]
            if not rows or (size == "1536x1024" and model != "qwen-image-edit-2511"):
                continue                     # the page leaves out the third size of two models
            cold = [r for r in rows if r["resident_worker"] != "True"]
            held = len(rows) - len(cold)
            (middle, ends), total = spread(rows, "generation_seconds"), spread(rows, "total_seconds")[0]
            lines.append("| %s | %s | %d%s | %s %s | %s | %s |" % (name, size, len(rows), "" if not held else " (all resident)" if not cold else " (%d resident)" % held,
                                                                 middle, ends, spread(cold, "load_seconds")[0] if cold else "none", total))
            if size == "1024x1024":
                lines.append("| %s, %s, %s steps%s | generation %s; %s total " % (
                    name, size, rows[0]["steps"], ", reference image required" if "Edit" in name else "", middle, total))
    return lines, []


def clean_images():
    """The counts of clean images without people, where the page gives them."""
    if not os.path.exists(os.path.join(HERE, "raw", "faceless")):
        return []
    rows = read("faceless", "FACELESS-CLEAN-SET.csv")
    n = collections.Counter((r["model"], r["verdict"].startswith("CLEAN")) for r in rows)
    clean = lambda m: "%d of %d" % (n[m, True], n[m, True] + n[m, False])
    if NUMBER == "001":
        return ["**Faceless images (no people): clean in %s.**" % clean("qwen-image-2512"),
                "%d of %d faceless images were clean: FLUX.2 klein %s and Z-Image %s" % (sum(v for (_, ok), v in n.items() if ok), len(rows), clean("flux2-klein-4b"), clean("z-image"))]
    return ["Faceless images (no people): **%s** clean" % clean(MODELS[NUMBER][0])]


jobs = read("image-job-timings-20261106.csv")
lines, problems = all_models(jobs) if NUMBER == "016" else one_model(jobs)
lines += clean_images()
with open(os.path.join(HERE, "RECIPE.md"), encoding="utf-8") as f:
    page = f.read()
problems += ["not in RECIPE.md: " + x for x in lines if x not in page]
print("\n".join(lines))
for p in problems:
    print("PROBLEM:", p, file=sys.stderr)
print("CHECK FAILED" if problems else "CHECK OK", file=sys.stderr)
sys.exit(1 if problems else 0)
