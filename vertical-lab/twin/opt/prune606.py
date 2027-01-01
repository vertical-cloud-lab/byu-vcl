"""PR 606, five years (2027-01-01): BoTorch's ``prune_inferior_points`` for ``bo7.Acq``, computed one model and one
MCMC draw at a time (exact in algebra, different round-off; out/twin6/checks/pilot606/y5/).

    from twin.opt import prune606
    prune606.install()                # every ``bo7.Acq`` pruning from now on, in this process only

**Why.** ``bo7.Acq`` prunes twice a pick: the designs in flight with the baseline, then qLogNEI's own
``prune_baseline``. BoTorch's ``prune_inferior_points`` asks the ``ModelListGP`` for the joint posterior over all the
baseline's points, as one ``(draws, outputs, n, n)`` block-diagonal matrix, then makes it dense, factors it and draws
2,048 samples. A list with a fully Bayesian model broadcasts each MAP model over the 16 MCMC draws, so the dense
matrix holds 16 copies of every MAP block, each factored and sampled again. At 1,378 rows (``gpbo7_cal``, early in
year 2 in the automated lab) the dense matrix alone is about 1 GB, and the run ran out of memory inside BoTorch's
fallback for a failed factorization (y5/prof/results/cal_acq_1500_oom.json); at 4,500 rows it would be 10 GB.

**What this does instead.** The same mathematics in the same order per block, without the dense joint matrix and its
copies:

* each model's posterior over the points, as BoTorch computes it (``model.posterior(X)``, GPyTorch's own
  ``exact_predictive_covar`` and the outcome transform's ``untransform_posterior``);
* each block's Cholesky factor with linear_operator's own ``psd_safe_cholesky`` (the same jitter, added per block as it
  is per batch element), once per MAP model and once per draw of a fully Bayesian model. If any block still fails,
  every block is factored by ``eigh``, as linear_operator then falls back for the whole matrix;
* BoTorch's own sampler, chosen by ``get_sampler`` on a posterior of the same shape, with the same seed from the same
  place in torch's random stream, so the base samples are the same numbers, each output's block reading that output's
  column of them as BoTorch's ``_reshape_base_samples_non_interleaved`` arranges them;
* the objective and the constraints on the samples, a slice of samples at a time (the build-scatter constraints'
  fixed draws are those of all 2,048 samples, sliced), the mean and the rounded feasibility over the draws, the
  infeasible set to below the worst value, the best point of each sample and the points that were ever best, as
  ``prune_inferior_points`` does.

So the points kept are BoTorch's, unless two points tie to round-off in some sample. A prune whose every point is
infeasible in every sample (BoTorch then re-samples with a smoothed feasibility) is handed to BoTorch's own function
with torch's random state put back, so it runs as it would have. The first ``CHECK_FIRST`` prunes of a process with
at most ``CHECK_MAX_N`` points are also run BoTorch's way and the kept points compared (``STATS``), and so is every
``CHECK_EVERY``-th prune at up to ``CHECK_LATE_MAX_N`` points; a difference sends every later prune BoTorch's way.

A list of MAP models alone (``gpbo7``, ``gpbo7_score``) has no copies to save and the same memory either way, so it is
left on BoTorch's function (``ENSEMBLE_ONLY``).

Memory: one ``(draws, n, n)`` factor per fully Bayesian model and one ``(n, n)`` per MAP model, and the samples a slice
at a time: at 4,500 points ``gpbo7_cal`` holds about 3 GB, against BoTorch's 10 GB dense matrix and its factor.
Everything is simulated.
"""
from __future__ import annotations

import time

ENSEMBLE_ONLY = True      # serve only lists with a fully Bayesian model: a list of MAP models costs BoTorch no copies
CHECK_FIRST = 2           # prunes a process checks against BoTorch's own function (when small enough)
CHECK_MAX_N = 800         # points at most, for a check
# five years (the review of 2027-01-01, finding 9): the first checks stop once a process's prunes pass 800 points,
# about the end of year 1, so every CHECK_EVERY-th prune of a process is also checked, at up to CHECK_LATE_MAX_N points
# (about day 470-580 in the automated lab; BoTorch's own dense matrix ran out of memory at 1,378 points for
# gpbo7_cal's list, so not larger). Past that the model-level audit of y5/README.md section 4 takes over. A check
# puts torch's random state back, so it changes nothing unless the kept points differ
CHECK_EVERY = 50
CHECK_LATE_MAX_N = 1000
# a check's BoTorch prune holds about 4.3 GB at 1,000 points for gpbo7_cal's list (the second review of 2027-01-01,
# measured: 2.3 GB at 600, 3.8 at 900), so a late check runs only when the address space left under the process's cap
# holds CHECK_MEM_X times that (scaled as n squared); and a check that fails (out of memory, or anything else) is
# counted (``check_failed``) and the lean result kept, with torch's random state put back: a check never ends a run
CHECK_GB_AT_1000 = 4.3
CHECK_MEM_X = 1.3
SLICE_BYTES = 256 << 20   # samples per slice: at most this many bytes of samples at a time
STATS = dict(lean=0, botorch=0, all_infeasible=0, symeig=0, checked=0, differ=0, max_n=0, lean_cpu_s=0.0,
             check_cpu_s=0.0, check_failed=0, check_skipped_mem=0)
