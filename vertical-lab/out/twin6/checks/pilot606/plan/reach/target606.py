"""PR 606 plan: days and dollars to a fixed target as the main measure, from the pilot.

    cd vertical-lab
    python out/twin6/checks/pilot606/plan/reach/target606.py
    # -> target606.json, target_tables606.md, fig_target_reach606.png (this directory)

**Changed on 2026-12-31, after seeing the pilot** (Sterling: by day 365 in the automated lab ``gpbo7``, ``gpbo7_cal``
and ``bofn7`` all have a mean B of about 0.85, so B at one year can't separate them).

**The target rule**, written down before any arm's days or dollars were computed. The only things looked at to fix it
were ``oracle606.json`` (each seed's oracle and reference alloys) and, per lab, the share of all runs together that
reach each candidate (every arm pooled, never split by arm):

* **Main target, T90: 90 % of the seed's oracle** (step 5's strengthened oracle, ``../../oracle/oracle606.json``,
  which no run reaches: the largest best/oracle of 100 run-campaigns is 0.970). One value per seed and campaign, the
  same in both labs and for every arm.
* Reported beside it, exploratory: T85 and T95 (85 % and 95 % of the oracle), T1 (the best reference alloy at its
  best settings) and T2 (halfway from T1 to the oracle), round 7's and the plan's definitions, from the same table.

**Reaching.** A run reaches a target at the first test result of a new alloy (not a reference alloy: the row's
``ref`` flag, as B) whose **true** utility is at or above it: ``Campaign.demonstrated``'s ``u``, the twin's score of
that tested part, as the row stores it (4 decimals), never the lab's reading. Its **day** is the day that result came
back (``t_h``, the test's release); its **dollars** are the campaign's cumulative direct spend at that moment
(``spent``: stock, consumables, partners and services, the definition of the row's own ``spend_to_target``; it
includes the opening stock bought on day 0, which is the same for every arm at a seed, so paired differences don't
depend on it). The lab's fixed costs (capital, facility, labor) are not in it.

**Runs that never reach.** Days: ``min(day, 365)``, a run that never reaches scores 365 (restricted mean to the
horizon). Dollars: a run that does not reach the target by day 365 scores the lab's **cap**, one value per lab fixed
from the pilot as its largest year-end spend on the campaign rounded up to the next $0.1M (aluminum: automated $1.4M,
conventional $0.3M; the larger of the two when the labs are compared); a reaching run scores ``min(dollars, cap)``.
Censoring each run at its own year-end spend instead would score a run that never got there at whatever it happened
to spend, so a planner that spends little and finds nothing would look cheap; a common cap scores every miss alike, at
no less than any run spent in the year. The restricted means are then the areas above the share-reached curves (on
days to 365, on dollars to the cap).

Everything else follows ``../seeds606.py``: paired by seed; the paired sd in each lab pooled as the root mean square
over every pair of arms but ``random_uniform``; the lab-against-lab sd from the automated against the conventional
``gpbo7`` at the same seed; the smallest difference detectable at 80 % power by a two-sided paired t-test, unadjusted
at 5 %, Bonferroni over the seven main comparisons at a 10 % family-wise level (1.43 % each), and over the thirteen
primary tests proposed (days for all seven comparisons, dollars for the six within a lab: 0.77 % each). Also: B from
the same rows, the targets' sensitivity, a check of what the lab's own readings would have credited (the trace's
``obs``), and copper, all exploratory. Everything is simulated.
"""
import json
import lzma
import math
import pickle
import sys
import time
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent                    # plan/reach
PILOT = HERE.parents[1]                                   # pilot606
RES = PILOT / "results"
VL = HERE.parents[5]                                      # vertical-lab
sys.path.insert(0, str(VL))                               # rows unpickle against twin/
sys.path.insert(0, str(RES))
import analyze606 as A                                    # noqa: E402  (ci90, detectable, n_needed, the palette)

LABS = A.LABS
LAB_NAME = A.LAB_NAME
ARMS = A.ARMS
KEY, CU = "flaime_al", "onr_cu"
H = 365.0                                                 # the pilot's horizon, days
SEEDS = (8, 16, 24, 32)
FW = 0.10
K_MAIN = 7                                                # the plan's main comparisons
K_BOTH = 13                                               # days for all seven, dollars for the six within a lab
MAIN = "T90"
TARGETS = ("T90", "T85", "T95", "T1", "T2")
FRAC = {"T85": 0.85, "T90": 0.90, "T95": 0.95}
ORACLE = json.loads((PILOT / "oracle" / "oracle606.json").read_text())["seeds"]
TIE = 1e-12                                               # bench2.hit's tolerance


