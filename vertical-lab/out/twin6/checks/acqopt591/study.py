"""Issue 591: the old list against the new search, at saved decision points, with the fitted model held fixed.

At each decision point (a snapshot from ``snap.py``: the old planner's own fitted posterior, its designs in flight as
kriging-believer rows, its data and today's cost line), the first pick's acquisition (log EI per dollar, exactly
the value ``gpbo_ga`` maximizes and, up to the clamp, what ``gpbo`` ranks by) is maximized by:

* ``list384``: round 6's ``pool`` (192 designs from ``Space.sample``, 192 ``perturb_design`` moves around the best
  six results and the soundest parts), a fresh draw per repeat; repeat ``old`` is the list the planner itself scored;
* ``list65k``: the same recipe at 65,536 designs (32,768 + 32,768);
* ``uniform384``, ``uniform65k``: random search, the baseline every comparison shows: 384 or 65,536 designs uniform
  on the same constrained region the GA searches (``Domain.sample_uniform``), the best taken;
* ``ga``: the GA alone (``acqopt.optimize`` without the polish), 96 x 60;
* ``ga_polish``: the GA and the gradient polish (``gpbo_ga``'s search);
* ``grad_relaxed``: BoTorch's ``optimize_acqf`` alone (16 restarts from 1,024 raw samples) on the problem without the
  element limit, the floor or copper's rules (only the bounds and the linear caps): a value the limits forbid, and how
  far gradients get without the GA.

Every method keeps ``gpbo_ga``'s distances: its pick must sit at least ``D_TAKEN`` (0.03, composition features: amount
over bound, as net3's ``D_TAKEN``) from every design tested or in flight. Without that rule a design in flight that the
kriging believer rates above the best keeps its EI, and an exact search returns a near copy of it (``notaboo/``
keeps the first study, which had no such rule). ``grad_relaxed`` cannot take that constraint and is only flagged.

Each is repeated ``R`` times with different seeds (the two slow ones, the long list and the unconstrained gradients,
``SLOW_REPS`` times). For each pick: the value reached, whether it meets every limit
exactly (``Domain.check_exact``: the element count included), its number of elements, the time, and its true score: the
truth's utility of the design at its own process settings (``oracle.true_utility``; the run's own truth seed), the
mean of ``T`` independent makes.

    python out/twin6/checks/acqopt591/study.py run SNAP_DIR [--per-run K] [--reps R] [--workers W] [--methods a,b]
    python out/twin6/checks/acqopt591/study.py report       # study.md and the figures from study.jsonl
    python out/twin6/checks/acqopt591/study.py laws         # laws.json: the thinking-time law from the timed searches

``--methods`` runs only those methods, adding them to decision points already done (the rows are resumed per
decision point and method).

Everything is simulated.
"""
from __future__ import annotations

import json
import lzma
import math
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
METHODS = ("list384", "list65k", "uniform384", "uniform65k", "ga", "ga_polish", "grad_relaxed")
SLOW = ("list65k", "uniform65k", "grad_relaxed")   # 15-40 s a repeat on a loaded runner: the first SLOW_REPS only
SLOW_REPS = 2
T_REPS = 8
D_TAKEN = 0.03                           # gpbo_ga._Opt.D_TAKEN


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


