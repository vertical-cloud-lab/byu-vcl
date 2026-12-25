"""Round 8's paired year (issue 591, item 7), with item 4's recommendation and item 8's fairness table.

    cd vertical-lab
    python out/twin6/checks/acqopt591/round8/paired8.py RUN_DIR --out DIR [--targets out/twin6/targets7]

``RUN_DIR`` holds ``run8.py``'s ``<lab>_<policy>_s<seed>.row.pkl.xz``, ``.trace.json.xz`` and ``.rec.json``, the
decision logs (``logs_<lab>_<policy>_s<seed>/<campaign>_<policy>_s<seed>/decisions.jsonl``) and ``queue8.py``'s
``queue_*.json``. The arms are ``gpbo7``, old ``gpbo``, random search (``random_uniform``) and random search behind
``gpbo7``'s "made" and density models (``random_filtered``), on paired seeds: the same engine draws for the same
object in every arm (``a7.keyed``), the HPC stream on its own ids (``a7.ids``).

Everything ``round7/paired7.py`` reports per run (best true utility of a new alloy tested, failures, lots, settings at a
bound, repeats, days to each seed's T1 and T2, CPU), plus:

* **the recommendation** (item 4): at each date in ``rec.json``, the true utility of the alloy the arm would recommend,
  the one rule for every arm (the largest posterior mean of the utility, constraints included, under the same models
  fitted to that arm's own data: ``bo7.recommend``), beside the true utility of the best alloy it tested;
* **paired differences** for every pair of arms, in the best tested and in the recommended alloy's true utility;
* **the fairness table** (issue 593's item 11): what each arm starts from, chooses, filters and is charged.

Writes ``DIR/paired8.json``, ``DIR/paired8.md``, ``DIR/paired8.png`` (aluminum), ``DIR/paired8_cu.png`` (copper) and
``DIR/rec8.png``. Everything is simulated.
"""
from __future__ import annotations

import json
import lzma
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "round7"))
sys.path.insert(0, str(HERE.parents[4]))
import paired7 as P7                                    # noqa: E402

ARMS = ("gpbo7", "gpbo", "random_filtered", "random_uniform")
P7.ARMS = ARMS
P7.LABEL.update(gpbo7="gpbo7", gpbo="old gpbo", random_filtered="filtered random", random_uniform="random")
# round 7's colours for the arms it had; filtered random takes the next categorical slot (validated together)
P7.COLOR.update(random_filtered="#ee7fac")
LABEL, COLOR, LABS, LAB_LABEL, CAMPS = P7.LABEL, P7.COLOR, P7.LABS, P7.LAB_LABEL, P7.CAMPS
CAMP_LABEL = {"flaime_al": "aluminum", "onr_cu": "copper"}
PAIRS = (("gpbo7", "random_uniform"), ("gpbo7", "random_filtered"), ("gpbo7", "gpbo"),
         ("random_filtered", "random_uniform"), ("gpbo", "random_uniform"))


def _decisions8(d: Path, lab, k, pol, seed):
    """``paired7._decisions`` on round 8's layout, plus picks a search."""
    f = d / f"logs_{lab}_{pol}_s{seed}" / f"{k}_{pol}_s{seed}" / "decisions.jsonl"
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
    picks = [p for r in L for p in r.get("picks", [])]
    return dict(searches=len(L), first_day=first, last_day=last, picks=len(picks),
                per_day=len(L) / max(last - first, 1.0), per_day_last60=float(late.sum()) / 60.0,
                wall_s_median=float(np.median([r.get("wall_s", 0.0) for r in L])),
                wall_s_total=float(np.sum([r.get("wall_s", 0.0) for r in L])), updates=dict(upd),
                pick_edge_share=float(np.mean([float(p.get("edge", 0) > 0) for p in picks])) if picks else None)


P7._decisions = _decisions8


def load_queue(d: Path) -> dict:
    Q = {}
    for f in sorted(d.glob("queue_*.json")):
        try:
            Q.update(json.loads(f.read_text()))
        except json.JSONDecodeError:
            pass
    return Q


