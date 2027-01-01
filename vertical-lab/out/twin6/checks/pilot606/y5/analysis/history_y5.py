"""PR 606, five years: what the twin's runs so far say about years 2 to 5. Read only; no twin is run.

    cd vertical-lab
    python out/twin6/checks/pilot606/y5/analysis/history_y5.py pilot    # the pilot's year 1 (about 5 CPU-min)
    python out/twin6/checks/pilot606/y5/analysis/history_y5.py grid     # the older five-year grid (about 2 CPU-min)
    python out/twin6/checks/pilot606/y5/analysis/history_y5.py report   # -> history_y5.md
    # each part adds its section to history_y5.json (this folder); run them one at a time

Written on 2027-01-01, after the pilot and stage 0 were seen, and before any five-year run of PR 606 existed.

**1. The pilot's year 1, in quarters** (``../../results/runs/``, 120 runs, the old noise handling, the random searches
without aluminum's mineral-burden cap). For each run and campaign: the new alloys tested in each quarter, the direct
spend (the campaign's ``spend_curve``: stock, consumables, partners and services, the opening stock included) at
each quarter's end, the spend rate in the last quarter (annualized), and the day of each campaign's first model-based
decision (the planner's ``decisions`` counter in ``NAME.mem.jsonl.xz``). Stage 0's full-year runs with the new noise
handling are read the same way for the first decisions (``../../stage0/results/runs/``).

**2. The older five-year grid** (``out/twin6/runs/``): round 6c's ``arms`` (16 seeds, five years: the conventional
lab's ``bofn3``, ``pkgfn3`` and heuristic ``fast``, the automated lab's ``fast``), round 6g's ``g_arms`` (16 seeds,
five years: the conventional lab's ``bofn3``, ``pkgfn3`` and researcher-led ``expert``, the automated lab's
``expert``), ``saas`` (the conventional lab's ``gpbo``, five years) and the decade run (12 seeds, ten years; read to
day 1,826 here). Those rows are an older engine (no round 7 or 8 switches) and older planners, so they describe the
labs (tests and money a year, copper) better than they describe PR 606's planners. For each run and campaign: new
alloys tested and direct spend in each year, the lab's own costs in each year, the best new alloy at each year's end,
and the first day within 5 % and 2 % of that grid's best known alloy (``readouts.within``'s ``oracle_best``:
aluminum 0.8554, copper 0.7572). Then, as a guide to how paired spreads change with the horizon, the paired sd between
planners of the restricted days and dollars to those two targets and of B, at days 365, 730, 1,096 and 1,826.

The truth is read only for scoring (each test's true utility, as the rows store it). Everything is simulated."""
from __future__ import annotations

import glob
import json
import lzma
import math
import pickle
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PILOT = HERE.parents[1]                                   # out/twin6/checks/pilot606
VL = HERE.parents[5]                                      # vertical-lab
GRID = VL / "out" / "twin6" / "runs"
OUT = HERE / "history_y5.json"
sys.path.insert(0, str(VL))                               # rows unpickle against twin/

AL, CU = "flaime_al", "onr_cu"
YEAR_ENDS = (365, 730, 1096, 1461, 1826)                  # ends of years 1 to 5 (days)
HORIZONS = (365, 730, 1096, 1826)                         # the readouts
Q = (0.0, 91.25, 182.5, 273.75, 365.0)                    # the pilot's quarters
ORACLE = json.loads((PILOT / "oracle" / "oracle606.json").read_text())["seeds"]
LAB_NAME = {"vertical": "automated", "conventional": "conventional"}


def _load_out():
    return json.loads(OUT.read_text()) if OUT.exists() else {}


def _save_out(d):
    OUT.write_text(json.dumps(d, indent=1, default=float))


def step_at(curve, day):
    """A cumulative weekly curve [(day, value), ...] at ``day``: the last point at or before it."""
    v = curve[0][1]
    for d, x in curve:
        if d <= day + 1e-9:
            v = x
        else:
            break
    return float(v)


def first_decision(mem_file):
    """{campaign: day of its planner's first model-based decision} from a run's memory log (None: none)."""
    out = {}
    try:
        with lzma.open(mem_file, "rt") as fh:
            for line in fh:
                r = json.loads(line)
                for k, c in (r.get("counts") or {}).items():
                    if k not in out and (c or {}).get("decisions", 0) > 0:
                        out[k] = float(r["day"])
    except (OSError, EOFError):
        return None
    return out


