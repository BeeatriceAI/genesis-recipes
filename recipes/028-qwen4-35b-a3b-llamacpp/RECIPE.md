# Recipe: serve Qwen4-35B-A3B (Q8_0 GGUF) with llama.cpp on one workstation GPU

> Label in this repo: REPORTED. The receipt hashes are of private originals; reduced per-request copies are linked from https://rafikiaos.com/lab/qwen4/ . Web copy: https://rafikiaos.com/lab/qwen4/recipe/

Status: one lab, one day. Figures here without a hash come from build and run notes, not from published receipts. Steps are reconstructed from our build notes and run configs; they were not replayed on a clean machine. Exact settings are in CONFIG.md, numbers in RESULTS.md.

## 0. What you need
A workstation GPU large enough for the weights and KV cache, ample host RAM, an NVMe SSD with room for about 52 GB of model files, CUDA toolkit, cmake, ninja, ffmpeg and ffprobe on PATH (video input). We built with gcc 13.3.0, nvcc 12.8, cmake 4.5.1, ninja 1.13.2, ffmpeg 6.1.1.

## 1. Build
```bash
git clone https://github.com/ggml-org/llama.cpp && cd llama.cpp
git checkout 1579b02545274244eb159d204218d8dfab37baf0
cmake -S . -B build -G Ninja -DGGML_CUDA=ON -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_CUDA_ARCHITECTURES=<your card's architecture> \
  -DLLAMA_BUILD_TESTS=OFF -DLLAMA_BUILD_EXAMPLES=OFF -DLLAMA_CURL=OFF -DLLAMA_OPENSSL=OFF
cmake --build build -j4 --target llama-server llama-cli llama-bench
```
Our build had video support on (`MTMD_VIDEO=ON` in the CMake cache). Watch CPU temperature; our build was paused repeatedly by a thermal guard.

## 2. Download and verify
Fetch from `ggml-org/Qwen4-35B-A3B-GGUF` at revision `f9625e28250debafa952b44b4332645b9257e7c1`: the three `Q8_0` shards, the `mtp-...Q8_0` file and the `mmproj-...Q8_0` file. Check the licence on the model card. Then `sha256sum` and compare with the table in CONFIG.md.

## 3. Keep the model on SSD
llama.cpp memory-maps the weights; with `--lazy-mode auto` the large n-gram table is paged in on demand, so untouched pages are read from storage during early requests. We began with the files on a hard disk and published waits that came from that choice.

| Case (uncached, effort off, one sample each) | prompt tokens | TTFT |
|---|---|---|
| HDD, fresh server, initial request | 101,747 | 990 s |
| SSD (NVMe), page cache evicted, fresh server | 225,044 | 43 s |
| HDD, warm server after hours of use | 249,173 | 94 s |

Caveats, to be read with the table:
- The prompts are not byte-identical and the tiers differ (100k vs 225k). A matched HDD/SSD benchmark was not run, so we give no speed-up ratio.
- A warm page cache can hide the disk. How much of the earlier suite latency came from storage is not isolated; thinking itself also takes time (about two thirds of completion tokens at low/high were reasoning, estimated).
- `--lazy-mode off` was not tested.
- After copying files to the SSD, verify the hashes again.

## 4. Serve
Create an API key file with mode 0600 and run the command in CONFIG.md on loopback. Expect 4 slots in the log. Put your authenticating router in front; do not expose the engine port, and never start it without `--api-key-file`.

## 5. Requests
- Thinking off needs both `reasoning_effort: "off"` and `enable_thinking: false`. Our multimodal run at "off" without the second one failed 20 of 20 with HTTP 500.
- Give thinking efforts a generous max_tokens and treat `finish_reason: length` as its own status.
- `response_format` json_schema and video parts worked in one smoke check each straight against the engine. Schema together with tools is rejected in the source we read. Update, later on 2026-12-04: the router now passes json_schema requests through to Qwen4 (our operators' report; no published receipt yet). Video parts are still refused by the router.
- Context shift and cache reuse are off when the vision projector is loaded (read in source).

## 6. Check before you switch
1. Baseline your current model on your own frozen tasks, twice. Ours scored 0.939 and 0.891.
2. Write the pass rule before the runs.
3. Check chat, a tool call, 4 parallel requests, cancellation, and your other models.
4. Soak. Ours: 60 minutes, one request in flight, 650 requests, PASS, 56 truncated at the cap.
5. Keep a rollback that you have written down. Ours was not exercised.

## 7. Limits we know about
Long-context needle runs were inconsistent, so we do not claim dependable retrieval at 1M. 4 slots queue where a batching engine would not. A thermal stop leaves the model down until someone looks. The effort-high setting did not meet our latency rule. See the failure table in RESULTS.md.
