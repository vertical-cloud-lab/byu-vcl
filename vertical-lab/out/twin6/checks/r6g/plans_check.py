"""Checks round 6g's plans in out/twin6/slices/ the way the workflow and orc.sh will use them, without running anything.

    python out/twin6/checks/r6g/plans_check.py        # plans_check.json beside it; exits 1 on any failure

Two kinds of plan (notes 18.8):

* **The ORC plans**, re-cut on this branch's tree by ``slices/cut_r6g.sh`` (tier1b_orc, tier2-5_orc and saas_orc:
  the heavy side of ``bench6.heavy``'s split; decade_pkgfn3, decade_bofn3, saas_max, saas_bofn and round 6g's
  bound_max whole): each one's ``twin_tree`` is ``vertical-lab/twin`` at HEAD and ``twin_dirty`` is false, and the
  workflow helper's own steps accept it (``ci/twin_slices.py check-tree``, ``jobs``, and ``ids`` for every job; orc.sh
  runs the same helper).
* **The Actions plans** (tier1b, tier2-5, decade and saas), which run from ``claude/twin-round6`` on round 6f's tree
  and are not re-cut: each file is byte for byte the one on ``origin/claude/twin-round6``, and its ``twin_tree`` is
  that branch's ``vertical-lab/twin`` (so its waves' tree checks still pass there). Their ids are read from the plan.

For both: a plan's run ids, over all its jobs, are exactly the run ids of its experiments in this tree's
``twin/bench6.py`` (``TIERS``, or the named groups) on its side of the split, each once; over all plans, every run of
those experiments is in exactly one plan; and none of them is among the rows already folded
(``out/twin6/runs/*.jsonl.xz``). Everything is simulated.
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
BASE = "origin/claude/twin-round6"
PLANS = {"tier1b": (["arms"], "light"), "tier1b_orc": (["arms"], "heavy"),
         **{f"tier{t}{sfx}": (t, w) for t in (2, 3, 4, 5) for sfx, w in (("", "light"), ("_orc", "heavy"))},
         "decade": (["decade"], None), "decade_pkgfn3": (["decade_pkgfn3"], None),
         "decade_bofn3": (["decade_bofn3"], None), "saas": (["saas"], "light"), "saas_orc": (["saas"], "heavy"),
         "saas_max": (["saas_max"], None), "saas_bofn": (["saas_bofn"], None), "bound_max": (["bound_max"], None)}
ACTIONS = ("tier1b", "tier2", "tier3", "tier4", "tier5", "decade", "saas")


def sh(*a):
    p = subprocess.run([sys.executable, "ci/twin_slices.py", *a], cwd=ROOT, capture_output=True, text=True)
    return p.returncode, p.stdout


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True).stdout


def main():
    sys.path.insert(0, str(ROOT))
    from twin import bench6 as B
    tree = git("rev-parse", "HEAD:vertical-lab/twin").strip()
    base_tree = git("rev-parse", f"{BASE}:vertical-lab/twin").strip()
    folded = set()
    for p in (ROOT / "out" / "twin6" / "runs").glob("*.jsonl.xz"):
        with lzma.open(p, "rt") as fh:
            folded |= {B.run_id(json.loads(line)["cfg"]) for line in fh if line.strip()}
    out, ok_all = {}, True
    every, covered = Counter(), set()
    for name, (groups, where) in PLANS.items():
        text = (SLICES / f"{name}.json").read_text()
        plan = json.loads(text)
        exps = groups if isinstance(groups, list) else [n for n, t in B.TIERS.items() if t == groups]
        covered |= set(exps)
        want = Counter(B.run_id(c) for n in exps for c in B.EXPERIMENTS[n]
                       if where is None or B.heavy(c) == (where == "heavy"))
        got = Counter()
        if name in ACTIONS:                         # round 6f's, untouched, run from claude/twin-round6
            same = text == git("show", f"{BASE}:vertical-lab/out/twin6/slices/{name}.json")
            for j in plan["jobs"]:
                got.update(j["runs"])
            rec = dict(where="Actions (round 6f's tree)", byte_identical_to_base=same,
                       tree_is_base=plan["twin_tree"] == base_tree)
            keys = ("byte_identical_to_base", "tree_is_base")
        else:
            rc_tree, _ = sh("check-tree", f"out/twin6/slices/{name}.json")
            rc_jobs, jobs = sh("jobs", f"out/twin6/slices/{name}.json")
            rc_ids = 0
            for j in (json.loads(jobs or "[]") if jobs.strip().startswith("[")
                      else [int(x) for x in jobs.split(",") if x]):
                rc, ids = sh("ids", f"out/twin6/slices/{name}.json", str(j))
                rc_ids |= rc
                got.update(x.strip() for x in ids.splitlines() if x.strip())
            rec = dict(where="ORC (this tree)", tree_is_head=plan["twin_tree"] == tree,
                       twin_dirty=plan["twin_dirty"], check_tree=rc_tree == 0, jobs_ok=rc_jobs == 0,
                       ids_ok=rc_ids == 0)
            keys = ("tree_is_head", "check_tree", "jobs_ok", "ids_ok")
        every.update(got)
        rec.update(experiments=exps, side=where, hours=plan.get("hours"), n_runs=plan["n_runs"],
                   cpu_hours=plan["cpu_hours"], jobs=len(plan["jobs"]), twin_tree=plan["twin_tree"][:7],
                   commit=plan["commit"][:7], ids_equal_experiments=got == want,
                   each_once=all(v == 1 for v in got.values()), none_folded=not (set(got) & folded),
                   waves={sp: e.get("waves") for sp, e in (plan.get("expected") or {}).items()})
        rec["ok"] = all(rec[k] for k in keys + ("ids_equal_experiments", "each_once", "none_folded")) \
            and not rec.get("twin_dirty")
        ok_all &= rec["ok"]
        out[name] = rec
        print(name, json.dumps(rec))
    allw = Counter(B.run_id(c) for n in sorted(covered) for c in B.EXPERIMENTS[n])
    union = dict(experiments=sorted(covered), runs=sum(allw.values()), each_in_one_plan=every == allw)
    ok_all &= union["each_in_one_plan"]
    print("union", json.dumps(union))
    (HERE / "plans_check.json").write_text(json.dumps(dict(what=__doc__.strip().splitlines()[0], twin_tree=tree[:7],
                                                           base_twin_tree=base_tree[:7], ok=ok_all, union=union,
                                                           plans=out), indent=1) + "\n")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
