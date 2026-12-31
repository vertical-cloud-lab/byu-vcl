"""Stage 0, slow day 359: one acquisition, scored with and without fast606's ``rows`` cut, in one process.

    source out/twin6/checks/pilot606/stage0/slow/env606.sh
    python out/twin6/checks/pilot606/stage0/slow/cands606.py SNAP > out/twin6/checks/pilot606/stage0/slow/log_cands606.txt

Builds the first pick's acquisition of a saved decision state exactly as the planner does (``acq1606.first_acq``),
draws 32 designs uniformly from the campaign's domain (generator seed 0) and scores them:

1. BoTorch's own path, 16 designs, 8 a call (``Acq``'s chunk for an ensemble), timed;
2. the same again 4 a call, under cProfile (top 40 by cumulative time): BoTorch's path is bit-identical across chunks;
3. with ``rows``, 8, 16 and 64 a call (``chunk`` = 64 is the second cut), timed, and the differences from 1.

Everything is simulated.
"""
from __future__ import annotations

import cProfile
import io
import pstats
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common606s as CS  # noqa: E402

pin = CS.setup("/tmp/slow/candslog")
import numpy as np  # noqa: E402

from twin.opt import fast606  # noqa: E402

import acq1606  # noqa: E402

fast606.install()
print("pin", pin)
box = acq1606.first_acq(sys.argv[1])
acq, dom = box["acq"], box["dom"]
f = acq.acqf
print("build (data, model updates, cost line, Acq with pruning) cpu %.1f s" % box["cpu_build_s"])
print("X_baseline", tuple(f.X_baseline.shape), "baseline_L", tuple(f._baseline_L.shape),
      "n_base", acq.n_base, "kept", acq.n_base_kept, "pending", acq.n_pend0, "kept", acq.n_pend)
for i, m in enumerate(acq.model.models):
    print(" model", i, type(m).__name__, "train", tuple(m.train_inputs[0].shape), type(m.covar_module).__name__)
rng = np.random.default_rng(0)
Z = dom.sample_uniform(48, rng)
Z = Z[[not dom.check_exact(z) for z in Z]][:32]
print("designs", Z.shape)


def timed(fn):
    t = time.process_time()
    out = fn()
    return out, time.process_time() - t


f._fast606 = False
v0, t0 = timed(lambda: acq(Z[:16], chunk=8))
print("BoTorch's path, 16 designs, 8 a call: %.2f s cpu (%.3f s a design)" % (t0, t0 / 16))
pr = cProfile.Profile()
pr.enable()
v0b, t0b = timed(lambda: acq(Z[:16], chunk=4))
pr.disable()
print("BoTorch's path, 16 designs, 4 a call (under cProfile): %.2f s cpu; bit-identical to 8 a call: %s"
      % (t0b, bool(np.array_equal(v0, v0b))))
s = io.StringIO()
pstats.Stats(pr, stream=s).sort_stats("cumulative").print_stats(40)
print(s.getvalue())
f._fast606 = True
v1, t1 = timed(lambda: acq(Z[:16], chunk=8))
print("rows, 16 designs, 8 a call: %.3f s cpu, including the first call's check of BoTorch's path on %d designs"
      % (t1, fast606.FIRST_N), {k: fast606.STATS[k] for k in ("slow_cpu_s", "map_dup", "map_nodup")})
v1b, t1b = timed(lambda: acq(Z[:16], chunk=8))
print("rows, 16 designs, 8 a call, again: %.3f s cpu (%.4f s a design); bit-identical to the first: %s"
      % (t1b, t1b / 16, bool(np.array_equal(v1, v1b))))
v2, t2 = timed(lambda: acq(Z[:16], chunk=16))
v3, t3 = timed(lambda: acq(Z, chunk=64))
print("rows, 16 a call: %.3f s; 32 designs at 64 a call: %.3f s (%.4f s a design)" % (t2, t3, t3 / len(Z)))
d = np.abs(v1 - v0)
print("values (log acquisition x P(made) per $), BoTorch's path:", np.array2string(v0[:6], precision=15))
print("values with rows:                                      ", np.array2string(v1[:6], precision=15))
print("rows (8 a call) vs BoTorch: max |diff| %.3e, max relative %.3e" % (d.max(), (d / np.abs(v0)).max()))
print("rows 8 vs 16 a call: bit-identical %s, max |diff| %.3e" % (np.array_equal(v1, v2), np.abs(v1 - v2).max()))
print("rows 8 vs 64 a call: bit-identical %s, max |diff| %.3e; 64 a call vs BoTorch: max |diff| %.3e"
      % (np.array_equal(v1, v3[:16]), np.abs(v1 - v3[:16]).max(), np.abs(v3[:16] - v0).max()))
print("same order of the 16 designs both ways:", bool(np.array_equal(np.argsort(v0), np.argsort(v1))),
      "| smallest gap between two of BoTorch's values %.3e" % np.diff(np.sort(v0)).min())
print("STATS", fast606.STATS)
print("process cpu %.1f s" % CS.cpu_s())