def one_snapshot(path, reps=5, keep_log=True, methods=None):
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
    # gpbo_ga's rule: keep D_TAKEN from every design tested or in flight (snap X and Xp are Space.encode rows)
    taboo = [(dom.comp_u_from_features(np.vstack([snap["X"], Xp]) if len(Xp) else snap["X"]), D_TAKEN)]

    def keep(L):
        return dom.taboo_g(L, taboo)[:, 0] <= 0
    base = dict(snap=Path(path).name, key=key, lab=snap["lab"], policy=snap["policy"], seed=seed, idx=snap["idx"],
                day=round(snap["day"], 3), n=int(snap["n"]), pending=int(len(Xp)), best=best,
                kernel=snap["post"]["kernel"], draws=len(snap["post"]["os"]), cost_err=snap["cost"].get("err"))
    rows = []
    clock = dict(c0=time.process_time())

    def row(method, rep, z, val, s, n_eval, extra=None):
        cpu = time.process_time() - clock["c0"]          # this process's CPU seconds (the runner was shared)
        d = dom.to_design(z)
        ts, tsd = true_score(key, seed, d)
        r = dict(base, method=method, rep=rep, value=float(val), s=round(s, 4), cpu_s=round(cpu, 4), n_eval=int(n_eval),
                 exact=dom.check_exact(z) == [], k=int(dom.counts(z)[0]), true=ts, true_sd=tsd,
                 z=[round(float(x), 6) for x in z])
        if extra:
            r.update(extra)
        rows.append(r)

    # the old planner's own list and picks
    clock["c0"] = time.process_time()
    if methods is None:
        P = snap["pool"]
        v = np.where(keep(P), acq(P), -np.inf)
        j = int(np.argmax(v))
        row("list384", "old", P[j], v[j], snap.get("old_wall_s", 0.0), len(P),
            dict(old_pick_value=float(acq(snap["picks"][:1])[0]) if len(snap["picks"]) else None,
                 old_pick_taboo_ok=bool(keep(snap["picks"][:1])[0]) if len(snap["picks"]) else None,
                 frac_list_exact=float(np.mean([dom.check_exact(z) == [] for z in P])),
                 frac_list_taboo_ok=float(np.mean(keep(P)))))
    logs = {}
    for rep in range(reps):
        for method in (methods or METHODS):
            if method in SLOW and rep >= SLOW_REPS:
                continue
            t0 = time.perf_counter()
            clock["c0"] = time.process_time()
            n0 = acq.n_eval
            if method in ("list384", "list65k"):
                n = 192 if method == "list384" else 32768
                L = np.array([dom.from_design(d) for d in _list(pol, snap, n, n, 1000 * rep + 7)])
                ok = keep(L)
                v = np.where(ok, acq(L), -np.inf)
                j = int(np.argmax(v))
                row(method, rep, L[j], v[j], time.perf_counter() - t0, len(L),
                    dict(frac_list_exact=float(np.mean(dom.feasible(L))), frac_list_taboo_ok=float(np.mean(ok))))
            elif method in ("uniform384", "uniform65k"):
                n = 384 if method == "uniform384" else 65536
                L = dom.sample_uniform(n, np.random.default_rng([1000 * rep + 7, 384]))
                ok = keep(L)
                v = np.where(ok, acq(L), -np.inf)
                j = int(np.argmax(v))
                row(method, rep, L[j], v[j], time.perf_counter() - t0, len(L), dict(frac_list_taboo_ok=float(np.mean(ok))))
            elif method in ("ga", "ga_polish"):
                cfg = AO.GAConfig(keep_log=keep_log and rep == 0)
                r = AO.optimize(acq, dom, snap["seedZ"], seed=rep, cfg=cfg, polish_on=(method == "ga_polish"),
                                taboo=taboo)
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
                    dict(strict=info.get("strict"), relaxed_exact=dom.check_exact(z, relax=True) == [],
                         taboo_ok=bool(keep(z[None])[0])))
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


def run(snap_dir, per_run=6, reps=5, workers=2, methods=None):
    """Every method at every decision point not yet in ``study.jsonl``; with ``methods``, only those methods, at every
    decision point that lacks them (to add a method to a finished study)."""
    paths = pick_snapshots(snap_dir, per_run)
    done = set()
    if ROWS.exists():
        done = {(r["snap"], r["method"]) for r in map(json.loads, open(ROWS))}
    if methods:
        todo = [p for p in paths if any((p.name, m) not in done for m in methods)]
    else:
        todo = [p for p in paths if p.name not in {sn for sn, _ in done}]
    print(len(paths), "decision points,", len(todo), "to do", flush=True)
    with ProcessPoolExecutor(workers) as ex:
        for rows in ex.map(one_snapshot, todo, [reps] * len(todo), [True] * len(todo), [methods] * len(todo)):
            with open(ROWS, "a") as fh:
                for r in rows:
                    fh.write(json.dumps(r) + "\n")
            r0 = rows[0]
            print(r0["snap"], {m: round(np.mean([r["value"] for r in rows if r["method"] == m]), 3)
                               for m in (methods or METHODS) if any(r["method"] == m for r in rows)}, flush=True)


