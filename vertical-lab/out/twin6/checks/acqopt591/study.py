"""Issue 591: the old list against the new search, at saved decision points, with the fitted model held fixed.

At each decision point (a snapshot from ``snap.py``: the old planner's own fitted posterior, its designs in flight as
kriging-believer rows, its data and today's cost line), the first pick's acquisition (log EI per dollar, exactly
the value ``gpbo_ga`` maximizes and, up to the clamp, what ``gpbo`` ranks by) is maximized by:

* ``list384``: round 6's ``pool`` (192 designs from ``Space.sample``, 192 ``perturb_design`` moves around the best
  six results and the soundest parts), a fresh draw per repeat; repeat ``old`` is the list the planner itself scored;
* ``list65k``: the same recipe at 65,536 designs (32,768 + 32,768);
* ``ga``: the GA alone (``acqopt.optimize`` without the polish), 96 x 60;
* ``ga_polish``: the GA and the gradient polish (``gpbo_ga``'s search);
* ``grad_relaxed``: BoTorch's ``optimize_acqf`` alone (16 restarts from 1,024 raw samples) on the problem without the
  element limit, the floor or copper's rules (only the bounds and the linear caps): a value the limits forbid, and how
  far gradients get without the GA.

Each is repeated ``R`` times with different seeds. For each pick: the value reached, whether it meets every limit
exactly (``Domain.check_exact``: the element count included), its number of elements, the time, and its true score: the
truth's utility of the design at its own process settings (``oracle.true_utility``; the run's own truth seed), the
mean of ``T`` independent makes.

    python out/twin6/checks/acqopt591/study.py run SNAP_DIR [--per-run K] [--reps R] [--workers W]
    python out/twin6/checks/acqopt591/study.py report       # study.md and the figures from study.jsonl

Everything is simulated.
"""
from __future__ import annotations

import json
import lzma
import os
import pickle
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
VL = HERE.parents[3]
sys.path.insert(0, str(VL))

ROWS = HERE / "study.jsonl"
LOGS = HERE / "logs"
METHODS = ("list384", "list65k", "ga", "ga_polish", "grad_relaxed")
T_REPS = 8


