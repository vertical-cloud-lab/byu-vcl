"""PR 606, five years (2027-01-01): **an approximation, labeled** ``fit_max=M``. Every hyperparameter fit of every
model-based planner (MAP by ``fit_gpytorch_mll``, or NUTS by ``fit_fully_bayesian_model_nuts``) sees at most ``M`` of
the model's rows, and the model is then conditioned on all its rows with those hyperparameters. It is inert while no
model has more than ``M`` rows, so a run with ``M`` above its rows is the exact planner, bit for bit.

    from twin.opt import fitcap606
    fitcap606.install(1000)           # before any planner fits; ``install(0)`` does nothing

**Why** (out/twin6/checks/pilot606/y5/): the automated lab has about 4,500 rows by year 5. One NUTS fit of
``gpbo7_cal``'s porosity model took 234 CPU s at 500 rows, and its cost grows as the cube of the rows, so about 47
CPU-h at 4,500, and a five-year run refits about 45 times (every 5 % of growth): hundreds of CPU-h in NUTS alone, four
models' worth for SAASBO. A cap on the rows a fit sees holds each fit near its cost at ``M`` rows, while the model's
predictions still use every row (exact conditioning). It is milder than a cap on the model's rows, which would throw
data away (plan606.md section 9).

**The rule, the same for every model-based planner** (``gpbo7`` and its ablations, ``gpbo7_cal``, ``saasbo7``, the
network planners' node models, ``random_filtered``'s models, the recommendation's models):

* which rows: the ``M`` rows whose own identity hashes smallest, a row's identity being its inputs' bytes and which
  repeat of those inputs it is (``subset_rows``). So the subset is a uniform random one, the same for the same rows
  across processes and resumes, and **stable and nested**: a row stays in it until ``M`` rows with smaller hashes have
  arrived, so a refit on 10 % more rows changes about 10 % of the subset, and round-off in the targets changes nothing.
  (Until the review of 2027-01-01, finding 6, it was a fresh draw keyed on the row count and every target's bytes:
  each refit drew a new subset, overlapping the last by about ``M``/n, and a last-bit change anywhere reshuffled it.);
* in the model's own units: the subset is a copy of the model with those rows (its inputs and its standardized targets,
  and for a fixed-noise model those rows' noise), so the outcome transform is the one fitted to all rows;
* the fit itself is BoTorch's, unchanged (the same optimizer, priors, NUTS settings and seed); MAP: the copy's fitted
  parameters are copied into the model; NUTS: the copy's MCMC draws are loaded into the model;
* the refit schedule is unchanged (``bo7.Fit``'s growth is counted on all rows);
* the classifier of whether a lot is made (``bo7.MadeModel``, a variational GP with at most 128 inducing points) is not
  an exact GP and is left alone.

Counters in ``STATS`` (fits capped, the largest model seen). Validate before any run depends on it: year 1 of the
automated lab on paired seeds with ``M`` scaled down so that it engages (y5/README.md, group ``approx1``).
Everything is simulated.
"""
from __future__ import annotations

import copy
import hashlib

M = 0                      # 0: off
STATS = dict(map_capped=0, nuts_capped=0, map_full=0, nuts_full=0, max_rows=0)
_ORIG = {}


def _t():
    import torch
    return torch


def row_hashes(X):
    """Each row's hash: SHA-256 of its inputs' bytes (float64) and its occurrence among identical inputs (a repeat of
    a design is its own row), first 8 bytes. ``X``: (n, d)."""
    import numpy as np
    torch = _t()
    A = X.detach().to(torch.double).contiguous().cpu().numpy()
    seen, h = {}, np.empty(A.shape[0], dtype=np.uint64)
    for i in range(A.shape[0]):
        b = A[i].tobytes()
        k = seen.get(b, 0)
        seen[b] = k + 1
        h[i] = int.from_bytes(hashlib.sha256(b + int(k).to_bytes(4, "little")).digest()[:8], "little")
    return h


def subset_rows(X, m: int):
    """The rows a capped fit sees: the ``m`` rows of ``X`` (n, d) whose ``row_hashes`` are smallest, sorted."""
    import numpy as np
    h = row_hashes(X)
    return np.sort(np.argsort(h, kind="stable")[:int(m)])


