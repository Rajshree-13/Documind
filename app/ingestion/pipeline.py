import hashlib
from pathlib import Path

from app.db import database as db
from app.ingestion.chunker import chunk_pages
from app.ingestion.pdf_loader import load_pdf


def ingest_pdf(conn, path, doc_type="general"):
    """Return (document_id, created). created is False if the content was already stored."""
    path = Path(path)
    content_hash = hashlib.sha256(path.read_bytes()).hexdigest()

    existing = db.find_document(conn, content_hash)
    if existing is not None:
        return existing, False

    pages, num_pages = load_pdf(path)
    if not pages:
        raise ValueError(f"No extractable text in {path.name} (scanned PDF?)")

    document_id = db.insert_document(conn, content_hash, path.name, doc_type, num_pages)
    if document_id is None:  # another process stored it since we checked
        return db.find_document(conn, content_hash), False
    db.insert_chunks(conn, document_id, chunk_pages(pages))
    return document_id, True
