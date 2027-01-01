"""PR 606 pilot, part 2: the replay's results. Which way of handling noise recommends better, chosen on seeds 0-3 and
checked on seeds 4-7.

    cd vertical-lab
    python out/twin6/checks/pilot606/results/noise/noise606.py     # -> noise606.json, noise606_tables.md, fig_*.png

**The selection rule, fixed before any replay result was read** (the same commit as this file):

* Candidates: the 16 configurations of ``replay606.py`` (model set V0, V2, V3 or V2+V3, by rule plain, V1, V4 or
  V1+V4), every arm, both labs.
* Chosen on seeds 0-3 by the mean over their runs of R at day 365. A run with no recommendation counts 0. Within 0.005
  of the best, the larger mean R over the nine monthly dates wins, then the simpler configuration (fewer changes).
* Checked on seeds 4-7: the chosen configuration against the recorded rule (V0 plain, as replayed), paired run by run,
  each arm on its own and all arms together, with 90 % t-intervals. Every table is also given for all seeds.

**Measures** (the truth read only here, to score): R, the true utility of the recommended alloy (the mean over its
tested parts by that date, as ``confirm606.recommend`` scores it); the share of recommendations whose true utility is
0; and calibration, the stated probability that the alloy passes every rule (``p_feas``) against the share of its
tested parts that truly pass. A replay changes only the recommendation, not what the planner built: see the report.
Everything is simulated."""
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
REPLAY = HERE / "replay"
REC_DAYS = (120, 150, 180, 210, 240, 270, 300, 330, 365)
MODELS = ("V0", "V2", "V3", "V23")
RULES = ("plain", "obs", "two", "obs+two")
CONFIGS = [f"{m}|{r}" for m in MODELS for r in RULES]
BASE = "V0|plain"
NAMES = {"V0|plain": "recorded rule (V0)", "V0|obs": "V1 observation noise", "V2|plain": "V2 nine cubes (cracks)",
         "V3|plain": "V3 noise by design (cracks)", "V0|two": "V4 two passing builds",
         "V23|obs+two": "all four together"}
# Added after the partial replay was read (2026-12-29), so exploratory and outside the selection: the two-build rule
# that falls back to the same models' rule without it when no alloy has two passing builds (V4 alone recommends
# nothing until then, and a date with no recommendation scores 0)
FALLBACK = {"V0|two>plain": ("V0|two", "V0|plain", "V4, else the plain rule (exploratory)"),
            "V0|obs+two>obs": ("V0|obs+two", "V0|obs", "V1 + V4, else V1 (exploratory)"),
            "V23|obs+two>obs": ("V23|obs+two", "V23|obs", "all four, else V1 + V2 + V3 (exploratory)")}
LABS = ("vertical", "conventional")
LAB_NAME = {"vertical": "automated", "conventional": "conventional"}
ARMS = ("gpbo7", "gpbo7_cal", "gpbo7_score", "gpbo7_ei", "bofn7", "saasbo7", "random_filtered", "random_uniform")
COL = dict(zip(ARMS, ("#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647")))
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
SEL, CHK = (0, 1, 2, 3), (4, 5, 6, 7)
# marked 2026-12-31: the pilot's two random searches drew from a region without aluminum's mineral-burden cap (stage 0's
# fault 2); not rerun, so every table and figure here marks them uncapped (results/analyze606.py has the same note)
UNCAPPED = ("random_filtered", "random_uniform")
UNC_NOTE = ("† uncapped: the pilot's random searches drew from a region without aluminum's mineral-burden cap, which "
            "every other arm's region has (fault 2, found by stage 0 and fixed on 2026-12-31; stage 0's and stage 2's "
            "random searches have the cap). Not rerun, so not like for like with the other arms.")


def disp(a):
    return f"{a} (uncapped)" if a in UNCAPPED else a


def name(c):
    """A configuration's name: the variants it applies, V1-V4 in order, or the recorded rule."""
    if c in FALLBACK:
        return FALLBACK[c][2]
    m, r = c.split("|")
    parts = {"plain": [], "obs": ["V1"], "two": ["V4"], "obs+two": ["V1", "V4"]}[r]
    parts += {"V0": [], "V2": ["V2"], "V3": ["V3"], "V23": ["V2", "V3"]}[m]
    return "recorded rule (V0)" if not parts else " + ".join(sorted(parts))


def n_changes(c):
    m, r = c.split("|")
    return {"V0": 0, "V2": 1, "V3": 1, "V23": 2}[m] + {"plain": 0, "obs": 1, "two": 1, "obs+two": 2}[r]


