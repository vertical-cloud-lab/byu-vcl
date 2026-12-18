"""Round 6g (PR 427): how well the network policies' GP nodes fit their data on aluminum (notes 18.3).

    python out/twin6/checks/r6g/gpfit6g.py POLICY SEED DAY [r6c|r6g]    # one JSON line to gpfit6g.jsonl beside this

Runs the conventional lab's POLICY (bofn3 or pkgfn3) for SEED to DAY under round 6c's engine (``r6c``) or round 6g's
(``r6g``: keepsim on), then, for every node of the aluminum campaign's network, takes the rows the policy fits it on
(``datasets``) and scores a fresh GP of the same kind on them by 5-fold cross-validation: R^2 of the held-out means
and the share of held-out rows inside the 95 % interval, per output. It also scores the network's own utility for every
tested alloy against the utility the lab measured (Spearman's rho). Everything is simulated.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3]))


def cv(X, y, kind, k=5, seed=0):
    from twin.opt.gp import Node
    X, y = np.asarray(X, float), np.asarray(y, float)
    ok = np.isfinite(y) & np.all(np.isfinite(X), axis=1)
    X, y = X[ok], y[ok]
    n = len(y)
    if n < 10:
        return dict(n=n)
    idx = np.random.default_rng(seed).permutation(n)
    pred, sd = np.zeros(n), np.zeros(n)
    for f in range(k):
        te = idx[f::k]
        tr = np.setdiff1d(idx, te)
        nd = Node(kind=kind, max_n=None, seed=seed)
        nd.fit(X[tr], y[tr])
        if not nd.ready():
            return dict(n=n, error="no fit")
        m, s = nd.predict(X[te])
        pred[te], sd[te] = m, s
    ss = float(((y - y.mean()) ** 2).sum())
    r2 = 1.0 - float(((y - pred) ** 2).sum()) / ss if ss > 0 else None
    cover = float(np.mean(np.abs(y - pred) <= 1.96 * np.maximum(sd, 1e-12)))
    return dict(n=n, r2=None if r2 is None else round(r2, 3), cover95=round(cover, 3))


def main():
    pol, seed, day = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
    eng = sys.argv[4] if len(sys.argv) > 4 else "r6g"
    import torch
    torch.set_num_threads(1)
    from twin import bench6 as B, repro as R, campaign as C, round6 as R6, round6c as R6C, round6g as R6G
    from twin import bench2 as B2
    kw = dict(r6c=True)
    if eng == "r6g":
        kw["r6g"] = True
    cfg = B._cfg("conventional", "external", pol, "generous", seed, **kw)
    R.seed_globals(seed)
    specs = {k: C.Spec(k, R6.REFERENCE_USD[k], B2.WIP[k], seed, 1.0, stock="generous") for k in ("flaime_al", "onr_cu")}
    pols = B.make_policies(pol, seed)
    cls = R6G.Twin6g if eng == "r6g" else R6C.Twin6c
    tw = cls(specs, pols, plan="external", seed=seed, horizon_days=1826, opts=cfg["opts"], pol_names=B.pol_names(pol))
    tw._stop = lambda g: (g % 24.0 == 0) and g >= day * 24
    t0 = time.time()
    tw.run()
    k = "flaime_al"
    c, p = tw.campaigns[k], pols[k]
    v = c.view(tw._loop["g"])
    D = p.datasets(v)
    nodes = {}
    for name, (X, Ys) in D.items():
        kind = p.nodes[name][0].kind if p.nodes.get(name) else "gp"
        nodes[name] = [cv(X, y, kind, seed=seed) for y in Ys]
    # the network's own utility for each tested alloy against what the lab measured, and the measurement against truth
    from scipy.stats import spearmanr
    obs = p.observed(v)
    meas = {d: u for d, u in obs}
    rho_net = None
    try:
        dids = sorted(meas)
        comps = [v["designs"][d] for d in dids]
        X = []
        for d in dids:
            bl = [Bd for Bd in v["builds"].values() if Bd["design"] == d]
            lid = bl[0]["lot"] if bl else None
            X.append(p._xprint(v, d, bl[0]["params"] if bl else None, lid) if bl else None)
        keep = [i for i, x in enumerate(X) if x is not None]
        if len(keep) >= 5 and p.ready("print"):
            U = p.utility_samples_al([comps[i] for i in keep], np.array([X[i] for i in keep]), 64)
            mu = U.mean(axis=0)
            rho_net = round(float(spearmanr(mu, [meas[dids[i]] for i in keep]).correlation), 3)
    except Exception as e:                                    # the check is a diagnostic: say why it could not score
        rho_net = f"not scored: {type(e).__name__}: {e}"[:200]
    rec = dict(policy=pol, seed=seed, day=day, engine=eng, seconds=round(time.time() - t0),
               n_lots=len(c.lots), n_builds=len(c.builds), n_tests=len(c.tests), n_tested_alloys=len(meas),
               best_measured=round(max(meas.values()), 3) if meas else None,
               nodes=nodes, rho_network_vs_measured=rho_net)
    with open(HERE / "gpfit6g.jsonl", "a") as fh:
        fh.write(json.dumps(rec) + "\n")
    print(json.dumps(rec))


if __name__ == "__main__":
    main()
