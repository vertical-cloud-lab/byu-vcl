"""PR 606's pilot: the results, section 7's decision rule applied as written, tables and figures.

    cd vertical-lab
    python out/twin6/checks/pilot606/results/analyze606.py      # -> results606.json, results606.md, fig_*.png

Reads the 119 finished runs in ``results/runs/`` (``fetch606.py``). For each run (one lab, planner and seed, one
simulated year, aluminum):

* **R**, the confirmed recommendation: the true utility of ``rec`` at day 365 (``confirm606.recommend``: the new
  alloy with the largest posterior mean utility under the common models, after the lab's repeats), as section 7
  defines it. A run with no alloy to recommend would count 0 (none occurred). ``rec_q`` (10th percentile) and
  ``rec_conf`` (largest posterior mean among alloys tested twice) are reported beside it, not used to decide.
* **B**, the best tested alloy: the true utility of the best new alloy tested by day 365 (the row's ``best_new``).

The truth is read only for scoring. Paired differences are by lab and seed; intervals are 90 % t-intervals. Section
7's rule (``rule7``) is applied exactly as committed in c22ef97 (see the README), with the one ambiguity it leaves
stated in the report. Everything is simulated."""
import json
import lzma
import math
import pickle
import sys
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
RUNS = HERE / "runs"
VL = HERE.parents[4]                       # vertical-lab
sys.path.insert(0, str(VL))                # rows unpickle against twin/

LABS = ("vertical", "conventional")
LAB_NAME = {"vertical": "automated", "conventional": "conventional"}
ARMS = ("gpbo7", "gpbo7_cal", "gpbo7_score", "gpbo7_ei", "bofn7", "saasbo7", "random_filtered", "random_uniform")
# marked 2026-12-31: the pilot's two random searches drew from a region without aluminum's mineral-burden cap, which
# every other arm's region has (stage 0's fault 2, stage0/faults/faults_s0.md). They were not rerun, so every table and
# figure here marks them "uncapped"; stage 0 and stage 2 run them with the cap
UNCAPPED = ("random_filtered", "random_uniform")
UNC_NOTE = ("† uncapped: the pilot's random searches drew from a region without aluminum's mineral-burden cap, which "
            "every other arm's region has (fault 2, found by stage 0 and fixed on 2026-12-31; stage 0's and stage 2's "
            "random searches have the cap). Not rerun, so not like for like with the other arms.")


def disp(a):
    """An arm's name for a figure: the pilot's random searches are marked uncapped (fault 2)."""
    return f"{a} (uncapped)" if a in UNCAPPED else a


def cell(a):
    """An arm's name for a table: the pilot's random searches get a dagger (fault 2; UNC_NOTE)."""
    return f"`{a}` †" if a in UNCAPPED else f"`{a}`"
MODEL = ARMS[:6]
RANDOM = ARMS[6:]
# the reference palette's categorical slots in fixed order, one per arm (validated: dataviz validate_palette.js)
COL = dict(zip(ARMS, ("#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647")))
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
REC_DAYS = (120, 150, 180, 210, 240, 270, 300, 330, 365)
KEY = "flaime_al"


def _true(x):
    return None if not isinstance(x, dict) else x.get("true")


