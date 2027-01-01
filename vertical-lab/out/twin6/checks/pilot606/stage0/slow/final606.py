"""Stage 0, slow day 359: a decision's picks scored both ways on one machine.

    python out/twin6/checks/pilot606/stage0/slow/final606.py SNAP N_PICKS

Runs the saved decision (``snap606.py``) with fast606's cuts, and after each pick's genetic search scores the design
the planner will record (the search's best, on the grid as the planner puts it) with the cut and with BoTorch's own
path, in the same acquisition. Stops after ``N_PICKS`` picks. The stuck run's values for the same picks were made on
other CPUs without the pin; these are made here, so the two values differ only by the cut. Everything is simulated.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import common606s as CS                                        # noqa: E402

SNAP, N = sys.argv[1], int(sys.argv[2])
pin = CS.setup("/tmp/slow/finallog")
import numpy as np                                              # noqa: E402

from twin.opt import acqopt as AO                               # noqa: E402
from twin.opt import fast606                                    # noqa: E402

fast606.install()
st, _ = CS.load_snap(SNAP)
tw, v, n = st["tw"], st["v"], st["n"]
pol = tw.campaigns["flaime_al"].policy
CS.redirect_log(getattr(pol, "inner", pol), "/tmp/slow/finallog")
OUT = []
orig = AO.optimize


class _Stop(Exception):
    pass


def optimize(acq, dom, seeds=None, *a, **kw):
    res = orig(acq, dom, seeds, *a, **kw)
    z = res["z"]
    zg = dom.to_grid(z)
    zq = zg if zg is not None else z
    acq.acqf._fast606 = True
    t = time.process_time()
    v_rows = float(acq(zq[None])[0])
    t_rows = time.process_time() - t
    acq.acqf._fast606 = False
    t = time.process_time()
    v_bt = float(acq(zq[None])[0])
    t_bt = time.process_time() - t
    acq.acqf._fast606 = True
    OUT.append(dict(pick=len(OUT) + 1, z=np.asarray(zq).tolist(), value_rows=v_rows, value_botorch=v_bt,
                    diff=v_rows - v_bt, rel=(v_rows - v_bt) / abs(v_bt), cpu_rows_s=round(t_rows, 4),
                    cpu_botorch_s=round(t_bt, 3)))
    print(json.dumps(OUT[-1]), flush=True)
    if len(OUT) >= N:
        raise _Stop()
    return res


AO.optimize = optimize
t0 = time.process_time()
try:
    pol.propose(v, n)
except _Stop:
    pass
print(json.dumps(dict(snap=SNAP, pin=pin, picks=[{k: x[k] for k in x if k != "z"} for x in OUT],
                      process_cpu_s=round(CS.cpu_s(), 1), fast606=dict(fast606.STATS))), flush=True)
