"""Round 6d's identity check: with the switch ``consum`` off, round 6d is round 6c as it was on twin tree 87e6095.

    python out/twin6/checks/r6d/identity.py run TREE LAB R6C OUT   # one two-year run in TREE (a vertical-lab dir)
    python out/twin6/checks/r6d/identity.py compare A B            # the two runs' records, key by key

``run`` simulates the heuristic and the funnel (seed 0, HPC scale 1, generous stock, two years) in TREE's engine with
``r6c`` = R6C (``true`` on the old engine, ``no-consum`` on round 6d's) and writes what the run did: its row without
the config, code, timing and environment, and its event log (the bookings, the results, and round 6's stock, cash,
crucible and held-results logs). Round 6d's new report fields (the consumables' tracking, the crucible pools' dates,
the fourth switch) are left out of both, so what is compared is everything the run did. Everything is simulated.
"""
from __future__ import annotations

import json
import os
import sys
import time

NEW_STOCK = ("cons_rule", "cons_rate_d", "cons_wait_days", "n_cons_waits", "cons_items_short", "cons_usd",
             "cons_left_usd", "metal_usd", "metal_left_usd")
NEW_READ = ("cons_wait_days", "metal_usd", "metal_left_usd", "cons_usd", "cons_left_usd", "consumables")


def strip(out: dict) -> dict:
    out = {k: v for k, v in out.items() if k not in ("cfg", "code", "timing", "env", "seconds", "label")}
    r6 = out.get("r6") or {}
    for st in (r6.get("stock") or {}).values():
        for k in NEW_STOCK:
            st.pop(k, None)
    rc = r6.get("r6c") or {}
    rc.pop("consumables", None)
    rc.pop("crucible_pools", None)
    rc.pop("switches", None)
    for st in (rc.get("stock") or {}).values():
        for k in NEW_STOCK:
            st.pop(k, None)
    for row in ((out.get("readouts") or {}).get("at") or {}).values():
        for c in (row.get("campaigns") or {}).values():
            for k in NEW_READ:
                c.pop(k, None)
    return out


def run(tree, lab, r6c, dest):
    sys.path.insert(0, tree)
    os.chdir(tree)
    os.environ.setdefault("TWIN6_OUT", f"/tmp/r6d/identity_out_{os.getpid()}")
    from twin import bench6 as B
    from twin import bench2 as B2
    plan = "parallel" if lab == "vertical" else "external"
    cfg = B._cfg(lab, plan, "fast", "generous", 0, days=730, r6c=r6c, hpc=dict(scale=1))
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


def compare(fa, fb):
    a, b = json.load(open(fa)), json.load(open(fb))
    res = dict(a=dict(run_id=a["run_id"], tree=a["tree"], commit=a["commit"], dirty=a["dirty"]),
               b=dict(run_id=b["run_id"], tree=b["tree"], commit=b["commit"], dirty=b["dirty"]),
               row_equal=a["row"] == b["row"], log_equal=a["log"] == b["log"],
               n_bookings=len(a["log"].get("events", [])), n_results=len(a["log"].get("results", [])),
               differences=diff(a["row"], b["row"]) + diff(a["log"], b["log"], "log"))
    print(json.dumps(res, indent=1))
    return res


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(*sys.argv[2:6])
    elif sys.argv[1] == "compare":
        compare(*sys.argv[2:4])
    else:
        raise SystemExit(__doc__)
