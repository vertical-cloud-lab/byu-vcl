"""Round 7's paired check (issue 591, step 8): old ``gpbo``, ``gpbo7``, ``saasbo7`` and random search, both labs, one
year, paired seeds. A check, not a result: a few seeds an arm.

    cd vertical-lab
    python out/twin6/checks/acqopt591/round7/paired7.py RUN_DIR --out DIR [--targets DIR]

``RUN_DIR`` holds ``trace_row.py``'s ``<lab>_<policy>_s<seed>.row.pkl.xz`` and ``.trace.json.xz`` and the queue's
``queue.json`` (exit codes). A run that crashed counts as a failure: best utility 0, flagged. Per run and campaign:

* best true utility of a new alloy (the twin's truth, ``bench6``'s ``best_new``) and new alloys tested;
* designs started, failed (no result and no work left), in flight; failed designs and powder lots per alloy tested;
* the share of a started design's process settings within 5 % of a bound (its registered settings, as picked);
* repeats: powder lots for a composition that already had one, as a share of all lots (copper's top-ups into a lot
  for its large deposit are not counted);
* the first day at or above each seed's own T1 and T2 (``twin/targets7.py``, at tuned settings) and round 6's;
* aluminum's failures by the step that ended them (``failures.py``);
* CPU seconds of the run (this runner: the planners' own work plus the engine's).

Writes ``DIR/paired7.json``, ``DIR/paired7.md`` and ``DIR/paired7.png``. Everything is simulated.
"""
from __future__ import annotations

import json
import lzma
import pickle
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[4]))

ARMS = ("gpbo", "gpbo7", "saasbo7", "random_uniform")
LABEL = {"gpbo": "old gpbo", "gpbo7": "gpbo7", "saasbo7": "saasbo7", "random_uniform": "random"}
COLOR = {"gpbo": "#257de0", "gpbo7": "#f47230", "saasbo7": "#00b894", "random_uniform": "#f2a600"}
LABS = ("vertical", "conventional")
LAB_LABEL = {"vertical": "automated lab", "conventional": "conventional lab"}
CAMPS = ("flaime_al", "onr_cu")


def _bound_share(design, space, tol=0.05):
    xs = []
    for v in space.process:
        x = design.get(v.name)
        if x is None:
            continue
        u = float(v.to_unit(x))
        xs.append(u <= tol or u >= 1 - tol)
    return float(np.mean(xs)) if xs else None


def _any_bound(design, space, tol=0.05):
    b = _bound_share(design, space, tol)
    return None if b is None else float(b > 0)


def _decisions(d: Path, lab, k, pol, seed):
    """The bo7 arms' decision logs (``TWIN_ACQOPT_LOG``, one record a search): searches, searches per simulated day
    over the run and over its last 60 days, the median wall seconds of a search, and the models' updates by kind."""
    f = d / f"logs_{lab}" / f"{k}_{pol}_s{seed}" / "decisions.jsonl"
    if not f.exists():
        return None
    L = [json.loads(x) for x in open(f)]
    if not L:
        return None
    days = np.array([r["day"] for r in L])
    first, last = float(days[0]), float(days[-1])
    upd = Counter()
    for r in L:
        upd.update((r.get("what") or {}).values())
    late = days >= last - 60
    return dict(searches=len(L), first_day=first, last_day=last,
                per_day=len(L) / max(last - first, 1.0), per_day_last60=float(late.sum()) / 60.0,
                wall_s_median=float(np.median([r.get("wall_s", 0.0) for r in L])), updates=dict(upd),
                pick_edge_share=float(np.mean([float(p.get("edge", 0) > 0) for r in L for p in r.get("picks", [])]))
                if any(r.get("picks") for r in L) else None)


def _hit(curve, t):
    for day, _spent, best in curve:
        if best >= t - 1e-9:
            return float(day)
    return None


