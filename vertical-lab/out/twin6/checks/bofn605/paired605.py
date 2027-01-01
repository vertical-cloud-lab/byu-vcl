"""Issue 605's paired check: ``bofn7``, ``gpbo7`` and uniform random search, both labs, one year, paired seeds, with
round 7's audit switches (``a7=edge,lots,targets``) and copper's open CALPHAD node with its own error
(``twin/opt/calphad7.py``). A check, not a result: two seeds per arm and lab.

    cd vertical-lab
    python out/twin6/checks/bofn605/paired605.py RUN_DIR --out DIR --targets out/twin6/targets7

``RUN_DIR`` holds the ``<lab>_<policy>_s<seed>.row.pkl.xz`` and ``.trace.json.xz`` files that ``run605.py`` (or round
7's ``trace_row.py``) writes, ``logs_<lab>/<campaign>_<policy>_s<seed>/decisions.jsonl``, and ``queue.json`` (exit
codes). Round 7's ``paired7.run_stats`` computes everything it computed (best true utility of a new alloy, alloys
tested, failed designs and powder lots per alloy tested, the share of settings within 5 % of a bound, repeats, each
seed's T1 and T2), with these additions:

* **recommended true utility**: the true utility of the alloy the planner would recommend at the end, its tested
  alloy with the best measured utility (the planner's own readings; the true utility is the twin's, from the same
  test);
* **reprints**: prints on a lot already in stock (``bofn7`` only), and the true utility they reached;
* the paired differences bofn7 - gpbo7, bofn7 - random and gpbo7 - random;
* a figure of the best true utility against the simulated day per run, random search included;
* **at a common day**: a run that ``run605.py`` stopped at its wall-clock deadline (``<name>.stopped.json``) ended on
  day D, not 365, so each seed's three arms are also compared at that seed's D (the earliest stop of its runs in that
  lab), with one function for every arm (``at_day``): what was demonstrated, tested, made and picked by day D. Up to
  D a stopped run is the same run as an unstopped one (the stop only moves the end), so cutting a finished run's
  trace at D gives what it would have reported had it stopped there, except for which designs count as failed
  rather than in flight (a design with nothing after D counts as failed at D).

Writes ``DIR/paired605.json``, ``DIR/paired605.md``, ``DIR/paired605_al.png`` and ``DIR/paired605_cu.png`` (the
measures at the common day, every arm, random search included) and ``DIR/curves605.png`` (the best true utility against
the day, every run). Everything is simulated.
"""
from __future__ import annotations

import json
import lzma
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
R7 = HERE.parent / "acqopt591" / "round7"
sys.path.insert(0, str(R7))
sys.path.insert(0, str(HERE.parents[3]))

import paired7 as P7  # noqa: E402

ARMS = ("bofn7", "gpbo7", "random_uniform")
P7.ARMS = ARMS
P7.LABEL.update({"bofn7": "bofn7", "random_uniform": "random"})
# the reference palette's first three categorical slots, in order (validated together: every pair passes the CVD and
# normal-vision checks); gpbo7 keeps round 7's orange, random search moves off round 7's yellow, which is too close to
# that orange for readers with full color vision (normal-vision separation 12.4 against a floor of 15)
P7.COLOR.update({"bofn7": "#257de0", "gpbo7": "#f47230", "random_uniform": "#00b894"})
PAIRS = (("bofn7", "gpbo7"), ("bofn7", "random_uniform"), ("gpbo7", "random_uniform"))
COMMON = {}                     # (lab|seed) -> the common day (``common_days``), set by ``main``


def recommended(trace_campaign: dict) -> dict:
    """The tested alloy with the best measured utility, and the true utility of its best-measured test."""
    best = None
    for x in trace_campaign["designs"]:
        obs, true = x.get("obs") or [], x.get("true") or []
        if not obs or not true:
            continue
        i = int(np.argmax(obs))
        t = true[i]["u"] if len(true) == len(obs) else float(np.mean([y["u"] for y in true if y.get("u") is not None]))
        if best is None or obs[i] > best["obs"]:
            best = dict(id=x["id"], obs=float(obs[i]), true=float(t) if t is not None else None)
    return best or dict(id=None, obs=None, true=0.0)


