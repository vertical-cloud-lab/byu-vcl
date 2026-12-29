"""NET-3 effect estimate, from the committed day-300 pKGFN checkpoint (no simulation): pKGFN's KG for its aluminum
candidates (prints from powder made, and new designs) with the real fantasies, against the same estimator with
every fantasy set to today's predicted mean (no information: the true KG is 0). If the second is about as large as
the first, the ranking is mostly Monte Carlo noise."""
import os, sys
os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[2]))
import numpy as np, torch
torch.set_num_threads(1)
from twin import ckpt6
st = ckpt6.load(sys.argv[1])
tw = st["tw"]
c = tw.campaigns["flaime_al"]
pol = getattr(c.policy, "inner", c.policy)
v = c.view(300 * 24.0)
P = pol._pend(v)
pi = pol._pi(v)
best = pol.best_obs(v)
C = pol._cands_al(v, P, pi, best)
_orig_new = pol._new_cand
def _wrap(v, did, u, x, pi, prior=None):
    out = _orig_new(v, did, u, x, pi, prior=prior)
    out["x"] = None if x is None else np.array(x)
    out["comp"] = v["designs"][did]
    return out
pol._new_cand = _wrap
new = pol._cands_new(v, P, pi, best)
cands = [x for x in C if x.get("stage") == "print" and x.get("u") is not None] + [x for x in new if x.get("u") is not None]
print("best observed", round(best, 4), "candidates", len(cands), "(print:", sum(1 for x in C if x.get("stage") == "print"), ")")
real_fant = pol._fant

def null_fant(node, X):
    out = []
    for nd in pol.nodes[node]:
        m, s = nd.predict(np.asarray(X, float)[None, :])
        out.append(np.full(pol.F, m[0]))
    return np.stack(out, axis=1)

mus = sorted([x["mu"] for x in cands], reverse=True)
rows = []
for x in cands:
    others = [m for m in mus if m != x["mu"]] or [0.0]
    cval = max(best, others[0])
    xx = x.get("x")
    if xx is None:
        continue
    r, n = [], []
    for rep in range(6):
        pol._fant = real_fant
        f = pol._kg_print(x["comp"], xx, x["u"])
        r.append(f(cval) if f else np.nan)
        pol._fant = null_fant
        f = pol._kg_print(x["comp"], xx, x["u"])
        n.append(f(cval) if f else np.nan)
    pol._fant = real_fant
    rows.append((np.nanmean(r), np.nanstd(r), np.nanmean(n), x["mu"], float(np.std(x["u"]))))
rows = np.array(rows)
print("candidates scored:", len(rows))
print("median KG, real fantasies: %.2e; median KG, no-information fantasies: %.2e" % (np.median(rows[:, 0]), np.median(rows[:, 2])))
print("median ratio null/real: %.2f; share of candidates where null >= half of real: %.0f%%"
      % (np.median(rows[:, 2] / np.maximum(rows[:, 0], 1e-12)), 100 * np.mean(rows[:, 2] >= 0.5 * rows[:, 0])))
print("median repeat-to-repeat sd of real KG / its mean: %.2f" % np.median(rows[:, 1] / np.maximum(rows[:, 0], 1e-12)))
# rank agreement of two independent evaluations of the real KG
a, b = [], []
for x in cands[:40]:
    others = [m for m in mus if m != x["mu"]] or [0.0]
    cval = max(best, others[0])
    f1 = pol._kg_print(x["comp"], x["x"], x["u"]); f2 = pol._kg_print(x["comp"], x["x"], x["u"])
    if f1 and f2:
        a.append(f1(cval)); b.append(f2(cval))
from scipy.stats import spearmanr
print("Spearman rank correlation between two evaluations of the same candidates' KG: %.2f (n=%d)" % (spearmanr(a, b)[0], len(a)))
