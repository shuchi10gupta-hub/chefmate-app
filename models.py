import os
import sqlite3


DEFAULT_DB_PATH = os.path.join("db", "chefmate.db")


def get_db_path() -> str:
    """Return the effective database path.

    Tests (or deployments) may override the default by setting CHEFMATE_DB.
    """
    return os.environ.get("CHEFMATE_DB", DEFAULT_DB_PATH)


def get_conn():
    db_path = get_db_path()
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create the recipes table if database doesn't exist."""
    db_path = get_db_path()
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = get_conn()
    with conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS recipes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            ingredients TEXT,
            instructions TEXT,
            prep_time_minutes INTEGER
        )
        """)
    conn.close()
