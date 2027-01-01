"""Five years (PR 606, 2027-01-01): does anything before day 365 depend on the run's horizon?

    python out/twin6/checks/pilot606/y5/horizon/horizon_y5.py CKPT_A CKPT_B OUT.json

Two saves of the same run (lab, planner, seed), one made with ``DAYS=365`` and one with ``DAYS=1826``, both stopped
at the same simulated hour (``pilot606.py ... stop_h=H``). Compares what the lab did up to that hour: each campaign's
trace (round 7's ``trace8.trace_campaign``: every design, its lots, runs, builds and tests, the planner's counters),
the twin's daily log, the planner's counters, the engine's clock and its queue, and every random generator's state.
Writes the differences found (none expected). Everything is simulated.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VL = HERE.parents[5]
sys.path.insert(0, str(VL / "out" / "twin6" / "checks" / "acqopt591" / "round8"))
sys.path.insert(0, str(VL / "out" / "twin6" / "checks" / "pilot606" / "stage0" / "slow"))
import common606s as CS                                        # noqa: E402

A, B, OUT = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
CS.setup("/tmp/horizon_acqlog")
import numpy as np                                              # noqa: E402

from twin import ckpt6                                          # noqa: E402
import trace8                                                   # noqa: E402


def norm(x):
    return json.loads(json.dumps(x, default=str, sort_keys=True))


def state(p):
    st = ckpt6.load(str(p))
    tw = st["tw"]
    out = dict(days=st["days"], run_id=st["run_id"], g=tw._loop["g"], step=tw._loop["step"], q=len(tw._loop["q"]),
               h=tw.h, campaigns={}, daily=norm(getattr(tw, "daily", {})))
    for k, c in tw.campaigns.items():
        pol = getattr(c.policy, "inner", c.policy)
        out["campaigns"][k] = dict(trace=norm(trace8.trace_campaign(c)), counts=norm(dict(getattr(pol, "counts", {}) or {})),
                                   spent=c.spent if hasattr(c, "spent") else None, horizon_h=c.horizon_h)
    out["globals"] = norm(st.get("globals"))
    out["rng0"] = norm(st.get("rng0"))
    return out


def diff(a, b, path="", out=None, cap=40):
    out = [] if out is None else out
    if len(out) >= cap:
        return out
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b), key=str):
            if k not in a or k not in b:
                out.append(f"{path}/{k}: only in {'B' if k not in a else 'A'}")
            else:
                diff(a[k], b[k], f"{path}/{k}", out, cap)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append(f"{path}: length {len(a)} against {len(b)}")
        for i, (x, y) in enumerate(zip(a, b)):
            diff(x, y, f"{path}[{i}]", out, cap)
    elif a != b:
        out.append(f"{path}: {str(a)[:80]} against {str(b)[:80]}")
    return out


sa, sb = state(A), state(B)
expected = {"/days", "/h"}                      # the horizon itself, and the loop's end (self.h)
d = [x for x in diff(sa, sb) if x.split(":")[0] not in expected]
res = dict(a=A.name, b=B.name, days=(sa["days"], sb["days"]), hour=(sa["g"], sb["g"]),
           h=(sa["h"], sb["h"]), horizon_h={k: (sa["campaigns"][k]["horizon_h"], sb["campaigns"][k]["horizon_h"])
                                           for k in sa["campaigns"]},
           n_designs={k: len(sa["campaigns"][k]["trace"].get("designs", [])) for k in sa["campaigns"]},
           counts_a={k: sa["campaigns"][k]["counts"] for k in sa["campaigns"]},
           differences=d, identical=not d)
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(res, indent=1, default=str))
print(json.dumps({k: res[k] for k in ("a", "days", "hour", "h", "horizon_h", "n_designs", "identical")}, default=str))
for x in d[:20]:
    print("  ", x)
