import os

import pytest

import src.llm_client as llm_client_module
from src.llm_client import LLMClient, LLMError, MockLLMClient, OllamaClient


class FakeResponse:
    def __init__(self, status_code=200, payload=None, text=""):
        self.status_code = status_code
        self._payload = payload
        self.text = text

    @property
    def ok(self):
        return 200 <= self.status_code < 300

    def json(self):
        if isinstance(self._payload, Exception):
            raise self._payload
        return self._payload


def test_mock_client_returns_queued_responses_and_counts_calls():
    client = MockLLMClient(responses=["first", "second"], default="fallback")
    assert client.call_count == 0
    assert client.generate("p1") == "first"
    assert client.generate("p2", system="sys") == "second"
    assert client.generate("p3") == "fallback"
    assert client.call_count == 3
    assert client.prompts == ["p1", "p2", "p3"]


def test_mock_client_uses_default_response():
    client = MockLLMClient()
    assert client.generate("anything") == MockLLMClient.DEFAULT_RESPONSE


def test_mock_client_satisfies_protocol():
    assert isinstance(MockLLMClient(), LLMClient)
    assert isinstance(OllamaClient(), LLMClient)


def test_ollama_generate_sends_expected_payload(monkeypatch):
    captured = {}

    def fake_post(url, **kwargs):
        captured["url"] = url
        captured.update(kwargs)
        return FakeResponse(200, {"message": {"content": "hello"}})

    monkeypatch.setattr(llm_client_module.requests, "post", fake_post)
    client = OllamaClient(
        model="m1",
        base_url="http://example.test:1234/",
        temperature=0.2,
        seed=7,
        timeout=30,
    )
    assert client.generate("prompt", system="sys") == "hello"
    assert captured["url"] == "http://example.test:1234/api/chat"
    assert captured["timeout"] == 30
    payload = captured["json"]
    assert payload["model"] == "m1"
    assert payload["stream"] is False
    assert payload["options"] == {"temperature": 0.2, "seed": 7}
    assert payload["messages"] == [
        {"role": "system", "content": "sys"},
        {"role": "user", "content": "prompt"},
    ]
    assert client.call_count == 1


def test_ollama_generate_without_system_or_seed(monkeypatch):
    captured = {}

    def fake_post(url, **kwargs):
        captured.update(kwargs)
        return FakeResponse(200, {"message": {"content": "ok"}})

    monkeypatch.setattr(llm_client_module.requests, "post", fake_post)
    client = OllamaClient(model="m2", temperature=0.7)
    assert client.generate("just the prompt") == "ok"
    payload = captured["json"]
    assert payload["messages"] == [{"role": "user", "content": "just the prompt"}]
    assert payload["options"] == {"temperature": 0.7}


def test_ollama_generate_http_error_raises_llm_error(monkeypatch):
    monkeypatch.setattr(
        llm_client_module.requests,
        "post",
        lambda *args, **kwargs: FakeResponse(500, {}, "server exploded"),
    )
    client = OllamaClient()
    with pytest.raises(LLMError, match="HTTP 500"):
        client.generate("hello")
    assert client.call_count == 1


def test_ollama_generate_connection_error_raises_llm_error(monkeypatch):
    def boom(*args, **kwargs):
        raise llm_client_module.requests.ConnectionError("connection refused")

    monkeypatch.setattr(llm_client_module.requests, "post", boom)
    with pytest.raises(LLMError, match="Could not reach Ollama"):
        OllamaClient().generate("hello")


def test_ollama_generate_unexpected_payload_raises_llm_error(monkeypatch):
    monkeypatch.setattr(
        llm_client_module.requests,
        "post",
        lambda *args, **kwargs: FakeResponse(200, {"unexpected": True}),
    )
    with pytest.raises(LLMError, match="Unexpected response format"):
        OllamaClient().generate("hello")


def test_list_models_parses_names(monkeypatch):
    monkeypatch.setattr(
        llm_client_module.requests,
        "get",
        lambda *args, **kwargs: FakeResponse(
            200, {"models": [{"name": "a:1b"}, {"name": "b:2b"}]}
        ),
    )
    assert OllamaClient().list_models() == ["a:1b", "b:2b"]


def test_list_models_http_error(monkeypatch):
    monkeypatch.setattr(
        llm_client_module.requests,
        "get",
        lambda *args, **kwargs: FakeResponse(503, {}, "unavailable"),
    )
    with pytest.raises(LLMError, match="HTTP 503"):
        OllamaClient().list_models()


def test_list_models_connection_error(monkeypatch):
    def boom(*args, **kwargs):
        raise llm_client_module.requests.ConnectionError("down")

    monkeypatch.setattr(llm_client_module.requests, "get", boom)
    with pytest.raises(LLMError, match="Could not reach Ollama"):
        OllamaClient().list_models()


def test_list_models_unexpected_payload(monkeypatch):
    monkeypatch.setattr(
        llm_client_module.requests,
        "get",
        lambda *args, **kwargs: FakeResponse(200, {"models": "wrong"}),
    )
    with pytest.raises(LLMError, match="Unexpected response format"):
        OllamaClient().list_models()


def test_is_available_true_and_false(monkeypatch):
    monkeypatch.setattr(
        llm_client_module.requests,
        "get",
        lambda *args, **kwargs: FakeResponse(200, {}),
    )
    client = OllamaClient()
    assert client.is_available() is True
    assert client.call_count == 0

    def boom(*args, **kwargs):
        raise llm_client_module.requests.RequestException("down")

    monkeypatch.setattr(llm_client_module.requests, "get", boom)
    assert client.is_available() is False
    assert client.call_count == 0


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
