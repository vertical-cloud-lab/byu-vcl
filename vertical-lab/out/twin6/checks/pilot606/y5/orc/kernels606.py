"""PR 606, five years (2027-01-01): the planners' dense kernels timed on CPU threads and on a GPU in double precision,
part of ORC's timing test (README.md section 5). Everything the twin simulates is simulated; this times arithmetic.

    python kernels606.py cpu OUT.json [--threads 1,4,8,16] [--n 500,1500,2500,4500]
    python kernels606.py gpu OUT.json [--n 500,1500,2500,4500]          # torch on the one CUDA device, float64

**Why kernels.** No planner here runs on a GPU (every model and tensor is on the CPU), so a GPU can't be timed on a
real decision without porting the planners first. What a port could gain is bounded by the algebra a decision spends
its time in, at the sizes five years reach:

* ``chol``: the Cholesky factor of an n x n kernel matrix (every fit, every conditioning);
* ``cholinv``: its inverse from the factor (``bofn7._GPPart`` caches one per node a decision);
* ``solve``: a triangular solve against m right-hand sides (the rows cut, prune606, BoTorch's posterior);
* ``mm``: an (m x n) by (n x n) product, the network planners' per-candidate cost (samples x points rows against a
  node's cached inverse; bofn7 scores 64 candidates a chunk with 128 samples), m = 8,192.

Each kernel is timed as the median of ``REPS`` calls after a warm-up, in wall seconds; on a GPU with
``torch.cuda.synchronize()``. The report gives GFLOP/s and the speedup over one CPU thread. An L40S's float64 rate is
a small fraction of its float32 rate, unlike an A100's, so the test asks for both where ORC has them.
"""
from __future__ import annotations

import json
import os
import platform
import statistics
import sys
import time
from pathlib import Path

REPS = 5
M = 8192


def flops(kind, n, m):
    return {"chol": n ** 3 / 3.0, "cholinv": 2.0 * n ** 3 / 3.0, "solve": float(n) * n * m,
            "mm": 2.0 * m * n * n}[kind]


def bench(torch, dev, n, m, sync):
    g = torch.Generator(device="cpu").manual_seed(n)
    A = torch.randn(n, n, generator=g, dtype=torch.float64)
    K = (A @ A.T) / n + torch.eye(n, dtype=torch.float64)
    B = torch.randn(m, n, generator=g, dtype=torch.float64)
    K, B = K.to(dev), B.to(dev)
    L = torch.linalg.cholesky(K)
    out = {}
    calls = {"chol": lambda: torch.linalg.cholesky(K),
             "cholinv": lambda: torch.cholesky_inverse(L),
             "solve": lambda: torch.linalg.solve_triangular(L, B.T, upper=False),
             "mm": lambda: B @ K}
    for kind, f in calls.items():
        f()
        sync()
        ts = []
        for _ in range(REPS):
            t0 = time.perf_counter()
            f()
            sync()
            ts.append(time.perf_counter() - t0)
        s = statistics.median(ts)
        out[kind] = dict(s=round(s, 6), gflops=round(flops(kind, n, m) / s / 1e9, 2))
    return out


def main(argv):
    mode, outp = argv[0], Path(argv[1])
    kv = {argv[i][2:]: argv[i + 1] for i in range(2, len(argv) - 1, 2) if argv[i].startswith("--")}
    ns = [int(x) for x in kv.get("n", "500,1500,2500,4500").split(",")]
    import torch
    res = dict(mode=mode, host=platform.node().split(".")[0][:3] + "*", torch=torch.__version__, m=M, reps=REPS,
               cpu=open("/proc/cpuinfo").read().split("model name")[1].split("\n")[0].strip(": \t"),
               slurm_cpus=os.environ.get("SLURM_CPUS_PER_TASK"), runs={})
    if mode == "cpu":
        for t in [int(x) for x in kv.get("threads", "1,4,8,16").split(",")]:
            torch.set_num_threads(t)
            res["runs"][str(t)] = {str(n): bench(torch, "cpu", n, M, lambda: None) for n in ns}
            print(t, json.dumps(res["runs"][str(t)]), flush=True)
    else:
        if not torch.cuda.is_available():
            res["error"] = "no CUDA device"
        else:
            res["gpu"] = torch.cuda.get_device_name(0)
            res["runs"]["gpu"] = {str(n): bench(torch, "cuda", n, M, torch.cuda.synchronize) for n in ns}
            print(json.dumps(res["runs"]["gpu"]), flush=True)
    base = res["runs"].get("1")
    if base:
        for k, r in res["runs"].items():
            for n, kinds in r.items():
                for kind, x in kinds.items():
                    x["speedup_vs_1"] = round(base[n][kind]["s"] / x["s"], 2)
    outp.parent.mkdir(parents=True, exist_ok=True)
    outp.write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