_ORIG = {}
_STATE = dict(inside=0, off=False)


def _t():
    import torch
    return torch


def _headroom(n):
    """True if the address space left under this process's cap (RLIMIT_AS, ``ulimit -v``) holds a check at ``n``
    points with room to spare (see ``CHECK_GB_AT_1000``); True with no cap; False if it can't tell."""
    import resource
    try:
        soft = resource.getrlimit(resource.RLIMIT_AS)[0]
        if soft == resource.RLIM_INFINITY or soft < 0:
            return True
        vm = 0
        with open("/proc/self/status") as fh:
            for line in fh:
                if line.startswith("VmSize:"):
                    vm = int(line.split()[1]) * 1024
        need = CHECK_MEM_X * CHECK_GB_AT_1000 * 1e9 * (n / 1000.0) ** 2
        return soft - vm > need
    except Exception:                                   # noqa: BLE001
        return False


def _applicable(model, X, kw):
    from botorch.models.model_list_gp_regression import ModelListGP
    if _STATE["off"] or not isinstance(model, ModelListGP) or X.dim() != 2:
        return False
    if kw.get("posterior_transform") is not None or kw.get("sampler") is not None:
        return False
    if float(kw.get("max_frac", 1.0)) != 1.0:
        return False
    if not all(getattr(m, "num_outputs", 1) == 1 for m in model.models):
        return False
    if ENSEMBLE_ONLY:
        from botorch.utils.transforms import is_ensemble
        return any(is_ensemble(m) for m in model.models)
    return True


def _mvns(model, X):
    """Each model's posterior over X, as ``ModelListGP.posterior`` asks for it: (mean, dense covariance, draws or
    None)."""
    torch = _t()
    from botorch.utils.transforms import is_ensemble
    from gpytorch.distributions import MultitaskMultivariateNormal, MultivariateNormal
    out = []
    for m in model.models:
        p = m.posterior(X)
        d = p.distribution
        if isinstance(d, MultitaskMultivariateNormal) or not isinstance(d, MultivariateNormal):
            raise TypeError("prune606: a model with more than one output")
        ens = bool(is_ensemble(m))
        mean = d.mean                                   # (n,) or (D, n)
        cov = d.lazy_covariance_matrix.to_dense()       # (n, n) or (D, n, n)
        if cov._base is not None or not cov.is_contiguous():
            cov = cov.contiguous().clone()              # factored in place below: never a view of anything kept
        if ens != (mean.dim() == 2):
            raise TypeError("prune606: an unexpected posterior shape")
        out.append((mean, cov, ens))
        del p, d
    return out


def _factors(model, X, mv):
    """Cholesky factors of every block, as ``CatLinearOperator``'s ``psd_safe_cholesky`` factors the batch (each
    matrix of a batch on its own, the jitter added per matrix), written over the covariances one matrix at a time; on
    a failure anywhere, every block by ``eigh`` from freshly computed covariances (linear_operator's fallback for the
    whole matrix)."""
    torch = _t()
    from linear_operator.utils.cholesky import psd_safe_cholesky
    from linear_operator.utils.errors import NotPSDError
    try:
        for _, cov, _ in mv:
            if cov.dim() == 3:
                for d in range(cov.shape[0]):
                    cov[d] = psd_safe_cholesky(cov[d])
            else:
                cov.copy_(psd_safe_cholesky(cov))
        return [cov for _, cov, _ in mv]
    except (NotPSDError, RuntimeError):
        from linear_operator import settings
        del mv
        roots = []
        for _, c, _ in _mvns(model, X):
            evals, evecs = torch.linalg.eigh(c.to(dtype=settings._linalg_dtype_symeig.value()))
            roots.append((evecs * evals.clamp_min(0.0).sqrt().unsqueeze(-2)).to(c.dtype))
            del c
        STATS["symeig"] += 1
        return roots


