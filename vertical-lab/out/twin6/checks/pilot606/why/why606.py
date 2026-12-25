"""Why gpbo7's full acquisition picks fewer feasible designs than one GP of the score or qLogEI at the best observed
utility (PR 606, step 2), by day and by constraint.

    cd vertical-lab
    python out/twin6/checks/pilot606/why/why606.py campaign RUN            # every gpbo7 pick of a paired run
    python out/twin6/checks/pilot606/why/why606.py frozen RUN DAY[,DAY..] [SEEDS] [VARIANTS]
    python out/twin6/checks/pilot606/why/why606.py report

``RUN`` is one of round 8's paired gpbo7 runs (``vertical_gpbo7_s0``, ``_s2``, ``_s3``, ``conventional_gpbo7_s0``,
``_s1``; aluminum only). Two views of the same question:

* **campaign**: every pick gpbo7 made in that run (its decision log, ``round8/paired/logs/decisions/RUN/``), with the
  run's own model predictions logged at the pick (posterior mean and latent sd of strength, log elongation, log
  porosity and log crack density; log P(made)), scored by the truth of the run's seed at the pick's own settings: 8
  parts (``oracle.true_utility``'s draws, a lot atomized at the true liquidus, as round 8's search and ablation scored
  picks), each part's density, crack density, mineral burden, strength and elongation kept, so that a zero is
  attributed to the rule that made it.
* **frozen**: decisions of that run rebuilt EXACTLY from its own snapshot of the model inputs (``dNNNNN.npz``: every
  row, lot, tested design and design in flight the decision used; round 8's ablation rebuilt round 7's points
  approximately from a trace), the first decision at or after each day. The models are fitted fresh on those rows as
  round 8's ablation fitted them (``ablate.fit_models``) and each variant (``ablate.build``: ``full``, ``score_gp``,
  ``best_f``, ``no_density``) is searched by gpbo7's GA (64 x 50, no polish) at a few seeds, the cost line held at
  $1000 (as in round 8's ablation). Each pick gets the full model's predictions (latent and predictive, P(density bar
  met), P(crack-free), P(made)), the truth's 8 parts, the truth's chance of making its lot (``ablate.made_truth``, the
  lab's way, with the cold reads of the run by that day), and each point the incumbent check: the best observed
  utility against the posterior's best tested design and against E[max over the tested designs] of u x 1{feasible}
  under the joint posterior (the incumbent qLogNEI improves on).

``report`` writes ``why606.json`` and the tables of ``why606.md`` (hand-written notes below the marker are kept).
Everything is simulated.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import io                   # noqa: E402
import json                 # noqa: E402
import lzma                 # noqa: E402
import math                 # noqa: E402
import subprocess           # noqa: E402
import sys                  # noqa: E402
import tarfile              # noqa: E402
import time                 # noqa: E402
import warnings             # noqa: E402
from pathlib import Path    # noqa: E402

import numpy as np          # noqa: E402

HERE = Path(__file__).resolve().parent
LAB = HERE.parents[4]                                                   # vertical-lab
R8 = LAB / "out/twin6/checks/acqopt591/round8"
KEY = "flaime_al"
N_DRAW = 8
GA = dict(pop=64, gens=50, n_seed=12, polish_top=0, polish_rand=0, polish_iter=40, keep_log=False)   # bo7._BO7.GA
VARIANTS = ("full", "score_gp", "best_f", "no_density")
LABEL = dict(full="gpbo7 (full)", score_gp="one GP of the score", best_f="qLogEI at the best observed",
             no_density="no density or crack constraints")
QN = ("ys", "log_el", "log_por", "log_crack")
warnings.simplefilter("ignore")


def _setup():
    for p in (R8 / "ablate", R8 / "search", LAB):
        sys.path.insert(0, str(p))
    import torch
    torch.set_num_threads(1)
    import botorch
    try:
        commit = subprocess.run(["git", "rev-parse", "--short=7", "HEAD"], cwd=LAB, capture_output=True,
                                text=True).stdout.strip()
    except Exception:                                                   # noqa: BLE001
        commit = None
    return dict(torch=torch.__version__, botorch=botorch.__version__, commit=commit)


def run_paths(run):
    lab, pol, s = run.rsplit("_", 2)[0], "gpbo7", int(run.rsplit("_s", 1)[1])
    return dict(trace=R8 / "paired/runs" / f"{run}.trace.json.xz", dec=R8 / "paired/logs/decisions" / run /
                f"{KEY}.decisions.jsonl.xz", snaps=R8 / "paired/logs/decisions" / run / f"{KEY}.snapshots.tar.xz",
                seed=s, lab=lab)


def decisions(run):
    return [json.loads(line) for line in lzma.open(run_paths(run)["dec"], "rt")]


def snapshot(run, idx):
    """The decision's model inputs as ``ablate``/``frozen`` take them: ``dict(q, made, base, Xp, obs)``."""
    with tarfile.open(run_paths(run)["snaps"], "r:xz") as tf:
        f = tf.extractfile(f"d{int(idx):05d}.npz")
        z = np.load(io.BytesIO(f.read()))
        return dict(q={k: (z[f"{k}_X"], z[f"{k}_Y"]) for k in QN}, made=(z["made_X"], z["made_y"]), base=z["base"],
                    Xp=z["Xp"], obs=z["obs"])


