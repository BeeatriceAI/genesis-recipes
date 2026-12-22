#!/usr/bin/env python3
"""Recompute recipe 039's tables from raw/. Stdlib only. Usage: python3 summary.py [--markdown]
Medians of 3 requests per build and prompt size; [lowest-highest] of the same 3."""
import csv, os, statistics, sys
RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw")
NAMES = {"q8_0": "Q8_0 (ggml-org)", "q6_k": "Q6_K", "q5_k_m": "Q5_K_M", "q4_k_m": "Q4_K_M", "iq4_xs": "IQ4_XS"}


def read(name):
    with open(os.path.join(RAW, name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


speed, load = read("speed-rows.csv"), read("load-and-quality.csv")


def cell(build, tier, col, digits):
    v = [float(r[col]) for r in speed if r["build"] == build and r["prompt_tier"] == tier]
    assert len(v) == 3, (build, tier)
    return "%.*f [%.*f-%.*f]" % (digits, statistics.median(v), digits, min(v), digits, max(v))


head = ["Build", "File GB", "GPU GiB", "Writing tok/s, 1k prompt", "Writing tok/s, 28k prompt", "Reading tok/s, 1k prompt", "Reading tok/s, 28k prompt"]
rows = [[NAMES[r["build"]], "%.1f" % (int(r["file_bytes"]) / 1e9),
         "%.1f" % ((int(r["gpu_mem_loaded_mib"]) - int(r["gpu_mem_before_mib"])) / 1024),
         cell(r["build"], "1k", "decode_tok_s", 1), cell(r["build"], "32k", "decode_tok_s", 1),
         cell(r["build"], "1k", "prefill_tok_s", 0), cell(r["build"], "32k", "prefill_tok_s", 0)] for r in load]
if "--markdown" in sys.argv:
    for r in [head, ["---"] * len(head)] + rows:
        print("| " + " | ".join(r) + " |")
else:
    for r in rows:
        print("; ".join("%s: %s" % p for p in zip(head, r)))
