import httpx
import pytest
from core.llm import call_agent, ProviderError
from core.schemas import Plan


def test_groq_structured_chain(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "fake-test-key")
    def http_post(url, headers, json, timeout):
        assert url == "https://api.groq.com/openai/v1/chat/completions"
        assert headers["Authorization"] == "Bearer fake-test-key"
        assert json["response_format"] == {"type": "json_object"}
        assert "simulate" in json["messages"][-1]["content"]
        request = httpx.Request("POST", url)
        return httpx.Response(200, request=request, json={"choices": [{"message": {
            "content": '{"objective":"test","steps":["one","two"]}'}}]})
    monkeypatch.setattr("core.llm.httpx.post", http_post)
    result = call_agent("Plan", "simulate", Plan)
    assert result.steps == ["one", "two"]


def test_provider_error_does_not_leak_key(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "fake-test-key")
    def http_post(url, **kwargs):
        return httpx.Response(429, request=httpx.Request("POST", url), text="fake-test-key")
    monkeypatch.setattr("core.llm.httpx.post", http_post)
    with pytest.raises(ProviderError, match="HTTP 429") as exc:
        call_agent("Plan", "test", Plan)
    assert "fake-test-key" not in str(exc.value)
