import sqlite3

import pandas as pd

from init_db import DB_PATH

DB = DB_PATH


def query_db():
    with sqlite3.connect(DB) as conn:
        sql = "SELECT id, name FROM items"
        items_df = pd.read_sql(sql, conn)
        sql = "SELECT * FROM matches"
        df = pd.read_sql(sql, conn)
    return items_df, df