def run_stats(d: Path, lab, pol, seed, queue, T_seed, T_r6):
    from twin import spaces as SP
    name = f"{lab}_{pol}_s{seed}"
    q = queue.get(name, {})
    rowp, trp = d / f"{name}.row.pkl.xz", d / f"{name}.trace.json.xz"
    out = dict(name=name, lab=lab, policy=pol, seed=seed, status=q.get("status", "done" if trp.exists() else "missing"),
               queue=q, campaigns={})
    stopped = json.loads((d / "stopped.json").read_text()) if (d / "stopped.json").exists() else {}
    if name in stopped and not trp.exists():
        # stopped for time, not crashed: no row, so out of the means; its decision logs give the planner's own measured
        # best on the day it stopped
        out.update(status="stopped", why=stopped[name], partial={})
        for k in CAMPS:
            f = d / f"logs_{lab}" / f"{k}_{pol}_s{seed}" / "decisions.jsonl"
            if f.exists():
                L = [json.loads(x) for x in open(f)]
                if L:
                    out["partial"][k] = dict(day=L[-1]["day"], best_obs=L[-1].get("best_obs"), searches=len(L),
                                             n_tested=(L[-1].get("n_q") or {}).get("ys"))
        return out
    if not (rowp.exists() and trp.exists()):
        if out["status"] == "crashed":
            out["campaigns"] = {k: dict(best_true=0.0, crashed=True) for k in CAMPS}
        return out
    row = pickle.load(lzma.open(rowp))
    tr = json.load(lzma.open(trp, "rt"))
    out.update(status="done", cpu_s=tr.get("cpu_s"), wall_s=tr.get("wall_s"), run_id=tr.get("run_id"))
    for k in CAMPS:
        c, tc, space = row["campaigns"][k], tr["campaigns"][k], SP.SPACES[k]
        started = [x for x in tc["designs"] if x.get("lots")]
        res = [x for x in started if x.get("true")]
        live = [x for x in started if not x.get("true") and (x.get("pending") or x.get("todo"))]
        failed = [x for x in started if not x.get("true") and not (x.get("pending") or x.get("todo"))]
        lots = sum(len(x["lots"]) for x in started)
        own = [(x, L) for x in started for L in x["lots"] if L.get("into") is None]     # copper's top-ups are not repeats
        comps = Counter(tuple(round(float(x["design"].get(e, 0.0)), 3) for e in space.elements) for x, _ in own)
        n_t = int(c["n_new_alloys"])
        bs = [b for b in (_bound_share(x["design"], space) for x in started) if b is not None]
        ab = [b for b in (_any_bound(x["design"], space) for x in started) if b is not None]
        curve = c.get("curve_new") or []
        st = dict(best_true=float(c["best_new"]), n_tested=n_t, n_started=len(started), n_results=len(res),
                  n_failed=len(failed), n_inflight=len(live), n_lots=lots,
                  failed_per_tested=len(failed) / n_t if n_t else None, lots_per_tested=lots / n_t if n_t else None,
                  bound_share=float(np.mean(bs)) if bs else None, any_bound_share=float(np.mean(ab)) if ab else None,
                  repeat_lot_share=(len(own) - len(comps)) / len(own) if own else None,
                  T1_seed=T_seed["T1"][k] if T_seed else None, T2_seed=T_seed["T2"][k] if T_seed else None,
                  oracle_seed=T_seed["oracle"][k] if T_seed else None,
                  above_oracle=bool(T_seed and float(c["best_new"]) > T_seed["oracle"][k] + 1e-9),
                  T1_day_seed=_hit(curve, T_seed["T1"][k]) if T_seed else None,
                  T2_day_seed=_hit(curve, T_seed["T2"][k]) if T_seed else None,
                  T1_day_r6=_hit(curve, T_r6["T1"][k]), T2_day_r6=_hit(curve, T_r6["T2"][k]),
                  first_above_0=next((float(day) for day, _s, b in curve if b > 0), None),
                  policy_counts=c.get("policy_counts"), decisions=_decisions(d, lab, k, pol, seed))
        out["campaigns"][k] = st
    try:
        import failures as F
        fs = F.summarize(trp)
        out["al_failed_by_step"] = fs["failed_by_step"]
        out["al_failed_by_step_cause"] = fs["failed_by_step_cause"]
        out["al_results_by_reason"] = fs["results_by_reason"]
    except Exception as e:                                   # noqa: BLE001
        out["al_failed_by_step_error"] = repr(e)
    return out


