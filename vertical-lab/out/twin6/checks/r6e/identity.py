"""Round 6e's identity check: with the switch ``cold`` off and round 6d's sizing of the consumables
(``cons_rule=cap``), round 6e is round 6d as it was on twin tree 895a2d7.

    python out/twin6/checks/r6e/identity.py run TREE LAB R6C OPTS OUT   # one two-year run in TREE (a vertical-lab dir)
    python out/twin6/checks/r6e/identity.py compare A B                 # the two runs' records, key by key

``run`` simulates the heuristic and the funnel (seed 0, HPC scale 1, generous stock, two years) in TREE's engine with
``r6c`` = R6C (``true`` on round 6d's engine, ``no-cold`` on round 6e's) and the options OPTS (JSON: ``{}`` on round
6d's, ``{"cons_rule": "cap"}`` on round 6e's), and writes what the run did: its row without the config, code, timing
and environment, and its event log (the bookings, the results, and round 6's stock, cash, crucible and held-results
logs). Round 6e's new report fields (the sizing rule's name, the fifth switch, ``CONS_USE`` in the rule) are left out
of both, so what is compared is everything the run did, round 6d's tracking of the consumables included. Everything is
simulated.
"""
from __future__ import annotations

import json
import os
import sys
import time

NEW_STOCK = ("cons_sizing",)                    # round 6e's: which sizing rule a generous consumable used


def strip(out: dict) -> dict:
    out = {k: v for k, v in out.items() if k not in ("cfg", "code", "timing", "env", "seconds", "label")}
    r6 = out.get("r6") or {}
    for st in (r6.get("stock") or {}).values():
        for k in NEW_STOCK:
            st.pop(k, None)
    rc = r6.get("r6c") or {}
    rc.pop("switches", None)                    # round 6e has a fifth (off here)
    rc.pop("cons_rule", None)
    for st in (rc.get("stock") or {}).values():
        for k in NEW_STOCK:
            st.pop(k, None)
    cons = rc.get("consumables") or {}
    (cons.get("rule") or {}).pop("use", None)   # round 6e's CONS_USE, beside round 6d's rule
    for cr in (cons.get("campaigns") or {}).values():
        for x in (cr.get("items") or {}).values():
            x.pop("sizing", None)
    return out


def run(tree, lab, r6c, opts, dest):
    sys.path.insert(0, tree)
    os.chdir(tree)
    os.environ.setdefault("TWIN6_OUT", f"/tmp/r6e/identity_out_{os.getpid()}")
    from twin import bench6 as B
    from twin import bench2 as B2
    plan = "parallel" if lab == "vertical" else "external"
    cfg = B._cfg(lab, plan, "fast", "generous", 0, days=730, r6c=r6c, hpc=dict(scale=1), **json.loads(opts))
    t0 = time.process_time()
    out, tw = B.simulate(cfg)
    log = B.event_log(tw, cfg)
    log.pop("meta", None)
    rec = dict(run_id=B.run_id(cfg), tree=out["code"].get("twin_tree"), commit=out["code"].get("commit"),
               dirty=out["code"].get("twin_dirty"), cpu_seconds=round(time.process_time() - t0, 1),
               row=json.loads(json.dumps(B2._jsonable(strip(out)))), log=json.loads(json.dumps(B2._jsonable(log))))
    with open(dest, "w") as fh:
        json.dump(rec, fh)
    print(rec["run_id"], rec["tree"][:7], rec["cpu_seconds"], "CPU s")


def diff(a, b, path="", out=None, n=20):
    out = [] if out is None else out
    if len(out) >= n:
        return out
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b), key=str):
            if k not in a or k not in b:
                out.append(f"{path}/{k}: only in {'b' if k not in a else 'a'}")
            else:
                diff(a[k], b[k], f"{path}/{k}", out, n)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            diff(x, y, f"{path}[{i}]", out, n)
    elif a != b:
        out.append(f"{path}: {str(a)[:80]} != {str(b)[:80]}")
    return out


def compare(fa, fb, dest=None):
    a, b = json.load(open(fa)), json.load(open(fb))
    res = dict(a=dict(run_id=a["run_id"], tree=a["tree"], commit=a["commit"], dirty=a["dirty"],
                      cpu_seconds=a["cpu_seconds"]),
               b=dict(run_id=b["run_id"], tree=b["tree"], commit=b["commit"], dirty=b["dirty"],
                      cpu_seconds=b["cpu_seconds"]),
               row_equal=a["row"] == b["row"], log_equal=a["log"] == b["log"],
               n_bookings=len(a["log"].get("events", [])), n_results=len(a["log"].get("results", [])),
               differences=diff(a["row"], b["row"]) + diff(a["log"], b["log"], "log"))
    print(json.dumps(res, indent=1))
    if dest:
        with open(dest, "w") as fh:
            json.dump(res, fh, indent=1)
    return res


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(*sys.argv[2:7])
    elif sys.argv[1] == "compare":
        compare(*sys.argv[2:5])
    else:
        raise SystemExit(__doc__)
