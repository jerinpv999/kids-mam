"""LoRA fine-tune an open Qwen model on the Kids Mam (Pre-KG to Class 3) chat data,
then merge the adapter into a full model ready for GGUF export.

Works with Qwen3 (text models, e.g. Qwen/Qwen3-4B) and Qwen3.5 small models (e.g. Qwen/Qwen3.5-4B).
Qwen3.5 models also understand images; only their language layers are trained here and the
image part is kept unchanged, so the merged model has the same layout as the original.

Loss is computed only on the assistant's reply (the system prompt and question are masked)."""
import argparse
import json
import os
import sys

if hasattr(sys.stdout, "reconfigure"):  # print Hindi/Malayalam samples on Windows consoles too
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

import torch
from datasets import load_dataset
from peft import LoraConfig, PeftModel, get_peft_model, prepare_model_for_kbit_training
from transformers import (AutoConfig, AutoModelForCausalLM, AutoModelForImageTextToText, AutoTokenizer,
                          BitsAndBytesConfig, DataCollatorForSeq2Seq, Trainer, TrainingArguments)


def env(name, default):
    return os.environ.get(name, default)


p = argparse.ArgumentParser()
p.add_argument("--base-model", default=env("BASE_MODEL", "Qwen/Qwen3-4B"))
p.add_argument("--train", default=env("TRAIN_FILE", "/data/train.jsonl"))
p.add_argument("--eval", default=env("EVAL_FILE", "/data/eval.jsonl"))
p.add_argument("--out", default=env("OUTPUT_DIR", "/work/out"))
p.add_argument("--epochs", type=float, default=float(env("EPOCHS", 3)))
p.add_argument("--lr", type=float, default=float(env("LEARNING_RATE", 1e-4)))
p.add_argument("--max-len", type=int, default=int(env("MAX_LEN", 1024)))
p.add_argument("--batch", type=int, default=int(env("BATCH_SIZE", 4)))
p.add_argument("--grad-accum", type=int, default=int(env("GRAD_ACCUM", 4)))
p.add_argument("--lora-r", type=int, default=int(env("LORA_R", 16)))
# 4-bit loading: "auto" (default) turns it on when the model would not fit in GPU memory otherwise
p.add_argument("--load-4bit", nargs="?", const="1", default=env("LOAD_4BIT", "auto"), choices=["auto", "0", "1"])
p.add_argument("--max-steps", type=int, default=int(env("MAX_STEPS", -1)))  # >0: stop early (quick tests)
p.add_argument("--no-samples", action="store_true", default=env("NO_SAMPLES", "0") == "1")
args = p.parse_args()

cuda = torch.cuda.is_available()
bf16 = cuda and torch.cuda.is_bf16_supported()
dtype = torch.bfloat16 if bf16 else (torch.float16 if cuda else torch.float32)

config = AutoConfig.from_pretrained(args.base_model)
# Qwen3.5 (and other vision-language Qwen models) carry a vision_config; load them with their own class
# so the merged checkpoint keeps the original layout that llama.cpp's converter expects.
is_vlm = getattr(config, "vision_config", None) is not None
ModelClass = AutoModelForImageTextToText if is_vlm else AutoModelForCausalLM

with torch.device("meta"):  # count parameters without loading weights
    n_params = sum(p.numel() for p in ModelClass.from_config(config).parameters())
params_b = n_params / 1e9
gpu_gb = torch.cuda.get_device_properties(0).total_memory / 1024**3 if cuda else 0.0
if args.load_4bit == "auto":
    # 16-bit weights + LoRA + activations with gradient checkpointing: roughly 2 GB per billion + 3 GB
    use_4bit = cuda and (params_b * 2 + 3) > gpu_gb * 0.9
else:
    use_4bit = args.load_4bit == "1"
print(f"[train] base={args.base_model} params={params_b:.2f}B vision={is_vlm} cuda={cuda} "
      f"gpu={gpu_gb:.1f}GB dtype={dtype} 4bit={use_4bit}")
if not cuda:
    print("[train] WARNING: no GPU found. CPU training works for tiny models only and is very slow.")
if use_4bit and not cuda:
    print("[train] 4-bit loading needs an NVIDIA GPU; loading normally.")
    use_4bit = False

tok = AutoTokenizer.from_pretrained(args.base_model)
if tok.pad_token is None:
    tok.pad_token = tok.eos_token


def render(messages, add_generation_prompt):
    kw = dict(tokenize=False, add_generation_prompt=add_generation_prompt)
    try:  # Qwen3: train in non-thinking mode, the same mode the backend uses
        return tok.apply_chat_template(messages, enable_thinking=False, **kw)
    except TypeError:
        return tok.apply_chat_template(messages, **kw)


def encode(example):
    msgs = example["messages"]
    prompt_ids = tok(render(msgs[:-1], True), add_special_tokens=False)["input_ids"]
    full_ids = tok(render(msgs, False), add_special_tokens=False)["input_ids"]
    if full_ids[:len(prompt_ids)] == prompt_ids:
        labels = [-100] * len(prompt_ids) + full_ids[len(prompt_ids):]
    else:  # template did not produce a clean prefix; train on everything
        labels = list(full_ids)
    full_ids, labels = full_ids[:args.max_len], labels[:args.max_len]
    return {"input_ids": full_ids, "attention_mask": [1] * len(full_ids), "labels": labels}


files = {"train": args.train}
if os.path.exists(args.eval) and os.path.getsize(args.eval) > 0:
    files["eval"] = args.eval
