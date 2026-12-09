"""What the SAAS comparison costs (issue 551): ``python -m twin.opt.saas6 estimate`` -> out/twin6/saas/cost.json and
cost.md, and the run times ``bench6.timings`` gives the SAAS experiments' groups.

A run of an arm costs the engine's own work, plus each of its NUTS fits, plus each acquisition. So, for each lab
and campaign:

* **The fits.** SAASBO runs a fresh chain each time its GP gains a result, so the fits are at n = 4, 5, ... up to the
  results the campaign has by then, and stop at the GP's cap (``gp.Node.max_n``, 600: past it the model is kept as it
  is, ``SaasNode``'s rule and the default GP's alike; ``refresh_past_cap`` prices the other reading). A fit at n
  costs ``t_fit``: JAX's compile seconds (nearly constant: the median of the campaign's timing fits) plus the chain's,
  a power law in n fitted to the timing fits at n >= 50 (``fit_law``). Past the largest n timed, ``low`` extrapolates
  the law and ``high`` grows the chain as n^3 from there (a Cholesky factor per leapfrog step, the term that wins at
  large n). The ORC study's fits at 300-600 replace both.
* **The results** (``results``): when each campaign's results came back in the round 6c GP-BO runs kept in
  out/twin6/saas/runs/ that ran five years, else in round 6c's pilot (out/twin6/checks/r6c: the fast arm, five
  years, two seeds), past a run's days at its last year's rate.
* **The engine** (``engine``): a kept SAASBO run's CPU less its NUTS fits (which holds SAASBO's acquisitions too),
  else a kept GP-BO run's less its GP fits, else the pilot's, by days.
* **Acquisitions**, when the engine's figure lacks them: the record's ``acq_opt`` rows (the median call's CPU seconds,
  the calls a simulated day), else 0.

Everything is simulated.
"""
from __future__ import annotations

import json
import lzma
import math
import statistics as st
import time
from pathlib import Path

import numpy as np

from twin.opt import saas6 as S

VL = S.VL
D = {"flaime_al": 23, "onr_cu": 14}
CAP = 600                                   # gp.Node.max_n: the GP-BO arms' cap
YEAR = 365.25
HORIZONS = {"2y": 730, "5y": 1826, "10y": 3652}
LABS = ("vertical", "conventional")
SEEDS = 12
WAVE_H = 5.2                                # hours of runs a GitHub-hosted job gives a wave (ci/twin-slices.yml)


# ------------------------------------------------------------------------------------------------- a fit's cost
def fit_law(rows, key: str, source: str = "runner") -> dict:
    """``t_fit(n)`` for a campaign from the record's timing fits made at ``source`` (CPU seconds, one CPU)."""
    b = [r for r in rows if r["event"] == "bench_fit" and r.get("model", "saas_nuts") == "saas_nuts" and "nuts" in r
         and r["campaign"] == key and r.get("source") == source
         and r.get("defaults", True) and r["hw"].get("cpus_allowed") == 1 and not r["sw"].get("jax_x64")]
    if not b:
        return {}
    comp = st.median(r["nuts"]["compile_s"] for r in b)
    pts = sorted((r["n"], max(r["cpu_s"] - r["nuts"]["compile_s"], 1e-3)) for r in b)
    fit = [(n, c) for n, c in pts if n >= 50] or pts
    if len(fit) >= 2:
        A = np.vstack([np.ones(len(fit)), np.log([n for n, _ in fit])]).T
        a, p = np.linalg.lstsq(A, np.log([c for _, c in fit]), rcond=None)[0]
    else:
        a, p = math.log(fit[0][1]) - 2 * math.log(fit[0][0]), 2.0
    return dict(d=b[0]["d"], cpu=b[0]["hw"]["cpu"], compile_s=round(comp, 2), log_a=float(a), power=round(float(p), 3),
                n_max=max(n for n, _ in pts), points=[dict(n=n, chain_cpu_s=round(c, 2)) for n, c in pts],
                source=source)


