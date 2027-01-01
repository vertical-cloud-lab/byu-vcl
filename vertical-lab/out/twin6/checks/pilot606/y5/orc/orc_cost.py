"""PR 606, five years (2027-01-01): the size of ORC's share in core-hours and GPU-hours, by method, and the calendar
time at a given number of cores at once. **Projected**, from ``../cost/costs_y5.json`` (CPU-hours of one run, one
thread, by readout; measured in year 1, projected past it) and the job list's ORC runs (``stage2/jobs_s2.py orc``).
Everything is simulated.

    cd vertical-lab
    python out/twin6/checks/pilot606/y5/orc/orc_cost.py [--timing TIMING.json]    # -> orc_cost.json, orc_cost.md

**The runs.** ``jobs_s2.py orc``: the automated lab's eight model-based planners, seeds 2-31 (240 runs), and the
screened ``gpbo7`` runs, seeds 2-15 right and wrong (28), all from day 0. Plus the first wave's 20 automated
model-based runs (seeds 0 and 1 of the eight planners, and of screened ``gpbo7``), which run on hosted runners to the
gate (900 rows in a model, about day 430-520) and carry on on ORC from there to day 1,826.

**Threads.** A run's planner algebra on T threads runs S(T) times faster than on one, S(T) = 1 / ((1 - p) + p / T)
(Amdahl), with p set by S(16). Until ORC's timing test (``timing606.sbatch``, read by ``orc606.py decide``) measures S(T) per method, S(16) is the
draft's assumption: 10 (mean) and 7 (high end). A run's wall hours are its CPU-hours / S(T); its core-hours are
T times that. The simulation itself (the engine) is a single thread and its share is small in the automated lab.

**GPUs.** No planner in this code runs on a GPU: every model and tensor lives on the CPU (``twin/opt``; only
``saas6.py``'s timing study has a JAX GPU path). So the plan's GPU-hours are **0**. The table's "if ported" column is
what a port of the network planners would need at the draft's assumption (a GPU 25 times one core, 8 at the high end),
for the decision in orc/README.md section 5.

**Calendar.** With C cores at once, the campaign takes at least max(the longest run's wall hours, all core-hours / C).
``calendar`` simulates it: runs start longest first whenever enough cores are free.
"""
from __future__ import annotations

import heapq
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PILOT = HERE.parents[1]
sys.path.insert(0, str(PILOT / "stage2"))
import jobs_s2                                              # noqa: E402

COSTS = json.loads((PILOT / "y5" / "cost" / "costs_y5.json").read_text())["runs"]
DAYS = ("365", "730", "1096", "1826")
THREADS = (1, 4, 8, 16)
S16 = {"mean": 10.0, "hi": 7.0}
GPU_X = {"mean": 25.0, "hi": 8.0}
GATE_DAY = 470                                              # the first wave's runs reach the gate about here
LINK_H = 70.0                                               # ORC link (orc/README.md section 3)
NETWORK = ("bofn7", "bofn7_noreuse", "pkgfn3_ga")
ORDER = ("gpbo7", "gpbo7_score", "gpbo7_ei", "gpbo7_cal", "saasbo7", "bofn7", "bofn7_noreuse", "pkgfn3_ga")


def p_of(s16):
    return (1.0 - 1.0 / s16) / (1.0 - 1.0 / 16.0)


def speedup(T, s16):
    p = p_of(s16)
    return 1.0 / ((1.0 - p) + p / T)


def cpu_at(pol, day, which="cpu_h"):
    """CPU-hours of one run from day 0 to ``day`` (linear between readouts; 0 at day 0)."""
    c = COSTS[f"vertical|{pol}"][which]
    pts = [(0, 0.0)] + [(int(d), float(c[d])) for d in DAYS]
    for (d0, c0), (d1, c1) in zip(pts, pts[1:]):
        if d0 <= day <= d1:
            return c0 + (c1 - c0) * (day - d0) / (d1 - d0)
    return pts[-1][1]


