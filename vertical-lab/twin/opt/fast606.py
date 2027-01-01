"""PR 606, stage 0: opt-in cuts to the cost of ``gpbo7``-family decisions that keep the planner's picks
(out/twin6/checks/pilot606/stage0/slow/slow606.md has the measurements).

    from twin.opt import fast606
    fast606.install()                 # every cut below; or install(["rows"]) for some

Nothing changes unless ``install()`` is called. The cuts patch ``bo7.Acq`` and BoTorch's
``qLogNoisyExpectedImprovement`` in this process only; ``uninstall()`` restores them. Plan606.md's section 9 sorts cuts
into two classes, and each cut says which it is:

* **exact reuse** (bit-identical): the same floating-point operations on the same inputs, done once instead of many
  times, so every value the search sees is the same bit for bit;
* **exact in algebra, different round-off**: the same mathematics in another order, so values agree to round-off
  (about 1e-13 relative here, measured) and the picks are the same unless two designs tie to that precision.

**Where a decision's time goes** (``gpbo7_cal``, automated lab, day 359; profiles in the folder above): about 98 % in
the genetic search's acquisition evaluations, and of each evaluation about 96 % in the models' joint posterior over
(baseline, candidate), 86 % in the fully Bayesian porosity model's. BoTorch's qLogNEI with ``cache_root=True`` caches
the Cholesky factor of the baseline's posterior covariance, but each call still asks every model for the posterior over
the whole ``X_full = [X_baseline; x]`` (219 + 1 rows at day 359), and GPyTorch computes ``K(X_full, X_train) S`` for all
of them (``S S^T = (K + s^2 I)^-1``: a 220 x 579 by 579 x 579 product per candidate, per MCMC draw, for the fully
Bayesian porosity model's 16 draws) and then uses one row. ``sample_cached_cholesky`` needs only the candidate's rows:
its mean, its covariance with the baseline and with itself.

**rows** (exact in algebra, different round-off). ``qLogNoisyExpectedImprovement._get_samples_and_objectives`` for an
``Acq``'s acquisition computes, per model, only the candidate rows of the posterior: with ``W_b = K(X_b, X_train) S``
cached once per acquisition (once per pick),

    mean(x)      = m0 + K(x, X_train) a                      (a: GPyTorch's own ``mean_cache``)
    cov(x, X_b)  = K(x, X_b) - (K(x, X_train) S) W_b^T        (S: GPyTorch's own ``covar_cache``)
    cov(x, x)    = K(x, x)   - (K(x, X_train) S) (K(x, X_train) S)^T

each un-standardized as ``Standardize.untransform_posterior`` does, and then BoTorch's own low-rank Cholesky update and
sampling (``sample_cached_cholesky``'s steps, with the same cached ``baseline_L`` and the same base samples). The
models, kernels, caches, sampler, objective and constraints are BoTorch's and GPyTorch's own objects; only the order of
operations differs. GPyTorch centers each kernel block on the mean of its first argument's rows (``Distance._sq_dist``,
``MaternKernel.forward``), so a candidate's kernel row computed on its own differs from the same row of
``K(X_full, X_train)`` in the last bits, and the candidates of one call are folded into the rows of each product
(``(nb q) x n_train`` by ``n_train x r`` per draw, rather than one training-sized matrix broadcast over the
candidates), so a value also moves in the last bits with the other candidates of its call. Measured at day 359
(slow606.md): on 16 designs the log acquisition differs from BoTorch's by at most 2.6e-12 at 8 a call and 2.4e-11 at
64 a call (values -54 to -68: under 4e-13 relative), and the 15 picks of five decisions were the same designs, bit for
bit, as the run's own without the cuts (slow606.md section 4; this said 12 of four until review 2).

Two pieces inside it are exact reuse (bit-identical to the same computation done the long way): the base samples,
which BoTorch expands over the candidates, are reshaped once per acquisition; and **the MAP models' rows are solved
once, not once per MCMC draw**: ``ModelListGP`` broadcasts a MAP model's posterior over the porosity model's 16 draws,
so its blocks of ``baseline_L`` are 16 copies, checked bit for bit at run time (if they ever differ, each draw is
solved on its own).

Safety: the first call of every acquisition also runs BoTorch's own path on its first ``FIRST_N`` candidates (it sets
the sampler up, and the difference is recorded in ``STATS``), and with ``CHECK = k`` every k-th call does the same on
``CHECK_N`` candidates (``STATS["slow_cpu_s"]`` is their cost, to be subtracted when timing). A check that differs by
more than round-off (``TOL`` = 1e-6 times one plus the largest value: a model the rows don't cover) sends that
acquisition BoTorch's way for good (``STATS["mismatch"]``). A NaN, an infinity or a failed Cholesky falls back to
BoTorch's own path for that call, as BoTorch itself falls back.

**chunk** (exact in algebra, different round-off; only with ``rows``): ``Acq`` scores ``CHUNK`` = 64 candidates a
call (a generation of the search) instead of 8 for an ensemble; with ``rows`` a candidate costs little memory. The
values move in the last bits with the chunk, as above (measured: up to 2.7e-11 between 8 and 64 a call), and the
calls' fixed costs are paid an eighth as often. Without ``rows`` BoTorch's path at 64 candidates would need about
1 GB a call, so ``chunk`` is ignored.

**MAP lists** (five years, 2027-01-01; out/twin6/checks/pilot606/y5/). Stage 0 gave ``rows`` only to lists with a fully
Bayesian model. ``MAP_LISTS = True`` (the default since) gives it to lists of MAP models too (``gpbo7``,
``gpbo7_score``), handled as one draw: at 1,500 porosity rows BoTorch's path costs 0.52 CPU s a candidate, about 52
minutes a decision. Measured at 500 rows: 79 times faster a candidate, the log acquisition within 1.6e-12 relative of
BoTorch's and the same ranking of 64 candidates. ``MAP_LISTS = False`` leaves them on BoTorch's path, as stage 0 ran.

Cuts measured and not taken are in slow606.md. Everything is simulated.
"""
from __future__ import annotations

