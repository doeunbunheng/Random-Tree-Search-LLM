"""LLM transport layer for the project (Module 01 — DOEUN BUNHENG).

``OllamaClient`` talks to a local Ollama server over its HTTP API and counts
requests. ``MockLLMClient`` is a deterministic offline stand-in for tests,
notebooks, and the UI prototype. Both satisfy the ``LLMClient`` protocol.
"""

from __future__ import annotations

from typing import Any, Protocol, Sequence, runtime_checkable

import requests

DEFAULT_BASE_URL = "http://localhost:11434"
DEFAULT_MODEL = "qwen2.5:3b"


class LLMError(RuntimeError):
    """Raised when the LLM backend cannot be reached or returns an error."""


@runtime_checkable
class LLMClient(Protocol):
    """Minimal interface every LLM backend must provide."""

    @property
    def call_count(self) -> int:
        """Number of LLM requests issued so far."""

    def generate(self, prompt: str, *, system: str | None = None) -> str:
        """Return the model's text response for ``prompt``."""


class OllamaClient:
    """Synchronous client for a local Ollama server (``/api/chat``)."""

    def __init__(
        self,
        model: str = DEFAULT_MODEL,
        base_url: str = DEFAULT_BASE_URL,
        temperature: float = 0.7,
        seed: int | None = None,
        timeout: int = 120,
    ) -> None:
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.temperature = temperature
        self.seed = seed
        self.timeout = timeout
        self._call_count = 0

    @property
    def call_count(self) -> int:
        return self._call_count

    def is_available(self) -> bool:
        """Return True when the Ollama server responds to ``/api/tags``."""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
        except requests.RequestException:
            return False
        return response.ok

    def list_models(self) -> list[str]:
        """Return the names of the models installed on the Ollama server."""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=10)
        except requests.RequestException as exc:
            raise LLMError(f"Could not reach Ollama at {self.base_url}: {exc}") from exc
        if not response.ok:
            raise LLMError(
                f"Ollama returned HTTP {response.status_code}: {response.text[:300]}"
            )
        try:
            return [item["name"] for item in response.json().get("models", [])]
        except (KeyError, TypeError, ValueError) as exc:
            raise LLMError("Unexpected response format from Ollama /api/tags") from exc

    def generate(self, prompt: str, *, system: str | None = None) -> str:
        """Send one chat request to Ollama and return the assistant's text."""
        messages: list[dict[str, str]] = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        options: dict[str, Any] = {"temperature": self.temperature}
        if self.seed is not None:
            options["seed"] = self.seed

        payload: dict[str, Any] = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": options,
        }

        self._call_count += 1
        try:
            response = requests.post(
                f"{self.base_url}/api/chat", json=payload, timeout=self.timeout
            )
        except requests.RequestException as exc:
            raise LLMError(
                f"Could not reach Ollama at {self.base_url}: {exc}"
            ) from exc
        if not response.ok:
            raise LLMError(
                f"Ollama returned HTTP {response.status_code}: {response.text[:300]}"
            )
        try:
            content = response.json()["message"]["content"]
        except (KeyError, TypeError, ValueError) as exc:
            raise LLMError("Unexpected response format from Ollama /api/chat") from exc
        return str(content)


class MockLLMClient:
    """Deterministic offline LLM stand-in for tests and the mock UI.

    Responses are returned from ``responses`` in order; once exhausted (or if
    none were given), ``default`` is returned for every call.
    """

    DEFAULT_RESPONSE = "1. Step one\n2. Step two\n3. Step three"

    def __init__(
        self,
        responses: Sequence[str] | None = None,
        default: str = DEFAULT_RESPONSE,
    ) -> None:
        self._responses = list(responses or [])
        self._default = default
        self._call_count = 0
        self.prompts: list[str] = []

    @property
    def call_count(self) -> int:
        return self._call_count

    def generate(self, prompt: str, *, system: str | None = None) -> str:
        self._call_count += 1
        self.prompts.append(prompt)
        if self._responses:
            return self._responses.pop(0)
        return self._default
