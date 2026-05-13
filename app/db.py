import os
import sqlite3
from pathlib import Path

import pandas as pd

_here = Path(__file__).parent
DB_PATH = Path(os.environ.get("DB_PATH", _here / "data" / "rankings.db"))
VALUES_PATH = Path(os.environ.get("VALUES_PATH", _here / "data" / "values.txt"))


def init_db():
    with sqlite3.connect(DB_PATH) as con:
        cur = con.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY,
                name TEXT UNIQUE
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS matches (
                winner_id INTEGER,
                loser_id INTEGER,
                match_time DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        with open(VALUES_PATH) as f:
            values = [line.strip() for line in f if line.strip()]
        cur.executemany(
            "INSERT OR IGNORE INTO items (name) VALUES (?)", [(v,) for v in values]
        )
        con.commit()


def query_db():
    with sqlite3.connect(DB_PATH) as conn:
        items_df = pd.read_sql("SELECT id, name FROM items", conn)
        match_df = pd.read_sql("SELECT * FROM matches", conn)
    return items_df, match_df


if __name__ == "__main__":
    init_db()
    print(f"Database initialized at {DB_PATH}")