# ------------------------------------------------------------------------------------------------- 1. the pilot
def part_pilot():
    runs = []
    for d in sorted(p for p in (PILOT / "results" / "runs").iterdir() if p.is_dir()):
        name = d.name
        lab, rest = name.split("_", 1)
        arm, s = rest.rsplit("_s", 1)
        with lzma.open(d / f"{name}.row.pkl.xz", "rb") as fh:
            row = pickle.load(fh)
        fd = first_decision(d / f"{name}.mem.jsonl.xz") or {}
        r = dict(name=name, lab=lab, arm=arm, seed=int(s), camps={})
        for camp in (AL, CU):
            c = row["campaigns"][camp]
            new = sorted((x["t_h"] / 24.0, float(x["spent"]), float(x["u"]))
                         for x in c["demonstrated"] if not x.get("ref") and x["t_h"] / 24.0 <= 365.0 + 1e-9)
            sc = [(float(a), float(b)) for a, b in c["spend_curve"]]
            spent = float(c["spent"])
            S = [step_at(sc, q) for q in Q[:-1]] + [spent]
            tq = [sum(1 for t, _, _ in new if Q[i] <= t < Q[i + 1]) for i in range(3)] + \
                 [sum(1 for t, _, _ in new if Q[3] <= t <= 365.0 + 1e-9)]
            o = ORACLE.get(str(r["seed"]), {}).get(camp, {}).get("oracle")
            best = max((u for _, _, u in new), default=0.0)
            r["camps"][camp] = dict(
                tests_q=tq, n_new=len(new), spend_q=[round(x, 2) for x in S], day0=round(S[0], 2),
                rate_q4=round((spent - S[3]) / (365.0 - 273.0) * 365.0, 2),
                rate_h2=round((spent - S[2]) / (365.0 - 182.0) * 365.0, 2),
                first_test=round(new[0][0], 2) if new else None, best=round(best, 4),
                best_share=round(best / o, 4) if o else None, first_decision=fd.get(camp))
        runs.append(r)
        print(name, r["camps"][AL]["tests_q"], r["camps"][AL]["spend_q"][-1], r["camps"][CU]["n_new"],
              r["camps"][CU]["first_decision"], flush=True)
    # stage 0's year-1 runs with the new noise handling: first decisions only (their rows are summarized elsewhere)
    s0 = []
    for d in sorted(p for p in (PILOT / "stage0" / "results" / "runs").iterdir() if p.is_dir()):
        name = d.name
        if "_pn_" in name or "_d" in name.rsplit("_s", 1)[-1] or "scr" in name:
            continue
        lab, rest = name.split("_", 1)
        arm, s = rest.rsplit("_s", 1)
        if not s.isdigit():
            continue
        st = d / f"{name}.status.json"
        fd = first_decision(d / f"{name}.mem.jsonl.xz")
        if fd is None:
            continue
        s0.append(dict(name=name, lab=lab, arm=arm, seed=int(s), first_decision=fd,
                       status=json.loads(st.read_text()) if st.exists() else None))
    out = _load_out()
    out["pilot"] = dict(note="the pilot's 120 runs, year 1 in quarters (old noise handling; random searches uncapped)",
                        quarters=list(Q), runs=runs, summary=summarize_pilot(runs), stage0_first_decisions=s0)
    _save_out(out)


def summarize_pilot(runs):
    S = {}
    for lab in ("vertical", "conventional"):
        for camp in (AL, CU):
            rr = [r["camps"][camp] for r in runs if r["lab"] == lab]
            tq = np.array([x["tests_q"] for x in rr], float)
            sq = np.array([x["spend_q"] for x in rr], float)
            fd = [x["first_decision"] for x in rr if x["first_decision"] is not None]
            model_runs = [r for r in runs if r["lab"] == lab and not r["arm"].startswith("random")]
            fdm = [r["camps"][camp]["first_decision"] for r in model_runs]
            S[f"{lab}|{camp}"] = dict(
                runs=len(rr), tests_q_mean=tq.mean(0).round(1).tolist(), tests_year_mean=float(tq.sum(1).mean()),
                tests_year_range=[float(tq.sum(1).min()), float(tq.sum(1).max())],
                spend_q_mean=sq.mean(0).round(0).tolist(), spend_365_max=float(sq[:, -1].max()),
                spend_365_min=float(sq[:, -1].min()),
                spend_365_max_run=[r["name"] for r in runs if r["lab"] == lab][int(np.argmax(sq[:, -1]))],
                day0_max=float(sq[:, 0].max()), day0_mean=float(sq[:, 0].mean()),
                rate_q4_max=float(max(x["rate_q4"] for x in rr)), rate_q4_mean=float(np.mean([x["rate_q4"] for x in rr])),
                rate_h2_max=float(max(x["rate_h2"] for x in rr)), rate_h2_mean=float(np.mean([x["rate_h2"] for x in rr])),
                model_runs=len(model_runs),
                model_runs_with_decision=sum(1 for x in fdm if x is not None),
                first_decision_median=float(np.median(fd)) if fd else None,
                first_decision_range=[float(min(fd)), float(max(fd))] if fd else None,
                n_new_mean=float(np.mean([x["n_new"] for x in rr])),
                runs_with_no_new=sum(1 for x in rr if x["n_new"] == 0),
                best_share_max=max((x["best_share"] or 0.0) for x in rr))
    return S


