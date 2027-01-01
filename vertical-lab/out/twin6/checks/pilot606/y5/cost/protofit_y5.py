"""Five years (PR 606, the review of 2027-01-01, finding 4): the CPU of one of the lab's own protocol fits at n rows.

confirm606's recommendation rules (every 30 days from day 395 and on each readout day) and repeats (before each readout)
fit each quantity's GP afresh (``bo7.Fit(q, "gp", growth=0.0, n_min=1)``) on all the lab's rows of that quantity: about
eight MAP fits a recommendation day for aluminum (part 2's rule, and the pilot's beside it), none of them capped unless
``fit_max`` is on (fitcap606 caps every fit in a process). This times one such fit on synthetic smooth data with 23
inputs (aluminum's), exact (``M`` 0) or with ``fit_max=M``, and the posterior at every row (the rules' scoring), on one
thread. Prints one JSON line a size. Simulated.

    cd vertical-lab
    OMP_NUM_THREADS=1 python out/twin6/checks/pilot606/y5/cost/protofit_y5.py 0 300,550,1000,2000 > exact.jsonl
    OMP_NUM_THREADS=1 python out/twin6/checks/pilot606/y5/cost/protofit_y5.py 1000 550,1000,2000,4000 > capped.jsonl

Results: ``protofit_y5.jsonl`` (this runner, an AMD EPYC 9V45, 2027-01-01), read by ``project_y5.py``.
"""
import json
import os
import platform
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[6]))
from twin.opt import bo7  # noqa: E402

M = int(sys.argv[1])
ns = [int(x) for x in sys.argv[2].split(",")]
if M:
    from twin.opt import fitcap606  # noqa: E402
    fitcap606.install(M)


def _cpu():
    try:
        for line in Path("/proc/cpuinfo").read_text().splitlines():
            if line.startswith("model name"):
                return line.split(":", 1)[1].strip()
    except OSError:
        pass
    return platform.processor()


rng = np.random.default_rng(0)
d = 23
w = rng.standard_normal(d)
for n in ns:
    X = rng.random((n, d))
    y = np.sin(X @ w) + 0.3 * np.cos(2 * X[:, :5].sum(1)) + 0.1 * rng.standard_normal(n)
    f = bo7.Fit("ys", "gp", growth=0.0, n_min=1, seed=0)
    t0, c0 = time.perf_counter(), time.process_time()
    f.update(X, y)
    t1, c1 = time.perf_counter(), time.process_time()
    import torch  # noqa: E402
    with torch.no_grad():
        f.model.posterior(torch.as_tensor(X, dtype=torch.double)).mean
    c2 = time.process_time()
    print(json.dumps(dict(M=M, n=n, fit_cpu_s=round(c1 - c0, 2), fit_wall_s=round(t1 - t0, 2),
                          post_cpu_s=round(c2 - c1, 2), threads=torch.get_num_threads(), cpu=_cpu(),
                          omp=os.environ.get("OMP_NUM_THREADS"))), flush=True)
