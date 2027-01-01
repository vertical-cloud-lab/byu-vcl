"""Five years (PR 606, 2027-01-01): each run's CPU to days 365, 730, 1,096 and 1,826, and its wall time on a hosted
runner, an ORC CPU node and an ORC GPU. Writes ``costs_y5.json`` (read by stage2/jobs_s2.py: prices, stop rule 7) and
``costs_y5.md``. Everything is simulated; every figure past day 365 is **projected**.

    cd vertical-lab
    python out/twin6/checks/pilot606/y5/cost/project_y5.py

**What is measured.** Year 1: each method's price (plan/costs_s0.json: stage 0's hosted runs, the full-year checks, or
an estimate where its basis says so). The end of year 1, per lab and method, from stage 0's runs
(stage0/results/runs, hosted cores, one thread): CPU a simulated day over days 300-365 (the runs' timing segments),
decisions a day, the aluminum campaign's tests at day 365 and their pace over the last quarter. Where the time of one
decision goes at 500, 1,500 and 4,500 rows (y5/prof/results: pruning, candidates on the speed cuts' path, fits and
NUTS; a loaded 4-vCPU machine, so deflated by ``LOAD``, fitted to stage 0's late-year CPU of ``gpbo7``).

**What is projected.** Rows past day 365 grow at the last quarter's pace. A day's CPU is the lab's own (the planners
without models) plus, per decision, the prunings (two a pick for qLogNEI, one for qLogEI, three picks), the
candidates (about 6,000 a decision) and the fits (a refit each time a model's rows grow by 10 %, porosity 5 %, each on
at most ``FIT_MAX`` rows, the labeled approximation; y5/README.md), each scaled from the profiles by power laws in the
rows. The network planners (``bofn7``, ``bofn7_noreuse``, ``pkgfn3_ga``) and ``random_filtered`` are scaled from stage 0
alone. ``lo`` and ``hi`` bracket the exponents, the pace, the decision rate and the deflation. Wall times: a hosted run
has one core and 4.5-hour links; an ORC node speeds the parts that grow with the rows by threads (``ORC_EFF`` a thread,
projected); a GPU (not ported: the planners run on CPU) by ``GPU_X`` on the same parts (projected only).

**The lab's own protocol** (the review of 2027-01-01, finding 4). Every method's lab runs confirm606's recommendation
rules every 30 days from day 395 and on each readout day, and its repeats before each readout: 51 recommendation days
and 6 repeat days in years 2-5, each fitting every quantity's GP afresh on all the lab's rows (fitcap606 caps these fits
too when ``fit_max`` is on). Stage 0 measured 65 s a recommendation day at about 500 rows (hosted core); one such fit's
CPU at 550-2,000 rows exact and 550-4,000 with ``fit_max=1000`` is measured in ``protofit_y5.jsonl``
(``protofit_y5.py``), and a protocol day is stage 0's scaled by that law. ``BASE`` (the lab's own CPU a day at the end
of year 1) already holds the protocol at year 1's sizes, which is taken out of it first.

**No MAP cut** (2027-01-01: every run has ``fast_map=0``). The MAP lists (``gpbo7``, ``gpbo7_score``) score their
candidates on BoTorch's own path, whose cost a candidate grows as about the rows squared: ``BT_MAP`` below, calibrated on
the campaign's own pair (y5/checks/local/cut_gpbo7: automated ``gpbo7`` seed 0 to day 365 with and without the cut,
41.3 s against 2.8 s of planner time a decision at 400-460 porosity rows, exponent 2.1 over 250-460 rows) and checked
at 900 rows (y5/mem/runs/map900_botorch: 0.0306 s a candidate, 6,000 candidates 184 s, where the pair's law gives
43 x 2^2.1 = 184 s). Above 900 rows the exponent is the profiles' (lean_map_500 to lean_map_1500, 1.84) at the low end
and 2.2 at the high end; ORC's timing test measures it at 2,500 and 4,500 rows before the runs depend on it. The fully
Bayesian lists keep stage 0's cut (``fast=1``: exact to floating point, y5/README.md section 3).

**Two branches.** ``cpu_h``/``cpu_h_hi`` with every fit on at most ``FIT_MAX`` = 1,000 rows (the labeled approximation,
if approx1 passes), and ``cpu_h_exact``/``cpu_h_hi_exact`` with every fit on all rows (if approx1 finds harm); the
protocol's share of each is ``proto_h``. stage2/jobs_s2.py prices runs (stop rule 7) by the branch the dispatch is on.
"""
from __future__ import annotations

