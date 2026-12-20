import requests

from llm import ExtractiveLLM, OpenAICompatibleLLM, ask, build_prompt

CHUNKS = [
    {"source": "a.md", "chunk_id": 0, "text": "Rate limit is 30 requests per minute on Free.", "score": 0.9},
    {"source": "b.md", "chunk_id": 0, "text": "Retry with exponential backoff on HTTP 429.", "score": 0.5},
]


class FakeResponse:
    ok = True

    def raise_for_status(self):
        return None

    def json(self):
        return {"choices": [{"message": {"content": "30 requests per minute on Free [1]."}}]}


class FakeIndex:
    def search(self, query, top_k=4, min_score=0.05):
        return CHUNKS[:top_k]


def test_build_prompt_numbers_context():
    system_prompt, user_prompt = build_prompt("What is the rate limit?", CHUNKS)
    assert "strictly from the provided context" in system_prompt
    assert "[1] (a.md)" in user_prompt
    assert "[2] (b.md)" in user_prompt
    assert "Question: What is the rate limit?" in user_prompt


def test_extractive_llm_without_chunks():
    answer = ExtractiveLLM().answer("q", [])
    assert "could not find" in answer.lower()


def test_extractive_llm_lists_passages():
    answer = ExtractiveLLM().answer("q", CHUNKS)
    assert "[1]" in answer and "429" in answer


def test_openai_compatible_llm_builds_request_and_parses(monkeypatch):
    captured = {}

    def fake_post(url, headers=None, json=None, timeout=None):
        captured.update({"url": url, "headers": headers, "payload": json})
        return FakeResponse()

    monkeypatch.setattr(requests, "post", fake_post)
    llm = OpenAICompatibleLLM(
        base_url="https://api.deepseek.com/v1", api_key="test-key",
        model="deepseek-chat", timeout=10)
    answer = llm.answer("What is the rate limit?", CHUNKS)
    assert answer == "30 requests per minute on Free [1]."
    assert captured["url"] == "https://api.deepseek.com/v1/chat/completions"
    assert captured["headers"]["Authorization"] == "Bearer test-key"
    assert captured["payload"]["model"] == "deepseek-chat"
    assert captured["payload"]["messages"][0]["role"] == "system"


def test_openai_compatible_llm_falls_back_on_error(monkeypatch):
    def failing_post(*args, **kwargs):
        raise requests.ConnectionError("network down")

    monkeypatch.setattr(requests, "post", failing_post)
    llm = OpenAICompatibleLLM(base_url="http://x", api_key="k", model="m", timeout=1)
    answer = llm.answer("q", CHUNKS)
    assert "LLM unavailable" in answer
    assert "Rate limit is 30 requests" in answer


def test_ask_returns_answer_and_sources():
    result = ask("rate limit?", FakeIndex(), provider=ExtractiveLLM())
    assert result["provider"] == "extractive (no LLM key configured)"
    assert len(result["sources"]) == 2
    assert result["sources"][0]["source"] == "a.md"
