# Kids Mam 🌼🦜

An AI learning buddy for Indian children from **Pre-KG to CBSE Class 3** (Pre-KG, LKG, UKG, Class 1, 2, 3; ages 2.5 to 9), in
**English, Hindi and Malayalam**. Pre-KG to UKG cover standard CBSE-school and Kerala preschool topics (NCF-FS 2022 domains);
Class 1 to 3 follow the topics of the current NCERT books used in CBSE schools (see below).

| Section | What children, parents and teachers get |
|---|---|
| 🦜 **Talk** | **Mithu**, a 3D talking macaw (built in Blender). The child asks a question out loud or types it; Mithu listens, thinks, and answers out loud with his beak moving in time. |
| 🎓 **Class** | **Mam teaches.** Pick a subject and lesson: Mam (an animated teacher) teaches each card out loud, the child can ask her questions at any time, then Mam asks the child questions. The child answers by **saying**, **typing**, **tapping** a choice, or **writing** the letter or number with a finger. Mam checks each answer, praises or gently corrects, and gives a score with stars (saved to Progress). |
| 📚 **Learn** | 224 tap-to-hear flashcard lessons (1,723 cards) in English, Hindi, Malayalam, Maths, EVS and Activities, for all six classes. |
| 📖 **Stories** | 30 original stories and action songs (English, Hindi, Malayalam, Kerala themes) with a page-by-page reader, read-aloud, moral and questions. |
| 💬 **Ask Mam** | Chat with Mam. In **Kid mode** the child picks a subject (English, Hindi, Malayalam, Maths, EVS, Stories) and Mam only talks about that subject, gently bringing the child back if they wander. **Teacher/Parent mode** gives lesson plans, Montessori presentations, worksheets and syllabus help. |
| 📊 **Progress** | Accounts for parents and teachers: child profiles, classes with join codes, chat and learning history, tests (made automatically from the lessons), auto-marking, and paper-exam marks. |

The full syllabus is in [`docs/SYLLABUS.md`](docs/SYLLABUS.md).

---

## Architecture

```
                       ┌──────────────────────── docker compose ────────────────────────┐
 Browser ──► ui :3000 ─┼─/api─► backend ×N (Go, stateless) ──► mongo (MongoDB 8, private)  │
            React+nginx│   load-balanced    │                                            │
                       └────────────────────┼────────────────────────────────────────────┘
                                            │ http://host.docker.internal:8081
                                            ▼
                           llama-server on the host (llama.cpp + fine-tuned Qwen)   ← runs directly, for speed
                           trainer (profile "train" or a Windows GPU laptop): LoRA → GGUF → ./models
```

| Service | Folder | Notes |
|---|---|---|
| **ui** | `ui/` | React 19 + Vite + three.js, served by nginx. The only public port. Spreads `/api` over every backend replica and applies per-IP rate limits. |
| **backend** | `backend/` | Go API. **Stateless** (JWT sign-in, no sessions), so run as many replicas as you need (`BACKEND_REPLICAS`, `make scale N=4`). Child-safety guard, chat streaming, accounts, history, tests and marks. |
| **llama-server** | `scripts/` | llama.cpp, run **directly on the host** (not in Docker) with `scripts/run-llm.sh` for best speed. Loads `./models/kidsmam-q4_k_m.gguf` after training, or the base Qwen3 GGUF before that. A Docker version (`llm/`) is still available with `make up-docker-llm`. |
| **mongo** | (image) | MongoDB 8 with a saved volume. Only the backend can reach it. Indexes are created at start-up. |
| **trainer** | `trainer/` | Python/PyTorch, runs on request: LoRA fine-tune → merge → GGUF → quantize. |

Networks: `frontend` (ui ↔ backend), `data` (backend ↔ mongo). The backend reaches the host's llama-server through
`host.docker.internal`. The browser never reaches the model or the database.