# ---------------------------------------------------------------------------------------------------- the truth
def truth_at(camp, dom, z, n=N_DRAW):
    """The truth's ``n`` parts at design ``z`` (``oracle.true_utility``'s draws and code, with each part's details
    kept): per part u, rel_density, crack density, mbs, ys, el and which rule fails. Same numbers as
    ``search8.true_u`` (its seeds [591, 8, i])."""
    from twin import usgs
    from twin.opt import bo7
    if z is None:
        return None
    des = dom.to_design(z)
    proc = {v.name: des[v.name] for v in dom.proc}
    sp, t = camp.space, camp.truth
    comp = sp.composition(des)
    TL = t.thermo(comp)["T_liquidus_C"]
    ref_m = usgs.mineral_burden({"Al": 94.4, "Mg": 4.6, "Sc": 0.7, "Zr": 0.3})["mbs_lin"]
    parts = []
    for i in range(n):
        rng = np.random.default_rng([591, 8, i])
        p = dict(des)
        p.update(proc)
        run = t.atomize(comp, {k: p[k] for k in ("superheat_K", "pour_mbar", "amplitude")}, TL, rng)
        lot = dict(composition=run["composition"], oxygen_ppm=run["oxygen_ppm"], satellite_frac=run["satellite_frac"],
                   carbon_ppm=run.get("carbon_ppm", 30.0))
        part = t.build(lot, p, rng)
        s = t.strength(part)
        u, det = camp._al_score(part, s, None)
        dens = part["rel_density"] >= 0.995
        crack = bool(part["crack_free"])
        mbs = det["mbs"] <= 0.10 * ref_m
        parts.append(dict(u=float(u), rho=float(part["rel_density"]), crack=float(part["crack_density"]),
                          mbs=float(det["mbs"]), ys=float(s["ys_MPa"]), el=float(s["el_pct"]), dens_ok=bool(dens),
                          crack_ok=crack, mbs_ok=bool(mbs), feasible=bool(det["feasible"]),
                          y=dict(ys=float(s["ys_MPa"]), log_el=math.log(max(float(s["el_pct"]), bo7.EL_FLOOR)),
                                 log_por=math.log(max(1.0 - float(part["rel_density"]), bo7.LOG_POR_FLOOR)),
                                 log_crack=math.log(max(float(part["crack_density"]), 0.0) + bo7.CRACK_OFF))))
    us = np.array([p["u"] for p in parts])
    out = dict(mean=float(us.mean()), sd=float(us.std()), share_pos=float((us > 0).mean()),
               dens_ok=float(np.mean([p["dens_ok"] for p in parts])),
               crack_ok=float(np.mean([p["crack_ok"] for p in parts])),
               mbs_ok=float(np.mean([p["mbs_ok"] for p in parts])),
               feasible=float(np.mean([p["feasible"] for p in parts])),
               y_mean={k: float(np.mean([p["y"][k] for p in parts])) for k in QN},
               y_sd={k: float(np.std([p["y"][k] for p in parts])) for k in QN},
               rho_mean=float(np.mean([p["rho"] for p in parts])), crack_mean=float(np.mean([p["crack"] for p in parts])),
               ys_mean=float(np.mean([p["ys"] for p in parts])), el_mean=float(np.mean([p["el"] for p in parts])),
               y_parts={k: [round(p["y"][k], 5) for p in parts] for k in QN})
    out["why"] = why_zero(out)
    return out


