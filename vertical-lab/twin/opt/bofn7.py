"""BOFN on BoTorch's own models (issue 605): ``bofn7`` is ``gpbo7`` with a function network and powder reuse.

``bofn3`` and ``pkgfn3`` (and their ``_ga`` versions) keep the faults issues 593 and 594 found: GPs that stop learning
at a row cap, an atomizer node fed settings that were never run, EI from 12 to 24 fresh draws, no model of designs in
flight, a prescreened candidate list no other planner gets, and a proxy prior that holds the hidden truth's
coefficients. ``bofn7`` is built the way round 7 rebuilt GP-BO (``bo7.py``, issue 591). It differs from ``gpbo7`` only
in the network and in powder reuse; everything else is ``gpbo7``'s own object or code.

**The network** (Astudillo and Frazier 2021, "Bayesian optimization of function networks", NeurIPS; the BoTorch build
in digital-alloy-lab PR 656, ``benchmarks/bofn-prelim/library-reference/network.py``). One BoTorch ``SingleTaskGP``
per measured quantity, at BoTorch's defaults (its RBF kernel and dimension-scaled priors, ``Standardize``, a
``Normalize`` input transform, ``fit_gpytorch_mll``), wired as the lab's chain::

    composition -> CALPHAD features -> powder (atomizing) -> part (printing or deposition) -> properties

* CALPHAD: the open calculation the engine runs (``sim_open``: pycalphad on MatCalc mc_al and COST 507 for aluminum,
  MatCalc mc_ni for copper; ``twin/thermo.py``). Aluminum: Kou's crack index and the liquidus. Copper: the freezing
  range, beta at 900 degC, kappa at 700 degC and the liquidus (the old network's features). Input: the composition.
  ``bofn7`` asks the engine for the calculation of every composition it starts, once its lot exists ($1 each, like
  any simulation), and the node learns from those; a new design's features are the node's prediction. It does not learn from the HPC stream's random compositions: an exact GP on its 8,192 rows
  would need a cap or an approximation.
* Powder: the lot's measured oxygen (log ppm) and satellite fraction (SEM), from the composition, the CALPHAD features
  and the lot's own atomizer settings. Each lot is read as it was first seen, since powder returned from a print
  changes the lot's numbers later.
* Part: log porosity and log crack density (``gpbo7``'s two quantities, the same readings and transforms), from the
  composition, the CALPHAD features, the lot's powder and the part's own print or deposit settings.
* Properties: yield strength and log elongation (copper adds the log long-term corrosion rate, ``bo7.cu_rate``), from
  the composition, the CALPHAD features, the part's porosity and cracks, and its print or deposit settings.

The atomizer settings reach the part only through the powder they make, and the composition reaches every node. Each
row carries the settings its result was made at (``bo7``'s routing: the lot's atomizer settings, the bars cube's print
settings, each block's deposit settings). A node learns from its parents' measured values, and the network is sampled
node by node, each node's inputs being its parents' sampled values (``NetModel``).

**The acquisition is BoTorch's** ``qLogNoisyExpectedImprovement`` on the network's posterior, with ``gpbo7``'s own
objective and constraints (taken from a ``bo7.Acq``, so the two can't drift apart: the planner's utility as a
``GenericMCObjective``, the density bar and the crack-free rule as ``constraints=``). The designs tested are the noisy
baseline, designs in flight are ``X_pending`` (``incremental=True``), with 128 fixed Sobol base samples, ``gpbo7``'s
"made" classifier (``bo7.MadeModel``) and its cost line (``acqopt.CostModel``): log qLogNEI + log P(made) - log cost.
Once a decision the baseline is pruned alone with BoTorch's ``prune_inferior_points`` (as BoTorch's
``prune_baseline`` does for gpbo7) and the designs in flight jointly with the kept baseline.

**Powder reuse.** Each pick compares the best new design (``acqopt.optimize``: ``gpbo7``'s GA and polish over the whole
space, every limit exact) with new print settings on an aluminum lot already in stock (at least 30 g left and its
first print back). A reprint is valued by the same qLogNEI, with P(made) = 1 (the powder exists) and the cost of what
follows a powder (``REUSE_USD``, the $900 ``cost_new`` adds after a new design's powder). Its settings are searched
with BoTorch's ``optimize_acqf_mixed``, one fixed-feature set per lot (the lot's composition and atomizer settings),
over the ``REUSE_TOP`` lots that score best on a Sobol screen. A reprint is printed like any build (the bars at the
chosen settings, eight cubes around them) and tested if sound. Copper has no reuse here: a copper lot goes to its
small deposit and then into the large one.

**Everything else is ``gpbo7``'s** (``bo7._BO7`` and ``gpbo_ga._Opt``): the old planner's start until three tests, the
daily plan, three picks a decision (each joining ``X_pending`` before the next), net3's distances, pending work from
the engine by design id, refits at 10 % growth with ``condition_on_observations`` in between, no row cap, the same GA
budget and the 0.001 wt% grid. Round 8's switches for the rerun reach it the same way: ``gpbo_ga._Opt.CU_LIQUIDUS_CAP``
(the search's domain is ``gpbo7``'s), ``bo7._BO7.WARM_GENS`` (the same warm start of a decision's later picks) and
``bo7._BO7.REFIT_GROWTH_BY`` (by node name, e.g. ``log_por``). ``CU_CENSORED`` has no counterpart in the network, so
``bofn7`` refuses to run copper with it on rather than differ from ``gpbo7`` silently (round 8 recommends it off).

**Hand-written, one line each:**

* ``NetModel`` and ``NetPosterior``: BoTorch has no function-network model; PR 656's is hand-written too.
* ``_GPPart``: the exact GP formulas with BoTorch's fitted numbers, checked against ``SingleTaskGP.posterior`` in the
  tests, so the network can batch over samples and cache the baseline.
* The baseline cache (``NetModel._sample_q1``): BoTorch's ``cache_root`` serves only GPyTorch posteriors, and without
  it each candidate costs the network's posterior at the whole baseline once per sample.
* ``_NetLogNEI.compute_best_f``: with ``cache_root=False`` BoTorch recomputes the incumbent at every call, drawing 32
  fresh random points whenever no baseline point is feasible in a sample. The baseline's samples are the same at every
  call here, so computing the incumbent once gives the same number and keeps the acquisition deterministic.
* The per-dollar comparison of a new design with a reprint: BoTorch's cost-aware utilities are for multi-fidelity KG,
  not a choice between kinds of experiment.
* The data routing: it reads the twin's own records.

Everything is simulated.
"""
from __future__ import annotations

import math
import time
import warnings

import numpy as np
import torch
from botorch.acquisition import AcquisitionFunction
from botorch.acquisition.logei import qLogNoisyExpectedImprovement
from botorch.models.model import Model
from botorch.posteriors import Posterior
from botorch.sampling import IIDNormalSampler, SobolQMCNormalSampler
from linear_operator.utils.cholesky import psd_safe_cholesky

from twin.opt import acqopt as AO
from twin.opt import bo7 as B7
from twin.opt import gpbo_ga as GG
from twin.opt import policies2 as P2
from twin.opt import policies3 as P3

POLICIES = ("bofn7",)
WHY = "qLogNEI through the function network (density bar and cracks as constraints) x P(made) per $"
WHY_REUSE = "qLogNEI through the function network per $: new print settings on powder in stock"

ATOM = ("superheat_K", "pour_mbar", "amplitude")
AL_CALPHAD = (("c_kou", "kou_K"), ("c_tl", "liquidus_C"))
CU_CALPHAD = (("c_fr", "freezing_range_K"), ("c_b9", "beta_900"), ("c_k7", "kappa_700"), ("c_tl", "liquidus_C"))
POWDER = ("p_ox", "p_sat")
PRINT_FILL_G = 30.0             # a print takes about 30 g (``Campaign.PRINT_FILL_G``, DAL #138)
REUSE_USD = 900.0               # what follows a powder: ``Base2.cost_new``'s add-on for aluminum (print + test)
SOBOL_MAX = 21000               # SobolEngine.MAXDIM is 21,201: past it, i.i.d. normal base samples


def comp_key(space, comp: dict) -> tuple:
    """A composition on the lab's 0.001 wt% grid, in the Space's element order."""
    return tuple(round(float(comp.get(e, 0.0)), 3) for e in space.elements)


# ================================================================================================== the network
class Node:
    """One measured quantity: its name, the design columns it reads (unit coordinates, ``Domain.to_unit``), and its
    parents (other nodes, in order)."""

    def __init__(self, name, cols, parents=()):
        self.name, self.cols, self.parents = name, [int(c) for c in cols], tuple(parents)


def spec(dom, al: bool):
    """The network's nodes in topological order, and its outputs (``bo7.AL_OUT`` or ``CU_OUT``)."""
    E = dom.E
    W = list(range(E))
    names = [v.name for v in dom.proc]
    A = [E + names.index(a) for a in ATOM]
    R = [E + j for j, nm in enumerate(names) if nm not in ATOM]          # print (LPBF) or deposit (DED) settings
    C = [c for c, _ in (AL_CALPHAD if al else CU_CALPHAD)]
    nodes = [Node(c, W) for c in C]
    nodes += [Node(p, W + A, C) for p in POWDER]
    nodes += [Node("log_por", W + R, C + list(POWDER)), Node("log_crack", W + R, C + list(POWDER))]
    props = ("ys", "log_el") if al else ("ys", "log_el", "log_rate")
    nodes += [Node(k, W + R, C + ["log_por", "log_crack"]) for k in props]
    return nodes, (B7.AL_OUT if al else B7.CU_OUT)


