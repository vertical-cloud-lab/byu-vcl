"""gpbo7's acquisition search at equal wall time, at frozen decision points rebuilt from the paired run's trace
(issue 591, round 8).

    cd vertical-lab
    python out/twin6/checks/acqopt591/round8/search/search8.py point DAY --seeds 0-7 --out DIR [--twin ROOT]
    python out/twin6/checks/acqopt591/round8/search/search8.py extra DAY --methods B1,G50,G100 --seeds 0-7 --out DIR
    python out/twin6/checks/acqopt591/round8/search/search8.py profile DAY --out DIR [--twin ROOT]
    python out/twin6/checks/acqopt591/round8/search/search8.py report --out DIR

``point``: at ``frozen.frozen_point(TRACE, "flaime_al", DAY)`` (the paired gpbo7 run, automated lab, seed 0), with the
models and acquisition ``round7/search_budget.py`` built (``frozen.build_acq``), each search below at each seed, one
thread. Every result is made exact on the lab's grid and scored exactly (``exact_value``, round 7's
``points.exact_value``), and its true utility is the twin's truth for seed 0 at the design's own settings
(``oracle.true_utility`` with ``oracle._camp("flaime_al", 0)``), averaged over ``N_DRAW`` noise draws.

* ``cur``: gpbo7 as it is (``_BO7.GA``: population 64, 25 generations, 12 seeds, one polish start of 40 iterations).
* ``A``: the same GA with old ``gpbo_ga``'s polish restored (the best 4 element sets, 3 random starts each, 150
  iterations). Its mean time sets the budget of B and C.
* ``B2``, ``B3``: k independent GA starts (population 64, ``G_k`` generations each), then that polish (3 random starts,
  150 iterations) on the best design of all k. ``G_k`` fills A's time: (T_A - one polish call) / (k x A's seconds a
  generation).
* ``C``: pymoo's ``MixedVariableGA`` (round 7's encoding, ``points.mvga``) with population 64 and ``G_C`` generations,
  then the same polish as A on its final population (``G_C`` fills A's GA seconds at its own seconds a generation).

``extra`` adds, at a point already run: ``B1`` (one GA filling A's time, then B's polish), ``G50``/``G100`` (one GA of
50 or 100 generations with gpbo7's present polish, through ``acqopt.optimize`` itself) and ``K2x25``/``K2x50`` (the
best of two GAs of 25 or 50 generations, the same evaluations as ``G50``/``G100``, with gpbo7's present polish).

The planner's GA seeds (best designs so far) and its distance rule are not used, as in round 7's ``search_budget.py``.
``profile``: cProfile of one ``cur`` search at the point (seed 0), the top functions by cumulative time and the shares
of the GA's acquisition evaluations, the polish, qLogNEI's forward pass, the backward pass, the made model and the cost
line; then the same search again without the profiler, timed by wrappers. ``point``, ``extra`` and ``profile`` write
``DIR/point_d<day>.json`` and ``DIR/profile_d<day>.json``; ``report`` merges them (or, without them, what
``DIR/search.json`` already holds) into ``DIR/search.json`` and writes the tables of ``DIR/search.md``, keeping its
hand-written notes. ``--twin ROOT`` imports ``ROOT/twin`` (a pinned copy of the package) instead of the working tree's.
Everything is simulated.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json                 # noqa: E402
import sys                  # noqa: E402
import time                 # noqa: E402
import warnings             # noqa: E402
from pathlib import Path    # noqa: E402

import numpy as np          # noqa: E402

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[5]                                         # vertical-lab
TRACE = LAB / "out/twin6/checks/acqopt591/round7/paired/runs/vertical_gpbo7_s0.trace.json.xz"
KEY = "flaime_al"
N_DRAW = 8
warnings.simplefilter("ignore")


def _setup(argv):
    root = argv[argv.index("--twin") + 1] if "--twin" in argv else str(LAB)
    sys.path.insert(0, str(HERE))
    sys.path.insert(0, root)
    import torch
    torch.set_num_threads(1)
    import twin
    return dict(twin=str(Path(twin.__file__).resolve().parent), torch=torch.__version__)


# ---------------------------------------------------------------------------------------------------- pieces
def exact_value(acq, dom, z):
    """round 7's ``points.exact_value``: exact, on the lab's 0.001 wt% grid, scored exactly."""
    if z is None:
        return None, -np.inf
    ze = dom.make_exact(z)
    zg = dom.to_grid(ze if ze is not None else z)
    zg = zg if zg is not None else z
    if dom.check_exact(zg):
        return None, -np.inf
    return zg, float(acq(zg[None])[0])


def polish_best(acq, dom, X, F, rng, top, n_rand, iters):
    """``acqopt.optimize``'s polish stage on a population (designs X, exact values F): the best design, then the
    gradient polish of the best ``top`` element sets (``n_rand`` random starts each, ``iters`` iterations), keeping a
    polished design only if it scores better."""
    from twin.opt import acqopt as AO
    ok = np.array([not dom.check_exact(x) for x in X]) & np.isfinite(F)
    if not ok.any():
        return None, -np.inf, []
    order = [i for i in np.argsort(-F) if ok[i]]
    zb, vb = X[order[0]].copy(), float(acq(X[order[0]][None])[0])
    seen, pol = set(), []
    for i in order:
        z = X[i]
        key = tuple((z[:dom.E] > 0).tolist()) + dom.polytope(z)[4]
        if key in seen:
            continue
        seen.add(key)
        zp, vp, info = AO.polish(acq, dom, z, rng, n_rand, iters)
        pol.append(dict(s=info.get("s"), value=vp if np.isfinite(vp) else None, start=float(F[i])))
        if zp is not None and vp > vb:
            zb, vb = zp, vp
        if len(seen) >= top:
            break
    return zb, vb, pol


def mvga_pop(acq, dom, seed, pop, gens):
    """round 7's ``points.mvga`` (pymoo ``MixedVariableGA``: each element a ``Binary`` present times a ``Real`` amount
    between the floor and its bound, each setting a ``Real``, every limit a constraint), returning the final
    population made exact (designs, values) rather than its best alone."""
    from pymoo.core.mixed import MixedVariableGA
    from pymoo.core.problem import Problem
    from pymoo.core.variable import Binary, Real
    from pymoo.optimize import minimize

    def to_z(xs):
        Z = np.zeros((len(xs), dom.d))
        for i, x in enumerate(xs):
            for j, e in enumerate(dom.elements):
                Z[i, j] = x[f"a_{e}"] if x[f"b_{e}"] else 0.0
            for j, v in enumerate(dom.proc):
                Z[i, dom.E + j] = x[v.name]
        return Z

    class P(Problem):
        def __init__(self):
            vars_ = {}
            for j, e in enumerate(dom.elements):
                vars_[f"b_{e}"] = Binary()
                vars_[f"a_{e}"] = Real(bounds=(dom.floor, float(dom.hi[j])))
            for j, v in enumerate(dom.proc):
                vars_[v.name] = Real(bounds=(float(dom.plo[j]), float(dom.phi[j])))
            super().__init__(vars=vars_, n_obj=1, n_ieq_constr=dom.m)

        def _evaluate(self, X, out, *a, **k):
            Z = to_z(X)
            G = dom.violations(Z)
            F = np.full(len(Z), 1e6)
            ok = ~(G > 0).any(1)
            if ok.any():
                F[ok] = -np.asarray(acq(Z[ok]), float)
            out["F"], out["G"] = F, G

    res = minimize(P(), MixedVariableGA(pop_size=pop), ("n_gen", gens), seed=int(seed), verbose=False)
    Z = to_z(list(res.pop.get("X")))
    F = -np.asarray(res.pop.get("F"), float)[:, 0]
    CV = np.asarray(res.pop.get("CV"), float)[:, 0]
    Xs, Fs = [], []
    for z, f, cv in zip(Z, F, CV):
        if cv > 0 or not np.isfinite(f) or f <= -1e5:
            continue
        ze = dom.make_exact(z)
        if ze is not None:
            Xs.append(ze)
            Fs.append(f)
    return (np.array(Xs).reshape(-1, dom.d), np.array(Fs)), int(res.algorithm.evaluator.n_eval)


def true_u(camp, dom, z, n=N_DRAW):
    """The twin's true utility (seed 0's truth) of design z at its own settings, over ``n`` noise draws."""
    from twin import oracle
    if z is None:
        return None
    des = dom.to_design(z)
    proc = {v.name: des[v.name] for v in dom.proc}
    us, det = [], None
    for i in range(n):
        u, d = oracle.true_utility(camp, des, [proc], np.random.default_rng([591, 8, i]))
        us.append(float(u))
        det = det or d
    det = {k: (round(float(v), 4) if isinstance(v, (float, np.floating)) else v) for k, v in (det or {}).items()
           if k in ("ys", "el", "rel_density", "crack_free", "feasible", "mbs")}
    return dict(mean=float(np.mean(us)), sd=float(np.std(us)), min=float(np.min(us)), max=float(np.max(us)), **det)


def describe(acq, dom, z):
    if z is None:
        return None
    p = acq.parts(z[None])
    u = dom.to_unit(z)[0, dom.E:]
    return dict(elements={e: round(float(z[i]), 3) for i, e in enumerate(dom.elements) if z[i] > 0},
                settings={v.name: round(float(z[dom.E + j]), 4) for j, v in enumerate(dom.proc)},
                log_nei=float(p["log_nei"][0]), log_p_made=float(p["log_p_made"][0]),
                at_bound=float(np.mean((u <= 0.05) | (u >= 0.95))))


# ---------------------------------------------------------------------------------------------------- the searches
def s_cur(acq, dom, s, **_):
    from twin.opt import acqopt as AO
    t0 = time.perf_counter()
    r = AO.optimize(acq, dom, None, s, AO.GAConfig(pop=64, gens=25, n_seed=12, polish_top=1, polish_rand=0,
                                                   polish_iter=40))
    return r.get("z"), dict(s=time.perf_counter() - t0, ga_s=r["ga_s"], polish_s=r.get("polish_s", 0.0),
                            ga_value=r.get("ga_value"), polish=[dict(s=p.get("s"), value=p["value"]) for p in r["polish"]])


def s_A(acq, dom, s, **_):
    from twin.opt import acqopt as AO
    t0 = time.perf_counter()
    r = AO.optimize(acq, dom, None, s, AO.GAConfig(pop=64, gens=25, n_seed=12, polish_top=4, polish_rand=3,
                                                   polish_iter=150))
    return r.get("z"), dict(s=time.perf_counter() - t0, ga_s=r["ga_s"], polish_s=r.get("polish_s", 0.0),
                            ga_value=r.get("ga_value"),
                            polish=[dict(s=p.get("s"), value=p["value"] if np.isfinite(p["value"]) else None)
                                    for p in r["polish"]])


def s_B(acq, dom, s, k, gens, top=1, n_rand=3, iters=150, **_):
    from twin.opt import acqopt as AO
    t0 = time.perf_counter()
    cfg = AO.GAConfig(pop=64, gens=gens, n_seed=12, keep_log=False)
    Xs, Fs, best = [], [], []
    for j in range(k):
        g = AO.run_ga(acq, dom, None, 10_000 + 100 * s + 10 * k + j, cfg)
        Xs.append(g["X"])
        Fs.append(g["F"])
        best.append(float(np.max(np.where(g["CV"] <= 0, g["F"], -np.inf))))
    t_ga = time.perf_counter() - t0
    t1 = time.perf_counter()
    z, v, pol = polish_best(acq, dom, np.vstack(Xs), np.concatenate(Fs), np.random.default_rng([s, 591]), top, n_rand,
                            iters)
    return z, dict(s=time.perf_counter() - t0, ga_s=t_ga, polish_s=time.perf_counter() - t1, ga_value=max(best),
                   start_values=best, polish=pol)


def s_C(acq, dom, s, gens, **_):
    t0 = time.perf_counter()
    (X, F), n_ev = mvga_pop(acq, dom, s, 64, gens)
    t_ga = time.perf_counter() - t0
    t1 = time.perf_counter()
    z, v, pol = polish_best(acq, dom, X, F, np.random.default_rng([s, 591]), 4, 3, 150)
    return z, dict(s=time.perf_counter() - t0, ga_s=t_ga, polish_s=time.perf_counter() - t1,
                   ga_value=float(F.max()) if len(F) else None, mvga_evals=n_ev, polish=pol)


def s_opt(acq, dom, s, gens, top, n_rand, iters, **_):
    """``acqopt.optimize`` itself (the planner's own path) at another budget: one GA, population 64."""
    from twin.opt import acqopt as AO
    t0 = time.perf_counter()
    r = AO.optimize(acq, dom, None, s, AO.GAConfig(pop=64, gens=gens, n_seed=12, polish_top=top, polish_rand=n_rand,
                                                   polish_iter=iters, keep_log=False))
    return r.get("z"), dict(s=time.perf_counter() - t0, ga_s=r["ga_s"], polish_s=r.get("polish_s", 0.0),
                            ga_value=r.get("ga_value"),
                            polish=[dict(s=p.get("s"), value=p["value"] if np.isfinite(p["value"]) else None)
                                    for p in r["polish"]])


SEARCH = dict(cur=s_cur, A=s_A, B2=s_B, B3=s_B, C=s_C, B1=s_opt, G50=s_opt, G100=s_opt, K2x25=s_B, K2x50=s_B,
              G25np=s_opt, G50np=s_opt, G75np=s_opt, G100np=s_opt)
EXTRA = dict(G50=dict(gens=50, top=1, n_rand=0, iters=40), G100=dict(gens=100, top=1, n_rand=0, iters=40),
             B1=dict(top=1, n_rand=3, iters=150), K2x25=dict(k=2, gens=25, top=1, n_rand=0, iters=40),
             K2x50=dict(k=2, gens=50, top=1, n_rand=0, iters=40),
             # round 8, after the study: the GA alone (polish_top=0 turns the polish off in acqopt.optimize)
             G50np=dict(gens=50, top=0, n_rand=0, iters=40), G75np=dict(gens=75, top=0, n_rand=0, iters=40),
             G100np=dict(gens=100, top=0, n_rand=0, iters=40), G25np=dict(gens=25, top=0, n_rand=0, iters=40))


def _seeds(spec):
    if "-" in spec:
        a, b = spec.split("-")
        return list(range(int(a), int(b) + 1))
    return [int(x) for x in spec.split(",")]


def run_point(day, seeds, outdir, env):
    import frozen
    from twin import oracle
    t0 = time.perf_counter()
    P = frozen.frozen_point(TRACE, KEY, day)
    acq, dom = frozen.build_acq(P, KEY)
    t_build = time.perf_counter() - t0
    camp = oracle._camp(KEY, seed=0)
    acq(dom.sample_uniform(64, np.random.default_rng(0)))           # warm-up (first-call costs)
    info = {k: v for k, v in P["info"].items() if k != "inflight_ids"}
    out = dict(day=day, env=env, point=info, build_s=round(t_build, 2), n_base_kept=acq.n_base_kept,
               n_pend_kept=acq.n_pend, runs=[], calib={})
    # the decision's own first pick (the run's models were conditioned, not refitted; its cost line was the lab's)
    lp = (info.get("decision_log") or {}).get("picks") or []
    if lp:
        z = np.asarray(lp[0]["z"], float)
        zg, v = exact_value(acq, dom, z)
        out["logged_pick"] = dict(logged_log_nei=lp[0]["log_nei"], logged_log_p_made=lp[0]["log_p_made"],
                                  value_here=v, **(describe(acq, dom, zg) or {}), true=true_u(camp, dom, zg))
        print("logged pick", {k: out["logged_pick"][k] for k in ("logged_log_nei", "log_nei", "value_here")},
              out["logged_pick"]["true"], flush=True)

    def one(name, s, **kw):
        n0 = acq.n_eval
        z, r = SEARCH[name](acq, dom, s, **kw)
        n_ev = acq.n_eval - n0
        zg, v = exact_value(acq, dom, z)
        rec = dict(method=name, seed=s, value=v, evals=int(n_ev), **{k: (round(x, 3) if isinstance(x, float) else x)
                                                                      for k, x in r.items()},
                   design=describe(acq, dom, zg), true=true_u(camp, dom, zg), **kw)
        out["runs"].append(rec)
        print(f"d{day} {name} s{s} value {v:.3f} {rec['s']:.1f} s (ga {rec['ga_s']:.1f}, polish {rec['polish_s']:.1f}) "
              f"evals {n_ev} true {rec['true']['mean'] if rec['true'] else None}", flush=True)
        (outdir / f"point_d{int(day)}.json").write_text(json.dumps(out, default=float, indent=1))
        return rec

    # calibration: A at the first two seeds, MixedVariableGA's seconds a generation
    cal = [one("A", s) for s in seeds[:2]]
    T_A = float(np.mean([r["s"] for r in cal]))
    t_gen = float(np.mean([r["ga_s"] for r in cal])) / 25.0
    t_pol1 = float(np.mean([r["polish"][0]["s"] for r in cal if r["polish"]]))
    T_pol = float(np.mean([r["polish_s"] for r in cal]))
    t1 = time.perf_counter()
    mvga_pop(acq, dom, 999, 64, 25)
    t_gen_mv = (time.perf_counter() - t1) / 25.0
    G = {k: max(1, int(round((T_A - t_pol1) / (k * t_gen)))) for k in (2, 3)}
    G_C = max(2, int(round((T_A - T_pol) / t_gen_mv)))
    out["calib"] = dict(T_A=T_A, ga_s_per_gen=t_gen, polish_call_s=t_pol1, polish_A_s=T_pol, mvga_s_per_gen=t_gen_mv,
                        G_B2=G[2], G_B3=G[3], G_C=G_C)
    print("calib", out["calib"], flush=True)
    for s in seeds:
        one("cur", s)
        if s not in seeds[:2]:
            one("A", s)
        one("B2", s, k=2, gens=G[2])
        one("B3", s, k=3, gens=G[3])
        one("C", s, gens=G_C)
    return out


def run_extra(day, methods, seeds, outdir, env):
    """More searches at a point already run (``point``): its calibration is reused (``B1``: one GA filling A's time,
    G = (T_A - one polish call) / A's seconds a generation, then the polish of B). ``cur`` at the first seed is
    searched again first: the same value shows the acquisition was rebuilt identically."""
    import frozen
    from twin import oracle
    f = outdir / f"point_d{int(day)}.json"
    out = json.loads(f.read_text()) if f.exists() else [p for p in _load_raw(outdir)[0] if int(p["day"]) == int(day)][0]
    P = frozen.frozen_point(TRACE, KEY, day)
    acq, dom = frozen.build_acq(P, KEY)
    camp = oracle._camp(KEY, seed=0)
    acq(dom.sample_uniform(64, np.random.default_rng(0)))
    c = out["calib"]
    c["G_B1"] = max(1, int(round((c["T_A"] - c["polish_call_s"]) / c["ga_s_per_gen"])))
    z, _ = s_cur(acq, dom, seeds[0])
    v = exact_value(acq, dom, z)[1]
    v0 = [r["value"] for r in out["runs"] if r["method"] == "cur" and r["seed"] == seeds[0]][0]
    out.setdefault("extra_check", []).append(dict(seed=seeds[0], value_again=v, value_before=v0, same=bool(v == v0)))
    print("rebuilt acquisition check", out["extra_check"][-1], flush=True)
    for s in seeds:
        for m in methods:
            kw = dict(EXTRA[m])
            if m == "B1":
                kw["gens"] = c["G_B1"]
            n0 = acq.n_eval
            z, r = SEARCH[m](acq, dom, s, **kw)
            zg, v = exact_value(acq, dom, z)
            rec = dict(method=m, seed=s, value=v, evals=int(acq.n_eval - n0),
                       **{k: (round(x, 3) if isinstance(x, float) else x) for k, x in r.items()},
                       design=describe(acq, dom, zg), true=true_u(camp, dom, zg), **kw)
            out["runs"].append(rec)
            print(f"d{day} {m} s{s} value {v:.3f} {rec['s']:.1f} s (ga {rec['ga_s']:.1f}, polish {rec['polish_s']:.1f}) "
                  f"evals {rec['evals']} true {rec['true']['mean'] if rec['true'] else None}", flush=True)
            f.write_text(json.dumps(out, default=float, indent=1))
    return out


# ---------------------------------------------------------------------------------------------------- the profile
def run_profile(day, outdir, env, n_top=25):
    import cProfile
    import pstats

    import frozen
    import torch
    from twin.opt import acqopt as AO
    P = frozen.frozen_point(TRACE, KEY, day)
    acq, dom = frozen.build_acq(P, KEY)
    acq(dom.sample_uniform(64, np.random.default_rng(0)))
    cfg = AO.GAConfig(pop=64, gens=25, n_seed=12, polish_top=1, polish_rand=0, polish_iter=40)
    pr = cProfile.Profile()
    t0 = time.perf_counter()
    pr.enable()
    r = AO.optimize(acq, dom, None, 0, cfg)
    pr.disable()
    wall_prof = time.perf_counter() - t0
    st = pstats.Stats(pr)
    S = st.stats

    def short(k):
        f, ln, fn = k
        p = f.replace("\\", "/")
        for cut in ("site-packages/", "/twin/"):
            if cut in p:
                p = ("twin/" if cut == "/twin/" else "") + p.split(cut, 1)[1]
        return f"{p}:{ln}({fn})"

    root = [k for k in S if k[2] == "optimize" and k[0].endswith("acqopt.py")][0]
    total = S[root][3]
    top = sorted(S.items(), key=lambda kv: -kv[1][3])
    rows = [dict(fn=short(k), ncalls=v[1], tottime=round(v[2], 3), cumtime=round(v[3], 3),
                 share=round(v[3] / total, 3)) for k, v in top[:n_top + 8]
            if v[3] <= total * 1.0001][:n_top]
    own = [dict(fn=short(k), ncalls=v[1], tottime=round(v[2], 3), share=round(v[2] / total, 3))
           for k, v in sorted(S.items(), key=lambda kv: -kv[1][2])[:15]]

    def cum(pred):
        return sum(v[3] for k, v in S.items() if pred(k))

    def from_caller(pred, cpred):
        t = 0.0
        for k, v in S.items():
            if pred(k):
                t += sum(c[3] for ck, c in v[4].items() if cpred(ck))
        return t

    is_acq_call = lambda k: k[0].endswith("bo7.py") and k[2] == "__call__"                    # noqa: E731
    shares = dict(
        total_s=total,
        ga=cum(lambda k: k[0].endswith("acqopt.py") and k[2] == "run_ga"),
        ga_acq_evals=from_caller(is_acq_call, lambda ck: ck[0].endswith("acqopt.py") and ck[2] == "_evaluate"),
        ga_violations=from_caller(lambda k: k[0].endswith("acqopt.py") and k[2] == "violations",
                                  lambda ck: ck[2] == "_evaluate"),
        polish=cum(lambda k: k[0].endswith("acqopt.py") and k[2] == "polish"),
        qlognei_forward=cum(lambda k: k[0].endswith("monte_carlo.py") and k[2] == "forward"),
        qlognei_posterior=from_caller(lambda k: k[2] == "posterior",
                                      lambda ck: ck[0].endswith("logei.py") and ck[2] == "_get_samples_and_objectives"),
        backward=cum(lambda k: k[0].endswith("autograd/__init__.py") and k[2] == "grad"),
        made_model=cum(lambda k: k[0].endswith("bo7.py") and k[2] == "log_p"),
        cost_model=cum(lambda k: k[0].endswith("acqopt.py") and k[2] in ("torch",) and k[1] > 500),
        check_exact=cum(lambda k: k[0].endswith("acqopt.py") and k[2] == "check_exact"),
        scipy_minimize=cum(lambda k: k[0].endswith("_minimize.py") and k[2] == "minimize"),
    )
    shares = {k: (round(v, 3) if k == "total_s" else dict(s=round(v, 3), share=round(v / total, 3)))
              for k, v in shares.items()}
    # the same search without the profiler, timed by wrappers (phase: GA or polish)
    acq2, _ = frozen.build_acq(P, KEY)
    acq2(dom.sample_uniform(64, np.random.default_rng(0)))
    T, N = {}, {}
    phase = ["other"]

    def timed(name, f):
        def g(*a, **k):
            t = time.perf_counter()
            try:
                return f(*a, **k)
            finally:
                key = f"{name}@{phase[0]}"
                T[key] = T.get(key, 0.0) + time.perf_counter() - t
                rows_ = a[0].shape[0] if a and hasattr(a[0], "shape") and len(a[0].shape) else 1
                c = N.setdefault(key, [0, 0])
                c[0] += 1
                c[1] += int(rows_)
        return g

    def phased(name, f):
        def g(*a, **k):
            old = phase[0]
            phase[0] = name
            t = time.perf_counter()
            try:
                return f(*a, **k)
            finally:
                T[name] = T.get(name, 0.0) + time.perf_counter() - t
                phase[0] = old
        return g

    class Timed:
        def __init__(self, inner):
            self.inner = inner

        def __call__(self, Z, chunk=None):
            return timed("acq_call", self.inner.__call__)(Z, chunk)

        def torch_unit(self, X):
            return self.inner.torch_unit(X)

        def parts(self, Z):
            return self.inner.parts(Z)

        @property
        def n_eval(self):
            return self.inner.n_eval

    acq2.acqf.forward = timed("qlognei_forward", acq2.acqf.forward)
    acq2.made.log_p = timed("made_model", acq2.made.log_p)
    acq2.cost.torch = timed("cost_model", acq2.cost.torch)
    grad0, run_ga0, polish0 = torch.autograd.grad, AO.run_ga, AO.polish
    torch.autograd.grad = timed("backward", grad0)
    AO.run_ga, AO.polish = phased("ga", run_ga0), phased("polish", polish0)
    try:
        t0 = time.perf_counter()
        r2 = AO.optimize(Timed(acq2), dom, None, 0, cfg)
        wall = time.perf_counter() - t0
    finally:
        torch.autograd.grad, AO.run_ga, AO.polish = grad0, run_ga0, polish0
    timers = dict(total_s=round(wall, 3), **{k: dict(s=round(v, 3), share=round(v / wall, 3), calls=N.get(k, [0, 0])[0],
                                                     rows=N.get(k, [0, 0])[1]) for k, v in sorted(T.items())})
    res = dict(day=day, env=env, config=cfg.state(), value=r["value"], value_unprofiled=r2["value"],
               wall_profiled_s=round(wall_prof, 3), evals=int(acq.n_eval), n_base_kept=acq.n_base_kept,
               n_pend_kept=acq.n_pend, rows=P["info"]["rows"], top=rows, top_own=own, shares=shares, timers=timers)
    (outdir / f"profile_d{int(day)}.json").write_text(json.dumps(res, default=float, indent=1))
    print(json.dumps(dict(shares=shares, timers=timers), indent=1))
    for x in rows:
        print(f"{x['cumtime']:8.3f} {x['share']:6.3f} {x['tottime']:8.3f} {x['ncalls']:>8} {x['fn']}")
    print("by own time")
    for x in own:
        print(f"{x['tottime']:8.3f} {x['share']:6.3f} {x['ncalls']:>8} {x['fn']}")
    return res


# ---------------------------------------------------------------------------------------------------- the report
METHODS = ("cur", "G50", "K2x25", "G100", "K2x50", "A", "B1", "B2", "B3", "C", "G25np", "G50np", "G75np", "G100np")


def summarize(pt):
    S = {}
    for m in METHODS:
        rs = sorted([r for r in pt["runs"] if r["method"] == m], key=lambda r: r["seed"])
        if not rs:
            continue
        v = np.array([r["value"] for r in rs], float)
        g = np.array([r["ga_value"] if r.get("ga_value") is not None else np.nan for r in rs], float)
        tu = np.array([r["true"]["mean"] if r["true"] else np.nan for r in rs], float)
        S[m] = dict(n=len(rs), mean=float(np.mean(v)), min=float(np.min(v)), max=float(np.max(v)),
                    spread=float(np.ptp(v)), sd=float(np.std(v, ddof=1)) if len(v) > 1 else 0.0,
                    s_mean=float(np.mean([r["s"] for r in rs])), s_min=float(np.min([r["s"] for r in rs])),
                    s_max=float(np.max([r["s"] for r in rs])),
                    ga_s=float(np.mean([r["ga_s"] for r in rs])), polish_s=float(np.mean([r["polish_s"] for r in rs])),
                    polish_gain=float(np.nanmean(v - g)), evals=float(np.mean([r["evals"] for r in rs])),
                    true_mean=float(np.nanmean(tu)), true_min=float(np.nanmin(tu)), true_max=float(np.nanmax(tu)),
                    true_n_positive=int(np.sum(tu > 0)),
                    true_per_seed=[None if not np.isfinite(x) else round(float(x), 4) for x in tu],
                    value_per_seed=[round(float(x), 3) for x in v], seeds=[r["seed"] for r in rs],
                    gens=rs[0].get("gens"), element_sets=len({tuple(sorted(r["design"]["elements"])) for r in rs
                                                               if r["design"]}))
    v = np.array([r["value"] for r in pt["runs"]], float)
    tu = np.array([r["true"]["mean"] if r["true"] else np.nan for r in pt["runs"]], float)
    bins = []
    for lo, hi in BINS:
        m = (v > lo) & (v <= hi) & np.isfinite(tu)
        if m.any():
            bins.append(dict(lo=lo, hi=hi, n=int(m.sum()), true_mean=float(tu[m].mean()),
                             share_positive=float((tu[m] > 0).mean())))
    from scipy.stats import spearmanr
    ok = np.isfinite(tu)
    rho = spearmanr(v[ok], tu[ok]) if np.ptp(tu[ok]) > 0 else None
    S["_value_vs_true"] = dict(n=int(ok.sum()), bins=bins, spearman=None if rho is None else float(rho.statistic),
                               p=None if rho is None else float(rho.pvalue))
    return S


def _load_raw(outdir):
    """The runs: ``point_d*.json`` and ``profile_d*.json`` if present (written by ``point``, ``extra``, ``profile``),
    else the ones merged into ``search.json``."""
    pts = [json.loads(p.read_text()) for p in sorted(outdir.glob("point_d*.json"), key=lambda p: int(p.stem[7:]))]
    prof = [json.loads(p.read_text()) for p in sorted(outdir.glob("profile_d*.json"))]
    f = outdir / "search.json"
    if f.exists() and not (pts and prof):
        old = json.loads(f.read_text())
        pts = pts or [{k: v for k, v in p.items() if k != "summary"} for p in old["points"]]
        prof = prof or old["profiles"]
    return pts, prof


BINS = ((-10.8, 0.0), (-11.2, -10.8), (-11.6, -11.2), (-12.2, -11.6), (-99.0, -12.2))
NOTES = "<!-- notes: hand-written below this line; kept when the report is written again -->"


def report(outdir):
    pts, prof = _load_raw(outdir)
    res = dict(points=[dict(summary=summarize(p), **p) for p in pts], profiles=prof)
    (outdir / "search.json").write_text(json.dumps(res, default=float, indent=1))
    lab = dict(cur="gpbo7 now: GA 64 x 25, polish 1 start x 40", A="A: GA 64 x 25, polish 4 x (1 + 3) x 150",
               G50="GA 64 x 50, polish 1 start x 40", G100="GA 64 x 100, polish 1 start x 40",
               K2x25="best of 2 GAs (64 x 25), polish 1 start x 40", K2x50="best of 2 GAs (64 x 50), polish 1 start x 40",
               B1="B1: one GA (64 x {g}), polish of the best (1 + 3) x 150",
               B2="B2: best of 2 GAs (64 x {g}), polish of the best (1 + 3) x 150",
               B3="B3: best of 3 GAs (64 x {g}), polish of the best (1 + 3) x 150",
               C="C: MixedVariableGA 64 x {g}, polish 4 x (1 + 3) x 150",
               G25np="GA 64 x 25, no polish", G50np="GA 64 x 50, no polish (gpbo7 from round 8)",
               G75np="GA 64 x 75, no polish", G100np="GA 64 x 100, no polish")
    L = ["# gpbo7's acquisition search at equal wall time (issue 591, round 8)", "",
         "Frozen decision points of the paired gpbo7 run (automated lab, seed 0, aluminum), rebuilt from its trace "
         "(`frozen.py`); models and acquisition as round 7's `search_budget.py` built them (cost held at $1000). "
         "Log acquisition: exact, on the 0.001 wt% grid. True utility: the twin's truth for seed 0 at the design's own "
         "settings (`oracle.true_utility`), mean of 8 noise draws. One thread each, `twin/` at commit "
         f"{(pts[0]['env'].get('commit') if pts else None)}. Everything is simulated.", "",
         "| Point | Rows: strength, porosity | Designs tested | Lots (failed) | In flight | Best measured utility |",
         "|---|---|---|---|---|---|"]
    for p in res["points"]:
        i, g = p["point"], p["point"].get("decision_log") or {}
        L.append(f"| day {p['day']:g}, rebuilt / decision log | {i['rows']['ys']}, {i['rows']['log_por']} / "
                 f"{g.get('n_q', {}).get('ys')}, {g.get('n_q', {}).get('log_por')} | {i['n_base']} / {g.get('n_base')} | "
                 f"{i['n_lots']} ({i['n_fail_lots']}) / {g.get('n_lots')} ({g.get('n_fail_lots')}) | {i['pending']} / "
                 f"{g.get('pending')} | {i['best_obs']:.4f} / {g.get('best_obs', float('nan')):.4f} |")
    L.append("")
    for p in res["points"]:
        S, i, c = p["summary"], p["point"], p["calib"]
        L += [f"## Day {p['day']:g}", "",
              f"A's mean time {c['T_A']:.1f} s sets B's and C's budgets (calibrated on A's first two seeds; the machine "
              "was shared, so seconds vary by up to 2x between seeds).", "",
              "| Search | Log acq. mean (min, max) | Spread | Polish gain | s / search (min-max) | True utility mean "
              "(min-max), > 0 | Element sets |", "|---|---|---|---|---|---|---|"]
        for m in METHODS:
            if m not in S:
                continue
            x = S[m]
            L.append(f"| {lab[m].format(g=x['gens'])} | {x['mean']:.3f} ({x['min']:.3f}, {x['max']:.3f}) | "
                     f"{x['spread']:.3f} | {x['polish_gain']:+.3f} | {x['s_mean']:.1f} ({x['s_min']:.1f}-{x['s_max']:.1f}) | "
                     f"{x['true_mean']:.3f} ({x['true_min']:.3f}-{x['true_max']:.3f}), {x['true_n_positive']}/{x['n']} | "
                     f"{x['element_sets']} |")
        L.append("")
        if any(S[m]["true_max"] > 0 for m in METHODS if m in S):
            seeds = S["cur"]["seeds"]
            L += ["Per seed, log acquisition / true utility:", "",
                  "| Search | " + " | ".join(f"seed {s}" for s in seeds) + " |", "|---" * (len(seeds) + 1) + "|"]
            for m in METHODS:
                if m in S:
                    L.append(f"| {m} | " + " | ".join(f"{a:.2f} / {b:.2f}" for a, b in
                                                      zip(S[m]["value_per_seed"], S[m]["true_per_seed"])) + " |")
            vt = S["_value_vs_true"]
            L += ["", f"All {vt['n']} searches pooled (Spearman {vt['spearman']:.2f}, p = {vt['p']:.1g}):", "",
                  "| Log acquisition of the pick | Picks | True utility mean | Share above 0 |", "|---|---|---|---|"]
            for bn in vt["bins"]:
                lo = "" if bn["lo"] <= -90 else f"{bn['lo']:g} < "
                L.append(f"| {lo}value <= {bn['hi']:g} | {bn['n']} | {bn['true_mean']:.3f} | {bn['share_positive']:.2f} |")
            L.append("")
        else:
            L += ["Every pick at this point is infeasible in the truth (density below the bar): true utility 0 for "
                  "every search and seed.", ""]
    for pf in prof:
        L += [f"## Profile: one search at day {pf['day']:g}, gpbo7 as it is", "",
              f"cProfile: {pf['shares']['total_s']:.1f} s profiled; the same search unprofiled, timed by wrappers: "
              f"{pf['timers']['total_s']:.1f} s ({pf['evals']} acquisition evaluations; {pf['n_base_kept']} baseline and "
              f"{pf['n_pend_kept']} pending designs kept).", "",
              "| Part | Share, cProfile | Share, wall timers |", "|---|---|---|"]
        tm = pf["timers"]
        tsh = lambda *ks: sum(tm[k]["share"] for k in ks if k in tm)                     # noqa: E731
        rows = [("GA (all)", "ga", tsh("ga")), ("GA's acquisition evaluations", "ga_acq_evals", tsh("acq_call@ga")),
                ("polish (all)", "polish", tsh("polish")),
                ("qLogNEI forward (GA + polish)", "qlognei_forward",
                 tsh("qlognei_forward@ga", "qlognei_forward@polish", "qlognei_forward@other")),
                ("  of which the joint posterior (baseline + pending + candidate)", "qlognei_posterior", None),
                ("backward pass (polish)", "backward", tsh("backward@polish")),
                ("made model (P(made))", "made_model", tsh("made_model@ga", "made_model@polish", "made_model@other")),
                ("cost line", "cost_model", tsh("cost_model@ga", "cost_model@polish", "cost_model@other"))]
        for lbl, k, t in rows:
            L.append(f"| {lbl} | {pf['shares'][k]['share']:.3f} | " + ("–" if t is None else f"{t:.3f}") + " |")
        fg, fp = tm.get("qlognei_forward@ga", {}), tm.get("qlognei_forward@polish", {})
        if fg and fp:
            L += ["", f"Forward pass: {1000 * fg['s'] / max(fg['calls'], 1):.0f} ms a GA call of "
                  f"{fg['rows'] / max(fg['calls'], 1):.0f} designs ({1000 * fg['s'] / max(fg['rows'], 1):.2f} ms a design); "
                  f"{1000 * fp['s'] / max(fp['calls'], 1):.1f} ms a polish call of one design, plus "
                  f"{1000 * tm.get('backward@polish', {}).get('s', 0) / max(fp['calls'], 1):.1f} ms backward."]
        L += ["", "Top functions by cumulative time (cProfile):", "",
              "| Cumulative s | Share | Own s | Calls | Function |", "|---|---|---|---|---|"]
        for x in pf["top"]:
            L.append(f"| {x['cumtime']:.2f} | {x['share']:.3f} | {x['tottime']:.2f} | {x['ncalls']} | `{x['fn']}` |")
        if pf.get("top_own"):
            L += ["", "Top functions by own time:", "", "| Own s | Share | Calls | Function |", "|---|---|---|---|"]
            for x in pf["top_own"][:10]:
                L.append(f"| {x['tottime']:.2f} | {x['share']:.3f} | {x['ncalls']} | `{x['fn']}` |")
        L.append("")
    f = outdir / "search.md"
    old = f.read_text() if f.exists() else ""
    tail = old[old.index(NOTES):] if NOTES in old else NOTES + "\n"
    f.write_text("\n".join(L) + "\n" + tail)
    print("\n".join(L))


def main(argv):
    outdir = Path(argv[argv.index("--out") + 1]) if "--out" in argv else HERE
    outdir.mkdir(parents=True, exist_ok=True)
    if argv[0] == "report":
        return report(outdir)
    env = _setup(argv)
    env["commit"] = os.environ.get("R8_COMMIT")
    day = float(argv[1])
    if argv[0] == "point":
        seeds = _seeds(argv[argv.index("--seeds") + 1]) if "--seeds" in argv else list(range(8))
        return run_point(day, seeds, outdir, env)
    if argv[0] == "profile":
        return run_profile(day, outdir, env)
    if argv[0] == "extra":
        seeds = _seeds(argv[argv.index("--seeds") + 1]) if "--seeds" in argv else list(range(8))
        return run_extra(day, argv[argv.index("--methods") + 1].split(","), seeds, outdir, env)
    raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