def target_values(seed, camp):
    o = ORACLE[str(seed)][camp]
    out = {k: f * o["oracle"] for k, f in FRAC.items()}
    out.update(T1=o["T1"], T2=o["T2"], oracle=o["oracle"])
    return out


# ------------------------------------------------------------------------------------------------- data
def load():
    """Every finished pilot run: per campaign its new alloys' test results (day back, cumulative direct spend, true
    utility, design) by day 365, its year-end spend and opening (day-0) spend."""
    runs = []
    for d in sorted(p for p in (RES / "runs").iterdir() if p.is_dir()):
        name = d.name
        lab, rest = name.split("_", 1)
        arm, s = rest.rsplit("_s", 1)
        with lzma.open(d / f"{name}.row.pkl.xz", "rb") as fh:
            row = pickle.load(fh)
        r = dict(name=name, lab=lab, arm=arm, seed=int(s), camps={})
        for camp in (KEY, CU):
            c = row["campaigns"][camp]
            dem = c["demonstrated"]
            new = sorted((x for x in dem if not x.get("ref") and x["t_h"] / 24.0 <= H + 1e-9), key=lambda x: x["t_h"])
            r["camps"][camp] = dict(
                tests=[(x["t_h"] / 24.0, float(x["spent"]), float(x["u"]), int(x["design"])) for x in new],
                ref_designs=sorted({int(x["design"]) for x in dem if x.get("ref")}),
                spent=float(c["spent"]), day0=float(c["spend_curve"][0][1]), best_new=float(c["best_new"]),
                row_to_target={t: (v or {}).get("day") for t, v in (c.get("spend_to_target") or {}).items()})
        runs.append(r)
    return runs


def reach(tests, target):
    """(day, dollars) of the first new alloy's test whose true utility is at or above ``target``, or None."""
    for day, usd, u, _ in tests:
        if u >= target - TIE:
            return day, usd
    return None


def caps(runs, camp):
    return {lab: math.ceil(max(r["camps"][camp]["spent"] for r in runs if r["lab"] == lab) / 1e5) * 1e5
            for lab in LABS}


def score(runs):
    """{(camp, target): {(lab, arm, seed): measures}} for every run, campaign and target."""
    S = {}
    for camp in (KEY, CU):
        cap = caps(runs, camp)
        cap_both = max(cap.values())
        for tn in TARGETS:
            out = {}
            for r in runs:
                c = r["camps"][camp]
                tv = target_values(r["seed"], camp)[tn]
                h = reach(c["tests"], tv)
                B = max([u for _, _, u, _ in c["tests"]], default=0.0)
                out[(r["lab"], r["arm"], r["seed"])] = dict(
                    target=tv, reached=h is not None, day=h and h[0], usd=h and h[1],
                    days_s=min(h[0], H) if h else H,
                    usd_s=min(h[1], cap[r["lab"]]) if h else cap[r["lab"]],
                    usd_s_both=min(h[1], cap_both) if h else cap_both,
                    B=B, spent=c["spent"], day0=c["day0"])
            S[(camp, tn)] = out
    return S


# ------------------------------------------------------------------------------------------------- statistics
def order_ci(x, level=0.90):
    """The median as survival analysis takes it, the day (or dollars) by which half the runs had reached the target,
    i.e. where the share-reached curve first gets to 50 % (the ceil(n/2)-th smallest; ``inf``, never reached, sorts
    last), and a distribution-free interval for it from order statistics (the narrowest symmetric pair with coverage
    >= ``level``). Returns (median, lo, hi, coverage)."""
    x = np.sort(np.asarray(x, float))
    n = len(x)
    med = float(x[math.ceil(n / 2) - 1])
    k, cov = 1, 1.0 - 2 * stats.binom.cdf(0, n, 0.5)
    while k + 1 <= n // 2:
        c2 = 1.0 - 2 * stats.binom.cdf(k, n, 0.5)
        if c2 < level:
            break
        k, cov = k + 1, c2
    return med, float(x[k - 1]), float(x[n - k]), float(cov)


def pairs_of(lab_arms):
    a = [x for x in lab_arms if x != "random_uniform"]
    return [(a[i], b) for i in range(len(a)) for b in a[i + 1:]]