# PR 606, before stage 2 (2026-12-31): the kernel's squared distances are computed centered, as gpytorch's own
# ``sq_dist`` computes them for the GP being fitted. Exact in algebra; it keeps the digits that |a|^2 + |b|^2 - 2 a.b
# loses when the inputs sit far from the origin against their spread, as a parent column stretched by a narrow range
# does (stage 0's fault 3: centered, the failing baseline covariance's smallest eigenvalue is +0.031, not negative).
# It moves every run by round-off, so ``CENTERED = False`` restores stage 0's formula for replays of its rows.
CENTERED = True


def _rbf(A, B):
    """gpytorch's ``RBFKernel`` on inputs already divided by the lengthscale: exp(-|a - b|^2 / 2).

    With ``CENTERED`` (the default since stage 2) both inputs are first shifted by one mean row, the unbatched input's
    (so neither input gains a batch dimension), or ``A``'s if both are alike, as ``sq_dist`` takes ``x1``'s; and a set's
    kernel with itself gets exact zeros on its diagonal's distances, as ``sq_dist`` sets them when no gradient is
    needed."""
    same = A is B
    if CENTERED:
        c = (B if B.dim() < A.dim() else A).mean(-2, keepdim=True)
        A = A - c
        B = A if same else B - c
    d2 = (A * A).sum(-1).unsqueeze(-1) + (B * B).sum(-1).unsqueeze(-2) - 2.0 * A @ B.transpose(-1, -2)
    if CENTERED and same and not d2.requires_grad:
        d2.diagonal(dim1=-2, dim2=-1).fill_(0.0)
    return (-0.5 * d2.clamp_min(0.0)).exp()


class _GPPart:
    """A fitted ``SingleTaskGP``'s posterior (RBF kernel, constant mean, Gaussian noise, ``Normalize``, ``Standardize``)
    as explicit tensors, in standardized units: the exact GP formulas with the model's own fitted numbers."""

    def __init__(self, gp):
        from gpytorch.kernels import RBFKernel
        k = gp.covar_module
        if not isinstance(k, RBFKernel):
            raise TypeError(f"bofn7 expects BoTorch's default RBF kernel, not {type(k).__name__}")
        self.ls = k.lengthscale.detach().reshape(-1)
        self.Xs = gp.train_inputs[0].detach() / self.ls                    # transformed inputs over the lengthscale
        y = gp.train_targets.detach()
        self.c = gp.mean_module.constant.detach().reshape(-1)[0]
        noise = gp.likelihood.noise.detach().reshape(-1)
        if noise.numel() == len(y) and len(y) > 1:
            # stage 0 (``noisefix606``, V3): a fixed-noise likelihood's noise is each row's known variance plus the
            # learned extra, one value a row (gpytorch's ``FixedNoiseGaussianLikelihood.noise``)
            K = _rbf(self.Xs, self.Xs) + torch.diag(noise.to(y.dtype))
        else:
            K = _rbf(self.Xs, self.Xs) + noise[0] * torch.eye(len(y), dtype=y.dtype)
        L = psd_safe_cholesky(K)
        self.alpha = torch.cholesky_solve((y - self.c).unsqueeze(-1), L).squeeze(-1)
        self.Kinv = torch.cholesky_inverse(L)
        it, ot = gp.input_transform, gp.outcome_transform
        self.lo, self.rng = it.offset.detach().reshape(-1), it.coefficient.detach().reshape(-1)
        self.ym, self.ysd = ot.means.detach().reshape(-1)[0], ot.stdvs.detach().reshape(-1)[0]
        self.n = len(y)

    def scaled(self, Z):
        """Raw inputs to the kernel's coordinates: ``Normalize``'s (x - offset) / coefficient, over the lengthscale."""
        return (Z - self.lo) / self.rng / self.ls

    def mean_cov(self, Zs):
        """Standardized posterior mean (..., Q) and covariance (..., Q, Q) at scaled inputs Zs (..., Q, d)."""
        kZX = _rbf(Zs, self.Xs)
        mu = self.c + kZX @ self.alpha
        cov = _rbf(Zs, Zs) - (kZX @ self.Kinv) @ kZX.transpose(-1, -2)
        return mu, cov

    def raw(self, f):
        return self.ym + self.ysd * f


def _chol(C):
    return psd_safe_cholesky(C, max_tries=6)


class NetModel(Model):
    """The function network as a BoTorch ``Model``: ``posterior(X)`` samples it node by node (``NetPosterior``).
    Built once a decision from the nodes' fitted ``SingleTaskGP``s."""

    def __init__(self, nodes, gps, out):
        super().__init__()
        self.nodes, self.out = list(nodes), tuple(out)
        self.parts = {nd.name: _GPPart(gps[nd.name]) for nd in self.nodes}
        self.cols = {nd.name: torch.as_tensor(nd.cols, dtype=torch.long) for nd in self.nodes}
        self.K = len(self.nodes)
        self._num_outputs = len(self.out)
        self._XB, self._cache = None, None
        self.n_cached = self.n_plain = 0

    @property
    def num_outputs(self):
        return self._num_outputs

    @property
    def batch_shape(self):
        return torch.Size([])

    def posterior(self, X, output_indices=None, observation_noise=False, posterior_transform=None, **kw):
        return NetPosterior(self, X)

    def set_baseline(self, XB):
        """The acquisition's baseline (its designs tested and in flight): its rows' samples are cached at the first
        call that carries them and reused for every candidate after (``_sample_q1``)."""
        self._XB = None if XB is None else XB.detach()
        self._cache = None

    def release(self):
        """Drop what a decision built (the baseline's cached samples, one (MC, n, n) inverse factor a node, and the
        nodes' explicit posteriors). PR 606: the decision's acquisition objects outlived it, so these piled up
        between decisions (0.5 GB of (128, n, n) tensors by day 235 of the automated lab's seed 0, the run dying at
        3.5 GB after day 329)."""
        self._XB, self._cache = None, None
        self.parts = {}

    def _inputs(self, nd, X, vals):
        xin = X.index_select(-1, self.cols[nd.name])
        if not nd.parents:
            return xin
        par = torch.stack([vals[p] for p in nd.parents], -1)
        return torch.cat([xin.expand(par.shape[:-1] + xin.shape[-1:]), par], -1)

    def sample(self, X, eps):
        """Joint samples of the outputs, (S, *b, Q, n_out), at designs X (*b, Q, d) from base samples eps
        (S, *b, Q, K)."""
        XB = self._XB
        nB = 0 if XB is None else XB.shape[-2]
        if nB and X.dim() >= 3 and X.shape[-2] == nB + 1:
            first = X[(0,) * (X.dim() - 2)][:nB]
            if first.shape == XB.shape and bool(torch.equal(first, XB)):
                self.n_cached += 1
                return self._sample_q1(X, eps, nB)
        self.n_plain += 1
        return self._sample_plain(X, eps)

    def _sample_plain(self, X, eps, chunk=32):
        """Each node's posterior at its inputs (its parents' samples), jointly over the Q points of a sample."""
        S = eps.shape[0]
        if S > chunk and X.shape[-2] > 64:                      # bound memory on large point sets (pruning)
            return torch.cat([self._sample_plain(X, eps[i:i + chunk], chunk) for i in range(0, S, chunk)], 0)
        vals = {}
        for k, nd in enumerate(self.nodes):
            part = self.parts[nd.name]
            mu, cov = part.mean_cov(part.scaled(self._inputs(nd, X, vals)))
            L = _chol(cov)
            vals[nd.name] = part.raw(mu + (L @ eps[..., k].unsqueeze(-1)).squeeze(-1))
        return torch.stack([vals[o].expand(eps.shape[:-1]) for o in self.out], -1)

    def _sample_q1(self, X, eps, nB):
        """``_sample_plain`` for one candidate per batch after the cached baseline: the candidate's value at each node
        is drawn from the node's posterior conditional on the baseline's sampled values (the joint sample the full
        Cholesky factor gives, block by block, as BoTorch's ``cache_root`` does for one GP). Equal to the plain path
        to rounding (``test_bofn7_cached_equals_plain``)."""
        S = eps.shape[0]
        bshape = X.shape[:-2]
        nb = len(bshape)
        eB = eps[(slice(None),) + (0,) * nb][:, :nB, :]                 # (S, nB, K): the same for every candidate
        c = self._cache
        if c is None or c["eB"].shape != eB.shape or not torch.equal(c["eB"], eB):
            c = self._cache = self._build_cache(eB)
        Xc = X[..., nB, :].reshape(-1, X.shape[-1])                     # (B, d), B = prod(bshape)
        Bn = Xc.shape[0]
        ec = eps[..., nB, :].reshape(S, Bn, self.K)                     # (S, B, K)
        vals = {}
        for k, nd in enumerate(self.nodes):
            part, cb = self.parts[nd.name], c["nodes"][nd.name]
            Zs = part.scaled(self._inputs(nd, Xc, vals))               # (B, d) roots, (S, B, d) others
            kZX = _rbf(Zs, part.Xs)                                     # (.., B, n)
            mu = part.c + kZX @ part.alpha                              # (.., B)
            v0 = 1.0 - ((kZX @ part.Kinv) * kZX).sum(-1)
            cross = _rbf(Zs, cb["ZBs"]) - kZX @ cb["W"]                 # (.., B, nB)
            At = cross @ cb["Linv"].transpose(-1, -2)                   # (.., B, nB)
            if At.dim() == 2:                                           # a root node: shared over the samples
                m = mu.unsqueeze(0) + cb["eB"] @ At.transpose(0, 1)     # (S, B)
                var = (v0 - (At * At).sum(-1)).clamp_min(1e-12).unsqueeze(0)
            else:
                m = mu + (At @ cb["eB"].unsqueeze(-1)).squeeze(-1)
                var = (v0 - (At * At).sum(-1)).clamp_min(1e-12)
            vals[nd.name] = part.raw(m + var.sqrt() * ec[..., k])     # (S, B)
        fc = torch.stack([vals[o] for o in self.out], -1).reshape(S, *bshape, 1, len(self.out))
        fB = c["fB"].reshape(S, *([1] * nb), nB, len(self.out)).expand(S, *bshape, nB, len(self.out))
        return torch.cat([fB, fc], -2)

    def _build_cache(self, eB):
        """The baseline's per-node factors: its sampled inputs and values, the inverse Cholesky factor of its posterior
        covariance, and Kinv k(X_train, baseline)."""
        XB = self._XB
        S, nB = eB.shape[0], XB.shape[-2]
        out, vals = {}, {}
        for k, nd in enumerate(self.nodes):
            part = self.parts[nd.name]
            ZBs = part.scaled(self._inputs(nd, XB, vals))             # (nB, d) roots, (S, nB, d) others
            mu, cov = part.mean_cov(ZBs)
            LB = _chol(cov)
            Linv = torch.linalg.solve_triangular(LB, torch.eye(nB, dtype=LB.dtype).expand_as(LB), upper=False)
            e = eB[..., k]                                              # (S, nB)
            f = mu + (LB @ e.unsqueeze(-1)).squeeze(-1) if mu.dim() == 2 else mu.unsqueeze(0) + e @ LB.transpose(0, 1)
            vals[nd.name] = part.raw(f)
            W = part.Kinv @ _rbf(part.Xs, ZBs)                          # (n, nB) or (S, n, nB)
            out[nd.name] = dict(ZBs=ZBs, Linv=Linv, W=W, eB=e)
        fB = torch.stack([vals[o].expand(S, nB) for o in self.out], -1)
        return dict(eB=eB.clone(), nodes=out, fB=fB)

    def predict(self, X, n=512, seed=0):
        """Monte Carlo mean and variance of each output at designs X (N, d), each point on its own, from ``n`` Sobol
        draws through the network."""
        X = torch.as_tensor(np.asarray(X, float), dtype=torch.double)
        X = X.reshape(-1, 1, X.shape[-1])
        smp = SobolQMCNormalSampler(sample_shape=torch.Size([n]), seed=seed)
        with torch.no_grad():
            Y = smp(self.posterior(X))[..., 0, :]                        # (n, N, n_out)
        return Y.mean(0).numpy(), Y.var(0).numpy()


