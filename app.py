"""FastAPI web app: ask questions against the indexed documents."""
import logging

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

import config
from ingest import build_index
from llm import ask, make_provider
from retriever import TfidfIndex

log = logging.getLogger(__name__)
app = FastAPI(title="Doc Q&A (RAG)", version="1.0.0")

_state = {"index": None}


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=1000)


def get_index():
    """Load the persisted index once; build it from docs/ on first use."""
    if _state["index"] is None:
        if config.INDEX_PATH.exists():
            _state["index"] = TfidfIndex.load(config.INDEX_PATH)
        else:
            _state["index"] = build_index()
    return _state["index"]


@app.get("/", response_class=HTMLResponse)
def home():
    return (config.TEMPLATES_DIR / "index.html").read_text(encoding="utf-8")


@app.get("/status")
def status():
    index = get_index()
    return {
        "provider": make_provider().name,
        "documents": sorted({c["source"] for c in index.chunks}),
        "chunks": len(index.chunks),
    }


@app.post("/ask")
def ask_question(req: AskRequest):
    question = req.question.strip()
    if not question:
        raise HTTPException(status_code=422, detail="Question must not be empty")
    try:
        return ask(question, get_index())
    except Exception as exc:
        log.exception("Failed to answer question")
        raise HTTPException(status_code=500, detail="Failed to answer the question") from exc