def aggregate(runs):
    agg = {}
    for lab in LABS:
        for k in CAMPS:
            for pol in ARMS:
                rs = [r for r in runs if r["lab"] == lab and r["policy"] == pol]
                if not rs:
                    continue
                cs = [r["campaigns"].get(k) for r in rs if r["campaigns"].get(k)]
                f = lambda key: [x[key] for x in cs if x.get(key) is not None]           # noqa: E731
                a = dict(n_seeds=len(rs), seeds=[r["seed"] for r in rs], n_crashed=sum(r["status"] == "crashed" for r in rs),
                         n_missing=sum(r["status"] in ("missing", "running") for r in rs))
                for key in ("best_true", "n_tested", "failed_per_tested", "lots_per_tested", "bound_share",
                            "any_bound_share", "repeat_lot_share", "n_failed", "n_lots", "n_inflight"):
                    v = f(key)
                    a[key] = dict(mean=float(np.mean(v)) if v else None, sd=float(np.std(v, ddof=1)) if len(v) > 1 else None,
                                  per_seed=v)
                a["T1_seed_hits"] = sum(1 for x in cs if x.get("T1_day_seed") is not None)
                a["T2_seed_hits"] = sum(1 for x in cs if x.get("T2_day_seed") is not None)
                a["T1_r6_hits"] = sum(1 for x in cs if x.get("T1_day_r6") is not None)
                a["n_above_oracle"] = sum(1 for x in cs if x.get("above_oracle"))
                a["cpu_h"] = dict(mean=float(np.mean([r["cpu_s"] for r in rs if r.get("cpu_s")]) / 3600)
                                  if any(r.get("cpu_s") for r in rs) else None,
                                  per_seed=[round(r["cpu_s"] / 3600, 3) for r in rs if r.get("cpu_s")])
                ds = [x["decisions"] for x in cs if x.get("decisions")]
                if ds:
                    upd = Counter()
                    for x in ds:
                        upd.update(x["updates"])
                    a["decisions"] = dict(searches=float(np.mean([x["searches"] for x in ds])),
                                          per_day=float(np.mean([x["per_day"] for x in ds])),
                                          per_day_last60=float(np.mean([x["per_day_last60"] for x in ds])),
                                          wall_s_median=float(np.median([x["wall_s_median"] for x in ds])),
                                          updates=dict(upd),
                                          pick_edge_share=float(np.mean([x["pick_edge_share"] for x in ds
                                                                         if x["pick_edge_share"] is not None])))
                agg[f"{lab}|{k}|{pol}"] = a
    # paired differences in best true utility (same lab, campaign and seed)
    pairs = {}
    for lab in LABS:
        for k in CAMPS:
            for a_, b_ in (("gpbo7", "random_uniform"), ("gpbo7", "gpbo"), ("saasbo7", "gpbo7"), ("gpbo", "random_uniform")):
                d = []
                for s in sorted({r["seed"] for r in runs}):
                    ra = next((r for r in runs if (r["lab"], r["policy"], r["seed"]) == (lab, a_, s)), None)
                    rb = next((r for r in runs if (r["lab"], r["policy"], r["seed"]) == (lab, b_, s)), None)
                    if ra and rb and ra["campaigns"].get(k) and rb["campaigns"].get(k):
                        d.append(ra["campaigns"][k]["best_true"] - rb["campaigns"][k]["best_true"])
                if d:
                    pairs[f"{lab}|{k}|{a_}-{b_}"] = dict(n=len(d), mean=float(np.mean(d)), wins=sum(x > 1e-9 for x in d),
                                                         losses=sum(x < -1e-9 for x in d), per_seed=d)
    return agg, pairs


