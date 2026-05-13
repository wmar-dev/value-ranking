import numpy as np

INITIAL_ELO = 1000
SCALING_FACTOR = 400.0


class EloRanker:
    def __init__(self, k=24):

        self.k = k
        self.players = {}

    def add(self, winner, loser, draw=None):
        rating_winner_0 = self.players.get(winner, INITIAL_ELO)
        rating_loser_0 = self.players.get(loser, INITIAL_ELO)
        e_winner = 1.0 / (
            1 + np.power(10, (rating_loser_0 - rating_winner_0) / SCALING_FACTOR)
        )
        e_loser = 1.0 / (
            1 + np.power(10, (rating_winner_0 - rating_loser_0) / SCALING_FACTOR)
        )
        if draw:
            self.players[winner] = rating_winner_0 + self.k * (0.5 - e_winner)
            self.players[loser] = rating_loser_0 + self.k * (0.5 - e_loser)
        else:
            self.players[winner] = rating_winner_0 + self.k * (1 - e_winner)
            self.players[loser] = rating_loser_0 + self.k * (0 - e_loser)