def load():
    out = []
    for d in sorted(p for p in RUNS.iterdir() if p.is_dir()):
        name = d.name
        lab, rest = name.split("_", 1)
        pol, s = rest.rsplit("_s", 1)
        R = json.loads((d / f"{name}.rec.json").read_text())
        with lzma.open(d / f"{name}.row.pkl.xz", "rb") as fh:
            row = pickle.load(fh)
        c = row["campaigns"][KEY]
        by_day = {}
        for r in R["rec"]:
            a = r.get(KEY) or {}
            by_day[int(round(a.get("day", -1)))] = a
        last = by_day[365]
        rec = last.get("rec")
        mem = [json.loads(x) for x in lzma.open(d / f"{name}.mem.jsonl.xz", "rt").read().splitlines() if x.strip()]
        rs = d / f"{name}.restarts.jsonl"
        n_restart = len([x for x in rs.read_text().splitlines() if x.strip()]) if rs.exists() else 0
        st = c.get("spend_to_target") or {}
        out.append(dict(
            name=name, lab=lab, pol=pol, seed=int(s),
            R=float(rec["true"]) if rec else 0.0, R_none=rec is None,
            R_design=rec and rec["design"], R_mean=rec and rec["mean"], R_pfeas=rec and rec["p_feas"],
            R_n=rec and rec["n"],
            Rq=_true(last.get("rec_q")), Rc=_true(last.get("rec_conf")),
            R_by_day={k: (float(v["rec"]["true"]) if isinstance(v.get("rec"), dict) else 0.0)
                      for k, v in by_day.items() if k in REC_DAYS},
            B=float(c["best_new"]), n_new=int(c["n_new_alloys"]), spent=float(c["spent"]),
            curve=[(float(a), float(b), float(u)) for a, b, u in c["curve_new"]],
            spend_curve=[(float(a), float(b)) for a, b in c.get("spend_curve", [])],
            T1=(st.get("T1") or {}).get("day"), T2=(st.get("T2") or {}).get("day"),
            T1_usd=(st.get("T1") or {}).get("direct_usd"), T2_usd=(st.get("T2") or {}).get("direct_usd"),
            cu_B=float(row["campaigns"].get("onr_cu", {}).get("best_new") or 0.0),
            cpu_h=(float(R.get("cpu_run_s") or 0.0) + float(R.get("cpu_hook_s") or 0.0)) / 3600.0,
            wall_h=float(row["timing"].get("wall_seconds") or 0.0) / 3600.0,
            jobs=len(list(d.glob("console_*.log"))), restarts=n_restart,
            vm_peak_gb=max((m.get("VmPeak_MB") or 0.0) for m in mem) / 1024.0,
            rss_peak_gb=max((m.get("VmHWM_MB") or 0.0) for m in mem) / 1024.0,
            cpus=sorted({sg.get("cpu") for sg in row["timing"].get("segments", []) if sg.get("cpu")}),
        ))
    return out


def ci90(x):
    x = np.asarray(x, float)
    n = len(x)
    m = float(x.mean()) if n else float("nan")
    if n < 2:
        return m, float("nan"), float("nan"), n
    h = stats.t.ppf(0.95, n - 1) * x.std(ddof=1) / math.sqrt(n)
    return m, m - h, m + h, n


def n_needed(sd, delta, alpha=0.05, power=0.8, n_max=5000):
    """Paired seeds for a two-sided t-test at ``alpha`` to reach ``power`` against ``delta`` (decision606's)."""
    if not sd or sd <= 0:
        return 2
    for n in range(2, n_max + 1):
        df = n - 1
        nc = delta * math.sqrt(n) / sd
        t = stats.t.ppf(1 - alpha / 2, df)
        pw = 1 - stats.nct.cdf(t, df, nc) + stats.nct.cdf(-t, df, nc)
        if not np.isfinite(pw) or pw >= power:
            return n
    return n_max


def detectable(sd, n, alpha=0.05, power=0.8):
    """The smallest paired difference a two-sided t-test at ``alpha`` detects with ``power`` at ``n`` seeds."""
    lo, hi = 0.0, 6.0 * sd
    df = n - 1
    t = stats.t.ppf(1 - alpha / 2, df)
    for _ in range(60):
        mid = (lo + hi) / 2
        nc = mid * math.sqrt(n) / sd
        pw = 1 - stats.nct.cdf(t, df, nc) + stats.nct.cdf(-t, df, nc)
        if not np.isfinite(pw):                        # nct's cdf underflows far out: the power is 1 there
            pw = 1.0
        lo, hi = (lo, mid) if pw >= power else (mid, hi)
    return hi


def table(runs):
    T = {}
    for r in runs:
        T.setdefault((r["lab"], r["pol"]), {})[r["seed"]] = r
    return T