class NetPosterior(Posterior):
    """Samples of the network's outputs at X (``NetModel.sample``) as a BoTorch ``Posterior`` that BoTorch's samplers
    draw from: one standard normal per node and point (``base_sample_shape``), the batch collapsed (``batch_range``),
    so the same base samples serve every candidate. ``mean`` and ``variance`` are Monte Carlo estimates from 512
    fixed Sobol draws (BoTorch asks for them only for its infeasible-cost bound)."""

    def __init__(self, net, X):
        self.net, self.X = net, X
        self._mv = None

    @property
    def device(self):
        return self.X.device

    @property
    def dtype(self):
        return self.X.dtype

    @property
    def base_sample_shape(self):
        return self.X.shape[:-1] + torch.Size([self.net.K])

    @property
    def batch_range(self):
        return (0, -2)

    def _extended_shape(self, sample_shape=torch.Size()):  # noqa: B008
        return torch.Size(sample_shape) + self.X.shape[:-1] + torch.Size([len(self.net.out)])

    def rsample(self, sample_shape=None):
        sample_shape = torch.Size() if sample_shape is None else torch.Size(sample_shape)
        eps = torch.randn(sample_shape + self.base_sample_shape, dtype=self.dtype)
        return self.rsample_from_base_samples(sample_shape, eps)

    def rsample_from_base_samples(self, sample_shape, base_samples):
        return self.net.sample(self.X, base_samples)

    def _moments(self):
        if self._mv is None:
            n = int(np.prod(self.X.shape[-2:-1])) * self.net.K
            smp = SobolQMCNormalSampler(sample_shape=torch.Size([512]), seed=0) if n <= SOBOL_MAX else \
                IIDNormalSampler(sample_shape=torch.Size([512]), seed=0)
            Y = smp(self)
            self._mv = (Y.mean(0), Y.var(0))
        return self._mv

    @property
    def mean(self):
        return self._moments()[0]

    @property
    def variance(self):
        return self._moments()[1]


class _NetLogNEI(qLogNoisyExpectedImprovement):
    """BoTorch's qLogNEI with the incumbent computed once (the module docstring: the baseline's samples are the same at
    every call, so once gives the same number, and the infeasible bound is not redrawn at each call)."""

    _bf = None

    def compute_best_f(self, obj):
        if self._bf is None:
            bs, bo = self.baseline_samples, self.baseline_obj
            S, n = bs.shape[0], bs.shape[-2]
            bs = bs.reshape(S, -1, n, bs.shape[-1])[:, 0]
            bo = bo.reshape(S, -1, n)[:, 0]
            with torch.no_grad():
                self._bf = self._compute_best_feasible_objective(samples=bs, obj=bo)     # (S,)
        return self._bf.view(self._bf.shape[0], *([1] * (obj.ndim - 2))).to(obj)


class NodeFit(B7.Fit):
    """``bo7.Fit`` (BoTorch's ``SingleTaskGP``, refitted at 10 % growth, ``condition_on_observations`` in between) for
    a network node. Its inputs are the design's unit columns, in [0, 1], then its parents' values on their own scales;
    ``Normalize`` takes their bounds from the rows at each refit, widened by a tenth of their range.

    A parent column whose rows span less than ``MIN_RANGE`` is left as it is, bounds [0, 1]. That is BoTorch's own
    rule for such a column (``Normalize(min_range=...)``: "that input dimension will not be normalized ... helps
    avoid division by zero errors and related numerical issues"), which BoTorch applies only to bounds it learns
    itself, not to bounds passed in as here. Fault 3 (PR 606, 2026-12-31): the crack readings of the tensile-tested
    builds were all the gauge's floor, log(0.01), so ``ys``'s ``log_crack`` column was constant. Its range was
    clamped to 1e-6 and a sampled crack value then sat about 1e7 lengthscales away, where ``_rbf``'s expansion loses
    every digit and the baseline covariance stopped being positive definite (``NotPSDError`` at day 322 of
    ``conventional_bofn7_pn_s2``). ``FLAT_AS_IS = False`` restores the clamp, for replays of earlier runs. The threshold is
    the old clamp's 1e-6 rather than BoTorch's default ``min_range`` of 1e-8; both catch an exactly constant column."""

    MIN_RANGE = 1e-6
    FLAT_AS_IS = True

    def __init__(self, name, n_unit, growth=0.10, n_min=8, seed=0):
        super().__init__(name, "gp", growth, n_min, seed)
        self.n_unit = int(n_unit)
        self.bounds = None

    def _new(self, X, Y):
        from botorch.models import SingleTaskGP
        from botorch.models.transforms import Normalize, Standardize
        d = X.shape[1]
        if self.bounds is None or self.bounds.shape[1] != d:
            self.bounds = self._bounds(X)
        return SingleTaskGP(X, Y, input_transform=Normalize(d, bounds=self.bounds), outcome_transform=Standardize(1))

    def _bounds(self, X):
        d = X.shape[1]
        lo, hi = torch.zeros(d, dtype=torch.double), torch.ones(d, dtype=torch.double)
        if d > self.n_unit:
            P = torch.as_tensor(X[:, self.n_unit:], dtype=torch.double)
            a, b = P.min(0).values, P.max(0).values
            w = (b - a).clamp_min(self.MIN_RANGE)
            pl, ph = a - 0.1 * w, b + 0.1 * w
            if self.FLAT_AS_IS:
                flat = (b - a) < self.MIN_RANGE
                pl, ph = torch.where(flat, 0.0, pl), torch.where(flat, 1.0, ph)
            lo[self.n_unit:], hi[self.n_unit:] = pl, ph
        return torch.stack([lo, hi])

    def _fit(self, X, Y):
        self.bounds = self._bounds(X)
        return super()._fit(X, Y)