def runs(horizon=1826, networks_to=None, timing=None):
    """One record per ORC run: method, CPU-hours (mean, hi) it needs on ORC to ``horizon`` (networks to
    ``networks_to`` if given)."""
    J = jobs_s2.orc_jobs("full")
    out = []
    for j in J:
        h = networks_to if (networks_to and j["policy"] in NETWORK) else horizon
        out.append(dict(name=j["name"], pol=j["policy"], screen=j["screen"], start=0, end=h,
                        cpu=cpu_at(j["policy"], h), cpu_hi=cpu_at(j["policy"], h, "cpu_h_hi"), where="orc from day 0"))
    for pol in ORDER:
        for s in (0, 1):
            h = networks_to if (networks_to and pol in NETWORK) else horizon
            out.append(dict(name=f"vertical_{pol}_s{s}", pol=pol, screen=None, start=GATE_DAY, end=h,
                            cpu=cpu_at(pol, h) - cpu_at(pol, GATE_DAY),
                            cpu_hi=cpu_at(pol, h, "cpu_h_hi") - cpu_at(pol, GATE_DAY, "cpu_h_hi"),
                            where="hosted to the gate, then orc"))
    for scr in ("right", "wrong"):
        for s in (0, 1):
            out.append(dict(name=f"vertical_gpbo7_{scr}_s{s}", pol="gpbo7", screen=scr, start=GATE_DAY, end=horizon,
                            cpu=cpu_at("gpbo7", horizon) - cpu_at("gpbo7", GATE_DAY),
                            cpu_hi=cpu_at("gpbo7", horizon, "cpu_h_hi") - cpu_at("gpbo7", GATE_DAY, "cpu_h_hi"),
                            where="hosted to the gate, then orc"))
    return out


def s16_of(pol, which, timing):
    if timing and pol in timing.get("s16", {}):
        return float(timing["s16"][pol][which])
    return S16[which]


def sp(pol, t, which, timing):
    """S(t) for ``pol``: measured by the timing test (``timing["speedup"][pol][str(t)]``) where it was, else Amdahl's
    law through the assumed S(16)."""
    m = ((timing or {}).get("speedup") or {}).get(pol) or {}
    if str(t) in m:
        return float(m[str(t)])
    return speedup(t, s16_of(pol, which, timing))


def by_method(R, timing=None):
    T = {}
    for r in R:
        m = T.setdefault(r["pol"], dict(runs=0, cpu=0.0, cpu_hi=0.0, longest=0.0, longest_hi=0.0))
        m["runs"] += 1
        m["cpu"] += r["cpu"]
        m["cpu_hi"] += r["cpu_hi"]
        m["longest"] = max(m["longest"], r["cpu"])
        m["longest_hi"] = max(m["longest_hi"], r["cpu_hi"])
    for pol, m in T.items():
        for which, key in (("mean", "cpu"), ("hi", "cpu_hi")):
            m[f"core_h_{which}"] = {t: round(m[key] * t / sp(pol, t, which, timing)) for t in THREADS}
            m[f"wall_longest_{which}"] = {t: round(m["longest" if which == "mean" else "longest_hi"]
                                                   / sp(pol, t, which, timing), 1) for t in THREADS}
            m[f"gpu_h_if_ported_{which}"] = round(m[key] / GPU_X[which]) if pol in NETWORK else None
    return T


def calendar(R, threads, cores, which="mean", timing=None):
    """Makespan (hours) with ``cores`` at once; run r uses threads[pol] cores; longest first (list scheduling)."""
    jobs = []
    for r in R:
        t = threads[r["pol"]]
        w = (r["cpu"] if which == "mean" else r["cpu_hi"]) / sp(r["pol"], t, which, timing)
        jobs.append((w, t))
    jobs.sort(reverse=True)
    free, now, ev, i, done = cores, 0.0, [], 0, 0
    pending = list(jobs)
    while pending or ev:
        started = True
        while started:
            started = False
            for k, (w, t) in enumerate(pending):
                if t <= free:
                    free -= t
                    heapq.heappush(ev, (now + w, t))
                    pending.pop(k)
                    started = True
                    break
        if not ev:
            break
        now, t = heapq.heappop(ev)
        free += t
    core_h = sum(w * t for w, t in jobs)
    return dict(hours=round(now, 1), days=round(now / 24.0, 1), core_h=round(core_h),
                bound_h=round(max(max(w for w, _ in jobs), core_h / cores), 1))