def rec_of(d: Path, name: str):
    f = d / f"{name}.rec.json"
    if not f.exists():
        return None
    o = json.loads(f.read_text())
    out = {}
    for at in o["rec"]:
        for k, r in at.items():
            rt, why = r.get("rec_true"), r.get("why")
            if r.get("rec") is not None and (r.get("rec_post") or 0.0) <= 0.0:
                # The models rate every tested alloy at 0: no ranking, and run8's tie-break (the lowest design id)
                # would be an arbitrary pick. Scored as no recommendation (0), as for too few rows.
                rt, why = None, "every tested alloy's posterior utility is 0: no ranking"
            out.setdefault(k, []).append(dict(day=float(r["day"]), rec_true=rt, best_true=r.get("best_true"),
                                              n_tested=r.get("n_tested"), rec_post=r.get("rec_post"),
                                              rec=r.get("rec"), why=why, rec_true_tiebreak=r.get("rec_true")))
    return dict(rec=out, cpu_hook_s=o.get("cpu_hook_s"), cpu_run_s=o.get("cpu_run_s"))


def think_of(d: Path, name: str):
    """Round 6f's thinking-time report from the trace (``run8._r6f``), per campaign: hours charged and delay."""
    f = d / f"{name}.trace.json.xz"
    if not f.exists():
        return None
    tr = json.load(lzma.open(f, "rt"))
    r = tr.get("r6f") or {}
    out = {}
    for k, c in (r.get("campaigns") or {}).items():
        out[k] = dict(charged_h=c.get("charged_h"), delay_h=c.get("delay_h"), calls=c.get("calls_charged"),
                      held=c.get("calls_held"), acts_delayed=c.get("acts_delayed"), by=c.get("by"))
    return dict(think=out, on=r.get("think"), cpu_run_s=tr.get("cpu_run_s"), cpu_hook_s=tr.get("cpu_hook_s"),
                keyed7=tr.get("keyed7"), code=None)


def _pair(runs, lab, k, a_, b_, get):
    d = []
    for s in sorted({r["seed"] for r in runs}):
        ra = next((r for r in runs if (r["lab"], r["policy"], r["seed"]) == (lab, a_, s)), None)
        rb = next((r for r in runs if (r["lab"], r["policy"], r["seed"]) == (lab, b_, s)), None)
        va, vb = (get(ra, k) if ra else None), (get(rb, k) if rb else None)
        if va is not None and vb is not None:
            d.append((s, va - vb))
    if not d:
        return None
    x = np.array([v for _, v in d])
    return dict(n=len(d), seeds=[s for s, _ in d], mean=float(x.mean()), sd=float(x.std(ddof=1)) if len(x) > 1 else None,
                wins=int((x > 1e-9).sum()), losses=int((x < -1e-9).sum()), per_seed=[float(v) for v in x])


def _best(r, k):
    c = (r.get("campaigns") or {}).get(k)
    return None if not c else c.get("best_true")


def _rec_at(day):
    def get(r, k):
        R = ((r.get("rec") or {}).get("rec") or {}).get(k) or []
        x = next((a for a in R if abs(a["day"] - day) < 0.5), None)
        if x is None:
            return None                                   # no record on the day (run stopped before it)
        return 0.0 if x.get("rec_true") is None else float(x["rec_true"])      # no recommendation scores 0
    return get


def _rec_late(days=(270.0, 300.0, 330.0, 365.0)):
    """The recommended alloy's true utility averaged over the last dates (one noisy late reading can flip the rule's
    pick at a single date); None unless the run has a record at every one of them."""
    gets = [_rec_at(d) for d in days]

    def get(r, k):
        xs = [g(r, k) for g in gets]
        return None if any(x is None for x in xs) else float(np.mean(xs))
    return get


def rec_table(runs):
    """Mean over seeds of the recommended alloy's and the best tested alloy's true utility, by arm and date."""
    out = {}
    for lab in LABS:
        for k in CAMPS:
            for pol in ARMS:
                rs = [r for r in runs if r["lab"] == lab and r["policy"] == pol and r.get("rec")]
                if not rs:
                    continue
                days = sorted({a["day"] for r in rs for a in (r["rec"]["rec"].get(k) or [])})
                row = {}
                for day in days:
                    xs = [next((a for a in (r["rec"]["rec"].get(k) or []) if abs(a["day"] - day) < 0.5), None) for r in rs]
                    rec = [float(a["rec_true"]) if a.get("rec_true") is not None else 0.0 for a in xs if a]
                    best = [float(a["best_true"]) for a in xs if a and a.get("best_true") is not None]
                    none = sum(1 for a in xs if a and a.get("rec_true") is None)
                    row[f"{day:g}"] = dict(rec=float(np.mean(rec)) if rec else None, best=float(np.mean(best)) if best else None,
                                           n=len(rec), no_rec=none, rec_per_seed=rec, best_per_seed=best)
                out[f"{lab}|{k}|{pol}"] = row
    return out