class NodeFitFixed(NodeFit):
    """Stage 0 (``noisefix606``, V2 + V3): the crack node with each row's known variance (its build's nine cubes)
    and a learned extra noise, ``NodeFit``'s inputs and bounds and ``FixedNoiseFit``'s fitting, conditioning and
    rebuild. ``update(X, Y, V)``."""

    def __init__(self, name, n_unit, growth=0.10, n_min=8, seed=0):
        super().__init__(name, n_unit, growth, n_min, seed)
        self.V = None
        self._V = None

    def _new(self, X, Y):
        from botorch.models import SingleTaskGP
        from botorch.models.transforms import Normalize, Standardize
        from twin.opt import noisefix606 as NF
        d = X.shape[1]
        if self.bounds is None or self.bounds.shape[1] != d:
            self.bounds = self._bounds(X)
        m0 = NF.fixed_noise_gp(X, Y, self._V)            # the likelihood (known variances, learned extra)
        return SingleTaskGP(X, Y, likelihood=m0.likelihood, input_transform=Normalize(d, bounds=self.bounds),
                            outcome_transform=Standardize(1))

    def update(self, X, Y, V=None):
        from twin.opt import noisefix606 as NF
        return NF.FixedNoiseFit.update(self, X, Y, V)

    def _rebuild(self, X, Y):
        from twin.opt import noisefix606 as NF
        return NF.FixedNoiseFit._rebuild(self, X, Y)


# ================================================================================================== the data
class NetData:
    """What the planner has measured, as each node's rows ``rows[node] = (U, Pa, Y)``: the design's unit vectors
    (``Domain.to_unit``, every column), the parents' measured values and the node's readings. ``D`` is ``gpbo7``'s own
    ``bo7.Data`` (the "made" rows, the baseline of designs tested, the utilities). ``skipped`` counts rows a node could
    not take yet because a parent's value was missing."""

    def __init__(self, nodes, D):
        self.rows = {nd.name: ([], [], []) for nd in nodes}
        self.D = D
        self.skipped = {nd.name: 0 for nd in nodes}
        self.yvar = {}                  # stage 0 (V3): a node's rows' known variances, in its rows' order

    def add(self, name, u, par, y):
        U, Pa, Y = self.rows[name]
        U.append(np.asarray(u, float))
        Pa.append(np.asarray(par, float))
        Y.append(float(y))

    def arrays(self, nd):
        U, Pa, Y = self.rows[nd.name]
        if not U:
            return np.zeros((0, len(nd.cols) + len(nd.parents))), np.zeros(0)
        X = np.hstack([np.array(U)[:, nd.cols], np.array(Pa).reshape(len(U), -1)])
        return X, np.array(Y)


