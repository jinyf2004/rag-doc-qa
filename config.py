"""Shared configuration for the RAG document Q&A app."""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent
load_dotenv(ROOT / ".env")
DOCS_DIR = ROOT / "docs"
DATA_DIR = ROOT / "data"
INDEX_PATH = DATA_DIR / "index.joblib"
TEMPLATES_DIR = ROOT / "templates"

CHUNK_SIZE = 600
CHUNK_OVERLAP = 100
TOP_K = 4
MIN_SCORE = 0.05

# LLM provider: "openai" (any OpenAI-compatible endpoint) or "extractive" (offline fallback)
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai" if os.getenv("LLM_API_KEY") else "extractive")
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "https://api.deepseek.com/v1")
LLM_API_KEY = os.getenv("LLM_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "deepseek-chat")
LLM_TIMEOUT = int(os.getenv("LLM_TIMEOUT", "60"))
