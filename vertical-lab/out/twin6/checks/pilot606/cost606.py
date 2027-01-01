"""PR 606's cost (steps 6 and 7): each pilot job's CPU-hours, measured on this runner, and the full rerun's cost for three
and five years with warm-started picks, split into what fits GitHub's hosted runners and what needs ORC. Everything is
simulated.

    cd vertical-lab
    python out/twin6/checks/pilot606/cost606.py

Reads the runs made here for PR 606 (``measure/<run>/``: ``pilot606.py``'s status and decision logs; ``step1/``:
``run606.py``'s rows and decision logs), round 8's projections (``acqopt591/round8/paired/cost8.json``) and issue
605's (``bofn605/paired/cost605.json``). Writes ``cost606.json`` and ``cost606.md``.

Measured: each run's own CPU (engine, HPC stream, planner), one thread. The confirmation and recommendation hooks are
timed apart (``cpu_hook_s``) and added back, since a pilot job pays for them. A run still going at the deadline is
carried on to day 365 by issue 605's rule (``cost605.project``).

Projected (issue 605's method, ``bofn605/cost605.py``): years 2-5 at year 1's last-60-day decision rate, a search's CPU
growing as rows^b (b fitted on the run's own searches), every model refit at each 10 % growth in rows at the larger of
the run's own fit times and round 7's MAP benchmark, the engine's CPU each year as in year 1. Every run made here has
round 8's rerun switches on, warm-started later picks included (``WARM_GENS = 25``), so its projection is already the
warm one. ``gpbo7`` in the automated lab and the random arms come from round 8's ``cost8`` (warm for ``gpbo7``), since
no automated ``gpbo7`` year was run here.

Hosted runners: a job is cut at 6 hours, and ``pilot606.py`` saves and stops at 5.0 (the workflow's ``hours=5.0``),
so a run needing at most 5.0 CPU-h is one job. A longer run can be carried on job after job from its checkpoint (the
workflow's ``resume_run_id``), one dispatch per 5.0 h; past about four links (20 h) that is better done on ORC, where
one run is one batch job.

A run that stopped without a status file (killed at its memory cap, or still going when this runs) is projected from
its memory and CPU log (``NAME.mem.jsonl``) and decision logs if it reached day 150, and marked so. A step-1 run
(``run606.py``, older code) is left out where a ``pilot606.py`` run of the same lab and arm exists.
"""
from __future__ import annotations

import json
import lzma
import math
import pickle
import sys
import tarfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CHECKS = HERE.parent
sys.path.insert(0, str(CHECKS / "bofn605"))
sys.path.insert(0, ".")
import cost605 as C605                                   # noqa: E402

YEARS = (1, 3, 5)
SEEDS = (8, 12, 16)
JOB_H = 5.0
LINKS = 4
CAMPS = ("flaime_al", "onr_cu")


def _dec(path: Path):
    """A JSON-lines file; a decision log missing from disk is read from its run's ``logs_<name>.tar.xz`` (what is
    committed)."""
    text = path.read_text() if path.exists() else None
    if text is None and path.name == "decisions.jsonl":
        logs = path.parent.parent
        tar = logs.with_name(logs.name + ".tar.xz")
        if tar.exists():
            with tarfile.open(tar) as tf:
                try:
                    text = tf.extractfile(f"{logs.name}/{path.parent.name}/{path.name}").read().decode()
                except KeyError:
                    text = None
    if text is None:
        return []
    out = []
    for line in text.splitlines():
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            pass
    return out


