"""GP-BO's acquisition at the bound (2,408 rows), timed with numpy's BLAS on one thread and on all of them, in one
process (threadpoolctl), to see whether round 6f's gpbo_acq law is one core's: it was fitted on the wall-clock of
acquisitions whose numpy BLAS ran on the runner's four threads, because the timing scripts (checks/r6f/timing.py, and
checks/r6g/timing.py before round 6g's fix) import numpy before the twin applies its pin.

    python out/twin6/checks/r6g/acq_threads.py [flaime_al onr_cu]   # from vertical-lab; acq_threads.json

The posterior's hyperparameters are a fit on the first 600 rows (the acquisition's time doesn't depend on them).
Everything is simulated."""
import json, os, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
VL = str(HERE.parents[3])
sys.path[:0] = [VL, VL + "/out/twin6/checks/r6f"]
import numpy as np  # noqa: E402  (before the twin, as the timing scripts do)
from threadpoolctl import threadpool_info, threadpool_limits  # noqa: E402
import timing as T6F  # noqa: E402
import torch  # noqa: E402
torch.set_num_threads(1)
from twin.opt import saas6 as S6, think6 as T  # noqa: E402
from twin.opt.gp import Node, _hyper, subset_rows  # noqa: E402
from twin.opt.tinygp import TinyGP  # noqa: E402

out = dict(blas=[dict(api=i.get("internal_api"), threads=i.get("num_threads")) for i in threadpool_info()], runs=[])
for key in sys.argv[1:] or ["flaime_al"]:
    Xc, Xp = T6F._pool(key)
    X, y, sha = S6.bench_data(key, 4000, 0)
    d = X.shape[1]
    m0, _, _, _, _ = T6F.map_fit(X[:600], y[:600], 40)
    ls = m0.covar_module.lengthscale.detach().numpy().reshape(-1)
    m = T.bound_rows(lambda k: T.gp_suggest_s(k, d), 0.5)
    idx = subset_rows(X, y, m, ls=ls, tail="top")
    nd = Node("gp", refit_every=10 ** 9, seed=0)
    nd.max_n, nd.state, nd.n_fit = None, _hyper(m0.state_dict()), m - 1
    nd.fit(X[idx], y[idx])
    for lim in (None, 1, None, 1):
        t0, c0 = time.time(), time.process_time()
        if lim is None:
            T6F.acquire(TinyGP(nd), Xc, Xp, float(y.max()))
        else:
            with threadpool_limits(lim):
                T6F.acquire(TinyGP(nd), Xc, Xp, float(y.max()))
        r = dict(campaign=key, n=int(m), d=int(d), blas_threads=lim or "unlimited",
                 wall_s=round(time.time() - t0, 3), cpu_s=round(time.process_time() - c0, 3),
                 law_s=round(T.gpbo_acq_s(m, d), 3))
        out["runs"].append(r)
        print(json.dumps(r), flush=True)
out["note"] = ("numpy imported before the twin, as the timing scripts did; blas_threads 1 is threadpoolctl's "
               "limit on numpy's OpenBLAS, unlimited its default (this runner's four threads)")
(HERE / "acq_threads.json").write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(out))
