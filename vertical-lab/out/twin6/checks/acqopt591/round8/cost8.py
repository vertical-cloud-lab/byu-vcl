"""Round 8's cost (issue 591, item 7): CPU-hours a run measured in the paired year, and projected to three and five
years at 12 and 16 seeds, for each arm and lab. Everything is simulated; CPU-hours are this runner's (one thread a run).

    cd vertical-lab
    python out/twin6/checks/acqopt591/round8/cost8.py RUN_DIR PAIRED_OUT

Reads ``PAIRED_OUT/paired8.json`` and ``gpbo7``'s decision logs (``RUN_DIR/logs_<lab>_gpbo7_s<seed>/<campaign>_gpbo7_
s<seed>/decisions.jsonl``, one record a search, with its wall seconds and rows). Writes ``PAIRED_OUT/cost8.json`` and
``PAIRED_OUT/cost8.md``.

Measured: each run's own CPU (``cpu_run_s``: the engine, the HPC stream and the planner; the recommendation hook is
timed apart and left out), one year.

Projected (stated in the report):

* **The engine** (random search's CPU on the same seed and lab, which has no model): the same every year.
* **`gpbo7`'s searches** (round 7's ``cost7.py`` method): after year 1, searches at year 1's rate over its last 60
  days; rows grow linearly with time; a search's CPU grows as rows^b, b fitted on year 1's searches (log-log, rows >=
  30); hyperparameter refits at every 10 % growth at round 7's MAP fit time against rows (``round7/fitcost``).
* **The other planners' own work** (old `gpbo`'s, filtered random search's: the run's CPU less random search's on the
  same seed): it grows with rows, taken as linear in rows (b = 1), so year y costs y times year 1's.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "round7"))
import cost7 as C7                                     # noqa: E402

LABS, LAB_LABEL, CAMPS = C7.LABS, C7.LAB_LABEL, C7.CAMPS
ARMS = ("gpbo7", "gpbo", "random_filtered", "random_uniform")
LABEL = dict(gpbo7="gpbo7", gpbo="old gpbo", random_filtered="filtered random", random_uniform="random")
GROW = 1.10
YEARS = (3, 5)
WARM = 0.66      # warm/warm8.md: a 3-pick search's GA CPU with picks 2-3 warm-started (25 generations) over cold, 0.65-0.67


def decisions(run_dir, lab, camp, seed):
    p = Path(run_dir) / f"logs_{lab}_gpbo7_s{seed}" / f"{camp}_gpbo7_s{seed}" / "decisions.jsonl"
    if not p.exists():
        return []
    out = []
    for line in p.read_text().splitlines():
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            pass
    return out


def gpbo7_years(L, cpu_wall, Y, map_n, map_s, map_slope, end=365.0, warm=1.0):
    """Year 1's searches (CPU s), and years 2..Y's searches and refits (CPU s) for one campaign, as cost7; searches
    in later years at the rate of the year's last 60 days (days ``end`` - 60 to ``end``; none there, none later).
    ``warm``: the factor on later years' search CPU (warm-started later picks, ``bo7._BO7.WARM_GENS``)."""
    w = np.array([d["wall_s"] for d in L]) * cpu_wall
    n = np.array([max(d["n_base"], 1) for d in L], float)
    day = np.array([d["day"] for d in L])
    ok = n >= 30
    b = max(float(np.polyfit(np.log(n[ok]), np.log(w[ok]), 1)[0]), 0.0) if ok.sum() >= 10 else 0.5
    late = day >= end - 60.0
    n1 = float(n.max())
    if late.any():
        c_late, n_late = float(w[late].mean()), float(n[late].mean())
        rate = late.sum() / 60.0 * 365.0
    else:
        c_late, n_late, rate = 0.0, n1, 0.0
    integ = (Y ** (b + 1) - 1) / (b + 1)
    s2y = warm * rate * c_late * (n1 / n_late) ** b * integ
    rf = 0.0
    for k, m in (L[-1].get("n_q") or {}).items():
        i = 1
        while m * GROW ** i <= Y * m:
            rf += C7.loglog(map_n, map_s, m * GROW ** i, slope_hi=map_slope)
            i += 1
    return dict(search_1y=float(w.sum()), search_2y=s2y, refit_2y=rf, b=b, rate=rate, c_late=c_late, n_late=n_late,
                rows_end=n1, searches=len(L), wall_median=float(np.median(w)))


