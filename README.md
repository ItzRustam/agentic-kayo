# Agentic Kayo

**Agentic Kayo** is a voice-enabled AI assistant built with Streamlit, LangChain Core, OpenRouter LLMs, Groq Whisper speech-to-text, Edge TTS voice synthesis, and a bounded ReAct tool-calling loop.

---

## Architecture Overview

```text
                         ┌──────────────────────────┐
                         │       Streamlit UI       │
                         │  Chat · Sidebar · Audio  │
                         └────────────┬─────────────┘
                                      │
                    ┌─────────────────┴─────────────────┐
                    │                                   │
           ┌────────▼─────────┐               ┌─────────▼────────┐
           │  Voice Pipeline  │               │  Agent Loop      │
           │  Groq Whisper STT│               │  src/agent/      │
           │  Edge TTS (MP3)  │               │  run_kayo()      │
           └──────────────────┘               └─────────┬────────┘
                                                        │
                                              ┌─────────▼────────┐
                                              │ OpenRouter LLM   │
                                              │ ChatOpenRouter   │
                                              └─────────┬────────┘
                                                        │
                                              ┌─────────▼────────┐
                                              │   TOOLS_BOARD    │
                                              │  web_search      │
                                              │  search_wikipedia│
                                              │  search_arxiv    │
                                              │  open_website    │
                                              │  calculate       │
                                              └──────────────────┘
```

---

## Key Features

1. **OpenRouter LLM Orchestration**:
   - Powered by `ChatOpenRouter` (`langchain-openrouter`) configured via `OPENROUTER_API_KEY` and `MODEL` (defaults to `baidu/ernie-5.5-flash-preview:free`).
   - Bounded manual ReAct loop in `src/agent/orchestrator.py` limited by `MAX_AGENT_STEPS` (default `12`) to prevent runaway tool loops and handle rate-limit errors gracefully.

2. **Cloud Voice Pipeline**:
   - **Speech-to-Text (STT)**: Browser microphone recording via Streamlit (`st.audio_input`) transcribed with **Groq Whisper** (`whisper-large-v3-turbo`) using `GROQ_API_KEY`.
   - **Transcript Review Mode**: Optional sidebar toggle (`Review Voice Transcripts`) lets you inspect and edit recognized speech before sending it to Kayo.
   - **Text-to-Speech (TTS)**: Neural speech synthesis via **Edge TTS** (`en-US-GuyNeural`), returning MP3 audio directly in the browser chat UI with automatic or on-demand playback.

3. **Bounded Toolset (`src/tools/`)**:
   - `web_search`: DuckDuckGo web search (`ddgs`) returning titles, URLs, and snippets.
   - `search_wikipedia`: Wikipedia article summary and canonical URL (`wikipediaapi`).
   - `search_arxiv`: Scientific paper lookup on arXiv (`arxiv`) with titles, authors, dates, abstracts, and links.
   - `open_website`: Opens a given URL in a new browser tab via Python `webbrowser`.
   - `calculate`: Safe AST-based arithmetic and scientific math evaluator (no `eval()` or `exec()`).
   - `run_command` and `update_user_info`: Currently registered in `TOOLS_BOARD` but **disabled at runtime** (hard-coded safety refusal) as part of the security tool-bounding refactor.

4. **User Context**:
   - Reads basic user profile metadata (`name`, `description`) from `user_info.json` and injects it into the system prompt.

---

## Directory Structure

```text
agentic-kayo/
├── app.py                   # Streamlit application entrypoint
├── Dockerfile               # Debian Bookworm container image definition
├── docker-compose.yml       # Docker Compose configuration (currently outdated; see docs/docker.md)
├── pyproject.toml           # Project metadata (Python >= 3.12)
├── requirements.txt         # Python dependencies
├── setup.sh                 # Automated setup script (uv + Python 3.13 + .venv)
├── user_info.json           # User profile metadata (name, description)
├── .env.example             # Environment variable template
├── docs/                    # User & deployment documentation
├── src/
│   ├── config_loader.py     # .env, env var, Streamlit secrets, and user_info loader
│   ├── agent/
│   │   ├── orchestrator.py  # Bounded ReAct tool-calling loop (create_kayo, run_kayo)
│   │   └── prompts.py       # System prompt assembly
│   ├── llm/
│   │   └── factory.py       # ChatOpenRouter model factory
│   ├── tools/
│   │   ├── __init__.py      # TOOLS_BOARD registry
│   │   ├── automation.py    # open_website tool
│   │   ├── research.py      # web_search, search_arxiv, search_wikipedia
│   │   ├── terminal.py      # run_command tool (disabled at runtime)
│   │   └── utils.py         # Safe AST calculate tool & update_user_info (disabled)
│   ├── ui/
│   │   └── interface.py     # Streamlit chat & voice interface
│   └── voices/
│       ├── stt.py           # Groq Whisper Large v3 Turbo transcription
│       └── tts.py           # Edge TTS synthesis (browser MP3 + optional local pygame)
└── tests/
    ├── test_config.py
    ├── test_llm.py
    ├── test_voice_stt.py
    └── test_voice_tts.py
```

---

## Quick Start

### 1. Configure Environment Variables

Copy the example environment file and add your API keys:

```bash
cp .env.example .env
```

Edit `.env`:

```dotenv
OPENROUTER_API_KEY=your_openrouter_api_key
GROQ_API_KEY=your_groq_api_key
MODEL="baidu/ernie-5.5-flash-preview:free"
MAX_AGENT_STEPS=12
```

- `OPENROUTER_API_KEY` is required for the LLM agent.
- `GROQ_API_KEY` is required only if you want voice transcription (text chat works without it).

Optional: edit `user_info.json` to personalize your name and bio.

### 2. Install Dependencies (Local)

Run the provided setup script (installs `uv`, Python 3.13, `.venv`, and `requirements.txt`):

```bash
chmod +x setup.sh && ./setup.sh
```

### 3. Run the Application

```bash
source .venv/bin/activate
streamlit run app.py
```

Open `http://localhost:8501` in your browser.

---

## Documentation

Full guides on setup, configuration, voice usage, tools, and Docker are available in [`docs/`](docs/README.md):

- [Documentation Index](docs/README.md)
- [Getting Started](docs/getting-started.md)
- [Configuration Guide](docs/configuration.md)
- [Using Kayo & Voice Features](docs/usage-and-voice.md)
- [Tools & Architecture](docs/tools-and-architecture.md)
- [Docker & Deployment Guide](docs/docker.md)

> **Note on Docker Compose:** The existing `docker-compose.yml` still references removed legacy services (`src.runner.server` and `./models` for Vosk) and will not start as-is. See the [Docker & Deployment Guide](docs/docker.md) for details and a working single-service configuration.

---

## Running Tests

Run the unit test suite:

```bash
./.venv/bin/python -m unittest discover -s tests -v
```

*(Note: `test_configs_returns_copy` in `tests/test_config.py` assumes `OPENROUTER_API_KEY` is unset in the environment when `.env` is not overriding it.)*