# ================================================================================================== the report
LABEL = {"list384": "old list (384)", "list65k": "list of 65,536", "uniform384": "random search (384)",
         "uniform65k": "random search (65,536)", "ga": "GA alone", "ga_polish": "GA + gradient polish",
         "grad_relaxed": "gradients, no element limit"}
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
# one color per kind of search, the same in paired.py: categorical slots 1-4 in order (validated for color-vision
# deficiency; below 3:1 on white, so every figure has a legend or labeled rows and study.md has the tables); gray is
# context: the gradient search the element limit forbids
NEW, OLD, RAND, LONG, CTX = "#257de0", "#f47230", "#00b894", "#f2a600", "#9c9c9c"
COLOR = dict(old=OLD, list384=OLD, list65k=LONG, uniform384=RAND, uniform65k=RAND, ga=NEW, ga_polish=NEW,
             grad_relaxed=CTX)


def load_rows(path=ROWS):
    return [json.loads(l) for l in open(path)] if Path(path).exists() else []


def summarize(rows):
    """Per decision point: the best exactly feasible value any method reached (the reference), and each method's
    repeats against it (log units; exp() of a gap is the share of the best EI per dollar a method reached)."""
    by = {}
    for r in rows:
        by.setdefault(r["snap"], []).append(r)
    pts = []
    for snap, rs in sorted(by.items(), key=lambda kv: (kv[1][0]["policy"], kv[1][0]["seed"], kv[1][0]["day"])):
        ref = max(r["value"] for r in rs if r["exact"])
        p = dict(snap=snap, policy=rs[0]["policy"], seed=rs[0]["seed"], key=rs[0]["key"], day=rs[0]["day"],
                 n=rs[0]["n"], pending=rs[0]["pending"], ref=ref, kernel=rs[0]["kernel"], m={})
        for m in ("old",) + METHODS:
            rr = [r for r in rs if (r["rep"] == "old") == (m == "old") and (m == "old" or r["method"] == m)]
            if not rr:
                continue
            p["m"][m] = dict(gap=[r["value"] - ref for r in rr], value=[r["value"] for r in rr],
                             true=[r["true"] for r in rr], s=[r["s"] for r in rr], exact=[r["exact"] for r in rr],
                             k=[r["k"] for r in rr], n_eval=[r["n_eval"] for r in rr])
        pts.append(p)
    return pts


def _fmt_x(g):
    """A gap in logs as the factor of EI per dollar left behind (exp(-gap))."""
    return f"{math.exp(-g):,.2f}x" if g > -50 else "> 1e21x"


