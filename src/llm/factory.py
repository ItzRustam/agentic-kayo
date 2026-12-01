"""Factory for creating primary conversational LLMs."""
from __future__ import annotations

from langchain_openrouter import ChatOpenRouter
from src.config_loader import get_configs


def get_model(model_name: str | None = None) -> ChatOpenRouter:
    """
    Initialize and return the conversational model.
    """
    cfg = get_configs()

    return ChatOpenRouter(
        model=model_name or cfg["model"],
        api_key=cfg["api_key"],
        temperature=0.3,
        max_retries=3,
    )