import glob
import json
import lzma
import math
import os
import statistics as st
from pathlib import Path

HERE = Path(__file__).resolve().parent
PILOT = HERE.parents[1]
S0RUNS = PILOT / "stage0" / "results" / "runs"
PROF = PILOT / "y5" / "prof" / "results"

READOUTS = (365, 730, 1096, 1826)
FIT_MAX = 1000
LABS = ("vertical", "conventional")
TWIN12 = ("random_uniform", "random_filtered", "tiered", "expert", "gpbo7", "gpbo7_cal", "gpbo7_score", "gpbo7_ei",
          "saasbo7", "bofn7", "bofn7_noreuse", "pkgfn3_ga")
NO_MODEL = ("random_uniform", "tiered", "expert")
NET = ("bofn7", "bofn7_noreuse", "pkgfn3_ga")
QLOGEI = ("gpbo7_ei", "gpbo7_score")               # one pruning a pick (the pending points'), no baseline's
PICKS = 3
CANDS = 6000                                       # candidates a decision (stage 0: 5,977-6,161 for the gpbo7 family)
LINK_H, LINK_OVER_H = 4.5, 0.6                     # a hosted link's running hours, and its set-up, saves and gap
ORC_EFF = (0.45, 0.6)                              # a thread's share of a core on the n^2 and n^3 work (hi, lo)
GPU_X = (8.0, 25.0)                                # a GPU against one core on that work, double precision (hi, lo)


def _json(p):
    return json.loads(Path(p).read_text())


def _stage0():
    """Per (lab, policy): late-year CPU a day (days 300-365), decisions a day, tests at day 365 and their pace (days
    273.75-365), from stage 0's runs with the new noise handling."""
    out = {}
    for p in sorted(glob.glob(str(S0RUNS / "*_s[0-9]*" / "*.trace_tested.json.xz"))):
        name = os.path.basename(os.path.dirname(p))
        if "_pn_" in name:
            continue
        T = json.loads(lzma.open(p, "rt").read())
        lab, rest = name.split("_", 1)
        pol = rest.rsplit("_s", 1)[0]
        seg = T["timing"].get("segments") or []
        cpu, days = 0.0, 0.0
        for s in seg:
            a, b = max(300.0, s["from_day"]), min(365.0, s["to_day"])
            if b > a and s["to_day"] > s["from_day"]:
                share = (b - a) / (s["to_day"] - s["from_day"])
                cpu += s["cpu_seconds"] * share
                days += b - a
        if days < 30:
            continue
        ts = sorted(t["t_d"] for d in T["campaigns"]["flaime_al"]["designs"] for t in d.get("tests", []))
        dec = sum((T["campaigns"][c]["counts"] or {}).get("decisions", 0) for c in ("flaime_al", "onr_cu"))
        out.setdefault((lab, pol), []).append(dict(
            cpu_day=cpu / days, n365=len(ts), pace=sum(1 for t in ts if t > 273.75) / (365 - 273.75),
            dec_year=dec, cpus=sorted({s["cpu"] for s in seg})))
    return out


def _prof():
    """The profiles' components at each size (loaded-machine CPU seconds)."""
    P = {}
    for f in sorted(PROF.glob("*.json")):
        try:
            d = _json(f)
        except Exception:
            continue
        P[f.stem] = d
    return P


def _pow(points, n):
    """Log-log interpolation through (n_i, y_i), extrapolated with the last segment's exponent."""
    pts = sorted(points)
    if len(pts) == 1:
        return pts[0][1]
    for (n0, y0), (n1, y1) in zip(pts, pts[1:]):
        if n <= n1 or (n1, y1) == pts[-1]:
            e = math.log(y1 / y0) / math.log(n1 / n0)
            return y0 * (n / n0) ** e
    return pts[-1][1]