def pairs(T, a, b, labs=LABS, meas="R"):
    """Paired differences a - b over (lab, seed) where both exist."""
    out = []
    for lab in labs:
        A, Bm = T.get((lab, a), {}), T.get((lab, b), {})
        for s in sorted(set(A) & set(Bm)):
            out.append(A[s][meas] - Bm[s][meas])
    return out


def pooled_mean(T, a, meas, labs=LABS):
    xs = [r[meas] for lab in labs for r in T.get((lab, a), {}).values()]
    return float(np.mean(xs)) if xs else float("nan")


def rule7(T):
    """Section 7's rule as committed (c22ef97), applied to the pilot. Returns the decision and its working."""
    W = dict(steps=[])
    both = [a for a in MODEL if a != "saasbo7"]
    means = {a: dict(R=pooled_mean(T, a, "R"), B=pooled_mean(T, a, "B"),
                     n=sum(len(T.get((lab, a), {})) for lab in LABS)) for a in both}
    leader = max(both, key=lambda a: (means[a]["R"], means[a]["B"]))
    W["pooled_means"] = means
    W["leader"] = leader
    # the alternative reading: saasbo7 a candidate for leader on its conventional-lab mean
    alt = dict(means)
    alt["saasbo7"] = dict(R=pooled_mean(T, "saasbo7", "R"), B=pooled_mean(T, "saasbo7", "B"),
                          n=len(T.get(("conventional", "saasbo7"), {})))
    W["leader_if_saasbo7_competes"] = max(alt, key=lambda a: (alt[a]["R"], alt[a]["B"]))
    cmp_ = {}
    for a in MODEL:
        if a == leader:
            continue
        labs = ("conventional",) if a == "saasbo7" else LABS
        rec = {}
        for meas in ("R", "B"):
            for scope in (("pooled", labs),) + tuple((lab, (lab,)) for lab in labs):
                d = pairs(T, a, leader, scope[1], meas)
                m, lo, hi, n = ci90(d)
                rec[f"{meas}|{scope[0]}"] = dict(mean=m, lo=lo, hi=hi, n=n, worse=bool(n >= 2 and hi < 0),
                                                 per_seed=[round(x, 4) for x in d])
        cmp_[a] = rec
    W["vs_leader"] = cmp_
    go = {lab: set(RANDOM) for lab in LABS}           # rule 1
    for lab in LABS:
        go[lab].add(leader)                           # rule 2
    why = {lab: {a: [] for a in ARMS} for lab in LABS}
    for lab in LABS:
        why[lab]["random_filtered"].append("rule 1")
        why[lab]["random_uniform"].append("rule 1")
        why[lab][leader].append("rule 2: the leader")
    for a, rec in cmp_.items():                       # rule 3 (saasbo7: rule 5, conventional lab only)
        labs = ("conventional",) if a == "saasbo7" else LABS
        pooled_worse = [m for m in ("R", "B") if rec[f"{m}|pooled"]["worse"]] if a != "saasbo7" else []
        for lab in labs:
            lab_worse = [m for m in ("R", "B") if rec[f"{m}|{lab}"]["worse"]]
            if pooled_worse:
                why[lab][a].append(f"rule 3: shown worse than the leader pooled on {', '.join(pooled_worse)}")
            elif lab_worse:
                why[lab][a].append(f"rule 3: shown worse than the leader in this lab on {', '.join(lab_worse)}")
            else:
                go[lab].add(a)
                why[lab][a].append("rule 3: not shown worse than the leader")
    if "gpbo7" not in go["conventional"]:             # rule 4
        go["conventional"].add("gpbo7")
        why["conventional"]["gpbo7"].append("rule 4: always stays in the conventional lab")
    else:
        why["conventional"]["gpbo7"].append("rule 4 (would keep it anyway)")
    vm = [a for a in go["vertical"] if a in MODEL]    # rule 5: at most three model-based arms in the automated lab
    vmeans = {a: (pooled_mean(T, a, "R", ("vertical",)), pooled_mean(T, a, "B", ("vertical",))) for a in vm}
    order = sorted(vm, key=lambda a: (-vmeans[a][0], -vmeans[a][1]))
    W["automated_order"] = [(a, round(vmeans[a][0], 4), round(vmeans[a][1], 4)) for a in order]
    for a in order[3:]:
        go["vertical"].discard(a)
        why["vertical"][a].append("rule 5: past the automated lab's three model-based arms (by its mean R, then B)")
    for a in order[:3]:
        why["vertical"][a].append("rule 5: among the automated lab's three")
    W["go"] = {lab: [a for a in ARMS if a in go[lab]] for lab in LABS}
    W["why"] = why
    # seeds for the full rerun (section 7): the pooled paired sd among the arms that go (random_uniform aside, as in
    # decision606), the count for 0.05 capped at 16, and what 16 detects
    sds = {}
    for meas in ("R", "B"):
        num = den = 0
        for lab in LABS:
            arms = [a for a in W["go"][lab] if a != "random_uniform"]
            for i, a in enumerate(arms):
                for b in arms[i + 1:]:
                    d = pairs(T, a, b, (lab,), meas)
                    if len(d) > 1:
                        num += (len(d) - 1) * np.var(d, ddof=1)
                        den += len(d) - 1
        sd = math.sqrt(num / den) if den else float("nan")
        sds[meas] = dict(sd=sd, df=den, n_005=n_needed(sd, 0.05), n_010=n_needed(sd, 0.10),
                         detect_16=detectable(sd, 16), detect_20=detectable(sd, 20))
    W["seeds"] = sds
    W["seeds_full_rerun"] = min(16, max(sds["R"]["n_005"], sds["B"]["n_005"]))
    return W


