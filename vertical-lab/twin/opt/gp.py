"""Gaussian-process helpers on BoTorch, sized for a 4-core runner running three twins at once.

* ``Node``: one output of a function-network node, or a plain objective: an ARD GP (BoTorch's ``SingleTaskGP``
  defaults: an RBF kernel with dimension-scaled log-normal lengthscale priors, Hvarfner et al. 2024), a MAP SAAS
  GP (``get_map_saas_model``: half-Cauchy shrinkage on the inverse lengthscales, Eriksson & Jankowiak 2021, fit to the
  MAP point), or a fully Bayesian SAAS GP (``SaasFullyBayesianSingleTaskGP`` with NUTS). Hyperparameters are refit
  when the data have grown enough (``refit_every``); in between the model is rebuilt on the new data with the
  previous hyperparameters, which costs milliseconds.
* ``sample``: independent marginal posterior draws at a batch of inputs (``(..., d)`` -> ``(S, ...)``), which is all an
  expected-improvement estimate over many candidates needs.
"""
from __future__ import annotations

import math
import time
import warnings

import numpy as np
import torch

warnings.filterwarnings("ignore")
torch.set_num_threads(1)
DT = torch.double
STATS = {"fits": 0, "fit_s": 0.0, "nuts": 0, "nuts_s": 0.0}


def _hyper(state: dict) -> dict:
    return {k: v for k, v in state.items() if "outcome_transform" not in k and "train" not in k
            and "input_transform" not in k}


# ------------------------------------------------------------------------------------------------- round 6g: the subset
# Sterling, issue 557 (2026-12-09): once a GP's predicted fit-plus-acquisition time passes a threshold
# (twin/opt/think6.py ``attach_bound``), "it fits on a fixed-size subset of its rows that keeps refreshing, instead of
# all of them". The subset's shares (of m rows): the newest, the best of the rest, and a space-filling spread of what is
# left (out/twin6/checks/r6g/subset.py tests the rule against fitting on every row).
SUBSET = dict(new=0.25, best=0.25, spread=0.5)
# Past its switch a bounded GP refits (its hyperparameters optimized afresh) only once its rows, all of them, have grown
# by this factor since its last refit, and by its own ``refit_every``; in between it is rebuilt on the refreshed subset
# with the hyperparameters it has. The networks' nodes refit on this rule anyway (net3.GROWTH); GP-BO's GP refits every
# 4 rows, which past the switch would mean a 0.5 h MAP fit every 4 results (about 410 h of a ten-year run's 530 h)
BOUND_GROWTH = 1.4