def reprints(trace_campaign: dict) -> dict:
    """Builds on a lot that had been printed before (aluminum): how many, how many were tested, and their true
    utilities' best."""
    n = n_t = 0
    best = 0.0
    for x in trace_campaign["designs"]:
        by_lot = {}
        for b in x.get("builds") or []:
            by_lot.setdefault(b.get("lot"), []).append(b)
        for bs in by_lot.values():
            bs = sorted(bs, key=lambda b: b["id"])
            n += max(len(bs) - 1, 0)
            n_t += sum(1 for b in bs[1:] if b.get("tested"))
    for x in trace_campaign["designs"]:
        if len(x.get("tests") or []) > 1:
            best = max(best, max((y["u"] or 0.0) for y in x.get("true") or [dict(u=0.0)]))
    return dict(n=n, n_tested=n_t, best_true_multi_test=best)


def _comp(x, space):
    return tuple(round(float(x["design"].get(e, 0.0)), 3) for e in space.elements)


def at_day(row: dict, tr: dict, k: str, D: float) -> dict:
    """A run's measures at simulated day ``D``, from its row (the demonstrations, with their times) and its trace (each
    design's lots, builds and tests, with their days). The same function for every arm."""
    from twin import spaces as SP
    space = SP.SPACES[k]
    c, tc = row["campaigns"][k], tr["campaigns"][k]
    by_id = {x["id"]: x for x in tc["designs"]}
    eps = 1e-9
    dem = [x for x in c["demonstrated"] if not x.get("ref") and x["t_h"] / 24.0 <= D + eps]
    refs = {x["design"] for x in c["demonstrated"] if x.get("ref")}
    best_true = max((float(x["u"]) for x in dem), default=0.0)
    tested = {_comp(by_id[x["design"]], space) for x in dem if x["design"] in by_id}
    rec = None
    for x in tc["designs"]:
        if x["id"] in refs:
            continue
        obs, true = x.get("obs") or [], x.get("true") or []
        if not obs or len(obs) != len(true):
            continue
        ii = [i for i, t in enumerate(true) if t.get("t_d") is not None and float(t["t_d"]) <= D + eps]
        if not ii:
            continue
        mo = float(np.mean([obs[i] for i in ii]))
        mt = float(np.mean([true[i]["u"] or 0.0 for i in ii]))
        if rec is None or mo > rec[0] + 1e-12:
            rec = (mo, mt, x["id"])
    started, failed, live, lots, own = [], [], [], 0, []
    for x in tc["designs"]:
        ls = [L for L in x.get("lots") or [] if L.get("t_d") is not None and float(L["t_d"]) <= D + eps]
        if not ls:
            continue
        started.append(x)
        lots += len(ls)
        own += [(x, L) for L in ls if L.get("into") is None]
        res = any(t.get("t_d") is not None and float(t["t_d"]) <= D + eps for t in x.get("true") or [])
        if res:
            continue
        later = any(float(e["t_d"]) > D + eps for e in (x.get("lots") or []) + (x.get("builds") or []) +
                    (x.get("true") or []) if e.get("t_d") is not None)
        if later or x.get("pending") or x.get("todo"):
            live.append(x)
        else:
            failed.append(x)
    comps = {}
    for x, _ in own:
        comps[_comp(x, space)] = comps.get(_comp(x, space), 0) + 1
    n_t = len(tested)
    bs = [b for b in (P7._bound_share(x["design"], space) for x in started) if b is not None]
    return dict(day=float(D), best_true=best_true, recommended_true=rec[1] if rec else 0.0,
                recommended_obs=rec[0] if rec else None, n_tested=n_t, n_started=len(started), n_failed=len(failed),
                n_inflight=len(live), n_lots=lots, failed_per_tested=len(failed) / n_t if n_t else None,
                lots_per_tested=lots / n_t if n_t else None, bound_share=float(np.mean(bs)) if bs else None,
                repeat_lot_share=(len(own) - len(comps)) / len(own) if own else None)


