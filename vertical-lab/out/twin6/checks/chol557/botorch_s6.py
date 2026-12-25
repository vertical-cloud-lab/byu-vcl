#!/usr/bin/env python3
"""Issue 557: seed 6's failing draw (replay_s6/retry0.npz, the conventional lab's SAASBO seed 6 replayed on the fixed
engine, day 1460.542, aluminum, 251 rows) through three kernels: _k's expanded distances, direct differences
(tinygp.sqdist, what the fix uses and what BoTorch's SAAS likelihood uses), and BoTorch's own posterior object, whose
GPyTorch MaternKernel centers the inputs and then uses the expanded form; and whether that posterior needs jitter.
Run from vertical-lab/ with TWIN_PIN=portable PYTHONHASHSEED=0 PYTHONPATH=$PWD; prints what botorch_s6.txt holds. Without
the pin, torch takes another BLAS path and the GPyTorch matrix's smallest eigenvalue comes out −7.8e-5 rather than −7.3e-5:
the expanded form's error here is rounding, and its size depends on the order of the sums."""
import warnings
from pathlib import Path

import numpy as np
import torch

from twin.opt import saas6 as S, tinygp as TG

HERE = Path(__file__).resolve().parent
d = np.load(HERE / "replay_s6" / "retry0.npz")
X, ls, os_, noise, s = d["X"], d["ls"], d["os"], d["noise"], int(d["draw"])
l = ls[s]
print(f"{len(X)} rows, d = {X.shape[1]}, {len(os_)} draws; failing draw {s}: output scale {os_[s]:.3f}, noise {noise[s]:.1e}")
print("each draw's shortest lengthscale is on column", sorted(set(ls.argmin(1).tolist())),
      f"({ls.min(1).min():.1e} to {ls.min(1).max():.1e}); next shortest at least {np.sort(ls, 1)[:, 1].min():.0f}")
print(f"column 0: {(X[:, 0] == 0).sum()} rows at 0, {(X[:, 0] == 1).sum()} at 1, {len(np.unique(X[:, 0]))} distinct values")


def matern52(r2):
    r = np.sqrt(np.maximum(r2, 0.0))
    a = np.sqrt(5.0) * r
    return (1.0 + a + 5.0 / 3.0 * r2) * np.exp(-a)


Z = X / l
sq = (Z ** 2).sum(1)
K = {"expanded (_k)": os_[s] * matern52(np.maximum(sq[:, None] + sq[None, :] - 2.0 * Z @ Z.T, 0.0)),
     "direct (fix)": os_[s] * matern52(TG.sqdist(Z, Z))}
t = lambda a: torch.as_tensor(np.asarray(a, float), dtype=torch.double)
m = S.saas_model(X, np.random.default_rng(0).standard_normal(len(X)))      # y doesn't enter the matrix
m.load_mcmc_samples(dict(lengthscale=t(ls), outputscale=t(os_), noise=t(noise), mean=t(np.zeros(len(os_)))))
m.eval()
with torch.no_grad():
    K["BoTorch posterior (GPyTorch)"] = m.covar_module(t(X)).to_dense()[s].numpy()
for name, k in K.items():
    A = k + (noise[s] + 1e-8) * np.eye(len(X))
    try:
        np.linalg.cholesky(A)
        ok = "factors"
    except np.linalg.LinAlgError:
        ok = "np.linalg.cholesky refuses it"
    print(f"{name:30s} smallest eigenvalue {np.linalg.eigvalsh(A).min():+.2e}; {ok}; "
          f"max |difference from direct| {np.abs(k - K['direct (fix)']).max():.1e}")
from linear_operator import __version__ as lo_v, settings as LS
from linear_operator.utils.cholesky import psd_safe_cholesky
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    psd_safe_cholesky(t(K["BoTorch posterior (GPyTorch)"] + noise[s] * np.eye(len(X))))
print(f"linear_operator {lo_v} (cholesky_max_tries {LS.cholesky_max_tries.value()}): psd_safe_cholesky on BoTorch's matrix:",
      "; ".join(str(x.message) for x in w) or "no jitter")