import warnings

CHUNK = 64
CHECK = 0                 # > 0: every CHECK-th fast call is also run BoTorch's way and the difference recorded
FIRST_N, CHECK_N = 2, 8   # candidates BoTorch's own path scores at an acquisition's first call, and at a check
TOL = 1e-6                # a check off by more than TOL x (1 + the largest value): that acquisition goes BoTorch's way
STATS = dict(fast=0, slow=0, fallback=0, checked=0, mismatch=0, max_abs_obj=0.0, max_rel_obj=0.0, max_abs_samples=0.0,
             map_dup=0, map_nodup=0, slow_cpu_s=0.0)
CUTS = ("rows", "chunk")
_ORIG = {}


def _t():
    import torch
    return torch


# ------------------------------------------------------------------------------------------------ rows
def _model_rows(m, X, Xb, cache, key):
    """Candidate rows of one model's posterior, in the model's output units, for candidates ``X`` (nb, q, d) and the
    acquisition's baseline ``Xb`` (n, d): ``mean (D, nb, q)``, ``cov_xb (D, nb, q, n)``, ``cov_xx (D, nb, q, q)``
    with ``D`` the MCMC draws of a fully Bayesian model and 1 for a MAP model. The candidates are folded into the rows
    of each product (``(nb q) x n_train`` by ``n_train x r`` per draw), so that no training-sized matrix is broadcast
    over the candidates."""
    torch = _t()
    from botorch.utils.transforms import is_ensemble
    fb = is_ensemble(m)
    m.eval()
    ps = m.prediction_strategy
    nb, q, d = X.shape[0], X.shape[-2], X.shape[-1]
    Xt = m.transform_inputs(X).reshape(nb * q, d)
    Xtr = m.train_inputs[0]
    ent = cache.get(key)
    if ent is None:
        Xbt = m.transform_inputs(Xb)
        S = ps.covar_cache
        a = ps.mean_cache
        if a.dim() == 4:                                       # as ``exact_predictive_mean`` reads it
            a = a.squeeze(1)
        if fb:
            Xbt = Xbt.unsqueeze(0)
        W = m.covar_module(Xbt, Xtr).to_dense() @ S            # (D, n, r) or (n, r): K(X_b, X_train) S, once
        ent = cache[key] = dict(Xbt=Xbt, S=S, a=a, W=W)
    S, a, W, Xbt = ent["S"], ent["a"], ent["W"], ent["Xbt"]
    X1 = Xt.unsqueeze(0) if fb else Xt                         # (1, nb q, d): the draws broadcast over it
    Kxt = m.covar_module(X1, Xtr).to_dense()                   # (D, nb q, n_train)
    Kxb = m.covar_module(X1, Xbt).to_dense()                   # (D, nb q, n)
    R = Kxt @ S                                                # (D, nb q, r)
    mu = m.mean_module(X1) + (Kxt @ a.unsqueeze(-1)).squeeze(-1)
    cxb = Kxb - R @ W.transpose(-1, -2)
    Xq = m.transform_inputs(X)                                 # each candidate's own q x q block
    if fb:
        Xq = Xq.unsqueeze(-3)                                  # (nb, 1, q, d)
    Kxx = m.covar_module(Xq, Xq).to_dense()                    # (nb, [D,] q, q)
    if not fb:
        Kxx = Kxx.unsqueeze(1)                                 # (nb, 1, q, q)
    Dn = R.shape[0] if fb else 1
    Rb = R.reshape(Dn, nb, q, -1) if fb else R.reshape(1, nb, q, -1)
    cxx = Kxx.transpose(0, 1) - Rb @ Rb.transpose(-1, -2)    # (D, nb, q, q)
    mu = mu.reshape(Dn, nb, q)
    cxb = cxb.reshape(Dn, nb, q, -1)
    ot = getattr(m, "outcome_transform", None)
    if ot is not None:                                         # ``Standardize.untransform_posterior``
        off, sc, _ = ot._get_per_input_means_stdvs(X=X, include_stdvs_sq=False)
        s = sc.reshape(-1)                                     # one output: a scalar (or one a draw)
        o = off.reshape(-1)
        s3, o3, s4 = s.reshape(-1, 1, 1), o.reshape(-1, 1, 1), s.reshape(-1, 1, 1, 1)
        mu = o3 + s3 * mu
        cxb = s4 * cxb * s4
        cxx = s4 * cxx * s4
    return mu, cxb, cxx, fb


