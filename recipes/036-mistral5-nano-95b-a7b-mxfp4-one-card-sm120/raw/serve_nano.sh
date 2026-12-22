#!/usr/bin/env bash
# Serve the 95B-A7B model with the patched engine fork. Loopback only.
# Paths are placeholders: set WEIGHTS_DIR and VENV yourself (our real paths are not published).
PORT=${1:-8100}; MAXLEN=${2:-262144}; UTIL=${3:-0.90}; shift 3 || true
export CUDA_HOME=${CUDA_HOME:-/usr/local/cuda}; export PATH=$CUDA_HOME/bin:$VENV/bin:$PATH
export VLLM_ENABLE_CUDA_COMPATIBILITY=${VLLM_ENABLE_CUDA_COMPATIBILITY:-0}
exec "$VENV/bin/vllm" serve "$WEIGHTS_DIR" --served-model-name nano --host 127.0.0.1 --port "$PORT" \
  --tokenizer-mode mistral --config-format mistral --load-format mistral \
  --speculative-config '{"method": "mtp", "num_speculative_tokens": 3}' \
  --reasoning-parser mistral --tool-call-parser mistral --enable-auto-tool-choice \
  --max-model-len "$MAXLEN" --gpu-memory-utilization "$UTIL" "$@" \
  --mm-encoder-attn-backend TORCH_SDPA