# ------------------------------------------------------------------------------------------------- figures
def _style(ax):
    ax.spines[["top", "right"]].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(INK2)
    ax.tick_params(colors=INK2, labelsize=8)
    ax.grid(axis="y", color=GRID, lw=0.8)
    ax.set_axisbelow(True)


def fig_rb(T, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(2, 2, figsize=(11, 6.4), sharey=True)
    for i, lab in enumerate(LABS):
        for j, meas in enumerate(("R", "B")):
            ax = axes[i, j]
            _style(ax)
            arms = [a for a in ARMS if (lab, a) in T]
            for k, a in enumerate(arms):
                v = [T[(lab, a)][s][meas] for s in sorted(T[(lab, a)])]
                xs = k + np.linspace(-0.18, 0.18, len(v))
                ax.scatter(xs, v, s=16, color=COL[a], alpha=0.55, lw=0, zorder=2)
                m, lo, hi, n = ci90(v)
                ax.plot([k - 0.3, k + 0.3], [m, m], color=INK, lw=2, zorder=3)
                ax.plot([k, k], [lo, hi], color=INK, lw=1.2, zorder=3)
                ax.text(k, 1.04, f"{m:.2f}", ha="center", va="bottom", fontsize=7.5, color=INK)
            ax.set_xticks(range(len(arms)))
            ax.set_xticklabels([disp(a) for a in arms], rotation=30, ha="right", fontsize=8)
            ax.set_ylim(-0.04, 1.12)
            ttl = "R: confirmed recommendation, true utility" if meas == "R" else "B: best tested alloy, true utility"
            ax.set_title(f"{LAB_NAME[lab].capitalize()} lab. {ttl}", fontsize=9, color=INK, loc="left")
    fig.suptitle("PR 606 pilot (simulated), day 365, aluminum, 8 seeds. Dots: seeds; bar: mean; line: 90 % "
                 "t-interval. Uncapped: no mineral-burden cap (fault 2)", fontsize=9, color=INK2, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    fig.savefig(path, dpi=150)
    plt.close(fig)


def fig_paired(W, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    rows = []
    for a, rec in W["vs_leader"].items():
        for scope in ("pooled",) + LABS:
            for meas in ("R", "B"):
                k = f"{meas}|{scope}"
                if k in rec:
                    rows.append((a, scope, meas, rec[k]))
    fig, axes = plt.subplots(1, 2, figsize=(11, 0.32 * len(rows) / 2 + 1.6), sharey=True)
    for j, meas in enumerate(("R", "B")):
        ax = axes[j]
        _style(ax)
        ax.grid(axis="x", color=GRID, lw=0.8)
        rr = [r for r in rows if r[2] == meas]
        for i, (a, scope, _, x) in enumerate(rr):
            y = len(rr) - i
            c = COL[a]
            ax.plot([x["lo"], x["hi"]], [y, y], color=c, lw=2)
            ax.scatter([x["mean"]], [y], color=c, s=30 if scope == "pooled" else 18, zorder=3,
                       edgecolor="white", lw=1)
            if x["worse"]:
                ax.text(x["hi"] + 0.02, y, "shown worse", fontsize=7, va="center", color=INK)
        ax.axvline(0, color=INK2, lw=1)
        ax.set_yticks([len(rr) - i for i in range(len(rr))])
        ax.set_yticklabels([f"{disp(a)}, {LAB_NAME.get(s, s)} ({x['n']})" for a, s, _, x in rr], fontsize=7.5)
        ax.set_title(f"{meas} minus the leader ({W['leader']}), 90 % t-interval", fontsize=9, color=INK, loc="left")
    fig.suptitle("PR 606 pilot (simulated): paired differences from section 7's leader, by lab and seed "
                 "(pairs in brackets)", fontsize=9, color=INK2, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(path, dpi=150)
    plt.close(fig)


def step_on(curve, grid, xi):
    """A best-so-far curve [(day, spent, best)] as a step function on ``grid`` of its ``xi``-th coordinate (0: day,
    1: spend); 0 before its first point."""
    xs = np.array([c[xi] for c in curve]) if curve else np.zeros(0)
    ys = np.maximum.accumulate(np.array([c[2] for c in curve])) if curve else np.zeros(0)
    out = np.zeros(len(grid))
    for k, g in enumerate(grid):
        j = np.searchsorted(xs, g, side="right") - 1
        out[k] = ys[j] if j >= 0 else 0.0
    return out


def fig_curves(T, path, xi, pilot_label=True):
    """Best tested alloy (true utility) against days (``xi=0``) or the lab's spend (``xi=1``), each arm's mean over
    seeds with its 90 % t-band, small multiples by arm, one row per lab; thin gray: filtered random search's mean."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(2, len(ARMS), figsize=(16, 5.6), sharey=True)
    for i, lab in enumerate(LABS):
        if xi == 0:
            grid = np.linspace(0, 365, 366)
        else:
            lo = min(T[(lab, a)][s]["spend_curve"][0][1] for a in ARMS if (lab, a) in T for s in T[(lab, a)])
            hi = min(T[(lab, a)][s]["spent"] for a in ARMS if (lab, a) in T for s in T[(lab, a)])
            grid = np.linspace(lo, hi, 300)
        ref = None
        if (lab, "random_filtered") in T:
            ref = np.mean([step_on(r["curve"], grid, xi) for r in T[(lab, "random_filtered")].values()], 0)
        for j, a in enumerate(ARMS):
            ax = axes[i, j]
            _style(ax)
            if (lab, a) not in T:
                ax.text(0.5, 0.5, "not run\nin this lab", ha="center", va="center", fontsize=8, color=INK2,
                        transform=ax.transAxes)
                ax.set_xticks([])
                if i == 0:
                    ax.set_title(disp(a), fontsize=8.5, color=INK)
                continue
            Y = np.array([step_on(r["curve"], grid, xi) for r in T[(lab, a)].values()])
            n = len(Y)
            m = Y.mean(0)
            h = stats.t.ppf(0.95, n - 1) * Y.std(0, ddof=1) / math.sqrt(n)
            gx = grid if xi == 0 else grid / 1e3
            if ref is not None and a != "random_filtered":
                ax.plot(gx, ref, color="#9c9c9c", lw=1, ls="--")
            ax.fill_between(gx, m - h, m + h, color=COL[a], alpha=0.18, lw=0)
            ax.plot(gx, m, color=COL[a], lw=2)
            ax.text(gx[-1], m[-1] + 0.03, f"{m[-1]:.2f}", ha="right", va="bottom", fontsize=7.5, color=INK)
            if i == 0:
                ax.set_title(disp(a), fontsize=8.5, color=INK)
            if j == 0:
                ax.set_ylabel(f"{LAB_NAME[lab]} lab\nbest true utility", fontsize=8, color=INK)
            if i == 1:
                ax.set_xlabel("simulated day" if xi == 0 else "lab spend, $k", fontsize=8, color=INK2)
            ax.set_ylim(-0.02, 1.0)
    what = "days" if xi == 0 else "the lab's spend (to the smallest final spend among its runs)"
    fig.suptitle(("PILOT DATA (simulated), PR 606: " if pilot_label else "") +
                 f"best new aluminum alloy tested, against {what}. Line: mean over seeds; band: 90 % t-interval; "
                 "dashed gray: filtered random search's mean (uncapped: no mineral-burden cap, fault 2)", fontsize=9,
                 color=INK2, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ------------------------------------------------------------------------------------------------- the report
def f3(x):
    return "–" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x:.3f}"


def main():
    runs = load()
    T = table(runs)
    W = rule7(T)
    summ = {}
    for (lab, a), S in sorted(T.items()):
        rr = [S[s] for s in sorted(S)]
        R = ci90([r["R"] for r in rr])
        B = ci90([r["B"] for r in rr])
        summ[f"{lab}|{a}"] = dict(
            n=len(rr), seeds=sorted(S), R=R, B=B,
            Rq=float(np.mean([r["Rq"] if r["Rq"] is not None else 0.0 for r in rr])),
            Rc=float(np.mean([r["Rc"] for r in rr if r["Rc"] is not None])) if any(r["Rc"] is not None for r in rr)
            else None, Rc_none=sum(r["Rc"] is None for r in rr),
            R_zero=sum(r["R"] == 0.0 for r in rr), Rq_zero=sum((r["Rq"] or 0.0) == 0.0 for r in rr),
            R_one_test=sum(1 for r in rr if r["R_n"] == 1),
            R_by_day={d: float(np.mean([r["R_by_day"].get(d, 0.0) for r in rr])) for d in REC_DAYS},
            n_new=float(np.mean([r["n_new"] for r in rr])), spent=float(np.mean([r["spent"] for r in rr])),
            cu_B=float(np.mean([r["cu_B"] for r in rr])),
            T1_reached=sum(r["T1"] is not None for r in rr), T2_reached=sum(r["T2"] is not None for r in rr),
            cpu_h=float(np.mean([r["cpu_h"] for r in rr])), cpu_h_max=float(max(r["cpu_h"] for r in rr)),
            cpu_h_min=float(min(r["cpu_h"] for r in rr)),
            jobs=float(np.mean([r["jobs"] for r in rr])), jobs_max=int(max(r["jobs"] for r in rr)),
            restarts=int(sum(r["restarts"] for r in rr)), vm_peak_gb=float(max(r["vm_peak_gb"] for r in rr)),
            rss_peak_gb=float(max(r["rss_peak_gb"] for r in rr)))
    out = dict(runs=[{k: v for k, v in r.items() if k not in ("curve", "spend_curve")} for r in runs],
               summary=summ, rule7=W)
    (HERE / "results606.json").write_text(json.dumps(out, indent=1, default=str))
    fig_rb(T, HERE / "fig_R_B606.png")
    fig_paired(W, HERE / "fig_paired606.png")
    fig_curves(T, HERE / "fig_best_vs_day606.png", 0)
    fig_curves(T, HERE / "fig_best_vs_spend606.png", 1)
    L = []
    L += ["| Lab | Arm | Runs | R mean [90 % CI] | B mean [90 % CI] | R = 0 | R on one test | `rec_q` mean | "
          "`rec_conf` mean (runs with none) | New alloys tested | Copper B | CPU-h a run, mean (min-max) | Jobs a run, "
          "mean (max) | Memory restarts | Peak address space, GB |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for lab in LABS:
        for a in ARMS:
            k = f"{lab}|{a}"
            if k not in summ:
                continue
            s = summ[k]
            R, B = s["R"], s["B"]
            L.append(f"| {LAB_NAME[lab]} | {cell(a)} | {s['n']} | {R[0]:.3f} [{R[1]:.3f}, {R[2]:.3f}] | "
                     f"{B[0]:.3f} [{B[1]:.3f}, {B[2]:.3f}] | {s['R_zero']} | {s['R_one_test']} | {s['Rq']:.3f} | "
                     f"{f3(s['Rc'])} ({s['Rc_none']}) | {s['n_new']:.0f} | {s['cu_B']:.3f} | {s['cpu_h']:.1f} "
                     f"({s['cpu_h_min']:.1f}-{s['cpu_h_max']:.1f}) | {s['jobs']:.1f} ({s['jobs_max']}) | "
                     f"{s['restarts']} | {s['vm_peak_gb']:.1f} |")
    L += ["", "**Section 7's rule: each model-based arm against the leader "
          f"(`{W['leader']}`), paired by lab and seed, 90 % t-interval** (shown worse: the whole interval below 0)", "",
          "| Arm | Measure | Pooled | Automated lab | Conventional lab |", "|---|---|---|---|---|"]
    for a, rec in W["vs_leader"].items():
        for meas in ("R", "B"):
            cells = []
            for scope in ("pooled",) + LABS:
                x = rec.get(f"{meas}|{scope}")
                if x is None or (a == "saasbo7" and scope == "pooled"):
                    cells.append("–")
                    continue
                cells.append(f"{x['mean']:+.3f} [{x['lo']:+.3f}, {x['hi']:+.3f}] ({x['n']})"
                             + (" **shown worse**" if x["worse"] else ""))
            L.append(f"| {cell(a)} | {meas} | " + " | ".join(cells) + " |")
    L += ["", "**What the rule sends to the full rerun**", "", "| Lab | Arm | Goes | Why |", "|---|---|---|---|"]
    for lab in LABS:
        for a in ARMS:
            if (lab, a) not in T:
                continue
            L.append(f"| {LAB_NAME[lab]} | {cell(a)} | {'yes' if a in W['go'][lab] else 'no'} | "
                     f"{'; '.join(W['why'][lab][a]) or '–'} |")
    sd = W["seeds"]
    L += ["", "**Seeds (section 7: 80 % power, two-sided 5 %, paired; pooled paired sd among the arms that go, "
          "uniform random search aside)**", "",
          "| Measure | Pooled paired sd | df | Seeds for 0.05 | Seeds for 0.10 | Detectable at 16 seeds | at 20 |",
          "|---|---|---|---|---|---|---|"]
    for meas in ("R", "B"):
        x = sd[meas]
        L.append(f"| {meas} | {x['sd']:.3f} | {x['df']} | {x['n_005']} | {x['n_010']} | {x['detect_16']:.3f} | "
                 f"{x['detect_20']:.3f} |")
    L += ["", "**Mean R by date** (the posterior-mean rule on each date, true utility; confirmations on days 300 and "
          "330 in the automated lab, 270 and 300 in the conventional lab)", "",
          "| Lab | Arm | " + " | ".join(f"day {d}" for d in REC_DAYS) + " |", "|---|---|" + "---|" * len(REC_DAYS)]
    for lab in LABS:
        for a in ARMS:
            k = f"{lab}|{a}"
            if k in summ:
                L.append(f"| {LAB_NAME[lab]} | {cell(a)} | " + " | ".join(f"{summ[k]['R_by_day'][d]:.3f}"
                                                                        for d in REC_DAYS) + " |")
    L = [UNC_NOTE, ""] + L
    (HERE / "table_arms606.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    print(json.dumps({k: W[k] for k in ("leader", "leader_if_saasbo7_competes", "go", "automated_order", "seeds",
                                         "seeds_full_rerun")}, indent=1, default=str))
    return out


if __name__ == "__main__":
    main()