def why_zero(t):
    """The rule behind a zero (by the majority of the 8 parts): 'feasible' (true utility above 0), 'density',
    'crack', 'density+crack', 'mbs', or 'weak' (every rule met and still 0: strength or elongation at the bottom of its
    desirability)."""
    if t["mean"] > 0:
        return "feasible"
    d, c = t["dens_ok"] < 0.5, t["crack_ok"] < 0.5
    if d and c:
        return "density+crack"
    if d:
        return "density"
    if c:
        return "crack"
    if t["mbs_ok"] < 0.5:
        return "mbs"
    return "weak"


# ---------------------------------------------------------------------------------------------------- the model
def _phi(x):
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def bars():
    from twin.opt import bo7
    return math.log(1.0 - bo7.AL_DENSE), math.log(bo7.CRACK_FREE + bo7.CRACK_OFF)


def model_at(full, z):
    """The full model at design z: latent mean and sd, predictive sd (with the fitted noise), P(density bar met),
    P(crack-free) and P(made), and E[u 1{feasible}] (512 QMC draws)."""
    import torch
    from botorch.sampling import SobolQMCNormalSampler
    X = torch.as_tensor(full.dom.to_unit(np.asarray(z, float)[None]), dtype=torch.double)
    lp, lc = bars()
    with torch.no_grad():
        post = full.model.posterior(X)
        mu = post.mean.reshape(-1).numpy()
        sd = post.variance.clamp_min(0).sqrt().reshape(-1).numpy()
        pp = full.model.posterior(X, observation_noise=True)
        psd = pp.variance.clamp_min(0).sqrt().reshape(-1).numpy()
        S = SobolQMCNormalSampler(sample_shape=torch.Size([512]), seed=0)(full.model.posterior(X.unsqueeze(-2)))
        u = full.objective_fn(S, X.unsqueeze(-2))
        feas = torch.ones_like(u)
        for c in full.cons:
            feas = feas * (c(S) <= 0).to(u)
        eu = float((u * feas).mean())
        pmade = float(torch.exp(full.made.log_p(X)).reshape(-1)[0])
    i = {k: j for j, k in enumerate(QN)}
    pd = _phi((lp - mu[i["log_por"]]) / max(sd[i["log_por"]], 1e-12))
    pc = _phi((lc - mu[i["log_crack"]]) / max(sd[i["log_crack"]], 1e-12))
    return dict(mu=dict(zip(QN, mu.tolist())), sd=dict(zip(QN, sd.tolist())), psd=dict(zip(QN, psd.tolist())),
                p_dens=pd, p_crack=pc, p_feas=pd * pc, p_made=pmade, eu_feas=eu)


def zscores(m, t):
    """z of the truth under the model, per quantity: the truth's mean over its 8 parts against the latent posterior
    (sd^2 + the parts' own spread^2/8), and each part against the predictive (latent + fitted noise)."""
    out = {}
    for k in QN:
        s = math.sqrt(m["sd"][k] ** 2 + t["y_sd"][k] ** 2 / N_DRAW)
        out[k] = dict(z_latent=(t["y_mean"][k] - m["mu"][k]) / max(s, 1e-12),
                      z_pred=[(y - m["mu"][k]) / max(m["psd"][k], 1e-12) for y in t["y_parts"][k]])
    return out