def components(P):
    """Per-unit costs on a loaded machine: MAP pruning by the points it prunes, a candidate on the speed cuts' path (MAP
    and ensemble lists), MAP and NUTS fits by rows, with their measured points; missing sizes fall back to exponents."""
    C = {}
    pr = [(493, 1.567), (443, 1.333)]                  # lean_map_500 (BoTorch's pruning, MAP lists)
    for k in ("map_acq_1500", "map_pprof_1500", "map_acq_4500"):
        for x in (P.get(k) or {}).get("prunes") or []:
            pr.append((x["n_in"], x["s"]))
    byn = {}
    for n, s in pr:
        byn.setdefault(n, []).append(s)
    C["prune_map"] = sorted((n, st.mean(v)) for n, v in byn.items())
    # the fully Bayesian list's pruning (prune606, lean), against the MAP one at the same size: lean_cal_500
    lc = (P.get("lean_cal_500") or {}).get("prune606") or {}
    C["fb_prune_x"] = (lc.get("lean_cpu_s", 18.2) / max(lc.get("lean", 2), 1)) / 1.45
    cm = [(500, 0.00068)]                              # fast606 on a MAP list, 500 rows (y5/prof/README.md)
    cf = [(500, (P.get("cal_500") or {}).get("acq_fast_per_cand_s", 0.00488))]
    a45 = P.get("map_acq_4500") or {}
    if a45.get("acq_fast_per_cand_s") and a45.get("fast_engaged"):
        cm.append((4500, a45["acq_fast_per_cand_s"]))
    C["cand_map"] = cm
    C["cand_fb"] = cf
    # the MAP lists' candidates on BoTorch's own path (fast_map=0, 2027-01-01): at BT_MAP["n0"] porosity rows a
    # decision's planner time (fits aside) is BT_MAP["ratio"] times the cut's, measured in the campaign's own pair; the
    # candidates carry the difference (the prunings and the search are the same code in both arms)
    C["bt_map"] = dict(BT_MAP)
    C["cand_exp"] = (math.log(cm[-1][1] / cm[0][1]) / math.log(cm[-1][0] / cm[0][0])) if len(cm) > 1 else 2.0
    def fit4(d):
        """The four models' MAP refits (strength and elongation alike, the crack model's fixed-noise fit, porosity)."""
        if d.get("fit_map_ys_s") is None:
            return None
        return 2 * d["fit_map_ys_s"] + d.get("fit_fixed_crack_s", 0.0) + d.get("fit_map_por_s", d["fit_map_ys_s"])
    f5 = P.get("cal_fitnuts_500") or {}
    C["fit_map_500"] = fit4(f5) or (2 * 17.65 + 39.3 + 20.2)
    C["nuts_500"] = f5.get("nuts_fit_s") or 234.0
    C["nuts_pts"] = [(500, C["nuts_500"])]
    for k, n in (("cal_nuts_1500", 1500), ("cal_nuts_2500", 2500)):
        d = P.get(k) or {}
        if d.get("nuts_fit_s"):
            C["nuts_pts"].append((n, d["nuts_fit_s"]))
    fits = [(500, C["fit_map_500"])]
    for k, n in (("map_fit_2500", 2500), ("map_fit_4500", 4500)):
        f = fit4(P.get(k) or {})
        if f:
            fits.append((n, f))
    C["fit_map_pts"] = fits
    return C


POR_X = 1.13          # porosity rows a test (the largest model: 463 porosity rows at 410 tests, gpbo7_cal seed 0)
LOAD = (1.5, 1.9)     # the profiles' loaded machine against a hosted core (hi, lo): stage 0's hosted gpbo7_cal ran a
#                       decision at about 450 rows in 53 s against about 100 s by the profiles here
NEW_PATH = {"gpbo7": (1.0, 1.0), "gpbo7_score": (1.0, 1.0), "gpbo7_ei": (1.0, 1.0), "gpbo7_cal": (0.9, 0.75),
            "saasbo7": (0.9, 0.75)}
#   the planner's CPU at the anchor on the five-year path against stage 0's (hi, lo): prune606 halves the ensemble
#   lists' pruning (lean_cal_500); the MAP lists run BoTorch's own path as stage 0 did (fast_map=0, 2027-01-01: before,
#   gpbo7 had (0.7, 0.5) for the MAP cut); the qLogEI planners have neither
# the MAP lists on BoTorch's own path (fast_map=0): at n0 porosity rows, a decision's planner time (fits aside) against
# the cut's, in the campaign's own pair (y5/checks/local/cut_gpbo7, decisions at 400-460 porosity rows: 41.3 s against
# 2.8 s); the candidates' exponent in the rows (lo, hi: the profiles' 1.84 from 500 to 1,500 rows, the pair's 2.1 over
# 250-460 rows, which reproduces the 900-row measurement, plus 0.1); gpbo7_score's single model against gpbo7's four
# (lo, hi: a quarter; the year-1 planner ratio on BoTorch's path in y5/checks/local/cut_gpbo7_score, 1,220 s against
# 3,128 s)
BT_MAP = dict(pols=("gpbo7", "gpbo7_score"), n0=430.0, ratio=41.3 / 2.8, exp=(1.84, 2.2),
              score_x=(0.25, 0.39))