def _measure_runs():
    """Every finished or stopped run made here: name, lab, policy, seed, CPU s (run and hooks), wall s, last day,
    decision logs by campaign."""
    runs = []
    for d in sorted((HERE / "measure").glob("*")):
        st = next(iter(d.glob("*.status.json")), None)
        if st is None:
            mem = next(iter(d.glob("*.mem.jsonl")), None)
            if mem is None:
                continue
            rows = _dec(mem)
            if not rows or float(rows[-1].get("day") or 0) < 150:
                continue
            last = rows[-1]
            name = mem.name[:-len(".mem.jsonl")]
            lab, rest = name.split("_", 1)
            pol, seed = rest.rsplit("_s", 1)
            L = {k: _dec(d / f"logs_{name}" / f"{k}_{pol}_s{seed}" / "decisions.jsonl") for k in CAMPS}
            runs.append(dict(name=name, dir=d.name, lab=lab, policy=pol, seed=int(seed), status="partial",
                             day=float(last["day"]), cpu_s=float(last.get("cpu_s") or 0.0), hook_s=0.0,
                             wall_s=float(last.get("wall_s") or 0.0), vm_peak_mb=max(float(r.get("VmPeak_MB") or 0) for r in rows),
                             vm_hwm_mb=max(float(r.get("VmHWM_MB") or 0) for r in rows), logs=L, days_planned=365))
            continue
        s = json.loads(st.read_text())
        name = st.name[:-len(".status.json")]
        lab, rest = name.split("_", 1)
        pol, seed = rest.rsplit("_s", 1)
        rec = next(iter(d.glob("*.rec.json")), None)
        r = json.loads(rec.read_text()) if rec else {}
        t = s.get("timing") or {}
        cpu = float(r.get("cpu_run_s") or t.get("cpu_seconds") or 0.0)
        hook = float(r.get("cpu_hook_s") or 0.0)
        days = int(json.loads((d / "days.json").read_text())) if (d / "days.json").exists() else None
        L = {k: _dec(d / f"logs_{name}" / f"{k}_{pol}_s{seed}" / "decisions.jsonl") for k in CAMPS}
        runs.append(dict(name=name, dir=d.name, lab=lab, policy=pol, seed=int(seed), status=s.get("status"),
                         day=float(s.get("day") or 0.0), cpu_s=cpu, hook_s=hook, wall_s=float(t.get("wall_seconds") or 0.0),
                         vm_peak_mb=s.get("VmPeak_MB"), vm_hwm_mb=s.get("VmHWM_MB"), logs=L, days_planned=days))
    have = {(r["lab"], r["policy"]) for r in runs if r["status"] in ("done", "stopped", "partial") and
            (r["day"] >= 364 or r["status"] != "done")}
    for end in sorted((HERE / "step1").glob("*.end.json")):
        e = json.loads(end.read_text())
        name = end.name[:-len(".end.json")]
        lab, rest = name.split("_", 1)
        pol, seed = rest.rsplit("_s", 1)
        if (lab, pol) in have:
            continue
        L = {k: _dec(HERE / "step1" / f"logs_{name}" / f"{k}_{pol}_s{seed}" / "decisions.jsonl") for k in CAMPS}
        stp = e.get("stopped") or {}
        runs.append(dict(name=name, dir="step1", lab=lab, policy=pol, seed=int(seed),
                         status="stopped" if stp else "done", day=float(stp.get("day") or 365.0),
                         cpu_s=float(e.get("cpu_s") or 0.0), hook_s=0.0, wall_s=float(e.get("wall_s") or 0.0),
                         vm_peak_mb=e.get("VmPeak_MB"), vm_hwm_mb=e.get("VmHWM_MB"), logs=L, days_planned=365))
    return runs


def project_run(r):
    """A run's CPU-hours for 1, 3 and 5 years (issue 605's rule), from its CPU and decision logs."""
    end = max(min(r["day"], 365.0), 1.0)
    cw = r["cpu_s"] / r["wall_s"] if r["wall_s"] else 1.0
    out = dict(end_day=end, cpu_h=r["cpu_s"] / 3600, hook_h=r["hook_s"] / 3600, cpu_per_wall=round(cw, 3), camps={})
    dec_h = 0.0
    for k, L in r["logs"].items():
        if not L:
            continue
        pr = C605.project(L, cw, end, YEARS)
        out["camps"][k] = pr
        dec_h += pr["measured_h"]
    out["engine_h"] = max(out["cpu_h"] - dec_h, 0.0)
    eng1 = out["engine_h"] * 365.0 / end
    hook1 = out["hook_h"] * 365.0 / end
    for Y in YEARS:
        out[f"y{Y}_h"] = (eng1 + hook1) * Y + sum(c[f"y{Y}_h"] for c in out["camps"].values())
    return out


