"""Round 6g's timing study (issue 557): what a bounded GP's suggestion costs once it fits on a subset of its rows.

    python out/twin6/checks/r6g/timing.py gp  [--n 4000] [--h 0.5 0.25]     # GP-BO's default GP, both campaigns
    python out/twin6/checks/r6g/timing.py net bofn3|pkgfn3 [--n 7000] [--h 0.5]   # a network, both campaigns

Run from ``vertical-lab/`` under round 6's pin (``TWIN_PIN=portable PYTHONHASHSEED=0``). Rows go to PR 552's record in
its schema (``out/twin6/saas/timings.d/`` shards; ``python -m twin.opt.saas6 fold`` merges them into
``timings.jsonl``), as round 6f's ``checks/r6f/timing.py`` writes them, with ``model`` ``gp_map_bound`` or
``net_<policy>_bound``, the rows the GP holds (``n_rows``), the rows it fits on (``n``) and the threshold (``bound_h``):

* **GP-BO's default GP** (``gp_map_bound``) on PR 552's timing data (``saas6.bench_data``, the first n alloys a real
  campaign tested) at n rows, bounded at the threshold (``think6.bound_rows`` of ``gp_suggest_s``): the
  ``bench_subset`` row is choosing the subset (``gp.subset_rows``, in the lengthscales of a fit on 600 rows); the
  ``bench_fit`` rows are the MAP fit on the subset (stopped after 12 evaluations past 1,000 rows and timed per
  evaluation, as round 6f's past 1,000) and the rebuild; ``bench_acq`` is GP-BO's acquisition on the subset's
  posterior (in the 38 rows of round 6g, with numpy's BLAS on four threads: see the note above ``import numpy``).
* **The networks** (``net_<policy>_bound``): round 6's committed day-300 checkpoint of the automated lab
  (``checks/late/``), every node's data grown to n rows (round 6f's ``timing.inflate``), every node bounded at the
  grid's threshold (``think6.attach_bound``), each fitted as a bounded node is (its rows chosen, ``gp.recent_rows``,
  then rebuilt on them with the hyperparameters it had), then a whole decision and the new designs alone. Also
  ``bench_subset`` (each node's choosing), ``bench_mem`` (the process's memory) and ``bench_ckpt`` (the policy pickled
  as ``ckpt6.save`` pickles it, then xz at its preset 1: bytes and seconds).

Everything is simulated.
"""
from __future__ import annotations

import argparse
import os
import sys
import time
from pathlib import Path

# One thread for numpy's BLAS before numpy loads (round 6g, notes 18.3): the twin's pin sets it when the twin is
# imported, which here is after numpy, so the 38 rows this script made ran GP-BO's acquisition (numpy) on the runner's
# four threads, which only spun (checks/r6g/acq_threads.json). The fits and the networks' decisions (torch, one thread)
# were unaffected
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_k, "1")

import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
VL = HERE.parents[3]
for p in (str(VL), str(HERE.parent / "r6f")):
    if p not in sys.path:
        sys.path.insert(0, p)

import timing as T6F  # noqa: E402  (round 6f's: _pool, acquire, map_fit, inflate, LATE, _clock, _since, _rss_mb)


