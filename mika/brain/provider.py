"""Provider interface and local Ollama chat implementation."""
from __future__ import annotations
import json
from typing import Protocol
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from mika.brain.models import ChatMessage
from mika.core.config import LLMSettings

class LLMError(RuntimeError):
    """Raised when a language-model request fails or returns invalid data."""

class LLMClient(Protocol):
    """Provider-independent language-model interface."""
    def chat(self, messages: list[ChatMessage]) -> str:
        """Return an assistant response."""

class OllamaClient:
    """Synchronous client for the Ollama /api/chat endpoint."""
    def __init__(self, settings: LLMSettings) -> None:
        if settings.provider != "ollama":
            raise ValueError(f"Unsupported LLM provider: {settings.provider}")
        self._settings = settings

    def chat(self, messages: list[ChatMessage]) -> str:
        """Send a non-streaming chat request to Ollama."""
        if not messages:
            raise ValueError("At least one chat message is required.")
        payload = {
            "model": self._settings.model,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "stream": False,
        }
        request = Request(
            f"{self._settings.base_url}/api/chat",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json", "Accept": "application/json"},
            method="POST",
        )
        try:
            with urlopen(request, timeout=self._settings.request_timeout_seconds) as response:
                result = json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:500]
            raise LLMError(f"Ollama returned HTTP {exc.code}: {detail}") from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise LLMError(f"Could not reach Ollama at {self._settings.base_url}: {exc}") from exc
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise LLMError("Ollama returned invalid JSON.") from exc
        try:
            content = result["message"]["content"]
        except (KeyError, TypeError) as exc:
            raise LLMError("Ollama response did not contain message.content.") from exc
        if not isinstance(content, str) or not content.strip():
            raise LLMError("Ollama returned an empty assistant response.")
        return content.strip()
