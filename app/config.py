import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

DB_HOST = os.getenv("POSTGRES_HOST", "localhost")
DB_PORT = int(os.getenv("POSTGRES_PORT", "5432"))
DB_USER = os.getenv("POSTGRES_USER", "documind")
DB_NAME = os.getenv("POSTGRES_DB", "documind")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD")

# In characters. About 200 tokens, which fits all-MiniLM-L6-v2's 256-token limit.
CHUNK_SIZE = 800
CHUNK_OVERLAP = 120

DOC_TYPES = ("general", "resume", "jd")