def time_gp(keys, n, hs, seed=0, evals=12):
    from twin.opt import saas6 as S6
    from twin.opt import think6 as T
    from twin.opt.gp import Node, _hyper, subset_rows
    from twin.opt.tinygp import TinyGP
    for key in keys:
        Xc, Xp = T6F._pool(key)
        X, y, sha = S6.bench_data(key, n, seed)
        d = int(X.shape[1])
        data = dict(kind="campaign_comps_oracle", seed=seed, sha256=sha)
        # the lengthscales a GP would carry into its switch: a fit on the first 600 rows (affordable, round 6f's)
        m0, _, _, _, _ = T6F.map_fit(X[:600], y[:600])
        ls = m0.covar_module.lengthscale.detach().numpy().reshape(-1)
        for h in hs:
            m = T.bound_rows(lambda k: T.gp_suggest_s(k, d), h)
            if m >= n:
                print(f"gp_map_bound {key} n={n}: the bound at {h} h keeps {m} rows, all of them; skipped", flush=True)
                continue
            base = dict(source="runner", campaign=key, n=int(m), n_rows=int(n), d=d, data=data, bound_h=float(h))
            t = T6F._clock()
            idx = subset_rows(X, y, m, ls=ls, tail="top")
            ws, cs = T6F._since(t)
            S6.REC.write(dict(event="bench_subset", model="gp_map_bound", wall_s=ws, cpu_s=cs, rule="subset",
                              tail="top",
                              **base))
            Xs, ys = X[idx], y[idx]
            mm, k, full, w, c = T6F.map_fit(Xs, ys, None if m <= 1000 else evals)
            ev = T.LAWS["map_fit"]["evals"]
            S6.REC.write(dict(event="bench_fit", model="gp_map_bound", fit="map", wall_s=w, cpu_s=c, defaults=True,
                              evals=int(k), full=bool(full), eval_s=round(w / max(k, 1), 5),
                              law_eval_s=round(T.map_fit_s(m, d) / ev, 5), law_s=round(T.map_fit_s(m, d), 2), **base))
            nd2 = Node("gp", refit_every=10 ** 9, seed=seed)
            nd2.max_n, nd2.state, nd2.n_fit = None, _hyper(mm.state_dict()), len(ys) - 1
            t = T6F._clock()
            nd2.fit(Xs, ys)
            nd2.predict(Xc[:1])
            w2, c2 = T6F._since(t)
            S6.REC.write(dict(event="bench_fit", model="gp_map_bound", fit="rebuild", wall_s=w2, cpu_s=c2,
                              defaults=True, law_s=round(T.rebuild_s(m, d), 3), **base))
            t = T6F._clock()
            T6F.acquire(TinyGP(nd2), Xc, Xp, float(y.max()))
            wa, ca = T6F._since(t)
            S6.REC.write(dict(event="bench_acq", model="gp_map_bound", wall_s=wa, cpu_s=ca,
                              law_s=round(T.gpbo_acq_s(m, d), 3),
                              acq=dict(kind="ei_per_usd_kb", pool=len(Xc), pending=len(Xp), picks=T6F.PICKS), **base))
            print(f"gp_map_bound {key} n={n} d={d} h={h}: {m} rows kept (chosen in {ws:.2f} s); fit {w:.1f} s "
                  f"({k} evaluations, {w / max(k, 1):.3f} s each, {'full' if full else 'stopped'}; the law "
                  f"{T.map_fit_s(m, d) / ev:.3f} s each), rebuild {w2:.2f} s (law {T.rebuild_s(m, d):.2f}), "
                  f"acquisition {wa:.2f} s (law {T.gpbo_acq_s(m, d):.2f})", flush=True)