def t_fit(law: dict, n: float, bound: str = "low") -> float:
    """CPU seconds of one fit at n: compile plus the chain (the power law; past the largest n measured, ``high`` grows
    the chain as n^3 from there)."""
    n = float(n)
    chain = math.exp(law["log_a"]) * n ** law["power"]
    if bound == "high" and n > law["n_max"]:
        chain = math.exp(law["log_a"]) * law["n_max"] ** law["power"] * (n / law["n_max"]) ** 3
    return law["compile_s"] + chain


# ------------------------------------------------------------------------------------------------- results over time
PILOT = VL / "out" / "twin6" / "checks" / "r6c" / "pilot_rows.jsonl.xz"
FIVE = 1826


def _runs(lab: str, policy: str) -> list:
    """The round 6c runs of ``policy`` in ``lab`` kept in out/twin6/saas/runs/ (their rows), longest first."""
    d = S.out_dir() / "runs"
    out = [json.loads(lzma.open(p, "rt").read()) for p in sorted(d.glob(f"r6c_{lab}_*_{policy}_generous_s*.json.xz"))] \
        if d.exists() else []
    return sorted(out, key=lambda r: -r["days_run"])


def results(lab: str) -> tuple[dict, str]:
    """When each campaign's results came back (days, one list a run) in ``lab``: the kept round 6c GP-BO runs that ran
    five years or more, else round 6c's pilot (the fast arm, five years, seeds 0 and 1; out/twin6/checks/r6c). A
    result is a ``demonstrated`` row, one row of the GP-BO arms' GP."""
    g = [r for r in _runs(lab, "gpbo") if r["days_run"] >= FIVE]
    if g:
        out = {}
        for r in g:
            for k, ts in r["results_at"].items():
                out.setdefault(k, []).append(dict(days=r["days_run"], at=ts, run=f"gpbo s{r['cfg']['seed']}"))
        return out, f"round 6c's GP-BO arm itself ({len(g)} run(s) kept in out/twin6/saas/runs/)"
    out = {}
    for line in lzma.open(PILOT, "rt"):
        r = json.loads(line)
        if r.get("label") != "main" or r["cfg"]["lab"] != lab:
            continue
        for k, cr in r["campaigns"].items():
            out.setdefault(k, []).append(dict(days=r["days_run"], at=sorted(x["t_h"] / 24.0 for x in cr["demonstrated"]),
                                              run=f"pilot fast s{r['cfg']['seed']}"))
    return out, ("round 6c's pilot (out/twin6/checks/r6c/pilot_rows.jsonl.xz: the fast arm, five years, seeds 0 and "
                 "1, HPC scale 1), until a five-year GP-BO run is kept")


def counts_by_day(runs: list, horizon: int) -> dict:
    """Results by day ``horizon``, the median run's (and the range): a run's own count within its days, and past its
    days its last year's rate carried on."""
    per = []
    for r in runs:
        at, days = r["at"], r["days"]
        if horizon <= days:
            per.append(sum(1 for t in at if t <= horizon))
            continue
        last = sum(1 for t in at if t > days - YEAR) / min(YEAR, days)
        per.append(len(at) + last * (horizon - days))
    return dict(median=float(st.median(per)), lo=float(min(per)), hi=float(max(per)), n_runs=len(per),
                extrapolated=any(horizon > r["days"] for r in runs))


# ------------------------------------------------------------------------------------------------- the engine, acquisitions
def _nuts_cpu(rows, run_id: str) -> float:
    return sum(r["cpu_s"] for r in rows if r["event"] == "nuts_fit" and r.get("run_id") == run_id)


