from ingest import build_chunks, chunk_text, load_documents


def test_chunk_text_empty():
    assert chunk_text("   ") == []


def test_chunk_text_short_text_single_chunk():
    assert chunk_text("hello world", chunk_size=100) == ["hello world"]


def test_chunk_text_splits_with_overlap():
    text = " ".join(f"word{i}" for i in range(40))
    chunks = chunk_text(text, chunk_size=60, overlap=20)
    assert len(chunks) > 1
    assert all(len(c) <= 60 for c in chunks)
    first_tail = chunks[0].split()[-2:]
    assert any(word in chunks[1].split() for word in first_tail)


def test_load_documents_reads_supported_and_skips_others(tmp_path):
    (tmp_path / "a.md").write_text("# Title\nSome content", encoding="utf-8")
    (tmp_path / "b.bin").write_bytes(b"\x00\x01")
    (tmp_path / "empty.txt").write_text("   ", encoding="utf-8")
    docs = load_documents(tmp_path)
    assert [d["source"] for d in docs] == ["a.md"]
    assert "Some content" in docs[0]["text"]


def test_build_chunks_numbers_chunks_per_document():
    docs = [{"source": "a.md", "text": "alpha beta gamma delta epsilon " * 20}]
    chunks = build_chunks(docs)
    assert [c["chunk_id"] for c in chunks] == list(range(len(chunks)))
    assert all(c["source"] == "a.md" for c in chunks)
