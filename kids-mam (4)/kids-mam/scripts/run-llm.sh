#!/usr/bin/env bash
# Run llama.cpp's llama-server directly on this machine (outside Docker) for Kids Mam.
#
#   scripts/run-llm.sh            # foreground (Ctrl+C to stop)
#   scripts/run-llm.sh --check    # only print the command it would run
#
# It uses models/kidsmam-q4_k_m.gguf (your trained model) if present, otherwise downloads the base Qwen3 GGUF.
# Settings come from .env (LLM_PORT, LLM_HOST, LLM_THREADS, GPU_LAYERS, CTX_SIZE, PARALLEL, GGUF_NAME, BASE_GGUF_HF,
# MODEL_ALIAS, LLAMA_SERVER, LLM_EXTRA_ARGS); environment variables win over .env.
set -euo pipefail
cd "$(dirname "$0")/.."

# read KEY from .env without executing it (passwords may contain $, # or @)
envget() {
  local key=$1 def=$2 val=""
  if [ -n "${!key:-}" ]; then echo "${!key}"; return; fi
  if [ -f .env ]; then val=$(grep -E "^${key}=" .env | tail -n1 | cut -d= -f2- | sed -e "s/^['\"]//" -e "s/['\"]$//"); fi
  echo "${val:-$def}"
}

PORT=$(envget LLM_PORT 8081)
HOST=$(envget LLM_HOST 0.0.0.0)
ALIAS=$(envget MODEL_ALIAS kidsmam)
GGUF=$(envget GGUF_NAME kidsmam-q4_k_m.gguf)
BASE=$(envget BASE_GGUF_HF "Qwen/Qwen3-4B-GGUF:Q4_K_M")
CTX=$(envget CTX_SIZE 4096)
PARALLEL=$(envget PARALLEL 2)
NGL=$(envget GPU_LAYERS 0)
EXTRA=$(envget LLM_EXTRA_ARGS "")
THREADS=$(envget LLM_THREADS "")

# one thread per physical core is usually fastest for llama.cpp on CPU
if [ -z "$THREADS" ]; then
  if command -v lscpu >/dev/null 2>&1; then
    THREADS=$(lscpu -p=Core,Socket 2>/dev/null | grep -v '^#' | sort -u | wc -l)
  fi
  if [ -z "$THREADS" ] || [ "$THREADS" -lt 1 ]; then
    THREADS=$( (command -v nproc >/dev/null && nproc) || sysctl -n hw.physicalcpu 2>/dev/null || echo 4)
  fi
fi

BIN=$(envget LLAMA_SERVER "")
if [ -z "$BIN" ]; then
  for c in tools/llama.cpp/build/bin/llama-server "$(command -v llama-server 2>/dev/null || true)"; do
    if [ -n "$c" ] && [ -x "$c" ]; then BIN=$c; break; fi
  done
fi
if [ -z "$BIN" ] || [ ! -x "$BIN" ]; then
  echo "llama-server not found. Build it with scripts/build-llama-cpp.sh, or set LLAMA_SERVER=/path/to/llama-server in .env." >&2
  exit 1
fi

export LLAMA_CACHE="${LLAMA_CACHE:-$PWD/models/cache}"
if [ -f "models/$GGUF" ]; then
  MODEL_ARGS=(-m "models/$GGUF")
  echo "[llm] using fine-tuned model: models/$GGUF"
else
  MODEL_ARGS=(-hf "$BASE" --no-mmproj)  # text only: skip the image add-on of Qwen3.5 models
  echo "[llm] models/$GGUF not found; using base model $BASE (downloaded once into $LLAMA_CACHE)"
fi

CMD=("$BIN" "${MODEL_ARGS[@]}" --host "$HOST" --port "$PORT" --alias "$ALIAS" --jinja
     --ctx-size "$CTX" --parallel "$PARALLEL" --threads "$THREADS" --n-gpu-layers "$NGL")
# shellcheck disable=SC2206
[ -n "$EXTRA" ] && CMD+=($EXTRA)

echo "[llm] ${CMD[*]}"
if [ "${1:-}" = "--check" ]; then exit 0; fi
if [ "$HOST" = "0.0.0.0" ]; then
  echo "[llm] listening on all interfaces so Docker can reach it; block port $PORT from outside (see README: firewall)."
fi
exec "${CMD[@]}"