def engine(lab: str, rows) -> dict:
    """CPU seconds a simulated day outside the NUTS fits, in ``lab``. In order: the longest kept SAASBO run of a year or
    more (its CPU less its fits': the engine and SAASBO's own acquisitions); the longest kept GP-BO run of a year or
    more (less its GP fits: the engine and GP-BO's acquisitions); round 6c's pilot (the fast arm: the engine alone).
    A shorter run leaves out the busy years (round 6c builds the automated lab in its first year)."""
    s = [r for r in _runs(lab, "saasbo") if r["days_run"] >= 365]
    if s:
        r = s[0]
        cpu = r["timing"]["cpu_seconds"] - _nuts_cpu(rows, _run_id(r))
        return dict(cpu_s_per_day=cpu / r["days_run"], days=r["days_run"], acq_included=True,
                    how=f"the kept SAASBO run of this lab ({r['days_run']} days), its CPU less its NUTS fits'")
    g = [r for r in _runs(lab, "gpbo") if r["days_run"] >= 365]
    if g:
        r = g[0]
        return dict(cpu_s_per_day=(r["timing"]["cpu_seconds"] - r["gp"].get("fit_s", 0.0)) / r["days_run"],
                    days=r["days_run"], acq_included=False,
                    how=f"the kept GP-BO run of this lab ({r['days_run']} days), its CPU less its GP fits'")
    xs = []
    for line in lzma.open(PILOT, "rt"):
        r = json.loads(line)
        if r.get("label") == "main" and r["cfg"]["lab"] == lab:
            xs.append(r["timing"]["cpu_seconds"] / r["days_run"])
    return dict(cpu_s_per_day=float(st.median(xs)), days=FIVE, acq_included=False,
                how="round 6c's pilot (the fast arm, five years)")


def _run_id(r: dict) -> str:
    from twin import bench6 as B6
    return B6.run_id(r["cfg"])


def acq_law(rows, policy: str = "saasbo") -> dict:
    """SAASBO's acquisitions from the record's ``acq_opt`` rows: the median call's CPU seconds and the calls a simulated
    day (each run's calls over the days between its first and last)."""
    a = [r for r in rows if r["event"] == "acq_opt" and r.get("policy") == policy]
    if not a:
        return dict(cpu_s=0.0, per_day=0.0, n_rows=0, how="no acquisition rows yet: taken as 0")
    days = {}
    for r in a:
        days.setdefault((r.get("run_id"), r.get("campaign")), []).append(r.get("sim_day") or 0.0)
    per_run = {}
    for (rid, _), v in days.items():
        per_run[rid] = per_run.get(rid, 0.0) + len(v) / max(max(v) - min(v), 1.0)
    return dict(cpu_s=float(st.median(r["cpu_s"] for r in a)), per_day=float(st.median(per_run.values())),
                n_rows=len(a), how=f"the median {policy} call's CPU seconds and calls a simulated day ({len(a)} rows)")


# ------------------------------------------------------------------------------------------------- the estimate
def calibration(rows, laws, lab=None) -> dict:
    """What the arm's own runs say about its fits (the kept SAASBO runs' ``nuts_fit`` rows at the defaults, each
    campaign that reached n = 20): ``fit_ratio``, fits per new result past the third (the policy refits when it is
    asked to decide, so results that come back between two decisions share a fit), and ``fit_scale``, a fit's CPU
    seconds against ``t_fit`` at the same n (the arm's data, and the run's other work beside it). Without such rows: a
    fit at every new result, at the timing fits' cost. ``lab``: that lab's runs only."""
    by = {}
    for r in rows:
        if r["event"] == "nuts_fit" and r.get("policy") == "saasbo" and r.get("defaults") and r.get("campaign") in laws \
                and lab in (None, r.get("lab")):
            by.setdefault((r.get("run_id"), r["campaign"]), []).append(r)
    fitted = steps = 0
    act = pred = 0.0
    used = []
    for (rid, k), rs in sorted(by.items(), key=str):
        ns = sorted(x["n"] for x in rs)
        if ns[-1] < 20:
            continue
        fitted += len(ns)
        steps += ns[-1] - 3
        act += sum(x["cpu_s"] for x in rs)
        pred += sum(t_fit(laws[k], x["n"]) for x in rs)
        used.append(f"{rid} {k} ({len(ns)} fits to n = {ns[-1]})")
    if not fitted:
        return dict(fit_ratio=1.0, fit_scale=1.0, fits=0, runs=[],
                    how="no SAASBO run in the record yet: a fit at every new result, at the timing fits' cost")
    ratio, scale = round(fitted / steps, 2), round(act / pred, 2)
    return dict(fit_ratio=ratio, fit_scale=scale, fits=fitted, runs=used,
                how=(f"the kept SAASBO runs' fits: {fitted} fits for {steps} new results, {act:,.0f} CPU s against "
                     f"t_fit's {pred:,.0f} s at the same n"))


