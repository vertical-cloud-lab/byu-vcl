"""One row of issue 605's paired check: round 7's ``trace_row.py`` with ``bofn7`` registered and copper's open
CALPHAD node given its own error (``twin/opt/calphad7.py``) for every planner.

    cd vertical-lab
    python out/twin6/checks/bofn605/run605.py LAB POLICY SEED DAYS OUT_PREFIX [key=value ...]

The arguments are ``trace_row.py``'s (round 7: ``out/twin6/checks/acqopt591/round7/trace_row.py``), and the row and
trace it writes are the same. ``OUT_PREFIX.patches.json`` records what this script changed before the run. The paired
check passes ``a7=edge,lots,targets``. Everything is simulated.

``TWIN605_STOP_AT=<epoch seconds>`` ends a run that is still going at that wall-clock time: the twin stops at the next
simulated day's boundary (round 6's own ``Twin6._stop``, the checkpoint hook), the horizon is set to that day and the
run finishes there, so the row and the trace are written as for a shorter year (a run that ends before the deadline is
untouched). ``OUT_PREFIX.stopped.json`` then says on which day it stopped. Hand-written because round 6's hook saves a
checkpoint and writes no row; with the horizon moved, the engine's own reports (spend, stock, demonstrations) are
those of the shorter run.
"""
import json
import os
import runpy
import sys
import time
from pathlib import Path

a = [x for x in sys.argv[1:] if not x.startswith("--") and "=" not in x]
os.environ["TWIN6_DAYS"] = str(int(a[3]))              # read when bench6 is imported
sys.path.insert(0, ".")
from twin.opt import bofn7, calphad7                    # noqa: E402

bofn7.install()
if os.environ.get("TWIN605_CALPHAD7", "1") == "1":
    calphad7.install()
Path(a[4] + ".patches.json").write_text(json.dumps(dict(bofn7="registered in bench6.make_policies",
                                                        calphad7=calphad7.installed(), shift_K=calphad7.SHIFT_K,
                                                        kappa_rms=calphad7.KAPPA_RMS, argv=sys.argv[1:]), indent=1))
STOPPED = {}
if os.environ.get("TWIN605_STOP_AT"):
    from twin import bench6 as B6
    from twin import round6 as R6
    _at = float(os.environ["TWIN605_STOP_AT"])
    _run_async = R6.Twin6.run_async

    def run_async(self, *aa, **kw):
        self._stop = lambda g: g > 0 and g % 24.0 == 0.0 and time.time() >= _at
        s = _run_async(self, *aa, **kw)
        if s is None:                                   # the deadline: this simulated day is the run's last
            g = float(self._loop["g"])
            STOPPED.update(day=g / 24.0, wall_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                           why="wall-clock deadline TWIN605_STOP_AT", stop_at_epoch=_at)
            self.h = g
            self._stop = None
            s = _run_async(self, *aa, **kw)
        self._stop = None
        return s

    R6.Twin6.run_async = run_async
    _simulate = B6.simulate

    def simulate(cfg, *aa, **kw):
        out, tw = _simulate(cfg, *aa, **kw)
        if STOPPED and out is not None:
            out["days_run"] = STOPPED["day"]
            out["stopped"] = dict(STOPPED)
            Path(a[4] + ".stopped.json").write_text(json.dumps(STOPPED, indent=1))
        return out, tw

    B6.simulate = simulate
runpy.run_path(str(Path("out/twin6/checks/acqopt591/round7/trace_row.py")), run_name="__main__")
