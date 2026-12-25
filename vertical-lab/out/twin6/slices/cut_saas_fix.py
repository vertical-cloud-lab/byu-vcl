"""Cuts two plans for the SAASBO runs that stop on ORC with "Matrix is not positive definite" in TinySAAS._factor
(issue 557), to run again from day 0 on the tree that rebuilds a kernel matrix that won't factor
(checks/chol557/README.md):

* saas_fix.json: the six the ORC report of 12 December named, seeds 7 and 10 of the automated lab's SAASBO at all
  three switch thresholds (0.5 h in saas_orc.json, 0.25 h and 1 h in saas_max.json);
* saas_fix_more.json: the three that have failed the same way since (the saas_orc fetch of 25 December, branch
  claude/issue-557-saas-rows-20261225): the automated lab's SAASBO seed 14 (from its day-729 save; here from day 0,
  since a run carried on from another tree's save is marked dirty) and the conventional lab's SAASBO seeds 4 and 6.

The two don't overlap, so either can be submitted alone. Each run keeps its experiment (saas or saas_max), so its row
joins the others of its plan's experiment. Run from vertical-lab, on the commit whose twin tree the plans are to
record:

    TWIN_PIN=portable PYTHONHASHSEED=0 python out/twin6/slices/cut_saas_fix.py

bench6's plan() packs whatever _left() returns, so _left() is narrowed to each plan's runs for its call; nothing in twin/
changes. saas_fix's HOURS is 21, the lower of the two plans' (saas_max's, for its 1-hour threshold's late days);
saas_fix_more's 22, saas_orc's."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))           # vertical-lab
from twin import bench6 as B6                       # noqa: E402

BASE = "r6c_vertical_parallel_saasbo_generous"
SIX = [f"{BASE}_s{s}" for s in (7, 10)] + [f"{BASE}_s{s}_saas_max_h-{h}" for s in (7, 10) for h in ("0.25", "1.0")]
MORE = ["r6c_vertical_parallel_saasbo_generous_s14", "r6c_conventional_external_saasbo_generous_s4",
        "r6c_conventional_external_saasbo_generous_s6"]
SPEEDS = {"9V45": 1.0, "7763": 2.1}
NOTE = ("The six SAASBO runs that stopped on ORC (issue 557, checks/chol557/README.md), for BYU's supercomputer: the "
        "automated lab's SAASBO, seeds 7 and 10, at the switch's three thresholds (0.5 h, as in saas_orc.json; 0.25 h "
        "and 1 h, as in saas_max.json), five years, from day 0. All six raised numpy.linalg.LinAlgError (Matrix is "
        "not positive definite) in TinySAAS._factor, seed 10 at day 442.542 and seed 7 at day 600.708, the same at "
        "every threshold because the threshold acts only later. On this tree a kernel matrix that np.linalg.cholesky "
        "refuses is built again from direct differences and, if it still won't factor, jittered (1e-8, 1e-7, 1e-6 of "
        "its mean diagonal), each in the run's row (r6.r6c.r6f.campaigns.<campaign>.chol_retries); a run whose "
        "factorization succeeds the first time is unchanged bit for bit, so the other runs of saas_orc.json and "
        "saas_max.json still count. Each run keeps its experiment. Like the SAAS plans, CONSTRAINT=zen3 (NUTS draws "
        "come from JAX, which the GP check doesn't cover), MEM=16G, HOURS=21. Seconds: CPU seconds on the EPYC 9V45 "
        "that timed round 6, from round 6f's cost model, as in saas_orc.json and saas_max.json.")
NOTE_MORE = ("Three more SAASBO runs that stop on ORC the same way (issue 557, checks/chol557/README.md), found in the "
             "saas_orc fetch of 25 December after the ORC report of 12 December, for BYU's supercomputer: the automated "
             "lab's SAASBO seed 14 (it raises from its day-729 save at about day 734.6) and the conventional lab's "
             "SAASBO seeds 4 and 6 (each raises before its first save), all at the switch's 0.5 h threshold as in "
             "saas_orc.json, five years, from day 0 (a run carried on from a save made on another tree is marked dirty). "
             "All three raised numpy.linalg.LinAlgError (Matrix is not positive definite) in TinySAAS._factor. Same "
             "tree and settings as saas_fix.json, which holds the other six; the two don't overlap. CONSTRAINT=zen3, "
             "MEM=16G, HOURS=22 (saas_orc's). Seconds: CPU seconds on the EPYC 9V45 that timed round 6, from round 6f's "
             "cost model, as in saas_orc.json.")


def cut(name, ids, groups, hours, note, what):
    want = set(ids)
    left = B6._left
    B6._left = lambda: [t for t in left() if B6.run_id(t[1]) in want]
    try:
        rec = B6.plan(groups, name, speeds=SPEEDS, hours=hours, note=note)
    finally:
        B6._left = left
    got = set(rec["runs"])
    if got != want:
        raise SystemExit(f"{name} has {sorted(got)}, not {sorted(want)}: {sorted(want - got)} missing (done here?)")
    rec["made_by"] = "TWIN_PIN=portable PYTHONHASHSEED=0 python out/twin6/slices/cut_saas_fix.py"
    rec["what"] = rec["what"].replace(f"the runs of {', '.join(sorted(groups))} packed", what + " packed")
    p = B6.SLICES / f"{name}.json"
    p.write_text(json.dumps(rec, indent=1) + "\n")
    print(name, {k: rec[k] for k in ("twin_tree", "commit", "twin_dirty", "n_runs", "cpu_hours")},
          {sp: {k: v for k, v in e.items() if k != "per_wave"} for sp, e in rec["expected"].items()})
    for j in rec["jobs"]:
        print(" ", j["job"], j["est_cpu_h"], j["waves"], j["runs"])


def main():
    cut("saas_fix", SIX, ["saas", "saas_max"], 21.0, NOTE,
        "six runs of saas and saas_max (seeds 7 and 10 of the automated lab's SAASBO)")
    cut("saas_fix_more", MORE, ["saas"], 22.0, NOTE_MORE,
        "three runs of saas (seed 14 of the automated lab's SAASBO, seeds 4 and 6 of the conventional lab's)")


if __name__ == "__main__":
    main()
