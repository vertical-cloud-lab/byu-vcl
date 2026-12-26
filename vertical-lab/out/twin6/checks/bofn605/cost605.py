"""Issue 605's cost (item 5): CPU-hours a run measured in the paired check, and the full rerun's cost for one, three and
five years at 12 and 16 seeds in each lab, for ``bofn7`` beside ``gpbo7`` and random search. Everything is simulated;
CPU-hours are this runner's (one thread a run), not the reference machine's.

    cd vertical-lab
    python out/twin6/checks/bofn605/cost605.py RUN_DIR PAIRED_OUT

Reads ``PAIRED_OUT/paired605.json`` (each run's CPU and wall seconds and the day it ended on) and the planners' decision
logs in ``RUN_DIR/logs_<lab>/<campaign>_<policy>_s<seed>/decisions.jsonl``. Writes ``PAIRED_OUT/cost605.json`` and
``PAIRED_OUT/cost605.md``.

Round 7's method (``acqopt591/round7/cost7.py``), with the refit cost measured in the run itself rather than taken
from a separate benchmark, and a run stopped before day 365 carried on to day 365 first:

* a decision's CPU is its wall time times the run's CPU / wall (the runs shared the machine), split into its model
  updates (``fit_s``) and its search (the rest);
* a run that stopped at day D < 365 (``run605.py``'s deadline): decisions from D to 365 at the rate of its last 60
  days, each at the last 60 days' mean search CPU grown as rows^b, rows growing in proportion to time; refits as below;
  the engine's own CPU (the run's CPU less its decisions) times 365 / D;
* years 2-5: decisions at year 1's last-60-day rate; rows grow in proportion to time (five times year 1's by year 5);
  a search's CPU grows as rows^b, b fitted log-log on the run's own searches (rows >= 30, at least 0); every model
  (``gpbo7``: one per measured quantity; ``bofn7``: one per node) is refit at every 10 % more rows, at the larger of
  two fit times against rows: a log-log line through the run's own full refits (``fit_log``, which reach only year 1's
  rows) and round 7's MAP fit benchmark (``acqopt591/round7/fitcost/fitcost.json``, 25-800 rows, past 800 extended
  with its 400-800 slope), so that the Cholesky's growth past year 1's rows is not extrapolated from small fits;
  conditioning in between (its cost is in the searches); the engine's own CPU each year as in year 1;
* random search is the engine alone: year 1's CPU each year.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

LABS = ("vertical", "conventional")
LAB_LABEL = {"vertical": "automated lab", "conventional": "conventional lab"}
CAMPS = ("flaime_al", "onr_cu")
POLS = ("bofn7", "gpbo7", "random_uniform")
LABEL = {"bofn7": "bofn7", "gpbo7": "gpbo7", "random_uniform": "random"}
HERE = Path(__file__).resolve().parent
FITCOST = HERE.parent / "acqopt591" / "round7" / "fitcost" / "fitcost.json"
GROW = 1.10                    # refit at every 10 % more rows (bo7's REFIT_GROWTH, which bofn7 keeps)
YEARS = (1, 3, 5)
SEEDS = (12, 16)


def decisions(run_dir: Path, lab, camp, pol, seed):
    p = run_dir / f"logs_{lab}" / f"{camp}_{pol}_s{seed}" / "decisions.jsonl"
    if not p.exists():
        return []
    out = []
    for line in p.read_text().splitlines():
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            pass
    return out


def rows_of(d):
    """Rows behind a decision: the largest model's (gpbo7's ``n_q``, bofn7's ``n_rows``)."""
    q = d.get("n_q") or d.get("n_rows") or {}
    return max([int(v) for v in q.values()] or [int(d.get("n_base") or 1)])


def fit_curve(L, cpu_wall=1.0):
    """Full refits' CPU against rows, from the run's own ``fit_log`` entries ((rows, 'fit', seconds), ...; a decision
    logs each model's latest, so repeats are dropped): a log-log line through those with rows >= 20, or None."""
    seen = set()
    for d in L:
        for k, ents in (d.get("fit_log") or {}).items():
            for e in ents or []:
                if isinstance(e, (list, tuple)) and len(e) >= 3 and e[1] == "fit" and e[0] and e[0] >= 20 and e[2]:
                    seen.add((k, float(e[0]), float(e[2])))
    pts = [(n, t * cpu_wall) for _k, n, t in sorted(seen)]
    if len(pts) < 5:
        return None, pts
    x, y = np.log([p[0] for p in pts]), np.log([max(p[1], 1e-3) for p in pts])
    b, a = np.polyfit(x, y, 1)
    return (float(a), float(max(b, 0.0))), pts


