"""Round 7's cost (issue 591, step 8): CPU-hours a run measured in the paired check, and a projection to the full
rerun (16 seeds, both labs, five years, as round 6c). Everything is simulated; CPU-hours are this runner's
(AMD EPYC 9V74, one thread a run), not the 9V45 reference machine's.

    cd vertical-lab
    python out/twin6/checks/acqopt591/round7/cost7.py RUN_DIR PAIRED_OUT [SAAS_COST_JSON]

Reads ``PAIRED_OUT/paired7.json`` (each run's CPU and wall seconds), ``gpbo7``'s decision logs in
``RUN_DIR/logs_<lab>/<campaign>_gpbo7_s<seed>/decisions.jsonl``, ``fitcost/fitcost.json`` (MAP and NUTS fit time
against rows) and the frozen points' ``saas_search`` timings in ``points/``. Writes ``PAIRED_OUT/cost7.json`` and
``PAIRED_OUT/cost7.md``.

Measured: each arm's CPU-hours a run for one year, times 12 and 16 seeds. Projected (stated assumptions, printed in
the report):

* ``gpbo7``, years 2-5: searches at year 1's rate over its last 60 days (the first months are the old planner's
  start, with no searches); rows grow linearly to five times year 1's; a search's CPU grows as rows^b, with b fitted
  on year 1's searches (log-log, rows >= 30, at least 0); hyperparameters
  refit at every 10 % growth, at fitcost's MAP fit time against rows (the 400 and 800 rows there are jittered copies,
  an upper end; past 800 rows the 400-800 slope is extended); the engine's own CPU (a run's CPU less its searches)
  five times year 1's.
* ``saasbo7``, one year: ``gpbo7``'s run with each search scaled by SAAS's measured search-time ratio at the frozen
  points (log-log in rows between them, extended past the last) and each refit a NUTS fit (measured times against
  rows, extended past the last measurement as rows^3, the Cholesky's order). Five years is not projected: past a few
  hundred rows it needs a switch to the MAP GP, as round 6's ``saasbo`` switched at 898 results.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
LABS = ("vertical", "conventional")
LAB_LABEL = {"vertical": "automated lab", "conventional": "conventional lab"}
CAMPS = ("flaime_al", "onr_cu")
GROW = 1.10        # refit at every 10 % more rows (bo7's REFIT_GROWTH)
YEARS = 5


def loglog(xs, ys, x, slope_hi=None):
    """Interpolate y(x) linearly in log-log through the points; past the last, extend with slope_hi (default: the
    last segment's slope); below the first, hold the first value."""
    xs, ys = np.log(np.asarray(xs, float)), np.log(np.asarray(ys, float))
    lx = math.log(max(x, 1.0))
    if lx <= xs[0]:
        return float(np.exp(ys[0]))
    if lx <= xs[-1]:
        return float(np.exp(np.interp(lx, xs, ys)))
    s = slope_hi if slope_hi is not None else (ys[-1] - ys[-2]) / (xs[-1] - xs[-2])
    return float(np.exp(ys[-1] + s * (lx - xs[-1])))


def decisions(run_dir, lab, camp, seed):
    p = Path(run_dir) / f"logs_{lab}" / f"{camp}_gpbo7_s{seed}" / "decisions.jsonl"
    if not p.exists():
        return []
    out = []
    for line in p.read_text().splitlines():
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            pass
    return out


def main(argv):
    run_dir, pout = Path(argv[0]), Path(argv[1])
    saas_late = json.loads(Path(argv[2]).read_text()) if len(argv) > 2 and Path(argv[2]).exists() else None
    P = json.loads((pout / "paired7.json").read_text())
    fit = json.loads((HERE / "fitcost" / "fitcost.json").read_text())["fit_vs_rows"]
    map_n = [r["n"] for r in fit if r["n"] >= 100]
    map_s = [r["map_fit_cpu"] for r in fit if r["n"] >= 100]
    map_slope = (math.log(map_s[-1]) - math.log(map_s[-2])) / (math.log(map_n[-1]) - math.log(map_n[-2]))
    # NUTS fit time against rows: fitcost's (25-100 rows) and the frozen points' per-quantity fits
    nuts = [(r["n"], r["nuts_fit_cpu"]) for r in fit if r.get("nuts_fit_cpu")]
    ratio = []
    for f in sorted((HERE / "points").glob("paired_d*/points.json")):
        for tag, p in json.loads(f.read_text()).items():
            for k, s in p.get("saas", {}).items():
                nuts.append((s["n_train"], s["saas_fit_cpu"]))
            ss = p.get("saas_search")
            if ss:
                n_mean = float(np.mean(list(ss["rows"].values())))
                ratio.append((n_mean, ss["search_wall"] / ss["map_search_wall"], tag))
    if saas_late:
        for k, s in saas_late["fits"].items():
            nuts.append((s["n"], s["nuts_fit_cpu"]))
    nuts.sort()
    # median per row count, then a running max so the curve never falls with rows
    nn = sorted({n for n, _ in nuts})
    nv = [float(np.median([t for m, t in nuts if m == n])) for n in nn]
    nv = list(np.maximum.accumulate(nv))
    ratio.sort()

    def nuts_s(n):
        return loglog(nn, nv, n, slope_hi=3.0)

    def ratio_at(n):
        return loglog([r[0] for r in ratio], [r[1] for r in ratio], n)

    runs = [r for r in P["runs"] if r.get("status") == "done" and r.get("cpu_s")]
    rep = dict(measured={}, gpbo7={}, saasbo7_1y={}, assumptions={})
    for lab in LABS:
        for pol in ("random_uniform", "gpbo", "gpbo7"):
            rs = [r for r in runs if r["lab"] == lab and r["policy"] == pol]
            if not rs:
                continue
            h = [r["cpu_s"] / 3600 for r in rs]
            rep["measured"][f"{lab}/{pol}"] = dict(seeds=[r["seed"] for r in rs], cpu_h=[round(x, 3) for x in h],
                                                   mean=float(np.mean(h)), max=float(np.max(h)),
                                                   x12=12 * float(np.mean(h)), x16=16 * float(np.mean(h)))
    for lab in LABS:
        for r in [r for r in runs if r["lab"] == lab and r["policy"] == "gpbo7"]:
            seed = r["seed"]
            cpu_wall = r["cpu_s"] / r["wall_s"] if r.get("wall_s") else 1.0
            tot_search, tot_saas_extra, yrs25, refit25, nuts_extra, per = 0.0, 0.0, 0.0, 0.0, 0.0, {}
            for camp in CAMPS:
                L = decisions(run_dir, lab, camp, seed)
                if not L:
                    continue
                w = np.array([d["wall_s"] for d in L]) * cpu_wall          # CPU s a search (the run's CPU/wall)
                n = np.array([max(d["n_base"], 1) for d in L], float)
                day = np.array([d["day"] for d in L])
                tot_search += float(w.sum())
                ok = n >= 30
                b = max(float(np.polyfit(np.log(n[ok]), np.log(w[ok]), 1)[0]), 0.0) if ok.sum() >= 10 else 0.5
                late = day >= day.max() - 60
                c_late, n_late = float(w[late].mean()), float(n[late].mean())
                n1 = float(n.max())
                S1 = len(L)
                rate = late.sum() / max(day.max() - max(day.min(), day.max() - 60), 1.0) * 365.0   # searches a year
                # years 2-5: `rate` searches a year, rows n1 * t at time t (years), CPU c_late * (n / n_late)^b
                integ = (YEARS ** (b + 1) - 1) / (b + 1)
                s25 = rate * c_late * (n1 / n_late) ** b * integ
                # refits at 10 % growth, per quantity, from year 1's rows to five times them
                q1 = L[-1]["n_q"]
                rf = 0.0
                for k, m in q1.items():
                    i = 1
                    while m * GROW ** i <= YEARS * m:
                        rf += loglog(map_n, map_s, m * GROW ** i, slope_hi=map_slope)
                        i += 1
                # saasbo7, year 1: each search scaled by SAAS's ratio at its rows; each refit a NUTS fit
                if ratio:
                    tot_saas_extra += float(sum(wi * (ratio_at(ni) - 1.0) for wi, ni in zip(w, n)))
                for d in L:
                    for k, ents in (d.get("fit_log") or {}).items():
                        for ent in ents:
                            if ent[1] == "fit":
                                nuts_extra += max(nuts_s(ent[0]) - ent[2], 0.0)
                yrs25 += s25
                refit25 += rf
                per[camp] = dict(searches=S1, rate=round(rate), b=round(b, 3), late_cpu_s=round(c_late, 1), late_rows=round(n_late),
                                 rows_end=int(n1), years2_5_search_h=round(s25 / 3600, 2), refits2_5_h=round(rf / 3600, 2))
            engine1 = max(r["cpu_s"] - tot_search, 0.0)
            five = r["cpu_s"] + yrs25 + refit25 + (YEARS - 1) * engine1
            rep["gpbo7"][f"{lab}/s{seed}"] = dict(cpu_h_1y=r["cpu_s"] / 3600, search_h_1y=tot_search / 3600,
                                                  engine_h_1y=engine1 / 3600, years2_5_search_h=yrs25 / 3600,
                                                  years2_5_refit_h=refit25 / 3600, five_y_h=five / 3600, per=per,
                                                  cpu_per_wall=round(cpu_wall, 3))
            rep["saasbo7_1y"][f"{lab}/s{seed}"] = dict(cpu_h=(r["cpu_s"] + tot_saas_extra + nuts_extra) / 3600,
                                                       search_extra_h=tot_saas_extra / 3600,
                                                       nuts_extra_h=nuts_extra / 3600)
    rep["assumptions"] = dict(map_fit=list(zip(map_n, map_s)), map_slope_past_800=round(map_slope, 2),
                              nuts_fit=list(zip(nn, [round(v, 1) for v in nv])), nuts_slope_past_last=3.0,
                              saas_search_ratio=[(round(a), round(b_, 1), t) for a, b_, t in ratio],
                              growth=GROW, years=YEARS)
    (pout / "cost7.json").write_text(json.dumps(rep, indent=1))

    L = ["### Measured: CPU-hours a run, one year (this runner, one thread a run)", "",
         "| Lab | Planner | Seeds | CPU-h a run | 12 seeds | 16 seeds |", "|---|---|---|---|---|---|"]
    lab_lbl = {"random_uniform": "random", "gpbo": "old gpbo", "gpbo7": "gpbo7"}
    for key, m in rep["measured"].items():
        lab, pol = key.split("/")
        L.append(f"| {LAB_LABEL[lab]} | {lab_lbl[pol]} | {', '.join(map(str, m['seeds']))} | "
                 f"{', '.join(f'{x:.2f}' for x in m['cpu_h'])} | {m['x12']:.1f} | {m['x16']:.1f} |")
    L += ["", "### Projected: `gpbo7` for five years, and `saasbo7` for one year", "",
          "| Run | CPU-h, year 1 (searches / engine) | Years 2-5: searches, refits (h) | Five years (h) | `saasbo7`, year 1 (h) |",
          "|---|---|---|---|---|"]
    for key, g in rep["gpbo7"].items():
        s = rep["saasbo7_1y"][key]
        lab, seed = key.split("/")
        L.append(f"| {LAB_LABEL[lab]}, {seed} | {g['cpu_h_1y']:.2f} ({g['search_h_1y']:.2f} / {g['engine_h_1y']:.2f}) | "
                 f"{g['years2_5_search_h']:.1f}, {g['years2_5_refit_h']:.1f} | {g['five_y_h']:.1f} | {s['cpu_h']:.1f} |")
    L += ["", "Per campaign (year 1's searches, the fitted growth b of a search's CPU with rows, the last 60 days' "
          "mean CPU a search):", "", "| Run | Campaign | Searches | A year, at the last 60 days' rate | b | Late CPU s a search (rows) | Rows at the end |",
          "|---|---|---|---|---|---|---|"]
    for key, g in rep["gpbo7"].items():
        lab, seed = key.split("/")
        for camp, c in g["per"].items():
            L.append(f"| {LAB_LABEL[lab]}, {seed} | {camp} | {c['searches']} | {c['rate']} | {c['b']:.2f} | {c['late_cpu_s']:.1f} "
                     f"({c['late_rows']}) | {c['rows_end']} |")
    a = rep["assumptions"]
    L += ["", "Inputs of the projection: MAP fit CPU s against rows " + ", ".join(f"{n}: {s:.1f}" for n, s in a["map_fit"])
          + f" (extended past 800 rows as rows^{a['map_slope_past_800']}); NUTS fit CPU s against rows "
          + ", ".join(f"{n}: {s:.0f}" for n, s in a["nuts_fit"]) + " (extended as rows^3); SAAS search time / MAP "
          "search time " + ", ".join(f"{r[1]}x at {r[0]} rows" for r in a["saas_search_ratio"]) + "."]
    (pout / "cost7.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1:])
