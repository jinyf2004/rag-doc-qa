"""Load documents, split them into chunks and build the search index."""
import logging
from pathlib import Path

import config
from retriever import TfidfIndex

log = logging.getLogger(__name__)

SUPPORTED_SUFFIXES = {".md", ".txt", ".pdf"}


def load_documents(docs_dir):
    """Read every supported file in docs_dir. Returns [{"source": name, "text": text}]."""
    docs = []
    for path in sorted(Path(docs_dir).iterdir()):
        if path.suffix.lower() not in SUPPORTED_SUFFIXES:
            continue
        try:
            text = _read_file(path)
        except Exception as exc:
            log.warning("Skipping %s: %s", path.name, exc)
            continue
        if text.strip():
            docs.append({"source": path.name, "text": text})
    return docs


def _read_file(path):
    if path.suffix.lower() == ".pdf":
        from pypdf import PdfReader
        reader = PdfReader(str(path))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    return path.read_text(encoding="utf-8")


def chunk_text(text, chunk_size=config.CHUNK_SIZE, overlap=config.CHUNK_OVERLAP):
    """Split text into overlapping chunks that break on word boundaries."""
    words = text.split()
    chunks = []
    start = 0
    while start < len(words):
        end, size = start, 0
        while end < len(words) and (size == 0 or size + len(words[end]) + 1 <= chunk_size):
            size += len(words[end]) + 1
            end += 1
        chunks.append(" ".join(words[start:end]))
        if end >= len(words):
            break
        start = _overlap_start(words, start, end, overlap)
    return chunks


def _overlap_start(words, start, end, overlap):
    """Step back from end while the tail still fits in the overlap budget."""
    back, back_size = end, 0
    while back > start + 1 and back_size + len(words[back - 1]) + 1 <= overlap:
        back -= 1
        back_size += len(words[back]) + 1
    return back if back > start else end


def build_chunks(documents):
    """Turn documents into [{"source", "chunk_id", "text"}] entries."""
    chunks = []
    for doc in documents:
        for i, text in enumerate(chunk_text(doc["text"])):
            chunks.append({"source": doc["source"], "chunk_id": i, "text": text})
    return chunks


def build_index(docs_dir=config.DOCS_DIR, index_path=config.INDEX_PATH):
    """Read docs, chunk them, build and persist the TF-IDF index."""
    documents = load_documents(docs_dir)
    if not documents:
        raise RuntimeError(f"No supported documents found in {docs_dir}")
    index = TfidfIndex(build_chunks(documents))
    index_path.parent.mkdir(parents=True, exist_ok=True)
    index.save(index_path)
    log.info("Indexed %d documents -> %d chunks -> %s",
             len(documents), len(index.chunks), index_path)
    return index


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    build_index()