def _fit_mll(mll, *args, **kwargs):
    """``fit_gpytorch_mll``, on at most ``M`` rows of an exact GP (see the module)."""
    torch = _t()
    from botorch.utils.transforms import is_ensemble
    from gpytorch.likelihoods import FixedNoiseGaussianLikelihood
    from gpytorch.mlls import ExactMarginalLogLikelihood
    from gpytorch.models import ExactGP
    orig = _ORIG["mll"]
    model = getattr(mll, "model", None)
    if not M or not isinstance(mll, ExactMarginalLogLikelihood) or not isinstance(model, ExactGP) or \
            is_ensemble(model) or model.train_targets.dim() != 1:
        return orig(mll, *args, **kwargs)
    model.train()                                   # the original inputs (BoTorch transforms them in eval mode)
    n = int(model.train_targets.shape[-1])
    STATS["max_rows"] = max(STATS["max_rows"], n)
    if n <= M:
        STATS["map_full"] += 1
        return orig(mll, *args, **kwargs)
    idx = torch.as_tensor(subset_rows(model.train_inputs[0], M), dtype=torch.long)
    sub = copy.deepcopy(model)
    X0 = sub.train_inputs[0]
    sub.set_train_data(inputs=(X0[..., idx, :],), targets=sub.train_targets[..., idx], strict=False)
    lik = sub.likelihood
    if isinstance(lik, FixedNoiseGaussianLikelihood):
        nc = lik.noise_covar
        nc.noise = nc.noise[..., idx]
    orig(ExactMarginalLogLikelihood(sub.likelihood, sub), *args, **kwargs)
    with torch.no_grad():
        P = dict(sub.named_parameters())
        for name, p in model.named_parameters():
            p.copy_(P[name])
    mll.eval()
    STATS["map_capped"] += 1
    return mll


def _fit_nuts(model, *args, **kwargs):
    """``fit_fully_bayesian_model_nuts``, on at most ``M`` rows (see the module)."""
    torch = _t()
    orig = _ORIG["nuts"]
    pm = getattr(model, "pyro_model", None)
    if not M or pm is None or getattr(pm, "train_Y", None) is None:
        return orig(model, *args, **kwargs)
    n = int(pm.train_Y.shape[-2])
    STATS["max_rows"] = max(STATS["max_rows"], n)
    if n <= M:
        STATS["nuts_full"] += 1
        return orig(model, *args, **kwargs)
    idx = torch.as_tensor(subset_rows(pm.train_X, M), dtype=torch.long)
    sub = copy.deepcopy(model)
    spm = sub.pyro_model
    yv = spm.train_Yvar
    spm.set_inputs(train_X=spm.train_X[..., idx, :], train_Y=spm.train_Y[..., idx, :],
                   train_Yvar=None if yv is None else yv[..., idx, :])
    got = {}
    load = sub.load_mcmc_samples

    def keep(mcmc_samples):
        got["s"] = {k: v.clone() for k, v in mcmc_samples.items()}
        return load(mcmc_samples)

    sub.load_mcmc_samples = keep
    orig(sub, *args, **kwargs)
    model.load_mcmc_samples(got["s"])
    model.eval()
    STATS["nuts_capped"] += 1
    return None


def install(m: int) -> int:
    """Cap every hyperparameter fit at ``m`` rows (0: off; nothing is patched). Returns ``m``."""
    global M
    M = int(m or 0)
    if not M or _ORIG:
        return M
    import botorch.fit as BF
    _ORIG["mll"] = BF.fit_gpytorch_mll
    _ORIG["nuts"] = BF.fit_fully_bayesian_model_nuts
    BF.fit_gpytorch_mll = _fit_mll
    BF.fit_fully_bayesian_model_nuts = _fit_nuts
    import botorch
    if getattr(botorch, "fit_gpytorch_mll", None) is _ORIG["mll"]:
        botorch.fit_gpytorch_mll = _fit_mll
    return M


def uninstall():
    global M
    M = 0
    if not _ORIG:
        return
    import botorch
    import botorch.fit as BF
    BF.fit_gpytorch_mll = _ORIG.pop("mll")
    BF.fit_fully_bayesian_model_nuts = _ORIG.pop("nuts")
    if getattr(botorch, "fit_gpytorch_mll", None) is _fit_mll:
        botorch.fit_gpytorch_mll = BF.fit_gpytorch_mll