def diffs(v, lab, a, b, meas):
    return [v[(lab, a, s)][meas] - v[(lab, b, s)][meas] for s in range(8) if (lab, a, s) in v and (lab, b, s) in v]


def paired_sd(v, lab, meas):
    """seeds606's pooled paired sd: the root mean square over every pair of arms but random_uniform of the sd over
    seeds of the difference; also how many pairs, and how many had no difference at all (both never or always)."""
    arms = [a for a in ARMS if (lab, a, 0) in v or (lab, a, 1) in v]
    sds = []
    for a, b in pairs_of(arms):
        d = diffs(v, lab, a, b, meas)
        if len(d) > 2:
            sds.append(float(np.std(d, ddof=1)))
    return float(np.sqrt(np.mean(np.square(sds)))), len(sds), int(sum(s == 0 for s in sds))


def cross_lab(v, meas, arm="gpbo7"):
    d = [v[("vertical", arm, s)][meas] - v[("conventional", arm, s)][meas] for s in range(8)
         if ("vertical", arm, s) in v and ("conventional", arm, s) in v]
    return d


def power(sd):
    det = lambda n, a: A.detectable(sd, n, alpha=a) if sd > 0 else 0.0      # noqa: E731
    return dict(sd=sd, detect={n: det(n, 0.05) for n in SEEDS},
                detect_main={n: det(n, FW / K_MAIN) for n in SEEDS},
                detect_both={n: det(n, FW / K_BOTH) for n in SEEDS})


def tost_margin(sd, n, alpha=0.05, power=0.8):
    """The equivalence margin a paired TOST (two one-sided tests at ``alpha``, i.e. a 90 % interval inside
    +-margin) establishes with ``power`` at ``n`` seeds when the true difference is 0 (t approximation)."""
    df = n - 1
    return float((stats.t.ppf(1 - alpha, df) + stats.t.ppf(1 - (1 - power) / 2, df)) * sd / math.sqrt(n))


def seeds_for(mean, sd, alpha):
    if sd <= 0 or not mean:
        return None
    return A.n_needed(sd, abs(mean), alpha=alpha, n_max=2000)


# ------------------------------------------------------------------------------------------------- the lab's readings
def readings_check(runs, S, camp=KEY, tn=MAIN):
    """What the lab's own readings would have credited: the first new alloy whose OBSERVED utility (the trace's
    ``obs``, the planner's own score of each test, in test order) is at or above the target, against the truth's."""
    v = S[(camp, tn)]
    out = {lab: dict(n=0, both_same=0, obs_earlier=0, obs_later=0, obs_only=0, true_only=0, neither=0,
                     early_days=[], mismatched_designs=0) for lab in LABS}
    for r in runs:
        name = r["name"]
        t = json.loads(lzma.open(RES / "runs" / name / f"{name}.trace_tested.json.xz", "rt").read())
        ref = set(r["camps"][camp]["ref_designs"])
        tv = target_values(r["seed"], camp)[tn]
        first = float("inf")
        o = out[r["lab"]]
        for D in t["campaigns"][camp]["designs"]:
            if D["id"] in ref or not D["true"]:
                continue
            if len(D["obs"]) != len(D["true"]):
                o["mismatched_designs"] += 1
                continue
            for ob, tr in zip(D["obs"], D["true"]):
                if tr["t_d"] <= H + 1e-9 and ob >= tv - TIE:
                    first = min(first, tr["t_d"])
        x = v[(r["lab"], r["arm"], r["seed"])]
        o["n"] += 1
        td = x["day"] if x["reached"] else float("inf")
        if math.isinf(first) and math.isinf(td):
            o["neither"] += 1
        elif math.isinf(first):
            o["true_only"] += 1
        elif math.isinf(td):
            o["obs_only"] += 1
        elif first < td - 1e-6:
            o["obs_earlier"] += 1
            o["early_days"].append(td - first)
        elif first > td + 1e-6:
            o["obs_later"] += 1
        else:
            o["both_same"] += 1
    for o in out.values():
        e = o.pop("early_days")
        o["early_days_median"] = float(np.median(e)) if e else None
        o["early_days_max"] = float(max(e)) if e else None
    return out


