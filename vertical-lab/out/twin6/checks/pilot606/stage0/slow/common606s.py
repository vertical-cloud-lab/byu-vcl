"""Stage 0, slow day 359: shared set-up for the scripts in this folder.

``setup()`` configures the engine and the planners exactly as ``pilot606.py``'s module level does for
``vertical gpbo7_cal 6 365`` (the installs, round 8's switches, ``calib606.use_in_arms606``), without importing
``pilot606.py`` itself (it parses ``sys.argv`` and is being edited on this branch). The pilot's day-boundary hooks
(confirmations on days 300 and 330, recommendations) are not installed: nothing here crosses a day's boundary
after the checkpoint's own (day 359, whose hook already ran before the save).

``load_ckpt(path)`` restores the twin as ``bench6.simulate`` does (``ckpt6.load``, then the global generators).
``Snap`` saves and loads a *decision state*: the twin and the view at the moment the aluminum planner is called, with
the global generators, so that one planner call can be replayed in a fresh process.

Run every script from ``vertical-lab`` with ``TWIN_PIN=portable PYTHONHASHSEED=0 OMP_NUM_THREADS=1
OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 MALLOC_ARENA_MAX=2`` and ``ulimit -v 6500000``. Everything is simulated.
"""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
VL = HERE.parents[5]                      # vertical-lab
PILOT = VL / "out" / "twin6" / "checks" / "pilot606"
NAME = "vertical_gpbo7_cal_s6"


def setup(log_dir="/tmp/slow/acqlog"):
    os.environ["TWIN6_DAYS"] = "365"
    os.environ["TWIN_ACQOPT_LOG"] = str(log_dir)
    os.chdir(VL)
    for p in (str(PILOT / "acqopt591" / "round8"), str(VL)):
        if p not in sys.path:
            sys.path.insert(0, p)
    import twin                                             # noqa: F401  (the pin, before numpy)
    import numpy as np                                      # noqa: F401
    import torch
    torch.set_num_threads(1)
    from twin import confirm606 as CF
    from twin.opt import arms606, bo7, bofn7, calphad7, gpbo_ga
    bofn7.install()
    arms606.install()
    calphad7.install()
    CF.install()
    try:
        from twin.opt import arms_s0                         # noqa: F401
        arms_s0.install(screen="pilot")
    except ImportError:
        pass
    bo7._BO7.WARM_GENS = 25
    gpbo_ga._Opt.CU_LIQUIDUS_CAP = True
    bo7._BO7.REFIT_GROWTH_BY = {"log_por": 0.05}
    bo7.RandomFiltered.REFIT_GROWTH_BY = {"log_por": 0.05}
    bofn7.BOFN7.DEFER_SIMS = True
    bofn7.BOFN7.RELEASE = True
    from twin.opt import calib606
    calib606.use_in_arms606()
    from twin import repro
    return dict(pin=repro.STATE.get("pin"), late=repro.STATE.get("late"))


def load_ckpt(path):
    from twin import ckpt6
    t0 = time.time()
    st = ckpt6.load(path)
    ckpt6.set_globals_state(st["globals"])
    return st, time.time() - t0


def save_snap(path, tw, v, n, extra=None):
    """The decision state: the twin and the view (one pickle, so their shared objects stay shared) and the global
    generators, uncompressed."""
    from twin import ckpt6
    t0 = time.time()
    blob = ckpt6.dumps(dict(tw=tw, v=v, n=n, globals=ckpt6.globals_state(), extra=extra or {}))
    Path(path).write_bytes(blob)
    return len(blob), time.time() - t0


def load_snap(path):
    import pickle
    from twin import ckpt6
    t0 = time.time()
    st = pickle.loads(Path(path).read_bytes())
    ckpt6.set_globals_state(st["globals"])
    # arms_s0 (since 2026-12-31 00:48) seals the view: its ``estimate`` and ``load`` reach the campaign through a
    # registry by a token the campaign keeps, and a campaign registers only at its next view. A saved view is used
    # here without a new one, so register the campaigns under their own tokens (what arms_s0.lab_token does).
    try:
        from twin.opt import arms_s0
    except ImportError:
        arms_s0 = None
    if arms_s0 is not None and hasattr(arms_s0, "_LABS"):
        for camp in st["tw"].campaigns.values():
            if camp.__dict__.get("_s0_lab") is not None:
                arms_s0._LABS[camp._s0_lab] = camp
    return st, time.time() - t0


def redirect_log(pol, path):
    """Point the planner's decision log (``gpbo_ga._Logger``, pickled with the path of the job that made the save) at
    ``path``."""
    lg = getattr(pol, "log", None)
    if lg is None or not getattr(lg, "on", False):
        return
    lg.dir = Path(path)
    lg.dir.mkdir(parents=True, exist_ok=True)


def cpu_s():
    return time.process_time()


def status_mb():
    out = {}
    try:
        for line in Path("/proc/self/status").read_text().splitlines():
            k = line.split(":")[0]
            if k in ("VmRSS", "VmHWM", "VmPeak", "VmSize"):
                out[k + "_MB"] = round(int(line.split()[1]) / 1024.0, 1)
    except OSError:
        pass
    return out
