# Doc Q&A — RAG Document Assistant

A retrieval-augmented generation (RAG) web app in Python: put Markdown, TXT
or PDF files in `docs/`, ask questions in a browser UI, and get answers
grounded in your documents with numbered source citations.

> Personal project (portfolio demo). Ships with a sample corpus of 7 documents
> (the fictional "Acme Cloud" product docs).

## How it works

```
docs/*.md|txt|pdf
      │
      ▼
  ingest.py      load → chunk (600 chars, 100 overlap, word boundaries)
      │          → TF-IDF matrix (scikit-learn) → data/index.joblib
      ▼
  retriever.py   cosine similarity → top-4 chunks (min score threshold)
      │
      ▼
  llm.py         grounded prompt with numbered context [1][2][3]…
      │          → LLM answer citing sources
      │          → ExtractiveLLM fallback if no API key is set
      ▼
  app.py         FastAPI: GET /  (chat UI) · POST /ask · GET /status
```

## Features

- **Grounded answers with citations** — every answer refers to numbered
  passages; the model is instructed to say "I could not find this
  information" instead of guessing.
- **Any OpenAI-compatible LLM** — DeepSeek, Qwen (DashScope), SiliconFlow,
  Ollama, vLLM, OpenAI… configured by environment variables only.
- **Zero-setup fallback** — without an API key the app still runs in
  *extractive* mode, returning the most relevant passages.
- **Web UI + CLI** — a minimal single-page chat interface and a one-line
  `ask.py` CLI.
- **PDF support** — PDFs are read with `pypdf`.
- **15 offline unit tests** — chunking, retrieval, prompt building, provider
  request/response and error fallback.

## Quickstart

```bash
python -m venv .venv
.venv\Scripts\activate        # Windows
pip install -r requirements.txt

python ask.py "How many times are failed webhooks retried?"

uvicorn app:app --port 8000   # open http://127.0.0.1:8000
```

The index is built automatically on first use from `docs/`. To rebuild after
changing documents:

```bash
python ingest.py
```

## Connect an LLM (optional)

Set environment variables before starting the app, or put them in a `.env`
file in the project root (loaded automatically, ignored by git):

| Variable | Example | Notes |
|---|---|---|
| `LLM_API_KEY` | `sk-…` | Enables LLM answers |
| `LLM_BASE_URL` | `https://api.deepseek.com/v1` | Any OpenAI-compatible `/chat/completions` endpoint |
| `LLM_MODEL` | `deepseek-chat` | Model name for the endpoint |
| `LLM_PROVIDER` | `openai` \| `extractive` | Defaults to `openai` when a key is set |

Examples of compatible endpoints:

- DeepSeek: `https://api.deepseek.com/v1` · `deepseek-chat`
- SiliconFlow: `https://api.siliconflow.cn/v1` · `Qwen/Qwen2.5-7B-Instruct`
- Ollama (local): `http://localhost:11434/v1` · `llama3.1`

## Example — with an LLM configured (DeepSeek)

```
Q: How many times are failed webhooks retried?

A (openai-compatible):
Failed webhooks are retried 3 times with exponential backoff (after 1, 5, and 25 minutes) [1][2].

Q: What is the capital of France?

A (openai-compatible):
I could not find this information in the documents.
```

## Example — extractive mode (no key needed)

```
Q: How many times are failed webhooks retried?

A (extractive (no LLM key configured)):
Most relevant passages:

[1] ... Failed webhook deliveries are retried three times with
exponential backoff (1, 5 and 25 minutes) ...

Sources:
  [1] 04-troubleshooting.md (score 0.2245)
  [2] 05-integrations.md (score 0.1985)
```

## API

| Method | Path | Description |
|---|---|---|
| GET | `/` | Chat UI |
| GET | `/status` | Provider, documents, chunk count |
| POST | `/ask` | Body `{"question": "..."}` → `{question, answer, sources, provider}` |

## Project structure

```
02-rag-doc-qa/
├── config.py           # paths, chunking and LLM settings (env-driven)
├── ingest.py           # load → chunk → build TF-IDF index
├── retriever.py        # TfidfIndex: search / save / load
├── llm.py              # prompt builder, OpenAI-compatible + extractive providers
├── ask.py              # CLI question answering
├── app.py              # FastAPI app
├── templates/index.html
├── docs/               # sample corpus (7 markdown files)
└── tests/              # 15 pytest tests, no network required
```

## Design notes & limitations

- **Retrieval is TF-IDF by default** — zero downloads, fully offline and
  reproducible. For production use, swap `retriever.py`'s vectorizer for
  real embeddings (e.g. `sentence-transformers` or an embeddings API);
  the rest of the pipeline is unchanged.
- **Failures degrade gracefully** — an LLM network error returns the
  retrieved passages instead of a blank error.
- **Tests never touch the network** — the HTTP client is mocked with
  `monkeypatch`.