def _map_curve():
    fit = json.loads(FITCOST.read_text())["fit_vs_rows"] if FITCOST.exists() else []
    pts = [(float(r["n"]), float(r["map_fit_cpu"])) for r in fit if r["n"] >= 100]
    return pts


MAP_PTS = _map_curve()


def map_fit_s(m):
    """Round 7's MAP fit CPU s at ``m`` rows: log-log between its points, past the last with the last segment's slope,
    below the first held at the first."""
    if len(MAP_PTS) < 2:
        return 0.0
    xs, ys = np.log([p[0] for p in MAP_PTS]), np.log([p[1] for p in MAP_PTS])
    lx = math.log(max(m, 1.0))
    if lx <= xs[0]:
        return float(math.exp(ys[0]))
    if lx <= xs[-1]:
        return float(math.exp(np.interp(lx, xs, ys)))
    sl = (ys[-1] - ys[-2]) / (xs[-1] - xs[-2])
    return float(math.exp(ys[-1] + sl * (lx - xs[-1])))


def project(L, cpu_wall, end_day, years):
    """Decisions' CPU seconds over ``years`` years from one campaign's decision log (year 1 completed from ``end_day``
    to 365 when the run stopped early). Returns the parts."""
    if not L:
        return None
    w = np.array([float(d.get("wall_s") or 0.0) for d in L]) * cpu_wall
    f = np.array([float(d.get("fit_s") or 0.0) for d in L]) * cpu_wall
    s = np.maximum(w - f, 1e-3)
    n = np.array([max(rows_of(d), 1) for d in L], float)
    day = np.array([float(d["day"]) for d in L])
    ok = n >= 30
    b = max(float(np.polyfit(np.log(n[ok]), np.log(s[ok]), 1)[0]), 0.0) if ok.sum() >= 10 else 0.5
    late = day >= day.max() - 60
    span = max(day.max() - max(day.min(), day.max() - 60), 1.0)
    rate = float(late.sum()) / span * 365.0                     # decisions a year at the last 60 days' pace
    c_late, n_late = float(s[late].mean()), float(n[late].mean())
    nq = L[-1].get("n_q") or L[-1].get("n_rows") or {}
    fc, pts = fit_curve(L, cpu_wall)

    def fit_s(m):
        own = 0.0 if fc is None else float(math.exp(fc[0] + fc[1] * math.log(max(m, 1.0))))
        return max(own, map_fit_s(m))

    def refits(m0, m1):
        """Full refits of every model as its rows grow from m0 to m1 times its rows at day ``end_day``."""
        tot = 0.0
        for _k, m in nq.items():
            if not m:
                continue
            x = m * m0
            while x * GROW <= m * m1:
                x *= GROW
                tot += fit_s(x)
        return tot

    T1 = 365.0 / max(end_day, 1.0)                              # year 1's end in units of the run's end
    measured = float(w.sum())
    # rest of year 1 (stopped runs), then years 2..Y; time t in units of the run's end, rows n_end * t
    n_end = float(n.max())

    def searches(t0, t1):
        if t1 <= t0:
            return 0.0
        r = rate * end_day / 365.0                              # decisions per unit of t
        return r * c_late * (n_end / n_late) ** b * (t1 ** (b + 1) - t0 ** (b + 1)) / (b + 1)

    out = dict(decisions=len(L), first_day=float(day.min()), last_day=float(day.max()), rate=rate, b=b,
               late_search_cpu_s=c_late, late_rows=n_late, rows_end=n_end, measured_h=measured / 3600,
               measured_fit_h=float(f.sum()) / 3600, fit_curve=fc, fit_points=len(pts))
    for Y in years:
        rest1 = searches(1.0, T1) + refits(1.0, T1)
        later = searches(T1, Y * T1) + refits(T1, Y * T1)
        out[f"y{Y}_h"] = (measured + rest1 + later) / 3600
        out[f"y{Y}_parts_h"] = dict(measured=measured / 3600, rest_of_year1=rest1 / 3600, years_after=later / 3600)
    return out


