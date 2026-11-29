# Tools & Architecture

This document explains how Agentic Kayo processes requests under the hood and what tools are currently active.

---

## Execution Flow

1. **UI Layer (`src/ui/interface.py`)**: Accepts text input or Groq-transcribed voice input and calls `run_kayo(clean_text)`.
2. **Agent Orchestrator (`src/agent/orchestrator.py`)**:
   - Builds the LLM via `create_kayo()`, which calls `get_model()` (`src/llm/factory.py`) and binds the tools list via `llm.bind_tools(tools=tools)`.
   - Initializes a per-query message list containing `system_prompt` (`src/agent/prompts.py`) and `HumanMessage(content=query)`.
   - Enters a bounded ReAct loop: while `result.tool_calls` is non-empty, executes each requested tool from `TOOLS_BOARD`, appends a `ToolMessage`, and re-invokes the model.
   - Stops and returns a friendly message if `tool_calls` reaches `MAX_AGENT_STEPS` (default `12`).
   - Catches `ModelRateLimitError` and unexpected exceptions and returns readable error messages to the UI.

---

## Registered Tools (`src/tools/`)

### Active Tools

| Tool | Source | Description |
| --- | --- | --- |
| `web_search` | `src/tools/research.py` | Queries DuckDuckGo (`ddgs`) and returns up to 5 results with title, URL, and snippet. |
| `search_wikipedia` | `src/tools/research.py` | Fetches a concise Wikipedia article summary and URL (`wikipediaapi`) in the requested language (default `"en"`). |
| `search_arxiv` | `src/tools/research.py` | Searches arXiv (`arxiv`) for up to 2 relevant papers and returns title, publication date, authors, abstract, and URL. |
| `open_website` | `src/tools/automation.py` | Calls Python's `webbrowser.open_new_tab(url)`. Note: runs on the host/container running the Python backend, not inside remote users' browsers. |
| `calculate` | `src/tools/utils.py` | Safe AST-based math evaluator supporting `+`, `-`, `*`, `/`, `//`, `%`, `**`, unary `+`/`-`, constants (`pi`, `e`, `tau`), and functions (`sqrt`, `abs`, `round`, `floor`, `ceil`, `sin`, `cos`, `tan`, `asin`, `acos`, `atan`, `log`, `log10`, `exp`, `factorial`, `gcd`, `lcm`, `min`, `max`). Limits expressions to 500 chars and exponents to `<= 1000`. |

### Disabled Tools (Bound but Guarded)

Two tools remain bound in `TOOLS_BOARD` for compatibility but immediately return a refusal string without performing side effects:

| Tool | Source | Behavior |
| --- | --- | --- |
| `run_command` | `src/tools/terminal.py` | Immediately returns `"System Refuse to run run_command tool, DON'T try again."` — shell execution is disabled. |
| `update_user_info` | `src/tools/utils.py` | Immediately returns `"System Refuse to run `update_user_info`, DON'T try again."` — persistent JSON writes from the agent are disabled. |

---

## Security & Safety Boundaries

- **No `eval()` / `exec()`**: `calculate` parses expressions with `ast.parse(..., mode="eval")` and evaluates only whitelisted AST nodes, operators, constants, and math functions.
- **No Shell Execution**: `run_command` is blocked before `subprocess.run` is ever reached.
- **No Agent File Writes**: `update_user_info` is blocked before opening `user_info.json`, and workspace file/code-runner tools from earlier prototypes have been removed.
- **Bounded Execution**: `MAX_AGENT_STEPS` prevents infinite tool-calling loops.