R8 = CHECKS / "acqopt591" / "round8" / "paired"
I605 = CHECKS / "bofn605" / "paired" / "cost605.json"
LABS = ("vertical", "conventional")
PILOT_ARMS = ("gpbo7", "gpbo7_score", "gpbo7_ei", "gpbo7_cal", "bofn7", "random_filtered", "random_uniform")
CONV_ONLY = ("saasbo7",)
GPBO7_SEARCH = ("gpbo7_score", "gpbo7_ei")            # gpbo7's GA search over a different acquisition
FB_KEYS = {"gpbo7_cal": ("log_por",), "saasbo7": ("ys", "log_el", "log_por", "log_crack")}
SHORT_ROWS = 30                                       # a partial run below this many rows is not projected
FB_GROW = {"log_por": 1.05}                           # round 8's REFIT_GROWTH_BY: porosity refit at every 5 % more rows


def _xz_dec(path: Path):
    return [json.loads(x) for x in lzma.open(path, "rt").read().splitlines() if x.strip()] if path.exists() else []


def r8_check():
    """Issue 605's projection applied to round 8's own ``gpbo7`` runs (their decision logs are committed with round 8),
    beside round 8's ``cost8`` for the same runs (both cold: round 8's runs had no warm start). A decision's CPU is its
    wall times (the run's CPU less round 8's engine CPU) / (its decisions' wall)."""
    c8 = json.loads((R8 / "cost8.json").read_text())
    out = {}
    for d in sorted((R8 / "logs" / "decisions").glob("*_gpbo7_s*")):
        name = d.name
        lab, seed = name.split("_")[0], int(name.rsplit("_s", 1)[1])
        rec = R8 / "runs" / f"{name}.rec.json"
        if not rec.exists():
            continue
        cpu = float(json.loads(rec.read_text())["cpu_run_s"])
        eng = float(c8["assumptions"]["engine_h_1y"][lab]) * 3600
        L = {k: _xz_dec(d / f"{k}.decisions.jsonl.xz") for k in CAMPS}
        wsum = sum(float(x.get("wall_s") or 0) for v in L.values() for x in v)
        cw = (cpu - eng) / wsum if wsum else 1.0
        tot = {Y: Y * eng / 3600 for Y in YEARS}
        rows = {}
        for k, v in L.items():
            if not v:
                continue
            pr = C605.project(v, cw, 365.0, YEARS)
            for Y in YEARS:
                tot[Y] += pr[f"y{Y}_h"]
            rows[k] = v[-1].get("n_q") or {}
        ps = c8["projected"].get(f"{lab}/gpbo7", {}).get("per_seed", {}).get(str(seed), {})
        out[name] = dict(lab=lab, seed=seed, cpu_h=cpu / 3600, cpu_per_wall=round(cw, 3),
                         c605={Y: tot[Y] for Y in YEARS}, cost8_cold={3: ps.get("3y_h"), 5: ps.get("5y_h")},
                         cost8_warm={3: ps.get("3y_warm_h"), 5: ps.get("5y_warm_h")}, rows_end=rows)
    return out


def fb_ratio(L, cw, keys):
    """A run's own fully Bayesian (NUTS) fit CPU over round 7's MAP fit benchmark at the same rows: the median over the
    fits in its ``fit_log`` of the models in ``keys``, and how many fits."""
    seen = set()
    for d in L:
        for k, ents in (d.get("fit_log") or {}).items():
            if k not in keys:
                continue
            for e in ents or []:
                if isinstance(e, (list, tuple)) and len(e) >= 3 and e[1] == "fit" and e[0] and e[0] >= 10 and e[2]:
                    seen.add((k, float(e[0]), float(e[2])))
    r = [t * cw / C605.map_fit_s(n) for _k, n, t in seen]
    return (float(np.median(r)), len(r)) if r else (None, 0)