FAIR = {
    "gpbo7": dict(start="old gpbo's start until 3 designs are tested", chooses="composition and atomizer settings "
                  "(GA 64 x 50 on log qLogNEI + log P(made) - log cost; 3 picks a search, each in the next one's "
                  "pending)", filters="the density and crack bars as qLogNEI constraints; P(made) in the acquisition",
                  plan="a daily plan: one search a simulated day, sooner when its picks run out"),
    "gpbo": dict(start="its own start (round 6's)", chooses="composition and atomizer settings (its GA on analytic EI)",
                 filters="none in the search", plan="a new search whenever the work in flight changes"),
    "random_filtered": dict(start="none", chooses="uniform on the feasible region; up to 3 of 256 draws that pass",
                            filters="P(made), P(porosity under the bar), P(cracks under the bar) >= 0.5, from gpbo7's own "
                                    "models fitted to its own data", plan="every call"),
    "random_uniform": dict(start="none", chooses="uniform on the feasible region (element count, floor, caps, copper's "
                           "rules, every process setting), 0.001 wt% grid", filters="none", plan="every call"),
}
FAIR_SAME = ("Every arm: the same lab, engine and money; the same steps after the powder (old GP-BO's print settings, "
             "screens and tests); the same draws for the same object (a7.keyed); the same HPC stream (64x, own ids); "
             "the same feasible region and 0.001 wt% grid; thinking time charged by round 6f's laws to whatever "
             "computes (gpbo7's and old gpbo's searches and fits; the later steps' GP fits in every arm).")


def fairness(runs):
    out = {}
    for lab in LABS:
        for pol in ARMS:
            rs = [r for r in runs if r["lab"] == lab and r["policy"] == pol and r.get("status") == "done"]
            if not rs:
                continue
            th = [r.get("think") or {} for r in rs]
            ch = {k: [t["think"][k]["charged_h"] for t in th if t.get("think", {}).get(k, {}).get("charged_h") is not None]
                  for k in CAMPS}
            dl = {k: [t["think"][k]["delay_h"] for t in th if t.get("think", {}).get(k, {}).get("delay_h") is not None]
                  for k in CAMPS}
            dec = {k: [r["campaigns"][k]["decisions"] for r in rs if (r["campaigns"].get(k) or {}).get("decisions")]
                   for k in CAMPS}
            out[f"{lab}|{pol}"] = dict(
                n=len(rs), charged_h={k: float(np.mean(v)) if v else None for k, v in ch.items()},
                delay_h={k: float(np.mean(v)) if v else None for k, v in dl.items()},
                searches={k: float(np.mean([x["searches"] for x in v])) if v else None for k, v in dec.items()},
                cpu_run_h=float(np.mean([t["cpu_run_s"] for t in th if t.get("cpu_run_s")]) / 3600)
                if any(t.get("cpu_run_s") for t in th) else None)
    return out