def _rule_and_truth(rows, pts):
    """The distance rule (how often the old planner's own picks broke it, what it cost the GA against the first pass
    without it) and the picks' true utilities, old list against GA + polish, point by point."""
    L = ["## The distance rule", ""]
    olds = [r for r in rows if r["rep"] == "old"]
    bad = [r for r in olds if r.get("old_pick_taboo_ok") is False]
    near = [1 - r["frac_list_taboo_ok"] for r in rows if r.get("frac_list_taboo_ok") is not None and
            r["method"] == "list384"]
    gr = [r for r in rows if r["method"] == "grad_relaxed" and "taboo_ok" in r]
    L.append(f"Every method's pick keeps {D_TAKEN} (composition features) from every design tested or in flight, "
             "`gpbo_ga`'s rule. The old planner had no such rule: at "
             f"{len(bad)} of {len(olds)} decision points its own first pick sat closer than that"
             + (f"; of its lists, a median {np.median(near):.1%} of designs did" if near else "") + "."
             + (f" The gradient search without the element limit can't take the rule as a constraint; "
                f"{sum(not r['taboo_ok'] for r in gr)} of its {len(gr)} picks broke it." if gr else ""))
    first = HERE / "notaboo" / "study.jsonl"
    if first.exists():
        R0 = load_rows(first)
        d = []
        for m in ("ga_polish", "list384"):
            a = {(r["snap"], r["rep"]): r["value"] for r in R0 if r["method"] == m and r["rep"] != "old"}
            b = {(r["snap"], r["rep"]): r["value"] for r in rows if r["method"] == m and r["rep"] != "old"}
            dd = [b[k] - a[k] for k in a if k in b]
            if dd:
                d.append(f"{LABEL.get(m, m)} by a median {np.median(dd):+.3f} (range {min(dd):+.3f} to {max(dd):+.3f})")
        if d:
            L.append("")
            L.append("Against the first pass without the rule (`notaboo/`, the same decision points and seeds), the "
                     "rule changed the log value reached by " + "; ".join(d) + ".")
    L += ["", "## The picks' true utility", "",
          "| Method | picks | share above 0 | mean | median |", "|---|---|---|---|---|"]
    for m in ("old",) + METHODS:
        T = [t for p in pts if m in p["m"] for t in p["m"][m]["true"]]
        if T:
            L.append(f"| {dict(LABEL, old="old list, the planner's own").get(m, m)} | {len(T)} | "
                     f"{np.mean(np.array(T) > 0):.0%} | {np.mean(T):.3f} | {np.median(T):.3f} |")
    w = sum(np.mean(p["m"]["ga_polish"]["true"]) > np.mean(p["m"]["old"]["true"]) + 1e-9 for p in pts
            if "ga_polish" in p["m"] and "old" in p["m"])
    l_ = sum(np.mean(p["m"]["ga_polish"]["true"]) < np.mean(p["m"]["old"]["true"]) - 1e-9 for p in pts
             if "ga_polish" in p["m"] and "old" in p["m"])
    L += ["", f"Point by point, GA + polish's picks (mean over repeats) scored higher than the old planner's own at {w} "
          f"of {len(pts)} decision points and lower at {l_}. A pick's true utility is one draw of what the lab would "
          "find, the mean of 8 makes at its own settings; a high EI per dollar is a bet on improvement, not a "
          "promise, so this is a check of direction, not of size.", ""]
    return L


def _pow10(x):
    return f"$10^{{{int(round(math.log10(x)))}}}$"


def _share_ticks(lo):
    """Ticks for a share axis that may span many decades (log scale), never crowded."""
    dec = math.floor(math.log10(lo))
    if dec > -3:
        return [t for t in (1e-3, 0.01, 0.03, 0.1, 0.25, 0.5, 1.0) if t >= lo / 1.5]
    step = max(1, math.ceil(-dec / 5))
    return [10.0 ** k for k in range(0, dec - 1, -step)][::-1]


def _factor_ticks(hi):
    """Ticks for a 'times more' axis from 1x up to hi (log scale), never crowded."""
    if hi <= 4:
        return [t for t in (1, 1.25, 1.5, 2, 3, 4) if t <= hi * 1.5]
    if hi <= 100:
        return [t for t in (1, 2, 5, 10, 30, 100) if t <= hi * 1.5]
    top = math.ceil(math.log10(hi))
    step = max(1, math.ceil(top / 5))
    return [10.0 ** k for k in range(0, top + step, step)]


