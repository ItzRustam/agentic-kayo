"""Combination of tools and LLM from factory, TL;DR Building Agent"""

from __future__ import annotations

import json
import logging
import time
from langchain_core.messages import HumanMessage, ToolMessage
from langchain_core.exceptions import ModelRateLimitError
from openrouter.errors import (
    OpenRouterDefaultError,
    ProviderOverloadedResponseError,
    ServiceUnavailableResponseError,
    TooManyRequestsResponseError,
)

from src.llm import get_model
from src.tools import (
    web_search,
    search_arxiv,
    search_wikipedia,
    open_website,
    run_command,
    calculate,
    update_user_info,
    TOOLS_BOARD
)
from src.agent.prompts import system_prompt
from src.config_loader import get_configs

logger = logging.getLogger(__name__)

MAX_TOOL_CALL = int(get_configs()["max_agent_steps"])
FALLBACK_FREE_MODEL = "openrouter/free"
_RATE_LIMIT_ERRORS = (
    ModelRateLimitError,
    TooManyRequestsResponseError,
    ProviderOverloadedResponseError,
    ServiceUnavailableResponseError,
)


def _format_provider_error(exc: Exception) -> str:
    """Extract readable upstream provider details from OpenRouter exceptions."""
    status_code = getattr(exc, "status_code", None)
    body = getattr(exc, "body", None)

    if isinstance(body, str) and body.strip():
        try:
            payload = json.loads(body)
            err = payload.get("error", {}) if isinstance(payload, dict) else {}
            meta = err.get("metadata", {}) if isinstance(err, dict) else {}
            code = err.get("code") or status_code
            provider = meta.get("provider_name")
            raw_msg = meta.get("raw") or err.get("message")

            parts = []
            if code:
                parts.append(f"HTTP {code}")
            if provider:
                parts.append(f"Provider: {provider}")
            header = f" ({', '.join(parts)})" if parts else ""

            if raw_msg:
                return f"Error{header}: {raw_msg}"
        except Exception:
            pass

    return f"Error: {str(exc)}"


def create_kayo(model_name: str | None = None):
    """Function to create Agent (Combined with Imported tools)"""
    llm = get_model(model_name=model_name)

    tools = [
        web_search,
        search_wikipedia,
        search_arxiv,
        open_website,
        run_command,
        calculate,
        update_user_info
    ]

    agent = llm.bind_tools(tools=tools)

    return agent


def _invoke_with_retry_and_fallback(kayo, message: list, configured_model: str):
    """Invoke the agent, retrying briefly or falling back to openrouter/free on upstream 429/503."""
    try:
        return kayo, kayo.invoke(message)
    except _RATE_LIMIT_ERRORS as exc:
        logger.warning("Model '%s' hit provider limit/error: %s", configured_model, _format_provider_error(exc))

        # Wait briefly (respecting Retry-After if small) and retry once
        time.sleep(1.5)
        try:
            return kayo, kayo.invoke(message)
        except _RATE_LIMIT_ERRORS:
            # If using a specific :free model that is capacity-exhausted, fall back to openrouter/free router
            if configured_model != FALLBACK_FREE_MODEL and configured_model.endswith(":free"):
                logger.info("Falling back from '%s' to '%s'.", configured_model, FALLBACK_FREE_MODEL)
                fallback_kayo = create_kayo(model_name=FALLBACK_FREE_MODEL)
                return fallback_kayo, fallback_kayo.invoke(message)
            raise


def run_kayo(query: str | None = None) -> str:
    """Run Kayo
    Function to invoke Kayo for response on given `query`
    """

    if not query or not query.strip():
        return "Query can't be None or Empty"

    # Message History will only last for given query to save memory
    message = []  # Always be reinitialized on each query as input

    message.append(system_prompt)
    message.append(HumanMessage(content=query))

    configured_model = get_configs()["model"]
    kayo = create_kayo()

    # ReAct Work
    try:
        kayo, result = _invoke_with_retry_and_fallback(kayo, message, configured_model)
        message.append(result)

        tool_calls = 0

        while result.tool_calls:

            if tool_calls >= MAX_TOOL_CALL:
                return (
                    "Okay, I've done enough digging for now. "
                    "I'm hitting my tool limit—let's try a smaller request."
                )

            # Multi-tool calling
            for tool_info in result.tool_calls:

                if tool_calls >= MAX_TOOL_CALL:
                    return (
                        "Okay, I've done enough digging for now. "
                        "I'm hitting my tool limit—let's try a smaller request."
                    )

                chosen_tool = TOOLS_BOARD[tool_info["name"]]

                try:
                    tool_result = chosen_tool.invoke(tool_info["args"])

                except Exception as E:
                    tool_result = f"Tool execution failed: {str(E)}"

                tool_result = ToolMessage(
                    content=str(tool_result),
                    tool_call_id=tool_info["id"]
                )

                message.append(tool_result)

                tool_calls += 1

            # Let the model process all tool results
            kayo, result = _invoke_with_retry_and_fallback(kayo, message, configured_model)
            message.append(result)

        return result.content

    except _RATE_LIMIT_ERRORS as RLE:
        return f"{_format_provider_error(RLE)} Please retry shortly or switch MODEL in .env."

    except OpenRouterDefaultError as ORE:
        return _format_provider_error(ORE)

    except Exception as E:
        return _format_provider_error(E)
