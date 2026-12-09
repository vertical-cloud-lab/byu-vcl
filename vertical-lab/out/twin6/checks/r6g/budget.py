"""Round 6g's compute budget: the plans as cut, by where they run, with the memory each ORC task asks for.

    python out/twin6/checks/r6g/budget.py          # budget.md and budget.json beside it

Read from the plans themselves (``out/twin6/slices/<plan>.json``): the Actions plans as round 6f cut them (untouched
here: they run on round 6f's tree), the ORC plans as ``slices/cut_r6g.sh`` re-cut them on this branch's tree, with
every GP bounded (round 6g, notes 18). Their runs, CPU-hours on the EPYC 9V45 (the speed the seconds are in) and their
``expected`` waves and wall-clock on 9V45s and on 7763s (2.1 times as slow). On ORC a wave is one Slurm task of orc.sh
(``TIME=24:00:00``, the plan's hours of runs), each job's next one carrying its runs on from their checkpoints, and
7763 stands for its Zen 3 nodes, whose own speed isn't measured.

``MEM`` is what a task of four runs needs at its peak, the four saving at once at its end (notes 17.10): each run's
GPs at their horizon's end in the cost model (``checks/r6g/cost6g.json``: each node's rows, and the rows it keeps past
its bound), at round 6f's measured bytes for each output's rows squared (``BYTES``: 105 at a save's peak, which
``ckpt6.save`` builds in memory and copies once; 78 in a decision; 39 held) plus 0.6 GB, rounded up to a size Slurm
is asked for, with a quarter more (``MARGIN``: the timing study's bounded networks, every node of both campaigns at
its bound, peaked at 8.2 GB in their save, 117 bytes an output-row squared with the 0.6 GB). Bounded, no GP holds more
than its bound's rows, so a run's memory stops growing once its large nodes switch. ``HOURS``, the plan's hours, is what its submit line sets. Nothing is run. Everything is simulated.
"""
from __future__ import annotations

import json
import math
import re
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
VL = HERE.parents[3]
SLICES = VL / "out" / "twin6" / "slices"
ACTIONS = ["tier1b", "tier2", "tier3", "tier4", "tier5", "decade", "saas"]
ORC = ["tier1b_orc", "tier2_orc", "tier3_orc", "tier4_orc", "tier5_orc", "saas_orc", "saas_max", "saas_bofn",
       "bound_max", "decade_pkgfn3", "decade_bofn3"]
BYTES = dict(save=105.0, decide=78.0, held=39.0)     # round 6f: checks/r6f/ckpt_size.json, saas/timings.md bench_mem
BASE_GB = 0.6
SIZES = (16, 24, 32, 48, 64, 96, 128, 192, 256)
TASK_RUNS = 4
MARGIN = 1.25          # the timing study's bounded save peaked at 117 bytes an output-row squared, 0.6 GB included


def _outs():
    """Each network node's outputs, from the policies themselves."""
    import sys
    if str(VL) not in sys.path:
        sys.path.insert(0, str(VL))
    from twin.opt import net6
    out = {}
    for pol in ("bofn3", "pkgfn3", "bofn3_saas"):
        for key in ("flaime_al", "onr_cu"):
            try:
                p = net6.make6(pol, key, 0)
            except Exception:
                p = net6.make6("bofn3", key, 0)
            out[(pol, key)] = {name: len(nodes) for name, nodes in p.nodes.items()}
    return out


def _arm_key(rid: str):
    """(policy, lab, horizon label, bound h, SAAS threshold h) of a run id."""
    m = re.match(r"r6c_(vertical|conventional)_[a-z]+_(bofn3_saas|bofn3|pkgfn3|gpbo|saasbo)_[a-z]+_s\d+(.*)$", rid)
    if not m:
        return None
    lab, pol, rest = m.groups()
    d = re.search(r"_d(\d+)", rest)
    days = int(d.group(1)) if d else 1826
    hz = {730: "2y", 1826: "5y", 3652: "10y"}.get(days, f"{days}d")
    b = re.search(r"_bound_h-([0-9.]+)", rest)
    bh = float(b.group(1)) if b else 0.5
    s = re.search(r"_saas_max_h-([0-9.]+)", rest)
    sh = float(s.group(1)) if s else (0.5 if pol in ("saasbo", "bofn3_saas") else None)
    return pol, lab, hz, bh, sh


def _fmt(h):
    return f"{h:g}h"


def run_gb(arm: dict, outs: dict, what="save") -> float:
    """One run's peak memory in GB from its arm's rows at the horizon's end (cost6g.json)."""
    tot = 0.0
    for key, v in arm["campaigns"].items():
        u = v.get("uncapped") or {}
        rows = u.get("rows")
        bounded = u.get("bounded") or {}
        if isinstance(rows, dict):                      # a network: each node's rows, its outputs each
            for node, n in rows.items():
                kept = (bounded.get(node) or {}).get("m") or n
                tot += outs.get((arm["policy"], key), {}).get(node, 1) * float(min(n, kept)) ** 2
        else:                                           # GP-BO's or SAASBO's one GP
            n = int(u.get("results") or rows or 0)
            kept = (bounded or {}).get("m") if isinstance(bounded, dict) else None
            tot += float(min(n, kept or n)) ** 2
    return BYTES[what] * tot / 1e9 + BASE_GB