# ================================================================================================== the planner
class BOFN7(B7._BO7, P3.GPBO3):
    """``gpbo7`` with the function network and powder reuse (the module docstring)."""

    name = "bofn7"
    REUSE = True                      # aluminum: new print settings on a lot in stock compete with a new design
    REUSE_TOP = 3                     # lots whose settings optimize_acqf_mixed searches, after the screen
    REUSE_SCREEN = 16                 # Sobol print settings per lot in the screen (plus its own and the best design's)
    REUSE_RESTARTS, REUSE_RAW, REUSE_ITER = 3, 32, 40
    THINK_DRAWS_PER_SAMPLE = 1.0 / 16.0   # see ``think_draws``: 12 draws for aluminum, 11 for copper

    def _setup_opt(self):
        first = getattr(self, "nfits", None) is None
        if self.CU_CENSORED and not self.al:
            # round 8's censored copper coupons are rows of gpbo7's rate model; the network's rate node has no such
            # rows, so with the switch on the two planners would differ in more than the network (round 8 recommends
            # it off for the rerun)
            raise NotImplementedError("bofn7 has no censored rows: switch CU_CENSORED off, or on for neither planner")
        super()._setup_opt()               # gpbo7's: the domain (with round 8's CU_LIQUIDUS_CAP when on), the MBS cap
        if first:
            self.nodes, self.out = spec(self.dom, self.al)
            grow = self.REFIT_GROWTH_BY or {}                  # round 8's per-quantity refit growth, by node name
            self.nfits = {nd.name: NodeFit(nd.name, len(nd.cols), grow.get(nd.name, self.REFIT_GROWTH), self.REFIT_MIN,
                                           seed=int(self.seed) * 31 + 100 + i)
                          for i, nd in enumerate(self.nodes)}
            from twin.opt import noisefix606 as NF
            if self.al and NF.fixed(self):
                # stage 0 (V2 + V3): the crack node on each build's nine-cube mean, with its known variance
                f = self.nfits["log_crack"]
                self.nfits["log_crack"] = NodeFitFixed(f.name, f.n_unit, f.growth, f.n_min, seed=f.seed)
            self.counts.update(reuse=0, reuse_cands=0, sims_asked=0, sims_rejected=0, net_skipped=0)
            self._sim_req = set()           # compositions whose open calculation this planner asked for
            self._lot_snap, self._build_snap, self._dep_snap = {}, {}, {}
            self._reuse = []                # reprints issued: dict(lot, params, x, t, seen, done)
            self._objc = None

    # ------------------------------------------------------------------------------------------ CALPHAD
    def calphad(self, v) -> dict:
        """The open calculation's features by composition (the planner's own ``sim_open`` results in the view)."""
        feats = AL_CALPHAD if self.al else CU_CALPHAD
        out = {}
        for s in v["sims"]:
            if s.get("stream") or s.get("kind") != "sim_open" or s["design"] not in v["designs"]:
                continue
            k = comp_key(self.space, v["designs"][s["design"]])
            if k not in out:
                out[k] = [float(s["out"][f]) for _, f in feats]
        return out

    def sim_requests(self, v, acts) -> list:
        """The open calculation of every composition the planner has started (it has a lot) that has none and hasn't
        been asked for. A design only proposed is not calculated: the CALPHAD node predicts it, and asking for every
        proposal (the old start offers up to the engine's ``n`` designs a call) filled the node with thousands of
        compositions never made, an exact GP on which took minutes a fit."""
        self._setup_opt()
        have = set(self.calphad(v))
        want = [v["design_inputs"][L["design"]] for L in v["lots"].values()]
        out = []
        for d in want:
            k = comp_key(self.space, self.space.composition(d))
            if k in have or k in self._sim_req:
                continue
            self._sim_req.add(k)
            out.append(dict(kind="sim_open", design=dict(d)))
        self.counts["sims_asked"] += len(out)
        return out

    def rejected(self, a, why):
        if a.get("kind") == "sim_open":
            self._sim_req.discard(comp_key(self.space, self.space.composition(a["design"])))
            self.counts["sims_rejected"] += 1
            return None
        if a.get("kind") == "print" and a.get("_reuse"):
            if why in ("capacity", "plan"):
                # the printer is busy: the reprint waits for its station and stays in flight, as gpbo7's downstream
                # steps do (``GPBO3.rejected``). Dropping it (as in issue 605's paired runs) lost almost every reprint
                # in the conventional lab, where most actions are first turned away for capacity
                self.todo.insert(0, a)
                self.counts["reuse_retry"] = self.counts.get("reuse_retry", 0) + 1
                return None
            self._reuse = [r for r in self._reuse if not (r["lot"] == a["lot"] and r["params"] == a["params"][0])]
            return None
        return super().rejected(a, why)

    # ------------------------------------------------------------------------------------------ data
    def net_data(self, v) -> NetData:
        dom, sp = self.dom, self.space
        D = B7.data_al(self, v, dom) if self.al else B7.data_cu(self, v, dom)
        N = NetData(self.nodes, D)
        cal = self.calphad(v)
        C = [c for c, _ in (AL_CALPHAD if self.al else CU_CALPHAD)]
        started = {comp_key(sp, v["designs"][L["design"]]) for L in v["lots"].values()}
        for k in sorted(started & set(cal)):
            u = dom.to_unit(dom.from_design(dict(dict(zip(sp.elements, k)), **self.proc0)))[0]
            for j, c in enumerate(C):
                N.add(c, u, [], cal[k][j])
        lots = v["lots"]

        def powder(lid):
            """The lot's powder as first seen: log oxygen, satellite fraction (None if it made no powder)."""
            if lid in self._lot_snap:
                return self._lot_snap[lid]
            m = (lots.get(lid) or {}).get("measured") or {}
            ox, sem = m.get("oxygen_ppm"), m.get("sem")
            sat = sem.get("satellite_frac") if isinstance(sem, dict) else None
            out = None if ox is None or sat is None or not ox > 0 else [math.log(float(ox)), float(sat)]
            self._lot_snap[lid] = out
            return out

        for lid, L in lots.items():
            if L.get("gas"):
                continue
            pw = powder(lid)
            if pw is None:
                continue
            ck = comp_key(sp, v["designs"][L["design"]])
            if ck not in cal:
                N.skipped["p_ox"] += 1
                continue
            u = dom.to_unit(B7._z(dom, v["design_inputs"][L["design"]], L.get("proc")))[0]
            N.add("p_ox", u, cal[ck], pw[0])
            N.add("p_sat", u, cal[ck], pw[1])
        (self._data_al if self.al else self._data_cu)(v, N, cal, powder)
        return N

    def _data_al(self, v, N, cal, powder):
        from twin.opt import noisefix606 as NF
        nine = NF.fixed(self)
        dom, sp, lots = self.dom, self.space, v["lots"]
        tested = {t["build"]: t for t in v["tests"] if t.get("build") is not None}
        for bid, B in v["builds"].items():
            L = lots.get(B["lot"]) or {}
            des = v["design_inputs"][B["design"]]
            m = B["measured"][int(B.get("bars_at", 0))]
            proc = dict(L.get("proc") or {})
            proc.update({k: x for k, x in (m.get("params") or {}).items() if k not in proc})
            u = dom.to_unit(B7._z(dom, des, proc))[0]
            ck = comp_key(sp, v["designs"][B["design"]])
            if bid not in self._build_snap:
                self._build_snap[bid] = powder(B["lot"]) if B["lot"] in lots else None
            pw = self._build_snap[bid]
            lp = math.log(max(1.0 - float(m["rel_density"]), B7.LOG_POR_FLOOR))
            if nine:                                      # stage 0 (V2): the build's nine-cube mean, and its variance
                c9 = NF.nine_cubes(B)
                lc = c9["y"]
            else:
                lc = math.log(max(float(m["crack_density"]), 0.0) + B7.CRACK_OFF)
            if ck not in cal or pw is None:
                N.skipped["log_por"] += 1
            else:
                N.add("log_por", u, cal[ck] + pw, lp)
                N.add("log_crack", u, cal[ck] + pw, lc)
                if nine:
                    N.yvar.setdefault("log_crack", []).append(c9["var"])
            t = tested.get(bid)
            if t is None:
                continue
            if ck not in cal:
                N.skipped["ys"] += 1
                continue
            tm = t["measured"]
            N.add("ys", u, cal[ck] + [lp, lc], float(tm["ys_MPa"]))
            N.add("log_el", u, cal[ck] + [lp, lc], math.log(max(float(tm["el_pct"]), B7.EL_FLOOR)))

    def _data_cu(self, v, N, cal, powder):
        dom, sp, lots = self.dom, self.space, v["lots"]
        cref = N.D.cu_ref
        for did, Dp in v["deposits"].items():
            if Dp.get("lot") is None:
                continue
            L = lots.get(Dp["lot"]) or {}
            des = v["design_inputs"][Dp["design"]]
            ck = comp_key(sp, v["designs"][Dp["design"]])
            if did not in self._dep_snap:
                self._dep_snap[did] = powder(Dp["lot"]) if Dp["lot"] in lots else None
            pw = self._dep_snap[did]
            blocks = []
            for m in Dp["measured"]:
                proc = dict(L.get("proc") or {})
                proc.update({k: x for k, x in (m.get("params") or {}).items() if k not in proc})
                u = dom.to_unit(B7._z(dom, des, proc))[0]
                lp = math.log(max(1.0 - float(m["rel_density"]), B7.LOG_POR_FLOOR))
                lc = math.log(max(float(m["crack_density"]), 0.0) + B7.CRACK_OFF)
                blocks.append((u, lp, lc))
                if ck not in cal or pw is None:
                    N.skipped["log_por"] += 1
                    continue
                N.add("log_por", u, cal[ck] + pw, lp)
                N.add("log_crack", u, cal[ck] + pw, lc)
            if Dp["mode"] == "blown_large" and isinstance(Dp.get("tensile"), dict) and \
                    isinstance(Dp.get("immersion"), dict):
                if ck not in cal:
                    N.skipped["ys"] += 1
                    continue
                u, lp, lc = blocks[0]
                T, par = Dp["tensile"], cal[ck] + [lp, lc]
                N.add("ys", u, par, float(T["ys_MPa"]))
                N.add("log_el", u, par, math.log(max(float(T["el_pct"]), B7.EL_FLOOR)))
                N.add("log_rate", u, par, math.log(max(B7.cu_rate(Dp, cref), 0.01)))

    def data(self, v):
        return self.net_data(v)

    def update_models(self, N: NetData):
        """Each node's model from its rows (``bo7.Fit.update``: refit, condition or keep) and the "made" classifier
        from ``gpbo7``'s rows. None while a node has fewer than two rows."""
        what = {}
        for nd in self.nodes:
            X, Y = N.arrays(nd)
            if len(X) < 2:
                return None
            f = self.nfits[nd.name]
            if nd.name in N.yvar and hasattr(f, "V"):
                w = f.update(X, Y, np.array(N.yvar[nd.name]))          # stage 0 (V3)
            else:
                w = f.update(X, Y)
            what[nd.name] = w
            if w in ("fit", "cond", "rebuild"):
                self.counts[w] += 1
                self._charge_fit(w, len(X))
        D = N.D
        mw = self.made_m.update(np.array(D.made[0]) if D.made[0] else np.zeros((0, self.dom.d)), np.array(D.made[1]))
        if mw == "fit":
            self.counts["made_fit"] += 1
        what["made"] = mw
        self.counts["net_skipped"] = int(sum(N.skipped.values()))
        return what

    def network(self):
        return NetModel(self.nodes, {k: f.model for k, f in self.nfits.items()}, self.out)

    def objective(self, ref_rate):
        """``gpbo7``'s objective and constraints, taken from a ``bo7.Acq`` built on two-row stand-in models (only its
        closures are kept), so the two planners score a sample by one function."""
        key = (self.key, round(float(ref_rate), 9))
        if self._objc is not None and self._objc[0] == key:
            return self._objc[1], self._objc[2]
        from botorch.models import SingleTaskGP
        d = self.dom.d
        g = torch.Generator().manual_seed(0)
        X = torch.rand(2, d, dtype=torch.double, generator=g)
        names = B7.AL_OUT if self.al else B7.CU_OUT
        models = {k: SingleTaskGP(X, torch.rand(2, 1, dtype=torch.double, generator=g)).eval() for k in names}
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            a = B7.Acq(self.key, models, X[:1].numpy(), np.zeros((0, d)), self.made_m, None, self.dom, seed=0,
                       ref_rate=ref_rate, mc=4)
        obj, cons = a.acqf.objective, list(a.acqf._constraints)
        self._objc = (key, obj, cons)
        return obj, cons

    # ------------------------------------------------------------------------------------------ reuse
    def reuse_lots(self, v) -> list:
        """Aluminum lots a reprint can use: at least ``PRINT_FILL_G`` left for each reprint queued on it, powder
        measured, its first print back, not bought powder."""
        if not (self.al and self.REUSE):
            return []
        nb = {}
        for B in v["builds"].values():
            nb[B["lot"]] = nb.get(B["lot"], 0) + 1
        queued = {}
        for r in self._reuse:
            if not r.get("seen"):
                queued[r["lot"]] = queued.get(r["lot"], 0) + 1
        out = []
        for lid, L in v["lots"].items():
            if L.get("gas") or not nb.get(lid) or self._lot_snap.get(lid) is None:
                continue
            if float(L["remaining_g"]) >= PRINT_FILL_G * (1 + queued.get(lid, 0)):
                out.append(lid)
        return out

    def reuse_state(self, v):
        """Reprints in flight, as unit vectors at their own settings, for ``X_pending``."""
        by_lot = {}
        for bid, B in v["builds"].items():
            by_lot.setdefault(B["lot"], []).append((bid, B))
        tested = {t["build"] for t in v["tests"] if t.get("build") is not None}
        pend = {p["key"][1] for p in v.get("pending", []) if p.get("key") and p["key"][0] == "build"}
        queued = {a.get("build") for a in self.todo}
        claimed = {r["build"] for r in self._reuse if r.get("seen")}
        Xp = []
        for r in self._reuse:
            if r.get("done"):
                continue
            if not r.get("seen"):
                # the reprint's build: on its lot, back after it was issued, at its settings, not the lot's first
                # build and not another reprint's
                for bid, B in sorted(by_lot.get(r["lot"], []), key=lambda t: t[0])[1:]:
                    if bid in claimed or float(B.get("t", np.inf)) < r["t"]:
                        continue
                    if (B["measured"][int(B.get("bars_at", 0))].get("params") or {}) == r["params"]:
                        r["seen"], r["build"] = True, bid
                        claimed.add(bid)
                        break
            if r.get("seen"):
                bid = r["build"]
                B = v["builds"][bid]
                if bid in tested or B.get("skip") or (B.get("_asked") and bid not in pend and bid not in queued):
                    r["done"] = True
                    continue
            Xp.append(r["x"])
        return np.array(Xp) if Xp else np.zeros((0, self.dom.d))

    def work_state(self, v, obs, acts=()):
        """``gpbo_ga``'s designs in flight and failed, with this planner's own extra work left out: its open
        calculations (a design is not in flight because its CALPHAD row is) and its reprints (valued at their own
        settings, ``reuse_state``; the design a reprint uses keeps the outcome of its own first print)."""
        first = {}
        for bid in sorted(v["builds"]):
            first.setdefault(v["builds"][bid]["lot"], bid)
        rl = {r["lot"] for r in self._reuse}
        rb = {bid for bid, B in v["builds"].items() if B["lot"] in rl and first.get(B["lot"]) != bid}
        keep = []
        for p in v.get("pending", []):
            k = p.get("key")
            if p.get("kind") == "sim_open":
                continue
            if k is not None and ((k[0] == "lot" and k[1] in rl and k[1] in first) or (k[0] == "build" and k[1] in rb)):
                continue
            keep.append(p)
        saved = self.todo
        self.todo = [a for a in saved if a.get("build") not in rb and not a.get("_reuse")]
        try:
            return super().work_state(dict(v, pending=keep), obs, [a for a in acts if not a.get("_reuse")])
        finally:
            self.todo = saved

    # ------------------------------------------------------------------------------------------ deciding
    # PR 606: calculations asked for only once the network decides. While the old start decides (no model yet) the
    # network has no use for them, and asking adds planner calls (a result coming back wakes the planner) that
    # change the old start itself: each call proposes the same initial designs, the busy atomizer refuses them and
    # ``GPBO3.rejected`` puts each back at the front in turn, reversing their order, and the space-filling designs
    # after them are drawn afresh on every call. With one extra call on day 52, the conventional lab's seed 0 took
    # gpbo7's initial designs in another order from then on (``out/twin6/checks/pilot606/step1/diag3``, ``diag4``).
    # Off: issue 605's runs (asked for every composition made, from the first lot)
    DEFER_SIMS = False
    # PR 606: at the end of a decision, free its acquisitions' and network's caches (``NetAcq.release``). Off: issue
    # 605's runs, where they piled up between decisions until the automated lab's seed 0 died at the 3.5 GB cap
    RELEASE = False

    def propose(self, v, n):
        self._old_start = False
        acts = self._propose(v, n)
        if self.DEFER_SIMS and self._old_start:
            return acts
        return acts + self.sim_requests(v, acts)

    def _propose(self, v, n):
        self._setup_opt()
        if self.OLD_START and not self._informative(v):
            self.counts["old_start"] = self.counts.get("old_start", 0) + 1
            self._old_start = True
            return P3.GPBO3.propose(self, v, n)
        self.advance2(v)
        acts = self.take(n)
        if len(acts) >= n or not self.can_start_new(v):
            return acts[:n]
        obs = self.observed(v)
        inflight, failed = self.work_state(v, obs, acts)
        self.counts["failed"], self.counts["inflight"] = len(failed), len(inflight)
        Xr = self.reuse_state(v)
        lots = self.reuse_lots(v)
        state = (len(obs), len(v["builds"]) if self.al else len(v["deposits"]), len(v["lots"]), tuple(inflight),
                 len(Xr), tuple(lots))
        if getattr(self, "_cache_state", None) == state and self._cache:
            return acts + [dict(a) for a in self._cache[:n - len(acts)]]
        if self.REPLAN_H and getattr(self, "_cache", None) and v["now_h"] - getattr(self, "_cache_t", -1e9) < self.REPLAN_H:
            started = sorted({L["design"] for L in v["lots"].values()} | set(inflight) | {d for d, _ in obs}, key=str)
            left = self._cache
            if started:
                U = self.dom.comp_u(np.array([self.dom.from_design(v["design_inputs"][d]) for d in started]))
                g = self.dom.taboo_g(np.array([self.dom.from_design(a["design"]) for a in left]), [(U, self.D_TAKEN)])
                left = [a for a, gi in zip(left, g) if not np.any(gi > 0)]
            if left:
                self.counts["replan_held"] = self.counts.get("replan_held", 0) + 1
                self._cache_state, self._cache = state, [dict(a) for a in left]
                return acts + [dict(a) for a in left[:n - len(acts)]]
        t0 = time.perf_counter()
        N = self.data(v)
        what = self.update_models(N)
        if what is None:
            # a node has fewer than two rows (with ``DEFER_SIMS``, the calculations asked for at the first decision
            # are not back yet): the old start decides, and the steps taken from the list above go back on it first,
            # where they were (issue 605's code dropped them here)
            self.todo[0:0] = acts
            return P3.GPBO3.propose(self, v, n)
        t_fit = time.perf_counter() - t0
        D, dom = N.D, self.dom
        Zp = [dom.from_design(v["design_inputs"][d]) for d in inflight]
        Xp = dom.to_unit(np.array(Zp)) if Zp else np.zeros((0, dom.d))
        if len(Xr):
            Xp = np.vstack([Xp, Xr])
        cost = AO.CostModel.from_view(self, v, dom, self.opt_rng)
        started = sorted({L["design"] for L in v["lots"].values()} | set(inflight) | {d for d, _ in obs}, key=str)
        U_made = dom.comp_u(np.array([dom.from_design(v["design_inputs"][d]) for d in started])) if started else \
            np.zeros((0, dom.E))
        seedZ = self._seeds(v, obs)
        obj, cons = self.objective(getattr(D, "cu_ref", (None, 9.0))[1])
        net = self.network()
        self._last_scatter = None
        if self.scatter_on():
            # stage 0 (``noisefix606``, V1): the bars apply to a new build, the node's latent sample plus a draw of its
            # noise (the porosity node's; the crack node's learned extra), from draws fixed for the decision
            from twin.opt import noisefix606 as NF
            ix = {k: i for i, k in enumerate(self.out)}
            cons = NF.scatter_cons(self.al, {k: self.nfits[k].model for k in ("log_por", "log_crack")}, ix,
                                   seed=int(np.random.SeedSequence([int(self.seed), int(self.n_dec), 606])
                                            .generate_state(1)[0]))
            self._last_scatter = NF.scatter_info(cons)
        n0 = len(acts)
        picked, picks, pend_new = [], [], []
        n_eval = n_ga = n_pol = n_search = 0
        acq = NetAcq(net, D.base, Xp, self.made_m, cost, dom, obj, cons, seed=int(self.opt_rng.integers(1 << 30)),
                     mc=self.MC)
        made_acqs = [acq]
        rcands = None
        last_pop = None
        for i in range(self.N_PICK):
            if i:
                acq = acq.with_pending(np.vstack([acq.Xp_kept.reshape(-1, dom.d)] + pend_new),
                                       seed=int(self.opt_rng.integers(1 << 30)))
                made_acqs.append(acq)
            gseed = int(self.opt_rng.integers(1 << 30))
            taboo = [(U_made, self.D_TAKEN), (dom.comp_u(np.array(picked)) if picked else np.zeros((0, dom.E)),
                                              self.D_BATCH)]
            cfg, seeds_i = self.cfg, seedZ
            if self.WARM_GENS and last_pop is not None and len(last_pop):     # round 8's warm start, as gpbo7's
                n_w = min(len(last_pop), self.cfg.pop - 4)
                cfg = AO.GAConfig(**dict(self.GA, gens=int(self.WARM_GENS), n_seed=n_w))
                seeds_i = last_pop[:n_w]
                self.counts["warm"] = self.counts.get("warm", 0) + 1
            res = AO.optimize(acq, dom, seeds_i, seed=gseed, cfg=cfg, exclude=np.array(picked) if picked else None,
                              taboo=taboo)
            last_pop = res.get("pop")
            n_search += 1
            n_ga += res.get("ga_acq_evals", 0)
            z, new_val = res["z"], -np.inf
            if z is not None:
                self.counts["polished" if res["source"] == "ga+polish" else "ga_only"] += 1
                zg = dom.to_grid(z)
                if zg is not None and np.any(dom.taboo_g(zg[None], taboo) > 0):
                    zg = None
                if zg is None:
                    self.counts["off_grid"] += 1
                else:
                    z = zg
                    res["value"] = float(acq(z[None])[0])
                new_val = float(res["value"])
            rz = None
            if lots:
                rcands = self.reuse_search(v, acq, lots) if rcands is None else self.reuse_rescore(acq, rcands, lots)
                rz = max(rcands, key=lambda r: r["value"]) if rcands else None
            n_eval += acq.n_eval
            n_pol += acq.n_eval - res.get("ga_acq_evals", 0)
            if rz is not None and rz["value"] > new_val:
                acts.append(self.reprint(v, rz, new_val))
                lots = [x for x in lots if x != rz["lot"] or float(v["lots"][x]["remaining_g"]) >= 2 * PRINT_FILL_G]
                rcands = [r for r in rcands if r["lot"] in lots and r is not rz]
                picks.append(dict(kind="reuse", lot=rz["lot"], x=rz["x"].tolist(), value=rz["value"],
                                  new_value=new_val, log_nei=rz["log_nei"], screened=rz.get("screened"),
                                  edge=_edge_unit(dom, rz["x"])))
                pend_new.append(rz["x"][None])
                continue
            if z is None:
                self.counts["none"] += 1
                break
            parts = acq.parts(z[None])
            a = P2._ann(self.powder_action(dom.to_design(z), v=v), WHY, float(np.exp(res["value"])),
                        log_acq=float(res["value"]), log_nei=float(parts["log_nei"][0]),
                        p_made=float(np.exp(parts["log_p_made"][0])), cost=float(parts["cost"][0]))
            acts.append(a)
            picks.append(dict(kind="new", z=z.tolist(), value=res["value"], source=res["source"],
                              ga_value=res.get("ga_value"), log_nei=float(parts["log_nei"][0]),
                              log_p_made=float(parts["log_p_made"][0]), cost=float(parts["cost"][0]),
                              reuse_value=None if rz is None else rz["value"], k=int(dom.counts(z)[0]),
                              edge=float(B7._edge_share(dom, z))))
            picked.append(z)
            pend_new.append(dom.to_unit(z))
        self.counts["decisions"] += 1
        self.counts["picks"] += len(picks)
        self.counts["evals"] += n_eval
        self._cache_state, self._cache = state, [dict(a) for a in acts[n0:] if a.get("kind") == "powder"]
        self._cache_t = v["now_h"]
        led = getattr(self, "think", None)
        if led is not None:
            from twin.opt import think6
            nrow = int(np.mean([len(N.rows[nd.name][2]) for nd in self.nodes])) + len(Xp)
            think6.charge(led, "acq", GG.opt_acq_s(nrow, n_ga, n_pol, self.think_draws(), n_search))
        self._log_net(v, N, Xp, what, picks, t_fit, time.perf_counter() - t0, acq, n_ga, n_pol)
        if self.RELEASE:
            for a in made_acqs:
                a.release()
        self._freeze(v, N, Xp, cost, seedZ, U_made, picks, acts[n0:])
        self.n_dec += 1
        return acts[:n]

    def think_draws(self) -> int:
        """The thinking-time law's draws (``gpbo_ga.opt_acq_s`` is per posterior draw on the rows; ``gpbo7`` is charged 1).
        The network costs a GP posterior per node with parents for each of the 128 samples, where ``gpbo7``'s cached
        posterior costs about one per quantity, so draws = (nodes with parents) x 128 / 16 / (quantities): 12 for
        aluminum, 11 for copper. Measured on the reference machine at 200 rows (issue 605): a GA evaluation of bofn7's
        acquisition takes 11.8 times gpbo7's (6.3 against 0.53 ms), a gradient evaluation 3.8 times."""
        n_child = sum(1 for nd in self.nodes if nd.parents)
        return max(1, int(round(n_child * self.MC * self.THINK_DRAWS_PER_SAMPLE / len(self.out))))

    def reprint(self, v, rz, new_val):
        """A print on a lot in stock at the chosen settings: the bars at them, eight cubes around them
        (``print_action``'s layout), annotated with its value and the best new design's."""
        dom, L = self.dom, v["lots"][rz["lot"]]
        z = dom.from_unit(rz["x"][None])[0]
        params = {k: v["design_inputs"][L["design"]].get(k, self.proc0[k]) for k in self.proc0}
        params.update({p.name: float(z[dom.E + j]) for j, p in enumerate(dom.proc) if p.name not in ATOM})
        a = dict(kind="print", lot=rz["lot"], params=[params] + [P2.P1.perturb(self.space, params, self.rng)
                                                                 for _ in range(8)], bars_at=0, _reuse=True)
        a = P2._ann(a, WHY_REUSE, float(np.exp(rz["value"])), log_acq=float(rz["value"]),
                    log_nei=float(rz["log_nei"]), new_value=float(new_val), cost=REUSE_USD)
        self._reuse.append(dict(lot=rz["lot"], params=params, x=np.asarray(rz["x"], float), t=v["now_h"]))
        self.counts["reuse"] += 1
        return a

    def reuse_search(self, v, acq, lots):
        """The best reprint on each of the ``REUSE_TOP`` best lots: every lot's print settings screened (its design's
        own, the best tested design's and ``REUSE_SCREEN`` Sobol points), then BoTorch's ``optimize_acqf_mixed`` from
        the screen's best, one fixed-feature set per lot (its composition and atomizer settings)."""
        from botorch.optim import optimize_acqf_mixed
        from scipy.stats import qmc
        dom = self.dom
        R = [j for j in range(dom.d) if j >= dom.E and dom.proc[j - dom.E].name not in ATOM]
        fixed = [j for j in range(dom.d) if j not in R]
        base = np.array([dom.to_unit(B7._z(dom, v["design_inputs"][v["lots"][lid]["design"]],
                                           v["lots"][lid].get("proc")))[0] for lid in lots])
        sob = qmc.Sobol(len(R), seed=int(self.opt_rng.integers(1 << 30))).random(self.REUSE_SCREEN)
        obs = sorted(self.observed(v), key=lambda r: -r[1])
        best = dom.to_unit(dom.from_design(v["design_inputs"][obs[0][0]]))[0][R] if obs else None
        C = []
        for b in base:
            rows = [b.copy()]
            for s in ([best] if best is not None else []) + list(sob):
                r = b.copy()
                r[R] = s
                rows.append(r)
            C.append(np.array(rows))
        per = acq.reuse_values(np.concatenate(C)).reshape(len(lots), -1)
        self.counts["reuse_cands"] += int(per.size)
        top = np.argsort(-per.max(1))[:self.REUSE_TOP]
        A = acq.reuse_module()
        Bd = torch.stack([torch.zeros(dom.d, dtype=torch.double), torch.ones(dom.d, dtype=torch.double)])
        out = []
        for i in top:
            j = int(np.argmax(per[i]))
            x, xv = C[i][j], float(per[i][j])
            ic = torch.as_tensor(C[i][np.argsort(-per[i])[:self.REUSE_RESTARTS]], dtype=torch.double).unsqueeze(1)
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    xo, _ = optimize_acqf_mixed(A, bounds=Bd, q=1, num_restarts=len(ic), raw_samples=self.REUSE_RAW,
                                                fixed_features_list=[{int(c): float(base[i][c]) for c in fixed}],
                                                batch_initial_conditions=ic,
                                                options=dict(maxiter=self.REUSE_ITER, batch_limit=len(ic)))
                xo = np.clip(xo.detach().numpy().reshape(-1), 0.0, 1.0)
                xo[fixed] = base[i][fixed]
                vo = float(acq.reuse_values(xo[None])[0])
                if vo > xv:
                    x, xv = xo, vo
            except Exception:                                  # noqa: BLE001 (the screen's best stands)
                pass
            out.append(dict(lot=lots[i], x=np.asarray(x, float), value=xv, log_nei=xv + math.log(REUSE_USD),
                            screened=int(per.shape[1])))
        return out

    def reuse_rescore(self, acq, rcands, lots):
        """The reprints found at the decision's first pick, valued again with the earlier picks in flight."""
        keep = [r for r in rcands if r["lot"] in lots]
        if not keep:
            return []
        vals = acq.reuse_values(np.array([r["x"] for r in keep]))
        return [dict(r, value=float(x), log_nei=float(x) + math.log(REUSE_USD)) for r, x in zip(keep, vals)]

    def _freeze(self, v, N, Xp, cost, seedZ, U_made, picks, acts):
        """With ``TWIN605_FREEZE=<dir>:<day>,<day>,...``, the decision's data at the first decision on or after each day,
        for issue 605's frozen-point comparison (``frozen605.py``): every node's rows (full unit vectors), ``gpbo7``'s
        rows, the designs in flight, the cost line, the GA's seeds, the taboo set and the picks. Reads only the view;
        decides nothing."""
        import os
        spec_ = os.environ.get("TWIN605_FREEZE")
        if not spec_:
            return
        root, _, days = spec_.rpartition(":")
        day = v["now_h"] / 24.0
        done = self.__dict__.setdefault("_frozen", set())
        due = [float(x) for x in days.split(",") if x and float(x) <= day and float(x) not in done]
        if not due:
            return
        import lzma
        import pickle
        from pathlib import Path
        done.update(due)
        rec = dict(campaign=self.key, seed=int(self.seed), day=day, due=due, rows=N.rows, skipped=N.skipped,
                   D=dict(q=N.D.q, made=N.D.made, base=N.D.base, obs=N.D.obs, cu_ref=getattr(N.D, "cu_ref", None),
                          lot_ids=N.D.lot_ids),
                   Xp=np.asarray(Xp), cost=cost.state(), seedZ=np.asarray(seedZ), U_made=np.asarray(U_made),
                   picks=picks, acts=[{k: x for k, x in a.items()} for a in acts], obs=self.observed(v),
                   names=self.dom.names, nodes=[(nd.name, nd.cols, nd.parents) for nd in self.nodes],
                   n_tests=len(v["tests"]), n_builds=len(v["builds"]), n_lots=len(v["lots"]))
        Path(root).mkdir(parents=True, exist_ok=True)
        with lzma.open(Path(root) / f"{self.key}_s{int(self.seed)}_d{int(min(due))}.pkl.xz", "wb") as fh:
            pickle.dump(rec, fh)

    def _log_net(self, v, N, Xp, what, picks, t_fit, wall, acq, n_ga, n_pol):
        D = N.D
        self.last_decision = dict(day=round(v["now_h"] / 24.0, 4), n_base=len(D.base),
                                  n_rows={nd.name: len(N.rows[nd.name][2]) for nd in self.nodes},
                                  skipped=dict(N.skipped), n_lots=len(D.made[1]),
                                  n_fail_lots=int(sum(1 for y in D.made[1] if y < 0.5)), pending=int(len(Xp)),
                                  n_base_kept=acq.n_base_kept, n_pend_kept=acq.n_pend, what=what, picks=picks,
                                  fit_s=round(t_fit, 4), wall_s=round(wall, 4), cu_ref=getattr(D, "cu_ref", None),
                                  n_ga=int(n_ga), n_pol=int(n_pol), think_draws=self.think_draws(),
                                  noise=getattr(self, "noise_mode", "pilot"), scatter=getattr(self, "_last_scatter", None))
        if not self.log.on:
            return
        rec = dict(campaign=self.key, policy=self.name, seed=int(self.seed), **self.last_decision,
                   best_obs=max(D.obs) if D.obs else None, hyper={k: f.hyper() for k, f in self.nfits.items()},
                   made_log=self.made_m.log[-1:] or None, fit_log={k: f.log[-1:] for k, f in self.nfits.items()},
                   versions=GG._versions())
        arr = dict(made_X=np.array(D.made[0]), made_y=np.array(D.made[1]), base=np.array(D.base), Xp=np.asarray(Xp),
                   obs=np.array(D.obs))
        for nd in self.nodes:
            X, Y = N.arrays(nd)
            arr[f"{nd.name}_X"], arr[f"{nd.name}_Y"] = X, Y
        self.log.write(rec, arr)