def report(rows=None, out_dir=HERE):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator
    rows = load_rows() if rows is None else rows
    pts = summarize(rows)
    if not pts:
        raise SystemExit("no rows")
    ms = ("old",) + METHODS
    name = dict(LABEL, old="old list, the planner's own")
    L = ["# Issue 591: the old list against the new search at saved decision points", "",
         f"{len(pts)} decision points from the automated lab's runs (round 6c, generous stock, aluminum unless stated), "
         "each with the planner's own fitted model held fixed (its posterior, its designs in flight as kriging-believer "
         "rows, today's cost line). Every method maximizes the same function: the first pick's log EI per dollar, the "
         "value `gpbo_ga` maximizes and, up to its 1e-12 clamp, what `gpbo` ranks by. The *reference* at a decision "
         "point is the best value any method reached with a design that meets every limit. A gap of g (logs) means "
         "the method reached exp(g) of the reference's EI per dollar; the tables give exp(-g), how many times more "
         "EI per dollar the reference found. Repeats use different seeds. *True* is the truth's utility of the picked "
         "design at its own settings (the run's truth seed), the mean of 8 makes. Everything is simulated.", ""]
    L += ["## Each method over all decision points", "",
          "| Method | median left behind | worst | median repeat sd (logs) | exact | median elements | mean true | "
          "median s | designs scored |", "|---|---|---|---|---|---|---|---|---|"]
    for m in ms:
        G = [g for p in pts if m in p["m"] for g in p["m"][m]["gap"]]
        if not G:
            continue
        sds = [float(np.std(p["m"][m]["value"])) for p in pts if m in p["m"] and len(p["m"][m]["value"]) > 1]
        ex = [e for p in pts if m in p["m"] for e in p["m"][m]["exact"]]
        K = [k for p in pts if m in p["m"] for k in p["m"][m]["k"]]
        T = [t for p in pts if m in p["m"] for t in p["m"][m]["true"]]
        S = [t for p in pts if m in p["m"] for t in p["m"][m]["s"]]
        NE = [t for p in pts if m in p["m"] for t in p["m"][m]["n_eval"]]
        L.append(f"| {name[m]} | {_fmt_x(float(np.median(G)))} | {_fmt_x(float(np.min(G)))} | "
                 f"{(f'{np.median(sds):.3f}' if sds else '-')} | {np.mean(ex):.0%} | {np.median(K):.0f} | "
                 f"{np.mean(T):.3f} | {np.median(S):.2f} | {np.median(NE):,.0f} |")
    L += ["", "*Left behind*: exp(-gap), the reference's EI per dollar over the method's (1.00x: the method found the "
          "reference). *Exact*: the share of picks that meet every limit, the element count included; the gradient "
          "search without the element limit is scored on a problem the lab forbids, so its value is an upper bound "
          "that its picks can't use. The old list's own picks come from `Space.sample` and `perturb_design`, which "
          "repair by scaling down, and do not count elements.", ""]
    L += ["## Each decision point", "",
          "| Run | Day | Results | In flight | Old list | List of 65,536 | Random search (65,536) | GA | GA + polish | "
          "No element limit (elements) | Old pick's true | GA + polish true |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for p in pts:
        def cell(m):
            if m not in p["m"]:
                return "-"
            v = p["m"][m]["value"]
            return f"{np.mean(v):.3f}" + (f" ± {np.std(v):.3f}" if len(v) > 1 else "")
        kr = p["m"].get("grad_relaxed", {}).get("k", [])
        tr = lambda m: f"{np.mean(p['m'][m]['true']):.3f}" if m in p["m"] else "-"
        L.append(f"| {p['policy']} s{p['seed']} | {p['day']:.0f} | {p['n']} | {p['pending']} | {cell('old')} | "
                 f"{cell('list65k')} | {cell('uniform65k')} | {cell('ga')} | {cell('ga_polish')} | {cell('grad_relaxed')}"
                 f"{f' ({np.median(kr):.0f})' if kr else ''} | {tr('old')} | {tr('ga_polish')} |")
    L += ["", "Values are log EI per dollar (mean ± sd over the repeats).", ""]
    L += _rule_and_truth(rows, pts)
    # ---- figures
    fig, axes = plt.subplots(1, 3, figsize=(12.5, 3.9), sharey=True,
                             gridspec_kw=dict(width_ratios=[1.35, 1, 1], wspace=0.12))
    order = [m for m in ms if any(m in p["m"] for p in pts)][::-1]
    rng = np.random.default_rng(0)
    for ax, (what, xl) in zip(axes, [("gap", "EI per dollar, share of the best found (log scale)"),
                                     ("true", "true utility of the pick"), ("s", "seconds per search (log scale)")]):
        for yi, m in enumerate(order):
            if what == "s" and m == "old":                 # the planner's own time includes its model's fit
                continue
            vals = [x for p in pts if m in p["m"] for x in p["m"][m][what]]
            if what == "gap":
                vals = [math.exp(max(g, -30)) for g in vals]
            jit = rng.uniform(-0.18, 0.18, len(vals))
            ax.scatter(vals, yi + jit, s=14, color=COLOR[m], alpha=0.6, linewidths=0,
                       zorder=2)
            med = float(np.median(vals))
            ax.plot([med, med], [yi - 0.32, yi + 0.32], color=INK, lw=2, zorder=3, solid_capstyle="round")
        if what in ("gap", "s"):
            ax.set_xscale("log")
            ax.xaxis.set_minor_locator(NullLocator())
        if what == "gap":
            lo = min(math.exp(max(g, -30)) for p in pts for m in order if m in p["m"] for g in p["m"][m]["gap"])
            ax.xaxis.set_major_locator(FixedLocator(_share_ticks(lo)))
            ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:.0%}" if x >= 0.01 else _pow10(x)))
        if what == "s":
            ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:g}"))
        ax.set_xlabel(xl, color=INK2, fontsize=9)
        ax.grid(axis="x", color=GRID, lw=0.8, zorder=0)
        ax.tick_params(colors=INK2, labelsize=8.5, length=0)
        for sp_ in ax.spines.values():
            sp_.set_visible(False)
    axes[0].set_yticks(range(len(order)), [name[m] for m in order], color=INK, fontsize=9)
    axes[0].axvline(1.0, color=INK2, lw=0.8, ls=(0, (2, 2)), zorder=1)
    fig.suptitle(f"The same acquisition, maximized by each search, at {len(pts)} decision points (median: black tick; "
                 "simulated)", x=0.01, ha="left", color=INK, fontsize=11)
    fig.subplots_adjust(left=0.165, right=0.99, bottom=0.16, top=0.86, wspace=0.14)
    fig.savefig(out_dir / "study_methods.png", dpi=150)
    plt.close(fig)
    # per decision point: how much the old list left behind
    fig, ax = plt.subplots(figsize=(8.5, 3.6))
    xs = np.arange(len(pts))
    shown = (("old", "old list (the planner's own)"), ("list65k", "list of 65,536"),
             ("uniform65k", "random search (65,536)"), ("ga", "GA alone"))
    for m, lab in shown:
        col = COLOR[m]
        y = [math.exp(-float(np.mean(p["m"][m]["gap"]))) if m in p["m"] else np.nan for p in pts]
        ax.plot(xs, y, "o", color=col, ms=6, label=lab, zorder=3, mec="white", mew=1)
    ax.set_yscale("log")
    ax.yaxis.set_minor_locator(NullLocator())
    hi = np.nanmax([math.exp(-float(np.mean(p["m"][m]["gap"]))) for p in pts for m, _ in shown
                    if m in p["m"]])
    ax.yaxis.set_major_locator(FixedLocator(_factor_ticks(hi)))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: (f"{x:,g}x" if x < 1e4 else _pow10(x) + "x")))
    ax.axhline(1.0, color=INK2, lw=0.8, ls=(0, (2, 2)))
    ax.set_xticks(xs, [f"{p['policy']} s{p['seed']}\nday {p['day']:.0f}" for p in pts], fontsize=7, color=INK2,
                  rotation=90)
    ax.set_ylabel("times more EI per dollar\nin the best design found", color=INK2, fontsize=9)
    ax.grid(axis="y", color=GRID, lw=0.8, zorder=0)
    ax.tick_params(colors=INK2, labelsize=8, length=0)
    for sp_ in ax.spines.values():
        sp_.set_visible(False)
    ax.legend(frameon=False, fontsize=8.5, loc="upper left", labelcolor=INK)
    ax.set_title("What each search left behind at each decision point (simulated)", loc="left", color=INK, fontsize=11)
    fig.tight_layout()
    fig.savefig(out_dir / "study_points.png", dpi=150)
    plt.close(fig)
    (out_dir / "study.md").write_text("\n".join(L) + "\n")
    return pts


