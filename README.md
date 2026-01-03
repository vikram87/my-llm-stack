# My Local AI Workspace (Streamlit + Ollama)

Small Streamlit app that provides a chat UI backed by a local Ollama-compatible LLM server and persists chat history to a local SQLite DB.

## Pre-step — Install Ollama and run a model (Apple Silicon)
Follow one of these methods to install and start an Ollama-compatible local model server before running this app. The app expects the model API at port 11434 by default.

1) Install via Homebrew (recommended on macOS):
```bash
# install Homebrew if you don't have it:
# /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

brew install ollama
```

2) Or follow official installer from Ollama (see https://ollama.ai) if you prefer a GUI installer or latest instructions.

3) Pull a model and start the Ollama service (example):
```bash
# pull a model (replace with a model name you are allowed to use)
ollama pull llama3.2:latest

# start the Ollama service / daemon so the HTTP API is available
# (the exact command may vary; check Ollama docs — common commands are `ollama serve` or `ollama daemon`)
ollama serve
```

4) Verify the API is reachable (should reply on port 11434):
```bash
curl http://localhost:11434/api/models
# or
curl http://localhost:11434/health
```

If you run the Streamlit app from inside Docker, use `http://host.docker.internal:11434` as the base URL (this repo uses that by default). If running the app on your Mac directly, use `http://localhost:11434`.

> Note: check the model license and hardware requirements for large models. For Apple Silicon, prefer smaller/quantized models for CPU-only inference.

## Features
- Streamlit chat interface with session management
- Streaming responses from an Ollama-compatible endpoint
- Conversation persistence in SQLite (`chat_history.db`)
- Lightweight, Docker-friendly setup

## Files
- `app.py` — main Streamlit application (chat UI, DB, Ollama calls)
- `DockerFile` — container image to run the Streamlit app
- `requirements.txt` — Python deps (Streamlit, requests, etc.)

## Requirements
- macOS (Apple Silicon compatible)
- Docker Desktop (or Python 3.9+ to run locally)
- A running Ollama-compatible server listening on port 11434 (or set `OLLAMA_BASE_URL`)

Note: the default in `app.py` uses `http://host.docker.internal:11434` (works from inside Docker). Use `http://localhost:11434` if running the app on the host.

## Configuration
- OLLAMA_BASE_URL — base URL for the model server (default in code).
- DB file: `chat_history.db` is created in the container working directory (`/app`) unless you mount a host volume.

## Persisting state
To keep chat history across container restarts mount a host directory into the container, e.g.:

```bash
mkdir -p ~/my-llm-data
docker run --rm -p 8501:8501 -v ~/my-llm-data:/app your-image
````