def figure(runs, path, camp="flaime_al"):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    metrics = [("best_true", "best true utility, new alloy"), ("failed_per_tested", "failed designs per alloy tested"),
               ("lots_per_tested", "powder lots per alloy tested"), ("bound_share", "settings within 5 % of a bound")]
    arms = [a for a in ARMS if any(r["policy"] == a for r in runs)]
    fig, axs = plt.subplots(len(metrics), 2, figsize=(7.6, 2.35 * len(metrics)), dpi=150, squeeze=False)
    for j, lab in enumerate(LABS):
        for i, (m, title) in enumerate(metrics):
            ax = axs[i, j]
            seeds = sorted({r["seed"] for r in runs if r["lab"] == lab})
            for s in seeds:                                    # one thin line per seed joins its arms (paired)
                ys = []
                for a in arms:
                    r = next((r for r in runs if (r["lab"], r["policy"], r["seed"]) == (lab, a, s)), None)
                    v = r["campaigns"].get(camp, {}).get(m) if r else None
                    ys.append(np.nan if v is None else v)
                ax.plot(range(len(arms)), ys, color="#d0d0d0", lw=1, zorder=1)
            for x, a in enumerate(arms):
                vs = [r["campaigns"][camp].get(m) for r in runs if r["lab"] == lab and r["policy"] == a
                      and r["campaigns"].get(camp) and r["campaigns"][camp].get(m) is not None]
                crashed = sum(1 for r in runs if r["lab"] == lab and r["policy"] == a and r["status"] == "crashed")
                if vs:
                    ax.scatter([x] * len(vs), vs, s=30, color=COLOR[a], edgecolor="white", linewidth=1, zorder=3)
                    ax.plot([x - 0.22, x + 0.22], [np.mean(vs)] * 2, color="#191919", lw=2, zorder=4)
                if crashed:
                    ax.text(x, ax.get_ylim()[0], f"{crashed} crashed", ha="center", va="bottom", fontsize=6.5, color="#666666")
            ax.set_xticks(range(len(arms)))
            ax.set_xticklabels([LABEL[a] for a in arms], fontsize=7.5, color="#191919")
            ax.tick_params(axis="y", labelsize=7, colors="#666666")
            ax.set_title(f"{LAB_LABEL[lab]}: {title}", fontsize=8, color="#191919", loc="left")
            for sp_ in ("top", "right"):
                ax.spines[sp_].set_visible(False)
            for sp_ in ("left", "bottom"):
                ax.spines[sp_].set_color("#e6e6e6")
            ax.grid(axis="y", color="#e6e6e6", lw=0.6)
            ax.set_axisbelow(True)
    fig.suptitle(f"Paired check, {'aluminum' if camp == 'flaime_al' else 'copper'}, one year: dots are seeds (lines join "
                 "a seed's arms), bars are means. Simulated.",
                 fontsize=8.5, color="#191919", x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def report(agg, pairs, runs):
    fmt = lambda a, key, nd=3: "–" if not a or a[key]["mean"] is None else (                      # noqa: E731
        f"{a[key]['mean']:.{nd}f}" + (f" ± {a[key]['sd']:.{nd}f}" if a[key]["sd"] is not None else ""))
    L = ["| Lab | Campaign | Planner | Seeds (crashed) | Best true utility | New alloys tested | Failed designs per alloy tested "
         "| Powder lots per alloy tested | Settings at a bound | Repeat lots | T1 / T2 hits (own seed's targets) "
         "| T1 hits (round 6's) | CPU-h a run |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for lab in LABS:
        for k in CAMPS:
            for pol in ARMS:
                a = agg.get(f"{lab}|{k}|{pol}")
                if not a:
                    continue
                L.append(f"| {LAB_LABEL[lab]} | {k} | {LABEL[pol]} | {a['n_seeds']} ({a['n_crashed']}) | {fmt(a, 'best_true')} | "
                         f"{fmt(a, 'n_tested', 1)} | {fmt(a, 'failed_per_tested', 2)} | {fmt(a, 'lots_per_tested', 2)} | "
                         f"{fmt(a, 'bound_share', 2)} | {fmt(a, 'repeat_lot_share', 2)} | {a['T1_seed_hits']} / {a['T2_seed_hits']} | "
                         f"{a['T1_r6_hits']} | " + (f"{a['cpu_h']['mean']:.2f}" if a["cpu_h"]["mean"] else "–") + " |")
    L += ["", "Designs started with any setting within 5 % of a bound, designs in flight at the end, and CPU-h per seed:", "",
          "| Lab | Campaign | Planner | Any setting at a bound | In flight at the end | CPU-h per seed |", "|---|---|---|---|---|---|"]
    for lab in LABS:
        for k in CAMPS:
            for pol in ARMS:
                a = agg.get(f"{lab}|{k}|{pol}")
                if not a:
                    continue
                L.append(f"| {LAB_LABEL[lab]} | {k} | {LABEL[pol]} | {fmt(a, 'any_bound_share', 2)} | {fmt(a, 'n_inflight', 1)} | "
                         + ", ".join(f"{x:.2f}" for x in a["cpu_h"].get("per_seed", [])) + " |")
    L += ["", "The new planners' searches (decision logs; one record a search) and model updates (per quantity, summed "
          "over seeds; `same`: no new rows):", "",
          "| Lab | Campaign | Planner | Searches a run | Per simulated day (run / last 60 days) | Median s a search "
          "| Picks with a setting at a bound | Updates |", "|---|---|---|---|---|---|---|---|"]
    for lab in LABS:
        for k in CAMPS:
            for pol in ARMS:
                a = agg.get(f"{lab}|{k}|{pol}")
                if not a or not a.get("decisions"):
                    continue
                x = a["decisions"]
                L.append(f"| {LAB_LABEL[lab]} | {k} | {LABEL[pol]} | {x['searches']:.0f} | {x['per_day']:.2f} / "
                         f"{x['per_day_last60']:.2f} | {x['wall_s_median']:.1f} | {x['pick_edge_share']:.2f} | "
                         + ", ".join(f"{u} {n}" for u, n in sorted(x["updates"].items(), key=lambda kv: -kv[1])) + " |")
    st = [r for r in runs if r.get("status") == "stopped"]
    if st:
        L += ["", "Runs stopped for time (not crashed; out of the means above), with the planner's own measured best on the "
              "day they stopped (its noisy readings, not the true utility):", "",
              "| Run | Campaign | Day | Measured best | Searches | Alloys tested |", "|---|---|---|---|---|---|"]
        for r in st:
            for k, x in r.get("partial", {}).items():
                L.append(f"| {r['name']} | {k} | {x['day']:.1f} | " + (f"{x['best_obs']:.3f}" if x.get("best_obs") is not None
                         else "–") + f" | {x['searches']} | {x.get('n_tested') or '–'} |")
    L += ["", "Paired differences in best true utility (same lab, campaign and seed):", "",
          "| Lab | Campaign | Comparison | Seeds | Mean difference | Wins / losses | Per seed |", "|---|---|---|---|---|---|---|"]
    for key, p in pairs.items():
        lab, k, cmp_ = key.split("|")
        a_, b_ = cmp_.split("-")
        L.append(f"| {LAB_LABEL[lab]} | {k} | {LABEL[a_]} − {LABEL[b_]} | {p['n']} | {p['mean']:+.3f} | {p['wins']} / "
                 f"{p['losses']} | " + ", ".join(f"{x:+.3f}" for x in p["per_seed"]) + " |")
    above = [(r["name"], k, x["best_true"], x["oracle_seed"]) for r in runs if r.get("status") == "done"
             for k, x in r.get("campaigns", {}).items() if x.get("above_oracle")]
    n_chk = sum(1 for r in runs if r.get("status") == "done" for x in r.get("campaigns", {}).values()
                if x.get("oracle_seed") is not None)
    L += ["", (f"No run's best true utility is above its seed's oracle ({n_chk} run-campaigns checked)." if not above else
               "Runs above their seed's oracle: " + "; ".join(f"{n} {k} {b:.3f} > {o:.3f}" for n, k, b, o in above))]
    L += ["", "Aluminum's failed designs by the step that ended them (sum over seeds):", "",
          "| Lab | Planner | atomize | powder | print: density | print: cracks | print: both | other |", "|---|---|---|---|---|---|---|---|"]
    for lab in LABS:
        for pol in ARMS:
            rs = [r for r in runs if r["lab"] == lab and r["policy"] == pol and r.get("al_failed_by_step")]
            if not rs:
                continue
            s = Counter()
            for r in rs:
                s.update(r["al_failed_by_step"])
            L.append(f"| {LAB_LABEL[lab]} | {LABEL[pol]} | " + " | ".join(str(s.get(x, 0)) for x in (
                "atomize", "powder", "print: density", "print: cracks", "print: both", "other")) + " |")
    return "\n".join(L) + "\n"


def main(argv):
    d = Path(argv[0])
    outdir = Path(argv[argv.index("--out") + 1]) if "--out" in argv else d
    tdir = Path(argv[argv.index("--targets") + 1]) if "--targets" in argv else None
    outdir.mkdir(parents=True, exist_ok=True)
    queue = json.loads((d / "queue.json").read_text()) if (d / "queue.json").exists() else {}
    from twin import bench2 as B2
    T_r6 = B2.targets()
    names = sorted({p.name.split(".")[0] for p in d.glob("*_s*.trace.json.xz")} |
                   {k for k in queue if not k.startswith("_")})
    runs = []
    for nm in names:
        lab, rest = nm.split("_", 1)
        pol, s = rest.rsplit("_s", 1)
        T_seed = None
        if tdir is not None and (tdir / f"seed{int(s)}.json").exists():
            o = json.loads((tdir / f"seed{int(s)}.json").read_text())
            T_seed = {t: {k: o["campaigns"][k][t] for k in o["campaigns"]} for t in ("T1", "T2", "oracle")}
        runs.append(run_stats(d, lab, pol, int(s), queue, T_seed, T_r6))
        print(nm, runs[-1]["status"], flush=True)
    agg, pairs = aggregate([r for r in runs if r["campaigns"]])
    (outdir / "paired7.json").write_text(json.dumps(dict(runs=runs, agg=agg, pairs=pairs), indent=1, default=float))
    (outdir / "paired7.md").write_text(report(agg, pairs, runs))
    figure([r for r in runs if r["campaigns"]], outdir / "paired7.png")
    figure([r for r in runs if r["campaigns"]], outdir / "paired7_cu.png", camp="onr_cu")
    print(report(agg, pairs, runs))


if __name__ == "__main__":
    main(sys.argv[1:])