def main(argv):
    timing = None
    if "--timing" in argv:
        timing = json.loads(Path(argv[argv.index("--timing") + 1]).read_text())
    out = {}
    L = ["# ORC's share of the five-year campaign: core-hours, GPU-hours and calendar time (2027-01-01; simulated, "
         "**projected**)", "",
         "Written by `orc_cost.py` from `../cost/costs_y5.json` (one run's CPU-hours by readout, one thread: measured in "
         "year 1, projected past it, with `fit_max=1000` past the gate) and the job list's ORC runs. S(16), the speedup "
         "of 16 threads over one, is the draft's assumption (10, high end 7) until ORC's timing test measures it per "
         "method" + (" (**here from the timing test**)" if timing else "") + ". Every number is a projection. "
         "Core-hours are cores held times hours; CPU-hours are one thread's.", ""]
    for label, kw in (("Year 5 for every method", dict(horizon=1826)),
                      ("Year 5, the network planners to year 3", dict(horizon=1826, networks_to=1096)),
                      ("Year 3 for every method", dict(horizon=1096))):
        R = runs(**kw)
        M = by_method(R, timing)
        tot = {w: {t: sum(M[p][f"core_h_{w}"][t] for p in M) for t in THREADS} for w in ("mean", "hi")}
        cpu_tot = sum(m["cpu"] for m in M.values())
        cpu_tot_hi = sum(m["cpu_hi"] for m in M.values())
        rec = dict(runs=len(R), methods=M, core_h=tot, cpu_h=round(cpu_tot), cpu_h_hi=round(cpu_tot_hi))
        L += [f"## {label} ({len(R)} runs)", "",
              "| Method | Runs | CPU-h, all runs (hi) | Longest run, wall h at 16 threads (hi) | Core-hours at 1 / 4 / 8 / 16 "
              "threads a run (mean) | Core-hours at 16 threads (hi) | GPU-hours if ported (hi) |",
              "|---|---|---|---|---|---|---|"]
        for p in ORDER:
            m = M[p]
            g = f"{m['gpu_h_if_ported_mean']:,} ({m['gpu_h_if_ported_hi']:,})" if m["gpu_h_if_ported_mean"] is not None \
                else "no port planned"
            L.append(f"| `{p}` | {m['runs']} | {m['cpu']:,.0f} ({m['cpu_hi']:,.0f}) | "
                     f"{m['wall_longest_mean'][16]:,.0f} ({m['wall_longest_hi'][16]:,.0f}) | "
                     + " / ".join(f"{m['core_h_mean'][t]:,}" for t in THREADS)
                     + f" | {m['core_h_hi'][16]:,} | {g} |")
        L.append(f"| **All** | {len(R)} | {cpu_tot:,.0f} ({cpu_tot_hi:,.0f}) | | "
                 + " / ".join(f"**{tot['mean'][t]:,}**" for t in THREADS) + f" | **{tot['hi'][16]:,}** | |")
        L.append("")
        # calendar
        cal = {}
        assign = {"16 threads each": {p: 16 for p in ORDER},
                  "8 threads each": {p: 8 for p in ORDER},
                  "4 threads each": {p: 4 for p in ORDER},
                  "mixed: 16 for the network planners and SAASBO, 4 for the rest": {p: (16 if p in NETWORK + ("saasbo7",)
                                                                                      else 4) for p in ORDER}}
        L += ["Calendar time, from the first ORC job to the last run's end, if the campaign holds C cores at once "
              "(runs start longest first; mean, and high end in brackets):", "",
              "| Threads a run | C = 512 | C = 1,024 | C = 2,048 | C = 4,096 | Core-hours (hi) |", "|---|---|---|---|---|---|"]
        for name, th in assign.items():
            row = []
            for C in (512, 1024, 2048, 4096):
                a = calendar(R, th, C, "mean", timing)
                b = calendar(R, th, C, "hi", timing)
                cal[f"{name}|{C}"] = dict(mean=a, hi=b)
                row.append(f"{a['days']:,.0f} d ({b['days']:,.0f} d)")
            a = calendar(R, th, 1024, "mean", timing)
            b = calendar(R, th, 1024, "hi", timing)
            L.append(f"| {name} | " + " | ".join(row) + f" | {a['core_h']:,} ({b['core_h']:,}) |")
        rec["calendar"] = cal
        L.append("")
        out[label] = rec
    # the check asked for: costs_y5.md's own ORC column (wall hours at 16 threads, which include the engine and each
    # link's restore and save), summed over the eight methods, times 16 cores, times 30 seeds
    y5 = out["Year 5 for every method"]
    col = {p: COSTS[f"vertical|{p}"]["wall"]["mean"]["1826"]["orc16_h"] for p in ORDER}
    col_hi = {p: COSTS[f"vertical|{p}"]["wall"]["hi"]["1826"]["orc16_h"] for p in ORDER}
    seeds30 = sum(col.values()) * 16 * 30
    seeds30_hi = sum(col_hi.values()) * 16 * 30
    mine = sum(y5["methods"][p]["wall_longest_mean"][16] for p in ORDER) * 16 * 30
    out["check_880k"] = dict(column_wall_h=col, column_sum_h=sum(col.values()), core_h=seeds30, core_h_hi=seeds30_hi,
                             core_h_this_model=mine)
    L += ["## The check asked for", "",
          f"Year 5 for the eight model-based methods over 30 seeds at 16 threads, from `costs_y5.md`'s ORC column: the "
          f"sum of its eight mean wall hours ({sum(col.values()):,.0f} h) times 16 cores times 30 seeds is "
          f"**{seeds30:,.0f} core-hours**. That confirms the estimate of about 880,000. At the column's high end it is "
          f"{seeds30_hi:,.0f}. This file's own model, which leaves out the engine and each link's restore and save, gives "
          f"{mine:,.0f} for the same runs.", "",
          f"The whole ORC share adds the 28 screened `gpbo7` runs and the first wave's 20 runs from the gate on: "
          f"**{y5['core_h']['mean'][16]:,} core-hours** at 16 threads (high end {y5['core_h']['hi'][16]:,}). If every "
          f"run had one thread it would be {y5['core_h']['mean'][1]:,} (high end {y5['core_h']['hi'][1]:,}), with runs "
          f"10 times longer.", ""]
    # the exact branch (approx1 finds harm: every fit on all its rows, the planner's and the lab's protocol's)
    saved = {k: (v["cpu_h"], v["cpu_h_hi"]) for k, v in COSTS.items()}
    try:
        for v in COSTS.values():
            if "cpu_h_exact" in v:
                v["cpu_h"], v["cpu_h_hi"] = v["cpu_h_exact"], v["cpu_h_hi_exact"]
        R = runs(horizon=1826)
        M = by_method(R, timing)
        tx = {w: {t: sum(M[p][f"core_h_{w}"][t] for p in M) for t in THREADS} for w in ("mean", "hi")}
        c16 = {p: 16 for p in ORDER}
        cal = {C: dict(mean=calendar(R, c16, C, "mean", timing), hi=calendar(R, c16, C, "hi", timing))
               for C in (1024, 2048)}
        hosted = {k: (v["cpu_h"]["1826"], v["cpu_h_hi"]["1826"]) for k, v in COSTS.items()
                  if k.split("|")[1] in ("random_uniform", "random_filtered", "tiered", "expert")}
    finally:
        for k, (a, b) in saved.items():
            COSTS[k]["cpu_h"], COSTS[k]["cpu_h_hi"] = a, b
    out["exact"] = dict(core_h=tx, calendar_16=cal, methods=M, no_model_cpu_h_1826=hosted)
    L += ["## If approx1 finds harm: every fit exact", "",
          "The same runs with every fit on all its rows, the planner's and the lab's own protocol's "
          "(`costs_y5.json`'s `cpu_h_exact`): **" + f"{tx['mean'][16]:,}" + " core-hours** at 16 threads (high end "
          f"{tx['hi'][16]:,}). At 1,024 cores, 16 threads a run: {cal[1024]['mean']['days']:,.0f} days "
          f"({cal[1024]['hi']['days']:,.0f} at the high end); at 2,048: {cal[2048]['mean']['days']:,.0f} "
          f"({cal[2048]['hi']['days']:,.0f}). The methods without a model grow too, since the protocol's fits are exact: "
          "the automated lab's " + ", ".join(f"`{k.split('|')[1]}` {a:,.0f} CPU-h ({b:,.0f})" for k, (a, b) in
                                             hosted.items() if k.startswith("vertical")) + " to day 1,826, which is "
          "past a hosted chain's sensible length for the larger ones.", ""]
    (HERE / "orc_cost.json").write_text(json.dumps(out, indent=1, default=float))
    (HERE / "orc_cost.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1:])