def report8(runs, agg, pairs, recs, fair):
    L = ["## Every run", "", P7.report(agg, {}, runs).split("\n\nPaired differences")[0], ""]
    L += ["## Paired differences", "",
          "Same lab, campaign and seed. Best tested: the best true utility of a new alloy the arm tested in the year. "
          "Recommended, day 365: the true utility of the alloy the arm would recommend at the end (0 if none). "
          "Recommended, mean of days 270-365: the same at days 270, 300, 330 and 365, averaged.", "",
          "| Lab | Campaign | Comparison | Measure | Seeds | Mean difference (sd) | Wins / losses | Per seed |",
          "|---|---|---|---|---|---|---|---|"]
    for key, p in pairs.items():
        lab, k, what, cmp_ = key.split("|")
        a_, b_ = cmp_.split("-")
        L.append(f"| {LAB_LABEL[lab]} | {CAMP_LABEL[k]} | {LABEL[a_]} − {LABEL[b_]} | {what} | {p['n']} | {p['mean']:+.3f}"
                 + (f" ({p['sd']:.3f})" if p["sd"] is not None else "") + f" | {p['wins']} / {p['losses']} | "
                 + ", ".join(f"{x:+.3f}" for x in p["per_seed"]) + " |")
    L += ["", "## The recommended alloy, beside the best tested", "",
          "Mean true utility over seeds at each date: recommended / best tested. One rule for every arm: the largest "
          "posterior mean of the utility, constraints included, under the same models (`bo7.Fit`, MAP `SingleTaskGP` per "
          "quantity) fitted to the arm's own data at that date; new alloys only. 0 where the models could not rank yet.", ""]
    for lab in LABS:
        for k in CAMPS:
            keys = [f"{lab}|{k}|{p}" for p in ARMS if f"{lab}|{k}|{p}" in recs]
            if not keys:
                continue
            days = sorted({d for key in keys for d in recs[key]}, key=float)
            L += [f"**{LAB_LABEL[lab]}, {CAMP_LABEL[k]}**", "", "| Planner | Seeds | " + " | ".join(f"day {d}" for d in days) + " |",
                  "|---|---|" + "---|" * len(days)]
            for key in keys:
                pol = key.split("|")[2]
                row = recs[key]
                n = max((row[d]["n"] for d in row), default=0)
                cells = []
                for d in days:
                    x = row.get(d)
                    cells.append("–" if not x or x["rec"] is None else f"{x['rec']:.3f} / {x['best']:.3f}")
                L.append(f"| {LABEL[pol]} | {n} | " + " | ".join(cells) + " |")
            L.append("")
    L += ["## Fairness", "", FAIR_SAME, "",
          "| Planner | Start | Chooses | Filters | Plan | Lab | Thinking charged, min (al / cu) | Delay it caused, min (al / cu) "
          "| Searches (al / cu) | CPU-h a run |", "|---|---|---|---|---|---|---|---|---|---|"]
    f2 = lambda d_, k: "–" if d_.get(k) is None else f"{d_[k]:.1f}"            # noqa: E731
    fm = lambda d_, k: "–" if d_.get(k) is None else f"{60.0 * d_[k]:.1f}"     # noqa: E731  (hours to minutes)
    for pol in ARMS:
        for lab in LABS:
            x = fair.get(f"{lab}|{pol}")
            if not x:
                continue
            F = FAIR[pol]
            L.append(f"| {LABEL[pol]} | {F['start']} | {F['chooses']} | {F['filters']} | {F['plan']} | {LAB_LABEL[lab]} | "
                     f"{fm(x['charged_h'], 'flaime_al')} / {fm(x['charged_h'], 'onr_cu')} | "
                     f"{fm(x['delay_h'], 'flaime_al')} / {fm(x['delay_h'], 'onr_cu')} | "
                     f"{f2(x['searches'], 'flaime_al')} / {f2(x['searches'], 'onr_cu')} | "
                     + ("–" if x["cpu_run_h"] is None else f"{x['cpu_run_h']:.2f}") + " |")
    return "\n".join(L) + "\n"


