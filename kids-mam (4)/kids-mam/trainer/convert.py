"""Convert the merged model folder to a GGUF file with llama.cpp's converter, adding the right options
for the model family (Qwen3.5 needs --no-mtp because its extra speed-up layer is not kept by training).

usage: python convert.py --llama-dir <llama.cpp folder> --merged <merged model folder> --outfile <file.gguf>
"""
import argparse
import json
import os
import subprocess
import sys

p = argparse.ArgumentParser()
p.add_argument("--llama-dir", required=True)
p.add_argument("--merged", required=True)
p.add_argument("--outfile", required=True)
p.add_argument("--outtype", default="f16")
a = p.parse_args()

with open(os.path.join(a.merged, "config.json"), encoding="utf-8") as f:
    cfg = json.load(f)
model_type = cfg.get("model_type", "")
text_cfg = cfg.get("text_config") or {}

cmd = [sys.executable, os.path.join(a.llama_dir, "convert_hf_to_gguf.py"), a.merged,
       "--outtype", a.outtype, "--outfile", a.outfile]
if model_type.startswith("qwen3_5") or text_cfg.get("mtp_num_hidden_layers"):
    # Transformers drops the multi-token-prediction (MTP) weights when it loads the model, so the merged
    # folder has none; tell the converter not to look for them.
    cmd.append("--no-mtp")
print("[convert]", " ".join(cmd), flush=True)
sys.exit(subprocess.call(cmd))
