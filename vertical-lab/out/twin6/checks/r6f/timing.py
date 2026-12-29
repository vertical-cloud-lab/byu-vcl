"""Round 6f's timing study (Sterling, PR 427, 2026-12-09): what a GP's fit and acquisition cost once it keeps every row.

    python out/twin6/checks/r6f/timing.py gp     [--n 600 1000 1500 2000] [--cpus 2]   # GP-BO's default GP
    python out/twin6/checks/r6f/timing.py saas   [--n ...] [--cpus 0] [--nuts W,S,T]   # SAASBO: NUTS and acquisition
    python out/twin6/checks/r6f/timing.py net    bofn3|pkgfn3 [--n ...] [--cpus 1]     # a network, both campaigns

Run from ``vertical-lab/`` under round 6's pin (``TWIN_PIN=portable PYTHONHASHSEED=0``), in an environment from
``out/twin6/requirements-saas.txt``. Every fit and every acquisition is a row of PR 552's record
(``out/twin6/saas/timings.d/`` shards, ``python -m twin.opt.saas6 fold`` merges them into ``timings.jsonl``), in its
schema (``out/twin6/saas/README.md``): ``bench_fit`` rows for fits and ``bench_acq`` rows for acquisitions, each with
``model`` (``gp_map``, ``saas_nuts``, ``net_bofn3``, ``net_pkgfn3``), ``campaign``, ``n``, ``d``, ``wall_s`` and
``cpu_s``. A row without ``model`` is a SAAS NUTS fit, as PR 552's were.

* **GP-BO's default GP** (``gp_map``): ``gp.Node('gp')`` on PR 552's timing data (``saas6.bench_data``: the first n
  alloys a real campaign tested, each at the oracle's best of 8 settings) with no cap. The fit is the MAP fit of the
  hyperparameters (BoTorch's ``fit_gpytorch_mll``); a ``rebuild`` row is the model rebuilt on the same rows with the
  fitted hyperparameters plus its first prediction (the Cholesky factor), what a call costs between refits. The
  acquisition is GP-BO's own (``policies3.GPBO3.propose``): the posterior in numpy (``TinyGP``), the kriging believer
  for 8 designs in flight, then three picks of EI per dollar over a pool of 384 candidates, each pick conditioning the
  posterior on its believed value.
* **SAASBO** (``saas_nuts``): one NUTS chain at BoTorch's defaults (512 warm-up, 256 samples, thinning 16) on the same
  data, and SAASBO's acquisition (the same three picks over the mixture of the 16 kept draws, ``TinySAAS``). A
  chain shorter than the defaults (``--nuts``) is recorded with its own settings and ``defaults: false``; the cost model
  scales it by its leapfrog steps.
* **BOFN and pKGFN** (``net_bofn3``, ``net_pkgfn3``): round 6's committed day-300 checkpoints of the automated lab's
  main arm (``checks/late/``), each node's data grown to n rows by repeating its own rows with a small jitter
  (``inflate``), every node rebuilt on its n rows with no cap and the hyperparameters it had fitted by day 300 (the
  ``fit: rebuild`` row, with each node's seconds; a refit costs what GP-BO's MAP fit at that n and d costs), then one
  full decision (``_candidates``: every part's next step and the new designs, valued through the
  network): the ``acq`` row. The day-300 view supplies the candidates, so only the GP sizes change.

Everything is simulated.
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

import numpy as np

VL = Path(__file__).resolve().parents[4]
if str(VL) not in sys.path:
    sys.path.insert(0, str(VL))

NS = (600, 1000, 1500, 2000)
POOL, INFLIGHT, PICKS = 384, 8, 3
LATE = {"bofn3": "r6_vertical_parallel_bofn3_reorder_s0_d300.ckpt.xz",
        "pkgfn3": "r6_vertical_parallel_pkgfn3_reorder_s0_d300.ckpt.xz"}


def _clock():
    return time.perf_counter(), time.process_time()


def _since(t):
    return round(time.perf_counter() - t[0], 4), round(time.process_time() - t[1], 4)


def _rss_mb(field="VmRSS"):
    try:
        for line in open("/proc/self/status"):
            if line.startswith(field + ":"):
                return round(int(line.split()[1]) / 1024.0, 1)
    except OSError:
        pass
    return None


def _pin(cpus):
    if cpus:
        s = set()
        for part in str(cpus).split(","):
            lo, _, hi = part.partition("-")
            s |= set(range(int(lo), int(hi or lo) + 1))
        os.sched_setaffinity(0, s)


def _pool(key, n_pool=POOL, seed=0):
    from twin import spaces
    sp = spaces.SPACES[key]
    cands = sp.sample(n_pool + INFLIGHT, seed=7000 + seed, kind="sobol")
    Xc = np.array([sp.encode(d) for d in cands])
    return Xc[:n_pool], Xc[n_pool:]


def acquire(g, Xc, Xp, best):
    """GP-BO's acquisition (``policies3.GPBO3.propose``) on a posterior ``g`` (TinyGP or TinySAAS): the kriging
    believer for the designs in flight, then ``PICKS`` picks of EI over the pool, each conditioning on its mean."""
    from scipy.stats import norm
    if len(Xp):
        g = g.with_rows(Xp, g.predict(Xp)[0])
    cost = np.ones(len(Xc))
    picks = []
    for _ in range(PICKS):
        mu, sd = g.predict(Xc)
        z = (mu - best) / np.maximum(sd, 1e-9)
        ei = np.maximum((mu - best) * norm.cdf(z) + sd * norm.pdf(z), 1e-12)
        j = int(np.argmax(ei / cost))
        picks.append(j)
        g = g.with_rows(Xc[j:j + 1], mu[j:j + 1])
        cost[j] = np.inf
    return picks


class _Stop(Exception):
    pass


def map_fit(X, y, max_evals=None):
    """``gp.Node('gp')``'s MAP fit (BoTorch's ``fit_gpytorch_mll`` on a ``SingleTaskGP`` of the standardized rows),
    counting the optimizer's evaluations of the marginal likelihood and its gradient (each a Cholesky factor of the
    n x n kernel matrix and its backward pass). With ``max_evals``, the fit stops after that many: its seconds an
    evaluation are measured, and the fit's total is that times a full fit's evaluations (``laws.py``)."""
    import torch
    import botorch.optim.closures.core as CC
    from botorch.fit import fit_gpytorch_mll
    from botorch.models import SingleTaskGP
    from gpytorch.mlls import ExactMarginalLogLikelihood
    ys = (y - y.mean()) / (y.std() + 1e-6)
    m = SingleTaskGP(torch.tensor(X, dtype=torch.double), torch.tensor(ys.reshape(-1, 1), dtype=torch.double))
    mll = ExactMarginalLogLikelihood(m.likelihood, m)
    cnt = [0]
    orig = CC.ForwardBackwardClosure.__call__

    def call(self, *a, **k):
        if max_evals and cnt[0] >= max_evals:
            raise _Stop
        cnt[0] += 1
        return orig(self, *a, **k)

    CC.ForwardBackwardClosure.__call__ = call
    t = _clock()
    full = True
    try:
        fit_gpytorch_mll(mll)
    except _Stop:
        full = False
    finally:
        CC.ForwardBackwardClosure.__call__ = orig
    w, c = _since(t)
    return m, cnt[0], full, w, c


def time_gp(keys, ns, seed=0, full_to=1000, evals=12):
    """GP-BO's default GP at each n: the MAP fit (in full up to ``full_to`` rows; past it, ``evals`` evaluations, the
    seconds an evaluation), the rebuild with the fitted hyperparameters, and GP-BO's acquisition."""
    from twin.opt import saas6 as S6
    from twin.opt.gp import Node, _hyper
    from twin.opt.tinygp import TinyGP
    for key in keys:
        Xc, Xp = _pool(key)
        for n in ns:
            X, y, h = S6.bench_data(key, n, seed)
            m, k, full, w, c = map_fit(X, y, None if n <= full_to else evals)
            data = dict(kind="campaign_comps_oracle", seed=seed, sha256=h)
            S6.REC.write(dict(event="bench_fit", model="gp_map", fit="map", source="runner", campaign=key, n=int(n),
                              d=int(X.shape[1]), data=data, wall_s=w, cpu_s=c, defaults=True, evals=int(k),
                              full=bool(full), eval_s=round(w / max(k, 1), 5)))
            # the same rows again with the fitted hyperparameters (what a call between refits costs): the model
            # rebuilt, and its first prediction, which factors the kernel matrix
            nd2 = Node("gp", refit_every=10 ** 9, seed=seed)
            nd2.max_n, nd2.state, nd2.n_fit = None, _hyper(m.state_dict()), len(y) - 1
            t = _clock()
            nd2.fit(X, y)
            nd2.predict(Xc[:1])
            w2, c2 = _since(t)
            S6.REC.write(dict(event="bench_fit", model="gp_map", fit="rebuild", source="runner", campaign=key,
                              n=int(n), d=int(X.shape[1]), data=data, wall_s=w2, cpu_s=c2, defaults=True))
            t = _clock()
            g = TinyGP(nd2)
            acquire(g, Xc, Xp, float(y.max()))
            wa, ca = _since(t)
            S6.REC.write(dict(event="bench_acq", model="gp_map", source="runner", campaign=key, n=int(n),
                              d=int(X.shape[1]), data=data, wall_s=wa, cpu_s=ca,
                              acq=dict(kind="ei_per_usd_kb", pool=len(Xc), pending=len(Xp), picks=PICKS)))
            print(f"gp_map {key} n={n} d={X.shape[1]}: fit {w:.2f} s ({k} evaluations, {w / max(k, 1):.3f} s each, "
                  f"{'full' if full else 'stopped'}), rebuild {w2:.2f} s, acquisition {wa:.2f} s", flush=True)


