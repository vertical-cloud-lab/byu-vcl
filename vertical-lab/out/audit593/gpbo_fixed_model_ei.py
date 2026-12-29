"""Fixed-model study of GP-BO's acquisition (GPBO3.propose's formulas, line for line) on realistic data
(saas6.bench_data: a real campaign's tested compositions, true utility + SD 0.02 noise), with a GP-BO-like pool
(192 Sobol + 192 local moves around the best 6) and GP-BO's cost (cost_new on a round-1 campaign's estimate).
Reports: share of the pool at the 1e-12 clamp, whether the EI/$ pick is the cheapest candidate, and how the pick
changes with the incumbent = best posterior mean at the data (instead of the noisy max), and with no cost division."""
import os, sys
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[2]))
import numpy as np, torch
torch.set_num_threads(1)
from scipy.stats import norm
from twin import oracle
from twin.opt import saas6 as S, policies3 as P3
from twin.opt.gp import Node
from twin.opt.tinygp import TinyGP

def ei(mu, sd, best):
    z = (mu - best) / np.maximum(sd, 1e-9)
    return np.maximum((mu - best) * norm.cdf(z) + sd * norm.pdf(z), 1e-12)

def run(key, n, seed):
    X, y, _ = S.bench_data(key, n, seed)
    pol = P3.GPBO3(key, seed)
    sp = pol.space
    camp = oracle._camp(key)
    v = dict(estimate=camp.estimate, crucible_cm3=225)
    nd = Node("gp", refit_every=4, seed=seed); nd.fit(X, y)
    g = TinyGP(nd)
    cands = sp.sample(192, seed=1000 + seed, kind="sobol")
    top = np.argsort(-y)[:6]
    for i in top:
        base = sp.decode(X[i])
        for _ in range(192 // 6):
            d = pol.perturb_design(base)
            if d is not None:
                cands.append(d)
    Xc = np.array([sp.encode(d) for d in cands])
    cost = np.array([pol.cost_new(v, d) for d in cands])
    mu, sd = g.predict(Xc)
    best = y.max()
    e = ei(mu, sd, best)
    clamp = float(np.mean(e <= 1e-12 * (1 + 1e-9)))
    j_code = int(np.argmax(e / cost))
    mu_obs, _ = g.predict(X)
    best_mean = mu_obs.max()
    e2 = ei(mu, sd, best_mean)
    j_mean = int(np.argmax(e2 / cost))
    j_noc = int(np.argmax(e))
    rng = np.random.default_rng(7)
    def tu(j, reps=4):
        return float(np.mean([oracle.true_utility(camp, cands[j], [dict()], rng)[0] for _ in range(reps)]))
    print(f"{key} n={n} seed={seed}: pool {len(cands)}, y.max {best:.3f} vs best mean {best_mean:.3f}, "
          f"share at clamp {clamp:.2f}, cost range ${cost.min():.0f}-${cost.max():.0f} (ratio {cost.max()/cost.min():.1f}), "
          f"code pick is cheapest: {j_code == int(np.argmin(cost))}; pick changes with mean incumbent: {j_mean != j_code}; "
          f"without /$: {j_noc != j_code}; true u of picks code/mean-inc/no-cost: {tu(j_code):.3f}/{tu(j_mean):.3f}/{tu(j_noc):.3f}")

for key in ("flaime_al", "onr_cu"):
    for n in (50, 200, 500):
        for seed in (0, 1):
            run(key, n, seed)