# ------------------------------------------------------------------------------------------------- 2. the older grid
GRID_SETS = (("arms", "r6c grid (arms)"), ("g_arms", "r6g 2x2 (g_arms)"), ("saas", "SAAS comparison (saas)"),
             ("decade", "decade run (decade)"))


def part_grid():
    rows = []
    for exp, _ in GRID_SETS:
        for f in sorted(glob.glob(str(GRID / f"{exp}.slice-*.jsonl"))):
            with open(f) as fh:
                for line in fh:
                    r = json.loads(line)
                    rows.append(extract(exp, r, Path(f).name))
                    del r
        print(exp, sum(1 for x in rows if x["exp"] == exp), flush=True)
    out = _load_out()
    out["grid"] = dict(note="the older five-year grid, read to day 1,826 (older engine and planners)",
                       year_ends=list(YEAR_ENDS), runs=rows, summary=summarize_grid(rows), spreads=spreads(rows))
    _save_out(out)


def extract(exp, r, fname):
    cfg = r["cfg"]
    x = dict(exp=exp, file=fname, lab=cfg["lab"], policy=cfg["policy"], seed=int(cfg["seed"]), days=int(cfg["days"]),
             r6g=bool((cfg.get("opts") or {}).get("r6g")), camps={})
    sp = r["r6"]["spend"]
    lab_curve = {k: list(zip(sp["days"], v)) for k, v in sp["lab"].items()}
    x["lab_cost"] = {k: [round(step_at(c, b), 2) for b in (0,) + YEAR_ENDS] for k, c in lab_curve.items()}
    for camp in (AL, CU):
        c = r["campaigns"][camp]
        ob = (r.get("readouts", {}).get("within", {}).get(camp) or {}).get("oracle_best")
        new = sorted((float(d["t_h"]) / 24.0, float(d["spent"]), float(d["u"]), int(d["design"]))
                     for d in c["demonstrated"] if not d.get("ref"))
        sc = [(float(a), float(b)) for a, b in c["spend_curve"]]
        ends = (0,) + YEAR_ENDS
        tests_y, alloys_y, seen = [], [], set()
        for i in range(5):
            a, b = ends[i], ends[i + 1]
            ts = [t for t in new if a <= t[0] < b]
            tests_y.append(len(ts))
            nd = {t[3] for t in ts} - seen
            alloys_y.append(len(nd))
            seen |= {t[3] for t in ts}
        spend = [round(step_at(sc, b), 2) for b in ends]
        best = [round(max((t[2] for t in new if t[0] <= b + 1e-9), default=0.0), 4) for b in YEAR_ENDS]
        reach = {}
        for tag, f in (("W5", 0.95), ("W2", 0.98)):
            h = next(((t[0], t[1]) for t in new if ob and t[2] >= f * ob - 1e-12), None)
            reach[tag] = None if h is None else [round(h[0], 3), round(h[1], 2)]
        cats = {}
        for H in ("730", "1096", "1826"):
            at = r.get("readouts", {}).get("at", {}).get(H)
            if at:
                cc = at["campaigns"][camp]
                cats[H] = dict(spend=cc["spend"], metal_left_usd=cc.get("metal_left_usd"),
                               cons_left_usd=cc.get("cons_left_usd"), n_new_alloys=cc.get("n_new_alloys"),
                               best_new=cc.get("best_new"), think_h=cc.get("think_h"))
        x["camps"][camp] = dict(oracle_best=ob, tests_y=tests_y, alloys_y=alloys_y, spend=spend, best=best,
                                reach=reach, readouts=cats)
    return x


