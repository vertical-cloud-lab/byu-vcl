"""Fault 3 (PR 606, 2026-12-31): rerun ``conventional_bofn7_pn_s2``, which raised ``NotPSDError`` on day 322 of
stage 0's hosted run, through the job script with its own arguments, and keep what fails.

    cd vertical-lab
    python out/twin6/checks/pilot606/stage0/faults/rerun_notpsd_s0.py OUT_DIR [opt=value ...]   # extra job options

Wraps ``bofn7._chol`` so that a matrix ``psd_safe_cholesky`` turns away is saved (``OUT_DIR/notpsd_*.pt``: the
matrix, its eigenvalues and the call's stack) before the error is raised again, and records every call that needed
jitter (``OUT_DIR/chol_jitter.jsonl``). The truth is not read. Everything is simulated."""
import json
import runpy
import sys
import traceback
from pathlib import Path

OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
EXTRA = sys.argv[2:]
sys.path.insert(0, ".")
import twin                                               # noqa: E402,F401
import torch                                              # noqa: E402
from twin.opt import bofn7                                # noqa: E402

_orig = bofn7._chol
N = [0, 0]
LOG = open(OUT / "chol_jitter.jsonl", "a")


def _chol(C):
    N[0] += 1
    try:
        L, info = torch.linalg.cholesky_ex(C)
        if bool((info > 0).any()):                        # the plain factorization fails: jitter will be needed
            ev = torch.linalg.eigvalsh(C)
            LOG.write(json.dumps(dict(call=N[0], shape=list(C.shape), min_eig=float(ev.min()),
                                      max_eig=float(ev.max()))) + "\n")
            LOG.flush()
        return _orig(C)
    except Exception as e:
        N[1] += 1
        ev = torch.linalg.eigvalsh(C)
        torch.save(dict(C=C.detach().clone(), eig=ev, err=repr(e), stack=traceback.format_stack()),
                   OUT / f"notpsd_{N[1]}.pt")
        print(f"rerun_notpsd: NotPSD at call {N[0]}: shape {tuple(C.shape)}, eigenvalues {float(ev.min()):.3e} to "
              f"{float(ev.max()):.3e}", flush=True)
        raise


bofn7._chol = _chol
sys.argv = ["pilot606.py", "conventional", "bofn7", "2", "365", str(OUT), "name=conventional_bofn7_pn_s2", "fast=1",
            "noise=pilot", "hours=5.0"] + EXTRA
runpy.run_path("out/twin6/checks/pilot606/pilot606.py", run_name="__main__")
