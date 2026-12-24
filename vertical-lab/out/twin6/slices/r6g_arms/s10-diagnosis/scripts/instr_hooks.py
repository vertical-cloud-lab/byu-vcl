"""Extra hooks for the instrumented copy: the start of every GP hyperparameter refit (node, rows, inputs), every
L-BFGS evaluation of the marginal likelihood inside it (seconds, value), and every fit attempt's end (status,
iterations, evaluations). Imported by instrumented.py before the run starts; changes no number the run computes."""
import time
import math
import numpy as np


def install(log, STATE, node_name):
    from twin.opt import gp as GP
    import botorch.optim.core as BOC
    orig_fit = GP.Node.fit

    def fit(self, X, y, rng=None):
        Xa = np.asarray(X, float)
        ya = np.asarray(y, float).reshape(-1)
        if Xa.ndim == 2 and len(ya) == len(Xa):
            n = int((np.isfinite(ya) & np.all(np.isfinite(Xa), axis=1)).sum())
        else:
            n = len(ya)
        due = (self.kind == "gp" and n >= 3 and not (self.model is not None and n == self.n) and
               (self.state is None or n >= max(self.n_fit + self.refit_every, math.ceil(self.n_fit * self.growth))))
        if due and n >= 1000:
            import os, torch, pickle
            os.makedirs("/tmp/s10/fitdata", exist_ok=True)
            fn = f"/tmp/s10/fitdata/{node_name(self).replace(':', '_').replace('[', '').replace(']', '')}_n{n}.pkl"
            with open(fn, "wb") as fh:
                pickle.dump(dict(X=Xa.copy(), y=ya.copy(), torch_rng=torch.get_rng_state().clone(), np_state=None,
                                 node=node_name(self), n=n, n_fit=self.n_fit, state=self.state, kind=self.kind,
                                 refit_every=self.refit_every, growth=self.growth, g=STATE.get("g")), fh)
            log(ev="fit_data_saved", file=fn)
        if due:
            STATE["fit"] = dict(node=node_name(self), n=n, d=int(Xa.shape[1]), t0=time.time(), evals=0, attempts=0)
            log(ev="fit_start", node=node_name(self), n=n, d=int(Xa.shape[1]), n_fit_before=self.n_fit,
                g=STATE.get("g"))
        try:
            return orig_fit(self, X, y, rng)
        finally:
            if due:
                f = STATE.pop("fit", {})
                log(ev="fit_end", node=node_name(self), n=n, s=round(time.time() - f.get("t0", time.time()), 2),
                    evals=f.get("evals"), attempts=f.get("attempts"), g=STATE.get("g"))

    GP.Node.fit = fit
    orig_min = BOC.minimize_with_timeout

    def mwt(fun, x0, *a, **kw):
        f = STATE.get("fit")
        if f is None:
            return orig_min(fun, x0, *a, **kw)
        f["attempts"] += 1
        att = f["attempts"]

        def fun2(x, *aa, **kk):
            t = time.time()
            r = fun(x, *aa, **kk)
            f["evals"] += 1
            val = r[0] if isinstance(r, tuple) else r
            if f["n"] >= 1000:
                log(ev="mll_eval", node=f["node"], n=f["n"], attempt=att, k=f["evals"], s=round(time.time() - t, 3),
                    f=float(val))
            return r

        t1 = time.time()
        res = orig_min(fun2, x0, *a, **kw)
        log(ev="attempt_end", node=f["node"], n=f["n"], attempt=att, s=round(time.time() - t1, 2),
            status=int(getattr(res, "status", -1)), success=bool(getattr(res, "success", False)),
            message=str(getattr(res, "message", ""))[:160], nit=int(getattr(res, "nit", -1) or -1),
            nfev=int(getattr(res, "nfev", -1) or -1), fun=float(getattr(res, "fun", float("nan"))))
        return res

    BOC.minimize_with_timeout = mwt
