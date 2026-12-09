"""Round 6d's CPU factor, timed again with nothing else on the runner.

    TWIN_PIN=portable PYTHONHASHSEED=0 python out/twin6/checks/r6d/retime.py run [--workers 2]
    python out/twin6/checks/r6d/retime.py table

The pilot (``checks/r6c/pilot.py``) times each run as it goes, but some of its runs shared this 4-vCPU runner (two
cores, two threads each) with a third process: the identity check (``identity.py``) and the diagnosis of seed 1's
aluminium (``seed1_al.md``). A third process puts two runs on one core, and their CPU seconds rise. This runs the
pilot's two-year ``on2y`` (round 6d, every switch on), ``no-consum`` and ``r6b`` (round 6b as tier 1b would have run
it) again, both labs and seeds, two at a time on the two cores and nothing else, each in a fresh interpreter, and
checks that each row is the pilot's (the same results and money). Everything is simulated.
"""
from __future__ import annotations

import json
import os
import statistics as st
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = HERE / "retime.jsonl"
PILOT = HERE.parent / "r6c" / "pilot.jsonl"
LABS = {"vertical": "parallel", "conventional": "external"}
RUNS = (("on2y", "generous", True), ("no-consum", "generous", "no-consum"), ("r6b", "reorder", None))

ONE = r"""
import json, sys, time
sys.path.insert(0, sys.argv[1])
from twin import bench6 as B
lab, plan, stock, r6c, seed = sys.argv[2], sys.argv[3], sys.argv[4], json.loads(sys.argv[5]), int(sys.argv[6])
kw = dict(hpc=dict(scale=1))
if r6c is not None:
    kw["r6c"] = r6c
cfg = B._cfg(lab, plan, "fast", stock, seed, days=730, **kw)
out, _ = B.simulate(cfg)
print(json.dumps(dict(run_id=B.run_id(cfg), cpu_seconds=out["timing"]["cpu_seconds"],
                      loadavg_start=out["timing"]["loadavg_start"], loadavg_end=out["timing"]["loadavg_end"],
                      campaigns={k: dict(best_new=c["best_new"], n_new_alloys=c["n_new_alloys"], spent=c["spent"])
                                 for k, c in out["campaigns"].items()})))
"""


def _one(job):
    label, lab, stock, r6c, seed = job
    p = subprocess.run([sys.executable, "-c", ONE, str(ROOT), lab, LABS[lab], stock, json.dumps(r6c), str(seed)],
                       capture_output=True, text=True, env=dict(os.environ, TWIN_PIN="portable", PYTHONHASHSEED="0"))
    if p.returncode:
        raise RuntimeError(p.stderr[-2000:])
    rec = json.loads(p.stdout.strip().splitlines()[-1])
    return dict(rec, label=label, lab=lab, seed=seed)


def run(workers=2):
    jobs = [(lbl, lab, stock, r6c, s) for lab in LABS for s in (0, 1) for lbl, stock, r6c in RUNS]
    jobs.sort(key=lambda j: j[1] != "vertical")              # the long ones first
    t0 = time.time()
    with ThreadPoolExecutor(workers) as ex, OUT.open("w") as fh:
        for rec in ex.map(_one, jobs):
            fh.write(json.dumps(rec) + "\n")
            fh.flush()
            print(f"{rec['run_id']}: {rec['cpu_seconds']} CPU s", flush=True)
    print(f"{len(jobs)} runs in {time.time() - t0:.0f} s")


def table():
    recs = [json.loads(l) for l in OUT.read_text().splitlines() if l.strip()]
    pil = {(r["lab"], r["seed"], r["label"]): r for r in map(json.loads, PILOT.read_text().splitlines()) if r}
    L = ["# Round 6d's CPU factor, timed again", "",
         "Made by `python out/twin6/checks/r6d/retime.py table` from `retime.jsonl` (`retime.py run`): the pilot's "
         "two-year runs again, two at a time on this runner's two cores and nothing else. CPU seconds; 'pilot' is the "
         "same run's in `checks/r6c/pilot.jsonl`, where some runs shared the runner with a third process. 'Same "
         "row' compares the best new alloy, the new alloys tested and the money of both campaigns. Everything is "
         "simulated.", "",
         "| Lab | Seed | Run | CPU s | Pilot's CPU s | Same row as the pilot |", "|---|---|---|---|---|---|"]
    same_all = True
    for r in recs:
        p = pil.get((r["lab"], r["seed"], r["label"]))
        same = p is not None and all(
            abs(r["campaigns"][k]["best_new"] - p["campaigns"][k]["best_new"]) < 1e-12
            and r["campaigns"][k]["n_new_alloys"] == p["campaigns"][k]["n_new_alloys"]
            and abs(r["campaigns"][k]["spent"] - p["campaigns"][k]["spent"]) < 0.005 for k in r["campaigns"])
        same_all &= same
        L.append(f"| {r['lab']} | {r['seed']} | {r['label']} | {r['cpu_seconds']:,.1f} | "
                 f"{p['cpu_seconds'] if p else '-'} | {'yes' if same else 'NO'} |")
    fac = {}
    L += ["", "| Lab | `on2y` / `r6b` (medians of the seeds) | `on2y` / `no-consum` |", "|---|---|---|"]
    for lab in LABS:
        m = {lbl: st.median([r["cpu_seconds"] for r in recs if r["lab"] == lab and r["label"] == lbl])
             for lbl, _, _ in RUNS}
        fac[lab] = dict(r6d_over_r6b=round(m["on2y"] / m["r6b"], 3), consum_over_none=round(m["on2y"] / m["no-consum"], 3),
                        median_cpu_s=m)
        L.append(f"| {lab} | {fac[lab]['r6d_over_r6b']:.2f} | {fac[lab]['consum_over_none']:.2f} |")
    L += ["", f"Every row the pilot's: {'yes' if same_all else 'NO'}."]
    (HERE / "retime.md").write_text("\n".join(L) + "\n")
    (HERE / "retime.json").write_text(json.dumps(dict(factors=fac, same_rows=same_all), indent=1) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["run"]:
        run(int(a[a.index("--workers") + 1]) if "--workers" in a else 2)
    elif a[:1] == ["table"]:
        table()
    else:
        print(__doc__)