# ================================================================================================== the law
SPEED_7763 = 2.1       # an EPYC 7763 core against the reference's (9V45/9V74: out/twin6/slices/*.json ``speeds``)


def laws(rows=None, out=HERE / "laws.json"):
    """``gpbo_ga.OPT_LAW`` from the study's timed searches, CPU seconds on this runner, in two parts, since a GA
    evaluation (a vectorized population of 96) costs far less than a polish evaluation (torch, with gradients):

    * the GA (``ga`` rows): t = c0 + n_ga (g1 + g2 S N^2 / 1e4);
    * the polish (``ga_polish`` minus ``ga`` at the same snapshot and seed, which run the same GA):
      t = n_pol (p1 + p2 S N^2 / 1e4);

    N the posterior's rows (results and designs in flight), S its draws (1 for GP-BO's GP, 16 for SAASBO's mixture).
    Non-negative least squares on relative error, then divided by ``SPEED_7763`` for the reference machine."""
    from scipy.optimize import nnls
    rows = load_rows() if rows is None else rows
    by = {}
    for r in rows:
        if r["method"] in ("ga", "ga_polish") and r.get("cpu_s") is not None:
            by.setdefault((r["snap"], r["rep"]), {})[r["method"]] = r
    pairs = [d for d in by.values() if len(d) == 2]
    if len(pairs) < 4:
        raise SystemExit("too few timed pairs")
    N = np.array([d["ga"]["n"] + d["ga"]["pending"] for d in pairs], float)
    S = np.array([d["ga"]["draws"] for d in pairs], float)
    n_ga = np.array([d["ga"]["n_eval"] for d in pairs], float)
    t_ga = np.array([d["ga"]["cpu_s"] for d in pairs], float)
    n_pol = np.array([d["ga_polish"]["n_eval"] - d["ga"]["n_eval"] for d in pairs], float)
    t_pol = np.array([d["ga_polish"]["cpu_s"] - d["ga"]["cpu_s"] for d in pairs], float)
    sn2 = S * N ** 2 / 1e4

    def fit(A, t):
        c, _ = nnls(A / t[:, None], np.ones_like(t))
        return c, A @ c / t - 1

    cg, eg = fit(np.stack([np.ones_like(t_ga), n_ga, n_ga * sn2], axis=1), t_ga)
    ok = (n_pol > 0) & (t_pol > 0)
    cp, ep = fit(np.stack([n_pol[ok], n_pol[ok] * sn2[ok]], axis=1), t_pol[ok])
    pred = cg[0] + n_ga * (cg[1] + cg[2] * sn2) + np.maximum(n_pol, 0) * (cp[0] + cp[1] * sn2)
    et = pred / np.array([d["ga_polish"]["cpu_s"] for d in pairs]) - 1

    def errs(e):
        return dict(median_abs_rel_err=round(float(np.median(np.abs(e))), 4), max_abs_rel_err=round(float(np.max(np.abs(e))), 4))

    k = SPEED_7763
    law = dict(c0=cg[0] / k, ga_eval=cg[1] / k, ga_eval_sn2=cg[2] / k / 1e4, pol_eval=cp[0] / k,
               pol_eval_sn2=cp[1] / k / 1e4,
               fit=dict(pairs=len(pairs), ga=errs(eg), polish=errs(ep), total=errs(et),
                        runner="AMD EPYC 7763 (GitHub-hosted, 4 vCPUs, shared by up to seven processes: CPU seconds, "
                               "which on a shared core run long, so the law errs toward charging more)",
                        scale=f"divided by {k} (the 7763's time against the reference's, from round 6's network rows)",
                        N=[float(N.min()), float(N.max())], draws=sorted(set(S.tolist())),
                        n_ga=[float(n_ga.min()), float(n_ga.max())], n_pol=[float(n_pol.min()), float(n_pol.max())],
                        median_cpu_s=dict(ga=float(np.median(t_ga)), polish=float(np.median(t_pol)))))
    out.write_text(json.dumps(law, indent=1) + "\n")
    return law


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "laws":
        print(json.dumps(laws(), indent=1))
        sys.exit(0)
    if a[0] == "report":
        report()
        sys.exit(0)
    if a[0] == "run":
        kw = dict(per_run=6, reps=5, workers=2)
        for i, x in enumerate(a):
            if x == "--per-run":
                kw["per_run"] = int(a[i + 1])
            if x == "--reps":
                kw["reps"] = int(a[i + 1])
            if x == "--workers":
                kw["workers"] = int(a[i + 1])
            if x == "--methods":
                kw["methods"] = tuple(a[i + 1].split(","))
        run(a[1], **kw)
