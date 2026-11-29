# Getting Started

This guide covers installing and running **Agentic Kayo** locally on Linux or macOS (or WSL2 on Windows).

---

## Prerequisites

- **Python 3.12 or higher** (project metadata specifies `requires-python = ">=3.12"`; `setup.sh` installs Python **3.13** via `uv`).
- **Internet connection** for:
  - OpenRouter LLM API calls (`OPENROUTER_API_KEY`)
  - Groq Whisper speech-to-text (`GROQ_API_KEY`, optional if you only use text chat)
  - Edge TTS voice responses (`edge-tts`)
  - Web, Wikipedia, and arXiv search tools
- **Microphone** (optional, for browser voice recording in Streamlit).

---

## 1. Clone and Configure

```bash
git clone <your-repo-url>
cd agentic-kayo
cp .env.example .env
```

Open `.env` and set at least `OPENROUTER_API_KEY` (and `GROQ_API_KEY` for voice input). See the [Configuration Guide](configuration.md) for details on every option.

---

## 2. Install Dependencies

### Option A: Automated Setup (`setup.sh`)

`setup.sh` installs `uv` (if not already installed), provisions Python 3.13, creates `.venv`, and installs all packages from `requirements.txt`:

```bash
chmod +x setup.sh
./setup.sh
```

### Option B: Manual Setup with `uv` or `pip`

Using `uv`:

```bash
uv python install 3.13
uv venv --python 3.13 .venv
uv pip install -r requirements.txt --python .venv/bin/python
```

Or using standard Python `venv` + `pip` (Python >= 3.12):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

---

## 3. Launch the App

Activate the virtual environment and start Streamlit:

```bash
source .venv/bin/activate
streamlit run app.py
```

By default, Streamlit serves the interface at `http://localhost:8501`.

If you want to bind to all network interfaces or choose a custom port:

```bash
streamlit run app.py --server.address=0.0.0.0 --server.port=8501
```

---

## 4. Running Unit Tests

Run the test suite in `tests/`:

```bash
./.venv/bin/python -m unittest discover -s tests -v
```

> **Note:** `tests/test_config.py::TestConfigLoader::test_configs_returns_copy` asserts that `get_configs()["api_key"]` is empty (`""`) by default. Because `src/config_loader.py` calls `load_dotenv()` on import, this test will fail if `OPENROUTER_API_KEY` is populated in your local `.env` file.
