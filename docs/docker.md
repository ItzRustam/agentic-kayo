# Docker & Deployment Guide

This guide documents the current state of `Dockerfile`, `docker-compose.yml`, and `.dockerignore` in the repository, identifies why the existing `docker-compose.yml` is outdated, and shows how to run Agentic Kayo cleanly in Docker.

---

## Current Status of `docker-compose.yml`

**The current `docker-compose.yml` is NOT built correctly for the current `src/` codebase**—it is left over from an earlier multi-container architecture that has since been removed.

### Issues in the Current `docker-compose.yml`

1. **Broken `python-runner` service (`ModuleNotFoundError`)**:
   - `python-runner` runs `command: ["/app/.venv/bin/python", "-m", "src.runner.server"]`.
   - `src/runner/server.py` no longer exists in `src/`. Starting Compose will fail or leave `python-runner` crashing immediately.
2. **Unused runner wiring on `kayo`**:
   - `PYTHON_RUNNER_URL: http://python-runner:8765`, `KAYO_WORKSPACE: /workspace`, `kayo_workspace:/workspace`, `depends_on: - python-runner`, and the internal `runner_internal` network are not referenced anywhere in `src/`.
3. **Obsolete Vosk model environment variable and mount**:
   - `VOSK_MODEL_PATH: /app/models/en-small` and `- ./models:/app/models:ro` point to a removed Vosk model directory (`./models` no longer exists).
   - Active speech-to-text in `src/voices/stt.py` uses **Groq Whisper** (`whisper-large-v3-turbo`) via `GROQ_API_KEY`, not local Vosk files.

### Related `Dockerfile` & `.dockerignore` Notes

- **`.dockerignore` does not ignore `.env`**: `Dockerfile` runs `COPY . .`, which copies `.env` (including API keys) into the image layer unless `.env` is added to `.dockerignore`.
- **`Dockerfile` installs unused audio/build packages** (`portaudio19-dev`, `ffmpeg`) from the older local-microphone/Vosk setup, and runs `COPY . .` before `./setup.sh` (which prevents Docker layer caching of dependencies).
- **`Dockerfile` entrypoint works**: `EXPOSE 8501` and `CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.port=8501"]` match `app.py` correctly.

---

## Recommended Working `docker-compose.yml`

Since Agentic Kayo is now a single Streamlit service connecting to external APIs (OpenRouter, Groq, Edge TTS, DuckDuckGo, Wikipedia, arXiv), a clean single-service `docker-compose.yml` looks like this:

```yaml
services:
  kayo:
    build: .
    ports:
      - "8501:8501"
    env_file:
      - .env
    volumes:
      - ./user_info.json:/app/user_info.json:ro
    restart: unless-stopped
```

And add `.env` (plus legacy/local artifacts) to `.dockerignore` so secrets are never baked into the image:

```dockerignore
.env
.venv/
__pycache__/
*.py[cod]
.git/
.pytest_cache/
.mypy_cache/
src_old/
tests_old/
workspace/
output.mp3
```

---

## Running with Docker (Once Updated)

1. Ensure `.env` exists and contains your `OPENROUTER_API_KEY` (and `GROQ_API_KEY` for voice input).
2. Build and start the container:

```bash
docker compose up --build
```

3. Open `http://localhost:8501` in your browser.

> **Note about `open_website` in Docker:** Because `src/tools/automation.py` uses Python's `webbrowser.open_new_tab(url)`, calling `open_website` inside a headless Linux container will not open tabs in your host browser.
