# My Local AI Workspace (Streamlit + Ollama)

Small Streamlit app that provides a chat UI backed by a local Ollama-compatible LLM server and persists chat history to a local SQLite DB.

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

````bash
mkdir -p ~/my-llm-data
docker run --rm -p 8501:8501 -v ~/my-llm-data:/app your-image