# the lab's own protocol (see the module): stage 0's recommendation day (aluminum and copper, hosted core) at about 502
# aluminum rows, the median of 20 in the automated lab's rec.json at 450-650 rows; a repeat day against it (one rule, not
# two: stage 0's repeats at 486-506 rows cost 15-48 s); the protocol's CPU a day inside BASE (days 300-365, stage 0's
# runs without a model: the rec.json's recommendation and repeat CPU over those 65 days)
PROTO_S0 = (502, 65.0)
PROTO_CONF_X = 0.5
PROTO_Y1 = {"vertical": 0.37, "conventional": 0.15}
REC_Y5 = sorted(set(range(395, 1827, 30)) | {730, 1096, 1826})
CONF_OFF = {"vertical": (65, 35), "conventional": (95, 65)}


def _protofit():
    """protofit_y5.jsonl: one protocol fit's CPU s (fit and the posterior at every row) by rows, exact and capped."""
    pts = {"exact": [], "capped": []}
    p = HERE / "protofit_y5.jsonl"
    for line in p.read_text().splitlines() if p.exists() else []:
        if line.strip():
            r = json.loads(line)
            pts["capped" if r["M"] else "exact"].append((r["n"], r["fit_cpu_s"] + r["post_cpu_s"], r["M"]))
    return pts


PF = _protofit()


def proto_events(lab):
    """Protocol days past day 365 and their weight (1 a recommendation day, PROTO_CONF_X a repeat day)."""
    ev = {d: 1.0 for d in REC_Y5}
    for r in READOUTS[1:]:
        for o in CONF_OFF[lab]:
            ev[r - o] = ev.get(r - o, 0.0) + PROTO_CONF_X
    return ev


def proto_s(N, hi):
    """A recommendation day's CPU s (hosted core) at N rows: stage 0's, scaled by one fit's measured law (a power law
    through the exact points at 550 rows or more; 0.25 steeper at the high end), on at most FIT_MAX rows, plus the
    posterior at all N rows (measured with the cap)."""
    ex = [(n, s) for n, s, _ in PF["exact"] if n >= 550]
    if len(ex) >= 2:
        f0, e = _fit_pts(ex, PROTO_S0[0])
    else:
        f0, e = 8.0, 3.0
    e += 0.25 if hi else 0.0
    nf = min(N, FIT_MAX)
    fit = f0 * (nf / PROTO_S0[0]) ** e
    cp = [(n, s) for n, s, m in PF["capped"] if n > m]
    post = 0.0
    if cp:
        nmax, _ = max(cp)
        pmax = [r for r in (json.loads(x) for x in (HERE / "protofit_y5.jsonl").read_text().splitlines() if x.strip())
                if r["M"] and r["n"] == nmax][0]["post_cpu_s"]
        post = pmax * (N / nmax) ** 3 if N > FIT_MAX else 0.0
    return PROTO_S0[1] * (fit + post) / f0 * (1.3 if hi else 1.0)


def _fit_pts(pts, n):
    """A least-squares power law through the points (log-log), at n."""
    if len(pts) == 1:
        return None
    xs = [math.log(a) for a, _ in pts]
    ys = [math.log(b) for _, b in pts]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    e = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    return math.exp(my + e * (math.log(n) - mx)), e


