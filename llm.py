"""Grounded answer generation over retrieved chunks."""
import logging

import requests

import config

log = logging.getLogger(__name__)

SYSTEM_PROMPT = (
    "You are a helpful assistant that answers questions strictly from the "
    "provided context. Cite sources with bracket numbers like [1]. "
    "If the context does not contain the answer, say: "
    "\"I could not find this information in the documents.\""
)


def build_prompt(question, chunks):
    """Return (system_prompt, user_prompt) with numbered context passages."""
    context = "\n\n".join(
        f"[{i}] ({chunk['source']}) {chunk['text']}"
        for i, chunk in enumerate(chunks, 1)
    )
    user_prompt = f"Context:\n{context}\n\nQuestion: {question}"
    return SYSTEM_PROMPT, user_prompt


def make_provider():
    """Pick the configured LLM provider, falling back to extractive mode."""
    if config.LLM_PROVIDER == "openai" and config.LLM_API_KEY:
        return OpenAICompatibleLLM()
    if config.LLM_PROVIDER == "openai":
        log.warning("LLM_PROVIDER=openai but LLM_API_KEY is empty; using extractive mode")
    return ExtractiveLLM()


class ExtractiveLLM:
    """Offline fallback: returns the retrieved passages without an LLM."""

    name = "extractive (no LLM key configured)"

    def answer(self, question, chunks):
        if not chunks:
            return "I could not find this information in the documents."
        passages = [f"[{i}] {chunk['text']}" for i, chunk in enumerate(chunks, 1)]
        return "Most relevant passages:\n\n" + "\n\n".join(passages)


class OpenAICompatibleLLM:
    """Calls any OpenAI-compatible /chat/completions endpoint (DeepSeek, Qwen, Ollama...)."""

    name = "openai-compatible"

    def __init__(self, base_url=None, api_key=None, model=None,
                 timeout=config.LLM_TIMEOUT):
        self.base_url = (base_url or config.LLM_BASE_URL).rstrip("/")
        self.api_key = api_key or config.LLM_API_KEY
        self.model = model or config.LLM_MODEL
        self.timeout = timeout

    def answer(self, question, chunks):
        system_prompt, user_prompt = build_prompt(question, chunks)
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.2,
        }
        headers = {"Authorization": f"Bearer {self.api_key}"}
        try:
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=headers, json=payload, timeout=self.timeout)
            response.raise_for_status()
            return response.json()["choices"][0]["message"]["content"].strip()
        except (requests.RequestException, KeyError, IndexError, ValueError) as exc:
            log.error("LLM call failed: %s", exc)
            fallback = ExtractiveLLM().answer(question, chunks)
            return f"[LLM unavailable: {exc}]\n\n{fallback}"


def ask(question, index, top_k=config.TOP_K, provider=None):
    """Retrieve chunks for the question and generate a cited answer."""
    chunks = index.search(question, top_k=top_k)
    provider = provider or make_provider()
    answer = provider.answer(question, chunks)
    sources = [
        {"source": c["source"], "score": c["score"], "text": c["text"]}
        for c in chunks
    ]
    return {
        "question": question,
        "answer": answer,
        "sources": sources,
        "provider": provider.name,
    }