def incumbent(full, P, mc=512):
    """qLogNEI's incumbent against the best observed utility: E over the joint posterior of max over the tested designs
    of u x 1{both constraints} (and over tested and in flight, as ``incremental=True`` adds them), the largest
    posterior mean of u x 1{feasible} (the recommendation rule), and the best observed utility."""
    import torch
    from botorch.sampling import SobolQMCNormalSampler
    out = dict(best_obs=float(np.max(P["obs"])) if len(P["obs"]) else None)
    for name, X in (("tested", P["base"]), ("tested_and_inflight", np.concatenate([P["base"], P["Xp"]]))):
        Xt = torch.as_tensor(np.asarray(X, float), dtype=torch.double)
        if not len(Xt):
            continue
        with torch.no_grad():
            S = SobolQMCNormalSampler(sample_shape=torch.Size([mc]), seed=1)(full.model.posterior(Xt))   # (mc, n, m)
            u = full.objective_fn(S, Xt)
            feas = torch.ones_like(u)
            for c in full.cons:
                feas = feas * (c(S) <= 0).to(u)
            v = u * feas
            mx = v.max(-1).values
            out[name] = dict(n=int(len(Xt)), e_max=float(mx.mean()), sd_max=float(mx.std()),
                             max_post_mean=float(v.mean(0).max()), p_any_feasible=float((feas.max(-1).values > 0)
                                                                                       .to(u).mean()))
    return out


# ---------------------------------------------------------------------------------------------------- campaign
def campaign(run):
    env = _setup()
    from twin import oracle
    from frozen import _domain
    rp = run_paths(run)
    dom = _domain(KEY)
    camp = oracle._camp(KEY, seed=rp["seed"])
    lp, lc = bars()
    out = []
    t0 = time.process_time()
    for r in decisions(run):
        for j, p in enumerate(r.get("picks") or []):
            z = np.asarray(p["z"], float)
            mu, sd = dict(zip(QN, p["mu"])), dict(zip(QN, p["sd"]))
            pd = _phi((lp - mu["log_por"]) / max(sd["log_por"], 1e-12))
            pc = _phi((lc - mu["log_crack"]) / max(sd["log_crack"], 1e-12))
            t = truth_at(camp, dom, z)
            zl = {k: (t["y_mean"][k] - mu[k]) / max(math.sqrt(sd[k] ** 2 + t["y_sd"][k] ** 2 / N_DRAW), 1e-12)
                  for k in QN}
            u = dom.to_unit(z)[0, dom.E:]
            out.append(dict(day=r["day"], idx=r.get("idx"), j=j, n_base=r["n_base"], pending=r["pending"],
                            best_obs=r.get("best_obs"), value=p["value"], log_nei=p["log_nei"],
                            log_p_made=p["log_p_made"], mu=mu, sd=sd, p_dens=pd, p_crack=pc, p_feas=pd * pc,
                            settings={v.name: round(float(z[dom.E + i]), 3) for i, v in enumerate(dom.proc)},
                            at_bound=float(np.mean((u <= 0.05) | (u >= 0.95))),
                            elements={e: round(float(z[i]), 3) for i, e in enumerate(dom.elements) if z[i] > 0},
                            true={k: t[k] for k in t if k not in ("y_parts",)}, z_latent=zl))
    f = HERE / f"campaign_{run}.json"
    f.write_text(json.dumps(dict(run=run, env=env, cpu_s=round(time.process_time() - t0, 1), picks=out), default=float))
    print(run, len(out), "picks", round(time.process_time() - t0, 1), "cpu s", flush=True)