def decision(pol, N, pace_t, dec_day, C, hi):
    """CPU seconds of one decision at N porosity rows on the profiles' (loaded) machine, refits included: the
    prunings, the candidates on the speed cuts' path, the search's own work, and a share of the refits (each on at most
    FIT_MAX rows)."""
    fb = pol in ("gpbo7_cal", "saasbo7")
    pm, e_p = _fit_pts(C["prune_map"], 0.99 * N)
    if hi:
        pm *= (0.99 * N / 1378.0) ** 0.15 if N > 1378 else 1.0
    prunes = PICKS * (1 if pol in QLOGEI else 2)
    if pol == "gpbo7_cal":
        pm *= C["fb_prune_x"]
    elif pol == "saasbo7":
        pm *= C["fb_prune_x"] * (3.2 if hi else 2.5)       # four ensemble blocks against one
    cm = C["cand_map"]
    ce = C["cand_exp"] + (0.2 if hi else 0.0)
    pc = cm[0][1] * (N / cm[0][0]) ** ce
    bt = C.get("bt_map") or BT_MAP
    if pol in bt["pols"]:
        # BoTorch's own path (fast_map=0): the candidates' cost at n0 from the pair's ratio, then the exponent
        n0 = bt["n0"]
        pm0 = _fit_pts(C["prune_map"], 0.99 * n0)[0]
        cut0 = prunes * pm0 + CANDS * cm[0][1] * (n0 / cm[0][0]) ** C["cand_exp"] + 2.9
        pc0 = max(bt["ratio"] * cut0 - prunes * pm0 - 2.9, CANDS * 1e-6) / CANDS
        pc = pc0 * (N / n0) ** bt["exp"][1 if hi else 0]
        if pol == "gpbo7_score":
            pc *= bt["score_x"][1 if hi else 0]
    if fb:
        pc *= C["cand_fb"][0][1] / cm[0][1]                # the ensemble cut against the MAP cut at 500 rows
        if pol == "saasbo7":
            pc *= 4.0 if hi else 3.0
    ga = 2.9
    nf = min(N, FIT_MAX)
    fit4, _ = _fit_pts(C["fit_map_pts"], nf) if len(C["fit_map_pts"]) > 1 else (C["fit_map_500"] * (nf / 500.0) ** 3, 3)
    per_day_fits = pace_t * POR_X / (0.10 * N) * fit4
    nut = (_fit_pts(C["nuts_pts"], nf) or (C["nuts_500"] * (nf / 500.0) ** 3, 3))[0]
    if pol == "gpbo7_cal":
        per_day_fits += pace_t * POR_X / (0.05 * N) * nut
    if pol == "saasbo7":
        per_day_fits = pace_t * POR_X / (0.10 * N) * 4 * 3.0 * nut * (1.3 if hi else 1.0)
    return prunes * pm + CANDS * pc + ga + per_day_fits / max(dec_day, 0.1)


def per_day(lab, pol, n, pace, dec_day, C, S0, hi):
    """CPU seconds (a hosted core) of one simulated day at ``n`` aluminum tests: (the lab's own, the planner's)."""
    base = BASE[lab]
    if pol in NO_MODEL:
        return base, 0.0
    if pol in NET:
        a = ANCHOR[(lab, "bofn7")]
        e = 2.0 if hi else 1.71
        x = {"bofn7": 1.0, "bofn7_noreuse": 0.54, "pkgfn3_ga": 2.0 if hi else 1.0}[pol]
        nf = min(n * POR_X, FIT_MAX) / (a["n"] * POR_X)
        # the network's candidates grow as the rows squared (S samples through every node); its refits are capped
        return base, x * max(a["cpu_day"] - base, 1.0) * (0.85 * (n / a["n"]) ** e + 0.15 * nf ** 3 * a["n"] / n)
    if pol == "random_filtered":
        a = ANCHOR[(lab, "random_filtered")]
        m = max(a["cpu_day"] - base, 0.5)
        post = 0.3 * m * (n / a["n"]) ** 2
        fit = 0.7 * m * (min(n * POR_X, FIT_MAX) / (a["n"] * POR_X)) ** 3 * (a["n"] / n)
        return base, post + fit
    src = pol if (lab, pol) in ANCHOR else ("gpbo7_cal" if pol == "saasbo7" else "gpbo7")
    a = ANCHOR[(lab, src)]
    k = NEW_PATH.get(pol, (1.0, 1.0))[0 if hi else 1]
    if pol == "saasbo7" and src == "gpbo7_cal":
        k *= 4.0 if hi else 2.5                             # costs_s0's estimate: gpbo7_cal x2.5 (x1.6 to x4)
    A = max(a["cpu_day"] - base, 1.0) * k
    d_n = decision(pol, n * POR_X, pace, dec_day, C, hi)
    d_a = decision(pol, a["n"] * POR_X, pace, dec_day, C, hi)
    return base, A * d_n / d_a


BASE = {}
ANCHOR = {}


