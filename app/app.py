import math
import sqlite3
from flask import Flask, render_template
from flask import url_for
from flask import redirect
from flask import request
from flask_caching import Cache

from ranking.ranking import elo_rankings, bradley_terry_rankings


from numpy.random import beta
import pandas as pd

from init_db import init_db, DB_PATH
from query_db import query_db

CONFIG = {
    "CACHE_TYPE": "simple",
}

app = Flask(__name__)
app.config.from_mapping(CONFIG)
cache = Cache(app)


with app.app_context():
    init_db()

ELO_DELTA = 12


@cache.memoize()
def get_matchup():

    df = elo_rankings(*query_db()).copy().set_index("id")
    N = len(df)
    # Need at least 2 items to create a matchup
    if N < 2:
        return None

    to_remove = set()
    previous_elo = None
    previous_id = None
    for idx, row in df.sort_values("elo", ascending=False).iterrows():
        if previous_elo is None:
            previous_elo = row.elo
            previous_id = idx
        else:
            if abs(previous_elo - row.elo) > ELO_DELTA:
                to_remove.add(previous_id)
                previous_id = idx
                previous_elo = row.elo
            else:
                break

    df = df[~df.index.isin(to_remove)].reset_index()
    df["beta_score"] = beta(df["wins"] + 1, df["losses"] + 1)
    df = df.sort_values("beta_score", ascending=False)
    df["elo_rank"] = df["elo"].rank(pct=True)
    elo_rank = df.iloc[0]["elo_rank"]
    delta = 0.5 * math.sqrt(N) / N
    df = df[(df["elo_rank"] <= elo_rank + delta) & (df["elo_rank"] >= elo_rank - delta)]
    # After filtering, check if we still have at least 2 items
    if len(df) < 2:
        return None

    return df.head(2).to_dict("records")


@app.route("/")
def index_page():
    matchup = get_matchup()
    if matchup is None:
        return redirect(url_for("leaderboard_page"))
    # Get items.
    with sqlite3.connect(DB_PATH) as conn:
        sql = "SELECT * FROM items WHERE id IN (?, ?)"
        df = pd.read_sql(sql, conn, params=(matchup[0]["id"], matchup[1]["id"]))
        matchup = df.to_dict("records")

    item1, item2 = matchup
    return render_template("index.html", item1=item1, item2=item2)


@app.route("/leaderboard")
def leaderboard_page():
    items_df, match_df = query_db()
    elo_df = elo_rankings(items_df, match_df)
    bt_df = bradley_terry_rankings(items_df, match_df)
    df = (
        elo_df.set_index("id")
        .join(bt_df.drop(["name", "elo", "wins", "losses"], axis=1).set_index("id"))
        .sort_values("bt_score", ascending=False)
        .reset_index()
    )
    unranked_count = int(((df["wins"] + df["losses"]) == 0).sum())
    return render_template(
        "leaderboard.html",
        ranking_table=df.to_html(index=False),
        unranked_count=unranked_count,
        match_count=len(match_df),
        item_count=len(items_df),
    )


@app.route("/vote", methods=["POST"])
def vote_page():
    winner_id = int(request.form.get("winner_id"))
    loser_id = int(request.form.get("loser_id"))
    with sqlite3.connect(DB_PATH) as conn:
        sql = "INSERT INTO matches (winner_id, loser_id) VALUES (?, ?)"
        conn.execute(sql, (winner_id, loser_id))
    cache.delete_memoized(get_matchup)
    return redirect(url_for("index_page"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
