"""Postgres access. Functions take an open connection and never commit:
the caller's get_conn() block is the transaction."""
from contextlib import contextmanager
from pathlib import Path

import pg8000.dbapi

from app import config

SCHEMA_PATH = Path(__file__).parent / "schema.sql"


@contextmanager
def get_conn():
    """Commit if the block succeeds, roll everything back if it raises."""
    if not config.DB_PASSWORD:
        raise RuntimeError("POSTGRES_PASSWORD is not set. Add it to .env")
    conn = pg8000.dbapi.connect(
        host=config.DB_HOST,
        port=config.DB_PORT,
        user=config.DB_USER,
        database=config.DB_NAME,
        password=config.DB_PASSWORD,
    )
    try:
        yield conn
        conn.commit()
    except BaseException:
        conn.rollback()
        raise
    finally:
        conn.close()


def _rows(cur):
    names = [col[0] for col in cur.description]
    return [dict(zip(names, row)) for row in cur.fetchall()]


def init_db(conn):
    cur = conn.cursor()
    for statement in SCHEMA_PATH.read_text(encoding="utf-8").split(";"):
        if statement.strip():
            cur.execute(statement)


def insert_document(conn, content_hash, filename, doc_type, num_pages):
    """Return the new id, or None if a file with this content already exists."""
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO documents (content_hash, filename, doc_type, num_pages) "
        "VALUES (%s, %s, %s, %s) ON CONFLICT (content_hash) DO NOTHING RETURNING id",
        (content_hash, filename, doc_type, num_pages),
    )
    row = cur.fetchone()
    return row[0] if row else None


def find_document(conn, content_hash):
    cur = conn.cursor()
    cur.execute("SELECT id FROM documents WHERE content_hash = %s", (content_hash,))
    row = cur.fetchone()
    return row[0] if row else None


def insert_chunks(conn, document_id, chunks):
    """chunks: list of dicts with page, chunk_index, text."""
    conn.cursor().executemany(
        "INSERT INTO chunks (document_id, page_number, chunk_index, text) "
        "VALUES (%s, %s, %s, %s)",
        [(document_id, c["page"], c["chunk_index"], c["text"]) for c in chunks],
    )


def delete_document(conn, document_id):
    """Chunks go too, through ON DELETE CASCADE."""
    conn.cursor().execute("DELETE FROM documents WHERE id = %s", (document_id,))


def chunk_stats(conn):
    """Chunk count and average length per document."""
    cur = conn.cursor()
    cur.execute(
        "SELECT d.id, d.filename, d.num_pages, COUNT(c.id) AS chunks, "
        "ROUND(AVG(LENGTH(c.text)))::int AS avg_chunk_chars "
        "FROM documents d LEFT JOIN chunks c ON c.document_id = d.id "
        "GROUP BY d.id ORDER BY d.id"
    )
    return _rows(cur)