def common_days(d: Path, names) -> dict:
    """Each (lab, seed)'s common day: the earliest day any of its runs ended on (365 when none was stopped)."""
    out = {}
    for nm in names:
        lab, rest = nm.split("_", 1)
        pol, s = rest.rsplit("_s", 1)
        f = d / f"{nm}.stopped.json"
        day = float(json.loads(f.read_text())["day"]) if f.exists() else 365.0
        key = f"{lab}|{int(s)}"
        out[key] = min(out.get(key, 365.0), day)
    return out


def run_stats(d, lab, pol, seed, queue, T_seed, T_r6):
    out = P7.run_stats(d, lab, pol, seed, queue, T_seed, T_r6)
    trp = d / f"{lab}_{pol}_s{seed}.trace.json.xz"
    if out.get("status") == "done" and trp.exists():
        tr = json.load(lzma.open(trp, "rt"))
        for k, c in out["campaigns"].items():
            rec = recommended(tr["campaigns"][k])
            c["recommended_true"], c["recommended_obs"] = rec["true"], rec["obs"]
            if k == "flaime_al":
                c["reprints"] = reprints(tr["campaigns"][k])
        rowp = d / f"{lab}_{pol}_s{seed}.row.pkl.xz"
        import pickle
        row = pickle.load(lzma.open(rowp))
        out["curves"] = {k: row["campaigns"][k].get("curve_new") or [] for k in P7.CAMPS}
        out["days_run"] = float(row.get("days_run") or 365.0)
        out["stopped"] = row.get("stopped")
        D = COMMON.get(f"{lab}|{seed}", 365.0)
        out["at_common_day"] = {k: at_day(row, tr, k, D) for k in P7.CAMPS}
    pp = d / f"{lab}_{pol}_s{seed}.patches.json"
    out["patches"] = json.loads(pp.read_text()) if pp.exists() else None
    return out


