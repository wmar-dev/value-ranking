from collections import Counter
from collections import defaultdict

import pandas as pd

from ranking.eloranker import EloRanker
from ranking.bradleyterryranker import apply_bradley_terry_model
 
        
def elo_rankings(items_df, df):
    elo = EloRanker()
    wins = defaultdict(int)
    losses = defaultdict(int)
    for idx, row in df.iterrows():
        elo.add(row['winner_id'], row['loser_id'])
        wins[row['winner_id']] += 1
        losses[row['loser_id']] += 1
    items_df['elo'] = items_df['id'].map(lambda x: elo.players.get(x, 1000))
    items_df['wins'] = items_df['id'].map(lambda x: wins.get(x, 0))
    items_df['losses'] = items_df['id'].map(lambda x: losses.get(x, 0))
    return items_df.sort_values('elo', ascending=False)


def bradley_terry_rankings(items_df, df):
    W = Counter([tuple(t) for t in df[['winner_id', 'loser_id']].values])
    ids = items_df['id'].tolist()
    p = apply_bradley_terry_model(ids, W)

    items_df['bt_score'] = items_df['id'].map(lambda x: p[x])
    return items_df.sort_values('bt_score', ascending=False)
