"""Round 6c's compute budget (rounds 6c to 6e): what each piece of the grid costs, and what each cut saves.

    python out/twin6/checks/r6c/budget.py          # budget.md and budget.json beside it

Each option is packed into jobs exactly as ``python -m twin.bench6 plan`` packs a plan (LPT on the estimated CPU
seconds, the number of jobs with the fewest waves), on EPYC 9V45 runners (the speed the seconds are in) and EPYC
7763 runners (2.1 times as slow). A wave is one dispatch of the workflow: at most 5.2 h of runs, then the next wave
carries every unfinished run on from its checkpoint. Round 6d (Sterling, 2026-12-09) sends the automated lab's two
network decade plans to BYU's supercomputer, where a wave is one Slurm task of orc.sh (TIME=24:00:00, 23 h of
runs, ``plan --hours 23``); 7763 stands for its Zen 3 nodes, whose own speed isn't measured. Seconds past two years are tier 1's late rate per day
(``checks/r6c/cost.py``; ``seconds_high`` its 75th percentile). The sensitivities at five years are priced the
same way, as configs that are not in the grid. Nothing is run. Everything is simulated.
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT))
SPEEDS = {"9V45": 1.0, "7763": 2.1}
ORC = {"decade: automated pKGFN", "decade: automated BOFN"}     # round 6d: on BYU's supercomputer, 23-hour tasks
ORC_HOURS = 23.0


def main():
    from twin import bench6 as B
    tm = B.timings()
    out = dict(what=__doc__.strip().splitlines()[0], made_by="python out/twin6/checks/r6c/budget.py",
               speeds=SPEEDS, plan_hours=B.PLAN_HOURS, options={})
    sens = [n for n, t in B.TIERS.items() if 2 <= t <= 5]
    groups = {"arms (5 years)": ["arms"], "decade: the cheap arms": ["decade"],
              "decade: automated pKGFN": ["decade_pkgfn3"], "decade: automated BOFN": ["decade_bofn3"],
              "tiers 2-5 (two years)": sens}
    for t in (2, 3, 4, 5):
        groups[f"tier {t} (two years)"] = [n for n, tt in B.TIERS.items() if tt == t]
    with tempfile.TemporaryDirectory() as tmp:
        for name, gs in groups.items():
            rec = B.plan(gs, "budget", speeds=SPEEDS, out=Path(tmp) / "p.json",
                         **(dict(hours=ORC_HOURS) if name in ORC else {}))
            cfgs = [c for n in gs for c in B.EXPERIMENTS[n]]
            hi = sum((tm[B.group_key(c)].get("seconds_high") or tm[B.group_key(c)].get("seconds")
                      or tm[B.group_key(c)]["seconds_2y"]) for c in cfgs) / 3600.0
            longest = max(B.est_seconds(c, tm) for c in cfgs) / 3600.0
            out["options"][name] = dict(groups=gs, where="ORC" if name in ORC else "Actions",
                                        wave_h=ORC_HOURS if name in ORC else B.PLAN_HOURS,
                                        n_runs=rec["n_runs"], cpu_hours=rec["cpu_hours"],
                                        cpu_hours_high=round(hi, 1), longest_run_h=round(longest, 1), jobs=len(rec["jobs"]),
                                        expected={sp: {k: e[k] for k in ("waves", "wall_h", "runner_h")}
                                                  for sp, e in rec["expected"].items()})
    # the sensitivities at five years instead of two (configs not in the grid)
    tot, tot_hi, longest = 0.0, 0.0, 0.0
    for n in sens:
        for c in B.EXPERIMENTS[n]:
            c5 = dict(c, days=B.DAYS6C)
            g = B.group_key(c5)
            e = tm.get(g)
            if e is None:                               # price it from its two-year group as timings() would
                e2 = tm[B.group_key(c)]
                r = B.late_rates().get((c["policy"], c["lab"]))
                s2 = e2["seconds_2y"]
                s = s2 + r[0] * (B.DAYS6C - 730) if r else s2 * B.DAYS6C / 730
                shi = s2 + r[1] * (B.DAYS6C - 730) if r else s
            else:
                s, shi = e.get("seconds", e["seconds_2y"]), e.get("seconds_high") or e.get("seconds", e["seconds_2y"])
            tot += s
            tot_hi += shi
            longest = max(longest, s)
    out["options"]["tiers 2-5 at five years (not in the grid)"] = dict(
        groups=sens, where="-", n_runs=sum(len(B.EXPERIMENTS[n]) for n in sens), cpu_hours=round(tot / 3600.0, 1),
        cpu_hours_high=round(tot_hi / 3600.0, 1), longest_run_h=round(longest / 3600.0, 1))
    (HERE / "budget.json").write_text(json.dumps(out, indent=1) + "\n")
    L = ["# Round 6c to 6e: what each piece of the grid costs, and where it runs", "",
         "Made by `python out/twin6/checks/r6c/budget.py`. CPU-hours are an EPYC 9V45's (the runner that timed round "
         "6); 'high' prices every day past two years at tier 1's 75th-percentile late rate instead of its median. On "
         "GitHub Actions a wave is one dispatch of the workflow (5.2 h of runs). Round 6d (Sterling, 2026-12-09) sends "
         "the automated lab's two network decade plans to BYU's supercomputer (ORC), where a wave is one Slurm task "
         "of 24 h (23 h of runs) and the next task carries the runs on from their checkpoints; 7763 stands for its Zen "
         "3 nodes, whose own speed isn't measured. The longest run sets the number of waves, since a run can't be "
         "split. Wall-clock is the sum of the waves, without the time between them. Tier 2 no longer has `pre60` "
         "(moot with round 6d's consumables, notes 15.3) and has, from round 6e, `nocons` (the grid with the "
         "consumables allowed to run out, notes 16.2). The estimates are tier 1b's: round 6e's own CPU factor (notes "
         "16.4) is not applied, as round 6c's and 6d's weren't. Nothing was run. Everything is simulated.", "",
         "| Piece | Where (a wave) | Runs | CPU-hours (high) | Longest run, h | Jobs | 9V45: waves / wall h | "
         "7763: waves / wall h |",
         "|---|---|---|---|---|---|---|---|"]
    for name, o in out["options"].items():
        ex = o.get("expected") or {}
        wh = "-" if o.get("where") in (None, "-") else f"{o['where']} ({o['wave_h']:g} h)"
        L.append(f"| {name} | {wh} | {o['n_runs']} | {o['cpu_hours']:,.0f} ({o['cpu_hours_high']:,.0f}) | "
                 f"{o['longest_run_h']:.1f} | {o.get('jobs', '-')} | "
                 + " | ".join(f"{ex[sp]['waves']} / {ex[sp]['wall_h']:.0f}" if sp in ex else "-" for sp in SPEEDS)
                 + " |")
    (HERE / "budget.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