def main() -> int:
    cost = json.loads((HERE / "cost6g.json").read_text())
    arms = cost["arms"]
    outs = _outs()
    rows, tot = [], {}
    for name in ACTIONS + ORC:
        p = json.loads((SLICES / f"{name}.json").read_text())
        e = p.get("expected") or {}
        where = "ORC" if name in ORC else "Actions"
        peak, worst = 0.0, None
        if where == "ORC":
            for rid in p["runs"]:
                k = _arm_key(rid)
                if k is None:
                    continue
                pol, lab, hz, bh, sh = k
                ak = f"{pol}/{lab}/{hz}/" + (f"{_fmt(sh)}/" if sh is not None else "") + f"bound{_fmt(bh)}"
                a = arms.get(ak)
                if a is None:
                    continue
                gb = run_gb(a, outs)
                if gb > peak:
                    peak, worst = gb, ak
        task_gb = TASK_RUNS * peak * MARGIN
        mem = next((s for s in SIZES if s >= task_gb), SIZES[-1]) if where == "ORC" else None
        b6f = None
        if where == "ORC":                              # the same plan as round 6f cut it (claude/twin-round6)
            import subprocess
            t = subprocess.run(["git", "show", f"origin/claude/twin-round6:vertical-lab/out/twin6/slices/{name}.json"],
                               cwd=VL, capture_output=True, text=True)
            if t.returncode == 0:
                q = json.loads(t.stdout)
                b6f = dict(cpu_hours=round(q["cpu_hours"], 1), waves={sp: v.get("waves") for sp, v in
                                                                      (q.get("expected") or {}).items()},
                           hours=q.get("hours"))
        r = dict(plan=name, where=where, runs=p["n_runs"], cpu_hours=round(p["cpu_hours"], 1), jobs=len(p["jobs"]),
                 hours=p.get("hours"), waves={sp: v.get("waves") for sp, v in e.items()},
                 wall_h={sp: v.get("wall_h") for sp, v in e.items()},
                 run_peak_gb=round(peak, 1) if where == "ORC" else None, worst_arm=worst,
                 task_gb=round(task_gb, 1) if where == "ORC" else None,
                 mem=f"{max(mem, 16)}G" if mem else None, twin_tree=p["twin_tree"][:7], commit=p["commit"][:7],
                 round6f=b6f)
        rows.append(r)
        t = tot.setdefault(where, dict(runs=0, cpu_hours=0.0))
        t["runs"] += r["runs"]
        t["cpu_hours"] += r["cpu_hours"]
    out = dict(made=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), bytes=BYTES, base_gb=BASE_GB,
               task_runs=TASK_RUNS, plans=rows, totals=tot)
    (HERE / "budget.json").write_text(json.dumps(out, indent=1) + "\n")
    L = ["# Round 6g's compute budget", "",
         f"Made {out['made']} by `out/twin6/checks/r6g/budget.py` from the plans in `out/twin6/slices/`: the Actions "
         "plans as round 6f cut them (they run on round 6f's tree), the ORC plans as `slices/cut_r6g.sh` re-cut them "
         "on this branch's tree, every GP bounded (notes 18). CPU-hours on the EPYC 9V45; waves and wall-clock as "
         "each plan's `expected` (on ORC a wave is one task of `TIME=24:00:00`, the plan's hours of runs). `MEM`: four "
         "runs a task saving at once, each run's GPs at its horizon's end in the cost model (`cost6g.json`) at 105 "
         "bytes for each output's rows squared plus 0.6 GB, and a quarter more. Round 6f's: the same plan as round 6f "
         "cut it, unbounded. Everything is simulated.", "",
         "| plan | where | runs | CPU-hours (9V45) | round 6f's | jobs | HOURS | waves (9V45 / 7763) | round 6f's | "
         "wall-clock h (9V45 / 7763) | a run's peak GB | MEM | twin tree | commit |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        f6 = r.get("round6f") or {}
        w6 = f6.get("waves") or {}
        L.append(f"| {r['plan']} | {r['where']} | {r['runs']} | {r['cpu_hours']:,.0f} | "
                 f"{format(f6['cpu_hours'], ',.0f') if f6 else '-'} | {r['jobs']} | "
                 f"{r['hours'] if r['where'] == 'ORC' else '-'} | {r['waves'].get('9V45')} / {r['waves'].get('7763')} | "
                 f"{(str(w6.get('9V45')) + ' / ' + str(w6.get('7763'))) if f6 else '-'} | "
                 f"{r['wall_h'].get('9V45')} / {r['wall_h'].get('7763')} | "
                 f"{r['run_peak_gb'] if r['run_peak_gb'] is not None else '-'} | {r['mem'] or '-'} | "
                 f"{r['twin_tree']} | {r['commit']} |")
    for w, t in tot.items():
        L.append(f"| **{w}** | | {t['runs']} | {t['cpu_hours']:,.0f} | | | | | | | | | | |")
    (HERE / "budget.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
