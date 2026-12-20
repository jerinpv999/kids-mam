#!/usr/bin/env bash
# Build llama.cpp's llama-server for THIS machine's CPU (fastest), or with CUDA for an NVIDIA GPU.
#
#   scripts/build-llama-cpp.sh          # CPU build tuned to this processor (AVX2 / AVX-512 / etc.)
#   scripts/build-llama-cpp.sh cuda     # NVIDIA GPU build (needs the CUDA toolkit)
#   LLAMA_CPP_REF=b6000 scripts/build-llama-cpp.sh   # pin a release tag
#
# Needs: git, cmake (3.14+), and a C++17 compiler (gcc 9+ or clang 10+).
set -euo pipefail
cd "$(dirname "$0")/.."
REF="${LLAMA_CPP_REF:-master}"
DIR=tools/llama.cpp
mkdir -p tools

for t in git cmake; do
  command -v "$t" >/dev/null || { echo "missing: $t (see README: running llama-server directly)" >&2; exit 1; }
done
CXX_BIN="${CXX:-$(command -v g++ || command -v clang++ || true)}"
[ -n "$CXX_BIN" ] || { echo "missing: a C++ compiler (g++ 9+ or clang++ 10+)" >&2; exit 1; }
if "$CXX_BIN" --version | head -1 | grep -q "g++"; then
  major=$("$CXX_BIN" -dumpversion | cut -d. -f1)
  if [ "$major" -lt 9 ]; then
    echo "g++ $major is too old for llama.cpp (need 9+). On CentOS/RHEL 7 use devtoolset (see README)." >&2
    exit 1
  fi
fi

if [ -d "$DIR/.git" ]; then
  git -C "$DIR" fetch --depth 1 origin "$REF" && git -C "$DIR" checkout -q FETCH_HEAD
else
  git clone --depth 1 --branch "$REF" https://github.com/ggml-org/llama.cpp "$DIR"
fi

OPTS=(-DCMAKE_BUILD_TYPE=Release -DGGML_NATIVE=ON -DLLAMA_BUILD_TESTS=OFF -DLLAMA_BUILD_EXAMPLES=OFF)
if [ "${1:-}" = "cuda" ]; then OPTS+=(-DGGML_CUDA=ON); fi
# -hf downloads need libcurl; build without it if the headers are missing (then use a local .gguf file)
if ! { [ -f /usr/include/curl/curl.h ] || [ -f /usr/local/include/curl/curl.h ]; }; then
  OPTS+=(-DLLAMA_CURL=OFF)
  echo "[build] libcurl headers not found: building without model download (-hf). Put the .gguf in models/ yourself."
fi

cmake -S "$DIR" -B "$DIR/build" "${OPTS[@]}"
cmake --build "$DIR/build" --config Release --target llama-server -j "$( (command -v nproc >/dev/null && nproc) || echo 4)"
echo
echo "Built: $DIR/build/bin/llama-server"
echo "Start it with: scripts/run-llm.sh"