def _list(pol, snap, n_global, n_local, seed):
    """``Base2.pool``'s recipe on the snapshot's base designs, with its own generator."""
    sp = pol.space
    pol.gen = np.random.default_rng(seed)
    cands = sp.sample(n_global, seed=int(pol.gen.integers(1 << 30)), kind="sobol")
    bases = snap["bases"]
    for b in bases:
        for _ in range(n_local // max(len(bases), 1)):
            d = pol.perturb_design(b)
            if d is not None:
                cands.append(d)
    return cands


_TRUTH = {}


def true_score(key, seed, design, reps=T_REPS):
    from twin import oracle
    if (key, seed) not in _TRUTH:
        _TRUTH[(key, seed)] = oracle._camp(key, seed)
    camp = _TRUTH[(key, seed)]
    proc = {v.name: design[v.name] for v in camp.space.process}
    us = [oracle.true_utility(camp, design, [proc], np.random.default_rng([seed, r, 591]))[0] for r in range(reps)]
    return float(np.mean(us)), float(np.std(us))


def one_snapshot(path, reps=5, keep_log=True):
    import torch
    torch.set_num_threads(1)
    from twin import spaces
    from twin.opt import acqopt as AO
    from twin.opt import policies3 as P3
    with lzma.open(path, "rb") as fh:
        snap = pickle.load(fh)
    key, seed = snap["key"], snap["seed"]
    sp = spaces.SPACES[key]
    dom = AO.Domain(sp)
    post = AO.Post.from_state(snap["post"])
    Xp = snap["Xp"]
    if len(Xp):
        post = post.with_rows(Xp, post.predict(Xp)[0])
    cost = AO.CostModel(snap["cost"]["c0"], np.array(snap["cost"]["s"]))
    best = float(np.max(snap["y"]))
    acq = AO.LogEIPerCost(post, best, cost, dom)
    pol = P3.GPBO3(key, 0)
    base = dict(snap=Path(path).name, key=key, lab=snap["lab"], policy=snap["policy"], seed=seed, idx=snap["idx"],
                day=round(snap["day"], 3), n=int(snap["n"]), pending=int(len(Xp)), best=best,
                kernel=snap["post"]["kernel"], draws=len(snap["post"]["os"]), cost_err=snap["cost"].get("err"))
    rows = []

    def row(method, rep, z, val, s, n_eval, extra=None):
        d = dom.to_design(z)
        ts, tsd = true_score(key, seed, d)
        r = dict(base, method=method, rep=rep, value=float(val), s=round(s, 4), n_eval=int(n_eval),
                 exact=dom.check_exact(z) == [], k=int(dom.counts(z)[0]), true=ts, true_sd=tsd,
                 z=[round(float(x), 6) for x in z])
        if extra:
            r.update(extra)
        rows.append(r)

    # the old planner's own list and picks
    P = snap["pool"]
    v = acq(P)
    j = int(np.argmax(v))
    row("list384", "old", P[j], v[j], snap.get("old_wall_s", 0.0), len(P),
        dict(old_pick_value=float(acq(snap["picks"][:1])[0]) if len(snap["picks"]) else None,
             frac_list_exact=float(np.mean([dom.check_exact(z) == [] for z in P]))))
    logs = {}
    for rep in range(reps):
        for method in METHODS:
            t0 = time.perf_counter()
            n0 = acq.n_eval
            if method in ("list384", "list65k"):
                n = 192 if method == "list384" else 32768
                L = np.array([dom.from_design(d) for d in _list(pol, snap, n, n, 1000 * rep + 7)])
                v = acq(L)
                j = int(np.argmax(v))
                row(method, rep, L[j], v[j], time.perf_counter() - t0, len(L),
                    dict(frac_list_exact=float(np.mean(dom.feasible(L)))))
            elif method in ("ga", "ga_polish"):
                cfg = AO.GAConfig(keep_log=keep_log and rep == 0)
                r = AO.optimize(acq, dom, snap["seedZ"], seed=rep, cfg=cfg, polish_on=(method == "ga_polish"))
                if r["z"] is None:
                    continue
                row(method, rep, r["z"], r["value"], time.perf_counter() - t0, acq.n_eval - n0,
                    dict(source=r["source"], ga_value=r.get("ga_value"), polish=[
                        {k: p.get(k) for k in ("start_value", "value", "k", "s", "reason")} for p in r.get("polish", [])]))
                if keep_log and rep == 0:
                    lg = r["log"]
                    logs[method] = dict(X=np.stack([g["X"] for g in lg]), F=np.stack([g["F"] for g in lg]),
                                        CV=np.stack([g["CV"] for g in lg]))
            else:
                z, val, info = AO.relaxed(acq, dom, seed=rep)
                if z is None:
                    continue
                row(method, rep, z, val, time.perf_counter() - t0, acq.n_eval - n0,
                    dict(strict=info.get("strict"), relaxed_exact=dom.check_exact(z, relax=True) == []))
    if logs:
        LOGS.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(LOGS / (Path(path).name.replace(".pkl.xz", "") + "_rep0.npz"),
                            **{f"{m}_{k}": a for m, d in logs.items() for k, a in d.items()})
    return rows


def pick_snapshots(snap_dir, per_run):
    by_run = {}
    for p in sorted(Path(snap_dir).glob("*_d*.pkl.xz")):
        if p.name.startswith("row_"):
            continue
        run = p.name.rsplit("_d", 1)[0]
        by_run.setdefault(run, []).append(p)
    out = []
    for run, ps in sorted(by_run.items()):
        ok = []
        for p in ps:
            with lzma.open(p, "rb") as fh:
                s = pickle.load(fh)
            if np.ptp(s["y"]) > 1e-9 and s["n"] >= 6:
                ok.append(p)
        if not ok:
            continue
        idx = np.unique(np.linspace(0, len(ok) - 1, min(per_run, len(ok))).round().astype(int))
        out += [ok[i] for i in idx]
    return out


def run(snap_dir, per_run=6, reps=5, workers=2):
    paths = pick_snapshots(snap_dir, per_run)
    done = set()
    if ROWS.exists():
        done = {json.loads(l)["snap"] for l in open(ROWS)}
    todo = [p for p in paths if p.name not in done]
    print(len(paths), "decision points,", len(todo), "to do", flush=True)
    with ProcessPoolExecutor(workers) as ex:
        for rows in ex.map(one_snapshot, todo, [reps] * len(todo)):
            with open(ROWS, "a") as fh:
                for r in rows:
                    fh.write(json.dumps(r) + "\n")
            r0 = rows[0]
            print(r0["snap"], {m: round(np.mean([r["value"] for r in rows if r["method"] == m]), 3) for m in METHODS},
                  flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "run":
        kw = dict(per_run=6, reps=5, workers=2)
        for i, x in enumerate(a):
            if x == "--per-run":
                kw["per_run"] = int(a[i + 1])
            if x == "--reps":
                kw["reps"] = int(a[i + 1])
            if x == "--workers":
                kw["workers"] = int(a[i + 1])
        run(a[1], **kw)
