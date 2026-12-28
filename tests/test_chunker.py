import pytest

from app.ingestion.chunker import chunk_pages, split_text


def test_pieces_fit_and_lose_no_words():
    words = [f"word{i}" for i in range(500)]
    pieces = split_text(" ".join(words), size=100, overlap=20)
    assert all(len(p) <= 100 for p in pieces)
    assert list(dict.fromkeys(" ".join(pieces).split())) == words


def test_neighbours_overlap():
    pieces = split_text(" ".join(f"word{i}" for i in range(100)), size=100, overlap=20)
    for left, right in zip(pieces, pieces[1:]):
        assert set(left.split()) & set(right.split())


def test_text_without_spaces_still_ends():
    assert all(len(p) <= 100 for p in split_text("x" * 1000, size=100, overlap=20))


def test_bad_overlap_is_rejected():
    with pytest.raises(ValueError):
        split_text("hello", size=100, overlap=150)


def test_chunks_keep_page_numbers():
    chunks = chunk_pages([{"page": 1, "text": "one"}, {"page": 3, "text": "three"}])
    assert [(c["page"], c["chunk_index"]) for c in chunks] == [(1, 0), (3, 1)]