def rec_figure(recs, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    panels = [(lab, k) for lab in LABS for k in CAMPS if any(f"{lab}|{k}|{p}" in recs for p in ARMS)]
    fig, axs = plt.subplots(2, len(panels), figsize=(3.3 * len(panels), 5.6), dpi=150, squeeze=False, sharey=True)
    top = max([0.1] + [x[m] for row in recs.values() for x in row.values() for m in ("rec", "best") if x[m] is not None])
    for j, (lab, k) in enumerate(panels):
        for i, (m, title) in enumerate((("rec", "recommended alloy"), ("best", "best alloy tested"))):
            ax = axs[i, j]
            for pol in ARMS:
                row = recs.get(f"{lab}|{k}|{pol}")
                if not row:
                    continue
                days = sorted(row, key=float)
                xs = [float(d) for d in days if row[d][m] is not None]
                ys = [row[d][m] for d in days if row[d][m] is not None]
                if not xs:
                    continue
                n = max(row[d]["n"] for d in days)
                ax.plot(xs, ys, color=COLOR[pol], lw=2, marker="o", ms=4, mec="white", mew=1,
                        label=f"{LABEL[pol]} ({n})", zorder=3)
            ax.set_title(f"{LAB_LABEL[lab]}, {CAMP_LABEL[k]}: {title}", fontsize=8, color="#191919", loc="left")
            ax.tick_params(labelsize=7, colors="#666666")
            for sp_ in ("top", "right"):
                ax.spines[sp_].set_visible(False)
            for sp_ in ("left", "bottom"):
                ax.spines[sp_].set_color("#e6e6e6")
            ax.grid(color="#e6e6e6", lw=0.6)
            ax.set_axisbelow(True)
            if i == 1:
                ax.set_xlabel("simulated day", fontsize=7.5, color="#666666")
            if j == 0:
                ax.set_ylabel("true utility, mean over seeds", fontsize=7.5, color="#666666")
    axs[0, 0].set_ylim(-0.02, top * 1.08)
    h, lab_ = axs[0, 0].get_legend_handles_labels()
    fig.legend(h, lab_, loc="upper left", bbox_to_anchor=(0.01, 0.955), fontsize=7.5, frameon=False, ncol=len(h),
               title="planner (seeds)", title_fontsize=7.5, alignment="left")
    fig.suptitle("True utility of the alloy each arm would recommend (top) and of its best tested (bottom). Simulated.",
                 fontsize=8.5, color="#191919", x=0.01, ha="left", y=0.995)
    fig.tight_layout(rect=(0, 0, 1, 0.88))
    fig.savefig(path)
    plt.close(fig)


def main(argv):
    d = Path(argv[0])
    outdir = Path(argv[argv.index("--out") + 1]) if "--out" in argv else d
    tdir = Path(argv[argv.index("--targets") + 1]) if "--targets" in argv else None
    outdir.mkdir(parents=True, exist_ok=True)
    queue = load_queue(d)
    from twin import bench2 as B2
    T_r6 = B2.targets()
    names = sorted({p.name.split(".")[0] for p in d.glob("*_s*.trace.json.xz")} |
                   {k for k in queue if not k.startswith("_")})
    runs = []
    for nm in names:
        lab, rest = nm.split("_", 1)
        pol, s = rest.rsplit("_s", 1)
        if pol not in ARMS:
            continue
        T_seed = None
        if tdir is not None and (tdir / f"seed{int(s)}.json").exists():
            o = json.loads((tdir / f"seed{int(s)}.json").read_text())
            T_seed = {t: {k: o["campaigns"][k][t] for k in o["campaigns"]} for t in ("T1", "T2", "oracle")}
        r = P7.run_stats(d, lab, pol, int(s), queue, T_seed, T_r6)
        if r["status"] == "stopped":                     # paired7 reads round 7's log layout: refill from round 8's
            r["partial"] = {}
            for k in CAMPS:
                f = d / f"logs_{lab}_{pol}_s{s}" / f"{k}_{pol}_s{s}" / "decisions.jsonl"
                if f.exists():
                    L = [json.loads(x) for x in open(f)]
                    if L:
                        r["partial"][k] = dict(day=L[-1]["day"], best_obs=L[-1].get("best_obs"), searches=len(L),
                                               n_tested=(L[-1].get("n_q") or {}).get("ys"),
                                               wall_s=float(sum(x.get("wall_s", 0.0) for x in L)))
        r["rec"] = rec_of(d, nm)
        r["think"] = think_of(d, nm)
        runs.append(r)
        print(nm, r["status"], flush=True)
    done = [r for r in runs if r["campaigns"]]
    agg, _ = P7.aggregate(done)
    pairs = {}
    for lab in LABS:
        for k in CAMPS:
            for a_, b_ in PAIRS:
                for what, get in (("best tested", _best), ("recommended, day 365", _rec_at(365.0)),
                                  ("recommended, mean of days 270-365", _rec_late())):
                    p = _pair(done, lab, k, a_, b_, get)
                    if p:
                        pairs[f"{lab}|{k}|{what}|{a_}-{b_}"] = p
    recs = rec_table(done)
    fair = fairness(done)
    (outdir / "paired8.json").write_text(json.dumps(dict(runs=runs, agg=agg, pairs=pairs, rec=recs, fairness=fair),
                                                    indent=1, default=float))
    md = report8(runs, agg, pairs, recs, fair)
    (outdir / "paired8.md").write_text(md)
    if done:
        P7.figure(done, outdir / "paired8.png")
        P7.figure(done, outdir / "paired8_cu.png", camp="onr_cu")
        rec_figure(recs, outdir / "rec8.png")
    print(md)


if __name__ == "__main__":
    main(sys.argv[1:])