def _fake(ens_any, D, n, m, like):
    torch = _t()
    from botorch.posteriors.fully_bayesian import GaussianMixturePosterior
    from botorch.posteriors.gpytorch import GPyTorchPosterior
    from gpytorch.distributions import MultitaskMultivariateNormal
    from linear_operator.operators import DiagLinearOperator
    b = (D,) if ens_any else ()
    mean = torch.zeros(*b, n, m, dtype=like.dtype)
    cov = DiagLinearOperator(torch.ones(*b, n * m, dtype=like.dtype))
    mvn = MultitaskMultivariateNormal(mean=mean, covariance_matrix=cov, interleaved=False)
    return GaussianMixturePosterior(distribution=mvn) if ens_any else GPyTorchPosterior(distribution=mvn)


def _cons_slice(cons, s0, s1, mc, n):
    """The constraints for samples ``s0:s1`` of ``mc``: a build-scatter constraint uses its fixed draws for all
    ``mc`` samples (it draws them by sample count and points), sliced; any other constraint is elementwise."""
    from twin.opt import noisefix606 as NF
    out = []
    for c in cons or []:
        if isinstance(c, NF.BuildScatter):
            def f(Z, c=c):
                torch = _t()
                z = Z[..., c.k]
                e = c._eps(mc, n)[s0:s1].to(z).reshape((s1 - s0,) + (1,) * (z.dim() - 2) + (n,))
                sd = c.sd.to(z)
                sd = sd.reshape(-1, 1) if sd.numel() > 1 else sd.reshape(())
                return z + sd * e - c.bar
            out.append(f)
        else:
            out.append(c)
    return out


