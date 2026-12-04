# Qwen4-35B-A3B in production: the setup as run (2026-12-04)

> Label in this repo: REPORTED. The receipt hashes are of private originals; reduced per-request copies are linked from https://rafikiaos.com/lab/qwen4/ . Web copy: https://rafikiaos.com/lab/qwen4/config/

A mostly local lab. One workstation GPU serves the main chat model. Service, alias, header, file, variable names and the port below are generic stand-ins for ours; other values are as run. Figures here without a hash come from build and run notes, not from published receipts. `$MODELS`, `$BIN`, `$STATE` are paths you choose. We bind the engine to the loopback address. The supervisor script named in the unit is not included here. `$GPU_UUID` is your card's UUID (select by UUID, never by index).

This setup had been in production for hours, not weeks, when it was written down.

## Software and weights
| Item | Value |
|---|---|
| Engine | llama.cpp, commit `1579b02545274244eb159d204218d8dfab37baf0` (tags v1.1.1 / b12977) |
| Weights repository | `ggml-org/Qwen4-35B-A3B-GGUF` |
| Revision | `f9625e28250debafa952b44b4332645b9257e7c1` |
| Quantisation | Q8_0; per the publisher the large n-gram embedding table is IQ4_NL (4-bit class) |

| File | sha256 (our local hash; matches the LFS object id in the repository listing) |
|---|---|
| Qwen4-35B-A3B-Q8_0-00001-of-00003.gguf | `b03df4acf9c15005f646f0fe5800e08f6612d8e91542037c5efec740752afe97` |
| Qwen4-35B-A3B-Q8_0-00002-of-00003.gguf | `3c4409015f3c39342f41797094ba5d0789c4001c8cf5ad0162292f9737146ff7` |
| Qwen4-35B-A3B-Q8_0-00003-of-00003.gguf | `1711040e2f336c3772a028c25efd184327278ee07461ae4f2e913da883f15a8d` |
| mtp-Qwen4-35B-A3B-Q8_0.gguf | `665a2bdff3350c3fece326cb27c93d181ef1a24eeaf7490cc07b9127714ab0e4` |
| mmproj-Qwen4-35B-A3B-Q8_0.gguf | `a9a7a9f782a7865bf7df063814d0c7914d4c726979c397f9bcad7bd8a79cc491` |

Model files sit on an NVMe SSD.

## Server command
```bash
CUDA_DEVICE_ORDER=PCI_BUS_ID CUDA_VISIBLE_DEVICES=$GPU_UUID nice -n 19 taskset -c 0-7 \
$BIN/llama-server \
  -m $MODELS/Qwen4-35B-A3B-Q8_0-00001-of-00003.gguf \
  --host localhost --port "$PORT" \
  --n-gpu-layers all --flash-attn on --jinja --reasoning-format deepseek \
  --lazy-mode auto --threads 8 --parallel 4 --kv-unified -c 1048576 \
  -ctk q8_0 -ctv q8_0 --alias local-chat --metrics --api-key-file $STATE/api-key \
  --spec-type draft-mtp --spec-draft-model $MODELS/mtp-Qwen4-35B-A3B-Q8_0.gguf --spec-draft-n-max 3 \
  --mmproj $MODELS/mmproj-Qwen4-35B-A3B-Q8_0.gguf
```
The server log reports 4 slots, a unified KV pool and 1,048,576 tokens per slot. The 4 slots share that pool; it is not 4 x 1M at once. mmap is at its default.

## Supervisor settings (environment file)
```ini
SERVE_GPU_UUID=<your GPU UUID>
SERVE_PORT=<port>
SERVE_ALIAS=local-chat
SERVE_CTX=1048576
SERVE_PARALLEL=4
SERVE_LAZY_MODE=auto
SERVE_MTP=1
SERVE_VISION=1
SERVE_LEASE=0
SERVE_YIELD=0
SERVE_RESERVED_WINDOW=
SERVE_MIN_FREE_MIB=<free device memory your build needs>
SERVE_MODEL_DIR=<$MODELS>
```
Supervisor behaviour: a small script of ours starts the server when GPU <= 70 C, CPU <= 78 C and free device memory >= the minimum; it stops the server if GPU or CPU reads >= 85 C twice in a row, or telemetry is missing 3 times. A thermal or telemetry stop is not restarted. These are our own operating lines, not manufacturer limits.

