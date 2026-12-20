# Fine-tuning container (NVIDIA GPU recommended). Runs only when asked:
#   docker compose --profile train run --rm trainer
FROM pytorch/pytorch:2.6.0-cuda12.4-cudnn9-runtime

ENV DEBIAN_FRONTEND=noninteractive PIP_NO_CACHE_DIR=1 PYTHONUNBUFFERED=1 HF_HOME=/hf-cache
RUN apt-get update && apt-get install -y --no-install-recommends git cmake build-essential \
 && rm -rf /var/lib/apt/lists/*

# llama.cpp is used only for HF -> GGUF conversion and quantization (CPU build of llama-quantize).
ARG LLAMA_CPP_REF=master
RUN git clone --depth 1 --branch ${LLAMA_CPP_REF} https://github.com/ggml-org/llama.cpp /opt/llama.cpp \
 && cmake -S /opt/llama.cpp -B /opt/llama.cpp/build -DGGML_NATIVE=OFF -DLLAMA_CURL=OFF -DLLAMA_BUILD_TESTS=OFF \
 && cmake --build /opt/llama.cpp/build --target llama-quantize -j"$(nproc)"

COPY requirements.txt /app/requirements.txt
RUN pip install -r /app/requirements.txt && pip install /opt/llama.cpp/gguf-py

COPY train.py convert.py run.sh /app/
RUN chmod +x /app/run.sh
WORKDIR /work
ENTRYPOINT ["/app/run.sh"]