def summarize_grid(rows):
    """Per experiment, lab and planner: means over seeds of tests, new alloys and direct spend in each year, the
    lab's own costs in each year, the best at each year's end, and how many runs were within 5 % and 2 % by then."""
    S = {}
    keys = sorted({(x["exp"], x["lab"], x["policy"]) for x in rows})
    for exp, lab, pol in keys:
        rr = [x for x in rows if (x["exp"], x["lab"], x["policy"]) == (exp, lab, pol)]
        e = dict(runs=len(rr), seeds=sorted(x["seed"] for x in rr))
        for camp in (AL, CU):
            T = np.array([x["camps"][camp]["tests_y"] for x in rr], float)
            A = np.array([x["camps"][camp]["alloys_y"] for x in rr], float)
            Sp = np.array([x["camps"][camp]["spend"] for x in rr], float)
            Bt = np.array([x["camps"][camp]["best"] for x in rr], float)
            per_year = np.diff(Sp, axis=1)                       # year 1 after day 0 (the opening stock is day0)
            e[camp] = dict(tests_y=T.mean(0).round(1).tolist(), alloys_y=A.mean(0).round(1).tolist(),
                           spend_y=per_year.mean(0).round(0).tolist(), spend_y_max=per_year.max(0).round(0).tolist(),
                           spend_cum_max=Sp[:, 1:].max(0).round(0).tolist(), day0=float(Sp[:, 0].mean()),
                           best=Bt.mean(0).round(4).tolist(),
                           within={tag: [int(sum(1 for x in rr if x["camps"][camp]["reach"][tag] is not None
                                                 and x["camps"][camp]["reach"][tag][0] <= b + 1e-9))
                                         for b in YEAR_ENDS] for tag in ("W5", "W2")})
        L = {k: np.diff(np.array([x["lab_cost"][k] for x in rr], float), axis=1).mean(0).round(0).tolist()
             for k in rr[0]["lab_cost"]}
        e["lab_cost_y"] = L
        S[f"{exp}|{lab}|{pol}"] = e
    return S


# the pairs: planners run on the same engine with the same seeds (round 6g's switches leave the heuristic and the
# funnel event for event as round 6c ran them, notes/twin_round6.md 18.5, so `expert` pairs with `fast`)
PAIRS = {
    "conventional": [(("g_arms", "bofn3"), ("g_arms", "expert")), (("g_arms", "bofn3"), ("g_arms", "pkgfn3")),
                     (("g_arms", "expert"), ("g_arms", "pkgfn3")), (("arms", "bofn3"), ("arms", "fast")),
                     (("arms", "bofn3"), ("arms", "pkgfn3")), (("arms", "fast"), ("arms", "pkgfn3")),
                     (("g_arms", "expert"), ("arms", "fast"))],
    "automated": [(("g_arms", "expert"), ("arms", "fast"))],
    "lab against lab": [(("g_arms", "expert", "vertical"), ("g_arms", "expert", "conventional")),
                        (("arms", "fast", "vertical"), ("arms", "fast", "conventional"))],
}


