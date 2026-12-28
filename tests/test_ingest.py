import shutil

import pymupdf
import pytest

from app.db import database as db
from app.ingestion.pipeline import ingest_pdf


def make_pdf(path, *page_texts):
    with pymupdf.open() as doc:
        for text in page_texts:
            page = doc.new_page()
            if text:
                page.insert_text((72, 72), text)
        doc.save(path)
    return path


def count(conn, table):
    cur = conn.cursor()
    cur.execute(f"SELECT COUNT(*) FROM {table}")
    return cur.fetchone()[0]


def test_same_content_is_stored_once_even_if_renamed(conn, tmp_path):
    original = make_pdf(tmp_path / "a.pdf", "hello", "world")
    renamed = shutil.copy(original, tmp_path / "b.pdf")
    first_id, first_created = ingest_pdf(conn, original)
    second_id, second_created = ingest_pdf(conn, renamed)
    assert (first_created, second_created) == (True, False)
    assert first_id == second_id
    assert (count(conn, "documents"), count(conn, "chunks")) == (1, 2)


def test_deleting_a_document_deletes_its_chunks(conn, tmp_path):
    document_id, _ = ingest_pdf(conn, make_pdf(tmp_path / "a.pdf", "hello"))
    db.delete_document(conn, document_id)
    assert (count(conn, "documents"), count(conn, "chunks")) == (0, 0)


def test_pdf_without_text_is_rejected(conn, tmp_path):
    with pytest.raises(ValueError, match="No extractable text"):
        ingest_pdf(conn, make_pdf(tmp_path / "blank.pdf", ""))
    assert count(conn, "documents") == 0
