import os

import pytest

from src.llm_client import LLMClient, LLMError, MockLLMClient, OllamaClient


def test_mock_client_returns_queued_responses_and_counts_calls():
    client = MockLLMClient(responses=["first", "second"], default="fallback")
    assert client.call_count == 0
    assert client.generate("p1") == "first"
    assert client.generate("p2", system="sys") == "second"
    assert client.generate("p3") == "fallback"
    assert client.call_count == 3
    assert client.prompts == ["p1", "p2", "p3"]


def test_mock_client_satisfies_protocol():
    assert isinstance(MockLLMClient(), LLMClient)


def test_ollama_client_unavailable_returns_false():
    client = OllamaClient(base_url="http://127.0.0.1:9", timeout=1)
    assert client.is_available() is False


def test_ollama_generate_without_server_raises_llm_error():
    client = OllamaClient(base_url="http://127.0.0.1:9", timeout=1)
    with pytest.raises(LLMError):
        client.generate("hello")
    assert client.call_count == 1


@pytest.mark.skipif(
    os.environ.get("RUN_OLLAMA_TESTS") != "1",
    reason="set RUN_OLLAMA_TESTS=1 to call the local Ollama server",
)
def test_ollama_real_generation():
    client = OllamaClient(model="qwen2.5:3b", timeout=120)
    assert client.is_available()
    text = client.generate("Reply with the single word: ok")
    assert text.strip()
    assert client.call_count == 1