R7 = CHECKS / "acqopt591" / "round7"
FB_MIN_ROWS = 10.0            # refits counted from here: gpbo7's budget holds no NUTS fit at all
SAAS_SEARCH_X = 16.0          # round 7: saasbo7's search 5-16 times gpbo7's, growing with rows (16 at day 270)


def r7_ratio():
    """Round 7's NUTS fit CPU over its MAP fit benchmark at the same rows (``fitcost/fitcost.json`` at 100 rows,
    ``paired/saas_cost_*.json`` at 276 and 327): the median, and the points."""
    pts = []
    fc = R7 / "fitcost" / "fitcost.json"
    if fc.exists():
        pts += [(float(r["n"]), float(r["nuts_fit_cpu"])) for r in json.loads(fc.read_text())["fit_vs_rows"]
                if r.get("nuts_fit_cpu") and r["n"] >= 100]
    for f in sorted((R7 / "paired").glob("saas_cost_*.json")):
        pts += [(float(v["n"]), float(v["nuts_fit_cpu"])) for v in json.loads(f.read_text())["fits"].values()]
    r = [t / C605.map_fit_s(n) for n, t in pts]
    return (float(np.median(r)) if r else None), pts


def fb_refits(L, cw, keys, rows1, floor=None):
    """CPU-h of the fully Bayesian refits of the models in ``keys`` over 1..Y years, from ``FB_MIN_ROWS`` rows:
    each at the run's own ratio (``fb_ratio``) times round 7's MAP benchmark at its rows, whose growth past 800 rows
    is the Cholesky's (slope 2.92); a refit at every ``FB_GROW`` (else 10 %) more rows; rows from ``rows1`` (each
    model's at day 365) in proportion to time, as in issue 605's rule."""
    own, npts = fb_ratio(L, cw, keys) if L else (None, 0)
    ratio = max([x for x in (own, floor) if x] or [0.0]) or None
    out = dict(ratio=ratio, own_ratio=own, floor_ratio=floor, fits=npts, rows1=rows1)
    for Y in YEARS:
        tot = 0.0
        for k in keys:
            m, g = float(rows1.get(k) or 0), FB_GROW.get(k, 1.10)
            x = FB_MIN_ROWS
            while ratio and m > 0 and x * g <= m * Y:
                x *= g
                tot += ratio * C605.map_fit_s(x)
        out[f"y{Y}_h"] = tot / 3600
    return out


def _where(mx):
    return ("hosted, one job" if mx <= JOB_H else
            (f"hosted, {math.ceil(mx / JOB_H)} chained jobs" if mx <= JOB_H * LINKS else "ORC"))