def time_saas(keys, ns, seed=0, nuts=None):
    from twin.opt import saas6 as S6
    for key in keys:
        Xc, Xp = _pool(key)
        for n in ns:
            X, y, h = S6.bench_data(key, n, seed)
            ys = (y - y.mean()) / (y.std() + 1e-6)
            m = S6.saas_model(X, ys)
            kw = {}
            if nuts:
                w_, s_, t_ = (int(v) for v in nuts.split(","))
                kw = dict(warmup=w_, samples=s_, thinning=t_)
            res = S6.fit_nuts(m, seed=seed + n, **kw)
            data = dict(kind="campaign_comps_oracle", seed=seed, sha256=h, n_low=int((y < 0.05).sum()))
            S6.REC.write(dict(event="bench_fit", model="saas_nuts", source="runner", campaign=key, n=int(n),
                              d=int(X.shape[1]), data=data, rep=0, wall_s=res["wall_s"], cpu_s=res["cpu_s"],
                              nuts=res["nuts"], defaults=not nuts))

            class _N:                                      # what TinySAAS reads from a SaasNode
                pass
            node = _N()
            node.model, node.ymean, node.ystd = m, float(y.mean()), float(y.std() + 1e-6)
            t = _clock()
            g = S6.TinySAAS(node)
            acquire(g, Xc, Xp, float(y.max()))
            wa, ca = _since(t)
            S6.REC.write(dict(event="bench_acq", model="saas_nuts", source="runner", campaign=key, n=int(n),
                              d=int(X.shape[1]), data=data, wall_s=wa, cpu_s=ca,
                              acq=dict(kind="ei_per_usd_kb", pool=len(Xc), pending=len(Xp), picks=PICKS,
                                       draws=int(res["nuts"]["kept"]))))
            nz = res["nuts"]
            print(f"saas_nuts {key} n={n} d={X.shape[1]}: fit {res['wall_s']:.1f} s (CPU {res['cpu_s']:.1f}, compile "
                  f"{nz['compile_s']:.1f}, leapfrog {nz['leapfrog']['total']}, depth {nz['tree_depth']['mean']:.2f}), "
                  f"acquisition {wa:.2f} s", flush=True)