def project(S0, C, costs1):
    R = {}
    for lab in LABS:
        nm = [x for p in NO_MODEL for x in S0.get((lab, p), [])]
        BASE[lab] = st.mean(x["cpu_day"] for x in nm) if nm else 2.0
        for pol in TWIN12:
            v = S0.get((lab, pol))
            if v:
                ANCHOR[(lab, pol)] = dict(cpu_day=st.mean(x["cpu_day"] for x in v),
                                          n=st.mean(x["n365"] for x in v) - 15 * st.mean(x["pace"] for x in v),
                                          runs=len(v))
    # stage 0 ran no random_uniform: its rows are random_filtered's, an upper bound (the second review of 2027-01-01:
    # a random_uniform check had 16 of the lab's rows at day 190), so its protocol fits are overpriced, not under
    proxy = {"saasbo7": "gpbo7_cal", "bofn7_noreuse": "bofn7", "pkgfn3_ga": "bofn7", "random_uniform": "random_filtered"}
    for lab in LABS:
        for pol in TWIN12:
            src = pol if S0.get((lab, pol)) else proxy.get(pol, "gpbo7")
            v = S0.get((lab, src)) or S0.get((lab, "gpbo7"))
            n365 = st.mean(x["n365"] for x in v)
            pace = st.mean(x["pace"] for x in v)
            pace_hi = max(x["pace"] for x in v)
            decs = [x["dec_year"] for x in S0.get((lab, src if src in ("gpbo7", "gpbo7_cal", "bofn7") else "gpbo7"), v)]
            # decisions a day at the year's end: the last quarter's share of a year's decisions is about a third
            dec_day = st.mean(decs) / 365 * 1.6 if decs else 1.0
            y1 = costs1.get(f"{lab}|{pol}") or {}
            ev = proto_events(lab)
            rec = dict(rows={}, cpu_h={}, cpu_h_hi={}, proto_h={}, proto_h_hi={}, day_cpu_s={}, basis_y1=y1.get("basis"),
                       rows_basis=f"stage 0 `{src}` ({len(v)} run{'s' if len(v) > 1 else ''}): {n365:.0f} tests at "
                                  f"day 365, {pace:.2f} a day over the last quarter")
            for hi in (False, True):
                h = y1.get("run_hi" if hi else "h", 0.2)
                p = pace_hi * 1.1 if hi else pace
                dd = dec_day * (1.3 if hi else 1.0)
                tot = h * 3600.0
                pro = 0.0
                key = "cpu_h_hi" if hi else "cpu_h"
                pkey = "proto_h_hi" if hi else "proto_h"
                rec[key]["365"] = round(h, 2)
                for d in range(366, READOUTS[-1] + 1):
                    n = n365 + p * (d - 365)
                    b, g = per_day(lab, pol, n, p, dd, C, S0, hi)
                    # the protocol: out of the flat base (its year-1 share), in on its own days at this day's rows
                    q = ev.get(d, 0.0) * proto_s(n * POR_X, hi)
                    b = max(b - PROTO_Y1[lab], 0.0)
                    pro += q
                    tot += b + g + q
                    if d in READOUTS:
                        rec[key][str(d)] = round(tot / 3600.0, 2)
                        rec[pkey][str(d)] = round(pro / 3600.0, 2)
                        if not hi:
                            rec["rows"][str(d)] = round(n)
                            rec["day_cpu_s"][str(d)] = round(b + g, 1)
                rec["rows"]["365"] = round(n365)
            rec["wall"] = walls(lab, pol, rec, S0, C)
            R[f"{lab}|{pol}"] = rec
    return R


def walls(lab, pol, rec, S0, C):
    """Wall hours to each readout: hosted (one core, 4.5-hour links), ORC CPU (8 and 16 threads) and ORC GPU (both
    projected), for the mean and the high end."""
    out = {}
    for key in ("cpu_h", "cpu_h_hi"):
        hi = key.endswith("hi")
        y1 = rec[key]["365"]
        row = {}
        for d in READOUTS:
            c = rec[key][str(d)]
            links = math.ceil(c / LINK_H) if c > 0 else 1
            later = max(c - y1, 0.0)
            base_later = BASE[lab] * (d - 365) / 3600.0
            grow = max(later - base_later, 0.0)
            eff = ORC_EFF[0] if hi else ORC_EFF[1]
            gx = GPU_X[0] if hi else GPU_X[1]
            orc = {}
            for t in (8, 16):
                s = max(1.0, eff * t) if pol not in NO_MODEL else 1.0
                orc[t] = y1 / (1.0 if hi else 1.3) + base_later + grow / s
            # year 1 as on the CPU node (the GPU gains little at year 1's sizes); the growth past it at the GPU's rate
            gpu = y1 / (1.0 if hi else 1.3) + base_later + (grow / gx if pol not in NO_MODEL else grow)
            row[str(d)] = dict(hosted_h=round(links * (LINK_H + LINK_OVER_H) if c > LINK_H else c + LINK_OVER_H, 1),
                               hosted_links=links, orc8_h=round(orc[8], 1), orc16_h=round(orc[16], 1),
                               gpu_h=round(gpu, 1))
        out["hi" if hi else "mean"] = row
    return out


