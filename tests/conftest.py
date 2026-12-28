import pytest

from app.db import database as db


@pytest.fixture
def conn():
    """Tables in a throwaway schema that is rolled back, so real data is never touched."""
    with db.get_conn() as connection:
        cur = connection.cursor()
        cur.execute("CREATE SCHEMA documind_test")
        cur.execute("SET LOCAL search_path TO documind_test")
        db.init_db(connection)
        yield connection
        connection.rollback()
