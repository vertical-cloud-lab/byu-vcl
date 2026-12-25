"""Offline probe of one GP refit, on the training data the instrumented copy saved when the refit was due
(/tmp/s10/fitdata/*.pkl). Builds the model exactly as twin/opt/gp.py Node.fit does (BoTorch SingleTaskGP on the
standardized rows, float64, one thread, round 6's pin) and either

  evals K   times K evaluations of the negative marginal likelihood and its gradient (BoTorch's own closure) at the
            starting hyperparameters, under gpytorch's default settings (n > 800: CG and stochastic Lanczos) and with
            Cholesky forced (max_cholesky_size above n), and how much the default value moves between two
            evaluations at the same point (its random probes);
  fit       the full fit, as the twin runs it, every evaluation logged (with --rng, from the torch state saved at
            the refit's start, the same numbers as the run's own fit of that node).

  fit ... --warm  the same fit started from the node's previous hyperparameters (the pickle's ``state``, what the
            node was fitted with last) instead of BoTorch's defaults: what a warm-started refit would cost.

Usage: python fitprobe.py FITDATA.pkl evals 3 OUT.jsonl | fit OUT.jsonl [--rng] [--warm]
Writes JSON lines; changes nothing in the repository."""
import os
import sys
import json
import time
import pickle
sys.path.insert(0, "/home/runner/work/byu-vcl/byu-vcl/vertical-lab")
os.environ.setdefault("TWIN_PIN", "portable")
os.environ.setdefault("PYTHONHASHSEED", "0")
from twin import repro  # noqa: F401  (the pin, as bench6 applies it)
import numpy as np
import torch
from twin.opt import gp as GP

src, mode = sys.argv[1], sys.argv[2]
d = pickle.load(open(src, "rb"))
X = np.asarray(d["X"], float)
y = np.asarray(d["y"], float).reshape(-1)
ok = np.isfinite(y) & np.all(np.isfinite(X), axis=1)
X, y = X[ok], y[ok]
ymean, ystd = float(y.mean()), float(y.std() + 1e-6)
Xt = torch.tensor(X, dtype=GP.DT)
Yt = torch.tensor(((y - ymean) / ystd).reshape(-1, 1), dtype=GP.DT)
from botorch.models import SingleTaskGP
from gpytorch.mlls import ExactMarginalLogLikelihood
import gpytorch
import linear_operator


def out(fh, **kw):
    kw["t"] = round(time.time(), 2)
    fh.write(json.dumps(kw) + "\n")
    fh.flush()


if mode == "evals":
    K, dst = int(sys.argv[3]), sys.argv[4]
    fh = open(dst, "a")
    from botorch.optim.closures import get_loss_closure_with_grads
    from botorch.optim.utils import get_parameters
    out(fh, ev="data", node=d["node"], n=len(y), d=X.shape[1], src=os.path.basename(src))
    for label, ctx in (("default (CG and Lanczos above 800 rows)", None), ("Cholesky forced", "chol")):
        torch.manual_seed(0)
        m = SingleTaskGP(Xt, Yt)
        mll = ExactMarginalLogLikelihood(m.likelihood, m)
        mll.train()
        params = get_parameters(mll, requires_grad=True)
        closure = get_loss_closure_with_grads(mll, parameters=params)
        vals = []
        for i in range(K):
            t0 = time.time()
            if ctx == "chol":
                with linear_operator.settings.max_cholesky_size(10 ** 7), gpytorch.settings.max_cholesky_size(10 ** 7):
                    loss, grads = closure()
            else:
                loss, grads = closure()
            dt = time.time() - t0
            vals.append(float(loss))
            out(fh, ev="eval", how=label, i=i, s=round(dt, 3), loss=float(loss),
                grad_norm=float(sum(float((g ** 2).sum()) for g in grads if g is not None) ** 0.5))
        out(fh, ev="evals_done", how=label, loss_spread=float(max(vals) - min(vals)), n=len(y))
elif mode == "fit":
    dst = sys.argv[3]
    fh = open(dst, "a")
    if "--rng" in sys.argv:
        torch.set_rng_state(d["torch_rng"])
    import botorch.optim.core as BOC
    from botorch.fit import fit_gpytorch_mll
    orig = BOC.minimize_with_timeout
    st = dict(k=0, att=0)

    def mwt(fun, x0, *a, **kw):
        st["att"] += 1

        def fun2(x, *aa, **kk):
            t0 = time.time()
            r = fun(x, *aa, **kk)
            st["k"] += 1
            out(fh, ev="mll_eval", attempt=st["att"], k=st["k"], s=round(time.time() - t0, 3),
                f=float(r[0] if isinstance(r, tuple) else r))
            return r
        t1 = time.time()
        res = orig(fun2, x0, *a, **kw)
        out(fh, ev="attempt_end", attempt=st["att"], s=round(time.time() - t1, 2), status=int(res.status),
            success=bool(res.success), message=str(res.message)[:160], nit=int(res.nit), nfev=int(res.nfev),
            fun=float(res.fun))
        return res
    BOC.minimize_with_timeout = mwt
    m = SingleTaskGP(Xt, Yt)
    warm = "--warm" in sys.argv
    if warm:
        prev = d.get("state") or d.get("prev_state")
        m.load_state_dict(prev, strict=False)
    out(fh, ev="fit_start", node=d["node"], n=len(y), d=X.shape[1], rng="saved" if "--rng" in sys.argv else "fresh",
        start="previous hyperparameters" if warm else "BoTorch defaults")
    t0 = time.time()
    try:
        fit_gpytorch_mll(ExactMarginalLogLikelihood(m.likelihood, m))
        err = None
    except Exception as e:  # the twin swallows this too (gp.py)
        err = repr(e)[:300]
    out(fh, ev="fit_end", s=round(time.time() - t0, 2), evals=st["k"], attempts=st["att"], error=err)
