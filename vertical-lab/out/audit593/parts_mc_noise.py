"""BOFN's acquisition in parts6 is a 12-sample Monte Carlo estimate with fresh draws per candidate. At decision points
of a run, score the same pool with S=12 (as the planner does, 20 repeats) and with S=2048 (reference), and report how
often the S=12 pick is the reference's best and how much reference EI the S=12 pick leaves behind.
Usage: python mc_noise.py TREE PART DAYS SEED"""
import sys
sys.path.insert(0, sys.argv[1])
import numpy as np
from twin.parts6 import engine as E, policies as P

part, days, seed = sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
run = E.Run(part, "bofn", seed, days=days)
pol = P.BOFN(run, seed)
rows = []
orig = pol.decide


def decide(r, t, free):
    acts = orig(r, t, free)
    if len(r.bars) >= 3 and t > 0.5 * days * 24 and len(rows) < 6 and pol.net.g["ys"].ready:
        U = P.pool(np.random.default_rng(len(rows)), 256, r, around=P.top_designs(r), n_local=96)
        best = P.best_measured(r)
        ref = np.mean(np.maximum(pol.net.sample(U, S=2048, rng=np.random.default_rng(99))["margin"] - best, 0), 0)
        hit, frac = 0, []
        for k in range(20):
            sc = np.mean(np.maximum(pol.net.sample(U, S=12, rng=np.random.default_rng(1000 + k))["margin"] - best,
                                    0), 0)
            i = int(np.argmax(sc))
            hit += int(i == int(np.argmax(ref)))
            frac.append(ref[i] / max(ref.max(), 1e-12))
        rows.append((round(t / 24, 1), hit / 20, float(np.mean(frac)), float(np.min(frac)),
                     int(np.sum(ref > 1e-6))))
    return acts


pol.decide = decide
run.run(pol)
for d, hit, mf, mn, npos in rows:
    print(f"{part} day {d}: S=12 pick = reference best in {hit:.0%} of 20 repeats; reference EI of the S=12 pick "
          f"= {mf:.0%} of the best on the pool on average (worst {mn:.0%}); candidates with EI>0: {npos}")