def prune_lean(model, X, objective=None, constraints=None, num_samples=2048, marginalize_dim=None):
    """``prune_inferior_points(model, X, objective, constraints=..., num_samples, marginalize_dim=...)`` for a
    ``ModelListGP`` of single-output exact GPs (``max_frac`` 1, no posterior transform, no sampler)."""
    torch = _t()
    from botorch.acquisition.utils import compute_feasibility_indicator
    from botorch.posteriors.fully_bayesian import MCMC_DIM
    from botorch.sampling.get_sampler import get_sampler
    from botorch.utils.transforms import is_ensemble
    rng0 = torch.get_rng_state()
    n = X.shape[-2]
    if n == 0:
        raise ValueError("X must have at least one point.")
    if marginalize_dim is None and is_ensemble(model):
        marginalize_dim = MCMC_DIM
    with torch.no_grad():
        mv = _mvns(model, X)
        m = len(mv)
        ens_any = any(e for _, _, e in mv)
        D = next((mu.shape[0] for mu, _, e in mv if e), 1)
        if any(e and mu.shape[0] != D for mu, _, e in mv):
            raise TypeError("prune606: fully Bayesian models with different numbers of draws")
        # the factors: MAP models once, a fully Bayesian model once per draw (its (D, n, n) covariance, factored whole
        # as the batch is, each draw independently)
        means = [mu for mu, _, _ in mv]
        roots = _factors(model, X, mv)
        del mv
        fake = _fake(ens_any, D, n, m, X)
        sampler = get_sampler(posterior=fake, sample_shape=torch.Size([int(num_samples)]))
        sampler._construct_base_samples(posterior=fake)
        base = sampler.base_samples                         # (S, [1,] n, m): collapsed over the draws
        S = base.shape[0]
        b3 = base.reshape(S, n, m)        # block j reads output j's column (``_reshape_base_samples_non_interleaved``)
        per = max(1, int(SLICE_BYTES // max(1, (D if ens_any else 1) * n * m * 8)))
        obj_parts, inf_parts = [], []
        for s0 in range(0, S, per):
            s1 = min(S, s0 + per)
            shape = (s1 - s0, D, n, m) if ens_any else (s1 - s0, n, m)
            smp = torch.empty(shape, dtype=X.dtype)
            for j in range(m):
                Zj = b3[s0:s1, :, j].transpose(0, 1)                    # (n, s): block j's base samples
                R, mu = roots[j], means[j]
                if R.dim() == 3:                                      # a fully Bayesian model: one factor a draw
                    v = torch.matmul(R, Zj.unsqueeze(0)) + mu.unsqueeze(-1)      # (D, n, s)
                    smp[..., j] = v.permute(2, 0, 1)
                else:
                    v = torch.matmul(R, Zj) + mu.unsqueeze(-1)                     # (n, s)
                    if ens_any:
                        smp[..., j] = v.transpose(0, 1).unsqueeze(1)
                    else:
                        smp[..., j] = v.transpose(0, 1)
            obj = objective(smp, X=X) if objective is not None else smp.squeeze(-1)
            md = marginalize_dim
            if obj.ndim > 2:
                if obj.ndim == 3 and md is not None:
                    from botorch.utils.transforms import normalize_indices
                    md2 = 1 + normalize_indices([md], d=obj.ndim)[0] if md < 0 else md
                    obj = obj.mean(dim=md2)
                else:
                    raise TypeError("prune606: models with more than one batch dimension")
            ind = compute_feasibility_indicator(constraints=_cons_slice(constraints, s0, s1, S, n), samples=smp,
                                                marginalize_dim=md)
            obj_parts.append(obj)
            inf_parts.append(~ind)
            del smp
        obj_vals = torch.cat(obj_parts)
        infeas = torch.cat(inf_parts)
    if bool(infeas.all()):
        # BoTorch then draws again with a smoothed feasibility: its own function, from the same random state
        STATS["all_infeasible"] += 1
        torch.set_rng_state(rng0)
        return None
    if bool(infeas.any()):
        obj_vals = obj_vals.clone()
        obj_vals[infeas] = obj_vals.min() - 1
    is_best = torch.argmax(obj_vals, dim=-1)
    idcs, counts = torch.unique(is_best, return_counts=True)
    return X[idcs]


def _wrapped(orig):
    def prune_inferior_points(model, X, objective=None, posterior_transform=None, constraints=None,
                              num_samples=2048, max_frac=1.0, sampler=None, marginalize_dim=None):
        kw = dict(objective=objective, posterior_transform=posterior_transform, constraints=constraints,
                  num_samples=num_samples, max_frac=max_frac, sampler=sampler, marginalize_dim=marginalize_dim)
        if not _STATE["inside"] or not _applicable(model, X, kw):
            return orig(model=model, X=X, **kw)
        torch = _t()
        STATS["max_n"] = max(STATS["max_n"], int(X.shape[-2]))
        late = bool(CHECK_EVERY and (STATS["lean"] + 1) % CHECK_EVERY == 0 and X.shape[-2] <= CHECK_LATE_MAX_N)
        if late and not _headroom(int(X.shape[-2])):
            STATS["check_skipped_mem"] += 1
            late = False
        check = (STATS["checked"] < CHECK_FIRST and X.shape[-2] <= CHECK_MAX_N) or late
        rng0 = torch.get_rng_state()
        c0 = time.process_time()
        try:
            out = prune_lean(model, X, objective=objective, constraints=constraints, num_samples=num_samples,
                             marginalize_dim=marginalize_dim)
        except TypeError:
            torch.set_rng_state(rng0)
            STATS["botorch"] += 1
            return orig(model=model, X=X, **kw)
        if out is None:                                 # every point infeasible in every sample
            STATS["botorch"] += 1
            return orig(model=model, X=X, **kw)
        STATS["lean"] += 1
        STATS["lean_cpu_s"] += time.process_time() - c0
        if check:
            rng1 = torch.get_rng_state()
            torch.set_rng_state(rng0)
            c0 = time.process_time()
            try:
                ref = orig(model=model, X=X, **kw)
            except Exception:                           # noqa: BLE001 (out of memory or other: the lean result stands)
                STATS["check_failed"] += 1
                STATS["check_cpu_s"] += time.process_time() - c0
                torch.set_rng_state(rng1)
                return out
            STATS["check_cpu_s"] += time.process_time() - c0
            torch.set_rng_state(rng1)
            STATS["checked"] += 1
            if ref.shape != out.shape or not torch.equal(ref, out):
                STATS["differ"] += 1
                _STATE["off"] = True                    # every later prune BoTorch's way
                return ref
        return out
    prune_inferior_points.__wrapped__ = orig
    return prune_inferior_points


def install():
    """Serve every pruning inside ``bo7.Acq`` (the designs in flight, and qLogNEI's ``prune_baseline`` there)."""
    import botorch.acquisition.logei as LE
    import botorch.acquisition.utils as BU
    from twin.opt import bo7
    if "prune" in _ORIG:
        return
    _ORIG["prune"] = BU.prune_inferior_points
    _ORIG["le_prune"] = LE.prune_inferior_points
    _ORIG["acq_init"] = bo7.Acq.__init__
    w = _wrapped(_ORIG["prune"])
    BU.prune_inferior_points = w
    LE.prune_inferior_points = w
    orig_init = bo7.Acq.__init__

    def acq_init(self, *a, **kw):
        _STATE["inside"] += 1
        try:
            orig_init(self, *a, **kw)
        finally:
            _STATE["inside"] -= 1

    bo7.Acq.__init__ = acq_init


def uninstall():
    if "prune" not in _ORIG:
        return
    import botorch.acquisition.logei as LE
    import botorch.acquisition.utils as BU
    from twin.opt import bo7
    BU.prune_inferior_points = _ORIG.pop("prune")
    LE.prune_inferior_points = _ORIG.pop("le_prune")
    bo7.Acq.__init__ = _ORIG.pop("acq_init")
    _STATE.update(inside=0, off=False)