def time_saas_acq(keys, ns, seed=0):
    """SAASBO's acquisition at n rows without a chain at n: its cost is the 16 draws' posteriors at n rows (TinySAAS:
    a Cholesky factor per draw, refactored for the believer and each pick), whatever the draws' values. The draws are
    a short chain's at n = 100 (64 warm-up, 64 samples, thinned to 16), loaded onto the model at each n."""
    from twin.opt import saas6 as S6
    for key in keys:
        Xc, Xp = _pool(key)
        X0, y0, _ = S6.bench_data(key, 100, seed)
        m0 = S6.saas_model(X0, (y0 - y0.mean()) / (y0.std() + 1e-6))
        cap = {}
        orig = m0.load_mcmc_samples

        def _capture(samples, _orig=orig):
            cap["s"] = {kk: vv.detach().clone() for kk, vv in samples.items()}
            return _orig(samples)

        m0.load_mcmc_samples = _capture
        S6.fit_nuts(m0, seed=seed, warmup=64, samples=64, thinning=4)
        for n in ns:
            X, y, h = S6.bench_data(key, n, seed)
            m = S6.saas_model(X, (y - y.mean()) / (y.std() + 1e-6))
            m.load_mcmc_samples(cap["s"])
            m.eval()

            class _N:
                pass
            node = _N()
            node.model, node.ymean, node.ystd = m, float(y.mean()), float(y.std() + 1e-6)
            t = _clock()
            g = S6.TinySAAS(node)
            acquire(g, Xc, Xp, float(y.max()))
            wa, ca = _since(t)
            S6.REC.write(dict(event="bench_acq", model="saas_nuts", source="runner", campaign=key, n=int(n),
                              d=int(X.shape[1]), data=dict(kind="campaign_comps_oracle", seed=seed, sha256=h,
                                                           draws_from="a short chain at n = 100 (64, 64, thinned 4)"),
                              wall_s=wa, cpu_s=ca,
                              acq=dict(kind="ei_per_usd_kb", pool=len(Xc), pending=len(Xp), picks=PICKS,
                                       draws=len(next(iter(cap["s"].values()))))))
            print(f"saas acquisition {key} n={n} d={X.shape[1]}: {wa:.2f} s", flush=True)


