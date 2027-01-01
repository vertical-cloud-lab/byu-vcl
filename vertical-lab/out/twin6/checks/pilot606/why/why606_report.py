"""PR 606, step 2: the report, ``why606.md`` and ``why606.json``, from every output of ``why606.py``,
``why606_meas.py``, ``why606_cap.py`` and ``why606_rand.py`` (``python why606.py report`` calls this).

    cd vertical-lab
    python out/twin6/checks/pilot606/why/why606_report.py

Hand-written notes below the marker in ``why606.md`` are kept. Everything is simulated.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import why606 as W          # noqa: E402

QN = W.QN
VARS = ("full", "score_gp", "best_f", "no_density", "full_capped")
LABEL = dict(W.LABEL, full_capped="gpbo7, capped-out tested designs left out of the baseline",
             no_made="no P(made)", score_gp_tested="one GP of the score, tested builds only")
DAYS = ((0, 220), (220, 280), (280, 366))


def _f(x, n=2):
    return "–" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{x:.{n}f}"


def _zsd(zs):
    zs = np.asarray([z for z in zs if z is not None and np.isfinite(z)], float)
    return (float(np.std(zs)), float(np.mean(zs)), int(len(zs))) if len(zs) else (float("nan"), float("nan"), 0)


def _why(rs):
    w = [x["true"]["why"] for x in rs]
    n = len(w)
    f, d, c, b = w.count("feasible"), w.count("density"), w.count("crack"), w.count("density+crack")
    return dict(n=n, feasible=f, density=d, crack=c, both=b, other=n - f - d - c - b)


def _pool(rs):
    o = _why(rs)
    zs = {k: _zsd([x["z_scores"][k]["z_latent"] for x in rs]) for k in QN}
    o.update(true=float(np.mean([x["true"]["mean"] for x in rs])) if rs else float("nan"),
             p_dens=float(np.mean([x["model"]["p_dens"] for x in rs])) if rs else float("nan"),
             p_crack=float(np.mean([x["model"]["p_crack"] for x in rs])) if rs else float("nan"),
             p_feas=float(np.mean([x["model"]["p_feas"] for x in rs])) if rs else float("nan"),
             real=float(np.mean([x["true"]["feasible"] for x in rs])) if rs else float("nan"),
             real_dens=float(np.mean([x["true"]["dens_ok"] for x in rs])) if rs else float("nan"),
             real_crack=float(np.mean([x["true"]["crack_ok"] for x in rs])) if rs else float("nan"),
             p_made=float(np.mean([x["model"]["p_made"] for x in rs])) if rs else float("nan"),
             made=float(np.mean([x["made"]["share"] for x in rs if x.get("made")])) if rs else float("nan"),
             zsd={k: zs[k][0] for k in QN}, zmean={k: zs[k][1] for k in QN})
    return o


def main():
    camp = {p.stem[9:]: json.loads(p.read_text()) for p in sorted(HERE.glob("campaign_*.json"))}
    fro = sorted([json.loads(p.read_text()) for p in HERE.glob("frozen_*.json")], key=lambda x: (x["run"], x["day"]))
    rnd = {(d["run"], int(round(d["day"]))): d for d in (json.loads(p.read_text()) for p in HERE.glob("rand_*.json"))}
    res = {}
    L = ["# Why gpbo7's full acquisition picks fewer feasible designs (PR 606, step 2)", "",
         "Round 8's paired gpbo7 runs, aluminum (automated lab seeds 0, 2 and 3; conventional lab seeds 0 and 1; seed 1 "
         "of the automated lab has no trace), in three views:", "",
         "1. **Every pick each run made** (its decision log, with the run's own predictions at the pick), scored by the "
         "truth and, where the lab built it, against what the lab measured (`why606.py campaign`, "
         "`why606_meas.py picks`).",
         "2. **Frozen decisions** rebuilt exactly from the run's own snapshot of the model inputs (every row, lot, tested "
         "design and design in flight), each variant searched from the same rows by gpbo7's GA (64 x 50, no polish) at "
         "4 seeds, the cost held at $1000 as in round 8's ablation (`why606.py frozen`). Variants: round 8's "
         "(`ablate.build`): the full acquisition, one GP of the score, qLogEI at the best observed utility, no density "
         "or crack constraints (early points only), and a counterfactual, the full acquisition with tested designs "
         "above the mineral-burden cap left out of the baseline (`why606_cap.py`). The full model is also scored at "
         "200 designs drawn uniformly from the search region, which nobody chose (`why606_rand.py`).",
         "3. **The reported readings against the part's own** (`why606_meas.py gap`) and **the phantom incumbent** "
         "(`why606_meas.py phantom`).", "",
         "**Truth**: the run's seed, 8 parts at the pick's own settings (`oracle.true_utility`'s draws: a lot atomized "
         "at the true liquidus, as round 8's search and ablation scored picks). A pick is *feasible* if its mean true "
         "utility is above 0; a zero is put down to the rule most of its 8 parts fail (density bar 0.995, crack-free "
         "below 0.05, the mineral-burden cap, or *other*: every rule met and strength or elongation at the bottom of its "
         "desirability). *P(feasible)*: the full model's P(density bar met) x P(crack-free) at the design (independent "
         "models, latent posterior, as qLogNEI's constraints weigh them); *realized*: the share of the truth's 8 parts "
         "meeting every rule. *z*: (truth's mean over its 8 parts - posterior mean) / latent sd (the parts' own spread "
         "/ sqrt 8 added); sd 1 and mean 0 are calibrated. Everything is simulated.", ""]
    # ---------------------------------------------------------------- 1. campaign picks
    allp = [dict(p, run=run) for run, C in camp.items() for p in C["picks"]]
    if allp:
        L += ["## 1. Every pick gpbo7 made in the paired year", "",
              "### By day: feasible in truth, and why not", "",
              "| Run | Days | Picks | Feasible | Fail: density | crack | density + crack | other | Mean P(feasible) | "
              "Realized | z sd: ys | log el | log por | log crack |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        bins = ((0, 180), (180, 240), (240, 300), (300, 366))
        for run in camp:
            for lo, hi in bins:
                ps = [p for p in allp if p["run"] == run and lo <= p["day"] < hi]
                if ps:
                    L.append(_camp_row(f"`{run}`", f"{lo}-{min(hi, 365)}", ps))
        for lo, hi in bins + ((0, 366),):
            ps = [p for p in allp if lo <= p["day"] < hi]
            if ps:
                L.append(_camp_row("**all five**", f"{lo}-{min(hi, 365)}", ps))
        L += ["", "### Predicted against the truth, every pick (binned by the prediction)", "",
              "| P(feasible) | Picks | Mean predicted | Realized |", "|---|---|---|---|"]
        cal = W._calib_rows([(p["p_feas"], p["true"]["feasible"]) for p in allp])
        L += [f"| {c['bin']} | {c['n']} | {c['pred']:.2f} | {c['real']:.2f} |" for c in cal]
        L += ["", "| Constraint | Mean predicted | Realized | Picks predicted at least 0.5 that fail it |", "|---|---|---|---|"]
        for nm, pk, tk in (("density bar", "p_dens", "dens_ok"), ("crack-free", "p_crack", "crack_ok"),
                           ("both", "p_feas", "feasible")):
            hi = [p for p in allp if p[pk] >= 0.5]
            L.append(f"| {nm} | {np.mean([p[pk] for p in allp]):.2f} | {np.mean([p['true'][tk] for p in allp]):.2f} | "
                     f"{sum(1 for p in hi if p['true'][tk] < 0.5)} of {len(hi)} |")
        zm = {k: _zsd([p["z_latent"][k] for p in allp]) for k in QN}
        L += ["", "Mean z at the picks (truth - prediction, latent sd): " + ", ".join(f"{k} {zm[k][1]:+.2f}" for k in QN)
              + ".", ""]
        res["campaign"] = dict(n=len(allp), calibration=cal, zmean={k: zm[k][1] for k in QN},
                               zsd={k: zm[k][0] for k in QN})
    # measured at the picks
    P = []
    for f in sorted(HERE.glob("picks606_*.json")):
        d = json.loads(f.read_text())
        P += [dict(x, run=d["run"]) for x in d["picks"]]
    built = [x for x in P if x.get("y")]
    if built:
        L += ["### Against what the lab measured on the picks it built", "",
              "The first build (bars cube) and test of each pick the run started, against the run's own prediction at "
              "the pick (`why606_meas.py picks`: z = (measured - mean) / predictive sd, the fitted noise included; the "
              "chance of passing each bar on one build, Phi((bar - mean) / predictive sd)). No truth involved: the "
              "model against the lab's own readings, round 8's \"next rows\" check on the planner's picks.", "",
              "| Days | Picks | Built | z sd: ys | log el | log por | log crack | 95 % coverage: log por | log crack | "
              "Density bar: predicted / passed | Crack-free: predicted / passed | Both: predicted / passed | "
              "Both, true part |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for lo, hi in ((0, 180), (180, 240), (240, 300), (300, 366), (0, 366)):
            ps = [x for x in built if lo <= x["day"] < hi]
            if not ps:
                continue
            zsd, cov = {}, {}
            for q in QN:
                zs = np.array([x["z"][q] for x in ps if q in x["z"]])
                zsd[q] = float(np.std(zs)) if len(zs) else float("nan")
                cov[q] = float(np.mean(np.abs(zs) <= 1.96)) if len(zs) else float("nan")
            L.append(f"| {lo}-{min(hi, 365)} | {sum(1 for x in P if lo <= x['day'] < hi)} | {len(ps)} | "
                     + " | ".join(f"{zsd[q]:.2f}" for q in QN) + f" | {cov['log_por']:.2f} | {cov['log_crack']:.2f} | "
                     f"{np.mean([x['p_dens_pred'] for x in ps]):.2f} / {np.mean([x['dens_pass'] for x in ps]):.2f} | "
                     f"{np.mean([x['p_crack_pred'] for x in ps]):.2f} / {np.mean([x['crack_pass'] for x in ps]):.2f} | "
                     f"{np.mean([x['p_dens_pred'] * x['p_crack_pred'] for x in ps]):.2f} / "
                     f"{np.mean([x['dens_pass'] and x['crack_pass'] for x in ps]):.2f} | "
                     f"{np.mean([x['true_dens_pass'] and x['true_crack_pass'] for x in ps]):.2f} |")
        L += ["", "| Predicted P(both bars), one build | Built picks | Mean predicted | Passed both (reported) | "
              "Passed both (true part) |", "|---|---|---|---|---|"]
        for lo, hi in ((0, .1), (.1, .3), (.3, .5), (.5, .7), (.7, .9), (.9, 1.01)):
            s = [x for x in built if lo <= x["p_dens_pred"] * x["p_crack_pred"] < hi]
            if s:
                L.append(f"| {lo:.1f}-{min(hi, 1):.1f} | {len(s)} | "
                         f"{np.mean([x['p_dens_pred'] * x['p_crack_pred'] for x in s]):.2f} | "
                         f"{np.mean([x['dens_pass'] and x['crack_pass'] for x in s]):.2f} | "
                         f"{np.mean([x['true_dens_pass'] and x['true_crack_pass'] for x in s]):.2f} |")
        mz = {q: float(np.mean([x["z"][q] for x in built if q in x["z"]])) for q in QN}
        L += ["", "Mean z at the built picks (measured - predicted, predictive sd): "
              + ", ".join(f"{q} {mz[q]:+.2f}" for q in QN) + ".", ""]
        res["measured_at_picks"] = dict(n_built=len(built), zmean=mz)
    # ---------------------------------------------------------------- 2. frozen
    if fro:
        L += ["## 2. Frozen decisions: every variant from the same rows", "", "### The points and the incumbent", "",
              "The incumbent qLogNEI improves on is E[max over the tested designs of u x 1{feasible}] under the joint "
              "posterior; qLogEI at the best observed improves on the best measured utility.", "",
              "| Run | Day | Tested | In flight (kept) | Best observed | Best posterior mean of a tested design | "
              "E[max], tested | E[max], tested + in flight |", "|---|---|---|---|---|---|---|---|"]
        for p in fro:
            t, ti = p["incumbent"].get("tested") or {}, p["incumbent"].get("tested_and_inflight") or {}
            L.append(f"| `{p['run']}` | {p['day']:.1f} | {p['n_base']} | {p['pending']} ({p['n_pend_kept']}) | "
                     f"{p['best_obs']:.3f} | {_f(t.get('max_post_mean'), 3)} | {_f(t.get('e_max'), 3)} | "
                     f"{_f(ti.get('e_max'), 3)} |")
        L += ["", "### Feasible picks by point and variant", "",
              "Each cell: feasible / picks, then the failures: density, crack, both, other.", "",
              "| Run | Day | " + " | ".join(LABEL[v] for v in VARS) + " |", "|---|---|" + "---|" * len(VARS)]
        for p in fro:
            cells = []
            for v in VARS:
                rs = [x for x in p["runs"] if x["variant"] == v and x.get("z") is not None]
                if not rs:
                    cells.append("–")
                    continue
                w = _why(rs)
                cells.append(f"{w['feasible']}/{w['n']}: {w['density']}, {w['crack']}, {w['both']}, {w['other']}")
            L.append(f"| `{p['run']}` | {p['day']:.0f} | " + " | ".join(cells) + " |")
        # pooled, paired by point (only points where both variants ran)
        L += ["", "### Pooled, by variant and by day", "",
              "Under the FULL model at each variant's picks. *Points ahead / behind*: points where the variant's mean true "
              "utility is above / below the full acquisition's (points where both ran).", "",
              "| Variant | Days | Points | Picks | Feasible | Fail: density | crack | both | other | True utility | "
              "Points ahead / behind full | Mean P(dens) / realized | Mean P(crack) / realized | Mean P(feasible) / "
              "realized | Mean P(made) | Made (truth) | z sd: ys | log el | log por | log crack |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        pooled = {}
        for v in VARS:
            for lo, hi in DAYS + ((0, 366),):
                pts = [p for p in fro if lo <= p["day"] < hi and any(x["variant"] == v for x in p["runs"])]
                rs = [x for p in pts for x in p["runs"] if x["variant"] == v and x.get("z") is not None]
                if not rs:
                    continue
                o = _pool(rs)
                ah = be = 0
                for p in pts:
                    a = [x["true"]["mean"] for x in p["runs"] if x["variant"] == v and x.get("z") is not None]
                    b = [x["true"]["mean"] for x in p["runs"] if x["variant"] == "full" and x.get("z") is not None]
                    if a and b and v != "full":
                        ah += np.mean(a) > np.mean(b) + 1e-9
                        be += np.mean(a) < np.mean(b) - 1e-9
                o.update(points=len(pts), ahead=int(ah), behind=int(be))
                pooled[f"{v}:{lo}-{hi}"] = o
                L.append(f"| {LABEL[v]} | {lo}-{min(hi, 365)} | {len(pts)} | {o['n']} | {o['feasible']} | {o['density']} | "
                         f"{o['crack']} | {o['both']} | {o['other']} | {o['true']:.3f} | "
                         f"{'–' if v == 'full' else f'{ah} / {be}'} | {o['p_dens']:.2f} / {o['real_dens']:.2f} | "
                         f"{o['p_crack']:.2f} / {o['real_crack']:.2f} | {o['p_feas']:.2f} / {o['real']:.2f} | "
                         f"{o['p_made']:.2f} | {o['made']:.2f} | " + " | ".join(f"{o['zsd'][k]:.2f}" for k in QN) + " |")
        L += ["", "Mean z (truth - prediction, latent sd) at each variant's picks, all points: "
              + "; ".join(f"{LABEL[v]}: " + ", ".join(f"{k} {pooled[f'{v}:0-366']['zmean'][k]:+.2f}" for k in QN)
                          for v in VARS if f"{v}:0-366" in pooled) + ".", ""]
        # round 8's own three points (round 7's run)
        r7 = sorted([json.loads(q.read_text()) for q in HERE.glob("r7_d*.json")], key=lambda x: x["day"])
        if r7:
            L += ["### Round 8's own three points (round 7's paired run)", "",
                  "Round 8's ablation (5 of 24 feasible for the full acquisition) froze **round 7's** paired gpbo7 run "
                  "(automated lab, seed 0: `ablate.TRACE`) at days 214.292, 270.458 and 330, not one of round 8's own "
                  "runs. There, with the rows rebuilt from that trace as round 8 did (`why606_r7.py`): the incumbent, "
                  "round 8's 8 picks per variant scored again by the full model and the truth, and the full acquisition "
                  "searched again (seed 0, a check that the rebuild is round 8's) and with the tested designs above the "
                  "mineral-burden cap left out of its baseline (`full_capped`, 4 seeds).", "",
                  "| Day | Tested (above the cap) | In flight | Best observed | Best posterior mean of u x feasible, "
                  "under the cap / above it | E[max], tested | E[max], tested under the cap |",
                  "|---|---|---|---|---|---|---|"]
            for q in r7:
                L.append(f"| {q['day']:.1f} | {q['n_base']} ({q['n_above_cap']}) | {q['pending']} | {q['best_obs']:.3f} | "
                         f"{_f(q['max_post_mean_under'], 3)} / {_f(q['max_post_mean_above'], 3)} | "
                         f"{_f(q['incumbent']['tested']['e_max'], 3)} | "
                         f"{_f(q['incumbent_under_cap']['tested']['e_max'], 3)} |")
            L += ["", "| Variant | Day | Picks | Feasible | Fail: density | crack | both | other | True utility | "
                  "Mean P(dens) / realized | Mean P(crack) / realized | Mean P(feasible) / realized | mean z: ys | "
                  "log el | log por | log crack |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
            V7 = ("full", "no_made", "no_density", "score_gp", "score_gp_tested", "best_f", "full_capped")
            r7res = {}
            for v in V7:
                for grp in [[q] for q in r7] + [r7]:
                    rs = [x for q in grp for x in (q["runs"] if v == "full_capped" else q["round8_picks"])
                          if x["variant"] == v and x.get("z") is not None]
                    if not rs:
                        continue
                    o = _pool(rs) if all(x.get("made") for x in rs) else _pool([dict(x, made=None) for x in rs])
                    dl = f"{grp[0]['day']:.0f}" if len(grp) == 1 else "all"
                    r7res[f"{v}:{dl}"] = o
                    L.append(f"| {LABEL.get(v, v)} | {dl} | {o['n']} | {o['feasible']} | {o['density']} | {o['crack']} | "
                             f"{o['both']} | {o['other']} | {o['true']:.3f} | {o['p_dens']:.2f} / {o['real_dens']:.2f} | "
                             f"{o['p_crack']:.2f} / {o['real_crack']:.2f} | {o['p_feas']:.2f} / {o['real']:.2f} | "
                             + " | ".join(f"{o['zmean'][k]:+.2f}" for k in QN) + " |")
            chk = [(q["day"], x["seed"], x.get("same_as_round8")) for q in r7 for x in q["runs"] if x["variant"] == "full"]
            L += ["", "The full acquisition searched again at seed 0 lands on round 8's pick: "
                  + ", ".join(f"day {d:.0f}: {'yes' if ok else 'no'}" for d, s_, ok in chk) + ".", ""]
            res["round8_points"] = dict(pooled=r7res, check=chk,
                                        points=[{k: q[k] for k in ("day", "n_base", "n_above_cap", "best_obs", "incumbent",
                                                                   "incumbent_under_cap", "max_post_mean_under",
                                                                   "max_post_mean_above", "above_cap")} for q in r7])
        # the fixed QMC draws
        mcs = sorted([json.loads(q.read_text()) for q in HERE.glob("mc_*.json")], key=lambda x: (x["run"] != "r7", x["run"], x["day"]))
        if mcs:
            L += ["### The full acquisition on other QMC draws", "",
                  "gpbo7's acquisition is a Monte Carlo estimate on one fixed set of 128 QMC draws (seed 0), which the GA "
                  "maximizes. At a point, the full acquisition built again on draws of seeds 1-4 (128 each) and on 1024 "
                  "draws, and every pick already made there valued under each (`why606_mc.py`; `r7`: round 8's own points "
                  "above). *Drop*: the pick's log acquisition on gpbo7's own draws less that on the others (median); "
                  "large where a pick's value rests on a few of the fixed draws.", "",
                  "| Run | Day | Variant | Picks | Feasible | Mean P(dens) | Log acq., seed 0 | Seeds 1-4 | 1024 draws | "
                  "Drop to seeds 1-4 | Drop to 1024 |", "|---|---|---|---|---|---|---|---|---|---|---|"]
            mcres = []
            for q in mcs:
                for v in [x for x in VARS + ("no_made", "score_gp_tested") if any(y["variant"] == x for y in q["picks"])]:
                    ps = [x for x in q["picks"] if x["variant"] == v]
                    a = [x["value"]["s0_mc128"] for x in ps]
                    b = [float(np.mean([x["value"][f"s{k}_mc128"] for k in (1, 2, 3, 4)])) for x in ps]
                    c = [x["value"]["s0_mc1024"] for x in ps]
                    row = dict(run=q["run"], day=q["day"], variant=v, n=len(ps), feasible=sum(x["true"] > 0 for x in ps),
                               p_dens=float(np.mean([x["p_dens"] for x in ps])), s0=float(np.mean(a)),
                               s14=float(np.mean(b)), mc1024=float(np.mean(c)),
                               drop14=float(np.median(np.subtract(a, b))), drop1024=float(np.median(np.subtract(a, c))))
                    mcres.append(row)
                    L.append(f"| `{q['run']}` | {q['day']:.0f} | {LABEL.get(v, v)} | {row['n']} | {row['feasible']} | "
                             f"{row['p_dens']:.2f} | {row['s0']:.2f} | {row['s14']:.2f} | {row['mc1024']:.2f} | "
                             f"{row['drop14']:.2f} | {row['drop1024']:.2f} |")
            L.append("")
            res["qmc"] = mcres
        # random designs
        if rnd:
            L += ["### The same model at designs nobody chose", "",
                  "200 designs drawn uniformly from the search region at a point, against the same variants' picks at "
                  "the same points.", "",
                  "| Designs | Points | n | Mean P(feasible) | Realized | z sd: ys | log el | log por | log crack | "
                  "mean z: ys | log el | log por | log crack |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
            keys = set(rnd)
            pts = [p for p in fro if (p["run"], int(round(p["day"]))) in keys]
            R = [d for k in keys for d in rnd[k]["designs"]]
            for nm, rs in [("uniform random", R)] + [
                    (LABEL[v], [x for p in pts for x in p["runs"] if x["variant"] == v and x.get("z") is not None])
                    for v in VARS]:
                if not rs:
                    continue
                zs = {k: _zsd([x["z_scores"][k]["z_latent"] for x in rs]) for k in QN}
                L.append(f"| {nm} | {len(keys)} | {len(rs)} | {np.mean([x['model']['p_feas'] for x in rs]):.2f} | "
                         f"{np.mean([x['true']['feasible'] for x in rs]):.2f} | "
                         + " | ".join(f"{zs[k][0]:.2f}" for k in QN) + " | "
                         + " | ".join(f"{zs[k][1]:+.2f}" for k in QN) + " |")
            L += ["", "| P(feasible), random designs | n | Mean predicted | Realized |", "|---|---|---|---|"]
            L += [f"| {c['bin']} | {c['n']} | {c['pred']:.2f} | {c['real']:.2f} |"
                  for c in W._calib_rows([(x["model"]["p_feas"], x["true"]["feasible"]) for x in R])]
            L.append("")
        res["frozen"] = dict(pooled=pooled, points=[dict(run=p["run"], day=p["day"], best_obs=p["best_obs"],
                                                          incumbent=p["incumbent"]) for p in fro])
    # ---------------------------------------------------------------- 3. gap and phantom
    gp = HERE / "gap606.json"
    if gp.exists():
        g = json.loads(gp.read_text())
        L += ["## 3. What the lab reads against the part, and the phantom incumbent", "",
              "### The reported readings against the part's own (every printed cube of round 8's paired runs)", "",
              "| Cubes | n | Bar | Reported pass | True pass | True fail when reported pass | Reported fail when true pass |",
              "|---|---|---|---|---|---|---|"]
        for nm in ("all_cubes", "tested_bars"):
            t = g[nm]
            for b in ("density", "crack", "both"):
                x = t[b]
                L.append(f"| {nm.replace('_', ' ')} | {t['n']} | {b} | {x['measured_pass']:.3f} | {x['true_pass']:.3f} | "
                         f"{x['true_fail_given_measured_pass']:.3f} | {x['measured_fail_given_true_pass']:.3f} |")
        L += ["", f"A true density of 0.990-0.995 reads as passing in {g['all_cubes']['true_0990_0995_read_as_passing']:.0%} "
              f"of cubes; reported minus true density, median {g['all_cubes']['density_bias_median']:+.4f}.", ""]
        res["gap"] = g
    ph = HERE / "phantom606.json"
    if ph.exists():
        d = json.loads(ph.read_text())
        L += ["### The phantom incumbent", "",
              "`bo7.Acq`'s objective has no mineral-burden cap: the search keeps candidates under it as a linear limit, "
              "but qLogNEI's baseline holds every tested design, the old start's too. A tested design above the cap "
              "that met both bars counts at its uncapped utility, though the planner's own score (`al_obs_utility`) "
              "and the truth give it 0. Per decision, from its snapshot:", "",
              "| Run | Decisions | With a phantom above the best observed | Days | Phantom, mean | Best observed then, "
              "mean |", "|---|---|---|---|---|---|"]
        for run, recs in d.items():
            ab = [x for x in recs if x["above"]]
            L.append(f"| `{run}` | {len(recs)} | {len(ab)} | "
                     + (f"{ab[0]['day']:.0f}-{ab[-1]['day']:.0f} | {np.mean([x['phantom'] for x in ab]):.3f} | "
                        f"{np.mean([x['best_obs'] for x in ab]):.3f} |" if ab else "– | – | – |"))
        L.append("")
        res["phantom"] = {run: sum(1 for x in recs if x["above"]) for run, recs in d.items()}
    (HERE / "why606.json").write_text(json.dumps(res, default=float, indent=1))
    md = HERE / "why606.md"
    notes = md.read_text().split(W.NOTES, 1)[1] if md.exists() and W.NOTES in md.read_text() else "\n"
    md.write_text("\n".join(L) + "\n" + W.NOTES + notes)
    print("written", md)


def _camp_row(name, days, ps):
    w = [p["true"]["why"] for p in ps]
    n = len(w)
    f, d, c, b = w.count("feasible"), w.count("density"), w.count("crack"), w.count("density+crack")
    zs = {k: _zsd([p["z_latent"][k] for p in ps])[0] for k in QN}
    return (f"| {name} | {days} | {n} | {f} ({f / n:.0%}) | {d} | {c} | {b} | {n - f - d - c - b} | "
            f"{np.mean([p['p_feas'] for p in ps]):.2f} | {np.mean([p['true']['feasible'] for p in ps]):.2f} | "
            + " | ".join(f"{zs[k]:.2f}" for k in QN) + " |")


if __name__ == "__main__":
    main()