# ------------------------------------------------------------------------------------------------- summaries
def summarize(S, camp, tn):
    v = S[(camp, tn)]
    out = {}
    for lab in LABS:
        for arm in ARMS:
            rr = [v[(lab, arm, s)] for s in range(8) if (lab, arm, s) in v]
            if not rr:
                continue
            day = [x["day"] if x["reached"] else float("inf") for x in rr]
            usd = [x["usd"] if x["reached"] else float("inf") for x in rr]
            out[f"{lab}|{arm}"] = dict(
                n=len(rr), reached=int(sum(x["reached"] for x in rr)),
                share=float(np.mean([x["reached"] for x in rr])),
                rmean_days=A.ci90([x["days_s"] for x in rr]), rmean_usd=A.ci90([x["usd_s"] for x in rr]),
                median_days=order_ci(day), median_usd=order_ci(usd),
                B=A.ci90([x["B"] for x in rr]), spent=float(np.mean([x["spent"] for x in rr])),
                day0=float(np.mean([x["day0"] for x in rr])))
    return out


def comparisons(S, camp=KEY, tn=MAIN):
    """The pilot's paired differences for the main comparisons it can stand in for, and the trio B can't separate."""
    v = S[(camp, tn)]
    named = [("1", "vertical", "bofn7", "gpbo7"), ("2", "conventional", "bofn7", "gpbo7"),
             ("5", "vertical", "gpbo7", "random_filtered"), ("6", "conventional", "gpbo7", "random_filtered"),
             ("expl.", "vertical", "gpbo7_cal", "gpbo7"), ("expl.", "vertical", "bofn7", "gpbo7_cal"),
             ("expl.", "conventional", "gpbo7_cal", "gpbo7"), ("expl.", "conventional", "saasbo7", "gpbo7")]
    out = []
    for no, lab, a, b in named:
        rec = dict(no=no, lab=lab, a=a, b=b)
        for meas in ("days_s", "usd_s", "reached", "B"):
            d = [float(x) for x in diffs(v, lab, a, b, meas)]
            m, lo, hi, n = A.ci90(d)
            sd = float(np.std(d, ddof=1))
            rec[meas] = dict(mean=m, lo=lo, hi=hi, n=n, sd=sd, per_seed=[round(x, 4) for x in d],
                             seeds_unadj=seeds_for(m, sd, 0.05), seeds_main=seeds_for(m, sd, FW / K_MAIN),
                             seeds_both=seeds_for(m, sd, FW / K_BOTH), tost32=tost_margin(sd, 32))
        out.append(rec)
    rec = dict(no="7 (stand-in)", lab="both", a="automated gpbo7", b="conventional gpbo7")
    for meas in ("days_s", "usd_s_both", "reached", "B"):
        d = [float(x) for x in cross_lab(v, meas)]
        m, lo, hi, n = A.ci90(d)
        sd = float(np.std(d, ddof=1))
        rec["usd_s" if meas == "usd_s_both" else meas] = dict(
            mean=m, lo=lo, hi=hi, n=n, sd=sd, per_seed=[round(x, 4) for x in d], seeds_unadj=seeds_for(m, sd, 0.05),
            seeds_main=seeds_for(m, sd, FW / K_MAIN), seeds_both=seeds_for(m, sd, FW / K_BOTH),
            tost32=tost_margin(sd, 32))
    out.append(rec)
    return out


def noise(S, camp, tn):
    v = S[(camp, tn)]
    out = {}
    for meas in ("days_s", "usd_s", "reached", "B"):
        for lab in LABS:
            sd, n_pairs, n_zero = paired_sd(v, lab, meas)
            out[f"{meas}|{LAB_NAME[lab]}"] = dict(power(sd), pairs=n_pairs, pairs_no_difference=n_zero)
        m2 = "usd_s_both" if meas == "usd_s" else meas
        d = cross_lab(v, m2)
        out[f"{meas}|lab against lab"] = dict(power(float(np.std(d, ddof=1))), pairs=1, seeds_used=len(d))
    return out