def time_saas_grad(keys, ns, seed=0, reps=5):
    """One leapfrog step's cost: the SAAS model's potential and its gradient (what NUTS evaluates at every leapfrog
    step), compiled once, then timed ``reps`` times at each n. A chain's cost is its compile time plus its leapfrog
    steps (warm-up and samples) times this (``bench_grad`` rows)."""
    from twin.opt import saas6 as S6
    jax = S6._jax()
    from numpyro.infer.util import initialize_model
    for key in keys:
        for n in ns:
            X, y, h = S6.bench_data(key, n, seed)
            ys = (y - y.mean()) / (y.std() + 1e-6)
            m = S6.saas_model(X, ys)
            m.train()
            info = initialize_model(jax.random.PRNGKey(seed + n), m.pyro_model.sample, dynamic_args=False)
            z = info.param_info.z
            vg = jax.jit(jax.value_and_grad(info.potential_fn))
            t = _clock()
            jax.block_until_ready(vg(z))
            wc, cc = _since(t)
            walls, cpus = [], []
            for _ in range(reps):
                t = _clock()
                jax.block_until_ready(vg(z))
                w, c = _since(t)
                walls.append(w)
                cpus.append(c)
            data = dict(kind="campaign_comps_oracle", seed=seed, sha256=h)
            S6.REC.write(dict(event="bench_grad", model="saas_nuts", source="runner", campaign=key, n=int(n),
                              d=int(X.shape[1]), data=data, reps=reps, wall_s=round(float(np.median(walls)), 5),
                              cpu_s=round(float(np.median(cpus)), 5), compile_wall_s=wc,
                              walls=[round(x, 5) for x in walls]))
            print(f"saas grad {key} n={n} d={X.shape[1]}: {np.median(walls) * 1e3:.1f} ms a leapfrog step "
                  f"(compile and first {wc:.1f} s)", flush=True)


def inflate(X, Ys, n, rng):
    """A node's data grown to ``n`` rows: its own rows first, then rows drawn from them again, each input and output
    moved by 1 % of its column's spread (so no two rows coincide), in the node's own dimensions."""
    X = np.asarray(X, float)
    Ys = [np.asarray(y, float) for y in Ys]
    n0 = len(X)
    if n <= n0:
        return X[:n], [y[:n] for y in Ys]
    idx = rng.integers(0, n0, n - n0)
    sx = X.std(0) + 1e-3
    Xn = X[idx] + rng.normal(0, 0.01, (n - n0, X.shape[1])) * sx
    out = [np.concatenate([y, y[idx] + rng.normal(0, 0.01, n - n0) * (y.std() + 1e-3)]) for y in Ys]
    return np.vstack([X, Xn]), out


