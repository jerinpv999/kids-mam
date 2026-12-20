#!/bin/sh
# 1) LoRA fine-tune  2) merge  3) convert to GGUF  4) quantize into /models for the llm service
set -e
OUT="${OUTPUT_DIR:-/work/out}"
QUANT="${QUANT:-Q4_K_M}"
GGUF_NAME="${GGUF_NAME:-kidsmam-q4_k_m.gguf}"

if [ ! -s "${TRAIN_FILE:-/data/train.jsonl}" ]; then
  echo "[run] training data missing. Run 'make data' on the host first."; exit 1
fi

python /app/train.py "$@"

echo "[run] converting to GGUF (f16)…"
python /app/convert.py --llama-dir /opt/llama.cpp --merged "$OUT/merged" --outfile "$OUT/kidsmam-f16.gguf"

echo "[run] quantizing to $QUANT…"
/opt/llama.cpp/build/bin/llama-quantize "$OUT/kidsmam-f16.gguf" "/models/$GGUF_NAME" "$QUANT"

[ "${KEEP_F16:-0}" = "1" ] || rm -f "$OUT/kidsmam-f16.gguf"
echo "[run] done: /models/$GGUF_NAME"
echo "[run] restart the model server to load it: rerun scripts/run-llm.sh, or sudo systemctl restart kidsmam-llm"
echo "[run] (using the Docker llm instead? docker compose --profile docker-llm restart llm)"