# ---------------------------------------------------------------------------------------------------- frozen
def frozen(run, days, seeds, variants):
    env = _setup()
    import ablate as AB
    import search8 as S8
    from frozen import _domain
    from twin import oracle
    from twin.opt import acqopt as AO
    rp = run_paths(run)
    dom = _domain(KEY)
    camp = oracle._camp(KEY, seed=rp["seed"])
    recs = decisions(run)
    cfg = AO.GAConfig(**GA)
    for day in days:
        r = next((x for x in recs if x["day"] >= day - 1e-9), None)
        if r is None:
            print(run, "no decision at or after day", day, flush=True)
            continue
        f = HERE / f"frozen_{run}_d{int(day)}.json"
        out = json.loads(f.read_text()) if f.exists() else {}
        t0 = time.process_time()
        P = snapshot(run, r["idx"])
        assert len(P["base"]) == r["n_base"] and len(P["Xp"]) == r["pending"], (len(P["base"]), r["n_base"])
        models, made, score, t_fit = AB.fit_models(P, dom)
        full = AB.build("full", P, dom, models, made, score)
        full(dom.sample_uniform(64, np.random.default_rng(0)))
        colds = AB.colds_at(r["day"], trace=rp["trace"])
        out.update(run=run, day=r["day"], asked_day=day, idx=r["idx"], env=env, fit_cpu_s=t_fit,
                   rows={k: int(len(v[1])) for k, v in P["q"].items()}, n_base=int(len(P["base"])),
                   n_lots=int(len(P["made"][1])), n_fail_lots=int((P["made"][1] < 0.5).sum()),
                   pending=int(len(P["Xp"])), n_base_kept=full.n_base_kept, n_pend_kept=full.n_pend,
                   best_obs=float(np.max(P["obs"])), colds=len(colds),
                   score_rows={k: v[1] for k, v in score.items()}, ga=GA, incumbent=incumbent(full, P),
                   run_picks=[dict(z=p["z"], value=p["value"]) for p in r.get("picks") or []])
        out.setdefault("runs", [])
        out.setdefault("variants", {})
        for name in variants:
            acq = full if name == "full" else AB.build(name, P, dom, models, made, score)
            if name != "full":
                acq(dom.sample_uniform(64, np.random.default_rng(0)))
            out["variants"][name] = dict(n_base_kept=acq.n_base_kept, n_pend_kept=acq.n_pend,
                                         kind=type(acq.acqf).__name__, n_cons=len(acq.cons))
            out["runs"] = [x for x in out["runs"] if not (x["variant"] == name and x["seed"] in seeds)]
            for s in seeds:
                n0 = acq.n_eval
                w0, c0 = time.perf_counter(), time.process_time()
                res = AO.optimize(acq, dom, None, s, cfg)
                wall, cpu = time.perf_counter() - w0, time.process_time() - c0
                zg, v_own = S8.exact_value(acq, dom, res.get("z"))
                if zg is None:
                    out["runs"].append(dict(variant=name, seed=s, z=None))
                    continue
                m = model_at(full, zg)
                t = truth_at(camp, dom, zg)
                rec = dict(variant=name, seed=s, value_own=v_own, value_full=float(full(zg[None])[0]),
                           cpu_s=round(cpu, 3), s=round(wall, 3), evals=int(acq.n_eval - n0),
                           design=S8.describe(full, dom, zg), z=zg.tolist(), model=m, z_scores=zscores(m, t),
                           true={k: t[k] for k in t if k != "y_parts"}, true_parts=t["y_parts"],
                           made=AB.made_truth(camp, dom, zg, colds))
                out["runs"].append(rec)
                print(f"{run} d{r['day']:g} {name} s{s} own {v_own:.2f} full {rec['value_full']:.2f} "
                      f"true {t['mean']:.3f} ({t['why']}) P(dens) {m['p_dens']:.2f} P(crack) {m['p_crack']:.2f} "
                      f"made {rec['made']['share']:.2f} {cpu:.1f} cpu s", flush=True)
                f.write_text(json.dumps(out, default=float))
        out["point_cpu_s"] = round(time.process_time() - t0, 1)
        f.write_text(json.dumps(out, default=float))


# ---------------------------------------------------------------------------------------------------- report
NOTES = "<!-- notes: hand-written below this line; kept when the report is written again -->"
BINS = (0.0, 0.1, 0.3, 0.5, 0.7, 0.9, 1.0001)