def main(argv):
    run_dir, pout = Path(argv[0]), Path(argv[1])
    P = json.loads((pout / "paired8.json").read_text())
    fit = json.loads((HERE.parent / "round7" / "fitcost" / "fitcost.json").read_text())["fit_vs_rows"]
    map_n = [r["n"] for r in fit if r["n"] >= 100]
    map_s = [r["map_fit_cpu"] for r in fit if r["n"] >= 100]
    map_slope = (math.log(map_s[-1]) - math.log(map_s[-2])) / (math.log(map_n[-1]) - math.log(map_n[-2]))
    runs = [r for r in P["runs"] if r.get("status") == "done" and (r.get("think") or {}).get("cpu_run_s")]
    cpu = {(r["lab"], r["policy"], r["seed"]): r["think"]["cpu_run_s"] for r in runs}
    hook = {(r["lab"], r["policy"], r["seed"]): r["think"].get("cpu_hook_s") for r in runs}
    wall = {(r["lab"], r["policy"], r["seed"]): r.get("wall_s") for r in runs}
    rep = dict(measured={}, projected={}, gpbo7={}, assumptions={})
    for lab in LABS:
        for pol in ARMS:
            ks = sorted(k for k in cpu if k[0] == lab and k[1] == pol)
            if not ks:
                continue
            h = [cpu[k] / 3600 for k in ks]
            rep["measured"][f"{lab}/{pol}"] = dict(seeds=[k[2] for k in ks], cpu_h=[round(x, 3) for x in h],
                                                   hook_h=[round((hook[k] or 0) / 3600, 3) for k in ks],
                                                   mean=float(np.mean(h)), x12=12 * float(np.mean(h)),
                                                   x16=16 * float(np.mean(h)))
    eng_mean = {lab: float(np.mean([cpu[k] for k in cpu if k[0] == lab and k[1] == "random_uniform"]))
                for lab in LABS if any(k[0] == lab and k[1] == "random_uniform" for k in cpu)}
    for lab in LABS:
        for pol in ARMS:
            ks = sorted(k for k in cpu if k[0] == lab and k[1] == pol)
            if not ks or (lab not in eng_mean and pol != "gpbo7"):
                continue
            per_seed = {}
            for k in ks:
                seed = k[2]
                eng = cpu.get((lab, "random_uniform", seed), eng_mean.get(lab))     # None only for gpbo7 (not used)
                out = {}
                for Y in YEARS:
                    if pol == "gpbo7":
                        cw = cpu[k] / wall[k] if wall.get(k) else 1.0
                        Ls = [L for L in (decisions(run_dir, lab, c, seed) for c in CAMPS) if L]
                        parts = [gpbo7_years(L, cw, Y, map_n, map_s, map_slope) for L in Ls]
                        s1 = sum(p_["search_1y"] for p_ in parts)
                        eng1 = max(cpu[k] - s1, 0.0)
                        tot = cpu[k] + sum(p_["search_2y"] + p_["refit_2y"] for p_ in parts) + (Y - 1) * eng1
                        pw = [gpbo7_years(L, cw, Y, map_n, map_s, map_slope, warm=WARM) for L in Ls]
                        out[f"{Y}y_warm_h"] = (cpu[k] - (1 - WARM) * s1 + sum(p_["search_2y"] + p_["refit_2y"]
                                                                             for p_ in pw) + (Y - 1) * eng1) / 3600
                        if Y == 5:
                            rep["gpbo7"][f"{lab}/s{seed}"] = dict(
                                cpu_h_1y=cpu[k] / 3600, search_h_1y=s1 / 3600, rest_h_1y=eng1 / 3600,
                                per={c: {kk: (round(v, 3) if isinstance(v, float) else v) for kk, v in p_.items()}
                                     for c, p_ in zip([c for c in CAMPS if decisions(run_dir, lab, c, seed)], parts)})
                    else:
                        own = max(cpu[k] - eng, 0.0)
                        tot = Y * eng + own * Y * (Y + 1) / 2.0
                    out[f"{Y}y_h"] = tot / 3600
                per_seed[seed] = out
            m = {f"{Y}y": float(np.mean([v[f"{Y}y_h"] for v in per_seed.values()])) for Y in YEARS}
            if pol == "gpbo7":
                m.update({f"{Y}y_warm": float(np.mean([v[f"{Y}y_warm_h"] for v in per_seed.values()])) for Y in YEARS})
            rep["projected"][f"{lab}/{pol}"] = dict(per_seed=per_seed, **{f"{key}_mean": v for key, v in m.items()},
                                                    **{f"{key}_x12": 12 * v for key, v in m.items()},
                                                    **{f"{key}_x16": 16 * v for key, v in m.items()})
    rep["assumptions"] = dict(map_fit=list(zip(map_n, map_s)), map_slope_past_800=round(map_slope, 2), growth=GROW,
                              engine_h_1y={lab: v / 3600 for lab, v in eng_mean.items()})
    (pout / "cost8.json").write_text(json.dumps(rep, indent=1, default=float))

    L = ["### Measured: CPU-hours a run, one year (this runner, one thread a run)", "",
         "The run's own CPU: engine, HPC stream (64x) and planner. The recommendation hook (item 4) is timed apart.", "",
         "| Lab | Planner | Seeds | CPU-h a run | Mean | 12 seeds | 16 seeds | Hook, CPU-h a run |",
         "|---|---|---|---|---|---|---|---|"]
    for key, m in rep["measured"].items():
        lab, pol = key.split("/")
        L.append(f"| {LAB_LABEL[lab]} | {LABEL[pol]} | {', '.join(map(str, m['seeds']))} | "
                 f"{', '.join(f'{x:.2f}' for x in m['cpu_h'])} | {m['mean']:.2f} | {m['x12']:.1f} | {m['x16']:.1f} | "
                 f"{', '.join(f'{x:.2f}' for x in m['hook_h'])} |")
    L += ["", "### Projected: three and five years, 12 and 16 seeds (CPU-hours)", "",
          "From the measured year (above), by the rules in `cost8.py`'s docstring. `gpbo7`, warm: the same with its "
          f"later picks warm-started (`bo7._BO7.WARM_GENS = 25`; a search's GA CPU x {WARM}, from `warm/warm8.md`).", "",
          "| Lab | Planner | Seeds | 3 years, a seed | 12 seeds | 16 seeds | 5 years, a seed | 12 seeds | 16 seeds |",
          "|---|---|---|---|---|---|---|---|---|"]
    for key, p in rep["projected"].items():
        lab, pol = key.split("/")
        sd = ", ".join(map(str, sorted(p["per_seed"])))
        L.append(f"| {LAB_LABEL[lab]} | {LABEL[pol]} | {sd} | {p['3y_mean']:.1f} | {p['3y_x12']:.0f} | {p['3y_x16']:.0f} | "
                 f"{p['5y_mean']:.1f} | {p['5y_x12']:.0f} | {p['5y_x16']:.0f} |")
        if pol == "gpbo7":
            L.append(f"| {LAB_LABEL[lab]} | gpbo7, warm | {sd} | {p['3y_warm_mean']:.1f} | {p['3y_warm_x12']:.0f} | "
                     f"{p['3y_warm_x16']:.0f} | {p['5y_warm_mean']:.1f} | {p['5y_warm_x12']:.0f} | {p['5y_warm_x16']:.0f} |")
    L += ["", "`gpbo7`, year 1 and its searches (from its decision logs):", "",
          "| Run | CPU-h, year 1 (searches / rest) | Campaign | Searches | A year, at the last 60 days' rate | b "
          "| Late CPU s a search (rows) | Rows at the end |", "|---|---|---|---|---|---|---|---|"]
    for key, g in rep["gpbo7"].items():
        lab, seed = key.split("/")
        for camp, c in g["per"].items():
            L.append(f"| {LAB_LABEL[lab]}, {seed} | {g['cpu_h_1y']:.2f} ({g['search_h_1y']:.2f} / {g['rest_h_1y']:.2f}) | "
                     f"{camp} | {c['searches']} | {c['rate']:.0f} | {c['b']:.2f} | {c['c_late']:.1f} ({c['n_late']:.0f}) | "
                     f"{c['rows_end']:.0f} |")
    (pout / "cost8.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1:])
