#!/bin/sh
# Starts llama-server with the fine-tuned Montessori model if it exists,
# otherwise with the base Qwen GGUF downloaded from Hugging Face.
set -e

MODEL_FILE="${MODEL_FILE:-/models/kidsmam-q4_k_m.gguf}"
BASE_GGUF_HF="${BASE_GGUF_HF:-Qwen/Qwen3-4B-GGUF:Q4_K_M}"

set -- --host 0.0.0.0 --port 8080 \
  --jinja \
  --alias "${MODEL_ALIAS:-kidsmam}" \
  --ctx-size "${CTX_SIZE:-4096}" \
  --parallel "${PARALLEL:-2}" \
  --n-gpu-layers "${GPU_LAYERS:-0}"

if [ -f "$MODEL_FILE" ]; then
  echo "[llm] using fine-tuned model: $MODEL_FILE"
  set -- -m "$MODEL_FILE" "$@"
else
  echo "[llm] $MODEL_FILE not found; using base model $BASE_GGUF_HF (downloaded once into $LLAMA_CACHE)"
  set -- -hf "$BASE_GGUF_HF" --no-mmproj "$@"
fi

# EXTRA_ARGS lets you pass any other llama-server flag, e.g. "--threads 8"
# shellcheck disable=SC2086
exec /app/llama-server "$@" ${EXTRA_ARGS}