def _zsd(zs):
    zs = np.asarray([z for z in zs if np.isfinite(z)], float)
    return (float(np.std(zs)), float(np.mean(zs)), int(len(zs))) if len(zs) else (float("nan"), float("nan"), 0)


def _calib_rows(pairs):
    """(predicted P, realized share) pairs binned: n, mean predicted, mean realized."""
    out = []
    for lo, hi in zip(BINS[:-1], BINS[1:]):
        sel = [(p, r) for p, r in pairs if lo <= p < hi]
        if sel:
            out.append(dict(bin=f"{lo:.1f}-{min(hi, 1.0):.1f}", n=len(sel), pred=float(np.mean([p for p, _ in sel])),
                            real=float(np.mean([r for _, r in sel]))))
    return out


def report():
    camp = {p.stem[9:]: json.loads(p.read_text()) for p in sorted(HERE.glob("campaign_*.json"))}
    fro = [json.loads(p.read_text()) for p in sorted(HERE.glob("frozen_*.json"))]
    fro.sort(key=lambda x: (x["run"], x["day"]))
    res = dict(campaign={}, frozen=[])
    L = ["# Why gpbo7's full acquisition picks fewer feasible designs (PR 606, step 2)", "",
         "Round 8's paired gpbo7 runs (aluminum), two views: **every pick each run made** (its decision log, the run's "
         "own predictions at the pick) and **frozen decisions** rebuilt exactly from the run's own snapshot of the "
         "model inputs, where each variant is searched from the same rows (`why606.py`). Truth: the run's seed, 8 parts "
         "at the pick's own settings (`oracle.true_utility`'s draws); a pick is *feasible* if its mean true utility is "
         "above 0, and a zero is put down to the rule most of its 8 parts fail (density bar 0.995, crack-free, the "
         "mineral-burden cap, or *weak*: every rule met but strength or elongation at the bottom of its desirability). "
         "*P(feasible)* is the model's P(density bar met) x P(crack-free) at the pick (independent models, latent "
         "posterior, as qLogNEI's constraints weigh them); *realized* is the share of the truth's 8 parts that meet "
         "every rule. *z sd*: the spread of (truth's mean over its 8 parts - posterior mean) / latent sd (with the "
         "parts' own spread / sqrt 8 added); 1 is calibrated, above 1 overconfident. Everything is simulated.", ""]
    # ---- campaign picks
    if camp:
        L += ["## 1. Every pick gpbo7 made in the paired year, by day", "",
              "| Run | Days | Picks | Feasible | Fail: density | crack | density+crack | weak | mbs | Mean P(feasible) | "
              "Realized | z sd: ys | log el | log por | log crack |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        allp = []
        for run, C in camp.items():
            picks = C["picks"]
            allp += [dict(p, run=run) for p in picks]
            for lo, hi in ((0, 180), (180, 240), (240, 300), (300, 366)):
                ps = [p for p in picks if lo <= p["day"] < hi]
                if not ps:
                    continue
                L.append(_camp_row(f"`{run}`", f"{lo}-{min(hi, 365)}", ps))
        for lo, hi in ((0, 180), (180, 240), (240, 300), (300, 366)):
            ps = [p for p in allp if lo <= p["day"] < hi]
            if ps:
                L.append(_camp_row("**all runs**", f"{lo}-{min(hi, 365)}", ps))
        L.append(_camp_row("**all runs**", "all", allp))
        L += ["", "**Predicted P(feasible) against the truth's share of feasible parts, every pick of every run** "
              "(binned by the prediction):", "", "| P(feasible) bin | Picks | Mean predicted | Realized |",
              "|---|---|---|---|"]
        cal = _calib_rows([(p["p_feas"], p["true"]["feasible"]) for p in allp])
        L += [f"| {c['bin']} | {c['n']} | {c['pred']:.2f} | {c['real']:.2f} |" for c in cal]
        L += ["", "**By constraint** (every pick; predicted against the truth's share of parts meeting it):", "",
              "| Constraint | Mean predicted | Realized | Picks predicted >= 0.5 that fail it (majority of parts) |",
              "|---|---|---|---|"]
        for nm, pk, tk in (("density bar", "p_dens", "dens_ok"), ("crack-free", "p_crack", "crack_ok")):
            hi = [p for p in allp if p[pk] >= 0.5]
            L.append(f"| {nm} | {np.mean([p[pk] for p in allp]):.2f} | {np.mean([p['true'][tk] for p in allp]):.2f} | "
                     f"{sum(1 for p in hi if p['true'][tk] < 0.5)} of {len(hi)} |")
        res["campaign"] = dict(calibration=cal, n=len(allp))
    # ---- frozen
    if fro:
        L += ["", "## 2. Frozen decisions: every variant from the same rows", "",
              "| Run | Day | Tested | In flight (kept) | Best observed | Incumbent: best posterior mean | E[max] tested | "
              "E[max] tested + in flight | P(any tested feasible) |", "|---|---|---|---|---|---|---|---|---|"]
        for p in fro:
            inc = p["incumbent"]
            t, ti = inc.get("tested") or {}, inc.get("tested_and_inflight") or {}
            L.append(f"| `{p['run']}` | {p['day']:.1f} | {p['n_base']} | {p['pending']} ({p['n_pend_kept']}) | "
                     f"{p['best_obs']:.3f} | {t.get('max_post_mean', float('nan')):.3f} | {t.get('e_max', float('nan')):.3f} | "
                     f"{ti.get('e_max', float('nan')):.3f} | {t.get('p_any_feasible', float('nan')):.2f} |")
        L += ["", "**By point and variant** (picks feasible / failing density / crack / both / other):", "",
              "| Run | Day | " + " | ".join(LABEL[v] for v in VARIANTS) + " |", "|---|---|" + "---|" * len(VARIANTS)]
        for p in fro:
            cells = []
            for v in VARIANTS:
                rs = [x for x in p["runs"] if x["variant"] == v and x.get("z") is not None]
                if not rs:
                    cells.append("–")
                    continue
                w = [x["true"]["why"] for x in rs]
                cells.append(f"{w.count('feasible')}/{len(rs)}: {w.count('density')}, {w.count('crack')}, "
                             f"{w.count('density+crack')}, {len(rs) - w.count('feasible') - w.count('density') - w.count('crack') - w.count('density+crack')}")
            L.append(f"| `{p['run']}` | {p['day']:.0f} | " + " | ".join(cells) + " |")
        L += ["", "**Pooled over the frozen points, by variant** (under the FULL model at each variant's picks):", "",
              "| Variant | Picks | Feasible | Fail: density | crack | both | other | True utility | Mean P(dens) | "
              "Mean P(crack) | Mean P(feasible) | Realized | Mean P(made) | Made (truth, lab's way) | z sd latent: ys | "
              "log el | log por | log crack | z sd predictive: log por |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        pooled = {}
        for v in VARIANTS:
            rs = [x for p in fro for x in p["runs"] if x["variant"] == v and x.get("z") is not None]
            if not rs:
                continue
            w = [x["true"]["why"] for x in rs]
            zs = {k: _zsd([x["z_scores"][k]["z_latent"] for x in rs]) for k in QN}
            zp = _zsd([z for x in rs for z in x["z_scores"]["log_por"]["z_pred"]])
            row = dict(n=len(rs), feasible=w.count("feasible"), density=w.count("density"), crack=w.count("crack"),
                       both=w.count("density+crack"),
                       other=len(rs) - w.count("feasible") - w.count("density") - w.count("crack") - w.count("density+crack"),
                       true=float(np.mean([x["true"]["mean"] for x in rs])),
                       p_dens=float(np.mean([x["model"]["p_dens"] for x in rs])),
                       p_crack=float(np.mean([x["model"]["p_crack"] for x in rs])),
                       p_feas=float(np.mean([x["model"]["p_feas"] for x in rs])),
                       real=float(np.mean([x["true"]["feasible"] for x in rs])),
                       p_made=float(np.mean([x["model"]["p_made"] for x in rs])),
                       made=float(np.mean([x["made"]["share"] for x in rs if x.get("made")])),
                       zsd={k: zs[k][0] for k in QN}, zmean={k: zs[k][1] for k in QN}, zsd_pred_por=zp[0])
            pooled[v] = row
            L.append(f"| {LABEL[v]} | {row['n']} | {row['feasible']} | {row['density']} | {row['crack']} | {row['both']} | "
                     f"{row['other']} | {row['true']:.3f} | {row['p_dens']:.2f} | {row['p_crack']:.2f} | "
                     f"{row['p_feas']:.2f} | {row['real']:.2f} | {row['p_made']:.2f} | {row['made']:.2f} | "
                     + " | ".join(f"{row['zsd'][k]:.2f}" for k in QN) + f" | {row['zsd_pred_por']:.2f} |")
        L += ["", "Mean z (truth - prediction, in latent sd) at the picks, by variant: "
              + "; ".join(f"{LABEL[v]}: " + ", ".join(f"{k} {pooled[v]['zmean'][k]:+.2f}" for k in QN)
                          for v in VARIANTS if v in pooled), ""]
        L += ["**Predicted P(feasible) against realized, every frozen pick of every variant:**", "",
              "| P(feasible) bin | Picks | Mean predicted | Realized | Of which full's picks |", "|---|---|---|---|---|"]
        allr = [x for p in fro for x in p["runs"] if x.get("z") is not None]
        for c in _calib_rows([(x["model"]["p_feas"], x["true"]["feasible"]) for x in allr]):
            lo, hi = [float(s) for s in c["bin"].split("-")]
            nf = sum(1 for x in allr if x["variant"] == "full" and lo <= x["model"]["p_feas"] < (hi if hi < 1 else 1.0001))
            L.append(f"| {c['bin']} | {c['n']} | {c['pred']:.2f} | {c['real']:.2f} | {nf} |")
        res["frozen"] = dict(pooled=pooled, points=[dict(run=p["run"], day=p["day"], incumbent=p["incumbent"],
                                                          best_obs=p["best_obs"]) for p in fro])
    (HERE / "why606.json").write_text(json.dumps(res, default=float, indent=1))
    md = HERE / "why606.md"
    notes = md.read_text().split(NOTES, 1)[1] if md.exists() and NOTES in md.read_text() else "\n"
    md.write_text("\n".join(L) + "\n\n" + NOTES + notes)
    print("written", md)


def _camp_row(name, days, ps):
    w = [p["true"]["why"] for p in ps]
    zs = {k: _zsd([p["z_latent"][k] for p in ps])[0] for k in QN}
    return (f"| {name} | {days} | {len(ps)} | {w.count('feasible')} ({w.count('feasible') / len(ps):.0%}) | "
            f"{w.count('density')} | {w.count('crack')} | {w.count('density+crack')} | {w.count('weak')} | "
            f"{w.count('mbs')} | {np.mean([p['p_feas'] for p in ps]):.2f} | "
            f"{np.mean([p['true']['feasible'] for p in ps]):.2f} | " + " | ".join(f"{zs[k]:.2f}" for k in QN) + " |")


def main(argv):
    if argv[0] == "campaign":
        for run in argv[1:]:
            campaign(run)
    elif argv[0] == "frozen":
        days = [float(x) for x in argv[2].split(",")]
        seeds = [int(x) for x in argv[3].split(",")] if len(argv) > 3 else [0, 1, 2, 3]
        variants = argv[4].split(",") if len(argv) > 4 else list(VARIANTS)
        frozen(argv[1], days, seeds, variants)
    elif argv[0] == "report":
        import why606_report                    # the full report (every output of the companions too)
        why606_report.main()
    elif argv[0] == "report-simple":
        report()
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
