"""Write trainer/data/DATASET_CARD.md with counts from train.jsonl / eval.jsonl and pack_all.jsonl."""
import json, os
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__))
pack = [json.loads(l) for l in open(os.path.join(HERE, "raw", "pack_all.jsonl"), encoding="utf-8")]
train = sum(1 for _ in open(os.path.join(HERE, "train.jsonl"), encoding="utf-8"))
evalc = sum(1 for _ in open(os.path.join(HERE, "eval.jsonl"), encoding="utf-8"))
src, lvl, subj, task = (Counter(d["meta"][k] for d in pack) for k in ("source", "level", "subject", "task"))
turns = Counter((len(d["messages"]) - 1) // 2 for d in pack)
def table(c, head):
    return f"| {head} | Examples |\n|---|---|\n" + "\n".join(f"| {k} | {v} |" for k, v in c.most_common())
card = f"""# Kids Mam: Mam and Mithu: Qwen training pack

Chat fine-tuning data for an Indian preschool assistant (Pre-KG, LKG, UKG; ages 2.5 to 5.5). All content is original,
covering standard CBSE-school and Kerala preschool topics organised by NCF-FS 2022 domains. Languages: English, Hindi, Malayalam.

- **Train:** `train.jsonl` ({train} conversations) · **Eval:** `eval.jsonl` ({evalc})
- **Shards (≤ 5 MB JSON arrays):** `shards/train_partNN.json`, `shards/eval_partNN.json`
- **Format:** one JSON object per line, `{{"messages": [{{"role": "system"}}, {{"role": "user"}}, {{"role": "assistant"}}, ...]}}`
  (ShareGPT / OpenAI chat format; works with LLaMA-Factory `formatting: sharegpt`, TRL `SFTTrainer`, Unsloth, Axolotl)
- **System prompts:** byte-for-byte the prompts the Go backend sends (checked automatically), so the model behaves the same in training and in use.

## What the model learns
- **Kid mode ("Mam"):** very short, warm answers for the child's class level; Indian and Kerala examples.
- **Voice mode ("Mithu" the macaw):** at most 3 short sentences, no lists or emojis; English, Hindi and Malayalam replies.
- **Teacher/parent mode:** lesson plans, Montessori presentations, quizzes, syllabus, comprehension questions, parenting help.
- **Age limits:** grown-up topics are gently redirected; a child who says they are hurt or unsafe is told to tell a trusted grown-up;
  home-safety rules (matches, plugs, medicine, strangers); hard questions answered simply; teachers' off-topic requests politely declined.

## Counts (before de-duplication)
{table(src, "Source")}

{table(lvl, "Level")}

{table(task, "Task")}

Turns per conversation: {dict(sorted(turns.items()))}

## Rebuild
```
make data      # lessons -> syllabus -> core Q&A -> pack -> check, de-duplicate, split, shard -> this card
```

## Limits
- Generated from templates and hand-written examples: good for tone, format, curriculum and safety; add real
  teacher-written conversations over time for more variety.
- Hindi and Malayalam text should be reviewed by a native speaker before classroom use.
- The backend's guard (`backend/internal/guard`) stays on even after training: training makes the model safer, the guard makes sure.
"""
open(os.path.join(HERE, "DATASET_CARD.md"), "w", encoding="utf-8").write(card)
print("wrote DATASET_CARD.md")
