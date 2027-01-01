"""Stage 0, slow day 359: what the reproducibility pin costs the decision's matrix products.

    python out/twin6/checks/pilot606/stage0/slow/pinmm606.py OUT_JSON > out/twin6/checks/pilot606/stage0/slow/log_pinmm606.txt

For each ``TWIN_PIN`` (twin/repro.py: ``portable``, ``avx2``, ``off``) a fresh interpreter imports ``twin`` first (so
the pin takes effect, as pilot606.py does since stage 0) and times, on one thread, in double precision:

* ``R``: the fully Bayesian model's ``K(X_full, X_train) S`` for 16 candidates (16 draws x 16 candidates x 220 x 579
  by 579 x 579; GPyTorch's ``exact_predictive_covar``, the largest single cost of BoTorch's path at day 359);
* ``sample``: drawing 2048 samples of 64 blocks of 535 x 535 (``prune_inferior_points``' sampling at day 359, the
  largest single cost left with fast606's cuts);
* ``chol``: 64 Cholesky factorizations of 535 x 535.

GFLOP/s by CPU time. Everything is simulated.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

VL = Path(__file__).resolve().parents[6]
CODE = r"""
import json, os, time
import twin
from twin import repro
import torch
torch.set_num_threads(1)
torch.manual_seed(0)
def rate(fn, flop, reps=3):
    fn()
    t = time.process_time()
    for _ in range(reps):
        fn()
    return round(flop * reps / (time.process_time() - t) / 1e9, 2)
A = torch.randn(16, 16, 220, 579, dtype=torch.double); S = torch.randn(16, 1, 579, 579, dtype=torch.double)
L = torch.linalg.cholesky(torch.eye(535, dtype=torch.double) * 535 + 0.0).expand(64, 535, 535).contiguous()
B = torch.randn(64, 535, 2048, dtype=torch.double)
M = torch.randn(64, 535, 535, dtype=torch.double); P = M @ M.transpose(-1, -2) + 535 * torch.eye(535, dtype=torch.double)
out = dict(pin=os.environ.get("TWIN_PIN"), state=repro.STATE.get("pin"), late=repro.STATE.get("late"),
           MKL_CBWR=os.environ.get("MKL_CBWR"), ATEN_CPU_CAPABILITY=os.environ.get("ATEN_CPU_CAPABILITY"),
           R=rate(lambda: A @ S, 16 * 16 * 220 * 579 * 579 * 2),
           sample=rate(lambda: L @ B, 64 * 535 * 535 * 2048 * 2, reps=2),
           chol=rate(lambda: torch.linalg.cholesky(P), 64 * 535 ** 3 / 3))
print(json.dumps(out))
"""

res = []
for pin in ("portable", "avx2", "off"):
    env = {k: v for k, v in os.environ.items() if not k.startswith(("MKL_", "OPENBLAS_CORETYPE", "ATEN_", "NPY_",
                                                                     "ONEDNN_"))}
    env.update(TWIN_PIN=pin, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", PYTHONHASHSEED="0")
    p = subprocess.run([sys.executable, "-c", CODE], cwd=VL, env=env, capture_output=True, text=True)
    line = [x for x in p.stdout.splitlines() if x.startswith("{")]
    r = json.loads(line[-1]) if line else dict(pin=pin, error=p.stderr[-2000:])
    print(json.dumps(r), flush=True)
    res.append(r)
cpu = next((x.split(":", 1)[1].strip() for x in open("/proc/cpuinfo") if x.startswith("model name")), None)
Path(sys.argv[1]).write_text(json.dumps(dict(cpu=cpu, runs=res), indent=1))
print("cpu:", cpu)
