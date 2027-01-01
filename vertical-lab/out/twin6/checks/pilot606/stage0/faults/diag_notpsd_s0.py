"""Fault 3 (PR 606, 2026-12-31): carry ``conventional_bofn7_pn_s2`` on from a kept checkpoint to the decision that
raised ``NotPSDError``, and keep what the failing node had: its fitted part (training inputs over the lengthscale,
lengthscales, Kinv, noise read back from Kinv), the inputs whose covariance failed, and that covariance.

    cd vertical-lab
    python out/twin6/checks/pilot606/stage0/faults/diag_notpsd_s0.py CKPT OUT_DIR [opt=value ...]

``CKPT`` is a checkpoint ``rerun_notpsd_s0.py`` kept (``keep=270,300,315``). Writes ``OUT_DIR/fail_N.pt`` at each
failure (the run stops at the first, as the hosted one did). The truth is not read. Everything is simulated."""
import runpy
import shutil
import sys
import traceback
from pathlib import Path

CKPT, OUT = sys.argv[1], Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)
EXTRA = sys.argv[3:]
NAME = "conventional_bofn7_pn_s2"
shutil.copyfile(CKPT, OUT / f"{NAME}.ckpt.xz")
sys.path.insert(0, ".")
import twin                                               # noqa: E402,F401
import torch                                              # noqa: E402
from twin.opt import bofn7                                # noqa: E402

_orig = bofn7._chol
N = [0, 0]
_init = bofn7._GPPart.__init__


def _part_init(self, gp):
    """The part as bofn7 builds it, keeping the fitted noise too (to rebuild K and its factor in the analysis)."""
    _init(self, gp)
    self._noise = gp.likelihood.noise.detach().reshape(-1).clone()


bofn7._GPPart.__init__ = _part_init


def _part_state(part):
    return {k: getattr(part, k) for k in ("ls", "Xs", "c", "alpha", "Kinv", "lo", "rng", "ym", "ysd", "n", "_noise")
            if hasattr(part, k)}


def _chol(C):
    N[0] += 1
    try:
        return _orig(C)
    except Exception as e:
        N[1] += 1
        fr = sys._getframe(1)
        loc = fr.f_locals
        rec = dict(C=C.detach().clone(), eig=torch.linalg.eigvalsh(C), err=repr(e), call=N[0],
                   where=fr.f_code.co_name, stack=traceback.format_stack())
        nd, part = loc.get("nd"), loc.get("part")
        if nd is not None:
            rec["node"] = nd.name
            rec["parents"] = list(nd.parents)
        if part is not None:
            rec["part"] = _part_state(part)
        for k in ("ZBs", "Zs", "mu", "cov", "XB", "X"):
            if k in loc and torch.is_tensor(loc[k]):
                rec[k] = loc[k].detach().clone()
        net = loc.get("self")
        if net is not None and getattr(net, "_XB", None) is not None:
            rec["XB"] = net._XB.clone()
        torch.save(rec, OUT / f"fail_{N[1]}.pt")
        print(f"diag_notpsd: NotPSD at call {N[0]} in {rec['where']}, node {rec.get('node')}: shape {tuple(C.shape)}, "
              f"eigenvalues {float(rec['eig'].min()):.3e} to {float(rec['eig'].max()):.3e}", flush=True)
        raise


bofn7._chol = _chol
sys.argv = ["pilot606.py", "conventional", "bofn7", "2", "365", str(OUT), f"name={NAME}", "fast=1",
            "noise=pilot", "hours=5.0"] + EXTRA
runpy.run_path("out/twin6/checks/pilot606/pilot606.py", run_name="__main__")