def arm_cost(key, law, res_runs, horizon, cap=CAP, refresh=False, bound="low", ratio=1.0, scale=1.0) -> dict:
    """One run's NUTS CPU seconds for one campaign over ``horizon`` days: fits from n = 4 (GP-BO proposes
    space-filling designs until it has 4 results) up to the cap, ``ratio`` of them a new result (``calibration``),
    each ``scale`` times ``t_fit``; past the cap the GP is kept as it is (``gp.Node.fit``'s rule). ``refresh``: as if
    the cap's rule took in further results, a fit at n = cap at the same ratio, the cost should that rule change."""
    c = counts_by_day(res_runs, horizon)
    N = int(round(c["median"]))
    ns = list(range(4, min(N, cap) + 1))
    extra = max(N - cap, 0) if refresh else 0
    cpu = scale * ratio * (sum(t_fit(law, n, bound) for n in ns) + extra * t_fit(law, cap, bound))
    return dict(results=N, results_lo=round(c["lo"]), results_hi=round(c["hi"]),
                fits=round(ratio * (len(ns) + extra)), n_max=min(N, cap), nuts_cpu_s=round(cpu, 1),
                extrapolated=c["extrapolated"])


def run_cost(laws, res, eng, acq, days, refresh=False, bound="low", ratio=1.0, scale=1.0) -> dict:
    """One SAASBO run of a lab over ``days``: the engine, each campaign's NUTS fits, and SAASBO's acquisitions (in the
    engine's figure when that came from a SAASBO run)."""
    out = dict(engine_cpu_s=round(eng["cpu_s_per_day"] * days, 1), campaigns={},
               acq_cpu_s=0.0 if eng["acq_included"] else round(acq["cpu_s"] * acq["per_day"] * days, 1))
    tot = out["engine_cpu_s"] + out["acq_cpu_s"]
    for k in D:
        c = arm_cost(k, laws[k], res[k], days, refresh=refresh, bound=bound, ratio=ratio, scale=scale)
        out["campaigns"][k] = c
        tot += c["nuts_cpu_s"]
    out["run_cpu_s"] = round(tot, 1)
    out["run_cpu_h"] = round(tot / 3600, 2)
    return out


def records(rows=None) -> list:
    """The record and any shards not yet folded into it (one row per id)."""
    rows = S.read_record() if rows is None else rows
    seen = {r["id"] for r in rows}
    d = S.out_dir() / "timings.d"
    for f in (sorted(d.glob("*.jsonl")) + sorted(d.glob("*.jsonl.folding"))) if d.exists() else []:
        for line in f.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                if r.get("id") not in seen:
                    seen.add(r.get("id"))
                    rows.append(r)
    return rows


