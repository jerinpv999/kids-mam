COMPOSE      = docker compose
COMPOSE_GPU  = docker compose -f docker-compose.yml -f docker-compose.gpu.yml
GO_IMAGE     = golang:1.25-alpine

.PHONY: help data lessons env up up-gpu up-docker-llm llm llm-build llm-build-cuda scale train eval down logs test ui-dev backend-dev ps clean

help:
	@echo "make data     - rebuild lessons, syllabus and the Qwen training pack (train/eval + 5 MB shards + card)"
	@echo "make llm-build - build llama-server for this CPU (or: make llm-build-cuda)"
	@echo "make llm      - start llama-server directly on this machine (port 8081)"
	@echo "make up       - build and start ui + backend (x2) + mongo in Docker (talks to the host llama-server)"
	@echo "make up-docker-llm - same, but run llama.cpp in Docker too"
	@echo "make scale N=4 - run N backend replicas"
	@echo "make backend-dev - run the Go API locally with an in-memory store (no Docker)"
	@echo "make up-gpu   - same, with the llm on an NVIDIA GPU"
	@echo "make train    - fine-tune Qwen on the data (GPU), write ./models/*.gguf, restart llm"
	@echo "make eval NAME=qwen3-4b - ask the model server 46 test questions and score the answers"
	@echo "make test     - run Go tests and build the UI"
	@echo "make ui-dev   - run the React UI with hot reload (needs the backend on :8080)"
	@echo "make logs     - follow logs"
	@echo "make down     - stop everything"

# Uses local Go/Python if installed, otherwise Docker.
data:
	@mkdir -p trainer/data/raw docs
	python3 trainer/data/gen_lessons.py backend/internal/lessons/lessons.json
	python3 trainer/data/gen_syllabus.py backend/internal/syllabus/curriculum.json docs/SYLLABUS.md
	python3 trainer/data/gen.py trainer/data/raw > /dev/null
	python3 trainer/data/gen_training_pack.py
	@if command -v go >/dev/null; then cd backend && go run ./cmd/dataprep -in ../trainer/data/raw/pack_all.jsonl -out ../trainer/data -max-mb 5; \
	else docker run --rm -v "$$PWD:/w" -w /w/backend $(GO_IMAGE) go run ./cmd/dataprep -in ../trainer/data/raw/pack_all.jsonl -out ../trainer/data -max-mb 5; fi
	python3 trainer/data/dataset_card.py

lessons:
	python3 trainer/data/gen_lessons.py backend/internal/lessons/lessons.json

ui-dev:
	cd ui && npm install && npm run dev

# Creates .env on first run, with a random JWT secret and database password.
env:
	@if [ ! -f .env ]; then cp .env.example .env; \
	  SECRET=$$(openssl rand -hex 32 2>/dev/null || python3 -c "import secrets;print(secrets.token_hex(32))"); \
	  PASS=$$(openssl rand -hex 16 2>/dev/null || python3 -c "import secrets;print(secrets.token_hex(16))"); \
	  sed -i.bak "s/^JWT_SECRET=$$/JWT_SECRET=$$SECRET/; s/^MONGO_PASSWORD=.*/MONGO_PASSWORD=$$PASS/" .env && rm -f .env.bak; \
	  echo "created .env with a random JWT_SECRET and MONGO_PASSWORD"; fi

up: env
	$(COMPOSE) up -d --build
	@curl -fs http://localhost:$${LLM_PORT:-8081}/health >/dev/null 2>&1 \
	  && echo "llama-server is running on the host" \
	  || echo "NOTE: start the model server in another terminal: make llm  (or install the systemd service, see README)"
	@echo "UI: http://localhost:$${UI_PORT:-3000}   API: http://localhost:$${API_PORT:-8080}/api/health"

up-docker-llm: env
	LLM_BASE_URL=http://llm:8080 $(COMPOSE) --profile docker-llm up -d --build

up-gpu: env
	LLM_BASE_URL=http://llm:8080 $(COMPOSE_GPU) --profile docker-llm up -d --build

llm-build:
	scripts/build-llama-cpp.sh

llm-build-cuda:
	scripts/build-llama-cpp.sh cuda

llm:
	scripts/run-llm.sh

scale:
	$(COMPOSE) up -d --no-recreate --scale backend=$(or $(N),3)

backend-dev:
	cd backend && STORE=memory LLM_BASE_URL=http://localhost:8081 go run ./cmd/server

train:
	@[ -s trainer/data/train.jsonl ] || $(MAKE) data
	$(COMPOSE) --profile train build trainer
	$(COMPOSE) --profile train run --rm trainer
	@echo "Restart the model server to load the new model: Ctrl+C and 'make llm' again, or: sudo systemctl restart kidsmam-llm"

eval:
	python3 trainer/eval/kids_eval.py $(if $(NAME),--name $(NAME)) $(EVAL_ARGS)

test:
	@if command -v go >/dev/null; then cd backend && go vet ./... && go test ./...; \
	else docker run --rm -v "$$PWD/backend:/w" -w /w $(GO_IMAGE) sh -c "go vet ./... && go test ./..."; fi
	@if command -v npm >/dev/null; then cd ui && npm install --no-audit --no-fund && npm run build; fi

logs:
	$(COMPOSE) logs -f

ps:
	$(COMPOSE) ps

down:
	$(COMPOSE) down

clean:
	rm -rf trainer/output trainer/data/raw trainer/data/shards ui/node_modules ui/dist