def load():
    runs = {}
    for f in sorted(REPLAY.glob("*.jsonl")):
        name = f.stem
        lab, rest = name.split("_", 1)
        pol, s = rest.rsplit("_s", 1)
        recs = [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
        by = {int(round(o["day"])): o for o in recs}
        if set(by) != set(REC_DAYS):
            continue                                        # not finished
        runs[name] = dict(lab=lab, pol=pol, seed=int(s), dates=by)
    return runs


def rec_of(o, c):
    recs = o.get("recs") or {}
    if c in FALLBACK:
        a, b, _ = FALLBACK[c]
        return recs.get(a) or recs.get(b)
    return recs.get(c)


def run_measures(r, c):
    """One run under configuration ``c``: R at day 365, mean R over the dates (a date with no recommendation scores
    0), R = 0 at 365 and over the dates, failures among the recommendations made (true utility 0), stated and actual
    pass of each recommendation made."""
    Rd, cal, made = {}, [], []
    for d in REC_DAYS:
        x = rec_of(r["dates"][d], c)
        Rd[d] = float(x["true"]) if (x and x.get("true") is not None) else 0.0
        if x and x.get("true") is not None:
            made.append(float(x["true"]) == 0.0)
        if x and x.get("true_pass") is not None:
            cal.append((d, float(x["p_feas"]), float(x["true_pass"])))
    x365 = rec_of(r["dates"][365], c)
    return dict(R=Rd[365], Rm=float(np.mean([Rd[d] for d in REC_DAYS])), zero=Rd[365] == 0.0,
                zero_m=float(np.mean([Rd[d] == 0.0 for d in REC_DAYS])), none=x365 is None, cal=cal,
                fail=None if x365 is None else float(x365["true"]) == 0.0, n_made=len(made), n_fail=int(sum(made)),
                p365=None if x365 is None else float(x365["p_feas"]),
                pass365=None if (x365 is None or x365.get("true_pass") is None) else float(x365["true_pass"]))


def ci90(x):
    x = np.asarray(x, float)
    n = len(x)
    if n == 0:
        return dict(mean=float("nan"), lo=float("nan"), hi=float("nan"), n=0)
    m = float(x.mean())
    if n < 2:
        return dict(mean=m, lo=float("nan"), hi=float("nan"), n=n)
    h = stats.t.ppf(0.95, n - 1) * x.std(ddof=1) / math.sqrt(n)
    return dict(mean=m, lo=m - h, hi=m + h, n=n)


def select(runs, seeds=SEL):
    """The selection rule above, on seeds 0-3 (or, for the exploratory swap, on ``seeds``)."""
    S = [r for r in runs.values() if r["seed"] in seeds]
    sc = {}
    for c in CONFIGS:
        M = [run_measures(r, c) for r in S]
        sc[c] = dict(R=float(np.mean([m["R"] for m in M])), Rm=float(np.mean([m["Rm"] for m in M])), n=len(M))
    top = max(sc[c]["R"] for c in CONFIGS)
    near = [c for c in CONFIGS if sc[c]["R"] >= top - 0.005]
    chosen = max(near, key=lambda c: (sc[c]["Rm"], -n_changes(c)))
    return chosen, sc


def paired(runs, c, seeds, arms=ARMS, labs=LABS, meas="R"):
    d = []
    for r in runs.values():
        if r["seed"] in seeds and r["pol"] in arms and r["lab"] in labs:
            d.append(run_measures(r, c)[meas] - run_measures(r, BASE)[meas])
    return ci90(d)


def calib(runs, c, seeds, final_only=False):
    pts = []
    for r in runs.values():
        if r["seed"] in seeds:
            for d, p, a in run_measures(r, c)["cal"]:
                if not final_only or d == 365:
                    pts.append((p, a))
    if not pts:
        return None
    P = np.array(pts)
    bins = [(0.0, 0.9), (0.9, 0.99), (0.99, 1.0001)]
    out = dict(n=len(P), stated=float(P[:, 0].mean()), actual=float(P[:, 1].mean()),
               brier=float(np.mean((P[:, 0] - P[:, 1]) ** 2)), bins=[])
    for lo, hi in bins:
        k = (P[:, 0] >= lo) & (P[:, 0] < hi)
        if k.sum():
            out["bins"].append(dict(lo=lo, hi=min(hi, 1.0), n=int(k.sum()), stated=float(P[k, 0].mean()),
                                    actual=float(P[k, 1].mean())))
    return out


def per_arm(runs, c, seeds):
    out = {}
    for lab in LABS + ("both",):
        for a in ARMS:
            rr = [r for r in runs.values() if r["pol"] == a and r["seed"] in seeds and (lab == "both" or r["lab"] == lab)]
            if not rr:
                continue
            M = [run_measures(r, c) for r in rr]
            M0 = [run_measures(r, BASE) for r in rr]
            out[f"{lab}|{a}"] = dict(
                n=len(rr), R=float(np.mean([m["R"] for m in M])), Rm=float(np.mean([m["Rm"] for m in M])),
                zero=float(np.mean([m["zero"] for m in M])), zero_m=float(np.mean([m["zero_m"] for m in M])),
                none=int(sum(m["none"] for m in M)),
                fail=float(np.mean([m["fail"] for m in M if m["fail"] is not None])) if any(
                    m["fail"] is not None for m in M) else None,
                fail_m=(sum(m["n_fail"] for m in M) / sum(m["n_made"] for m in M)) if sum(
                    m["n_made"] for m in M) else None,
                dR=ci90([m["R"] - m0["R"] for m, m0 in zip(M, M0)]),
                dRm=ci90([m["Rm"] - m0["Rm"] for m, m0 in zip(M, M0)]),
                stated=float(np.mean([p for m in M for _, p, _ in m["cal"]])) if any(m["cal"] for m in M) else None,
                actual=float(np.mean([x for m in M for _, _, x in m["cal"]])) if any(m["cal"] for m in M) else None)
    return out


def _style(ax):
    ax.spines[["top", "right"]].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(INK2)
    ax.tick_params(colors=INK2, labelsize=8)
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)


