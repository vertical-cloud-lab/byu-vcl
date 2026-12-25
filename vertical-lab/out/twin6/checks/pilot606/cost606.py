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

Hosted runners: a job is cut at 6 hours, and ``pilot606.py`` saves and stops at 5.3, so a run needing at most 5.3
CPU-h is one job. A longer run can be carried on job after job from its checkpoint (the workflow's ``resume_run_id``),
one dispatch per 5.3 h; past about four links (21 h) that is better done on ORC, where one run is one batch job.
"""
from __future__ import annotations

import json
import lzma
import math
import pickle
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
CHECKS = HERE.parent
sys.path.insert(0, str(CHECKS / "bofn605"))
sys.path.insert(0, ".")
import cost605 as C605                                   # noqa: E402

YEARS = (1, 3, 5)
SEEDS = (8, 12, 16)
JOB_H = 5.3
LINKS = 4
CAMPS = ("flaime_al", "onr_cu")


def _dec(path: Path):
    if not path.exists():
        return []
    out = []
    for line in path.read_text().splitlines():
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
    for end in sorted((HERE / "step1").glob("*.end.json")):
        e = json.loads(end.read_text())
        name = end.name[:-len(".end.json")]
        lab, rest = name.split("_", 1)
        pol, seed = rest.rsplit("_s", 1)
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


def main():
    runs = _measure_runs()
    rep = dict(runs={}, rerun={}, notes={})
    for r in runs:
        if r["status"] not in ("done", "stopped"):
            continue
        p = project_run(r)
        p.update({k: r[k] for k in ("lab", "policy", "seed", "status", "day", "vm_peak_mb", "vm_hwm_mb", "dir")})
        rep["runs"][f"{r['dir']}/{r['name']}"] = p
    c8 = json.loads((CHECKS / "acqopt591/round8/paired/cost8.json").read_text())
    rows = {}
    for key, p in c8["projected"].items():
        lab, pol = key.split("/")
        if pol == "gpbo":
            continue
        warm = "_warm" if pol == "gpbo7" else ""
        per = {int(s): v for s, v in p["per_seed"].items()}
        y1 = c8["measured"][key]["mean"]
        rows[(lab, pol, "round 8")] = dict(
            source="round 8 (cost8" + (", warm" if warm else "") + ")", y1=y1,
            y3=p[f"3y{warm}_mean"], y5=p[f"5y{warm}_mean"],
            y5_max=max(v[f"5y{warm}_h"] for v in per.values()), y3_max=max(v[f"3y{warm}_h"] for v in per.values()))
    for key, p in rep["runs"].items():
        lab, pol = p["lab"], p["policy"]
        if p["day"] < 300 and p["status"] != "done":
            continue                                    # too short to project from
        if p["status"] == "done" and p["day"] < 364:
            continue                                    # a shortened test run (e.g. 175 days)
        rows.setdefault((lab, pol, "here"), dict(source="PR 606 (this runner)", runs=[]))["runs"].append(p)
    for (lab, pol, src), v in rows.items():
        if src == "here":
            for Y in YEARS:
                v[f"y{Y}"] = float(np.mean([p[f"y{Y}_h"] for p in v["runs"]]))
                v[f"y{Y}_max"] = float(np.max([p[f"y{Y}_h"] for p in v["runs"]]))
            v["seeds"] = [p["seed"] for p in v["runs"]]
            v.pop("runs")
        for Y in (3, 5):
            v[f"y{Y}_x12"], v[f"y{Y}_x16"] = 12 * v[f"y{Y}"], 16 * v[f"y{Y}"]
            mx = v.get(f"y{Y}_max", v[f"y{Y}"])
            v[f"y{Y}_where"] = ("hosted, one job" if mx <= JOB_H else
                                (f"hosted, {math.ceil(mx / JOB_H)} chained jobs" if mx <= JOB_H * LINKS else "ORC"))
            v[f"y{Y}_links"] = math.ceil(mx / JOB_H)
        rep["rerun"][f"{lab}|{pol}|{src}"] = v
    (HERE / "cost606.json").write_text(json.dumps(rep, indent=1, default=float))

    L = ["# PR 606: CPU-hours, measured here and projected (generated by `cost606.py`)", "",
         "## Runs made here (this runner, one thread a run, while the machine was shared)", "",
         "| Run | Status, day | CPU-h (engine / decisions / hooks) | CPU per wall | Peak memory, MB (VmHWM / VmPeak) | 1 year | 3 years | 5 years |",
         "|---|---|---|---|---|---|---|---|"]
    for key, p in rep["runs"].items():
        dec = p["cpu_h"] - p["engine_h"]
        L.append(f"| {key} | {p['status']}, {p['day']:.0f} | {p['cpu_h'] + p['hook_h']:.2f} ({p['engine_h']:.2f} / {dec:.2f} / "
                 f"{p['hook_h']:.2f}) | {p['cpu_per_wall']:.2f} | {p['vm_hwm_mb']} / {p['vm_peak_mb']} | {p['y1_h']:.2f} | "
                 f"{p['y3_h']:.1f} | {p['y5_h']:.1f} |")
    L += ["", "## The full rerun, per arm and lab (CPU-hours; warm-started picks)", "",
          "| Lab | Arm | Source | 1 year, a run | 3 years, a run (largest) | 12 seeds | 16 seeds | Where | 5 years, a run (largest) | 12 seeds | 16 seeds | Where |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for key, v in rep["rerun"].items():
        lab, pol, _ = key.split("|")
        L.append(f"| {lab} | {pol} | {v['source']} | {v['y1']:.2f} | {v['y3']:.1f} ({v.get('y3_max', v['y3']):.1f}) | "
                 f"{v['y3_x12']:.0f} | {v['y3_x16']:.0f} | {v['y3_where']} | {v['y5']:.1f} ({v.get('y5_max', v['y5']):.1f}) | "
                 f"{v['y5_x12']:.0f} | {v['y5_x16']:.0f} | {v['y5_where']} |")
    L += ["", "Method: " + " ".join(__doc__.split("Measured:")[1].split())]
    (HERE / "cost606.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