# ------------------------------------------------------------------------------------------------- figure
def fig_reach(S, cap, path, camp=KEY, tn=MAIN):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    v = S[(camp, tn)]
    fig, axes = plt.subplots(2, 2, figsize=(13.6, 7.6))
    for i, lab in enumerate(LABS):
        arms = [a for a in ARMS if (lab, a, 0) in v or (lab, a, 1) in v]
        lo_usd = min(x["day0"] for k, x in v.items() if k[0] == lab)
        for j, axis in enumerate(("days", "usd")):
            ax = axes[i, j]
            A._style(ax)
            if axis == "days":
                grid = np.linspace(0, H, 731)
                gx = grid
            else:
                grid = np.linspace(0.97 * lo_usd, cap[lab], 800)
                gx = grid / 1e3
            for a in arms:
                rr = [v[(lab, a, s)] for s in range(8) if (lab, a, s) in v]
                xs = np.array([(x["day"] if axis == "days" else x["usd"]) if x["reached"] else np.inf for x in rr])
                share = (xs[None, :] <= grid[:, None]).mean(1)
                k = int(sum(x["reached"] for x in rr))
                ax.step(gx, share, where="post", color=A.COL[a], lw=2, label=f"{A.disp(a)} ({k}/{len(rr)})", zorder=3)
            ax.set_ylim(-0.03, 1.05)
            ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
            ax.set_yticklabels(["0", "25 %", "50 %", "75 %", "100 %"])
            if axis == "days":
                ax.set_xlim(0, H)
                ax.set_xlabel("simulated day the result came back", fontsize=8.5, color=A.INK2)
                ax.set_ylabel(f"{LAB_NAME[lab]} lab\nshare of runs that reached T90", fontsize=9, color=A.INK)
                ttl = f"{LAB_NAME[lab].capitalize()} lab, against days (to day 365)"
            else:
                ax.set_xlim(gx[0], gx[-1])
                ax.set_xlabel("cumulative direct spend when the result came back, \\$k (opening stock included)",
                              fontsize=8.5, color=A.INK2)
                ttl = (f"{LAB_NAME[lab].capitalize()} lab, against dollars (to the cap, \\${cap[lab] / 1e6:.1f}M; "
                       f"opening stock \\${lo_usd / 1e3:.0f}k or more)")
            ax.set_title(ttl, fontsize=9, color=A.INK, loc="left")
            if j == 1:
                ax.legend(fontsize=8, frameon=False, loc="upper left", bbox_to_anchor=(1.01, 1.0),
                          title="arm (runs that reached\nT90 by day 365)", title_fontsize=8, alignment="left")
    fig.suptitle("PILOT, 8 SEEDS, SIMULATED (PR 606; uncapped: no mineral-burden cap, fault 2). Share of runs that had reached "
                 "T90, the seed's 90 % of the oracle:\nthe first new aluminum alloy whose TRUE utility (not the lab's "
                 "reading) is at or above it, by the day its test result came back and the dollars spent by then",
                 fontsize=9, color=A.INK2, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.955))
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ------------------------------------------------------------------------------------------------- tables
def fmt_days(x):
    return "never" if math.isinf(x) else f"{x:.0f}"


def fmt_k(x):
    return "never" if math.isinf(x) else f"{x / 1e3:.0f}"


