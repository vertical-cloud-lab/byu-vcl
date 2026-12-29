"""Round 6f's compute budget: the 17 plans as cut, by where they run, with the memory each ORC task asks for.

    python out/twin6/checks/r6f/budget.py          # budget.md and budget.json beside it

Read from the plans themselves (``out/twin6/slices/<plan>.json``, cut by ``slices/cut_r6c.sh``): their runs, CPU-hours
on the EPYC 9V45 (the speed the seconds are in) and their ``expected`` waves and wall-clock on 9V45s and on 7763s (2.1
times as slow). On Actions a wave is one dispatch of the workflow (5.2 h of runs); on ORC it is one Slurm task of
orc.sh (``TIME=24:00:00``, 23 h of runs), each job's next one carrying its runs on from their checkpoints, and 7763
stands for its Zen 3 nodes, whose own speed isn't measured. ``MEM`` is what a task of four runs needs at its peak, the
four saving at once at its end (notes 17.10); ``HOURS``, the plan's hours, is what its submit line sets. Nothing is run.
Everything is simulated.
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SLICES = HERE.parents[1] / "slices"
PLANS = ["tier1b", "tier2", "tier3", "tier4", "tier5", "decade", "saas",
         "tier1b_orc", "tier2_orc", "tier3_orc", "tier4_orc", "tier5_orc", "saas_orc", "saas_max", "saas_bofn",
         "decade_pkgfn3", "decade_bofn3"]
ORC = {"tier1b_orc", "tier2_orc", "tier3_orc", "tier4_orc", "tier5_orc", "saas_orc", "saas_max", "saas_bofn",
       "decade_pkgfn3", "decade_bofn3"}
NOT_RUNNABLE = {"decade_pkgfn3", "decade_bofn3"}     # notes 17.12: about a year of tasks, 100 GB a run by year ten
MEM = {"tier1b_orc": "192G", "tier2_orc": "48G", "tier3_orc": "48G", "tier4_orc": "48G", "tier5_orc": "48G",
       "saas_orc": "16G", "saas_max": "16G", "saas_bofn": "16G"}


def main() -> int:
    rows, tot = [], {}
    for name in PLANS:
        p = json.loads((SLICES / f"{name}.json").read_text())
        e = p.get("expected") or {}
        where = "ORC" if name in ORC else "Actions"
        r = dict(plan=name, where=where, runnable=name not in NOT_RUNNABLE, runs=p["n_runs"],
                 cpu_hours=round(p["cpu_hours"], 1), jobs=len(p["jobs"]), hours=p.get("hours"),
                 waves={sp: v.get("waves") for sp, v in e.items()}, wall_h={sp: v.get("wall_h") for sp, v in e.items()},
                 mem=MEM.get(name), twin_tree=p["twin_tree"][:7], commit=p["commit"][:7])
        rows.append(r)
        key = where if r["runnable"] else "ORC, not runnable as cut"
        t = tot.setdefault(key, dict(plans=0, runs=0, cpu_hours=0.0, jobs=0))
        t["plans"] += 1
        t["runs"] += r["runs"]
        t["cpu_hours"] = round(t["cpu_hours"] + r["cpu_hours"], 1)
        t["jobs"] += r["jobs"]
    L = ["# Round 6f's compute budget: the plans as cut", "",
         f"Made by `python out/twin6/checks/r6f/budget.py` from the plans (twin tree `{rows[0]['twin_tree']}`, commit "
         f"`{rows[0]['commit']}`). CPU-hours on the EPYC 9V45; waves on Actions are workflow dispatches of 5.2 h of runs, "
         "on ORC Slurm tasks of the plan's hours (`HOURS`); wall-clock is a plan's waves back to back, its jobs side by side, the gaps between "
         "waves not counted. Everything is simulated.", "",
         "| Plan | Where | Runs | CPU-hours | Jobs | Hours a wave or task | Waves or tasks (9V45 / 7763) | Wall-clock h (9V45 / 7763) | `MEM` a task |",
         "|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        w = r["where"] + ("" if r["runnable"] else ", not runnable as cut")
        L.append(f"| `{r['plan']}.json` | {w} | {r['runs']:,} | {r['cpu_hours']:,.0f} | {r['jobs']} | {r['hours']:g} | "
                 f"{r['waves'].get('9V45')} / {r['waves'].get('7763')} | "
                 f"{r['wall_h'].get('9V45'):,.0f} / {r['wall_h'].get('7763'):,.0f} | {r['mem'] or '-'} |")
    L += ["", "| | Plans | Runs | CPU-hours | Jobs |", "|---|---|---|---|---|"]
    for k, t in tot.items():
        L.append(f"| {k} | {t['plans']} | {t['runs']:,} | {t['cpu_hours']:,.0f} | {t['jobs']} |")
    (HERE / "budget.md").write_text("\n".join(L) + "\n")
    (HERE / "budget.json").write_text(json.dumps(dict(what=__doc__.strip().splitlines()[0], plans=rows, totals=tot),
                                                  indent=1) + "\n")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
