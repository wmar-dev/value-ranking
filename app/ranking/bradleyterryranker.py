from functools import reduce
from operator import mul

import numpy as np


def apply_bradley_terry_model(ids, W, iterations=100):
    p = {}
    for idx in ids:
        p[idx] = 1
    for _ in range(iterations):
        p_p = {}
        for idx in ids:
            numerator = 0
            denominator = 0
            for jdx in ids:
                if jdx == idx:  # normalization
                    Wself = 1
                    numerator += Wself * p[jdx] / (p[idx] + p[jdx])
                    denominator += Wself / (p[idx] + p[jdx])
                    # continue
                else:
                    numerator += W.get((idx, jdx), 0) * p[jdx] / (p[idx] + p[jdx])
                    denominator += W.get((jdx, idx), 0) / (p[idx] + p[jdx])
                if denominator == 0:
                    denominator = 1
            p_p[idx] = numerator / denominator

        c = np.pow(reduce(mul, p_p.values()), 1.0 / len(p_p))
        p = {idx: v / c for idx, v in p_p.items()}

    return p