def _fake_posterior(b_shape, n_full, m, like):
    """A posterior with the joint posterior's shapes (only shapes are read): for ``_reshape_base_samples`` and the
    sampler's update, which depend on nothing else."""
    torch = _t()
    from botorch.posteriors.fully_bayesian import GaussianMixturePosterior
    from gpytorch.distributions import MultitaskMultivariateNormal
    from linear_operator.operators import DiagLinearOperator
    mean = torch.zeros(*b_shape, n_full, m, dtype=like.dtype)
    cov = DiagLinearOperator(torch.ones(*b_shape, n_full * m, dtype=like.dtype))
    return GaussianMixturePosterior(distribution=MultitaskMultivariateNormal(mean=mean, covariance_matrix=cov,
                                                                             interleaved=False))


def _fast_samples(self, X):
    """BoTorch's ``_get_samples_and_objectives`` for one ``Acq``'s qLogNEI, with only the candidate rows of the
    posterior computed (see ``rows``). ``X``: (nb, q, d)."""
    torch = _t()
    from botorch.utils import low_rank as LR
    from botorch.utils.transforms import is_ensemble
    if X.dim() != 3:
        raise ValueError("fast606: candidates as (batch, q, d) only")
    st = self.__dict__.setdefault("_fast606_state", dict(cache={}, bs={}, map_same=None, calls=0))
    models = self.model.models
    Xb = self.X_baseline
    n, q, nb = Xb.shape[-2], X.shape[-2], X.shape[0]
    L = self._baseline_L                  # (D, m, n, n); a list of MAP models: (m, n, n); a list of one MAP model: (n, n)
    ens = L.dim() == 4
    if not ens:
        # five years (2027-01-01): a list of MAP models (``gpbo7``, ``gpbo7_score``) has no draw dimension; it is
        # handled as one draw, and the samples lose that dimension again at the end, as BoTorch's are shaped. A list
        # of one MAP model (``gpbo7_score``) has no model dimension either: BoTorch squeezes it, so it is put back
        # (the review of 2027-01-01, finding 5: without it every call fell back to BoTorch's path, 8 candidates a chunk)
        if L.dim() == 2 and len(models) == 1:
            L = L.unsqueeze(0)
        L = L.unsqueeze(0)
    mc = L.shape[0]
    if st["map_same"] is None:
        st["map_same"] = []
        for i, mm in enumerate(models):
            same = (not is_ensemble(mm)) and all(torch.equal(L[0, i], L[k, i]) for k in range(1, mc))
            st["map_same"].append(same)
            if not is_ensemble(mm):
                STATS["map_dup" if same else "map_nodup"] += 1
    blc, brc, means = [], [], []
    for i, mm in enumerate(models):
        mu, cxb, cxx, fb = _model_rows(mm, X, Xb, st["cache"], i)   # (D', nb, q[, .]), D' = mc or 1
        if fb or not st["map_same"][i]:
            Li = L[:, i]                                        # (D, n, n)
            B = cxb.expand(mc, nb, q, n).reshape(mc, nb * q, n).transpose(-1, -2)      # (D, n, nb q)
            sol = torch.linalg.solve_triangular(Li, B, upper=False)                      # (D, n, nb q)
            blc_i = sol.transpose(-1, -2).reshape(mc, nb, q, n)
        else:                                                   # a MAP model: one solve, then the draws (exact reuse)
            B = cxb.reshape(nb * q, n).transpose(-1, -2)                                 # (n, nb q)
            sol = torch.linalg.solve_triangular(L[0, i], B, upper=False)
            blc_i = sol.transpose(-1, -2).reshape(1, nb, q, n).expand(mc, nb, q, n)
        blc.append(blc_i)
        brc.append(cxx.expand(mc, nb, q, q))
        means.append(mu.expand(mc, nb, q))
    bl_chol = torch.stack(blc, dim=1)                           # (D, m, nb, q, n)
    br = torch.stack(brc, dim=1)                                # (D, m, nb, q, q)
    br_to_chol = br - bl_chol @ bl_chol.transpose(-2, -1)
    br_chol = LR.psd_safe_cholesky(br_to_chol, max_tries=6)
    new_Lq = torch.cat([bl_chol, br_chol], dim=-1)              # (D, m, nb, q, n + q)
    new_mean = torch.stack(means, dim=1)                        # (D, m, nb, q)
    # the base samples are the same for every candidate (BoTorch expands them over the batch): reshaped once, for a
    # batch of one, and multiplied with every candidate's rows in one product per (draw, output)
    bs = st["bs"].get(q)
    if bs is None:
        fake = _fake_posterior((1, mc) if ens else (1,), n + q, len(models), X)
        self._set_sampler(q_in=q, posterior=fake)
        bs = LR._reshape_base_samples(base_samples=self.sampler.base_samples, sample_shape=self.sampler.sample_shape,
                                      posterior=fake)[0]        # (D, m, n + q, S); a MAP list: (m, n + q, S)
        if not ens:
            bs = bs.unsqueeze(0)
        st["bs"][q] = bs
    mm_ = new_Lq.reshape(mc, len(models), nb * q, n + q) @ bs   # (D, m, nb q, S)
    res = mm_.reshape(mc, len(models), nb, q, -1) + new_mean.unsqueeze(-1)
    res = res.permute(4, 2, 0, 3, 1).contiguous()              # (S, nb, D, q, m), as BoTorch's samples
    if not ens:
        res = res[:, :, 0]                                      # (S, nb, q, m): a MAP list's samples
    if torch.isnan(res).any() or torch.isinf(res).any():
        raise ValueError("fast606: samples contain NaNs or infinities")
    obj = self.objective(res, X=X)
    return res, obj