def main(argv):
    run_dir, pout = Path(argv[0]), Path(argv[1])
    P = json.loads((pout / "paired605.json").read_text())
    runs = [r for r in P["runs"] if r.get("status") == "done" and r.get("cpu_s")]
    rep = dict(runs={}, per_lab={}, totals={}, method=__doc__.split("Round 7's method")[1].strip())
    for r in runs:
        lab, pol, seed = r["lab"], r["policy"], r["seed"]
        end = float(r.get("days_run") or 365.0)
        cpu_wall = r["cpu_s"] / r["wall_s"] if r.get("wall_s") else 1.0
        e = dict(cpu_h=r["cpu_s"] / 3600, wall_h=(r.get("wall_s") or 0) / 3600, end_day=end,
                 cpu_per_wall=round(cpu_wall, 3), camps={})
        dec_h = 0.0
        for k in CAMPS:
            pr = project(decisions(run_dir, lab, k, pol, seed), cpu_wall, end, YEARS)
            if pr:
                e["camps"][k] = pr
                dec_h += pr["measured_h"]
        e["engine_h"] = max(e["cpu_h"] - dec_h, 0.0)
        eng1 = e["engine_h"] * 365.0 / end
        for Y in YEARS:
            e[f"y{Y}_h"] = eng1 * Y + sum(c[f"y{Y}_h"] for c in e["camps"].values())
        rep["runs"][r["name"]] = e
    for lab in LABS:
        for pol in POLS:
            es = [e for nm, e in rep["runs"].items() if nm.startswith(f"{lab}_{pol}_s")]
            if not es:
                continue
            a = dict(seeds=len(es), stopped=[e["end_day"] for e in es if e["end_day"] < 365.0 - 1e-6])
            for Y in YEARS:
                m = float(np.mean([e[f"y{Y}_h"] for e in es]))
                a[f"y{Y}_per_run_h"] = m
                for S in SEEDS:
                    a[f"y{Y}_x{S}_h"] = m * S
            rep["per_lab"][f"{lab}|{pol}"] = a
    for pol in POLS:
        for Y in YEARS:
            for S in SEEDS:
                v = [rep["per_lab"].get(f"{lab}|{pol}", {}).get(f"y{Y}_x{S}_h") for lab in LABS]
                if all(x is not None for x in v):
                    rep["totals"][f"{pol}|y{Y}|x{S}"] = float(sum(v))
    (pout / "cost605.json").write_text(json.dumps(rep, indent=1))

    L = ["### CPU-hours a run (this runner, one thread a run)", "",
         "| Run | Ended on day | CPU-h measured (engine / decisions) | One year | Three years | Five years |",
         "|---|---|---|---|---|---|"]
    for nm, e in rep["runs"].items():
        dec = e["cpu_h"] - e["engine_h"]
        L.append(f"| {nm} | {e['end_day']:.0f} | {e['cpu_h']:.2f} ({e['engine_h']:.2f} / {dec:.2f}) | {e['y1_h']:.2f} | "
                 f"{e['y3_h']:.1f} | {e['y5_h']:.1f} |")
    L += ["", "### The full rerun: CPU-hours per lab (mean run times seeds)", "",
          "| Lab | Planner | Runs behind it | Year 1 a run | 1 y, 12 seeds | 1 y, 16 seeds | 3 y, 12 | 3 y, 16 | 5 y, 12 | 5 y, 16 |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for key, a in rep["per_lab"].items():
        lab, pol = key.split("|")
        st = f" ({len(a['stopped'])} stopped, carried on)" if a["stopped"] else ""
        L.append(f"| {LAB_LABEL[lab]} | {LABEL[pol]} | {a['seeds']}{st} | {a['y1_per_run_h']:.2f} | "
                 + " | ".join(f"{a[f'y{Y}_x{S}_h']:.0f}" for Y in YEARS for S in SEEDS) + " |")
    L += ["", "Both labs together:", "", "| Planner | 1 y, 12 seeds | 1 y, 16 seeds | 3 y, 12 | 3 y, 16 | 5 y, 12 | 5 y, 16 |",
          "|---|---|---|---|---|---|---|"]
    for pol in POLS:
        v = [rep["totals"].get(f"{pol}|y{Y}|x{S}") for Y in YEARS for S in SEEDS]
        if all(x is not None for x in v):
            L.append(f"| {LABEL[pol]} | " + " | ".join(f"{x:.0f}" for x in v) + " |")
    L += ["", "Per campaign: decisions, the pace of the last 60 days, the growth b of a search's CPU with rows, the full "
          "refit time against rows (the larger of the run's own fit log and round 7's MAP benchmark), rows at the end:", "",
          "| Run | Campaign | Decisions (days) | A year at the late pace | b | Late search CPU s (rows) | Refit s at 100 / 400 rows | Rows at the end |",
          "|---|---|---|---|---|---|---|---|"]
    for nm, e in rep["runs"].items():
        for k, c in e["camps"].items():
            fc = c["fit_curve"]
            ft = " / ".join(f"{max(0.0 if not fc else math.exp(fc[0] + fc[1] * math.log(m)), map_fit_s(m)):.1f}"
                            for m in (100, 400))
            L.append(f"| {nm} | {k} | {c['decisions']} ({c['first_day']:.0f}–{c['last_day']:.0f}) | {c['rate']:.0f} | "
                     f"{c['b']:.2f} | {c['late_search_cpu_s']:.1f} ({c['late_rows']:.0f}) | {ft} | {c['rows_end']:.0f} |")
    L += ["", "Method: " + " ".join(rep["method"].split())]
    (pout / "cost605.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1:])