def fig_configs(runs, sc, chosen, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    chk = {}
    for c in CONFIGS:
        M = [run_measures(r, c) for r in runs.values() if r["seed"] in CHK]
        chk[c] = float(np.mean([m["R"] for m in M]))
    order = sorted(CONFIGS, key=lambda c: sc[c]["R"])
    fig, ax = plt.subplots(figsize=(8.5, 5.4))
    _style(ax)
    for i, c in enumerate(order):
        ax.plot([sc[c]["R"], chk[c]], [i, i], color=GRID, lw=2, zorder=1)
        ax.scatter([sc[c]["R"]], [i], color="#257de0", s=36, zorder=3, edgecolor="white", lw=1)
        ax.scatter([chk[c]], [i], color="#f47230", s=36, zorder=3, marker="D", edgecolor="white", lw=1)
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels([(name(c) + ("  (chosen)" if c == chosen else "")) for c in order], fontsize=8)
    for t, c in zip(ax.get_yticklabels(), order):
        if c == chosen:
            t.set_fontweight("bold")
    ax.set_xlabel("mean R at day 365 (true utility of the recommendation; none scores 0), every arm, both labs",
                  fontsize=8, color=INK2)
    ax.scatter([], [], color="#257de0", s=36, label="seeds 0-3 (choose)")
    ax.scatter([], [], color="#f47230", s=36, marker="D", label="seeds 4-7 (check)")
    ax.legend(fontsize=8, frameon=False, loc="lower right")
    ax.set_title("PR 606 pilot (simulated), replayed recommendations: 16 ways of handling noise\n(V1 observation "
                 "noise, V2 nine cubes, V3 noise by design, V4 two passing builds)", fontsize=8.5, color=INK,
                 loc="left")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def fig_arms(runs, chosen, path, lim=0.5):
    """Each arm's paired difference from the recorded rule, all seeds, one panel per lab; intervals past the axis
    are cut and marked with their ends."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 5.0), sharey=True)
    for j, lab in enumerate(LABS):
        ax = axes[j]
        _style(ax)
        rows = []
        for a in ARMS:
            for meas, what in (("R", "day 365"), ("Rm", "monthly mean")):
                rows.append((a, what, paired(runs, chosen, SEL + CHK, (a,), (lab,), meas)))
        for i, (a, what, x) in enumerate(rows):
            y = len(rows) - i
            if x["n"] == 0:
                ax.text(-lim + 0.02, y, "not run in this lab", fontsize=7, color=INK2, va="center")
                continue
            lo, hi = max(x["lo"], -lim), min(x["hi"], lim)
            ax.plot([lo, hi], [y, y], color=COL[a], lw=2)
            ax.scatter([min(max(x["mean"], -lim), lim)], [y], color=COL[a], s=30 if what == "day 365" else 18,
                       zorder=3, marker="o" if what == "day 365" else "s", edgecolor="white", lw=1)
            if x["hi"] > lim or x["lo"] < -lim:
                ax.text(lim, y + 0.35, f"[{x['lo']:+.2f}, {x['hi']:+.2f}]", fontsize=6.5, color=INK2, ha="right")
        ax.axvline(0, color=INK2, lw=1)
        ax.set_xlim(-lim, lim)
        ax.set_yticks([len(rows) - i for i in range(len(rows))])
        ax.set_yticklabels([f"{disp(a)}, {what}" for a, what, _ in rows], fontsize=7)
        ax.set_title(f"{LAB_NAME[lab]} lab, all 8 seeds", fontsize=8.5, color=INK, loc="left")
        ax.set_xlabel("difference in R (true utility), chosen rule minus recorded rule", fontsize=8, color=INK2)
    fig.suptitle(f"PR 606 pilot (simulated): replayed recommendations, '{name(chosen)}' against the recorded rule, "
                 "paired by run, 90 % t-interval (dot: day 365; square: the nine monthly dates). Uncapped: fault 2",
                 fontsize=8.5, color=INK2, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(path, dpi=150)
    plt.close(fig)


def fig_calibration(runs, chosen, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(5.8, 5.2))
    _style(ax)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.plot([0, 1], [0, 1], color=INK2, lw=1, ls="--")
    for c, col, mk in ((BASE, "#257de0", "o"), (chosen, "#f47230", "D")):
        P = []
        for r in runs.values():
            P += [(p, a) for _, p, a in run_measures(r, c)["cal"]]
        P = np.array(P)
        edges = [0, 0.5, 0.8, 0.9, 0.95, 0.99, 1.0001]
        xs, ys, ns = [], [], []
        for lo, hi in zip(edges[:-1], edges[1:]):
            k = (P[:, 0] >= lo) & (P[:, 0] < hi)
            if k.sum() >= 5:
                xs.append(P[k, 0].mean())
                ys.append(P[k, 1].mean())
                ns.append(int(k.sum()))
        ax.plot(xs, ys, color=col, lw=2, marker=mk, ms=6, label=name(c))
        for x_, y_, n_ in zip(xs, ys, ns):
            ax.text(x_ - 0.01, y_ + 0.02, str(n_), fontsize=7, color=INK2, ha="right")
    ax.set_xlim(0, 1.02)
    ax.set_ylim(0, 1.02)
    ax.set_xlabel("stated probability the recommended alloy passes every rule", fontsize=8, color=INK2)
    ax.set_ylabel("share of its tested parts that truly pass", fontsize=8, color=INK2)
    ax.legend(fontsize=8, frameon=False, loc="upper left")
    ax.set_title("PR 606 pilot (simulated): calibration of the recommendation,\nevery arm (the random searches "
                 "uncapped, fault 2), lab and date\n(labels: recommendations in the bin; bins with fewer than 5 left "
                 "out)", fontsize=8.5, color=INK, loc="left")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def f3(x):
    return "–" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x:.3f}"


def f2(x):
    return "–" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x:.2f}"


def ci_txt(x):
    return f"{x['mean']:+.3f} [{x['lo']:+.3f}, {x['hi']:+.3f}]" if x["n"] > 1 else "–"


def seeds_needed(runs, c):
    """The paired sd of R at day 365 between arms under configuration ``c`` (each lab and seed: every arm against
    every other, ``random_uniform`` aside, as part 1's seed count), and what 16 seeds can detect."""
    sys.path.insert(0, str(HERE.parent))
    import analyze606 as A
    D = []
    for lab in LABS:
        arms = [a for a in ARMS if a != "random_uniform"]
        for i, a in enumerate(arms):
            for b in arms[i + 1:]:
                for s in SEL + CHK:
                    ra = runs.get(f"{lab}_{a}_s{s}")
                    rb = runs.get(f"{lab}_{b}_s{s}")
                    if ra and rb:
                        D.append((f"{lab}|{a}|{b}", run_measures(ra, c)["R"] - run_measures(rb, c)["R"]))
    by = {}
    for k, d in D:
        by.setdefault(k, []).append(d)
    sds = [np.std(v, ddof=1) for v in by.values() if len(v) > 2]
    sd = float(np.sqrt(np.mean(np.square(sds))))
    return dict(sd=sd, detect_16=A.detectable(sd, 16), detect_24=A.detectable(sd, 24), detect_32=A.detectable(sd, 32),
                n_for_0_1=A.n_needed(sd, 0.1), n_for_0_2=A.n_needed(sd, 0.2), pairs=len(sds))


def main():
    runs = load()
    match = [o.get("match") for r in runs.values() for o in r["dates"].values() if "match" in o]
    chosen, sc = select(runs)
    singles = ["V0|plain", "V0|obs", "V2|plain", "V3|plain", "V0|two", "V23|obs+two"]
    show = list(dict.fromkeys(singles + [chosen, "V0|two>plain"]))
    out = dict(n_runs=len(runs), match=dict(n=len(match), matched=int(sum(bool(m) for m in match))),
               chosen=chosen, chosen_name=name(chosen), selection=sc, configs={},
               seeds=dict(recorded=seeds_needed(runs, BASE), chosen=seeds_needed(runs, chosen)))
    for c in CONFIGS + list(FALLBACK):
        out["configs"][c] = {
            "name": name(c), "check": per_arm(runs, c, CHK), "all": per_arm(runs, c, SEL + CHK),
            "select": per_arm(runs, c, SEL),
            "pooled_check": dict(dR=paired(runs, c, CHK), dRm=paired(runs, c, CHK, meas="Rm")),
            "pooled_all": dict(dR=paired(runs, c, SEL + CHK), dRm=paired(runs, c, SEL + CHK, meas="Rm")),
            "cal_all": calib(runs, c, SEL + CHK), "cal_all_365": calib(runs, c, SEL + CHK, True),
            "cal_check": calib(runs, c, CHK)}
    (HERE / "noise606.json").write_text(json.dumps(out, indent=1, default=str))
    L = [f"Runs replayed: {len(runs)}; the recorded rule reproduced on {out['match']['matched']} of "
         f"{out['match']['n']} dates. Chosen on seeds 0-3: `{chosen}` ({name(chosen)}).", "",
         "**Selection (seeds 0-3) and check (seeds 4-7): mean R at day 365 and over the nine monthly dates, every arm, "
         "both labs; paired difference from the recorded rule on seeds 4-7 with 90 % t-interval. A date with no "
         "recommendation scores 0.**", "",
         "| Configuration | Code | Seeds 0-3: R at 365 | monthly | Seeds 4-7: R at 365 | monthly | "
         "Seeds 4-7: R minus recorded rule, day 365 | monthly | All seeds: R = 0 at 365 | monthly | "
         "No recommendation at 365 | Recommendations made that truly fail, every date |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for c in sorted(CONFIGS, key=lambda c: -sc[c]["R"]) + list(FALLBACK):
        S = [run_measures(r, c) for r in runs.values() if r["seed"] in SEL]
        ck = [run_measures(r, c) for r in runs.values() if r["seed"] in CHK]
        al = [run_measures(r, c) for r in runs.values()]
        pc = out["configs"][c]["pooled_check"]
        nm, nf = sum(m["n_made"] for m in al), sum(m["n_fail"] for m in al)
        L.append(f"| {name(c)}{' **(chosen)**' if c == chosen else ''} | `{c}` | {np.mean([m['R'] for m in S]):.3f} | "
                 f"{np.mean([m['Rm'] for m in S]):.3f} | {np.mean([m['R'] for m in ck]):.3f} | "
                 f"{np.mean([m['Rm'] for m in ck]):.3f} | {ci_txt(pc['dR'])} | {ci_txt(pc['dRm'])} | "
                 f"{np.mean([m['zero'] for m in al]):.3f} | {np.mean([m['zero_m'] for m in al]):.3f} | "
                 f"{sum(m['none'] for m in al)} | {nf} of {nm} ({nf / max(nm, 1):.3f}) |")
    for scope, seeds in (("seeds 4-7 (check)", CHK), ("all seeds", SEL + CHK)):
        L += ["", f"**Every arm, {scope}: R at day 365 and its paired difference from the recorded rule (90 % "
              "t-interval), R = 0, recommendations made that truly fail, stated against actual pass (every date)**",
              "", "| Lab | Arm | Configuration | Runs | R at 365 | minus recorded | Monthly R | minus recorded | "
              "R = 0 at 365 | R = 0, monthly | Made and truly failed, monthly | Stated pass | Actual pass |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for lab in ("both",) + LABS:
            for a in ARMS:
                for c in show:
                    x = per_arm(runs, c, seeds).get(f"{lab}|{a}")
                    if not x:
                        continue
                    L.append(f"| {LAB_NAME.get(lab, 'both')} | `{a}`{' †' if a in UNCAPPED else ''} | {name(c)} | {x['n']} | {x['R']:.3f} | "
                             f"{ci_txt(x['dR'])} | {x['Rm']:.3f} | {ci_txt(x['dRm'])} | {x['zero']:.2f} | "
                             f"{x['zero_m']:.2f} | {f2(x['fail_m'])} | {f3(x['stated'])} | {f3(x['actual'])} |")
    L += ["", "**Calibration, every arm, lab and date, all seeds: stated probability of passing against the share of "
          "the recommended alloy's tested parts that truly pass**", "",
          "| Configuration | Recommendations | Mean stated | Actual | Brier | Stated >= 0.99: n, actual | 0.9-0.99 | "
          "< 0.9 |", "|---|---|---|---|---|---|---|---|"]
    for c in show:
        cal = out["configs"][c]["cal_all"]
        b = {(x["lo"], round(x["hi"], 2)): x for x in cal["bins"]}
        cell = lambda k: (f"{b[k]['n']}, {b[k]['actual']:.2f} (stated {b[k]['stated']:.2f})" if k in b else "–")
        L.append(f"| {name(c)} | {cal['n']} | {cal['stated']:.3f} | {cal['actual']:.3f} | {cal['brier']:.3f} | "
                 f"{cell((0.99, 1.0))} | {cell((0.9, 0.99))} | {cell((0.0, 0.9))} |")
    sd0, sd1 = out["seeds"]["recorded"], out["seeds"]["chosen"]
    L += ["", "**Seeds: the paired sd of R at day 365 between arms (each lab, every pair of arms but "
          "`random_uniform`), and the smallest difference detectable at 80 % power, two-sided 5 %**", "",
          "| Rule | Paired sd of R | Detectable with 16 seeds | 24 | 32 | Seeds for 0.1 | Seeds for 0.2 |",
          "|---|---|---|---|---|---|---|"]
    for nm, x in (("recorded rule (V0), replayed", sd0), (name(chosen), sd1)):
        L.append(f"| {nm} | {x['sd']:.3f} | {x['detect_16']:.3f} | {x['detect_24']:.3f} | {x['detect_32']:.3f} | "
                 f"{x['n_for_0_1']} | {x['n_for_0_2']} |")
    # Exploratory, added after the results were read (2026-12-29): the same rule run the other way round, chosen on
    # seeds 4-7 and checked on seeds 0-3, to see how stable the choice is.
    sw, sc_sw = select(runs, CHK)
    out["swap"] = dict(chosen=sw, chosen_name=name(sw), selection=sc_sw,
                       check=dict(dR=paired(runs, sw, SEL), dRm=paired(runs, sw, SEL, meas="Rm")),
                       chosen_on_its_selection=dict(dR=paired(runs, chosen, SEL)))
    (HERE / "noise606.json").write_text(json.dumps(out, indent=1, default=str))
    top = sorted((c for c in CONFIGS if c != BASE), key=lambda c: -sc_sw[c]["R"])[:5]
    L += ["", "**Exploratory, added after the results were read: the same selection rule run the other way round, "
          "chosen on seeds 4-7 and checked on seeds 0-3 (paired difference from the recorded rule, 90 % "
          "t-interval)**", "", "| Configuration | Seeds 4-7: R at 365 | monthly | Seeds 0-3: R at 365 |",
          "|---|---|---|---|"]
    for c in top:
        L.append(f"| {name(c)}{' **(chosen this way)**' if c == sw else ''} | {sc_sw[c]['R']:.3f} | "
                 f"{sc_sw[c]['Rm']:.3f} | {sc[c]['R']:.3f} |")
    L.append(f"| recorded rule (V0) | {sc_sw[BASE]['R']:.3f} | {sc_sw[BASE]['Rm']:.3f} | {sc[BASE]['R']:.3f} |")
    L += ["", f"Chosen this way: {name(sw)}. On seeds 0-3, R minus the recorded rule: "
          f"{ci_txt(out['swap']['check']['dR'])} (monthly {ci_txt(out['swap']['check']['dRm'])})."]
    L = [UNC_NOTE, ""] + L
    (HERE / "noise606_tables.md").write_text("\n".join(L) + "\n")
    fig_configs(runs, sc, chosen, HERE / "fig_noise_configs606.png")
    fig_arms(runs, chosen, HERE / "fig_noise_arms606.png")
    fig_calibration(runs, chosen, HERE / "fig_noise_calibration606.png")
    print("\n".join(L[:26]))
    print("\n".join(L[-6:]))
    return out


if __name__ == "__main__":
    main()
