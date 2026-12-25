"""Checks the eight plans in out/twin6/slices/ the way the workflow will use them, without running anything.

    python out/twin6/checks/r6e/plans_check.py        # plans_check.json beside it; exits 1 on any failure

For each plan cut by ``slices/cut_r6c.sh`` (tier1b, tier2-5, decade, decade_pkgfn3, decade_bofn3): its ``twin_tree``
is ``vertical-lab/twin`` at HEAD and ``twin_dirty`` is false; the workflow helper's own steps accept it
(``ci/twin_slices.py check-tree``, ``jobs``, and ``ids`` for every job); its run ids, over all jobs, are exactly the
run ids of its experiments in ``twin/bench6.py`` (``TIERS``, or the decade groups), each once; and none of them is
among the rows already folded (``out/twin6/runs/*.jsonl.xz``). Everything is simulated.
"""
from __future__ import annotations

import json
import lzma
import subprocess
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]                          # vertical-lab
SLICES = ROOT / "out" / "twin6" / "slices"
PLANS = {"tier1b": ["arms"], "tier2": 2, "tier3": 3, "tier4": 4, "tier5": 5, "decade": ["decade"],
         "decade_pkgfn3": ["decade_pkgfn3"], "decade_bofn3": ["decade_bofn3"]}


def sh(*a):
    p = subprocess.run([sys.executable, "ci/twin_slices.py", *a], cwd=ROOT, capture_output=True, text=True)
    return p.returncode, p.stdout


def main():
    sys.path.insert(0, str(ROOT))
    from twin import bench6 as B
    tree = subprocess.run(["git", "rev-parse", "HEAD:vertical-lab/twin"], cwd=ROOT, capture_output=True,
                          text=True).stdout.strip()
    folded = set()
    for p in (ROOT / "out" / "twin6" / "runs").glob("*.jsonl.xz"):
        with lzma.open(p, "rt") as fh:
            folded |= {B.run_id(json.loads(line)["cfg"]) for line in fh if line.strip()}
    out, ok_all = {}, True
    for name, groups in PLANS.items():
        plan = json.loads((SLICES / f"{name}.json").read_text())
        exps = groups if isinstance(groups, list) else [n for n, t in B.TIERS.items() if t == groups]
        want = Counter(B.run_id(c) for n in exps for c in B.EXPERIMENTS[n])
        rc_tree, _ = sh("check-tree", f"out/twin6/slices/{name}.json")
        rc_jobs, jobs = sh("jobs", f"out/twin6/slices/{name}.json")
        got = Counter()
        rc_ids = 0
        for j in json.loads(jobs or "[]") if jobs.strip().startswith("[") else [int(x) for x in jobs.split(",") if x]:
            rc, ids = sh("ids", f"out/twin6/slices/{name}.json", str(j))
            rc_ids |= rc
            got.update(x.strip() for x in ids.splitlines() if x.strip())
        rec = dict(experiments=exps, n_runs=plan["n_runs"], cpu_hours=plan["cpu_hours"], jobs=len(plan["jobs"]),
                   twin_tree=plan["twin_tree"][:7], commit=plan["commit"][:7],
                   tree_is_head=plan["twin_tree"] == tree, twin_dirty=plan["twin_dirty"], check_tree=rc_tree == 0,
                   jobs_ok=rc_jobs == 0, ids_ok=rc_ids == 0, ids_equal_experiments=got == want,
                   each_once=all(v == 1 for v in got.values()), none_folded=not (set(got) & folded),
                   waves={sp: e.get("waves") for sp, e in (plan.get("expected") or {}).items()})
        rec["ok"] = all(rec[k] for k in ("tree_is_head", "check_tree", "jobs_ok", "ids_ok", "ids_equal_experiments",
                                         "each_once", "none_folded")) and not rec["twin_dirty"]
        ok_all &= rec["ok"]
        out[name] = rec
        print(name, json.dumps(rec))
    (HERE / "plans_check.json").write_text(json.dumps(dict(what=__doc__.strip().splitlines()[0], twin_tree=tree[:7],
                                                           ok=ok_all, plans=out), indent=1) + "\n")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
