"""Round 6f: how big a network run's checkpoint gets once its GPs keep every row, and how long saving it takes.

    python out/twin6/checks/r6f/ckpt_size.py [--n 600 1000 1500] [--policy bofn3] [--cpus 2]   # ckpt_size.json

From ``vertical-lab/`` under round 6's pin (``TWIN_PIN=portable PYTHONHASHSEED=0``). A checkpoint (``twin/ckpt6.py``)
pickles the whole twin with cloudpickle, its policies' GP nodes included, and each node's BoTorch model keeps what its
first prediction cached (the Cholesky factor of its n x n covariance). So, past the 600-row cap, a checkpoint grows as
the square of the nodes' rows. For each n this loads round 6's committed day-300 checkpoint of the automated lab's main
arm (``checks/late/``, as ``timing.py net`` does), grows every node of both campaigns to n rows (``timing.inflate``),
rebuilds each on its rows with the hyperparameters it had fitted and predicts once (so its cache is what a run's would
be after a decision), then times ``ckpt6.dumps`` and xz at ``ckpt6.save``'s preset 1, and reads the process's memory.
The sum of each output's n squared (``sum_n2``) is what the sizes are fitted to. Everything is simulated.
"""
from __future__ import annotations

import argparse
import json
import lzma
import os
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
VL = HERE.parents[3]
if str(VL) not in sys.path:
    sys.path.insert(0, str(VL))
sys.path.insert(0, str(HERE))


def _rss_mb(field="VmRSS"):
    for line in open("/proc/self/status"):
        if line.startswith(field + ":"):
            return round(int(line.split()[1]) / 1024.0, 1)
    return None


def one(policy: str, n: int) -> dict:
    from timing import LATE, inflate
    from twin import ckpt6
    src = VL / "out" / "twin6" / "checks" / "late" / LATE[policy]
    st = ckpt6.load(src)
    tw, pols = st["tw"], st["pols"]
    g = tw._loop["g"]
    sum_n2, outs = 0, 0
    for key in ("flaime_al", "onr_cu"):
        pol, c = pols[key], tw.campaigns[key]
        D0 = pol.datasets(c.view(g))
        rng = np.random.default_rng([6, n, 1 if key == "flaime_al" else 2])
        for k, (X, Ys) in D0.items():
            if len(X) < 3:
                continue
            Xi, Yi = inflate(X, Ys, n, rng)
            for nd, y in zip(pol.nodes[k], Yi):
                nd.max_n, nd.refit_every, nd.growth = None, 10 ** 9, 1e9     # rebuilt with its fitted hyperparameters
                nd.model, nd.n = None, 0
                nd.fit(np.asarray(Xi), np.asarray(y))
                if nd.ready():
                    nd.predict(np.asarray(Xi)[:1])
                    sum_n2 += len(Xi) ** 2
                    outs += 1
    rss0 = _rss_mb()
    t = time.perf_counter()
    raw = ckpt6.dumps(dict(st, format=ckpt6.FORMAT))
    t_pickle = time.perf_counter() - t
    t = time.perf_counter()
    comp = lzma.compress(raw, preset=1)
    t_xz = time.perf_counter() - t
    out = dict(policy=policy, n=n, outputs=outs, sum_n2=sum_n2, raw_mb=round(len(raw) / 2 ** 20, 1),
               xz_mb=round(len(comp) / 2 ** 20, 1), pickle_s=round(t_pickle, 1), xz_s=round(t_xz, 1),
               rss_mb_before=rss0, rss_mb_after=_rss_mb(), hwm_mb=_rss_mb("VmHWM"), day=round(g / 24.0, 3),
               ckpt=LATE[policy])
    print(json.dumps(out), flush=True)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", nargs="+", type=int, default=[600, 1000, 1500])
    ap.add_argument("--policy", default="bofn3")
    ap.add_argument("--cpus", default=None)
    a = ap.parse_args(argv)
    if a.cpus:
        os.sched_setaffinity(0, {int(x) for x in a.cpus.split(",")})
    import torch
    torch.set_num_threads(1)
    rows = []
    for n in a.n:                                   # each n in a fresh interpreter, so memory is each size's own
        import subprocess
        p = subprocess.run([sys.executable, __file__, "--one", a.policy, str(n)], capture_output=True, text=True)
        line = [x for x in p.stdout.splitlines() if x.startswith("{")]
        if p.returncode or not line:
            print(p.stderr[-2000:], file=sys.stderr)
            return 1
        rows.append(json.loads(line[-1]))
        print(line[-1], flush=True)
    # bytes per output's n squared, by least squares through the rows (raw and xz)
    x = np.array([r["sum_n2"] for r in rows], float)
    fit = {k: float(np.dot(x, [r[k] * 2 ** 20 for r in rows]) / np.dot(x, x)) for k in ("raw_mb", "xz_mb")}
    rec = dict(what=__doc__.strip().splitlines()[0], cpu=_cpu(), rows=rows,
               bytes_per_n2=dict(raw=round(fit["raw_mb"], 2), xz=round(fit["xz_mb"], 2)))
    (HERE / "ckpt_size.json").write_text(json.dumps(rec, indent=1) + "\n")
    print(json.dumps(rec["bytes_per_n2"]))
    return 0


def _cpu() -> str:
    try:
        for line in open("/proc/cpuinfo"):
            if line.startswith("model name"):
                return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return "?"


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--one":
        import torch
        torch.set_num_threads(1)
        one(sys.argv[2], int(sys.argv[3]))
        sys.exit(0)
    sys.exit(main(sys.argv[1:]))