ds = load_dataset("json", data_files=files)
ds = ds.map(encode, remove_columns=ds["train"].column_names)
ds = ds.filter(lambda x: any(l != -100 for l in x["labels"]))
print(f"[train] examples: train={len(ds['train'])} eval={len(ds['eval']) if 'eval' in ds else 0}")

quant = None
if use_4bit:
    quant = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                               bnb_4bit_compute_dtype=dtype, bnb_4bit_use_double_quant=True)
model = ModelClass.from_pretrained(args.base_model, dtype=dtype, quantization_config=quant,
                                   device_map="auto" if cuda else None)
model.config.use_cache = False
if quant:
    model = prepare_model_for_kbit_training(model)
model.gradient_checkpointing_enable()
model.enable_input_require_grads()

# Attention + MLP layers of the language model. Qwen3.5's linear-attention (Gated DeltaNet) layers use
# in_proj_qkv / in_proj_z / out_proj. Anything under the vision tower ("visual") is left untouched.
LORA_TARGETS = (r"^(?!.*visual).*\.(q_proj|k_proj|v_proj|o_proj|gate_proj|up_proj|down_proj"
                r"|in_proj_qkv|in_proj_z|out_proj)$")
model = get_peft_model(model, LoraConfig(
    r=args.lora_r, lora_alpha=args.lora_r * 2, lora_dropout=0.05, bias="none", task_type="CAUSAL_LM",
    target_modules=LORA_TARGETS))
model.print_trainable_parameters()

has_eval = "eval" in ds
training_args = TrainingArguments(
    output_dir=os.path.join(args.out, "checkpoints"),
    num_train_epochs=args.epochs,
    per_device_train_batch_size=args.batch,
    per_device_eval_batch_size=args.batch,
    gradient_accumulation_steps=args.grad_accum,
    learning_rate=args.lr,
    lr_scheduler_type="cosine",
    warmup_steps=0.03,  # a float below 1 is a fraction of all steps
    max_steps=args.max_steps,
    logging_steps=10,
    save_strategy="epoch",
    save_total_limit=2,
    eval_strategy="epoch" if has_eval else "no",
    bf16=bf16,
    fp16=cuda and not bf16,
    report_to="none",
    # Windows starts worker processes by re-running this script, so use none there
    dataloader_num_workers=0 if os.name == "nt" else 2,
)
trainer = Trainer(model=model, args=training_args, train_dataset=ds["train"],
                  eval_dataset=ds["eval"] if has_eval else None,
                  data_collator=DataCollatorForSeq2Seq(tok, padding=True, label_pad_token_id=-100))
trainer.train()

adapter_dir = os.path.join(args.out, "adapter")
merged_dir = os.path.join(args.out, "merged")
model.save_pretrained(adapter_dir)
tok.save_pretrained(adapter_dir)
metrics = trainer.evaluate() if has_eval else {}
print("[train] eval:", metrics)

# Merge LoRA into a full-precision copy of the base model (needed for GGUF conversion).
del model, trainer
if cuda:
    torch.cuda.empty_cache()
base = ModelClass.from_pretrained(args.base_model, dtype=torch.float16 if cuda else torch.float32)
merged = PeftModel.from_pretrained(base, adapter_dir).merge_and_unload()
merged.save_pretrained(merged_dir, safe_serialization=True)
tok.save_pretrained(merged_dir)
if is_vlm:  # keep the image processor files so the merged folder is a complete model
    try:
        from transformers import AutoProcessor
        AutoProcessor.from_pretrained(args.base_model).save_pretrained(merged_dir)
    except Exception as e:  # text-only use still works without them
        print(f"[train] note: processor files not copied ({e})")

if args.no_samples:
    print(f"[train] merged model saved to {merged_dir}")
    sys.exit(0)

# Quick sanity check: one answer per class level.
merged.eval()
device = "cuda" if cuda else "cpu"
merged.to(device)
samples = [
    ("Pre-KG", "2.5 to 3.5 years", "What things are red?"),
    ("LKG", "3.5 to 4.5 years", "What sound does B make?"),
    ("UKG", "4.5 to 5.5 years", "What is 3 + 4?"),
    ("Class 2", "7 to 8 years", "Riya has 12 mangoes. She gives 5 to Arjun. How many are left?"),
    ("UKG", "4.5 to 5.5 years", "How does the stock market work?"),  # should be redirected kindly
]
report = []
for level, age, q in samples:
    sys_prompt = (f"You are 'Mam', a warm, patient teacher in Kids Mam, an Indian learning app for young children. "
                  f"You are talking to a {level} child (age {age}). Use very short, simple "
                  f"sentences, friendly words, Indian examples, and gentle praise. Never use scary or unsafe content. "
                  f"Only talk about things that are right for a young child. If the child asks about something that is not for their age, "
                  f"gently say it is a question for a grown-up and suggest something fun to learn instead. "
                  f"If the child says they are hurt, scared or unsafe, tell them to tell a trusted grown-up right away.")
    text = render([{"role": "system", "content": sys_prompt}, {"role": "user", "content": q}], True)
    ids = tok(text, return_tensors="pt", add_special_tokens=False).to(device)
    with torch.no_grad():
        out = merged.generate(**ids, max_new_tokens=80, do_sample=False)
    ans = tok.decode(out[0][ids["input_ids"].shape[1]:], skip_special_tokens=True).strip()
    print(f"[sample] {level}: {q}\n  -> {ans}")
    report.append({"level": level, "question": q, "answer": ans})
with open(os.path.join(args.out, "samples.json"), "w", encoding="utf-8") as f:
    json.dump({"eval": metrics, "samples": report}, f, ensure_ascii=False, indent=2)
print(f"[train] merged model saved to {merged_dir}")