def main():
    runs = _measure_runs()
    rep = dict(runs={}, r8_check=r8_check(), sources={}, budget={}, totals={}, notes={})
    for r in runs:
        if r["status"] not in ("done", "stopped", "partial"):
            continue
        p = project_run(r)
        p.update({k: r[k] for k in ("lab", "policy", "seed", "status", "day", "vm_peak_mb", "vm_hwm_mb", "dir")})
        p["fb"] = None
        if r["policy"] in FB_KEYS:
            L = r["logs"].get("flaime_al") or []
            cw = p["cpu_per_wall"]
            nq = (L[-1].get("n_q") or {}) if L else {}
            p["fb_ratio"] = fb_ratio(L, cw, FB_KEYS[r["policy"]])
        rep["runs"][f"{r['dir']}/{r['name']}"] = p
    # every source of a per-run figure: round 8 (cost8), issue 605 (cost605), this runner
    src = {}
    c8 = json.loads((R8 / "cost8.json").read_text())
    for key, pj in c8["projected"].items():
        lab, pol = key.split("/")
        if pol == "gpbo":
            continue
        warm = "_warm" if pol == "gpbo7" else ""
        per = {int(s): v for s, v in pj["per_seed"].items()}
        src[(lab, pol, "round 8")] = dict(
            label="round 8 (cost8" + (", warm" if warm else "") + f", {len(per)} seeds)", y1=c8["measured"][key]["mean"],
            y1_max=max(c8["measured"][key]["cpu_h"]), y3=pj[f"3y{warm}_mean"], y5=pj[f"5y{warm}_mean"],
            y3_max=max(v[f"3y{warm}_h"] for v in per.values()), y5_max=max(v[f"5y{warm}_h"] for v in per.values()))
    i605 = json.loads(I605.read_text())["per_lab"] if I605.exists() else {}
    for key, v in i605.items():
        lab, pol = key.split("|")
        if pol != "bofn7":
            continue
        src[(lab, pol, "issue 605")] = dict(label=f"issue 605 (cost605, {v['seeds']} seed{'s' if v['seeds'] > 1 else ''}"
                                            + (f", stopped at day {v['stopped'][0]:.0f}" if v.get("stopped") else "") + ")",
                                            **{f"y{Y}": v[f"y{Y}_per_run_h"] for Y in YEARS},
                                            **{f"y{Y}_max": v[f"y{Y}_per_run_h"] for Y in YEARS})
    here = {}
    for key, p in rep["runs"].items():
        if p["day"] < 150 and p["status"] != "done":
            continue                                    # too short to project from
        if p["status"] != "done" and any((c or {}).get("rows_end", 0) < SHORT_ROWS for c in p["camps"].values()):
            # a partial run whose models are still below 30 rows: issue 605's search exponent needs 10 decisions at 30
            # rows or more, and a fit curve from a handful of NUTS fits at 15-30 rows extrapolates to nonsense (the
            # automated lab's gpbo7_cal at day 207: exp(33) seconds a fit). The arm's other bases stand
            p["too_short"] = f"fewer than {SHORT_ROWS} rows at its last decision"
            continue
        if p["status"] == "done" and p["day"] < 364:
            continue                                    # a shortened test run (e.g. 175 days)
        here.setdefault((p["lab"], p["policy"]), []).append(p)
    for (lab, pol), ps in here.items():
        days = sorted({round(p["day"]) for p in ps})
        lab_ = "PR 606, this runner" + ("" if min(days) >= 364 else f", projected from day {min(days)}")
        src[(lab, pol, "here")] = dict(label=lab_, seeds=[p["seed"] for p in ps],
                                       **{f"y{Y}": float(np.mean([p[f"y{Y}_h"] for p in ps])) for Y in YEARS},
                                       **{f"y{Y}_max": float(np.max([p[f"y{Y}_h"] for p in ps])) for Y in YEARS})
    rep["sources"] = {"|".join(k): v for k, v in src.items()}

    # year-1 rows of each model in round 8's gpbo7 runs, by lab (the fully Bayesian refits grow from these)
    r8rows = {}
    for v in rep["r8_check"].values():
        for k, q in (v["rows_end"].get("flaime_al") or {}).items():
            r8rows.setdefault(v["lab"], {}).setdefault(k, []).append(float(q))
    r8rows = {lab: {k: float(np.mean(q)) for k, q in d.items()} for lab, d in r8rows.items()}

    # the budget: the larger of every basis that applies
    def pick(cands):
        cands = [c for c in cands if c]
        out = {f"y{Y}": max(c[f"y{Y}"] for c in cands) for Y in YEARS}
        out.update({f"y{Y}_max": max(c.get(f"y{Y}_max", c[f"y{Y}"]) for c in cands) for Y in YEARS})
        top = max(cands, key=lambda c: c.get("y5_max", c["y5"]))
        out["basis"] = top["label"]
        out["also"] = [c["label"] for c in cands if c is not top]
        return out

    r7r, r7pts = r7_ratio()
    rep["notes"]["round7_nuts_over_map"] = dict(ratio=r7r, points=r7pts)
    bud = {}
    for lab in LABS:
        arms = PILOT_ARMS + (CONV_ONLY if lab == "conventional" else ())
        g = pick([src.get((lab, "gpbo7", "round 8")), src.get((lab, "gpbo7", "here"))])
        bud[(lab, "gpbo7")] = g
        for pol in arms:
            if pol == "gpbo7":
                continue
            own = src.get((lab, pol, "here"))
            if pol in GPBO7_SEARCH:
                gl = dict(g, label="gpbo7's budget (the same search)")
                bud[(lab, pol)] = pick([own, gl])
            elif pol in FB_KEYS:
                run = max((r for r in runs if r["lab"] == lab and r["policy"] == pol), key=lambda r: r["day"], default=None)
                L = (run["logs"].get("flaime_al") or []) if run else []
                cw = rep["runs"][f"{run['dir']}/{run['name']}"]["cpu_per_wall"] if run else 1.0
                last = (L[-1].get("n_q") or {}) if L else {}
                rows1 = {k: max(float(last.get(k) or 0) * 365.0 / max(run["day"], 1.0) if run else 0.0,
                                r8rows.get(lab, {}).get(k, 0.0)) for k in FB_KEYS[pol]}
                fbr = fb_refits(L, cw, FB_KEYS[pol], rows1, floor=r7r)
                rep["notes"][f"{lab}|{pol}|fb_refits"] = fbr
                eng = float(c8["assumptions"]["engine_h_1y"][lab])
                sx = SAAS_SEARCH_X if pol == "saasbo7" else 1.0
                lab_ = ("gpbo7's budget, its decisions x16 (round 7's saasbo7 search), + NUTS refits of all four models"
                        if pol == "saasbo7" else "gpbo7's budget + NUTS refits of the porosity model")
                plus = dict(label=lab_,
                            **{f"y{Y}": Y * eng + sx * (g[f"y{Y}"] - Y * eng) + fbr[f"y{Y}_h"] for Y in YEARS},
                            **{f"y{Y}_max": Y * eng + sx * (g[f"y{Y}_max"] - Y * eng) + fbr[f"y{Y}_h"] for Y in YEARS})
                bud[(lab, pol)] = pick([own, plus])
            elif pol == "bofn7":
                # issue 605's runs searched with the pruning fallback that kept every tested design (fixed since), so
                # they stand in only until a full year of the fixed planner has been run here
                full = own is not None and "projected" not in own["label"]
                bud[(lab, pol)] = pick([own] if full else [own, src.get((lab, pol, "issue 605"))])
            else:
                bud[(lab, pol)] = pick([own, src.get((lab, pol, "round 8"))])
    tot = {}
    for (lab, pol), v in bud.items():
        for Y in (3, 5):
            mx = v[f"y{Y}_max"]
            v[f"y{Y}_where"] = _where(mx)
            v[f"y{Y}_links"] = math.ceil(mx / JOB_H)
            place = "hosted" if mx <= JOB_H * LINKS else "ORC"
            for n in (12, 16):
                tot[f"y{Y}|x{n}|{place}"] = tot.get(f"y{Y}|x{n}|{place}", 0.0) + n * v[f"y{Y}"]
        rep["budget"][f"{lab}|{pol}"] = v
    longest = max(bud.items(), key=lambda kv: kv[1]["y5_max"])
    longest3 = max(bud.items(), key=lambda kv: kv[1]["y3_max"])
    tot["longest_5y"] = dict(run="|".join(longest[0]), cpu_h=longest[1]["y5_max"])
    tot["longest_3y"] = dict(run="|".join(longest3[0]), cpu_h=longest3[1]["y3_max"])
    rep["totals"] = tot
    (HERE / "cost606.json").write_text(json.dumps(rep, indent=1, default=float))

    L = ["# PR 606: CPU-hours, measured here and projected (generated by `cost606.py`)", "",
         "## Runs made here (this runner, one thread a run, while the machine was shared)", "",
         "| Run | Status, day | CPU-h (engine / decisions / hooks) | CPU per wall | Peak memory, MB (VmHWM / VmPeak) | 1 year | 3 years | 5 years |",
         "|---|---|---|---|---|---|---|---|"]
    for key, p in rep["runs"].items():
        dec = p["cpu_h"] - p["engine_h"]
        proj = (f"{p['y1_h']:.2f} | {p['y3_h']:.1f} | {p['y5_h']:.1f}" if not p.get("too_short") else
                f"not projected ({p['too_short']}) | | ")
        L.append(f"| {key} | {p['status']}, {p['day']:.0f} | {p['cpu_h'] + p['hook_h']:.2f} ({p['engine_h']:.2f} / {dec:.2f} / "
                 f"{p['hook_h']:.2f}) | {p['cpu_per_wall']:.2f} | {p['vm_hwm_mb']} / {p['vm_peak_mb']} | {proj} |")
    L += ["", "## Round 8's `gpbo7` runs under both projections (cold: round 8 had no warm start)", "",
          "| Run | Year 1 CPU-h | 3 years: issue 605's rule / round 8's cost8 | 5 years: issue 605's rule / round 8's cost8 | cost8 warm, 3 / 5 years |",
          "|---|---|---|---|---|"]
    for name, v in rep["r8_check"].items():
        c3, c5 = v["cost8_cold"][3], v["cost8_cold"][5]
        w3, w5 = v["cost8_warm"][3], v["cost8_warm"][5]
        f = lambda x: "–" if x is None else f"{x:.1f}"
        L.append(f"| {name} | {v['cpu_h']:.2f} | {v['c605'][3]:.1f} / {f(c3)} | {v['c605'][5]:.1f} / {f(c5)} | {f(w3)} / {f(w5)} |")
    L += ["", "## Every basis, per lab and arm (CPU-hours a run; mean, largest in brackets)", "",
          "| Lab | Arm | Basis | 1 year | 3 years | 5 years |", "|---|---|---|---|---|---|"]
    for (lab, pol, _s), v in sorted(src.items()):
        L.append(f"| {lab} | {pol} | {v['label']} | {v['y1']:.2f} | {v['y3']:.1f} ({v['y3_max']:.1f}) | {v['y5']:.1f} ({v['y5_max']:.1f}) |")
    L += ["", "## The full rerun's budget, per lab and arm (CPU-hours; warm-started picks; the larger of every basis)", "",
          "| Lab | Arm | Basis (the larger) | 3 years, a run (largest) | 12 seeds | 16 seeds | Where | 5 years, a run (largest) | 12 seeds | 16 seeds | Where |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for (lab, pol), v in bud.items():
        L.append(f"| {lab} | {pol} | {v['basis']} | {v['y3']:.1f} ({v['y3_max']:.1f}) | {12 * v['y3']:.0f} | {16 * v['y3']:.0f} | "
                 f"{v['y3_where']} | {v['y5']:.1f} ({v['y5_max']:.1f}) | {12 * v['y5']:.0f} | {16 * v['y5']:.0f} | {v['y5_where']} |")
    L += ["", "Totals if every pilot arm went to the full rerun (CPU-hours):", "",
          "| Years | Seeds | Hosted runners | ORC |", "|---|---|---|---|"]
    for Y in (3, 5):
        for n in (12, 16):
            L.append(f"| {Y} | {n} | {tot.get(f'y{Y}|x{n}|hosted', 0):.0f} | {tot.get(f'y{Y}|x{n}|ORC', 0):.0f} |")
    L += ["", f"Longest single run: {tot['longest_5y']['run']} at {tot['longest_5y']['cpu_h']:.0f} CPU-h for five years "
          f"({tot['longest_3y']['run']} at {tot['longest_3y']['cpu_h']:.0f} for three), one thread, so about as many hours "
          "of wall time on a dedicated core."]
    for k, v in rep["notes"].items():
        if k.endswith("fb_refits") and v.get("ratio"):
            own = "" if not v.get("own_ratio") else f"its own fits {v['own_ratio']:.0f}x (median of {v['fits']}), "
            L.append(f"\n{k.split('|')[0]} {k.split('|')[1]}: a NUTS fit is taken as {v['ratio']:.0f}x round 7's MAP fit at the same rows "
                     f"({own}round 7's NUTS fits {v['floor_ratio']:.0f}x at 100-327 rows; the larger); its refits add {v['y1_h']:.1f} CPU-h (1 year), {v['y3_h']:.1f} (3 years) and {v['y5_h']:.1f} (5 years) a run, "
                     f"from rows at day 365 of " + ", ".join(f"{kk} {vv:.0f}" for kk, vv in v["rows1"].items()) + ".")
    L += ["", "Method: " + " ".join(__doc__.split("Measured:")[1].split())]
    (HERE / "cost606.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