def md(R, C, S0):
    L = ["# PR 606, five years: CPU and wall time by method, lab and readout (2027-01-01; simulated, **projected**)", "",
         "Written by `project_y5.py` from stage 0's hosted runs (measured: year 1 and the CPU a day at its end) and the "
         "decision profiles in [`../prof/`](../prof/) (measured at 500, 1,500 and, where done, 2,500 and 4,500 rows). "
         "Everything past day 365 is projected; `hi` is the high end (faster pace, more decisions, steeper exponents, "
         "year 1's high price). One thread on a hosted core. The conventional lab never has more than about 600 rows, "
         "so its projections rest on sizes that were measured.", "",
         "**Components** (loaded machine, CPU s): MAP pruning by points pruned "
         + ", ".join(f"{n:.0f}: {s:.1f}" for n, s in C["prune_map"]) + f"; a candidate on the cut's path, MAP list: "
         + ", ".join(f"{n}: {s:.5f}" for n, s in C["cand_map"]) + f" (exponent {C['cand_exp']:.2f}); ensemble list: "
         + ", ".join(f"{n}: {s:.5f}" for n, s in C["cand_fb"]) + "; a MAP list's candidates on BoTorch's own path "
         f"(fast_map=0, every run since 2027-01-01): {C['bt_map']['ratio']:.2f}x the cut's decision (fits aside) at "
         f"{C['bt_map']['n0']:.0f} porosity rows (the campaign's pair, y5/checks/local/cut_gpbo7), growing as the rows "
         f"to the {C['bt_map']['exp'][0]:.2f} ({C['bt_map']['exp'][1]:.1f} at the high end), gpbo7_score "
         f"x{C['bt_map']['score_x'][0]:.2f} ({C['bt_map']['score_x'][1]:.2f}); the ensemble list's pruning "
         f"x{C['fb_prune_x']:.1f} "
         "a MAP list's at 500 rows (prune606); MAP refit of the four models "
         + ", ".join(f"{n}: {s:.0f}" for n, s in C["fit_map_pts"]) + "; NUTS (porosity, 128 + 128) "
         + ", ".join(f"{n}: {s:.0f}" for n, s in C["nuts_pts"]) + ".", "",
         "| Lab | Method | Rows at 365 / 730 / 1,096 / 1,826 | CPU-h to 365 / 730 / 1,096 / 1,826 (hi) | CPU s a day at 1,826 | "
         "Wall to 1,826, hosted (links) | ORC 16 threads | ORC GPU |", "|---|---|---|---|---|---|---|---|"]
    for k, r in R.items():
        lab, pol = k.split("|")
        rows = " / ".join(f"{r['rows'][str(d)]:,}" for d in READOUTS)
        cpu = " / ".join(f"{r['cpu_h'][str(d)]:,.1f}" for d in READOUTS) + " (" + \
            " / ".join(f"{r['cpu_h_hi'][str(d)]:,.0f}" for d in READOUTS) + ")"
        w = r["wall"]["mean"]["1826"]
        wh = r["wall"]["hi"]["1826"]
        L.append(f"| {lab} | `{pol}` | {rows} | {cpu} | {r['day_cpu_s']['1826']:,.0f} | {w['hosted_h']:,.0f} h "
                 f"({w['hosted_links']}), hi {wh['hosted_h']:,.0f} h | {w['orc16_h']:,.0f} h (hi {wh['orc16_h']:,.0f}) | "
                 f"{w['gpu_h']:,.0f} h (hi {wh['gpu_h']:,.0f}) |")
    L += ["", "## Wall time to each readout", "",
          "Wall hours of one run from day 0 to each readout: **hosted** (one core, 4.5-hour links of a chain, 0.6 h a "
          "link for restoring and saving), **ORC** (16 threads on a CPU node) and **GPU** (ORC, double precision), as "
          "mean (high end). Year 1 on hosted is measured for every method stage 0 ran (its CPU, before this PR's speed "
          "cuts, which only lower it); every other cell is projected. ORC assumes 16 threads run the planner's algebra "
          f"{ORC_EFF[1] * 16:.0f}x ({ORC_EFF[0] * 16:.0f}x at the high end) faster than one, and a GPU {GPU_X[1]:g}x "
          f"({GPU_X[0]:g}x); the timing test in [`../orc/`](../orc/) measures both before any run depends on them. A "
          "hosted run past about 300 hours (some 60 links, a chain's length) is not sensible there; those go to ORC.", "",
          "| Lab | Method | Year 1 (hosted / ORC / GPU) | Year 2 | Year 3 | Year 5 |", "|---|---|---|---|---|---|"]

    def cell(r, d):
        m, h = r["wall"]["mean"][str(d)], r["wall"]["hi"][str(d)]
        return " / ".join(f"{m[k]:,.0f} ({h[k]:,.0f})" for k in ("hosted_h", "orc16_h", "gpu_h"))
    for k, r in R.items():
        lab, pol = k.split("|")
        L.append(f"| {lab} | `{pol}` | " + " | ".join(cell(r, d) for d in READOUTS) + " |")
    ex = [(n, s) for n, s, _ in PF["exact"]]
    cp = [(n, s) for n, s, _ in PF["capped"]]
    L += ["", "## The lab's own protocol, and exact fits", "",
          "Every method's lab fits each quantity's GP afresh on all its rows on 51 recommendation days and 6 repeat days "
          "in years 2-5 (confirm606), the same protocol whatever plans its tests (the review of 2027-01-01, finding 4: "
          "the first projection left these fits out, so stop rule 7 would have halted the methods without a model). "
          f"Stage 0: {PROTO_S0[1]:.0f} s a recommendation day at about {PROTO_S0[0]} rows (hosted core). One such fit, "
          "measured here ([`protofit_y5.jsonl`](protofit_y5.jsonl), one thread, fit and posterior, CPU s): exact "
          + ", ".join(f"{n:,}: {s:.0f}" for n, s in ex) + "; with `fit_max=1000` "
          + ", ".join(f"{n:,}: {s:.0f}" for n, s in cp) + ". A protocol day is stage 0's scaled by the exact points' "
          "power law (0.25 steeper at the high end), on at most 1,000 rows with the cap; a repeat day is half a "
          "recommendation day. The columns before this section are the `fit_max=1000` branch, the labeled "
          "approximation; **exact** is every fit on all its rows, the planner's and the protocol's (if approx1 finds "
          "harm). Protocol CPU-h are included in both.", "",
          "| Lab | Method | Protocol CPU-h to 1,826, `fit_max=1000` (hi) | Protocol, exact (hi) | All CPU-h to 1,826, "
          "`fit_max=1000` (hi) | All, exact (hi) |", "|---|---|---|---|---|---|"]
    for k, r in R.items():
        lab, pol = k.split("|")
        L.append(f"| {lab} | `{pol}` | {r['proto_h']['1826']:,.1f} ({r['proto_h_hi']['1826']:,.0f}) | "
                 f"{r['proto_h_exact']['1826']:,.1f} ({r['proto_h_hi_exact']['1826']:,.0f}) | "
                 f"{r['cpu_h']['1826']:,.1f} ({r['cpu_h_hi']['1826']:,.0f}) | "
                 f"{r['cpu_h_exact']['1826']:,.1f} ({r['cpu_h_hi_exact']['1826']:,.0f}) |")
    return "\n".join(L) + "\n"


