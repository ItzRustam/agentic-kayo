"""Unit tests for orchestrator error handling and rate-limit fallback."""

import json
import os
import sys
import unittest
from unittest.mock import MagicMock, patch

sys.path.append(os.path.dirname(os.path.abspath(__file__)) + "/../src")

from langchain_core.messages import AIMessage
from openrouter.errors import TooManyRequestsResponseError

from src.agent.orchestrator import _format_provider_error, run_kayo


def _make_rate_limit_error(raw_msg: str = "particle-ai/particle-1:free is temporarily rate-limited upstream.") -> TooManyRequestsResponseError:
    err = MagicMock(spec=TooManyRequestsResponseError)
    err.status_code = 429
    err.body = json.dumps({
        "error": {
            "message": "Provider returned error",
            "code": 429,
            "metadata": {
                "raw": raw_msg,
                "provider_name": "Particle AI",
            },
        }
    })
    err.__str__ = lambda self: "Provider returned error"
    return err


class FakeRateLimitError(TooManyRequestsResponseError):
    def __init__(self, body: str):
        Exception.__init__(self, "Provider returned error")
        self.status_code = 429
        self.body = body


class TestOrchestratorErrorHandling(unittest.TestCase):
    def test_format_provider_error_extracts_metadata(self):
        body = json.dumps({
            "error": {
                "message": "Provider returned error",
                "code": 429,
                "metadata": {
                    "raw": "particle-ai/particle-1:free is temporarily rate-limited upstream.",
                    "provider_name": "Particle AI",
                },
            }
        })
        exc = FakeRateLimitError(body)
        formatted = _format_provider_error(exc)
        self.assertIn("HTTP 429", formatted)
        self.assertIn("Particle AI", formatted)
        self.assertIn("temporarily rate-limited upstream", formatted)

    @patch("src.agent.orchestrator.time.sleep")
    @patch("src.agent.orchestrator.get_configs")
    @patch("src.agent.orchestrator.create_kayo")
    def test_run_kayo_falls_back_on_free_model_rate_limit(self, mock_create_kayo, mock_get_configs, mock_sleep):
        mock_get_configs.return_value = {"model": "particle-ai/particle-1:free", "max_agent_steps": 12}

        body = json.dumps({
            "error": {
                "message": "Provider returned error",
                "code": 429,
                "metadata": {"raw": "rate-limited upstream", "provider_name": "Particle AI"},
            }
        })
        rate_err = FakeRateLimitError(body)

        primary_agent = MagicMock()
        primary_agent.invoke.side_effect = rate_err

        fallback_agent = MagicMock()
        fallback_agent.invoke.return_value = AIMessage(content="Hello from fallback!")

        mock_create_kayo.side_effect = [primary_agent, fallback_agent]

        response = run_kayo("hello")
        self.assertEqual(response, "Hello from fallback!")
        mock_create_kayo.assert_any_call(model_name="openrouter/free")


if __name__ == "__main__":
    unittest.main()
