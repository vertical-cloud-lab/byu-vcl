"""Where gpbo7's gain comes from: its acquisition with one part switched off at a time, at frozen decision points of
the paired run (issue 591, round 8, item 5).

    cd vertical-lab
    python out/twin6/checks/acqopt591/round8/ablate/ablate.py point DAY [--seeds 0-7] [--variants full,no_made,...]
    python out/twin6/checks/acqopt591/round8/ablate/ablate.py merge OTHER/point_dDAY.json [...]
    python out/twin6/checks/acqopt591/round8/ablate/ablate.py remade [POINT.json ...]
    python out/twin6/checks/acqopt591/round8/ablate/ablate.py report

``point``: at ``frozen.frozen_point(TRACE, "flaime_al", DAY)`` (round 8's ``search/frozen.py``: the paired gpbo7 run,
automated lab, seed 0), the models fitted as ``frozen.build_acq`` fits them (one ``bo7.Fit`` per quantity, the
``bo7.MadeModel`` on the lots, the cost held at $1000, 128 QMC samples, acquisition seed 0), then each variant's
acquisition (``bo7.Acq``'s round 8 switches) searched by gpbo7's present GA (``acqopt.optimize``, population 64, 50
generations, 12 seeds, no polish) at each search seed, one thread. As in ``search/search8.py``, the planner's GA seeds
and its distance rule are not used. Each pick is made exact on the lab's grid (``search8.exact_value``) and scored:

* by its own acquisition and by the full one (``full``), on which every variant is compared;
* by the truth (``search8.true_u``): the twin's true utility for seed 0 at the pick's own settings, a lot atomized at
  the true liquidus, mean of 8 noise draws (common to every pick);
* by the truth's atomizer (``made_truth``): the share of ``N_MADE`` simulated lots that give the 30 g a print needs.

The variants (``VARIANTS``):

* ``full``: gpbo7's acquisition as it is, log qLogNEI (constraints: the density bar, crack-free) + log P(made) - log
  cost.
* ``no_made`` (a): without log P(made).
* ``no_density`` (b): qLogNEI without its two constraints (porosity under the 0.995 bar and crack density under 0.05);
  the utility is valued as if every part met them.
* ``score_gp`` (c): one ``SingleTaskGP`` (``bo7.Fit``, the same fitting) of the planner's own score, in place of the
  four quantity models: the objective is that output and there are no constraints (the bar is inside the score). Its
  rows (``score_rows``): one per build at the build's settings, as the porosity model's: the tested builds at their
  measured utility (``bo7.data_al``'s ``obs``), and the untested builds whose density or crack reading already puts
  their score at 0 (density below 0.995 or crack density 0.05 or more) at 0. An untested build that met both bars (its
  test not yet back) has no score and is left out. qLogNEI's baseline is the designs tested, as in ``full``.
* ``score_gp_tested`` (c, sensitivity): the same with the tested builds' rows only.
* ``best_f`` (d): BoTorch's ``qLogExpectedImprovement`` at the best observed utility in place of qLogNEI (the same
  objective, constraints, samples and designs in flight).

``report`` merges ``point_d*.json`` into ``ablate.json`` and writes the tables of ``ablate.md`` (hand-written notes
below its marker are kept). Everything is simulated.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json                 # noqa: E402
import math                 # noqa: E402
import subprocess           # noqa: E402
import sys                  # noqa: E402
import time                 # noqa: E402
import warnings             # noqa: E402
from pathlib import Path    # noqa: E402

import numpy as np          # noqa: E402

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[5]                                         # vertical-lab
SEARCH = HERE.parent / "search"
TRACE = LAB / "out/twin6/checks/acqopt591/round7/paired/runs/vertical_gpbo7_s0.trace.json.xz"
KEY = "flaime_al"
MC = 128
N_MADE = 32
GA = dict(pop=64, gens=50, n_seed=12, polish_top=0, polish_rand=0, polish_iter=40, keep_log=False)  # bo7._BO7.GA
VARIANTS = ("full", "no_made", "no_density", "score_gp", "score_gp_tested", "best_f")
LABEL = dict(full="gpbo7 as it is", no_made="(a) no P(made)", no_density="(b) no density or crack constraints",
             score_gp="(c) one GP of the score", score_gp_tested="(c') one GP of the score, tested builds only",
             best_f="(d) qLogEI at the best observed utility")
warnings.simplefilter("ignore")


def _setup():
    sys.path.insert(0, str(SEARCH))
    sys.path.insert(0, str(LAB))
    import torch
    torch.set_num_threads(1)
    import twin
    try:
        commit = subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], cwd=LAB, capture_output=True,
                                text=True).stdout.strip()
    except Exception:                                         # noqa: BLE001
        commit = None
    import botorch
    return dict(twin=str(Path(twin.__file__).resolve().parent), torch=torch.__version__, botorch=botorch.__version__,
                commit=commit)


# ---------------------------------------------------------------------------------------------------- the models
def score_rows(P, tested_only=False):
    """The score each build got: (X, Y, counts). One row a build (the porosity model's rows, in its order); a tested
    build at its measured utility, an untested one at 0 if its density or crack reading is past the planner's bar
    (``policies.al_obs_utility``: density 0.995, crack-free below 0.05), else (a test still to come) left out."""
    from twin.opt import bo7
    Xb, ob = P["base"], P["obs"]
    Xq, Yp = P["q"]["log_por"]
    Yc = P["q"]["log_crack"][1]
    lp = math.log(1.0 - bo7.AL_DENSE)
    lc = math.log(bo7.CRACK_FREE + bo7.CRACK_OFF)
    X, Y = [], []
    n = dict(tested=0, zero_untested=0, left_out=0)
    for x, yp, yc in zip(Xq, Yp, Yc):
        hit = np.where(np.all(Xb == x, axis=1))[0]
        if len(hit):
            X.append(x)
            Y.append(float(ob[hit[0]]))
            n["tested"] += 1
        elif tested_only:
            n["left_out"] += 1
        elif yp > lp + 1e-12 or yc >= lc - 1e-12:
            X.append(x)
            Y.append(0.0)
            n["zero_untested"] += 1
        else:
            n["left_out"] += 1
    n["rows"] = len(Y)
    n["positive"] = int(np.sum(np.array(Y) > 0))
    return np.array(X).reshape(-1, Xq.shape[1]), np.array(Y), n


def fit_models(P, dom):
    """``frozen.build_acq``'s models (the same seeds), and the score GPs of variant (c)."""
    from twin.opt import bo7
    out, t = {}, {}
    for k, (X, Y) in P["q"].items():
        t0 = time.process_time()
        f = bo7.Fit(k, "gp", n_min=2)
        f.update(X, Y)
        out[k] = f.model
        t[k] = round(time.process_time() - t0, 3)
    t0 = time.process_time()
    made = bo7.MadeModel(list(range(dom.E + 3)))
    made.update(P["made"][0], P["made"][1])
    t["made"] = round(time.process_time() - t0, 3)
    score = {}
    for name, only in (("score_gp", False), ("score_gp_tested", True)):
        X, Y, n = score_rows(P, only)
        t0 = time.process_time()
        f = bo7.Fit(bo7.SCORE, "gp", n_min=2)
        f.update(X, Y)
        score[name] = (f.model, dict(n, hyper=f.hyper()))
        t[name] = round(time.process_time() - t0, 3)
    return out, made, score, t


def build(variant, P, dom, models, made, score):
    from twin.opt import acqopt as AO
    from twin.opt import bo7
    kw = dict(seed=0, mc=MC)
    m = models
    if variant == "no_made":
        kw["use_made"] = False
    elif variant == "no_density":
        kw["constraints"] = False
    elif variant in ("score_gp", "score_gp_tested"):
        m = {bo7.SCORE: score[variant][0]}
    elif variant == "best_f":
        kw.update(incumbent="best_f", best_f=float(np.max(P["obs"])))
    elif variant != "full":
        raise ValueError(variant)
    return bo7.Acq(KEY, m, P["base"], P["Xp"], made, AO.CostModel(1000.0, np.zeros(dom.E)), dom, **kw)


# ---------------------------------------------------------------------------------------------------- the truth
def colds_at(day, trace=TRACE, key=KEY):
    """The freezes the lab had read by ``day`` (round 6e's cold reads, ``Campaign6c._cold``), from the trace: every run
    whose failure the lab read as a cold melt (``diag == "cold"``), its melt temperature and the alloy's liquidus
    raisers (``round6c.raisers_u``), from lots released by ``day`` (the release is after the pour, so a read from a lot
    poured before ``day`` and released after it is missed)."""
    import lzma

    from twin import round6c as R6C
    from twin import spaces as SP
    sp = SP.SPACES[key]
    tr = json.load(lzma.open(trace, "rt"))
    out = []
    for D in tr["campaigns"][key]["designs"]:
        comp = sp.composition({e: D["design"].get(e, 0.0) for e in sp.elements})
        for L in D["lots"]:
            if L["t_d"] > day:
                continue
            for r in L.get("runs") or []:
                if r.get("diag") == "cold" and r.get("T_melt") is not None:
                    out.append((float(r["T_melt"]), R6C.raisers_u(key, comp)))
    return out


def made_truth(camp, dom, z, colds=(), n=N_MADE):
    """The truth's chance that a lot of design ``z`` is made (gives the 30 g a print needs), over ``n`` simulated lots
    (the same draws for every pick), two ways:

    * ``share``, the lab's way (round 6b's ``_do_powder`` and round 6e's cold melts, as in the paired run): two runs
      (``runs_for`` at the 225 cm3 crucible) of that crucible's charge with its added risk (``Campaign.charge_plan``),
      each poured by the twin's own atomizer (``truth.atomize``) at the pick's settings, the melt set by the liquidus
      the lab believes (the open CALPHAD node's) raised to the floor its cold reads by the frozen day give alloys like
      this one (``colds_at``; ``round6c._melt_tl``: 75 K above the hottest melt of a like alloy that froze, at most
      1,300 degC). A failed run's cause and the lab's 80 %-right reading of it are drawn as there; a run read as
      transient, or as a cold melt (then the floor rises), is redone once, and any other failure abandons the lot.
      Round 4's learning curve of the atomizer is left out.
    * ``share_true_tl``: the same at the true liquidus (``oracle.true_utility``'s convention: a lab that knows it),
      so that only the settings' risk is left.

    Also the truth's failure chance of the first run each way (``p_fail``) and its true superheat."""
    if z is None:
        return None
    from twin import round6b as R6B
    from twin import round6c as R6C
    from twin.opt import bo7
    des = dom.to_design(z)
    t = camp.truth
    comp = camp.space.composition(des)
    proc = {k: float(des[k]) for k in ("superheat_K", "pour_mbar", "amplitude")}
    sh_set = proc["superheat_K"]
    TL_b = float(t.sim_open(comp)["liquidus_C"])
    TL_t = float(t.thermo(comp)["T_liquidus_C"])
    cm3, kg, _, _, p_add = camp.charge_plan(dict(kind="powder", design=des, runs=2))
    u = R6C.raisers_u(KEY, comp)
    like = [T for T, ux in colds if R6C.like(u, ux)]
    cold_cfg = R6C.COLD

    def melt_tl(extra):
        fl = like + extra
        if not fl:
            return TL_b
        T = min(max(fl) + cold_cfg["step_K"], cold_cfg["t_max_C"])
        return T - sh_set if T - sh_set > TL_b else TL_b

    def lot(rng, true_tl):
        cut, extra, first = 0.0, [], None
        for _slot in range(2):
            for att in range(2):
                r = t.atomize(comp, proc, TL_t if true_tl else melt_tl(extra), rng)
                first = first or (float(r["p_fail"]), float(r["true_superheat_K"]), float(r["T_melt_C"]))
                by_add = p_add > 0 and not r["failed"] and rng.random() < p_add
                if not (r["failed"] or by_add):
                    cut += kg * 1000.0 * float(r["usable_frac"]) * float(r["cut_frac"])
                    break
                if by_add:
                    cause = "intrinsic"
                else:
                    p_tw = min(float(r["p_fail"]), 0.95)
                    cause = "intrinsic" if rng.random() < max(p_tw - R6B.P_CHANCE, 0.0) / max(p_tw, 1e-12) \
                        else "transient"
                diag = cause if rng.random() < R6B.FAIL["diag_acc"] else \
                    ("transient" if cause == "intrinsic" else "intrinsic")
                if not by_add and cause == "intrinsic" and diag == "intrinsic":
                    shc = max(float(r["true_superheat_K"]), -50.0)
                    p_in = max(float(r["p_fail"]) - R6B.P_CHANCE, 1e-12)
                    if rng.random() < min(R6C.p_cold(shc) / p_in, 1.0):
                        diag = "cold"
                        extra.append(float(r["T_melt_C"]))
                if diag in ("transient", "cold") and att < 1:
                    continue
                return cut >= bo7.PRINT_G, first
        return cut >= bo7.PRINT_G, first

    out = dict(TL_believed=TL_b, TL_true=TL_t, TL_melt=melt_tl([]), charge_g=kg * 1000.0, p_add=p_add,
               like_colds=len(like))
    for name, true_tl in (("share", False), ("share_true_tl", True)):
        rng = np.random.default_rng([591, 8, 5])
        res = [lot(rng, true_tl) for _ in range(n)]
        out[name] = float(np.mean([m for m, _ in res]))
        p, sh, T = res[0][1]
        out["p_fail_run" if not true_tl else "p_fail_run_true_tl"] = p
        if not true_tl:
            out.update(true_superheat_K=sh, T_melt_C=T)
    return out


def remade(outdir, files=None):
    """Recompute ``made`` (``made_truth``) for every pick of the point files, from the picks' own designs (``z``)."""
    _setup()
    from twin import oracle
    camp = oracle._camp(KEY, seed=0)
    dom = None
    for f in files or sorted(outdir.glob("point_d*.json")):
        f = Path(f)
        pt = json.loads(f.read_text())
        if dom is None:
            import frozen
            dom = frozen._domain(KEY)
        colds = colds_at(pt["day"])
        pt["colds_by_day"] = len(colds)
        for r in pt["runs"]:
            r["made"] = made_truth(camp, dom, np.asarray(r["z"], float), colds) if r.get("z") is not None else None
        f.write_text(json.dumps(pt, default=float, indent=1))
        print(f.name, "made recomputed for", len(pt["runs"]), "picks;", len(colds), "cold reads by the day")


# ---------------------------------------------------------------------------------------------------- a point
def _seeds(spec):
    if "-" in spec:
        a, b = spec.split("-")
        return list(range(int(a), int(b) + 1))
    return [int(x) for x in spec.split(",")]


def run_point(day, seeds, variants, outdir, env):
    import frozen
    import search8 as S8
    from twin import oracle
    from twin.opt import acqopt as AO
    t0 = time.perf_counter()
    P = frozen.frozen_point(TRACE, KEY, day)
    dom = frozen._domain(KEY)
    models, made, score, t_fit = fit_models(P, dom)
    camp = oracle._camp(KEY, seed=0)
    colds = colds_at(day)
    full = build("full", P, dom, models, made, score)
    full(dom.sample_uniform(64, np.random.default_rng(0)))             # warm-up (first-call costs)
    info = {k: v for k, v in P["info"].items() if k not in ("inflight_ids", "decision_log")}
    f = outdir / f"point_d{int(day)}.json"
    out = json.loads(f.read_text()) if f.exists() else {}
    out.update(day=day, env=env, point=info, colds_by_day=len(colds), fit_cpu_s=t_fit,
               build_s=round(time.perf_counter() - t0, 2),
               n_base_kept=full.n_base_kept, n_pend_kept=full.n_pend, best_obs=float(np.max(P["obs"])),
               score_rows={k: v[1] for k, v in score.items()}, ga=GA)
    out.setdefault("runs", [])
    out.setdefault("variants", {})
    cfg = AO.GAConfig(**GA)
    for name in variants:
        acq = full if name == "full" else build(name, P, dom, models, made, score)
        if name != "full":
            acq(dom.sample_uniform(64, np.random.default_rng(0)))
        out["variants"][name] = dict(n_base_kept=acq.n_base_kept, n_pend_kept=acq.n_pend, kind=type(acq.acqf).__name__,
                                     use_made=acq.use_made, n_cons=len(acq.cons))
        out["runs"] = [r for r in out["runs"] if not (r["variant"] == name and r["seed"] in seeds)]
        for s in seeds:
            n0 = acq.n_eval
            w0, c0 = time.perf_counter(), time.process_time()
            r = AO.optimize(acq, dom, None, s, cfg)
            wall, cpu = time.perf_counter() - w0, time.process_time() - c0
            zg, v_own = S8.exact_value(acq, dom, r.get("z"))
            v_full = float(full(zg[None])[0]) if zg is not None else None
            parts = full.parts(zg[None]) if zg is not None else None
            rec = dict(variant=name, seed=s, value_own=v_own, value_full=v_full, s=round(wall, 3), cpu_s=round(cpu, 3),
                       evals=int(acq.n_eval - n0), ga_value=r.get("ga_value"),
                       log_nei_full=float(parts["log_nei"][0]) if parts else None,
                       log_p_made=float(parts["log_p_made"][0]) if parts else None,
                       mu=parts["mu"][0].tolist() if parts else None, sd=parts["sd"][0].tolist() if parts else None,
                       design=S8.describe(full, dom, zg), z=zg.tolist() if zg is not None else None,
                       true=S8.true_u(camp, dom, zg), made=made_truth(camp, dom, zg, colds))
            out["runs"].append(rec)
            print(f"d{day:g} {name} s{s} own {v_own:.3f} full {v_full:.3f} {wall:.1f} s ({cpu:.1f} cpu) "
                  f"true {rec['true']['mean'] if rec['true'] else None:.3f} made {rec['made']['share']:.2f} "
                  f"p_fail {rec['made']['p_fail_run']:.2f}", flush=True)
            f.write_text(json.dumps(out, default=float, indent=1))
    return out


# ---------------------------------------------------------------------------------------------------- the report
def summarize(pt):
    S = {}
    base = {r["seed"]: r for r in pt["runs"] if r["variant"] == "full"}
    for v in VARIANTS:
        rs = sorted([r for r in pt["runs"] if r["variant"] == v], key=lambda r: r["seed"])
        if not rs:
            continue
        tu = np.array([r["true"]["mean"] if r["true"] else np.nan for r in rs], float)
        mk = np.array([r["made"]["share"] if r["made"] else np.nan for r in rs], float)
        mt = np.array([r["made"]["share_true_tl"] if r["made"] else np.nan for r in rs], float)
        pf = np.array([r["made"]["p_fail_run"] if r["made"] else np.nan for r in rs], float)
        vf = np.array([r["value_full"] if r["value_full"] is not None else np.nan for r in rs], float)
        vo = np.array([r["value_own"] for r in rs], float)
        paired = np.array([r["true"]["mean"] - base[r["seed"]]["true"]["mean"] for r in rs
                           if r["seed"] in base and r["true"] and base[r["seed"]]["true"]])
        S[v] = dict(n=len(rs), seeds=[r["seed"] for r in rs],
                    true_mean=float(np.nanmean(tu)), true_min=float(np.nanmin(tu)), true_max=float(np.nanmax(tu)),
                    true_n_positive=int(np.sum(tu > 0)), made_mean=float(np.nanmean(mk)),
                    made_min=float(np.nanmin(mk)), made_true_tl_mean=float(np.nanmean(mt)),
                    p_fail_mean=float(np.nanmean(pf)), made_times_true_mean=float(np.nanmean(tu * mk)),
                    full_mean=float(np.nanmean(vf)), full_min=float(np.nanmin(vf)), full_max=float(np.nanmax(vf)),
                    own_mean=float(np.mean(vo)), s_mean=float(np.mean([r["s"] for r in rs])),
                    cpu_mean=float(np.mean([r["cpu_s"] for r in rs])),
                    log_p_made_mean=float(np.nanmean([r["log_p_made"] for r in rs if r["log_p_made"] is not None])),
                    paired_true_diff=float(np.mean(paired)) if len(paired) else None,
                    paired_n_better=int(np.sum(paired > 1e-9)) if len(paired) else None,
                    paired_n_worse=int(np.sum(paired < -1e-9)) if len(paired) else None,
                    true_per_seed=[None if not np.isfinite(x) else round(float(x), 3) for x in tu],
                    made_per_seed=[None if not np.isfinite(x) else round(float(x), 2) for x in mk],
                    full_per_seed=[None if not np.isfinite(x) else round(float(x), 2) for x in vf],
                    own_per_seed=[round(float(x), 3) for x in vo],
                    rho_per_seed=[(r["true"] or {}).get("rel_density") for r in rs],
                    crack_free_per_seed=[(r["true"] or {}).get("crack_free") for r in rs],
                    element_sets=len({tuple(sorted(r["design"]["elements"])) for r in rs if r["design"]}))
    return S


NOTES = "<!-- notes: hand-written below this line; kept when the report is written again -->"


def report(outdir):
    pts = [json.loads(p.read_text()) for p in sorted(outdir.glob("point_d*.json"), key=lambda p: int(p.stem[7:]))]
    res = dict(points=[dict(summary=summarize(p), **p) for p in pts])
    (outdir / "ablate.json").write_text(json.dumps(res, default=float, indent=1))
    env = pts[0]["env"] if pts else {}
    L = ["# Where gpbo7's gain comes from: one part off at a time (issue 591, round 8, item 5)", "",
         "Frozen decision points of the paired gpbo7 run (automated lab, seed 0, aluminum), rebuilt from its trace "
         "(`../search/frozen.py`), the models fitted as there, the cost held at $1000. Each variant (`ablate.py`) is "
         "searched by gpbo7's present GA (64 x 50, no polish) at 8 seeds, one thread, at nice 15 beside the paired "
         "runs (wall seconds are inflated; CPU seconds are the fairer measure). The pick is made exact on the lab's "
         "0.001 wt% grid. *True utility*: the twin's truth for seed 0 at the pick's own settings "
         "(`oracle.true_utility`, a lot atomized at the true liquidus), mean of 8 noise draws; *feasible*: above 0. "
         "*Made*: the share of 32 lots of "
         "the pick that the truth's own atomizer makes into the 30 g a print needs, the lab's way (`made_truth`: the "
         "melt at the believed liquidus raised by the cold melts the lab had read by that day, the paired run's redo "
         "rules), and in brackets at the true liquidus. *True utility x made*: the two multiplied, pick by pick. "
         "*Log acq., full*: the pick's value under gpbo7's own acquisition, the yardstick for every variant. *Paired*: "
         "the pick's true utility less gpbo7's at the same search seed. "
         f"`twin/` at commit {env.get('commit')}, torch {env.get('torch')}, BoTorch {env.get('botorch')}. "
         "Everything is simulated.", "",
         "| Point | Rows: strength, porosity | Designs tested | Lots (failed) | In flight (kept) | Best measured "
         "utility | Cold reads by then | Score GP rows: tested, zeros, left out |", "|---|---|---|---|---|---|---|---|"]
    for p in res["points"]:
        i, sr = p["point"], p["score_rows"]["score_gp"]
        L.append(f"| day {p['day']:g} | {i['rows']['ys']}, {i['rows']['log_por']} | {i['n_base']} | {i['n_lots']} "
                 f"({i['n_fail_lots']}) | {i['pending']} ({p['n_pend_kept']}) | {p['best_obs']:.4f} | "
                 f"{p.get('colds_by_day')} | {sr['tested']}, {sr['zero_untested']}, {sr['left_out']} |")
    L.append("")
    if len(res["points"]) > 1:
        days = ", ".join(f"{p['day']:g}" for p in res["points"])
        L += [f"## Every point pooled (days {days})", "",
              "| Variant | Picks | True utility mean | Feasible in truth | Made in truth, lab (true liquidus) | "
              "True utility x made | Paired with gpbo7: mean change, better / worse | CPU s / search |",
              "|---|---|---|---|---|---|---|---|"]
        for v in VARIANTS:
            S = [p["summary"][v] for p in res["points"] if v in p["summary"]]
            if not S:
                continue
            n = sum(x["n"] for x in S)
            w = lambda k: sum(x[k] * x["n"] for x in S) / n                         # noqa: E731
            pr = [(x["paired_true_diff"], x["paired_n_better"], x["paired_n_worse"], x["n"]) for x in S
                  if x["paired_true_diff"] is not None]
            prs = "–" if v == "full" or not pr else \
                f"{sum(a * m for a, _, _, m in pr) / sum(m for *_, m in pr):+.3f}, {sum(b for _, b, _, _ in pr)} / " \
                f"{sum(c for _, _, c, _ in pr)}"
            L.append(f"| {LABEL[v]} | {n} | {w('true_mean'):.3f} | {sum(x['true_n_positive'] for x in S)}/{n} | "
                     f"{w('made_mean'):.2f} ({w('made_true_tl_mean'):.2f}) | {w('made_times_true_mean'):.3f} | {prs} | "
                     f"{w('cpu_mean'):.1f} |")
        L.append("")
    for p in res["points"]:
        S = p["summary"]
        L += [f"## Day {p['day']:g}", "",
              "| Variant | True utility mean (min, max) | Feasible in truth | Made in truth: share, lab (true "
              "liquidus) | First run's failure chance | True utility x made | Log acq., full: mean (min, max) | "
              "log P(made), full model | s / search (CPU s) | Paired with gpbo7: mean change, better / worse |",
              "|---|---|---|---|---|---|---|---|---|---|"]
        for v in VARIANTS:
            if v not in S:
                continue
            x = S[v]
            pr = "–" if v == "full" or x["paired_true_diff"] is None else \
                f"{x['paired_true_diff']:+.3f}, {x['paired_n_better']} / {x['paired_n_worse']}"
            L.append(f"| {LABEL[v]} | {x['true_mean']:.3f} ({x['true_min']:.3f}, {x['true_max']:.3f}) | "
                     f"{x['true_n_positive']}/{x['n']} | {x['made_mean']:.2f} ({x['made_true_tl_mean']:.2f}) | "
                     f"{x['p_fail_mean']:.2f} | {x['made_times_true_mean']:.3f} | "
                     f"{x['full_mean']:.2f} ({x['full_min']:.2f}, {x['full_max']:.2f}) | {x['log_p_made_mean']:.2f} | "
                     f"{x['s_mean']:.1f} ({x['cpu_mean']:.1f}) | {pr} |")
        seeds = S["full"]["seeds"] if "full" in S else []
        L += ["", "Per seed, true utility / made share (lab) / log acquisition under the full model:", "",
              "| Variant | " + " | ".join(f"seed {s}" for s in seeds) + " |", "|---" * (len(seeds) + 1) + "|"]
        for v in VARIANTS:
            if v in S:
                L.append(f"| {v} | " + " | ".join(f"{a:.2f} / {b:.2f} / {c:.1f}" for a, b, c in
                                                   zip(S[v]["true_per_seed"], S[v]["made_per_seed"],
                                                       S[v]["full_per_seed"])) + " |")
        L.append("")
    f = outdir / "ablate.md"
    old = f.read_text() if f.exists() else ""
    tail = old[old.index(NOTES):] if NOTES in old else NOTES + "\n"
    f.write_text("\n".join(L) + "\n" + tail)
    print("\n".join(L))


def merge(files, outdir):
    """Add the runs of other ``point`` outputs of the same day (a point split over processes with ``--variants``) to
    ``outdir``'s; a (variant, seed) already there is kept."""
    for p in files:
        new = json.loads(Path(p).read_text())
        f = outdir / f"point_d{int(new['day'])}.json"
        out = json.loads(f.read_text()) if f.exists() else {k: v for k, v in new.items() if k != "runs"}
        have = {(r["variant"], r["seed"]) for r in out.get("runs", [])}
        add = [r for r in new["runs"] if (r["variant"], r["seed"]) not in have]
        out.setdefault("runs", []).extend(add)
        out.setdefault("variants", {}).update({k: v for k, v in new.get("variants", {}).items()
                                               if k not in out["variants"]})
        out.setdefault("merged_from", []).append(dict(file=Path(p).name, runs_added=len(add)))
        f.write_text(json.dumps(out, default=float, indent=1))
        print(f, "added", len(add))


def main(argv):
    outdir = Path(argv[argv.index("--out") + 1]) if "--out" in argv else HERE
    outdir.mkdir(parents=True, exist_ok=True)
    if argv[0] == "report":
        return report(outdir)
    if argv[0] == "merge":
        return merge([a for a in argv[1:] if a.endswith(".json")], outdir)
    if argv[0] == "remade":
        return remade(outdir, [a for a in argv[1:] if a.endswith(".json")] or None)
    env = _setup()
    day = float(argv[1])
    if argv[0] == "point":
        seeds = _seeds(argv[argv.index("--seeds") + 1]) if "--seeds" in argv else list(range(8))
        variants = argv[argv.index("--variants") + 1].split(",") if "--variants" in argv else list(VARIANTS)
        return run_point(day, seeds, variants, outdir, env)
    raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
