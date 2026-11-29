# Configuration Guide

Agentic Kayo loads settings in `src/config_loader.py` from:

1. Environment variables (including values loaded from `.env` via `python-dotenv`).
2. **Streamlit Secrets** (`st.secrets`) as a fallback when running on Streamlit Community Cloud or with `.streamlit/secrets.toml`.
3. Built-in defaults when neither is set.

---

## Environment Variables

Copy `.env.example` to `.env` in the repository root:

```dotenv
OPENROUTER_API_KEY=
MODEL="baidu/ernie-5.5-flash-preview:free"
VOSK_MODEL_PATH=models/en-small
MAX_AGENT_STEPS=12
GROQ_API_KEY=
```

### Variable Reference

| Variable | Required | Default | Description |
| --- | --- | --- | --- |
| `OPENROUTER_API_KEY` | **Yes** | `""` | API key for [OpenRouter](https://openrouter.ai/) used by `ChatOpenRouter` in `src/llm/factory.py`. |
| `GROQ_API_KEY` | For voice input | `""` | API key for [Groq](https://console.groq.com/) used by `src/voices/stt.py` (`whisper-large-v3-turbo`). Text chat still works without it. |
| `MODEL` | No | `baidu/ernie-5.5-flash-preview:free` | Any tool-capable OpenRouter model ID (e.g., `google/gemini-2.5-flash`, `openai/gpt-4o-mini`, `anthropic/claude-3.5-sonnet`). |
| `MAX_AGENT_STEPS` | No | `12` | Maximum number of tool calls allowed per user query (`src/agent/orchestrator.py`). Non-integer values fall back to `12`. |
| `VOSK_MODEL_PATH` | Legacy (unused) | `models/en-small` | Still read by `get_configs()`, but **not used** by the active Groq Whisper STT module (`src/voices/stt.py`). |

> **Tip:** Because `run_kayo()` binds tools (`llm.bind_tools(tools=tools)`), choose an OpenRouter model via `MODEL` that supports tool/function calling.

---

## Streamlit Secrets (Optional)

If deploying on Streamlit Cloud or preferring `.streamlit/secrets.toml`, you can place the same keys there:

```toml
OPENROUTER_API_KEY = "sk-or-..."
GROQ_API_KEY = "gsk_..."
MODEL = "baidu/ernie-5.5-flash-preview:free"
MAX_AGENT_STEPS = "12"
```

Environment variables (`.env` or shell exports) take precedence over `st.secrets`.

---

## User Profile (`user_info.json`)

The file `user_info.json` in the project root stores basic profile details injected into Kayo's system prompt and displayed in the sidebar:

```json
{
  "name": "Rustam",
  "description": "Python developer interested in AI agents and automation."
}
```

- If `name` is empty or 2 characters or fewer, `load_user_info()` normalizes it to `"Unnamed"`.
- `src/agent/prompts.py` loads `user_info.json` when the module is imported, so restart the Streamlit app after editing `user_info.json` for prompt changes to take effect.
- The `update_user_info` tool is currently disabled at runtime, so edit `user_info.json` directly on disk when you want to change it.
