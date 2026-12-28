"""Usage:
  python -m scripts.ingest storage/a.pdf storage/b.pdf
  python -m scripts.ingest storage/resume.pdf --type resume
"""
import argparse

from app.config import DOC_TYPES
from app.db import database as db
from app.ingestion.pipeline import ingest_pdf


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("pdfs", nargs="+")
    parser.add_argument("--type", default="general", choices=DOC_TYPES)
    args = parser.parse_args()

    with db.get_conn() as conn:
        db.init_db(conn)

    for pdf in args.pdfs:
        with db.get_conn() as conn:  # one transaction per file
            document_id, created = ingest_pdf(conn, pdf, args.type)
        print(f"{'ingested' if created else 'already stored'}: {pdf} -> document {document_id}")

    with db.get_conn() as conn:
        for row in db.chunk_stats(conn):
            print(" ", row)


if __name__ == "__main__":
    main()