def recent_rows(n: int, m: int) -> np.ndarray:
    """A network node's ``m`` rows once it is bounded (round 6g): its newest half and a random half of the rest, drawn
    afresh at every fit (seeded by ``n``), which is the cap every GP had through round 6e (``max_n``) at the bound's
    size. A node's outputs have no good direction, so the utility GP's best share has nothing to pick; on the networks'
    own nodes this rule ranked first of the six tried (out/twin6/checks/r6g/subset_net_*.md). Sorted indices."""
    n, m = int(n), int(m)
    if n <= m:
        return np.arange(n)
    keep_new = np.arange(n - m // 2, n)
    old = np.random.default_rng(n).choice(n - m // 2, m - m // 2, replace=False)
    return np.sort(np.concatenate([old, keep_new]))


def subset_rows(X, y, m: int, ls=None, tail: str = "top") -> np.ndarray:
    """Which ``m`` of a GP's rows it fits on once it is bounded, chosen afresh at every fit (round 6g):

    * **the newest** quarter: the last rows of its data, so every new result is learned from as it comes;
    * **the best** quarter of the rest: the highest values (a utility GP's best results, ``tail="top"``), or the
      highest and the lowest eighth (``tail="both"``, tried for the networks' nodes, which keep ``recent_rows``
      instead);
    * **a space-filling spread** of what is left, the remaining half: farthest-point sampling (greedy max-min distance)
      from the rows already kept, in the inputs scaled by the GP's lengthscales (``ls``, its last fit's), so that the
      spread is in the distances the GP itself sees.

    Deterministic (a tie goes to the earlier row). Returns the kept rows' indices in their original order."""
    X = np.asarray(X, float)
    y = np.asarray(y, float).reshape(-1)
    n = len(y)
    m = int(m)
    if n <= m:
        return np.arange(n)
    keep = np.zeros(n, bool)
    n_new = min(int(round(m * SUBSET["new"])), m)
    keep[n - n_new:] = True
    n_best = min(int(round(m * SUBSET["best"])), m - n_new)
    rest = np.flatnonzero(~keep)
    if tail == "both":
        hi = n_best // 2
        top = rest[np.argsort(-y[rest], kind="stable")][:hi]
        keep[top] = True
        rest = np.flatnonzero(~keep)
        keep[rest[np.argsort(y[rest], kind="stable")][:n_best - hi]] = True
    else:
        keep[rest[np.argsort(-y[rest], kind="stable")][:n_best]] = True
    n_spread = m - int(keep.sum())
    if n_spread > 0:
        Z = X / np.asarray(ls, float).reshape(1, -1) if ls is not None else X
        cand = np.flatnonzero(~keep)
        Zc = Z[cand]
        zc2 = (Zc * Zc).sum(1)
        dmin = np.full(len(cand), np.inf)
        K = Z[keep]
        for i in range(0, len(K), 512):                    # each candidate's squared distance to the nearest kept row
            B = K[i:i + 512]
            d2 = zc2[:, None] + (B * B).sum(1)[None, :] - 2.0 * Zc @ B.T
            dmin = np.minimum(dmin, d2.min(1))
        dmin = np.maximum(dmin, 0.0)
        for _ in range(n_spread):
            j = int(np.argmax(dmin))
            keep[cand[j]] = True
            dmin = np.minimum(dmin, ((Zc - Zc[j]) ** 2).sum(1))
            dmin[j] = -1.0
    return np.flatnonzero(keep)


class Node:
    def __init__(self, kind: str = "gp", refit_every: int = 8, max_n: int = 600, nuts=(128, 128, 8), seed=0,
                 nuts_growth: float = 1.5):
        self.kind, self.refit_every, self.max_n, self.nuts, self.seed = kind, refit_every, max_n, nuts, seed
        self.nuts_growth = nuts_growth
        self.model, self.state, self.n_fit, self.n = None, None, 0, 0
        self.mcmc = None                 # saas_nuts: the last NUTS run's thinned hyperparameter samples
        self.ymean, self.ystd = 0.0, 1.0
        self.growth = 1.0                # round 3: also wait for the data to grow by this factor before a refit

    def ready(self) -> bool:
        return self.model is not None

    def _bound_switch(self, rows: int, d: int, bd: dict):
        """Round 6g: from here on this GP fits on ``bd['m']`` of its rows, chosen afresh at every fit
        (``subset_rows`` or ``recent_rows``), refit on its own rule counted in all its rows and at least
        ``BOUND_GROWTH``'s. Records when, at what n and why."""
        from twin.opt import think6
        t_h = think6.suggest_s(bd, rows, d) / 3600.0
        what = (f"{int(bd.get('outs', 1))} output{'s' if int(bd.get('outs', 1)) > 1 else ''} refit at {rows} rows and "
                f"the network's decision with every output at {rows}" if bd.get("law") == "net"
                else f"its MAP fit at {rows} rows and GP-BO's acquisition")
        sim_h = getattr(self, "sim_h", None)
        self.bounded = dict(node=bd.get("node"), n=int(rows), d=int(d),
                            sim_day=None if sim_h is None else round(float(sim_h) / 24.0, 3),
                            predicted_h=round(t_h, 4), threshold_h=float(bd["h"]), m=int(bd["m"]),
                            n_fit_before=int(self.n_fit), fits=0, rebuilds=0,
                            reason=(f"its rows passed the fixed bound of {int(bd['m'])} (the GP check's run, "
                                    f"twin/gpcheck6.py; a suggestion that refits it at n = {rows} would take {t_h:.4g} "
                                    f"h on the reference machine)" if bd.get("fixed") else
                                    f"a suggestion that refits this GP at n = {rows} would take {t_h:.4g} h on the "
                                    f"reference machine ({what}), more than {float(bd['h']):g} h")
                                   + f": from here on it fits on {int(bd['m'])} of its rows ("
                                   + ("its newest half and a random half of the rest" if bd.get("rule") == "recent"
                                      else "the newest quarter, the best quarter of the rest, a space-filling half of "
                                           "what is left") + "), chosen afresh at every fit")
        self.rows_fit, self.rows = int(self.n_fit), int(self.n)

    def _lengthscales(self, d: int):
        """The last fitted model's ARD lengthscales (d,), or None."""
        try:
            ls = self.model.covar_module.lengthscale.detach().numpy().reshape(-1).astype(float)
        except Exception:
            return None
        return ls if ls.shape == (d,) and np.all(np.isfinite(ls)) and np.all(ls > 0) else None

    def fit(self, X, y, rng=None):
        X = np.asarray(X, float)
        y = np.asarray(y, float).reshape(-1)
        ok = np.isfinite(y) & np.all(np.isfinite(X), axis=1)
        X, y = X[ok], y[ok]
        if len(y) < 3:
            self.model = None
            return
        if self.max_n is not None and len(y) > self.max_n:   # keep the newest half and a random half of the rest
            keep_new = np.arange(len(y) - self.max_n // 2, len(y))
            r = np.random.default_rng(len(y))
            old = r.choice(len(y) - self.max_n // 2, self.max_n - self.max_n // 2, replace=False)
            idx = np.concatenate([old, keep_new])
            X, y = X[idx], y[idx]
        bd = getattr(self, "bound", None) if self.kind == "gp" else None
        rows = len(y)
        if bd is not None:                            # round 6g (``bound``): past the threshold, a subset of the rows
            from twin.opt import think6
            if bd.get("m") is None:
                bd["m"] = think6.bound_rows(lambda k, _d=X.shape[1]: think6.suggest_s(bd, k, _d), bd["h"])
            if getattr(self, "bounded", None) is None and rows > bd["m"]:
                self._bound_switch(rows, X.shape[1], bd)
            if getattr(self, "bounded", None) is not None:
                if self.model is not None and rows == getattr(self, "rows", None):
                    return                            # nothing new (counted in all its rows, not the subset's)
                idx = (recent_rows(rows, bd["m"]) if bd.get("rule") == "recent" else
                       subset_rows(X, y, bd["m"], ls=self._lengthscales(X.shape[1]), tail=bd.get("tail", "top")))
                X, y = X[idx], y[idx]
            else:
                bd = None
        if bd is None and self.model is not None and len(y) == self.n:
            return
        self.ymean, self.ystd = float(y.mean()), float(y.std() + 1e-6)
        Xt = torch.tensor(X, dtype=DT)
        Yt = torch.tensor(((y - self.ymean) / self.ystd).reshape(-1, 1), dtype=DT)
        if bd is not None:                            # round 6g: its refit rule counted in all its rows, at least
            need_fit = self.state is None or rows >= max(self.rows_fit + self.refit_every,       # BOUND_GROWTH's
                                                         math.ceil(self.rows_fit * max(self.growth, BOUND_GROWTH)))
            self.rows = rows
            if need_fit:
                self.rows_fit = rows
            self.bounded["fits" if need_fit else "rebuilds"] += 1
        else:
            need_fit = self.state is None or len(y) >= max(self.n_fit + self.refit_every,
                                                           math.ceil(self.n_fit * self.growth))
        t0 = time.time()
        if self.kind == "saas_nuts":
            # NUTS on a geometric schedule: a fresh chain when the data have grown by refit_every points and by the
            # factor nuts_growth since the last one (n = 3, 7, 11, 17, 26, 39, 59, 89, 134, ... at 4 and 1.5); in
            # between, the model is rebuilt on the new data with the last chain's hyperparameter samples (the same
            # reuse the MAP GPs get). A chain at every new point cost 25-170 s at n = 30-140 on the runner, about
            # 33 CPU-hours for 12 SAASBO seeds.
            from botorch.fit import fit_fully_bayesian_model_nuts
            from botorch.models.fully_bayesian import SaasFullyBayesianSingleTaskGP
            m = SaasFullyBayesianSingleTaskGP(Xt, Yt)
            due = self.mcmc is None or len(y) >= max(self.n_fit + self.refit_every,
                                                     math.ceil(self.n_fit * self.nuts_growth))
            if due:
                cap = {}
                orig = m.load_mcmc_samples

                def _capture(samples, _orig=orig):
                    cap["s"] = {kk: vv.detach().clone() for kk, vv in samples.items()}
                    return _orig(samples)

                m.load_mcmc_samples = _capture
                w, ns, th = self.nuts
                fit_fully_bayesian_model_nuts(m, warmup_steps=w, num_samples=ns, thinning=th, disable_progbar=True,
                                              seed=self.seed + len(y))
                self.mcmc, self.n_fit = cap.get("s"), len(y)
                STATS["nuts"] += 1
                STATS["nuts_s"] += time.time() - t0
            else:
                m.load_mcmc_samples(self.mcmc)
                m.eval()
            self.model, self.n = m, len(y)
            return
        if self.kind == "saas_map":
            from botorch.models.map_saas import get_map_saas_model
            m = get_map_saas_model(Xt, Yt)
            if isinstance(m, tuple):
                m = m[0]
        else:
            from botorch.models import SingleTaskGP
            m = SingleTaskGP(Xt, Yt)
        if need_fit:
            from botorch.fit import fit_gpytorch_mll
            from gpytorch.mlls import ExactMarginalLogLikelihood
            try:
                fit_gpytorch_mll(ExactMarginalLogLikelihood(m.likelihood, m))
            except Exception:
                pass
            self.state = _hyper(m.state_dict())
            self.n_fit = len(y)
            STATS["fits"] += 1
            STATS["fit_s"] += time.time() - t0
        else:
            try:
                m.load_state_dict(self.state, strict=False)
            except Exception:
                pass
        m.eval()
        self.model, self.n = m, len(y)
        led = getattr(self, "think", None)
        if led is not None:                           # round 6f (``think``): the fit's time on the reference machine
            from twin.opt import think6
            think6.charge(led, "fit" if need_fit else "rebuild",
                          (think6.map_fit_s if need_fit else think6.rebuild_s)(len(y), X.shape[1]))

    def predict(self, X):
        """Posterior mean and standard deviation (original units) at X (..., d).

        Round 6 (``chunk``, set on the network policies' nodes by twin/opt/net6.py; None everywhere else, so rounds
        2-5 compute exactly what they did): the points are predicted at most ``chunk`` at a time along the points
        axis (``X[..., i:i + chunk, :]``, each piece its own posterior call). gpytorch builds the joint predictive
        covariance of every point in a call and the policies use only its diagonal, so a call over M points costs
        M x M work on top of the M solves; 64-point calls cut that to M x 64. The means and variances are the same
        numbers up to the last bits (a point's result depends on what else is in its call), so round 6's rows are
        made with it and not without."""
        X = np.asarray(X, float)
        c = getattr(self, "chunk", None)
        if c and X.ndim >= 2 and X.shape[-2] > c:
            parts = [self._predict(np.ascontiguousarray(X[..., i:i + c, :])) for i in range(0, X.shape[-2], c)]
            return np.concatenate([m for m, _ in parts], axis=-1), np.concatenate([s for _, s in parts], axis=-1)
        return self._predict(X)

    def _predict(self, X):
        Xt = torch.as_tensor(np.asarray(X, float), dtype=DT)
        with torch.no_grad():
            post = self.model.posterior(Xt)
            mu = post.mean.squeeze(-1)
            var = post.variance.squeeze(-1)
            if self.kind == "saas_nuts":           # mixture over the MCMC samples: (s, ..., )
                m = mu.mean(0)
                v = (var + mu ** 2).mean(0) - m ** 2
                mu, var = m, v
        return mu.numpy() * self.ystd + self.ymean, np.sqrt(np.clip(var.numpy(), 1e-12, None)) * self.ystd

    def sample(self, X, S, rng):
        """S independent marginal draws at each input: X (M, d) -> (S, M); X (S, M, d) -> (S, M)."""
        X = np.asarray(X, float)
        mu, sd = self.predict(X)
        z = rng.standard_normal((S,) + mu.shape[-1:]) if X.ndim == 2 else rng.standard_normal(mu.shape)
        return mu + sd * z


def expected_improvement(samples_u: np.ndarray, best: float) -> np.ndarray:
    """MC expected improvement over ``best`` from utility samples (S, M)."""
    return np.maximum(samples_u - best, 0.0).mean(axis=0)