def tables(R):
    L = []
    T = R["targets_by_seed"]
    L += ["### The targets, per seed (aluminum; from oracle606.json only)", "",
          "| Seed | Oracle | T85 | **T90** | T95 | T1, best reference (share of the oracle) | T2 (share) "
          "| T90 above T1? |",
          "|---|---|---|---|---|---|---|---|"]
    for s in sorted(T, key=int):
        t = T[s][KEY]
        L.append(f"| {s} | {t['oracle']:.4f} | {t['T85']:.4f} | **{t['T90']:.4f}** | {t['T95']:.4f} | "
                 f"{t['T1']:.4f} ({t['T1'] / t['oracle']:.3f}) | {t['T2']:.4f} ({t['T2'] / t['oracle']:.3f}) | "
                 f"{'yes' if t['T90'] > t['T1'] else '**no**'} |")
    cap = R["caps"][KEY]
    L += ["", f"### Days and dollars to T90, by lab and arm (aluminum, day 365; dollar caps: automated "
          f"${cap['vertical'] / 1e6:.1f}M, conventional ${cap['conventional'] / 1e6:.1f}M)", "",
          "| Lab | Arm | Runs | Reached by day 365 | Restricted mean days [90 % CI] | Median days [90 % CI] | "
          "Restricted mean dollars, $k [90 % CI] | Median dollars, $k [90 % CI] | B, mean (companion) |",
          "|---|---|---|---|---|---|---|---|---|"]
    sm = R["summary"][f"{KEY}|{MAIN}"]
    for lab in LABS:
        for a in ARMS:
            k = f"{lab}|{a}"
            if k not in sm:
                continue
            s = sm[k]
            rd, ru, md, mu = s["rmean_days"], s["rmean_usd"], s["median_days"], s["median_usd"]
            flag = " (censoring dominates)" if s["reached"] <= s["n"] / 4 else ""
            L.append(f"| {LAB_NAME[lab]} | {A.cell(a)} | {s['n']} | {s['reached']}/{s['n']}{flag} | "
                     f"{rd[0]:.0f} [{rd[1]:.0f}, {rd[2]:.0f}] | {fmt_days(md[0])} [{fmt_days(md[1])}, "
                     f"{fmt_days(md[2])}] | {ru[0] / 1e3:.0f} [{ru[1] / 1e3:.0f}, {ru[2] / 1e3:.0f}] | "
                     f"{fmt_k(mu[0])} [{fmt_k(mu[1])}, {fmt_k(mu[2])}] | {s['B'][0]:.3f} |")
    L += ["", "Median: the day (or dollars) by which half the runs had reached T90, where the curve crosses 50 %. Its "
          "interval is distribution-free, from order statistics (8 runs: the 2nd and 7th, 93 % coverage; 7 runs: the "
          "1st and 7th, 98 %). \"never\": not reached by day 365. Restricted means: 90 % t-intervals, which can "
          "pass the horizon or the cap.", ""]
    # noise and power
    N = R["noise"][f"{KEY}|{MAIN}"]
    L += ["### Paired sd and the smallest difference detectable at 80 % power (aluminum, T90, day 365)", "",
          "Unadjusted: two-sided 5 %. Main: Bonferroni over the 7 main comparisons at a 10 % family-wise level "
          "(1.43 % each). Proposed: over the 13 primary tests (days for all seven comparisons, dollars for the six "
          "within a lab; 0.77 % each). Holm is never less powerful.", "",
          "| Measure | Scope | Paired sd | Pairs (with no difference at all) | 8 seeds | 16: unadj. / 7 / 13 | "
          "24: unadj. / 7 / 13 | 32: unadj. / 7 / 13 |", "|---|---|---|---|---|---|---|---|"]
    unit = {"days_s": ("days to T90", lambda x: f"{x:.0f} d"),
            "usd_s": ("dollars to T90", lambda x: f"${x / 1e3:.0f}k"),
            "reached": ("reached T90 (0/1)", lambda x: f"{100 * x:.0f} pp"),
            "B": ("B (companion)", lambda x: f"{x:.3f}")}
    for meas, (nm, f) in unit.items():
        for scope in ("automated", "conventional", "lab against lab"):
            x = N[f"{meas}|{scope}"]
            pz = f"{x['pairs']} ({x.get('pairs_no_difference', 0)})" if scope != "lab against lab" else "1 (gpbo7)"
            L.append(f"| {nm} | {scope} | {f(x['sd'])} | {pz} | {f(x['detect'][8])} | " + " | ".join(
                f"{f(x['detect'][n])} / {f(x['detect_main'][n])} / {f(x['detect_both'][n])}" for n in SEEDS[1:]) + " |")
    L += ["", "Dollars in the lab-against-lab row use the common cap ($"
          f"{max(cap.values()) / 1e6:.1f}M) and are exploratory in the proposal.", ""]
    # observed comparisons
    L += ["### The pilot's paired differences (a minus b, 8 seeds unless stated, 90 % t-interval; aluminum, T90)", "",
          "Seeds: how many paired seeds a two-sided t-test needs for 80 % power against the pilot's own mean "
          "difference "
          "with that pair's own sd (in brackets after each interval), unadjusted / over 7 / over 13. For scale only: 8 "
          "seeds make both the mean and the sd rough. Equivalence: the margin a paired TOST at 90 % would establish "
          "with 80 % power at 32 seeds if the true difference were 0, with that pair's sd.", "",
          "| Comparison | Lab | a minus b | Days [90 % CI] (sd) | Seeds | Equivalence at 32 seeds "
          "| Dollars, $k [90 % CI] (sd) | "
          "Seeds | Reached (pp) | B [90 % CI] (sd) | Seeds (B) |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]

    def sn(x):
        q = [x["seeds_unadj"], x["seeds_main"], x["seeds_both"]]
        return " / ".join("–" if v is None else (">2000" if v >= 2000 else str(v)) for v in q)

    for c in R["comparisons"][f"{KEY}|{MAIN}"]:
        d, u, r, b = c["days_s"], c["usd_s"], c["reached"], c["B"]
        nn = "" if d["n"] == 8 else f" (n {d['n']})"
        L.append(f"| {c['no']} | {LAB_NAME.get(c['lab'], c['lab'])} | `{c['a']}` minus `{c['b']}`{nn} | "
                 f"{d['mean']:+.0f} [{d['lo']:+.0f}, {d['hi']:+.0f}] ({d['sd']:.0f}) | {sn(d)} | "
                 f"±{d['tost32']:.0f} d | "
                 f"{u['mean'] / 1e3:+.0f} [{u['lo'] / 1e3:+.0f}, {u['hi'] / 1e3:+.0f}] ({u['sd'] / 1e3:.0f}) | "
                 f"{sn(u)} | "
                 f"{100 * r['mean']:+.0f} [{100 * r['lo']:+.0f}, {100 * r['hi']:+.0f}] | "
                 f"{b['mean']:+.3f} [{b['lo']:+.3f}, {b['hi']:+.3f}] ({b['sd']:.3f}) | {sn(b)} |")
    L += [""]
    # sensitivity
    L += ["### The other targets (exploratory): share reaching, and the difference detectable at 16 / 32 seeds after "
          "the correction over the 13 primary tests", "",
          "| Target | Lab | Runs reaching by day 365 (all arms) | Arms reaching in at most 2 runs | Days: paired sd | "
          "16 / 32 seeds | Dollars: paired sd | 16 / 32 seeds |", "|---|---|---|---|---|---|---|---|"]
    for tn in TARGETS:
        sm2 = R["summary"][f"{KEY}|{tn}"]
        N2 = R["noise"][f"{KEY}|{tn}"]
        for lab in LABS:
            ks = [k for k in sm2 if k.startswith(lab + "|")]
            nr = sum(sm2[k]["reached"] for k in ks)
            nt = sum(sm2[k]["n"] for k in ks)
            low = [k.split("|")[1] for k in ks if sm2[k]["reached"] <= 2]
            dd, uu = N2[f"days_s|{LAB_NAME[lab]}"], N2[f"usd_s|{LAB_NAME[lab]}"]
            L.append(f"| {tn}{' (main)' if tn == MAIN else ''} | {LAB_NAME[lab]} | {nr}/{nt} | "
                     f"{', '.join(A.cell(a) for a in low) or '–'} | {dd['sd']:.0f} d | "
                     f"{dd['detect_both'][16]:.0f} / {dd['detect_both'][32]:.0f} d | ${uu['sd'] / 1e3:.0f}k | "
                     f"${uu['detect_both'][16] / 1e3:.0f}k / ${uu['detect_both'][32] / 1e3:.0f}k |")
    L += [""]
    # readings check
    rc = R["readings_check"]
    L += ["### Had the lab's own readings been used (aluminum, T90; the trace's observed utility of each test)", "",
          "| Lab | Runs | Same day | Readings earlier (median, max days early) | Readings later | Readings only "
          "(truth never) | Truth only (readings never) | Neither |", "|---|---|---|---|---|---|---|---|"]
    for lab in LABS:
        o = rc[lab]
        e = "" if o["early_days_median"] is None else \
            f" ({o['early_days_median']:.0f}, {o['early_days_max']:.0f})"
        L.append(f"| {LAB_NAME[lab]} | {o['n']} | {o['both_same']} | {o['obs_earlier']}{e} | {o['obs_later']} | "
                 f"{o['obs_only']} | {o['true_only']} | {o['neither']} |")
    L += [""]
    # copper
    L += ["### Copper (exploratory): runs reaching each target by day 365", "",
          "| Lab | Arm | T85 | T90 | T95 | T1 | T2 |", "|---|---|---|---|---|---|---|"]
    for lab in LABS:
        for a in ARMS:
            k = f"{lab}|{a}"
            if k not in R["summary"][f"{CU}|{MAIN}"]:
                continue
            cells = []
            for tn in ("T85", "T90", "T95", "T1", "T2"):
                s = R["summary"][f"{CU}|{tn}"][k]
                cells.append(f"{s['reached']}/{s['n']}")
            L.append(f"| {LAB_NAME[lab]} | {A.cell(a)} | " + " | ".join(cells) + " |")
    return L


# ------------------------------------------------------------------------------------------------- main
def same_day(a, b):
    """Two reach days agree (both None, or within the rows' rounding to 3 decimals)."""
    return (a is None and b is None) or (a is not None and b is not None and abs(a - b) < 0.01)


def clean(o):
    """JSON-safe: tuples to lists, infinities (never reached) and NaN to None, numpy scalars to Python."""
    if isinstance(o, dict):
        return {str(k): clean(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [clean(v) for v in o]
    if isinstance(o, (np.floating, float)):
        return None if not math.isfinite(float(o)) else float(o)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, np.bool_):
        return bool(o)
    return o


def main():
    c0 = time.process_time()
    runs = load()
    for r in runs:                                       # B from the tests equals the row's best_new (4 decimals)
        c = r["camps"][KEY]
        assert abs(max([u for _, _, u, _ in c["tests"]], default=0.0) - c["best_new"]) < 1e-4, r["name"]
    S = score(runs)
    cap = {camp: caps(runs, camp) for camp in (KEY, CU)}
    R = dict(
        rule="The target rule" + __doc__.split("**The target rule**", 1)[1].split("Everything else follows",
                                                                                 1)[0].rstrip(),
        n_runs=len(runs), runs_by_lab={lab: sum(r["lab"] == lab for r in runs) for lab in LABS},
        main=MAIN, targets=list(TARGETS), horizon_days=H, caps=cap,
        caps_lab_against_lab={camp: max(cap[camp].values()) for camp in (KEY, CU)},
        k_main=K_MAIN, k_both=K_BOTH, family_wise=FW,
        targets_by_seed={str(s): {camp: target_values(s, camp) for camp in (KEY, CU)} for s in range(8)},
        year_end_spend={camp: {lab: [float(min(r["camps"][camp]["spent"] for r in runs if r["lab"] == lab)),
                                     float(max(r["camps"][camp]["spent"] for r in runs if r["lab"] == lab))]
                               for lab in LABS} for camp in (KEY, CU)},
        opening_spend={lab: {str(s): float(np.mean([r["camps"][KEY]["day0"] for r in runs
                                                     if r["lab"] == lab and r["seed"] == s])) for s in range(8)}
                       for lab in LABS},
        summary={}, noise={}, comparisons={})
    for camp in (KEY, CU):
        for tn in TARGETS:
            R["summary"][f"{camp}|{tn}"] = summarize(S, camp, tn)
            R["noise"][f"{camp}|{tn}"] = noise(S, camp, tn)
    R["comparisons"][f"{KEY}|{MAIN}"] = comparisons(S)
    R["comparisons"][f"{KEY}|T1"] = comparisons(S, tn="T1")
    R["readings_check"] = readings_check(runs, S)
    # the row's own spend_to_target: which targets it used. Seeds 0-3 have round 7's (``targets7``, the a7 'targets'
    # switch) in oracle606.json's ``old``: the rows' days should be where the tests first cross those
    chk = dict(old_match=0, old_differ=0, new_T1_differ_from_row=0, n=0)
    for r in runs:
        c = r["camps"][KEY]
        chk["n"] += 1
        new_t1 = S[(KEY, "T1")][(r["lab"], r["arm"], r["seed"])]["day"]
        chk["new_T1_differ_from_row"] += int(not same_day(c["row_to_target"].get("T1"), new_t1))
        old = ORACLE[str(r["seed"])][KEY].get("old")
        if old:
            for tn in ("T1", "T2"):
                h = reach(c["tests"], old[tn])
                chk["old_match" if same_day(h and h[0], c["row_to_target"].get(tn)) else "old_differ"] += 1
    chk["note"] = ("the rows' spend_to_target used round 7's targets (targets7), not oracle606.json's: on seeds 0-3, "
                   "whose round 7 targets oracle606.json keeps, the rows' T1 and T2 days are where the tests first "
                   "cross round 7's values; this analysis recomputes every target from the tests")
    R["row_spend_to_target_check"] = chk
    R["runs"] = {f"{lab}_{arm}_s{s}": {tn: {k: x[k] for k in ("target", "reached", "day", "usd", "days_s", "usd_s",
                                                                "usd_s_both")}
                                       for tn in TARGETS for x in [S[(KEY, tn)][(lab, arm, s)]]}
                 for (lab, arm, s) in sorted(S[(KEY, MAIN)])}
    fig_reach(S, cap[KEY], HERE / "fig_target_reach606.png")
    L = tables(R)
    L = [A.UNC_NOTE, ""] + L                              # the pilot's random searches: uncapped (fault 2)
    (HERE / "target_tables606.md").write_text("\n".join(L) + "\n")
    R["cpu_seconds"] = round(time.process_time() - c0, 1)
    (HERE / "target606.json").write_text(json.dumps(clean(R), indent=1))
    print("\n".join(L))
    print(f"\ncpu seconds: {R['cpu_seconds']}")
    return R


if __name__ == "__main__":
    main()