def spreads(rows):
    """Paired sd (root mean square over the pairs) of the restricted days and dollars to W5 and W2 and of B, aluminum,
    at each readout. The dollar cap at a horizon is the largest direct spend by then among the lab's runs here, every
    planner pooled, rounded up to the next $0.1M (year 1's rule); lab against lab uses the larger of the two."""
    idx = {}
    for x in rows:
        if x["exp"] in ("arms", "g_arms"):
            idx[(x["exp"], x["policy"], x["lab"], x["seed"])] = x
    caps = {}
    for lab in ("vertical", "conventional"):
        for i, H in enumerate(HORIZONS):
            j = YEAR_ENDS.index(H) + 1
            m = max(x["camps"][AL]["spend"][j] for x in rows if x["lab"] == lab and x["exp"] in ("arms", "g_arms"))
            caps[(lab, H)] = math.ceil(m / 1e5) * 1e5

    def meas(x, H, lab_cap):
        c = x["camps"][AL]
        j = YEAR_ENDS.index(H)
        out = dict(B=c["best"][j])
        for tag in ("W5", "W2"):
            h = c["reach"][tag]
            hit = h is not None and h[0] <= H + 1e-9
            out[f"days_{tag}"] = min(h[0], H) if hit else float(H)
            out[f"usd_{tag}"] = min(h[1], lab_cap) if hit else lab_cap
            out[f"hit_{tag}"] = 1.0 if hit else 0.0
        return out

    res = {}
    for group, prs in PAIRS.items():
        res[group] = {}
        for H in HORIZONS:
            sds, ns, means = {}, [], {}
            for a, b in prs:
                la = a[2] if len(a) > 2 else ("vertical" if group == "automated" else "conventional")
                lb = b[2] if len(b) > 2 else la
                cap = max(caps[(la, H)], caps[(lb, H)])
                seeds = sorted({s for (e, p, l, s) in idx if (e, p, l) == (a[0], a[1], la)} &
                               {s for (e, p, l, s) in idx if (e, p, l) == (b[0], b[1], lb)})
                if len(seeds) < 3:
                    continue
                ns.append(len(seeds))
                for m in ("B", "days_W5", "days_W2", "usd_W5", "usd_W2", "hit_W5", "hit_W2"):
                    d = [meas(idx[(a[0], a[1], la, s)], H, cap)[m] - meas(idx[(b[0], b[1], lb, s)], H, cap)[m]
                         for s in seeds]
                    sds.setdefault(m, []).append(float(np.std(d, ddof=1)))
                    means.setdefault(m, []).append(float(np.mean(d)))
            res[group][str(H)] = dict(
                pairs=len(ns), seeds=ns, caps={lab: caps[(lab, H)] for lab in ("vertical", "conventional")},
                sd={m: float(np.sqrt(np.mean(np.square(v)))) for m, v in sds.items()},
                sd_each={m: [round(s, 4) for s in v] for m, v in sds.items()},
                mean_each={m: [round(s, 4) for s in v] for m, v in means.items()})
    return res


# ------------------------------------------------------------------------------------------------- report
def f0(x):
    return "–" if x is None else f"{x:,.0f}"