def _slow(self, X):
    """BoTorch's own path (its CPU seconds counted in ``STATS``, so a checked run can report its cost without them)."""
    import time
    c0 = time.process_time()
    out = _ORIG["gso"](self, X)
    STATS["slow_cpu_s"] += time.process_time() - c0
    return out


def _orig_chunked(self, X, k=8):
    """BoTorch's own path, ``k`` candidates at a time (as ``Acq`` scores an ensemble without ``rows``)."""
    torch = _t()
    outs = [_slow(self, X[i:i + k]) for i in range(0, X.shape[0], k)]
    return torch.cat([o[0] for o in outs], dim=1), torch.cat([o[1] for o in outs], dim=1)


def _get_samples_and_objectives(self, X):
    torch = _t()
    if not getattr(self, "_fast606", False) or not getattr(self, "_cache_root", False) or \
            not hasattr(self, "_baseline_L") or X.dim() != 3:
        return _ORIG["gso"](self, X)
    st = self.__dict__.setdefault("_fast606_state", dict(cache={}, bs={}, map_same=None, calls=0))
    st["calls"] += 1
    first = st["calls"] == 1
    check = first or bool(CHECK and st["calls"] % CHECK == 0)
    k = min(X.shape[0], FIRST_N if first else CHECK_N)
    if first:                                                   # BoTorch's own path first: it sets the sampler up
        s0, o0 = _slow(self, X[:k])
        STATS["slow"] += 1
    try:
        with torch.no_grad(), warnings.catch_warnings():
            warnings.simplefilter("ignore")
            s1, o1 = _fast_samples(self, X)
    except Exception:                                   # noqa: BLE001 (BoTorch's path, as its own fallback does)
        STATS["fallback"] += 1
        return _orig_chunked(self, X)
    STATS["fast"] += 1
    if check:
        if not first:
            s0, o0 = _slow(self, X[:k])
            STATS["slow"] += 1
        STATS["checked"] += 1
        d = (o1[:, :k] - o0).abs()
        STATS["max_abs_obj"] = max(STATS["max_abs_obj"], float(d.max()))
        STATS["max_rel_obj"] = max(STATS["max_rel_obj"], float((d / o0.abs().clamp_min(1e-300)).max()))
        ds = float((s1[:, :k] - s0).abs().max())
        STATS["max_abs_samples"] = max(STATS["max_abs_samples"], ds)
        if float(d.max()) > TOL * (1.0 + float(o0.abs().max())) or ds > TOL * (1.0 + float(s0.abs().max())):
            STATS["mismatch"] += 1                              # not round-off: a model the rows don't cover
            self._fast606 = False                               # this acquisition goes BoTorch's way from now on
            return _orig_chunked(self, X)
    return s1, o1