def main():
    global FIT_MAX
    S0 = _stage0()
    P = _prof()
    C = components(P)
    costs1 = _json(PILOT / "plan" / "costs_s0.json")["year1"]
    R = project(S0, C, costs1)
    fm, FIT_MAX = FIT_MAX, 10 ** 9                     # the exact branch: every fit on all its rows
    try:
        RX = project(S0, C, costs1)
    finally:
        FIT_MAX = fm
    for k, r in R.items():
        for a in ("cpu_h", "cpu_h_hi", "proto_h", "proto_h_hi"):
            r[a + "_exact"] = RX[k][a]
    out = dict(note="PR 606 five years: CPU-h by readout day (365 measured or priced in stage 0; later days projected) "
                    "and wall hours (hosted, ORC CPU, ORC GPU: projected). Simulated.",
               readouts=list(READOUTS), fit_max=FIT_MAX, components=C, base_cpu_s_day=BASE,
               protocol=dict(s0=PROTO_S0, conf_x=PROTO_CONF_X, in_base_s_day=PROTO_Y1, rec_days=REC_Y5,
                             conf_offsets=CONF_OFF, fit_points=PF),
               anchors={f"{k[0]}|{k[1]}": v for k, v in ANCHOR.items()}, runs=R)
    (HERE / "costs_y5.json").write_text(json.dumps(out, indent=1, default=float))
    (HERE / "costs_y5.md").write_text(md(R, C, S0))
    for k, r in R.items():
        print(f"{k:34s} rows {r['rows']['1826']:>6}  cpu_h " + " ".join(f"{r['cpu_h'][str(d)]:8.1f}" for d in READOUTS)
              + "  hi " + " ".join(f"{r['cpu_h_hi'][str(d)]:8.0f}" for d in READOUTS)
              + f"  proto {r['proto_h']['1826']:6.1f}  exact {r['cpu_h_exact']['1826']:9.0f}"
              + f" (hi {r['cpu_h_hi_exact']['1826']:9.0f}, proto {r['proto_h_exact']['1826']:7.0f})")


if __name__ == "__main__":
    main()