def report():
    d = _load_out()
    L = ["# What the twin's runs so far say about years 2 to 5 (generated; simulated)", "",
         "Written by [`history_y5.py`](history_y5.py) from the pilot's 120 one-year runs and the older five-year "
         "grid in `out/twin6/runs/`. Read only; no twin was run. Everything is simulated.", ""]
    P = d.get("pilot")
    if P:
        L += ["## 1. The pilot's year 1, in quarters (all methods pooled; old noise handling)", "",
              "| Lab | Campaign | Runs | Tests of new alloys per quarter (mean) | In the year: mean [range] | Direct spend "
              "at day 0 / 91 / 182 / 273 / 365, $k (mean) | Largest by day 365, $k (run) | Spend rate in the last "
              "quarter, $k a year: mean / largest | Model runs with a first model decision by day 365 | First "
              "decision: median [range], day |", "|---|---|---|---|---|---|---|---|---|---|"]
        for k, s in P["summary"].items():
            lab, camp = k.split("|")
            L.append(f"| {LAB_NAME[lab]} | {camp} | {s['runs']} | {' / '.join(f'{x:.1f}' for x in s['tests_q_mean'])} | "
                     f"{s['tests_year_mean']:.1f} [{s['tests_year_range'][0]:.0f}, {s['tests_year_range'][1]:.0f}] | "
                     f"{' / '.join(f0(x / 1e3) for x in s['spend_q_mean'])} | {s['spend_365_max'] / 1e3:,.0f} "
                     f"(`{s['spend_365_max_run']}`) | {s['rate_q4_mean'] / 1e3:,.0f} / {s['rate_q4_max'] / 1e3:,.0f} | "
                     f"{s['model_runs_with_decision']} of {s['model_runs']} | "
                     + (f"{s['first_decision_median']:.0f} [{s['first_decision_range'][0]:.0f}, "
                        f"{s['first_decision_range'][1]:.0f}]" if s["first_decision_median"] is not None else "none")
                     + " |")
        L += ["", "Model runs: every method but the two random searches. A first model decision is the planner's "
              "`decisions` counter leaving 0 (`NAME.mem.jsonl.xz`).", ""]
        s0 = P.get("stage0_first_decisions") or []
        if s0:
            L += ["Stage 0's year-1 runs with the new noise handling, first model decision by campaign (day):", ""]
            for x in s0:
                if x["lab"] == "vertical" and (x.get("status") or {}).get("day", 365) >= 365:
                    L.append(f"- `{x['name']}`: " + (", ".join(f"{k} {v:.0f}" for k, v in x["first_decision"].items())
                                                     or "no `decisions` counter (not a model-based planner)"))
            L.append("")
    G = d.get("grid")
    if G:
        L += ["## 2. The older five-year grid, year by year (older engine and planners)", "",
              "Means over seeds. Years run from day 0 to 365, 365 to 730, 730 to 1,096, 1,096 to 1,461 and 1,461 to "
              "1,826. Direct spend is the campaign's ledger (stock, consumables, partners and services; the scale-up "
              "stages are a line of their own, outside it): first what was spent on day 0 (the opening stock), "
              "then each year after it. The largest "
              "cumulative spend includes day 0. Tests: tests of new alloys (a repeat counts). Lab: the lab's own "
              "capital, facility and labour in each year, outside the benchmark's dollars.", "",
              "| Set | Lab | Planner | Runs | Aluminum: tests, years 1–5 | Aluminum: direct spend, $k, day 0; "
              "years 1–5 | Largest cumulative by day 730 / 1,096 / 1,826, $k | Aluminum: best at each year's end | "
              "Within 5 % / 2 % of the best known by year 5 | Copper: tests, years 1–5 | Copper: direct "
              "spend, $k, day 0; years 1–5 | Copper: best at each year's end | Lab: facility + labour, $k a year (years "
              "1–5) |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        for k, e in G["summary"].items():
            exp, lab, pol = k.split("|")
            a, c = e[AL], e[CU]
            fl = [x + y for x, y in zip(e["lab_cost_y"]["facility"], e["lab_cost_y"]["labour"])]
            L.append(f"| {exp} | {LAB_NAME[lab]} | `{pol}` | {e['runs']} | "
                     f"{' / '.join(f'{x:.0f}' for x in a['tests_y'])} | "
                     f"{f0(a['day0'] / 1e3)}; {' / '.join(f0(x / 1e3) for x in a['spend_y'])} | "
                     f"{' / '.join(f0(a['spend_cum_max'][i] / 1e3) for i in (1, 2, 4))} | "
                     f"{' / '.join(f'{x:.3f}' for x in a['best'])} | "
                     f"{a['within']['W5'][-1]} / {a['within']['W2'][-1]} of {e['runs']} | "
                     f"{' / '.join(f'{x:.0f}' for x in c['tests_y'])} | "
                     f"{f0(c['day0'] / 1e3)}; {' / '.join(f0(x / 1e3) for x in c['spend_y'])} | "
                     f"{' / '.join(f'{x:.3f}' for x in c['best'])} | {' / '.join(f0(x / 1e3) for x in fl)} |")
        L += ["", "### How the paired spread changed with the horizon (aluminum; a guide, older planners)", "",
              "Root mean square over the pairs of the sd over seeds of the paired difference. W5 and W2: within 5 % "
              "and 2 % of the grid's best known alloy (0.8554), about PR 606's T91 and T94 on the pilot's seeds. "
              "Misses score the horizon and the lab's cap at it (below). The conventional pairs are the three "
              "planners of each set and `expert` against `fast`; the automated pair is `expert` against `fast`; lab "
              "against lab is each heuristic in the two labs.", "",
              "| Pairs | Day | Pairs (seeds) | Cap, $k (automated / conventional) | B | Days to W5 | Days to W2 | "
              "Dollars to W5, $k | Dollars to W2, $k | Reached W5 (0/1) |", "|---|---|---|---|---|---|---|---|---|---|"]
        for grp, byH in G["spreads"].items():
            for H, v in byH.items():
                sd = v["sd"]
                L.append(f"| {grp} | {H} | {v['pairs']} ({', '.join(str(n) for n in v['seeds'])}) | "
                         f"{v['caps']['vertical'] / 1e3:,.0f} / {v['caps']['conventional'] / 1e3:,.0f} | "
                         f"{sd.get('B', float('nan')):.3f} | {sd.get('days_W5', float('nan')):.0f} | "
                         f"{sd.get('days_W2', float('nan')):.0f} | {sd.get('usd_W5', float('nan')) / 1e3:,.0f} | "
                         f"{sd.get('usd_W2', float('nan')) / 1e3:,.0f} | {sd.get('hit_W5', float('nan')):.2f} |")
        L.append("")
    (HERE / "history_y5.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "report"
    {"pilot": part_pilot, "grid": part_grid, "report": report}[what]()