def time_net(policy, ns, seed=0):
    from twin import ckpt6
    from twin.opt import saas6 as S6
    src = VL / "out" / "twin6" / "checks" / "late" / LATE[policy]
    for n in ns:
        st = ckpt6.load(src)                                # afresh for each n: nothing carried between sizes
        tw, pols = st["tw"], st["pols"]
        g = tw._loop["g"]
        for key in ("flaime_al", "onr_cu"):
            pol, c = pols[key], tw.campaigns[key]
            v = c.view(g)
            D0 = pol.datasets(v)
            rng = np.random.default_rng([6, n, 1 if key == "flaime_al" else 2])
            D, sizes, dims = {}, {}, {}
            for k, (X, Ys) in D0.items():
                if len(X) >= 3:
                    Xi, Yi = inflate(X, Ys, n, rng)
                    D[k] = (list(Xi), [list(y) for y in Yi])
                    sizes[k], dims[k] = len(Xi), int(np.asarray(Xi).shape[1])
                else:
                    D[k] = (X, Ys)
                    sizes[k], dims[k] = len(X), (int(np.asarray(X).shape[1]) if len(X) else None)
            pol.datasets = lambda _v, _D=D: _D
            pol._fitted_at = {}
            for k, nodes in pol.nodes.items():
                for nd in nodes:
                    # rebuilt on the n rows with the hyperparameters it fitted by day 300 (a refit's cost is the
                    # map_fit law's, timed on GP-BO's GP): what the decision costs depends on the rows, not on the
                    # hyperparameters' values
                    nd.max_n, nd.refit_every, nd.growth = 10 ** 9, 10 ** 9, 1e9
                    nd.model, nd.n = None, 0
            per = {}
            t = _clock()
            for k, (X, Ys) in D.items():                  # the network's own fit (policies2.fit), node by node
                tk = _clock()
                if len(X) >= 3:
                    Xa = np.array(X)
                    for node, y in zip(pol.nodes[k], Ys):
                        node.fit(Xa, np.array(y))
                        if node.ready():
                            node.predict(Xa[:1])          # the Cholesky factor, as GP-BO's rebuild row counts it
                pol._fitted_at[k] = len(X)
                per[k] = dict(n=sizes[k], d=dims[k], outputs=len(pol.nodes[k]), wall_s=_since(tk)[0])
            w, cpu = _since(t)
            base = dict(source="runner", campaign=key, n=int(n), d=None, data=dict(kind="late_ckpt_inflated",
                        ckpt=LATE[policy], day=round(g / 24.0, 3), seed=seed))
            S6.REC.write(dict(event="bench_fit", model=f"net_{policy}", fit="rebuild", wall_s=w, cpu_s=cpu, nodes=per,
                              **base))
            P = pol._pend(v)
            pol._new_t, pol._down_t = -1e9, -1e9
            t = _clock()
            C = pol._candidates(v, P)
            wa, ca = _since(t)
            S6.REC.write(dict(event="bench_acq", model=f"net_{policy}", wall_s=wa, cpu_s=ca,
                              acq=dict(kind=f"{pol.acq}_per_{pol.denom}", what="all", candidates=len(C),
                                       new=len(pol._new), nodes=sizes), **base))
            pol._new_t = -1e9                              # the new designs alone, as an hourly refresh values them
            t = _clock()
            pol._refresh_new(v, P)
            wn, cn = _since(t)
            S6.REC.write(dict(event="bench_acq", model=f"net_{policy}", wall_s=wn, cpu_s=cn,
                              acq=dict(kind=f"{pol.acq}_per_{pol.denom}", what="new", new=len(pol._new),
                                       nodes=sizes), **base))
            S6.REC.write(dict(event="bench_mem", model=f"net_{policy}", rss_mb=_rss_mb(), hwm_mb=_rss_mb("VmHWM"),
                              nodes=sizes, note="the process's resident memory after the decision (VmRSS) and its "
                                                "peak so far (VmHWM), every node of both campaigns at n rows", **base))
            print(f"net_{policy} {key} n={n}: fit {w:.1f} s (CPU {cpu:.1f}; " +
                  ", ".join(f"{k} {v['wall_s']:.1f}" for k, v in per.items()) +
                  f"), decision {wa:.1f} s ({len(C)} candidates, {len(pol._new)} new), new designs alone {wn:.1f} s",
                  flush=True)
        del st, tw, pols


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("gp", "saas", "saasacq", "grad", "net"))
    ap.add_argument("policy", nargs="?", default="bofn3")
    ap.add_argument("--n", nargs="+", type=int, default=list(NS))
    ap.add_argument("--campaign", nargs="+", default=["flaime_al", "onr_cu"])
    ap.add_argument("--cpus", default=None)
    ap.add_argument("--nuts", default=None, help="warmup,samples,thinning (shorter than BoTorch's defaults)")
    ap.add_argument("--full-to", type=int, default=1000, help="gp: MAP fits in full up to this n, stopped past it")
    a = ap.parse_args(argv)
    _pin(a.cpus)
    os.environ.setdefault("JAX_PLATFORMS", "cpu")
    import torch
    torch.set_num_threads(1)
    if a.what == "gp":
        time_gp(a.campaign, a.n, full_to=a.full_to)
    elif a.what == "saas":
        time_saas(a.campaign, a.n, nuts=a.nuts)
    elif a.what == "grad":
        time_saas_grad(a.campaign, a.n)
    elif a.what == "saasacq":
        time_saas_acq(a.campaign, a.n)
    else:
        time_net(a.policy, a.n)


if __name__ == "__main__":
    main()