def aggregate(runs):
    agg, _ = P7.aggregate(runs)
    for key, a in agg.items():
        lab, k, pol = key.split("|")
        cs = [r["campaigns"].get(k) for r in runs if r["lab"] == lab and r["policy"] == pol and r["campaigns"].get(k)]
        v = [x["recommended_true"] for x in cs if x.get("recommended_true") is not None]
        a["recommended_true"] = dict(mean=float(np.mean(v)) if v else None,
                                     sd=float(np.std(v, ddof=1)) if len(v) > 1 else None, per_seed=v)
        rp = [x["reprints"] for x in cs if x.get("reprints")]
        if rp:
            a["reprints"] = dict(n=[x["n"] for x in rp], n_tested=[x["n_tested"] for x in rp])
    pairs = {}
    for lab in P7.LABS:
        for k in P7.CAMPS:
            for a_, b_ in PAIRS:
                for m in ("best_true", "recommended_true"):
                    dd = []
                    for s in sorted({r["seed"] for r in runs}):
                        ra = next((r for r in runs if (r["lab"], r["policy"], r["seed"]) == (lab, a_, s)), None)
                        rb = next((r for r in runs if (r["lab"], r["policy"], r["seed"]) == (lab, b_, s)), None)
                        if ra and rb and ra["campaigns"].get(k) and rb["campaigns"].get(k) and \
                                ra["campaigns"][k].get(m) is not None and rb["campaigns"][k].get(m) is not None:
                            dd.append(ra["campaigns"][k][m] - rb["campaigns"][k][m])
                    if dd:
                        pairs[f"{lab}|{k}|{a_}-{b_}|{m}"] = dict(n=len(dd), mean=float(np.mean(dd)),
                                                                 wins=sum(x > 1e-9 for x in dd),
                                                                 losses=sum(x < -1e-9 for x in dd), per_seed=dd)
    common = {}
    for lab in P7.LABS:
        for k in P7.CAMPS:
            for pol in ARMS:
                rs = [r for r in runs if r["lab"] == lab and r["policy"] == pol and r.get("at_common_day")]
                if not rs:
                    continue
                e = dict(days=[r["at_common_day"][k]["day"] for r in rs], seeds=[r["seed"] for r in rs])
                for m in ("best_true", "recommended_true", "n_tested", "failed_per_tested", "lots_per_tested",
                          "bound_share", "repeat_lot_share", "n_lots", "n_failed", "n_inflight"):
                    v = [r["at_common_day"][k][m] for r in rs if r["at_common_day"][k][m] is not None]
                    e[m] = dict(mean=float(np.mean(v)) if v else None,
                                sd=float(np.std(v, ddof=1)) if len(v) > 1 else None, per_seed=v)
                common[f"{lab}|{k}|{pol}"] = e
            for a_, b_ in PAIRS:
                for m in ("best_true", "recommended_true"):
                    dd = []
                    for s_ in sorted({r["seed"] for r in runs}):
                        ra = next((r for r in runs if (r["lab"], r["policy"], r["seed"]) == (lab, a_, s_)), None)
                        rb = next((r for r in runs if (r["lab"], r["policy"], r["seed"]) == (lab, b_, s_)), None)
                        if ra and rb and ra.get("at_common_day") and rb.get("at_common_day"):
                            dd.append(ra["at_common_day"][k][m] - rb["at_common_day"][k][m])
                    if dd:
                        pairs[f"{lab}|{k}|{a_}-{b_}|{m}@common"] = dict(n=len(dd), mean=float(np.mean(dd)),
                                                                        wins=sum(x > 1e-9 for x in dd),
                                                                        losses=sum(x < -1e-9 for x in dd), per_seed=dd)
    agg["_common"] = common
    return agg, pairs