def estimate(source: str = "runner") -> dict:
    rows = records()
    laws = {k: fit_law(rows, k, source) for k in D}
    if not all(laws.values()):
        raise SystemExit("no timing fits for both campaigns in the record: python -m twin.opt.saas6 bench, then fold")
    acq = acq_law(rows)
    out = dict(made=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), seeds=SEEDS, cap=CAP, laws=laws, acq=acq,
               results={}, engine={}, runs={}, arms={}, groups={})
    res = {}
    for lab in LABS:
        res[lab], how = results(lab)
        out["results"][lab] = dict(how=how, campaigns={k: {h: counts_by_day(res[lab][k], d) for h, d in
                                                            (("1y", 365), ("2y", 730), ("3y", 1096), ("5y", FIVE),
                                                             ("10y", 3652))} for k in D})
        out["engine"][lab] = engine(lab, rows)
    # each lab's fits as its own SAASBO runs made them, else as all the runs did
    cal = out["calibration"] = dict(all=calibration(rows, laws))
    for lab in LABS:
        own = calibration(rows, laws, lab)
        cal[lab] = own if own["fits"] else dict(cal["all"], how="all the labs' runs: " + cal["all"]["how"])
    R = {lab: cal[lab]["fit_ratio"] for lab in LABS}
    K = {lab: cal[lab]["fit_scale"] for lab in LABS}
    for scen, refresh, every in (("as_is", False, False), ("every_result", False, True),
                                 ("refresh_past_cap", True, False)):
        for bound in ("low", "high"):
            for h, days in HORIZONS.items():
                per = {lab: run_cost(laws, res[lab], out["engine"][lab], acq, days, refresh, bound,
                                     1.0 if every else R[lab], K[lab]) for lab in LABS}
                out["runs"].setdefault(scen, {}).setdefault(bound, {})[h] = per
                out["arms"].setdefault(scen, {}).setdefault(bound, {})[h] = dict(
                    cpu_h=round(sum(p["run_cpu_s"] for p in per.values()) * SEEDS / 3600, 1),
                    longest_run_h=round(max(p["run_cpu_h"] for p in per.values()), 1),
                    hosted_waves=math.ceil(max(p["run_cpu_h"] for p in per.values()) / WAVE_H),
                    by_lab_cpu_h={lab: round(p["run_cpu_s"] * SEEDS / 3600, 1) for lab, p in per.items()})
    # bench6's groups: each SAAS-comparison group's run, two years and its own days (CPU seconds)
    from twin import bench6 as B6
    bofn = {}
    for name in B6.SAAS_EXPERIMENTS:
        for c in B6.EXPERIMENTS[name]:
            g = B6.group_key(c)
            if g in out["groups"]:
                continue
            lab = c["lab"]
            eng = out["engine"][lab]
            if c["policy"] == "saasbo":
                s2 = run_cost(laws, res[lab], eng, acq, 730, ratio=R[lab], scale=K[lab])["run_cpu_s"]
                lo = run_cost(laws, res[lab], eng, acq, c["days"], ratio=R[lab], scale=K[lab])["run_cpu_s"]
                hi = run_cost(laws, res[lab], eng, acq, c["days"], bound="high", scale=K[lab])["run_cpu_s"]
                how = (f"the SAAS cost model ({out['made']}, twin/opt/saas6_cost.py): NUTS fits to the cap of {CAP}, "
                       f"{R[lab]:.2f} a new result at {K[lab]:.2f}x t_fit (from the {source}'s timing fits on one CPU); the "
                       f"engine ({eng['how']}); seconds_high: a fit at every result, the chain growing as n^3 past "
                       f"the largest n timed")
            elif c["policy"] == "gpbo":
                g_runs = [r for r in _runs(lab, "gpbo") if r["days_run"] >= c["days"]] or _runs(lab, "gpbo")
                if g_runs:
                    r = g_runs[0]
                    s2 = r["timing"]["cpu_seconds"] * 730 / r["days_run"]
                    lo = hi = r["timing"]["cpu_seconds"] * c["days"] / r["days_run"]
                    how = (f"the SAAS cost model: the kept GP-BO run of this lab ({r['days_run']} days, "
                           f"{r['timing']['cpu_seconds']:,.0f} CPU s), by days")
                else:
                    s2, lo = eng["cpu_s_per_day"] * 730, eng["cpu_s_per_day"] * c["days"]
                    hi = 2 * lo
                    how = (f"the SAAS cost model: no GP-BO run kept yet, so the engine alone ({eng['how']}); "
                           f"seconds_high doubles it")
            else:
                if (lab, c["days"]) not in bofn:
                    bofn[(lab, c["days"])] = bofn_saas_cost(lab, c["days"], laws)
                    bofn[(lab, 730)] = bofn_saas_cost(lab, 730, laws)
                lo, hi, how = bofn[(lab, c["days"])]
                s2 = bofn[(lab, 730)][0]
            out["groups"][g] = dict(seconds_2y=round(s2, 1), seconds=round(lo, 1), seconds_high=round(hi, 1), how=how)
    out["bofn3_saas"] = {lab: dict(zip(("cpu_s_low", "cpu_s_high", "how"), bofn_saas_cost(lab, FIVE, laws)))
                         for lab in LABS}
    return out


