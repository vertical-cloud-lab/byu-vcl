"""Round 6g (PR 427): how well the network policies' GP nodes fit their data on aluminum (notes 18.3).

    python out/twin6/checks/r6g/gpfit6g.py POLICY SEED DAY [r6c|r6g]    # one JSON line to gpfit6g.jsonl beside this

Runs the conventional lab's POLICY (bofn3 or pkgfn3) for SEED to DAY under round 6c's engine (``r6c``) or round 6g's
(``r6g``: keepsim on), then, for every node of the aluminum campaign's network, takes the rows the policy fits it on
(``datasets``) and scores a fresh GP of the same kind on them by 5-fold cross-validation: R^2 of the held-out means
and the share of held-out rows inside the 95 % interval, per output, both of the latent function (``cover95``, the
posterior the policies use) and of an observation (``cover95_obs``, the fitted noise added: a held-out row is a noisy
measurement, so this is the calibration check; a low ``cover95`` beside a good ``cover95_obs`` is an output that is
mostly noise, not an overconfident GP). It also scores the network's own utility for every tested alloy against the
utility the lab measured (Spearman's rho), and saves the node rows beside it (gpfit6g_<policy>_s<seed>_d<day>_<engine>.npz),
so a run can be rescored without simulating it again. Everything is simulated.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3]))
import twin  # noqa: E402,F401  (applies round 6's pin; numpy loaded before it would run unpinned: repro.STATE["late"])
import numpy as np  # noqa: E402


def cv(X, y, kind, k=5, seed=0):
    from twin.opt.gp import Node
    X, y = np.asarray(X, float), np.asarray(y, float)
    ok = np.isfinite(y) & np.all(np.isfinite(X), axis=1)
    X, y = X[ok], y[ok]
    n = len(y)
    if n < 10:
        return dict(n=n)
    idx = np.random.default_rng(seed).permutation(n)
    pred, sd, sdo = np.zeros(n), np.zeros(n), np.full(n, np.nan)
    for f in range(k):
        te = idx[f::k]
        tr = np.setdiff1d(idx, te)
        nd = Node(kind=kind, max_n=None, seed=seed)
        nd.fit(X[tr], y[tr])
        if not nd.ready():
            return dict(n=n, error="no fit")
        m, s = nd.predict(X[te])
        pred[te], sd[te] = m, s
        sdo[te] = _sd_obs(nd, X[te])
    ss = float(((y - y.mean()) ** 2).sum())
    r2 = 1.0 - float(((y - pred) ** 2).sum()) / ss if ss > 0 else None
    cover = float(np.mean(np.abs(y - pred) <= 1.96 * np.maximum(sd, 1e-12)))
    out = dict(n=n, r2=None if r2 is None else round(r2, 3), cover95=round(cover, 3))
    if np.all(np.isfinite(sdo)):
        out["cover95_obs"] = round(float(np.mean(np.abs(y - pred) <= 1.96 * np.maximum(sdo, 1e-12))), 3)
    return out


def _sd_obs(nd, X):
    """The predictive standard deviation of an observation at X (the fitted noise added), in y's units; NaN where the
    node's model has no Gaussian likelihood to add (the check then reports the latent coverage alone)."""
    try:
        import torch
        from twin.opt.gp import DT
        with torch.no_grad():
            post = nd.model.posterior(torch.as_tensor(np.asarray(X, float), dtype=DT), observation_noise=True)
            var = post.variance.squeeze(-1)
        if var.dim() > 1:                                   # a fully Bayesian node: not scored this way
            return np.full(len(X), np.nan)
        return np.sqrt(np.clip(var.numpy(), 1e-12, None)) * nd.ystd
    except Exception:
        return np.full(len(X), np.nan)


def main():
    pol, seed, day = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
    eng = sys.argv[4] if len(sys.argv) > 4 else "r6g"
    import tempfile
    from twin import bench6 as B, ckpt6
    kw = dict(r6c=True)
    if eng == "r6g":
        kw["r6g"] = True
    elif eng.startswith("r6g:"):                              # r6g:no-atomstd, ...: some switches off
        kw["r6g"] = B._r6g(eng[4:])
        eng = "r6g"
    cfg = B._cfg("conventional", "external", pol, "generous", seed, **kw)
    # built and run by ``simulate`` itself, stopped and saved at DAY, so the state is the grid run's on that day
    # (the global generators are seeded where a grid run seeds them; a twin built by hand draws other GP restarts)
    t0 = time.time()
    with tempfile.TemporaryDirectory() as td:
        ck = Path(td) / "run.ckpt"
        row, _ = B.simulate(cfg, ckpt=ck, stop_day=day)
        if row is not None:
            raise SystemExit(f"{B.run_id(cfg)} ended before day {day}")
        st = ckpt6.load(ck)
    tw, pols = st["tw"], st["pols"]
    k = "flaime_al"
    c, p = tw.campaigns[k], pols[k]
    v = c.view(tw._loop["g"])
    D = p.datasets(v)
    np.savez_compressed(HERE / f"gpfit6g_{pol}_s{seed}_d{day:g}_{eng}.npz",
                        **{f"{name}_X": np.asarray(X, float) for name, (X, Ys) in D.items()},
                        **{f"{name}_y{i}": np.asarray(y, float) for name, (X, Ys) in D.items() for i, y in enumerate(Ys)})
    nodes = {}
    for name, (X, Ys) in D.items():
        kind = p.nodes[name][0].kind if p.nodes.get(name) else "gp"
        nodes[name] = [cv(X, y, kind, seed=seed) for y in Ys]
    # the network's own utility for each tested alloy (in sample: its rows are in the fit) against what the lab
    # measured
    from scipy.stats import spearmanr
    obs = p.observed(v)
    meas = {d: u for d, u in obs}
    rho_net = None
    try:
        dids = sorted(meas)
        comps = [v["designs"][d] for d in dids]
        X = []
        tb = {t["design"]: t["build"] for t in v["tests"] if t["build"]}
        for d in dids:
            Bd = v["builds"].get(tb.get(d)) if d in tb else None
            X.append(p._xprint(v, d, Bd["measured"][Bd["bars_at"]]["params"], Bd["lot"]) if Bd else None)
        keep = [i for i, x in enumerate(X) if x is not None]
        if len(keep) >= 5 and p.ready("print"):
            U = p.utility_samples_al([comps[i] for i in keep], np.array([X[i] for i in keep]), 64)
            mu = U.mean(axis=0)
            rho_net = dict(n=len(keep), rho=round(float(spearmanr(mu, [meas[dids[i]] for i in keep]).correlation), 3))
    except Exception as e:                                    # the check is a diagnostic: say why it could not score
        rho_net = f"not scored: {type(e).__name__}: {e}"[:200]
    from twin import repro
    rec = dict(policy=pol, seed=seed, day=day, engine=eng, switches=getattr(tw, "r6g", None),
               seconds=round(time.time() - t0),
               pin=repro.STATE["pin"], pin_late=repro.STATE["late"],
               n_lots=len(c.lots), n_builds=len(c.builds), n_tests=len(c.tests), n_tested_alloys=len(meas),
               best_measured=round(max(meas.values()), 3) if meas else None,
               nodes=nodes, rho_network_vs_measured=rho_net)
    with open(HERE / "gpfit6g.jsonl", "a") as fh:
        fh.write(json.dumps(rec) + "\n")
    print(json.dumps(rec))


if __name__ == "__main__":
    main()