def report(agg, pairs, runs):
    fmt = lambda a, key, nd=3: "–" if not a or not a.get(key) or a[key]["mean"] is None else (     # noqa: E731
        f"{a[key]['mean']:.{nd}f}" + (f" ± {a[key]['sd']:.{nd}f}" if a[key]["sd"] is not None else ""))
    C = agg.get("_common", {})
    L = ["At each seed's common day (the earliest day any of that lab and seed's runs ended on; a run that reached "
         "its wall-clock deadline ended early). Mean ± SD over seeds.", "",
         "| Lab | Campaign | Planner | Common days | Best true utility | Recommended true utility | Alloys tested "
         "| Failed designs per alloy tested | Powder lots per alloy tested | Settings at a bound | Repeat lots |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for lab in P7.LABS:
        for k in P7.CAMPS:
            for pol in ARMS:
                e = C.get(f"{lab}|{k}|{pol}")
                if not e:
                    continue
                L.append(f"| {P7.LAB_LABEL[lab]} | {k} | {P7.LABEL[pol]} | {', '.join(f'{x:.0f}' for x in e['days'])} | "
                         f"{fmt(e, 'best_true')} | {fmt(e, 'recommended_true')} | {fmt(e, 'n_tested', 1)} | "
                         f"{fmt(e, 'failed_per_tested', 2)} | {fmt(e, 'lots_per_tested', 2)} | {fmt(e, 'bound_share', 2)} | "
                         f"{fmt(e, 'repeat_lot_share', 2)} |")
    L += ["", "Where each run ended (its row's own measures, below, are at that day):", ""]
    for r in runs:
        if r.get("days_run") is not None:
            L.append(f"- {r['name']}: day {r['days_run']:.0f}" + (" (stopped at its wall-clock deadline)"
                                                                     if r.get("stopped") else ""))
    L += ["", "At each run's own end:", ""]
    L += ["| Lab | Campaign | Planner | Seeds (crashed) | Best true utility | Recommended true utility | Alloys tested "
         "| Failed designs per alloy tested | Powder lots per alloy tested | Settings at a bound | Any setting at a bound "
         "| Repeat lots | Reprints (tested) | T1 / T2 hits | CPU-h a run |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for lab in P7.LABS:
        for k in P7.CAMPS:
            for pol in ARMS:
                a = agg.get(f"{lab}|{k}|{pol}")
                if not a or not a.get("best_true"):
                    continue
                rp = a.get("reprints")
                rps = "–" if not rp else ", ".join(f"{n} ({t})" for n, t in zip(rp["n"], rp["n_tested"]))
                L.append(f"| {P7.LAB_LABEL[lab]} | {k} | {P7.LABEL[pol]} | {a['n_seeds']} ({a['n_crashed']}) | "
                         f"{fmt(a, 'best_true')} | {fmt(a, 'recommended_true')} | {fmt(a, 'n_tested', 1)} | "
                         f"{fmt(a, 'failed_per_tested', 2)} | {fmt(a, 'lots_per_tested', 2)} | {fmt(a, 'bound_share', 2)} | "
                         f"{fmt(a, 'any_bound_share', 2)} | {fmt(a, 'repeat_lot_share', 2)} | {rps} | "
                         f"{a['T1_seed_hits']} / {a['T2_seed_hits']} | "
                         + (f"{a['cpu_h']['mean']:.2f}" if a["cpu_h"]["mean"] else "–") + " |")
    L += ["", "Paired differences (same lab, campaign and seed):", "",
          "| Lab | Campaign | Comparison | Measure | Seeds | Mean difference | Wins / losses | Per seed |",
          "|---|---|---|---|---|---|---|---|"]
    for key, p in pairs.items():
        lab, k, cmp_, m = key.split("|")
        m = m.replace("@common", ", common day")
        a_, b_ = cmp_.split("-")
        L.append(f"| {P7.LAB_LABEL[lab]} | {k} | {P7.LABEL[a_]} − {P7.LABEL[b_]} | {m.replace('_', ' ')} | {p['n']} | "
                 f"{p['mean']:+.3f} | {p['wins']} / {p['losses']} | " + ", ".join(f"{x:+.3f}" for x in p["per_seed"]) + " |")
    L += ["", "Per run:", "", "| Run | Status | Campaign | Best true | Recommended true | Alloys tested | Lots | Failed "
          "| In flight | T1 day | T2 day | CPU-h |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in runs:
        for k, c in (r.get("campaigns") or {}).items():
            f = lambda x, nd=3: "–" if x is None else (f"{x:.{nd}f}" if isinstance(x, float) else str(x))  # noqa: E731
            L.append(f"| {r['name']} | {r['status']} | {k} | {f(c.get('best_true'))} | {f(c.get('recommended_true'))} | "
                     f"{f(c.get('n_tested'))} | {f(c.get('n_lots'))} | {f(c.get('n_failed'))} | {f(c.get('n_inflight'))} | "
                     f"{f(c.get('T1_day_seed'), 0)} | {f(c.get('T2_day_seed'), 0)} | "
                     + (f"{r['cpu_s'] / 3600:.2f}" if r.get("cpu_s") else "–") + " |")
    # round 7's report after these tables, less its own paired table (above, at the common day too): its per-run
    # partial-year table, the oracle check (no run above its seed's oracle) and aluminum's failed designs by step
    t7 = P7.report({a: b for a, b in agg.items() if not a.startswith("_")}, {}, runs)
    head, _, tail = t7.partition("Paired differences in best true utility")
    tl = tail.split("\n")
    i = 1
    while i < len(tl) and (not tl[i].strip() or tl[i].startswith("|")):
        i += 1
    return "\n".join(L) + "\n\n" + head + "\n".join(tl[i:])


def figure_common(runs, path, camp="flaime_al"):
    """``paired7.figure`` at each seed's common day, with the recommended alloy's true utility added."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    metrics = [("best_true", "best true utility of an alloy tested"),
               ("recommended_true", "recommended alloy's true utility"),
               ("failed_per_tested", "failed designs per alloy tested"), ("lots_per_tested", "powder lots per alloy tested")]
    arms = [a for a in ARMS if any(r["policy"] == a for r in runs)]
    labs = [lab for lab in P7.LABS if any(r["lab"] == lab for r in runs)]
    fig, axs = plt.subplots(len(metrics), len(labs), figsize=(3.8 * len(labs), 2.5 * len(metrics)), dpi=150,
                            squeeze=False)
    for j, lab in enumerate(labs):
        days = sorted({round(r["at_common_day"][camp]["day"]) for r in runs if r["lab"] == lab and r.get("at_common_day")})
        for i, (m, title) in enumerate(metrics):
            ax = axs[i, j]
            for s_ in sorted({r["seed"] for r in runs if r["lab"] == lab}):    # a thin line joins a seed's arms
                ys = []
                for a in arms:
                    r = next((r for r in runs if (r["lab"], r["policy"], r["seed"]) == (lab, a, s_)), None)
                    v = (r.get("at_common_day") or {}).get(camp, {}).get(m) if r else None
                    ys.append(np.nan if v is None else v)
                ax.plot(range(len(arms)), ys, color="#d0d0d0", lw=1, zorder=1)
            for x, a in enumerate(arms):
                vs = [r["at_common_day"][camp][m] for r in runs if r["lab"] == lab and r["policy"] == a
                      and r.get("at_common_day") and r["at_common_day"][camp].get(m) is not None]
                if vs:
                    ax.scatter([x] * len(vs), vs, s=36, color=P7.COLOR[a], edgecolor="white", linewidth=1.5, zorder=3)
                    ax.plot([x - 0.22, x + 0.22], [np.mean(vs)] * 2, color="#191919", lw=2, zorder=4)
                nc = sum(1 for r in runs if r["lab"] == lab and r["policy"] == a and r.get("status") == "crashed")
                if nc:                                        # a crashed run has no record to show: say so
                    ax.text(x, 0.97, f"{nc} crashed", transform=ax.get_xaxis_transform(), ha="center", va="top",
                            fontsize=6.5, color="#666666")
            ax.set_xticks(range(len(arms)))
            ax.set_xlim(-0.5, len(arms) - 0.5)
            ax.set_xticklabels([P7.LABEL[a] for a in arms], fontsize=7.5, color="#191919")
            ax.tick_params(axis="y", labelsize=7, colors="#666666")
            ax.set_title(f"{P7.LAB_LABEL[lab]}, common day {', '.join(map(str, days))}\n{title}", fontsize=7.5,
                         color="#191919", loc="left")
            if m in ("best_true", "recommended_true"):            # utilities on one honest scale, from 0
                ax.set_ylim(-0.03, max(1.0, ax.get_ylim()[1]))        # a little below 0, so zeros show
            else:
                ax.set_ylim(bottom=-0.03 * max(1.0, ax.get_ylim()[1]))
            for sp_ in ("top", "right"):
                ax.spines[sp_].set_visible(False)
            for sp_ in ("left", "bottom"):
                ax.spines[sp_].set_color("#e6e6e6")
            ax.grid(axis="y", color="#e6e6e6", lw=0.6)
            ax.set_axisbelow(True)
    fig.suptitle(f"Paired check, {'aluminum' if camp == 'flaime_al' else 'copper'}, at each seed's common day.\n"
                 "Dots are seeds (grey lines join a seed's arms), bars are means. Simulated.", fontsize=8.5,
                 color="#191919", x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def curves(runs, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(2, 2, figsize=(8.0, 5.6), dpi=150, squeeze=False)
    for i, k in enumerate(P7.CAMPS):
        for j, lab in enumerate(P7.LABS):
            ax = axs[i, j]
            for r in runs:
                if r["lab"] != lab or not r.get("curves") or r["policy"] not in ARMS:
                    continue
                c = r["curves"].get(k) or []
                if not c:
                    continue
                end = float(r.get("days_run") or 365.0)
                days = [0.0] + [float(x[0]) for x in c] + [end]
                best = [0.0] + [float(x[2]) for x in c] + [float(c[-1][2])]
                ax.step(days, best, where="post", color=P7.COLOR[r["policy"]], lw=1.6,
                        ls="-" if r["seed"] == 0 else "--", label=f"{P7.LABEL[r['policy']]} s{r['seed']}")
                if end < 365.0 - 1e-6:                  # stopped at its deadline: a mark where it ended
                    ax.plot([end], [best[-1]], marker="|", ms=9, mew=1.6, color=P7.COLOR[r["policy"]])
            ax.set_title(f"{P7.LAB_LABEL[lab]}, {'aluminum' if k == 'flaime_al' else 'copper'}", fontsize=8.5,
                         color="#191919", loc="left")
            ax.set_xlim(0, 365)
            ax.set_ylim(-0.03, max(1.0, ax.get_ylim()[1]))            # a little below 0, so zero lines show
            ax.set_xlabel("simulated day", fontsize=7.5, color="#666666")
            ax.set_ylabel("best true utility of a new alloy", fontsize=7.5, color="#666666")
            ax.tick_params(labelsize=7, colors="#666666")
            for sp_ in ("top", "right"):
                ax.spines[sp_].set_visible(False)
            for sp_ in ("left", "bottom"):
                ax.spines[sp_].set_color("#e6e6e6")
            ax.grid(color="#e6e6e6", lw=0.6)
            ax.set_axisbelow(True)
            if i == 0 and j == 0:
                ax.legend(fontsize=6.5, frameon=False, ncol=2, loc="upper left")
    crashed = [f"{P7.LABEL[r['policy']]} s{r['seed']} ({P7.LAB_LABEL[r['lab']]})" for r in runs if r.get("status") == "crashed"]
    fig.suptitle("Best true utility of a new alloy against the simulated day. Solid: seed 0, dashed: seed 1;\n"
                 "a bar marks a run that stopped at its deadline" + (f"; crashed, so not shown: {', '.join(crashed)}"
                                                                     if crashed else "") + ". Simulated.",
                 fontsize=8.5, color="#191919", x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def main(argv):
    d = Path(argv[0])
    outdir = Path(argv[argv.index("--out") + 1]) if "--out" in argv else d
    tdir = Path(argv[argv.index("--targets") + 1]) if "--targets" in argv else None
    outdir.mkdir(parents=True, exist_ok=True)
    queue = json.loads((d / "queue.json").read_text()) if (d / "queue.json").exists() else {}
    from twin import bench2 as B2
    T_r6 = B2.targets()
    import re
    names = sorted({p.name.split(".")[0] for p in d.glob("*_s*.trace.json.xz")} | {k for k in queue if not k.startswith("_")})
    # runs only: <lab>_<planner>_s<seed> (the queue also lists other logs, e.g. the frozen-point loop's, and a backup)
    names = [nm for nm in names if re.fullmatch(r"(vertical|conventional)_.+_s\d+", nm)]
    COMMON.update(common_days(d, [nm for nm in names if nm.split("_", 1)[1].rsplit("_s", 1)[0] in ARMS]))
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
        runs.append(run_stats(d, lab, pol, int(s), queue, T_seed, T_r6))
        print(nm, runs[-1]["status"], flush=True)
    done = [r for r in runs if r["campaigns"]]
    agg, pairs = aggregate(done)
    (outdir / "paired605.json").write_text(json.dumps(dict(runs=runs, agg=agg, pairs=pairs), indent=1, default=float))
    (outdir / "paired605.md").write_text(report(agg, pairs, runs))
    figure_common(done, outdir / "paired605_al.png")
    figure_common(done, outdir / "paired605_cu.png", camp="onr_cu")
    curves(done, outdir / "curves605.png")
    print(report(agg, pairs, runs))


if __name__ == "__main__":
    main(sys.argv[1:])
