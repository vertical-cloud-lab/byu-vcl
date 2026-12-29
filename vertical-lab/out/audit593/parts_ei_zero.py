"""How often a parts6 network arm's acquisition is zero on its whole pool (every Monte Carlo sample at or below the
best measured margin), so that greedy_batch takes the pool's first candidate: a uniform random design.
Usage: python ei_zero.py TREE PART DAYS SEED ARM"""
import sys
sys.path.insert(0, sys.argv[1])
import numpy as np
from twin.parts6 import engine as E, policies as P

part, days, seed, arm = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
st = dict(calls=0, zero=0, picks=0, zero_picks=0)
orig = P.greedy_batch


def gb(U, score, q, min_dist=0.12, taken=()):
    out = orig(U, score, q, min_dist, taken)
    st["calls"] += 1
    st["picks"] += len(out)
    if np.max(score) <= 0:
        st["zero"] += 1
        st["zero_picks"] += len(out)
    return out


P.greedy_batch = gb
run = E.Run(part, arm, seed, days=days)
rep = run.run(P.ARMS[arm](run, seed))
print(f"{part} {arm} s{seed} {days}d: acquisition calls {st['calls']}, all-zero {st['zero']} "
      f"({st['zero']/max(st['calls'],1):.0%}); designs picked {st['picks']}, picked from an all-zero score "
      f"{st['zero_picks']} ({st['zero_picks']/max(st['picks'],1):.0%}); best measured {rep['best_measured']}")