def _edge_unit(dom, x, tol=0.05) -> float:
    """``bo7._edge_share`` for a unit vector."""
    u = np.asarray(x, float)[dom.E:]
    return float(np.mean((u <= tol) | (u >= 1 - tol)))


# ================================================================================================== the acquisition
class NetAcq:
    """The acquisition ``acqopt.optimize`` maximizes for a new design: log qLogNEI(x | baseline, pending) through the
    network + log P(made | x) - log cost(x). ``reuse_values`` is a reprint's: log qLogNEI(x) - log ``REUSE_USD``.
    BoTorch's ``qLogNoisyExpectedImprovement`` with ``gpbo7``'s objective and constraints and 128 Sobol base samples;
    ``cache_root=False`` because the network caches the baseline itself. BoTorch's ``prune_inferior_points`` prunes
    the baseline alone (as ``prune_baseline`` does for gpbo7), then the designs in flight jointly with the kept
    baseline, with the same 128 samples (its default 2,048 would sample the network at every point 2,048 times)."""

    kind = "net_qlognei_made_per_usd"

    def __init__(self, net, base, pending, made, cost, dom, obj, cons, seed=0, mc=128, prune=True):
        from botorch.acquisition.utils import prune_inferior_points
        self.net, self.made, self.cost, self.dom, self.obj, self.cons = net, made, cost, dom, obj, cons
        self.mc, self.n_eval, self.seed = int(mc), 0, int(seed)
        Xb = torch.as_tensor(np.asarray(base, float), dtype=torch.double).reshape(-1, dom.d)
        Xp = torch.as_tensor(np.asarray(pending, float), dtype=torch.double).reshape(-1, dom.d)
        self.n_base, self.n_pend0 = int(len(Xb)), int(len(Xp))
        torch.manual_seed(self.seed % (1 << 31))
        if prune and len(Xb) + len(Xp) > 1:
            with warnings.catch_warnings(), torch.no_grad():
                warnings.simplefilter("ignore")
                # The baseline alone, as BoTorch's own ``prune_baseline`` does for gpbo7: the incumbent is the
                # baseline's best in each sample, so a tested design that is the baseline's best in some sample stays
                # even when a design in flight beats it there. (Pruning it jointly with the designs in flight kept no
                # tested design whenever those beat them all, and the fallback then kept every tested design: 129 of
                # them, and the run out of memory, in the automated lab's seed 0 at day 278; issue 605.)
                if len(Xb) > 1:
                    Xb = prune_inferior_points(model=net, X=Xb, objective=obj, constraints=cons, num_samples=self.mc,
                                               sampler=self._sampler(len(Xb), self.seed + 1))
                # Designs in flight jointly with the kept baseline: one never the best of the two in any sample adds
                # nothing to the q-batch's improvement (BoTorch keeps them all; each costs the network a sample).
                if len(Xp):
                    both = torch.cat([Xb, Xp])
                    kept = prune_inferior_points(model=net, X=both, objective=obj, constraints=cons,
                                                 num_samples=self.mc, sampler=self._sampler(len(both), self.seed + 2))
                    Xp = Xp[(kept.unsqueeze(1) == Xp.unsqueeze(0)).all(-1).any(0)]
        self.Xb_kept, self.Xp_kept = Xb, Xp.numpy()
        self._make()

    def _sampler(self, n, seed):
        if n * self.net.K <= SOBOL_MAX:
            return SobolQMCNormalSampler(sample_shape=torch.Size([self.mc]), seed=int(seed))
        return IIDNormalSampler(sample_shape=torch.Size([self.mc]), seed=int(seed))

    def _make(self):
        Xp = torch.as_tensor(self.Xp_kept, dtype=torch.double).reshape(-1, self.dom.d)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            self.sampler = self._sampler(len(self.Xb_kept) + len(Xp) + 1, self.seed)
            self.acqf = _NetLogNEI(model=self.net, X_baseline=self.Xb_kept, sampler=self.sampler, objective=self.obj,
                                   constraints=self.cons, eta=1e-3, X_pending=Xp if len(Xp) else None,
                                   prune_baseline=False, cache_root=False, incremental=True)
        self.net.set_baseline(self.acqf.X_baseline)
        self.n_base_kept, self.n_pend = int(len(self.Xb_kept)), int(len(Xp))
        self.chunk = 64

    def release(self):
        """Drop the BoTorch acquisition (its cached baseline samples and factors) and the network's caches."""
        self.acqf = self.sampler = None
        self.net.release()

    def with_pending(self, Xp_new, seed):
        """The same acquisition with more designs in flight (the decision's earlier picks): the baseline stays as
        pruned, and the picks join ``X_pending``."""
        out = object.__new__(NetAcq)
        out.__dict__.update({k: x for k, x in self.__dict__.items() if k not in ("acqf", "sampler")})
        out.n_eval, out.seed = 0, int(seed)
        out.Xp_kept = np.asarray(Xp_new, float).reshape(-1, self.dom.d)
        out._make()
        return out

    def _log_nei(self, X):
        return self.acqf(X.unsqueeze(-2))

    def torch_unit(self, X):
        self.n_eval += len(X)
        hi = torch.as_tensor(self.dom.hi, dtype=X.dtype)
        return self._log_nei(X) + self.made.log_p(X) - torch.log(self.cost.torch(X[:, :self.dom.E] * hi))

    def __call__(self, Z, chunk: int | None = None) -> np.ndarray:
        chunk = chunk or self.chunk
        Z = np.atleast_2d(np.asarray(Z, float))
        U = self.dom.to_unit(Z)
        out = np.empty(len(Z))
        with torch.no_grad(), warnings.catch_warnings():
            warnings.simplefilter("ignore")
            for i in range(0, len(Z), chunk):
                out[i:i + chunk] = self.torch_unit(torch.as_tensor(U[i:i + chunk], dtype=torch.double)).numpy()
        return out

    def reuse_values(self, U, chunk: int | None = None) -> np.ndarray:
        """A reprint's value at unit vectors U (the lot's composition and atomizer settings, new print settings)."""
        chunk = chunk or self.chunk
        U = np.atleast_2d(np.asarray(U, float))
        out = np.empty(len(U))
        with torch.no_grad(), warnings.catch_warnings():
            warnings.simplefilter("ignore")
            for i in range(0, len(U), chunk):
                X = torch.as_tensor(U[i:i + chunk], dtype=torch.double)
                self.n_eval += len(X)
                out[i:i + chunk] = (self._log_nei(X) - math.log(REUSE_USD)).numpy()
        return out

    def reuse_module(self):
        """``reuse_values`` as a BoTorch ``AcquisitionFunction`` (X: b x 1 x d), for ``optimize_acqf_mixed``."""
        outer = self

        class _Reuse(AcquisitionFunction):
            def __init__(self):
                super().__init__(model=outer.net)

            def forward(self, X):
                outer.n_eval += int(np.prod(X.shape[:-2])) if X.dim() > 2 else 1
                return outer.acqf(X) - math.log(REUSE_USD)

        return _Reuse()

    def parts(self, Z) -> dict:
        Z = np.atleast_2d(np.asarray(Z, float))
        X = torch.as_tensor(self.dom.to_unit(Z), dtype=torch.double)
        with torch.no_grad(), warnings.catch_warnings():
            warnings.simplefilter("ignore")
            nei = self._log_nei(X).numpy()
            lpm = self.made.log_p(X).numpy()
        return dict(log_nei=nei, log_p_made=lpm, cost=self.cost(Z), log_ei=nei)


def make(name, key, seed, crucible=None):
    if name == "bofn7":
        return BOFN7(key, seed, crucible)
    raise ValueError(name)


def install():
    """Let ``bench6.make_policies`` build ``bofn7``. This PR leaves the engine's files to PR 604's session; the line to
    add there is ``bofn7.make(v, k, seed) if v in bofn7.POLICIES else``."""
    from twin import bench6
    if getattr(bench6, "_bofn7_installed", False):
        return
    old = bench6.make_policies

    def make_policies(name, seed):
        names = bench6.pol_names(name)
        if not any(v in POLICIES for v in names.values()):
            return old(name, seed)
        return {k: (make(v, k, seed) if v in POLICIES else old(v, seed)[k]) for k, v in names.items()}

    bench6.make_policies = make_policies
    bench6._bofn7_installed = True