def time_net(policy, n, hs, seed=0):
    import lzma
    from twin import ckpt6
    from twin.opt import saas6 as S6
    from twin.opt import think6 as T
    src = VL / "out" / "twin6" / "checks" / "late" / T6F.LATE[policy]
    for h in hs:
        st = ckpt6.load(src)
        tw, pols = st["tw"], st["pols"]
        g = tw._loop["g"]
        for key in ("flaime_al", "onr_cu"):
            pol, c = pols[key], tw.campaigns[key]
            v = c.view(g)
            D0 = pol.datasets(v)
            rng = np.random.default_rng([6, n, 1 if key == "flaime_al" else 2])
            D, rows_all = {}, {}
            for k, (X, Ys) in D0.items():
                if len(X) >= 3:
                    Xi, Yi = T6F.inflate(X, Ys, n, rng)
                    D[k] = (list(Xi), [list(y) for y in Yi])
                    rows_all[k] = len(Xi)
                else:
                    D[k] = (X, Ys)
                    rows_all[k] = len(X)
            pol.datasets = lambda _v, _D=D: _D
            pol._fitted_at = {}
            T.attach_bound(pol, h)
            for k, nodes in pol.nodes.items():
                for nd in nodes:
                    # bounded as a node is after its switch: the subset chosen afresh, then a rebuild on it with the
                    # hyperparameters fitted by day 300 (a refit costs the map_fit law at the subset's size)
                    nd.max_n, nd.refit_every, nd.growth = None, 10 ** 9, 1e9
                    nd.model, nd.n = None, 0
            per, sel = {}, {}
            import twin.opt.gp as GP
            orig = GP.recent_rows                         # a network node's rule past its bound

            def timed(n_, m_, _o=orig, _s=sel):
                t0 = time.perf_counter()
                r = _o(n_, m_)
                _s.setdefault("s", 0.0)
                _s["s"] += time.perf_counter() - t0
                _s["calls"] = _s.get("calls", 0) + 1
                return r
            GP.recent_rows = timed
            t = T6F._clock()
            try:
                for k, (X, Ys) in D.items():
                    tk = T6F._clock()
                    s0 = sel.get("s", 0.0)
                    if len(X) >= 3:
                        Xa = np.array(X)
                        for node, y in zip(pol.nodes[k], Ys):
                            node.fit(Xa, np.array(y))
                            if node.ready():
                                node.predict(Xa[:1])
                    pol._fitted_at[k] = len(X)
                    nd0 = pol.nodes[k][0]
                    per[k] = dict(n_rows=rows_all[k], n=int(nd0.n) if nd0.ready() else 0,
                                  m=(nd0.bound or {}).get("m"), d=int(np.asarray(X).shape[1]) if len(X) else None,
                                  outputs=len(pol.nodes[k]), wall_s=T6F._since(tk)[0],
                                  select_s=round(sel.get("s", 0.0) - s0, 4))
            finally:
                GP.recent_rows = orig
            w, cpu = T6F._since(t)
            sizes = {k: v["n"] for k, v in per.items()}
            base = dict(source="runner", campaign=key, n=int(max(sizes.values())), n_rows=int(n), d=None,
                        bound_h=float(h), data=dict(kind="late_ckpt_inflated", ckpt=T6F.LATE[policy],
                                                    day=round(g / 24.0, 3), seed=seed))
            S6.REC.write(dict(event="bench_subset", model=f"net_{policy}_bound", wall_s=round(sel.get("s", 0.0), 4),
                              cpu_s=None, calls=sel.get("calls", 0), rule="recent", nodes=per, **base))
            S6.REC.write(dict(event="bench_fit", model=f"net_{policy}_bound", fit="rebuild", wall_s=w, cpu_s=cpu,
                              nodes=per, **base))
            P = pol._pend(v)
            pol._new_t, pol._down_t = -1e9, -1e9
            t = T6F._clock()
            C = pol._candidates(v, P)
            wa, ca = T6F._since(t)
            fam = "pkgfn3" if pol.acq == "kg" else "bofn3"
            ns = [nd.n for nodes in pol.nodes.values() for nd in nodes if nd.ready()]
            S6.REC.write(dict(event="bench_acq", model=f"net_{policy}_bound", wall_s=wa, cpu_s=ca,
                              law_s=round(T.net_acq_s(fam, key, ns, "all"), 2),
                              acq=dict(kind=f"{pol.acq}_per_{pol.denom}", what="all", candidates=len(C),
                                       new=len(pol._new), nodes=sizes), **base))
            pol._new_t = -1e9
            t = T6F._clock()
            pol._refresh_new(v, P)
            wn, cn = T6F._since(t)
            S6.REC.write(dict(event="bench_acq", model=f"net_{policy}_bound", wall_s=wn, cpu_s=cn,
                              law_s=round(T.net_acq_s(fam, key, ns, "new"), 2),
                              acq=dict(kind=f"{pol.acq}_per_{pol.denom}", what="new", new=len(pol._new),
                                       nodes=sizes), **base))
            S6.REC.write(dict(event="bench_mem", model=f"net_{policy}_bound", rss_mb=T6F._rss_mb(),
                              hwm_mb=T6F._rss_mb("VmHWM"), nodes=sizes,
                              note="the process's resident memory after the decision (VmRSS) and its peak so far "
                                   "(VmHWM), every node of both campaigns grown to n rows and bounded", **base))
            print(f"net_{policy}_bound {key} n={n} h={h}: fit {w:.1f} s (choosing {sel.get('s', 0.0):.2f} s in "
                  f"{sel.get('calls', 0)} calls; " + ", ".join(f"{k} {v['n']}/{v['n_rows']}" for k, v in per.items())
                  + f"), decision {wa:.1f} s (law {T.net_acq_s(fam, key, ns, 'all'):.1f}), new designs {wn:.1f} s",
                  flush=True)
        t = T6F._clock()
        raw = ckpt6.dumps(dict(pols=pols))
        wp, _ = T6F._since(t)
        t = T6F._clock()
        xz = lzma.compress(raw, preset=1)
        wx, _ = T6F._since(t)
        n2 = sum(int(nd.n) ** 2 for p_ in pols.values() for nodes in p_.nodes.values() for nd in nodes
                 if nd.ready())
        S6.REC.write(dict(event="bench_ckpt", model=f"net_{policy}_bound", source="runner", n=None, n_rows=int(n),
                          d=None, bound_h=float(h), wall_s=round(wp + wx, 2), cpu_s=None, pickle_bytes=len(raw),
                          xz_bytes=len(xz), pickle_s=wp, xz_s=wx, sum_n2=n2, rss_mb=T6F._rss_mb(),
                          hwm_mb=T6F._rss_mb("VmHWM"),
                          note="both campaigns' policies pickled as ckpt6.save pickles them, then xz at preset 1"))
        print(f"net_{policy}_bound ckpt n={n} h={h}: {len(raw) / 1e6:.0f} MB pickled in {wp:.1f} s, "
              f"{len(xz) / 1e6:.0f} MB after xz in {wx:.1f} s; sum of n^2 {n2:,}", flush=True)
        del st, tw, pols, raw, xz


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=("gp", "net"))
    ap.add_argument("policy", nargs="?", default="bofn3")
    ap.add_argument("--n", type=int, default=None)
    ap.add_argument("--h", nargs="+", type=float, default=[0.5])
    ap.add_argument("--campaign", nargs="+", default=["flaime_al", "onr_cu"])
    a = ap.parse_args(argv)
    os.environ.setdefault("JAX_PLATFORMS", "cpu")
    import torch
    torch.set_num_threads(1)
    if a.what == "gp":
        time_gp(a.campaign, a.n or 4000, a.h)
    else:
        time_net(a.policy, a.n or 7000, a.h)


if __name__ == "__main__":
    main()