> **About "Qwen 3.7":** Qwen 3.7 is a closed, API-only model with no downloadable weights, so it can't be fine-tuned or run in
> llama.cpp. This project uses open-weight **Qwen3** (default `Qwen/Qwen3-4B`) and also supports the newer **Qwen3.5**
> small models. See [Choosing a model](#choosing-a-model-and-testing-it).

---

## Quick start

**Windows, or no build tools:** let Docker compile llama.cpp and run everything. Only Docker Desktop is needed.
Copy `.env.example` to `.env`, set `JWT_SECRET` (a long random string) and `MONGO_PASSWORD`, then run:

```powershell
docker compose -f docker-compose.yml -f docker-compose.build.yml up -d --build
```

The first build takes a while and the first start downloads the model. Follow it with `docker compose logs -f llm`.
Use the same two `-f` options for later commands such as `down`. If the build runs out of memory, set `BUILD_JOBS=2`
in `.env`. This is a CPU build; for an NVIDIA GPU use the prebuilt CUDA image instead:
`docker compose -f docker-compose.yml -f docker-compose.gpu.yml --profile docker-llm up -d --build`
(with `LLM_BASE_URL=http://llm:8080` in `.env`).

On Linux, with the server run directly on the host:

```bash
make llm-build          # once: build llama-server for this CPU (or: make llm-build-cuda)
make llm                # terminal 1: start the model server on the host (port 8081)
make up                 # terminal 2: ui + backend + mongo in Docker; first run creates .env with random secrets
open http://localhost:3000
```

On the first start, llama-server downloads the base model (about 2 GB). The header shows "AI loading…" until it's ready.
To start the model server at boot instead of in a terminal, see [Running the model server directly](#running-the-model-server-directly-faster).

| Command | Does |
|---|---|
| `make llm-build` / `make llm-build-cuda` | Build llama-server for this CPU / for an NVIDIA GPU |
| `make llm` | Start llama-server directly on this machine |
| `make up` | Build and start ui, backend (×2) and mongo in Docker |
| `make up-docker-llm` / `make up-gpu` | Old way: also run llama.cpp in Docker (CPU / NVIDIA GPU) |
| `make scale N=4` | Run 4 backend replicas |
| `make data` | Rebuild lessons, syllabus and the training pack |
| `make train` | Fine-tune Qwen on the training pack (GPU) and reload the model. **No GPU on this machine?** See [Training on a Windows laptop](#training-on-a-windows-laptop-with-an-nvidia-gpu) |
| `make test` | Go tests + UI build |
| `make backend-dev` / `make ui-dev` | Run the API (in-memory store) or the UI with hot reload, without Docker |
| `make logs` / `make down` | Follow logs / stop |

---

## CBSE Class 1, 2 and 3

The app covers the CBSE primary classes alongside Pre-KG to UKG. Choose **Class 1**, **Class 2** or **Class 3** at the top of
the screen (or when adding a child); Learn, Stories, Class, Ask Mam, tests and the training data all follow it.

| Class | Age | NCERT books whose topics the lessons follow |
|---|---|---|
| Class 1 | 6–7 | Mridang (English), Sarangi (Hindi), Joyful Mathematics |
| Class 2 | 7–8 | Mridang (English), Sarangi (Hindi), Joyful Mathematics |
| Class 3 | 8–9 | Santoor (English), Veena (Hindi), Maths Mela, Our Wondrous World (EVS), Bansuri (Arts), Khel Yoga (Physical Education) |

All lesson text, stories and questions are **original**: they teach the same topics (for example blends and naming words in Class 1,
pronouns and multiplication in Class 2, proper nouns, fractions and waste sorting in Class 3) without copying the books.
Malayalam lessons are included for CBSE schools in Kerala that teach it as a language. The full topic list is in
[`docs/SYLLABUS.md`](docs/SYLLABUS.md).

For Class 1–3, Class mode asks mostly spoken or typed questions, and the writing-pad guide is very faint.

---

## Accounts, classes, history, tests and marks

Children don't sign in themselves; they use the app through a **parent** or **teacher** account. Every class from Pre-KG to Class 3 works the same way. Guests can use everything
except saved history.

1. **Teacher** creates an account → Progress → creates a class (e.g. "LKG A"). The app shows a **class code** (e.g. `K7QP2M`).
2. **Parent** creates an account → adds their child (name, class level, class name) and types the teacher's class code.
3. While the child uses the app, it saves **chat history** (Ask Mam and Mithu), **learning history** (lessons opened, stories finished).
4. The **teacher** makes a **test paper** from the lessons in one click (subject + number of questions) for their class. Children take
   it on the Progress tab and it's **marked automatically**. Parents can also start a practice test.
5. The teacher **enters paper-exam marks** (e.g. "Term 1, Maths, 17/20") and sees the **class marks** report.
6. Parents see a summary (lessons, stories, chats, tests, average %), marks, learning history and every saved chat.

Access rules: a child's data is visible to their parent, their class teacher and admins only. Test answers are hidden from
parents and children. Sign-in attempts are rate limited.

**MongoDB collections:** `users`, `children`, `classes`, `conversations`, `messages`, `learn_events`, `tests`, `attempts`
(online test results and offline exam marks). See `backend/internal/store/store.go`.

---

## Age-appropriate answers (2.5–9 years)

Kid mode, Class and Mithu stay right for young children in five layers:

1. **System prompt** tells the model to stay age-appropriate, redirect grown-up topics, and send a child who says they're hurt to a trusted grown-up.
2. **Training data** includes those behaviours (redirects, home-safety rules, simple answers to hard questions, teacher off-topic declines), in English, Hindi and Malayalam.
3. **Question guard** (`backend/internal/guard`): clearly grown-up topics are answered with a gentle redirect **without calling the model**; a child who says they're hurt or unsafe gets "tell Amma, Papa or your teacher now. It is not your fault."
4. **Subject focus:** in Ask Mam and Class, Mam is told the current subject (and lesson) and trained to steer back to it.
5. **Answer guard:** the model's answer is checked **one sentence at a time before it is shown or spoken**. If a sentence is unsuitable, it never reaches the child and the reply is replaced with a safe one.

Kid answers are also capped in length (`LLM_CHILD_MAX_TOKENS`, `LLM_VOICE_MAX_TOKENS`). Guarded replies are saved with a
"safety" tag so parents and teachers can see them. Teacher mode isn't filtered by the kid guard, but it's told to stay on preschool topics.

---

## Training the model (Qwen)

The training pack is in `trainer/data/` (details: [`trainer/data/DATASET_CARD.md`](trainer/data/DATASET_CARD.md)):

- `train.jsonl` (5,025 conversations), `eval.jsonl` (264), `shards/*.json` (≤ 5 MB each), chat `messages` format
- Built from every lesson, story and syllabus item, plus core Q&A, Montessori materials, age-safety, Mithu voice-mode, Hindi and Malayalam, and multi-turn examples
- System prompts are checked to be **identical** to what the backend sends

```bash
make data    # rebuild the pack
make train   # LoRA fine-tune BASE_MODEL, merge, convert to GGUF Q4_K_M, write ./models, restart llm
```

| GPU memory | Settings |
|---|---|
| 4–6 GB | `BASE_MODEL=Qwen/Qwen3-1.7B` |
| 6–14 GB | `Qwen/Qwen3-4B` (default; 4-bit loading turns on by itself) |
| 16 GB+ | `Qwen/Qwen3-4B` at full precision, or `Qwen/Qwen3-8B` / `Qwen/Qwen3.5-9B` with 4-bit loading |

`LOAD_4BIT=auto` (default) loads the model in 4-bit only when it would not fit in GPU memory otherwise; set `1` or `0` to force it.
After training, `trainer/output/samples.json` shows one answer per class level (including a Class 2 word problem) plus a
grown-up question, so you can check the redirect. Then run the [model test](#choosing-a-model-and-testing-it) for a full check.

**LLaMA-Factory instead?** Add to `data/dataset_info.json`:
```json
"kids_mam": { "file_name": "train.jsonl", "formatting": "sharegpt", "columns": {"messages": "messages"},
  "tags": {"role_tag": "role", "content_tag": "content", "user_tag": "user", "assistant_tag": "assistant", "system_tag": "system"} }
```
and train with `template: qwen`.

---

## Choosing a model (and testing it)

Training teaches the model Kids Mam's **style, syllabus and safety behaviour**. It does **not** make the model better at
reasoning or at Hindi and Malayalam: that comes from the base model's size. Marks in Class mode and tests never depend on
the model (they are checked against the lesson cards), and the backend's safety checks run whatever the model says.

| Base model (`BASE_MODEL`) | Kid answers | Reasoning (Class 2–3 word problems) | Hindi / Malayalam | Speed on a CPU | Notes |
|---|---|---|---|---|---|
| `Qwen/Qwen3-1.7B` | Good after training | Weak | OK / weak | Fast | For slow machines |
| **`Qwen/Qwen3-4B`** (default) | Good | Fair to good | Good / fair | Medium (≈2× slower than 1.7B) | Best balance on a CPU |
| `Qwen/Qwen3-8B` | Very good | Good | Good / fair | Slow (GPU recommended) | ≈5 GB file |
| `Qwen/Qwen3.5-2B`, `-4B`, `-9B` | Newer, usually better at the same size | Better | Better | Similar to Qwen3 of the same size | See notes below |

These ratings are a starting point. **Measure on your own machine** with the model test:

```bash
# 1. start the model server with the model you want to test (trained or untrained)
scripts/run-llm.sh                     # Windows: scripts\run-llm.ps1
# 2. ask the 46 fixed test questions (facts, maths, reasoning, safety, grown-up topics, subject focus,
#    voice length, Hindi, Malayalam, teacher help); needs only Python, no packages
python3 trainer/eval/kids_eval.py --name qwen3-4b
# 3. switch the model (BASE_GGUF_HF or GGUF_NAME in .env), restart the server, test again
python3 trainer/eval/kids_eval.py --name qwen3.5-4b
# 4. compare: a table per category, plus the answers where the models differ
python3 trainer/eval/kids_eval.py --compare trainer/eval/results/qwen3-4b.json trainer/eval/results/qwen3.5-4b.json
```

On Windows type `python` instead of `python3`; `make eval NAME=qwen3-4b` does step 2 on Linux.
Results go to `trainer/eval/results/` (`.json` plus an easy-to-read `.md` with every answer). The checks look for key
words, so **read the answers too**, especially the ones marked FAIL. Other options: `--via backend --url http://localhost:8080`
tests the whole app (with its safety checks); `--only reasoning,hindi` runs some categories; `--thinking` lets Qwen
think first (more accurate, much slower); `--temperature 0.6` matches the app (default 0 for a fair comparison).
Add your own questions to `trainer/eval/questions.json`.

Test a model **before training** (set `BASE_GGUF_HF` and remove or rename `models/kidsmam-q4_k_m.gguf`) to pick the base, then
**after training** to check that training helped.

**Using Qwen3.5.** Set the same family in both places in `.env`, then retrain:

```ini
BASE_MODEL=Qwen/Qwen3.5-4B                    # what the trainer fine-tunes
BASE_GGUF_HF=unsloth/Qwen3.5-4B-GGUF:Q4_K_M   # untrained fallback for the model server
```

Qwen3.5 models also understand pictures. Kids Mam uses text only: the trainer fine-tunes only the language layers, the
converter makes a text-only GGUF, and the model server is started with `--no-mmproj`. Qwen3.5 needs a recent
llama.cpp (rebuild with `scripts/build-llama-cpp.sh` or download a new release) and `transformers` 5.2 or newer (the trainer
installs it). For faster Qwen3.5 training on Linux you can also `pip install flash-linear-attention causal-conv1d`;
without them training still works, only slower.

**Bigger models on the CPU machine.** Answers are short, so a 4B model at `Q4_K_M` is usually fine on a modern CPU with
8 GB+ RAM. For 8B/9B models, use a GPU (`GPU_LAYERS=99` with a CUDA build) or accept slower answers.

---

## Running the model server directly (faster)

llama.cpp's `llama-server` runs on the host, and everything else runs in Docker. On Linux, Docker itself costs almost
no speed. The gains come from **building llama.cpp for your exact CPU** (AVX2/AVX-512), **one thread per physical core**,
and using a **GPU directly** (much easier outside Docker on Windows and macOS).

### 1. Get llama-server

**Build it for this CPU (fastest, Linux):**

| OS | Install the build tools, then run `make llm-build` |
|---|---|
| Ubuntu / Debian | `sudo apt install -y git cmake build-essential libcurl4-openssl-dev` |
| Rocky / Alma / RHEL 8+ / Fedora | `sudo dnf install -y git cmake gcc-c++ libcurl-devel` |
| CentOS / RHEL 7 | See the note below |

With an NVIDIA GPU, install the CUDA toolkit and run `make llm-build-cuda`, then set `GPU_LAYERS=99` in `.env`.
The binary ends up in `tools/llama.cpp/build/bin/llama-server`, and `scripts/run-llm.sh` finds it there.

**Or download a ready-made build** from [github.com/ggml-org/llama.cpp/releases](https://github.com/ggml-org/llama.cpp/releases)
(Ubuntu x64, Windows, macOS) and set `LLAMA_SERVER=/path/to/llama-server` in `.env`. On macOS, `brew install llama.cpp` works too.

> **CentOS / RHEL 7:** your Docker logs suggest a 3.10 (el7) kernel. These systems are end-of-life: ready-made llama.cpp
> builds need a newer glibc, and the default gcc 4.8 is too old to compile it. Two ways forward:
> 1. Build with a newer compiler: install `devtoolset-11-gcc-c++` (from the CentOS SCL repos, which are now on vault.centos.org),
>    `git` and `libcurl-devel`; run `pip3 install --user cmake`; then build with
>    `scl enable devtoolset-11 -- scripts/build-llama-cpp.sh`.
> 2. Or keep llama.cpp in Docker on this server (`make up-docker-llm`), which avoids the old system libraries.
>
> Moving the server to a supported OS (Rocky/Alma 9, Ubuntu 24.04) is the better long-term fix.

### 2. Start it

```bash
make llm                     # same as scripts/run-llm.sh; prints the exact command it runs
scripts/run-llm.sh --check   # only show the command
```

`run-llm.sh` uses `models/kidsmam-q4_k_m.gguf` if it exists, otherwise the base Qwen3 model. It names the model
`kidsmam`, uses one thread per physical core, and listens on port 8081. Settings in `.env`: `LLM_PORT`, `LLM_HOST`,
`LLM_THREADS`, `GPU_LAYERS`, `CTX_SIZE`, `PARALLEL`, `LLAMA_SERVER`, `LLM_EXTRA_ARGS`.

**Start at boot (systemd):** edit `User` and `WorkingDirectory` in `scripts/kidsmam-llm.service`, then:
```bash
sudo cp scripts/kidsmam-llm.service /etc/systemd/system/
sudo systemctl daemon-reload && sudo systemctl enable --now kidsmam-llm
journalctl -u kidsmam-llm -f
```

**Windows:** unzip a llama.cpp Windows release into `tools\llama-bin` and run
`powershell -ExecutionPolicy Bypass -File scripts\run-llm.ps1` (add `-Gpu` for NVIDIA).

### 3. Keep it private

The backend container reaches the host through Docker's bridge, so llama-server can't listen only on `127.0.0.1`.
Choose one:

- **Safest:** listen only on Docker's bridge address. Find it with `ip -4 addr show docker0` (usually `172.17.0.1`), then set
  `LLM_HOST=172.17.0.1` in `.env`. Start llama-server after Docker; the systemd service already waits for Docker.
- **Or** keep `LLM_HOST=0.0.0.0` and block port 8081 from outside, e.g. `sudo ufw deny 8081` (Ubuntu), or with firewalld
  allow it only in the `trusted` zone for `docker0`.

Check it: `curl http://172.17.0.1:8081/health` (or `localhost` with `0.0.0.0`) should return `{"status":"ok"}`, and the app
header should say "AI ready".

### Speed tips

| Setting | Advice |
|---|---|
| Model file | `Q4_K_M` (default) is the best speed/quality balance on CPU; `Q8_0` is slower but slightly better |
| `LLM_THREADS` | Leave empty (one per physical core). More threads than cores usually makes it **slower** |
| `PARALLEL` | Number of children answered at the same time; each one uses more memory. 2–4 on CPU |
| `CTX_SIZE` | 4096 is plenty (answers are short); lower uses less memory |
| `GPU_LAYERS` | `99` with a CUDA/Metal build puts the whole model on the GPU (many times faster) |
| Model size | `Qwen3-4B` (default) answers in a few seconds on a modern CPU; `Qwen3-1.7B` is about twice as fast but less smart |

---

## Training on a Windows laptop with an NVIDIA GPU

Use this when the machine that runs Kids Mam has **only a CPU**. Train once on the Windows GPU laptop, then copy **one file**
(`kidsmam-q4_k_m.gguf`, about 2.5 GB for the default 4B model) to the app machine.

```
 Windows GPU laptop                                   App machine (CPU)
 ──────────────────                                   ─────────────────
 trainer\data\train.jsonl ─► train ─► kidsmam-q4_k_m.gguf ──copy──► kids-mam/models/ ─► restart llama-server
```

### Before you start (both options)

1. **NVIDIA driver:** install the latest driver for your GPU from [nvidia.com/drivers](https://www.nvidia.com/drivers). Open PowerShell and run `nvidia-smi`; it should show your GPU and its memory.
2. **Copy the project** to the laptop: the whole `kids-mam` folder, or at least `trainer\` (which includes `trainer\data\train.jsonl`). Unzipping `kids-mam.zip` is the easiest way. If you use Git, the included `.gitattributes` keeps the Linux line endings the scripts need.
3. **Free space:** about 20 GB.
4. **Choose a model size** for your GPU memory (shown by `nvidia-smi`):

| GPU memory | Use |
|---|---|
| 4 GB | `-BaseModel Qwen/Qwen3-1.7B -Batch 2` |
| 6–8 GB | `Qwen/Qwen3-4B` (default) with `-Batch 2`; 4-bit loading turns on by itself |
| 10–14 GB | `Qwen/Qwen3-4B` (default); 4-bit loading turns on by itself |
| 16 GB or more | `Qwen/Qwen3-4B` at full precision, or `Qwen/Qwen3.5-9B` / `Qwen/Qwen3-8B` |

Use the same model on every machine: the app machine runs whatever file you copy to it.

### Option A: PowerShell script, no Docker (simplest)

1. Install **Python 3.11** from [python.org](https://www.python.org/downloads/) and tick **"Add python.exe to PATH"** during setup.
2. Optional: install **Git for Windows**. Without it, the script downloads a zip instead.
3. Open **PowerShell** in the `kids-mam` folder and run:

```powershell
# default: Qwen3-4B (8 GB GPU or more)
powershell -ExecutionPolicy Bypass -File trainer\train-windows.ps1

# 6 GB GPU
powershell -ExecutionPolicy Bypass -File trainer\train-windows.ps1 -Batch 2

# 4 GB GPU
powershell -ExecutionPolicy Bypass -File trainer\train-windows.ps1 -BaseModel Qwen/Qwen3-1.7B -Batch 2

# newer Qwen3.5 model (then set BASE_GGUF_HF=unsloth/Qwen3.5-4B-GGUF:Q4_K_M on the app machine too)
powershell -ExecutionPolicy Bypass -File trainer\train-windows.ps1 -BaseModel Qwen/Qwen3.5-4B -Batch 2
```

The script checks the GPU and Python, creates `trainer\.venv`, and installs PyTorch with CUDA plus the training packages
(several GB, first time only). Then it trains, gets the llama.cpp tools, converts and shrinks the model, and writes
**`models\kidsmam-q4_k_m.gguf`**. Test answers are saved to `trainer\output\samples.json`.

### Option B: Docker Desktop (the same container as on Linux)

1. Run `wsl --install` in an **administrator** PowerShell, then restart the laptop.
2. Install **Docker Desktop** and keep "Use the WSL 2 based engine" ticked. GPU support works through WSL 2 with the NVIDIA driver.
3. Check that Docker can see the GPU:
   ```powershell
   docker run --rm --gpus all nvidia/cuda:12.4.1-base-ubuntu22.04 nvidia-smi
   ```
4. In PowerShell, in the `kids-mam` folder:
   ```powershell
   Copy-Item .env.example .env
   # Docker Compose needs a JWT_SECRET value even for training; any text works on the laptop:
   (Get-Content .env) -replace '^JWT_SECRET=$','JWT_SECRET=laptop-training-only' | Set-Content .env
   # for a smaller GPU, also set BASE_MODEL / LOAD_4BIT / BATCH_SIZE in .env
   docker compose --profile train build trainer
   docker compose --profile train run --rm trainer
   ```
   The result is again **`models\kidsmam-q4_k_m.gguf`**.

### Move the model to the app machine

Copy `models\kidsmam-q4_k_m.gguf` from the laptop into the **`kids-mam/models/`** folder on the app machine (USB drive,
network share, or `scp`; for example `scp models\kidsmam-q4_k_m.gguf user@app-server:~/kids-mam/models/`). Then, on the app machine:

```bash
sudo systemctl restart kidsmam-llm     # or stop scripts/run-llm.sh (Ctrl+C) and start it again
# it prints: [llm] using fine-tuned model: models/kidsmam-q4_k_m.gguf
```

The app picks up the new model straight away; nothing else needs rebuilding. On a CPU-only machine, answers from a
4B model take a few seconds. Raise `PARALLEL` in `.env` only if the CPU has many cores.

### When something goes wrong

| Message | Fix |
|---|---|
| `CUDA available: False` | Update the NVIDIA driver; or run the script with `-CudaWheel cu124` |
| `out of memory` | Add `-Batch 2`, then `-Load4Bit`, then use `-BaseModel Qwen/Qwen3-1.7B` |
| `unknown model architecture` / `qwen35` when converting or loading a Qwen3.5 model | llama.cpp is too old: delete `trainer\tools\llama.cpp` (and get a new llama-server release on the app machine), then run again |
| `running scripts is disabled` | Start it with `powershell -ExecutionPolicy Bypass -File ...` as shown |
| `/bin/sh^M: bad interpreter` (Docker) | The scripts got Windows line endings: unzip `kids-mam.zip` again, or check out with Git (the repo's `.gitattributes` fixes it) |
| Download of Qwen is slow or fails | Run the command again; finished files are reused. For gated models, set `HF_TOKEN` |
| Hindi or Malayalam shows as `?` in the console | Only the console display; the trained model and files are fine |

---

## API

All under `/api`. Send `Authorization: Bearer <token>` for signed-in calls.

| Method | Path | Who | Notes |
|---|---|---|---|
| GET | `/health` | all | `{"llm":"ok","db":"ok"}` |
| GET | `/levels`, `/subjects`, `/syllabus?level=`, `/lessons?level=&subject=`, `/stories?level=`, `/stories/{id}` | all | Content |
| POST | `/chat` | all | `{"level","persona":"child"\|"teacher","messages","stream","voice","speaker":"mithu"\|"mam","language":"en"\|"hi"\|"ml","subject","topic","childId","conversationId"}`. In kid mode, `subject` (and `topic` = lesson or story) keeps Mam on that subject. SSE events: `meta` (saved conversation id), `data` deltas, `replace` (safety guard), `error`, `[DONE]` |
| POST | `/auth/register`, `/auth/login` | all | `{name,email,password,role:"parent"\|"teacher"}` → `{token,user}` |
| GET | `/auth/me` | user | User + children (parent) or classes (teacher) |
| GET/POST | `/children` | user | List / add a child `{name,level,className,joinCode}` |
| PATCH | `/children/{id}` | parent | Change name, level, class name |
| POST | `/children/{id}/join` | parent | `{code}` join a class |
| GET | `/children/{id}/history` | parent, class teacher | Summary, conversations, learning history, marks |
| GET | `/children/{id}/marks` | parent, class teacher | All marks |
| GET | `/conversations/{id}/messages` | owner, parent, class teacher | Saved chat |
| POST | `/learn` | user | `{childId,kind:"lesson"\|"story",subject,itemId,title,completed}` |
| GET/POST | `/classes` | teacher | List / create `{name,level,school}` → join code |
| GET | `/classes/{id}/students`, `/classes/{id}/marks` | teacher | Class list and marks report |
| GET | `/tests?childId=` or `?level=` | user | Test papers (answers hidden unless you made the test) |
| POST | `/tests` | teacher | Custom test with your own questions |
| POST | `/tests/generate` | user | `{level,subject,count,classId?}`: multiple choice from the lessons |
| POST | `/tests/{id}/attempts` | parent | `{childId,answers:{q1:"…"}}`: marked automatically |
| POST | `/marks` | teacher | `{childId,examName,subject,score,total}`: paper exam marks |
| POST | `/practice` | parent | `{childId,subject,lessonId,title,score,total,seconds}`: a Class session score (also marks the lesson done) |

---

## Content and development

| To change | Edit, then |
|---|---|
| Lessons | `trainer/data/gen_lessons.py` + `lessons_extra.py` → `make data` |
| Stories | `backend/internal/stories/stories.json` → `make data` |
| Syllabus | `trainer/data/gen_syllabus.py` → `make data` |
| System prompts | `backend/internal/prompt/prompt.go` **and** the same text in `trainer/data/gen.py` + `gen_training_pack.py` → `make data` → `make train` |
| Mithu model | `character/build_macaw.py` (Blender), or drop your own `ui/public/models/macaw.glb`. See `character/README.md` |
| Guard word lists | `backend/internal/guard/guard.go` (+ tests) |

Content is built into the backend binary, so rebuild the backend after changing it (`docker compose up -d --build backend`).

**Tests:** `cd backend && go test ./...` covers chat streaming, the guard, auth, and the whole account → class → history → test → marks flow (in-memory store).

**Class writing pad:** written answers are checked by comparing the child's strokes with the letter's shape (enough of the letter covered, most ink on the letter). This works for any single letter or number in English, Hindi or Malayalam without an AI model. A faint guide shows for Pre-KG and fades for older classes.

**Browser notes:** voice questions need **HTTPS or localhost** and work in Chrome, Edge, Safari and Android; in Chrome, speech recognition goes through
Google's servers, so mention this to parents. Read-aloud uses the device's voices; a Malayalam voice may need installing.

---

## Production checklist

- [ ] Put HTTPS in front of the UI (Caddy, Traefik or a cloud load balancer). Set `ALLOWED_ORIGINS` to your domain.
- [ ] Keep `.env` secret. Use a long `JWT_SECRET` (the same on every replica) and a strong `MONGO_PASSWORD`.
- [ ] Back up the `mongo-data` volume (`mongodump`). For high availability, use a MongoDB replica set or a managed MongoDB: set `MONGO_URI` (it overrides `MONGO_HOST`/`MONGO_USER`/`MONGO_PASSWORD`; percent-encode special characters in a hand-written URI).
- [ ] Scale the backend with `BACKEND_REPLICAS`. For more chat capacity, raise `PARALLEL` or run llama-server on a GPU.
- [ ] Run llama-server as a systemd service and keep port 8081 private (bind to `172.17.0.1` or firewall it).
- [ ] Have teachers review answers and native speakers review the Hindi and Malayalam content before classroom use.
- [ ] Write a privacy notice for parents (chat history is stored; voice input uses the browser's speech service).
- [ ] The MongoDB store (`backend/internal/store/mongostore`) is compiled by the Docker build (`-tags mongo`). After your first build, commit the generated `backend/go.sum` to pin the driver version.
# kids-mam