# BOFN-SAAS (``bofn3_saas``): round 6's BOFN engine, plus a fresh chain for each output of each SAAS node at every
# new row up to the node's cap of 300 (``net3``: then kept as it is). Rows by day from tier 1's ``bofn3`` arm (round
# 6's engine, two years, stocked; its ``done`` counts of the step each node learns from), linear in days: round 6c
# builds the automated lab first, so these overstate its first year. Each row is taken as its own new n (an upper
# bound on the fits where rows come in batches, such as a build's cubes). Each node's fits are costed with its
# campaign's law (the nodes' inputs differ from the GP-BO arm's). Rough.
BOFN_NODES = {"flaime_al": {"print": (2, "print"), "section": (2, "section"), "pip": (3, "pip")},
              "onr_cu": {"ded": (3, "blown_large"), "pip": (3, "pip"), "screen": (2, "screen")}}
BOFN_CAP = 300


def bofn_saas_cost(lab, days, laws):
    p = VL / "out" / "twin6" / "runs" / "arms_pre.jsonl.xz"
    eng, done = [], {}
    for line in lzma.open(p, "rt"):
        r = json.loads(line)
        c = r["cfg"]
        if c["lab"] != lab or c["policy"] != "bofn3" or c["stock"] != "reorder":
            continue
        eng.append(r["timing"]["cpu_seconds"] / r["days_run"])
        for k, cr in r["campaigns"].items():
            for step, v in (cr.get("done") or {}).items():
                done.setdefault((k, step), []).append(v / r["days_run"])
    lo = hi = st.median(eng) * days
    for k, nodes in BOFN_NODES.items():
        for node, (outs, step) in nodes.items():
            rows = st.median(done.get((k, step), [0.0])) * days
            ns = range(3, int(min(rows, BOFN_CAP)) + 1)
            lo += outs * sum(t_fit(laws[k], n, "low") for n in ns)
            hi += outs * sum(t_fit(laws[k], n, "high") for n in ns)
    return lo, hi, ("the SAAS cost model (twin/opt/saas6_cost.py, rough): tier 1's bofn3 engine by days, and a NUTS "
                    "fit of each SAAS node output at every new row to the cap of 300 (rows a day from tier 1's bofn3 "
                    "step counts), t_fit from its campaign's timing fits")


