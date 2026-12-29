"""Round 6e's check of ``cold`` (the lab learns from cold melts) against aluminum's cold-melt trap in the automated
lab, which round 6d's ``checks/r6d/al_fails.md`` found in seeds 1 and 2 at 400 days.

    TWIN_PIN=portable PYTHONHASHSEED=0 python out/twin6/checks/r6e/al_cold.py run [--days 400] [--seeds 0,1,2,3] [--workers 2]
    python out/twin6/checks/r6e/al_cold.py table

This runs the heuristic and funnel in the automated lab (generous stock, HPC scale 1) for DAYS days with every round
6e switch on (``r6c=True``) and with ``cold`` off (``no-cold``: round 6d's lab, with round 6e's sizing of the
consumables), each seed in a fresh interpreter, and reads aluminum's lots as ``al_fails.py`` does (the atomizer runs
and how many failed, the cold melts among them, the lots that never reached the 30 g a print takes, the prints) and
what the lab learned: the freezes it read, the melts it raised, the hottest melt it poured, the lots it poured hotter
after a freeze and the lots it stopped. Everything is simulated.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = HERE / "al_cold.jsonl"
TRAP = 0.4                                     # al_fails.md's reading: more than 40 % of aluminum's runs failed

ONE = r"""
import json, sys
sys.path.insert(0, sys.argv[1])
from twin import bench6 as B
days, seed, r6c = int(sys.argv[2]), int(sys.argv[3]), json.loads(sys.argv[4])
cfg = B._cfg("vertical", "parallel", "fast", "generous", seed, days=days, r6c=r6c, hpc=dict(scale=1))
out, tw = B.simulate(cfg)
c = tw.campaigns["flaime_al"]
need = c.PRINT_FILL_G
runs = [r for lt in c._lot_truth.values() for r in lt.get("runs", [])]
failed = [r for r in runs if r.get("failed")]
cold = [r for r in failed if (r.get("true_superheat_K") or 0.0) < 0.0]
printed = {b["lot"] for b in c.builds.values()}
by50 = {}
for lid, lt in c._lot_truth.items():
    L = c.lots.get(lid)
    if L is None:
        continue
    b = int(L["t"] / 24.0 // 50) * 50
    x = by50.setdefault(b, [0, 0])
    for r in lt.get("runs", []):
        x[0] += 1
        x[1] += int(bool(r.get("failed")))
zr = [r for r in runs if (r.get("composition") or {}).get("Zr", 0.0) > 0.0]
led = c.atom_ledger
stops = {}
for t, lot, why, scrap in c.lots_stopped:
    stops[why] = stops.get(why, 0) + 1
rep = c.cold_report()
tm = [float(r.get("T_melt_C")) for r in runs if r.get("T_melt_C") is not None]
cu = tw.campaigns["onr_cu"].cold_report()
print(json.dumps(dict(
    run_id=B.run_id(cfg), seed=seed, cold=bool(rep["on"]), days=days,
    runs=len(runs), failed=len(failed), cold_melts=len(cold),
    failed_frac=round(len(failed) / max(len(runs), 1), 3),
    runs_with_zr=len(zr), zr_failed_frac=round(sum(1 for r in zr if r.get("failed")) / max(len(zr), 1), 3),
    lots=len(c.lots), lots_printed=len(printed),
    lots_never_30g=sum(1 for i, L in c.lots.items() if i not in printed and L["remaining_g"] < need),
    prints=len(c.builds), new_alloys=out["campaigns"]["flaime_al"]["n_new_alloys"],
    best_new=out["campaigns"]["flaime_al"]["best_new"],
    cu_new_alloys=out["campaigns"]["onr_cu"]["n_new_alloys"], cu_best_new=out["campaigns"]["onr_cu"]["best_new"],
    reads=rep["reads"], melts_raised=rep["melts_raised"], capped=rep["capped"], cold_redos=rep["redos"],
    cold_stops=rep["stops"], freezes=rep["freezes"][:40], t_melt_max_C=round(max(tm), 1) if tm else None,
    t_melt_median_C=round(sorted(tm)[len(tm) // 2], 1) if tm else None,
    redos=sum(1 for x in led if x.get("then") == "redo"), lots_stopped=stops,
    cu_reads=cu["reads"], cu_melts_raised=cu["melts_raised"], cu_capped=cu["capped"],
    failed_by_50d={str(k): v for k, v in sorted(by50.items())},
    cpu_seconds=out["timing"]["cpu_seconds"])))
"""


def _one(job):
    days, seed, r6c = job
    p = subprocess.run([sys.executable, "-c", ONE, str(ROOT), str(days), str(seed), json.dumps(r6c)],
                       capture_output=True, text=True, env=dict(os.environ, TWIN_PIN="portable", PYTHONHASHSEED="0"))
    if p.returncode:
        raise RuntimeError(p.stderr[-2000:])
    return json.loads(p.stdout.strip().splitlines()[-1])


def run(days=400, seeds=(0, 1, 2, 3), workers=2):
    jobs = [(days, s, r) for s in seeds for r in (True, "no-cold")]
    t0 = time.time()
    with ThreadPoolExecutor(workers) as ex, OUT.open("w") as fh:
        for rec in ex.map(_one, jobs):
            fh.write(json.dumps(rec) + "\n")
            fh.flush()
            print(f"{rec['run_id']}: {rec['failed']} of {rec['runs']} runs failed, {rec['reads']} freezes read, "
                  f"{rec['prints']} prints, best {rec['best_new']:.3f}", flush=True)
    print(f"{len(jobs)} runs in {time.time() - t0:.0f} s")


def _r6d():
    p = HERE.parent / "r6d" / "al_fails.jsonl"
    return {(r["seed"], r["consum"]): r for r in map(json.loads, p.read_text().splitlines()) if r} if p.exists() else {}


def table():
    recs = [json.loads(l) for l in OUT.read_text().splitlines() if l.strip()]
    days = recs[0]["days"] if recs else "-"
    old = _r6d()
    L = ["# Aluminum's cold-melt trap with the lab learning from cold melts (`cold`)", "",
         f"Made by `python out/twin6/checks/r6e/al_cold.py table` from `al_cold.jsonl` (`al_cold.py run`): the "
         f"heuristic and funnel, the automated lab, {days} days, each seed with `cold` on (round 6e) and off (round "
         "6d's lab with round 6e's sizing of the consumables). A cold melt is a failed run whose true superheat was "
         "below zero (as in `checks/r6d/al_fails.md`). A freeze read is a failed run the lab read as caused by its "
         "inputs and then as a cold melt (`round6c.COLD`); after one, the lab melts that alloy and alloys like it at "
         "least 75 K hotter than the melt that froze, and pours the lot's next cup hotter. A print needs 30 g of a "
         "lot. Everything is simulated.", "",
         "| Seed | `cold` | Atomizer runs | Failed (cold melts) | Failed share | Freezes read | Melts raised | "
         "Hottest melt, degC | Lots | Lots never at 30 g | Prints | New alloys tested | Best (normalized) | "
         "Round 6d, same seed: failed share, prints |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(recs, key=lambda r: (r["seed"], not r["cold"])):
        o = old.get((r["seed"], True))
        L.append(f"| {r['seed']} | {'on' if r['cold'] else 'off'} | {r['runs']} | {r['failed']} ({r['cold_melts']}) "
                 f"| {r['failed_frac']:.0%} | {r['reads']} | {r['melts_raised']} | {r['t_melt_max_C']:,.0f} | "
                 f"{r['lots']} | {r['lots_never_30g']} | {r['prints']} | {r['new_alloys']} | {r['best_new']:.3f} | "
                 + (f"{o['failed_frac']:.0%}, {o['prints']}" if o and not r["cold"] else "") + " |")
    trap = {on: [r["seed"] for r in recs if r["cold"] is on and r["failed_frac"] > TRAP] for on in (True, False)}
    n = {on: sum(1 for r in recs if r["cold"] is on) for on in (True, False)}
    L += ["", f"More than {TRAP:.0%} of aluminum's runs failed in {len(trap[True])} of {n[True]} seeds with `cold` on "
          f"(seeds {', '.join(map(str, trap[True])) or 'none'}) and in {len(trap[False])} of {n[False]} with it off "
          f"(seeds {', '.join(map(str, trap[False])) or 'none'}).", ""]
    L += ["The first freezes each run read (day, design, the melt that froze, degC):", ""]
    for r in sorted(recs, key=lambda r: (r["seed"], not r["cold"])):
        if r["cold"]:
            L.append(f"* seed {r['seed']}: " + (", ".join(f"day {d:.0f} {i} {T:,.0f}" for d, i, T in r["freezes"][:8])
                                                 or "none") + (f" ({r['reads']} in all)" if r["reads"] > 8 else ""))
    L += ["", "Failed runs of each 50 days (runs, failed), by the day the lot was made:", ""]
    for r in sorted(recs, key=lambda r: (r["seed"], not r["cold"])):
        L.append(f"* seed {r['seed']}, `cold` {'on' if r['cold'] else 'off'}: "
                 + ", ".join(f"{k}: {v[0]}/{v[1]}" for k, v in r["failed_by_50d"].items()))
    (HERE / "al_cold_table.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["run"]:
        days = int(a[a.index("--days") + 1]) if "--days" in a else 400
        seeds = tuple(int(x) for x in a[a.index("--seeds") + 1].split(",")) if "--seeds" in a else (0, 1, 2, 3)
        run(days, seeds, int(a[a.index("--workers") + 1]) if "--workers" in a else 2)
    elif a[:1] == ["table"]:
        table()
    else:
        print(__doc__)
