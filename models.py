import os
import sqlite3


DB_PATH = os.path.join("mb", "chefmate.db")
# Fix path: require db/chefmate.db
DB_PATH = os.path.join("db", "chefmate.db")


def get_conn():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Create the recipes table if database doesn't exist."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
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