def markdown(c: dict) -> str:
    L = ["# What the SAAS comparison costs: the SAAS cost model", "",
         f"Made {c['made']} by `python -m twin.opt.saas6 estimate` (`twin/opt/saas6_cost.py`) from `timings.jsonl`. "
         f"CPU-hours on one CPU of the timing fits' machine; {c['seeds']} seeds; the GP's cap {c['cap']}. Everything "
         "is simulated.", "", "## A fit's cost", "",
         "CPU seconds of one NUTS fit at BoTorch's defaults: JAX's compile (the median) plus the chain, a n^p fitted "
         "to the fits at n >= 50.", "",
         "| campaign | d | compile s | p | fitted on n (chain CPU s) | CPU |", "|---|---|---|---|---|---|"]
    for k, law in c["laws"].items():
        pts = ", ".join(f"{p['n']} ({p['chain_cpu_s']:g})" for p in law["points"])
        L.append(f"| {k} | {law['d']} | {law['compile_s']} | {law['power']} | {pts} | {law['cpu']} |")
    L += ["", "## Results a campaign reaches (the GP's n, before its cap of 600)", "",
          "| lab | campaign | 1 y | 2 y | 3 y | 5 y | 10 y |", "|---|---|---|---|---|---|---|"]
    for lab, v in c["results"].items():
        for k, hs in v["campaigns"].items():
            cell = lambda h: (f"{hs[h]['median']:,.0f} ({hs[h]['lo']:,.0f}-{hs[h]['hi']:,.0f})"
                              + ("*" if hs[h]["extrapolated"] else ""))
            L.append(f"| {lab} | {k} | {cell('1y')} | {cell('2y')} | {cell('3y')} | {cell('5y')} | {cell('10y')} |")
    L += [""] + [f"* {lab}: {v['how']}." for lab, v in c["results"].items()]
    L += ["", "The median of the runs (their range in brackets); \\* past the runs' own days, at their last year's rate.",
          "", "## A full SAASBO arm (both labs, 12 seeds)", "",
          "`as_is`: fits as the arm's own runs made them (each lab's fits a new result, and each fit's cost against "
          "the timing fits', in the calibration below), and the GP kept "
          "as it is once its rows pass the cap (`gp.Node.fit`'s rule, the default GP's too). `every_result`: the same, "
          "but a fit at every new result. `refresh_past_cap`: `as_is`, and past the cap a fit at n = 600 for further "
          "results instead. `low` extrapolates the chain's power law past the largest n timed; `high` grows it as n^3 "
          "from there. A run is serial (one fit after another), "
          "so the arm's wall time is its longest run's, every run on its own core; on GitHub-hosted runners that run "
          f"is carried across waves of {WAVE_H} h by round 6's checkpoints.", "",
          "| scenario | chain past the n timed | horizon | CPU-hours | automated lab | conventional lab "
          "| wall time: the longest run (h) | hosted waves |",
          "|---|---|---|---|---|---|---|---|"]
    for scen, bs in c["arms"].items():
        for bound, hs in bs.items():
            for h, v in hs.items():
                L.append(f"| {scen} | {bound} | {h} | {v['cpu_h']:,.0f} | {v['by_lab_cpu_h']['vertical']:,.0f} | "
                         f"{v['by_lab_cpu_h']['conventional']:,.0f} | {v['longest_run_h']:,.1f} | {v['hosted_waves']} |")
    L += ["", "## Calibration: the fits as the arm's own runs made them", "",
          "| lab | fits a new result | a fit's cost against the timing fits' | from |", "|---|---|---|---|"]
    for lab in LABS:
        v = c["calibration"][lab]
        L.append(f"| {lab} | {v['fit_ratio']:.2f} | {v['fit_scale']:.2f}x | {v['how']} |")
    L += ["", "## One run, by lab and campaign (`as_is`, `low`)", "",
          "| horizon | lab | engine CPU-h | acquisitions CPU-h | campaign | results | fits | NUTS CPU-h | run CPU-h |",
          "|---|---|---|---|---|---|---|---|---|"]
    for h, labs in c["runs"]["as_is"]["low"].items():
        for lab, per in labs.items():
            for k, v in per["campaigns"].items():
                L.append(f"| {h} | {lab} | {per['engine_cpu_s'] / 3600:.2f} | {per['acq_cpu_s'] / 3600:.2f} | {k} | "
                         f"{v['results']:,} | {v['fits']:,} | {v['nuts_cpu_s'] / 3600:.2f} | {per['run_cpu_h']:.2f} |")
    L += ["", "## The engine, outside the NUTS fits", ""]
    L += [f"* {lab}: {e['cpu_s_per_day']:.2f} CPU s a simulated day, from {e['how']}." for lab, e in c["engine"].items()]
    L += [f"* SAASBO's acquisitions: {c['acq']['how']}"
          + (f": {c['acq']['cpu_s']:.3f} CPU s a call, {c['acq']['per_day']:.2f} calls a day." if c['acq']['n_rows']
             else ".")]
    L += ["", "## BOFN-SAAS (`bofn3_saas`), five years (rough)", "", "| lab | CPU-h a run, low | high |", "|---|---|---|"]
    for lab, v in c["bofn3_saas"].items():
        L.append(f"| {lab} | {v['cpu_s_low'] / 3600:,.1f} | {v['cpu_s_high'] / 3600:,.1f} |")
    L += ["", f"{c['bofn3_saas']['vertical']['how']}.", "", "## bench6's groups", "",
          "| group | two years (CPU s) | its days (CPU s) | high |", "|---|---|---|---|"]
    for g, v in c["groups"].items():
        L.append(f"| `{g}` | {v['seconds_2y']:,.0f} | {v['seconds']:,.0f} | {v['seconds_high']:,.0f} |")
    return "\n".join(L) + "\n"


def main(source: str = "runner") -> str:
    c = estimate(source)
    d = S.out_dir()
    d.mkdir(parents=True, exist_ok=True)
    (d / "cost.json").write_text(json.dumps(c, indent=1) + "\n")
    (d / "cost.md").write_text(markdown(c))
    return str(d / "cost.json")
