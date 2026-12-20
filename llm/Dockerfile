# llama.cpp server (OpenAI-compatible API). Use the CUDA image for NVIDIA GPUs:
#   docker compose -f docker-compose.yml -f docker-compose.gpu.yml up
ARG LLAMA_IMAGE=ghcr.io/ggml-org/llama.cpp:server
FROM ${LLAMA_IMAGE}
COPY entrypoint.sh /entrypoint.sh
# strip Windows line endings, which would stop the script from starting
RUN sed -i 's/\r$//' /entrypoint.sh && chmod +x /entrypoint.sh
ENV LLAMA_CACHE=/models/cache
EXPOSE 8080
ENTRYPOINT ["/entrypoint.sh"]
