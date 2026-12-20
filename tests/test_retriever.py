from retriever import TfidfIndex

CHUNKS = [
    {"source": "billing.md", "chunk_id": 0,
     "text": "Refunds are issued within 30 days of the charge to the original payment method."},
    {"source": "api.md", "chunk_id": 0,
     "text": "The API key starts with acme_ and can be rotated in the dashboard."},
    {"source": "webhooks.md", "chunk_id": 0,
     "text": "Failed webhook deliveries are retried three times with exponential backoff."},
]


def test_search_returns_best_matching_chunk_first():
    index = TfidfIndex(CHUNKS)
    results = index.search("how many times are webhooks retried", top_k=2)
    assert results[0]["source"] == "webhooks.md"
    assert results[0]["score"] > 0


def test_search_empty_query_returns_nothing():
    index = TfidfIndex(CHUNKS)
    assert index.search("") == []


def test_search_respects_min_score():
    index = TfidfIndex(CHUNKS)
    assert index.search("completely unrelated zebra xylophone", min_score=0.5) == []


def test_save_and_load_roundtrip(tmp_path):
    index = TfidfIndex(CHUNKS)
    path = tmp_path / "index.joblib"
    index.save(path)
    loaded = TfidfIndex.load(path)
    assert loaded.search("how are refunds issued")[0]["source"] == "billing.md"