## Service unit
```ini
[Unit]
After=network-online.target
StartLimitIntervalSec=900
StartLimitBurst=3

[Service]
Type=simple
EnvironmentFile=%h/.config/<app>/model.env
ExecStart=/usr/bin/python3 -B <repo>/ops/serve_supervisor.py
Restart=on-failure
RestartSec=30
RestartPreventExitStatus=2 3
TimeoutStopSec=90
KillMode=mixed
UMask=0077
NoNewPrivileges=true

[Install]
WantedBy=default.target
```
In our placement the unit is not enabled at boot: after a reboot the previous model returns and the router switches this route off when it sees a non-llama.cpp server on the port. That reboot path has not been exercised.

Update, later on 2026-12-04: the router now passes json_schema requests through to Qwen4 (our operators' report; no published receipt yet). Video parts are still refused by the router. The routes file and the routing list below show the router before that change.

## Reasoning effort menu and sampling
Our router offers `off`, `low`, `high` (default `off`). The model also has `xhigh`; we do not offer it.

| Effort | chat_template_kwargs | Values the router adds when the client sends none |
|---|---|---|
| off | `reasoning_effort: "off", enable_thinking: false` (both, else the template raises an error) | temperature 0.7, top_p 0.8, presence_penalty 1.5 |
| low | `reasoning_effort: "low"` | temperature 1.0, top_p 0.95, top_k 20 |
| high | `reasoning_effort: "high"` | temperature 1.0, top_p 0.95, top_k 20 |

The benchmark runs differ from the router: they also sent top_k 20 and min_p 0 at `off`, min_p 0 and presence_penalty 0 at low/high, repetition_penalty 1.0, and `preserve_thinking: true` for thinking runs. Client-sent sampling values override the router's.

Effort choice, earliest match wins: a request header or body field naming the effort; a task-class field (chat, caption, utility -> off; json, seo, long_context -> low; planning, code -> high); OpenAI `reasoning_effort` (none/minimal -> off, medium -> low); `chat_template_kwargs.reasoning_effort` or `enable_thinking`; the default.

## Router routing, fallback and limits (`router-routes.json`)
```json
{"schema": "<yours>.router-routes.v1",
 "routes": {"local-chat": {"target": "primary", "slots": 4, "queue": 12, "default_effort": "off",
   "vision": true, "tools": true, "response_format": false,
   "max_request_tokens": 262144, "connect_down_s": 5.0}}}
```
- 4 requests active; when full, a fallback replica of the previous model takes the request if one is healthy. With no replica, up to 12 more queue in the engine, then HTTP 429.
- Size cap: an estimate (about 3 bytes per token of text and tool definitions, plus requested output) above 262,144 is not sent to Qwen4. So the router does not offer the engine's 1M window.
- Output: the router adds max_tokens 2048 when the client sends no limit; for low/high it raises that to 8192 (reasoning counts against it).
- Sent to the fallback instead: the Responses API; any response_format other than text; tool_choice other than auto/none; guided/structured-output fields, logprobs, logit_bias, min_tokens and similar; a client pin to the old model; Qwen4 down, busy, refusing the connection, or answering 400/404/429/503. HTTP 500 and failures after sending are not replayed.
- With no healthy fallback replica those requests get HTTP 503. There is no cloud fallback. In our lab the replica shares the media card and is often absent, so treat this as a single point of failure.
- Images must be inline `data:image` URIs. Video parts are rejected by the router; video was tried straight against the engine on loopback.

## Second model on the same card
A 9B distilled chat model (vLLM) shares the card: memory fraction 0.25, context 262,144, fp8 KV cache, up to 32 sequences. A unit drop-in sets an alternate GPU variable:
```ini
[Service]
Environment=ALT_GPU_WHILE_MODEL_SERVER_RUNS=<UUID of the Qwen4 card>
```
and the launcher uses it while the Qwen4 unit is active:
```python
alt = os.environ.get('ALT_GPU_WHILE_MODEL_SERVER_RUNS')
if alt and subprocess.run(['systemctl', '--user', 'is-active', '--quiet', 'model-server.service']).returncode == 0:
    gpu = alt
```
Otherwise it uses its registry GPU. The check runs at launch: if you stop Qwen4 to bring back a larger model, restart this one too or it stays on the card.

Tried with a temporary second copy: it ran, at 80 C, with 3 prompts of about 145k tokens plus 1 image on Qwen4 and 6 of about 68k on the small model. A short burst, not a sustained test. Headroom is thin. Embedding and rerank models run on the CPU.
