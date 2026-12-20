# Kids Mam: Mam and Mithu: Qwen training pack

Chat fine-tuning data for an Indian preschool assistant (Pre-KG, LKG, UKG; ages 2.5 to 5.5). All content is original,
covering standard CBSE-school and Kerala preschool topics organised by NCF-FS 2022 domains. Languages: English, Hindi, Malayalam.

- **Train:** `train.jsonl` (5025 conversations) · **Eval:** `eval.jsonl` (264)
- **Shards (≤ 5 MB JSON arrays):** `shards/train_partNN.json`, `shards/eval_partNN.json`
- **Format:** one JSON object per line, `{"messages": [{"role": "system"}, {"role": "user"}, {"role": "assistant"}, ...]}`
  (ShareGPT / OpenAI chat format; works with LLaMA-Factory `formatting: sharegpt`, TRL `SFTTrainer`, Unsloth, Axolotl)
- **System prompts:** byte-for-byte the prompts the Go backend sends (checked automatically), so the model behaves the same in training and in use.

## What the model learns
- **Kid mode ("Mam"):** very short, warm answers for the child's class level; Indian and Kerala examples.
- **Voice mode ("Mithu" the macaw):** at most 3 short sentences, no lists or emojis; English, Hindi and Malayalam replies.
- **Teacher/parent mode:** lesson plans, Montessori presentations, quizzes, syllabus, comprehension questions, parenting help.
- **Age limits:** grown-up topics are gently redirected; a child who says they are hurt or unsafe is told to tell a trusted grown-up;
  home-safety rules (matches, plugs, medicine, strangers); hard questions answered simply; teachers' off-topic requests politely declined.

## Counts (before de-duplication)
| Source | Examples |
|---|---|
| lessons | 2350 |
| core | 1247 |
| class | 1165 |
| safety | 246 |
| stories | 120 |
| voice | 108 |
| syllabus | 61 |

| Level | Examples |
|---|---|
| UKG | 1867 |
| LKG | 1155 |
| Pre-KG | 659 |
| Class 3 | 598 |
| Class 2 | 541 |
| Class 1 | 477 |

| Task | Examples |
|---|---|
| child_card | 1723 |
| child_qa | 996 |
| lesson_plan | 299 |
| class_redirect | 254 |
| child_lesson | 224 |
| class_qa | 224 |
| class_teach | 224 |
| quiz | 190 |
| class_quiz | 181 |
| subject_qa | 144 |
| subject_redirect | 108 |
| teacher_qa | 97 |
| redirect | 78 |
| syllabus | 61 |
| worksheet | 60 |
| simple_answer | 48 |
| voice | 48 |
| multi_turn | 36 |
| teacher_decline | 36 |
| safety_help | 36 |
| story_quiz | 30 |
| safety_rule | 30 |
| story | 30 |
| comprehension | 30 |
| story_moral | 30 |
| voice_hi | 24 |
| voice_ml | 24 |
| creative | 10 |
| activity | 10 |
| feelings | 6 |
| voice_redirect | 6 |

Turns per conversation: {1: 5050, 2: 60, 3: 187}

## Rebuild
```
make data      # lessons -> syllabus -> core Q&A -> pack -> check, de-duplicate, split, shard -> this card
```

## Limits
- Generated from templates and hand-written examples: good for tone, format, curriculum and safety; add real
  teacher-written conversations over time for more variety.
- Hindi and Malayalam text should be reviewed by a native speaker before classroom use.
- The backend's guard (`backend/internal/guard`) stays on even after training: training makes the model safer, the guard makes sure.