# five years (2027-01-01): the rows cut serves a list of MAP models too (``gpbo7``, ``gpbo7_score``), whose candidates'
# posterior on BoTorch's path costs (n_baseline + 1) x n_train^2 a model a candidate: 0.52 CPU s a candidate at 1,500
# porosity rows, about 52 minutes a decision (y5/prof/). ``MAP_LISTS = False`` leaves MAP lists on BoTorch's path, as
# stage 0 ran them (fault 5: the cut raised on every call there, since a MAP list's ``baseline_L`` has no draw
# dimension; it is handled now)
MAP_LISTS = True


def engages(acqf):
    """Whether ``rows`` serves this acquisition: any list with a fully Bayesian model, and lists of MAP models when
    ``MAP_LISTS``."""
    if MAP_LISTS:
        m = getattr(acqf, "model", None)
        return m is not None and getattr(m, "models", None) is not None
    return has_ensemble(acqf)


def has_ensemble(acqf):
    """Whether an acquisition's models include a fully Bayesian (ensemble) one, the case ``rows`` was written for
    (``engages`` decides, and with ``MAP_LISTS`` serves MAP lists too). A list of MAP models alone (``gpbo7``,
    ``gpbo7_score``) was left on BoTorch's own path, as without the cuts: in stage 0
    (2026-12-31, stage0/slow/cutcheck_s0.md) ``_fast_samples`` raised on every one of their calls (0 fast, 6,976
    fallbacks in ``vertical_gpbo7_s0_cf``'s first segment alone), and the fallback scored their candidates 8 a call
    rather than the 256 ``bo7.Acq`` gives a MAP list, so the cut cost ``gpbo7`` 16 % more CPU on one CPU (1.49
    against 1.28 CPU-h over a year) for the same picks."""
    from botorch.utils.transforms import is_ensemble
    m = getattr(acqf, "model", None)
    if m is None:
        return False
    models = getattr(m, "models", None)
    return any(is_ensemble(mm) for mm in models) if models is not None else bool(is_ensemble(m))


# ------------------------------------------------------------------------------------------------ install
def install(cuts=None):
    """Install the named cuts (default: all of ``CUTS``). Returns the list installed."""
    cuts = list(CUTS if cuts is None else cuts)
    bad = [c for c in cuts if c not in CUTS]
    if bad:
        raise ValueError(f"fast606: unknown cuts {bad}; known {CUTS}")
    from botorch.acquisition.logei import qLogNoisyExpectedImprovement as QN
    from twin.opt import bo7
    if "gso" not in _ORIG:
        _ORIG["gso"] = QN._get_samples_and_objectives
        _ORIG["acq_init"] = bo7.Acq.__init__
    on = set(cuts)

    def acq_init(self, *a, **kw):
        _ORIG["acq_init"](self, *a, **kw)
        if "rows" in on and hasattr(self, "acqf") and engages(self.acqf):
            self.acqf._fast606 = True
        if "chunk" in on and "rows" in on and self.chunk < CHUNK:
            self.chunk = CHUNK

    bo7.Acq.__init__ = acq_init
    if "rows" in on:
        QN._get_samples_and_objectives = _get_samples_and_objectives
    else:
        QN._get_samples_and_objectives = _ORIG["gso"]
    return cuts


def uninstall():
    if not _ORIG:
        return
    from botorch.acquisition.logei import qLogNoisyExpectedImprovement as QN
    from twin.opt import bo7
    QN._get_samples_and_objectives = _ORIG["gso"]
    bo7.Acq.__init__ = _ORIG["acq_init"]
