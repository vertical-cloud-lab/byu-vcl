"""PR 606, stage 0 (2026-12-31): part 2's noise fixes inside the planners, not only in the final recommendation.

Part 2 of PR 606 (``out/twin6/checks/pilot606/results/noise/noise606.md``) replayed the lab's recommendation on the
pilot's saved data and chose, on seeds 0-3, three changes to how noise is handled (V1 + V2 + V3). As the pilot ran,
every planner still chose what to build with the one-cube crack model. This module puts the same three changes into
the planners' own models and acquisitions:

* **V2, the nine cubes in the crack model.** One row a build, at the bars cube's settings, of the mean of its nine
  crack readings (cracks per mm^2, then the model's log(x + 0.01)). A build's nine sections measure one crack density
  (the truth's crack density varies by a median of 0.9 % across a build's cubes), so their mean is the build's
  statistic. The lab's own pass of a build (its observed utility, the planners' ``D.obs``) reads the same mean.
* **V3, noise that varies by build.** Each crack row carries the known variance of its mean, from its own nine
  replicates (the delta method on the log scale, floored at ``YVAR_FLOOR / 9``), and the model learns an extra noise
  on top: the scatter between builds and what is left of the reading's. BoTorch's ``train_Yvar`` route
  (``SingleTaskGP`` with a ``FixedNoiseGaussianLikelihood``), with ``learn_additional_noise=True`` and BoTorch's own
  LogNormal(-4, 1) noise prior on the extra. *Custom, one line:* BoTorch 0.18 has no heteroskedastic GP, and
  ``train_Yvar`` alone fixes the noise to the replicates' and leaves out the scatter between builds, so the likelihood
  is built by hand and handed to ``SingleTaskGP``. The porosity model keeps one noise level (part 2: too few
  replicates at the same settings to give each design a variance, and on its log scale the reading's scatter is
  nearly level).
* **V1, feasibility that accounts for a new build's scatter.** The density bar and the crack rule are constraints on
  what a new build would be, not on the model's latent mean: each constraint adds a draw of the model's noise (the
  porosity model's learned noise; the crack model's learned extra, which with V3 is the scatter between builds) to the
  latent sample before the bar is applied. *Custom, one line:* BoTorch's MC acquisitions sample the latent posterior,
  and ``posterior(X, observation_noise=True)`` can't be set for some outputs of a ``ModelListGP`` and not others (the
  utility's own outputs must stay latent), so ``BuildScatter`` adds the draws inside the constraint, from fixed seeded
  normal draws shared by every candidate (common random numbers, as BoTorch's base samples are). For a fully Bayesian
  model the noise is each MCMC draw's own.

**How each arm's acquisition treats the noise** (``MODE = "fixed"``):

* ``gpbo7``, ``gpbo7_ei``, ``gpbo7_cal``: the crack model is V2 + V3 (``FixedNoiseFit``); qLogNEI (qLogEI at the best
  observed utility for ``gpbo7_ei``, whose ``best_f`` reads the nine-cube pass) with V1's constraints. ``gpbo7_cal``'s
  fully Bayesian porosity model adds each MCMC draw's own noise.
* ``saasbo7``: the crack rows are V2's; its SAAS model learns its own noise. *Not V3:* BoTorch's fully Bayesian SAAS
  GP takes either a learned noise or a fixed ``train_Yvar``, not both, so a known variance plus a learned extra would
  need a custom model. V1's constraints with each MCMC draw's noise.
* ``gpbo7_score``: one GP of the score, no constraints and no crack model, so V1 and V3 don't apply. Its rows read
  V2: a build's pass (its score, and the zero given an untested build) uses the nine-cube crack mean.
* ``bofn7`` (and ``bofn7`` without reuse): the network's crack node is V2 + V3 (its rows the nine-cube mean with each
  build's variance, the property nodes reading that mean as their crack parent), and V1's constraints with the
  porosity node's noise and the crack node's learned extra. Reprints are valued by the same acquisition.
* ``random_filtered``: its filter's crack model is V2 + V3, and P(density bar) and P(crack-free) are the predictive
  probabilities of a new build (V1): Phi((bar - mu) / sqrt(var + noise)).
* ``random_uniform``, ``tiered``, ``expert``: no models; nothing changes.
* Copper: V2 and V3 are aluminum's (a copper deposit's blocks are each a row already); V1 applies to both alloys.

``MODE = "pilot"`` keeps the pilot's version (the bars cube alone, one noise level, latent feasibility): the labeled
ablation. The library default is ``"pilot"`` so that every earlier row reproduces; the benchmark's job script sets
``"fixed"`` unless asked for the ablation (``pilot606.py ... noise=pilot``). A planner reads the mode once, at its first
decision, and keeps it (it is saved in a checkpoint with the planner).

The lab's recommendation (``confirm606``) uses part 2's whole rule (V1 + V2 + V3, the noise of a new measurement on
every output) in both modes: it is the lab's protocol and the benchmark's measure, not the planner's. Everything is
simulated.
"""
from __future__ import annotations

import math
import time
import warnings

import numpy as np

MODE = "pilot"                         # "fixed": V1 + V2 + V3 in the planners; "pilot": the pilot's version
MODES = ("pilot", "fixed")
YVAR_FLOOR = 0.01                      # the smallest replicate variance used, log units squared (sd 0.1; part 2)
CRACK_OFF = 0.01                       # log(crack + 0.01), as bo7
NOISE_SEED = 7717                      # the build-scatter draws' stream (part 2's V1 used NormalQMCEngine seed + 7717)


def _t():
    import torch
    return torch


def set_mode(mode: str) -> str:
    global MODE
    if mode not in MODES:
        raise ValueError(f"noise mode must be one of {MODES}, not {mode!r}")
    MODE = mode
    return MODE


def fixed(obj=None) -> bool:
    """Whether the fixes are on: for a planner, the mode it read at its first decision (``noise_mode``; a planner
    saved before stage 0 has none and is the pilot's), for anything else (``None``) the module's."""
    if obj is None:
        return MODE == "fixed"
    return getattr(obj, "noise_mode", "pilot") == "fixed"


# ================================================================================================== V2: the nine cubes
def nine_cubes(B) -> tuple:
    """A build's crack readings from its measured cubes (cubes with both readings; the bars cube alone if none),
    their mean, the log row ``log(mean + 0.01)`` and the known variance of that row (V3): the variance of the mean on
    the log scale by the delta method, floored at ``YVAR_FLOOR / 9``; ``YVAR_FLOOR`` with one reading. Part 2's
    ``replay606.one_date`` (``crack9``, ``var9``)."""
    cr = [float(m["crack_density"]) for m in B["measured"]
          if m.get("crack_density") is not None and m.get("rel_density") is not None]
    if not cr:
        cr = [float(B["measured"][int(B.get("bars_at", 0))]["crack_density"])]
    a = np.array(cr, float)
    mu = float(a.mean())
    if len(a) > 1:
        dv = float(a.var(ddof=1)) / len(a) / (mu + CRACK_OFF) ** 2
        var = max(dv, YVAR_FLOOR / 9.0)
    else:
        var = YVAR_FLOOR
    return dict(n=len(a), mean=mu, y=math.log(mu + CRACK_OFF), var=var)


# ================================================================================================== V3: the model
def fixed_noise_gp(X, Y, Yvar):
    """``SingleTaskGP`` with each row's known variance and a learned extra noise (part 2's ``replay606.fit_fixed``):
    ``FixedNoiseGaussianLikelihood(noise=Yvar / sd^2, learn_additional_noise=True)`` with BoTorch's LogNormal(-4, 1)
    noise prior on the extra, ``Normalize`` on the unit cube and ``Standardize``. Not fitted. ``X``, ``Y``, ``Yvar``
    are tensors (n, d), (n, 1), (n,)."""
    torch = _t()
    from botorch.models import SingleTaskGP
    from botorch.models.transforms import Normalize, Standardize
    from gpytorch.constraints import GreaterThan
    from gpytorch.likelihoods import FixedNoiseGaussianLikelihood
    from gpytorch.priors import LogNormalPrior
    sd = Y.std(dim=0)
    sd = torch.where(sd >= 1e-8, sd, torch.ones_like(sd))           # Standardize's own rule
    pr = LogNormalPrior(loc=-4.0, scale=1.0)
    lik = FixedNoiseGaussianLikelihood(noise=Yvar.reshape(-1) / sd ** 2, learn_additional_noise=True, noise_prior=pr,
                                       noise_constraint=GreaterThan(1e-4, transform=None, initial_value=pr.mode))
    d = X.shape[1]
    bounds = torch.stack([torch.zeros(d, dtype=torch.double), torch.ones(d, dtype=torch.double)])
    return SingleTaskGP(X, Y, likelihood=lik, input_transform=Normalize(d, bounds=bounds),
                        outcome_transform=Standardize(1))


def fit_fixed(X, Y, Yvar, seed):
    """``fixed_noise_gp`` fitted as part 2 fitted it (``replay606.fit_fixed``: ``torch.manual_seed(seed * 7919)``,
    ``fit_gpytorch_mll``): the recommendation's crack model."""
    torch = _t()
    from botorch.fit import fit_gpytorch_mll
    from gpytorch.mlls import ExactMarginalLogLikelihood
    X = torch.as_tensor(np.asarray(X, float), dtype=torch.double)
    Y = torch.as_tensor(np.asarray(Y, float), dtype=torch.double).reshape(-1, 1)
    Yv = torch.as_tensor(np.asarray(Yvar, float), dtype=torch.double).reshape(-1)
    torch.manual_seed(int(seed) * 7919)
    m = fixed_noise_gp(X, Y, Yv)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        fit_gpytorch_mll(ExactMarginalLogLikelihood(m.likelihood, m))
    m.eval()
    return m


def _fit_base():
    from twin.opt import bo7
    return bo7.Fit


class FixedNoiseFit(_fit_base()):
    """``bo7.Fit`` (refits at growing intervals, ``condition_on_observations`` in between, the same seeds and log) for
    the V2 + V3 crack model: ``fixed_noise_gp`` with each row's known variance. New rows are conditioned on with their
    own variances (BoTorch's ``noise=``, already on the standardized scale). ``update(X, Y, V)``."""

    def __init__(self, name, kind="gp", growth=0.10, n_min=8, seed=0):
        super().__init__(name, "gp", growth, n_min, seed)
        self.V = None
        self._V = None

    def _new(self, X, Y):
        return fixed_noise_gp(X, Y, self._V)

    def _rebuild(self, X, Y):
        """All rows with the last fit's hyperparameters (the fixed noise is the rows' own, so it is not copied)."""
        t0 = time.perf_counter()
        m = self._new(X, Y)
        # the outcome transform is the new rows' (the targets and the fixed noise were standardized with it): the
        # old model's Standardize buffers are not copied (review of 2026-12-31; bo7.Fit._rebuild, the pilot's, does)
        sd = {k: v for k, v in self.model.state_dict().items()
              if ("noise_covar.noise" not in k or "second" in k) and not k.startswith("outcome_transform")}
        m.load_state_dict(sd, strict=False)
        m.eval()
        self.log.append((len(X), "rebuild", round(time.perf_counter() - t0, 4)))
        return m

    def update(self, X, Y, V=None):
        torch = _t()
        if V is None:
            raise ValueError("FixedNoiseFit.update needs each row's known variance V")
        X = torch.as_tensor(np.asarray(X, float), dtype=torch.double)
        Y = torch.as_tensor(np.asarray(Y, float), dtype=torch.double).reshape(-1, 1)
        V = torch.as_tensor(np.asarray(V, float), dtype=torch.double).reshape(-1)
        n = len(X)
        prev = self.X
        append = prev is not None and n >= len(prev) and torch.equal(X[:len(prev)], prev) and \
            torch.equal(Y[:len(prev)], self.Y) and torch.equal(V[:len(prev)], self.V)
        if self.model is not None and append and n == len(prev):
            return "same"
        self._V = V
        need = self.model is None or not append or n < self.n_min or \
            n >= math.ceil(self.n_fit_rows * (1.0 + self.growth)) or self.growth <= 0
        if need:
            self.model = self._fit(X, Y)
            what = "fit"
        else:
            t0 = time.perf_counter()
            Xn, Yn, Vn = X[len(prev):], Y[len(prev):], V[len(prev):]
            try:
                sd2 = self.model.outcome_transform.stdvs.reshape(-1)[0] ** 2
                with torch.no_grad():
                    self.model.posterior(Xn[:1])             # the prediction caches conditioning needs
                    m = self.model.condition_on_observations(Xn, Yn, noise=(Vn / sd2).reshape(-1, 1))
                m.eval()
                self.model = m
                what = "cond"
                self.log.append((n, "cond", round(time.perf_counter() - t0, 4)))
            except Exception:                                 # noqa: BLE001 (a failed update: rebuild, same hyperparameters)
                self.model = self._rebuild(X, Y)
                what = "rebuild"
        self.X, self.Y, self.V = X, Y, V
        return what

    def hyper(self) -> dict:
        out = super().hyper()
        try:
            out["extra_noise"] = float(new_build_var(self.model).reshape(-1).median())
        except Exception:                                     # noqa: BLE001
            pass
        return out


# ================================================================================================== V1: a new build
def new_build_var(model):
    """The variance a new build adds to a model's latent value, in the outcome's own units: a homoskedastic model's
    learned noise; a fixed-noise model's learned extra (the known part is a row's own reading); a fully Bayesian
    model's noise per MCMC draw (a tensor of its draws). Returns a 1-D tensor (one value, or one per draw)."""
    torch = _t()
    lik = model.likelihood
    sd2 = float(model.outcome_transform.stdvs.reshape(-1)[0]) ** 2 if hasattr(model, "outcome_transform") else 1.0
    if getattr(lik, "second_noise_covar", None) is not None:
        v = lik.second_noise_covar.noise
    elif hasattr(lik, "second_noise_covar"):                  # fixed noise and nothing learned: no build scatter known
        v = torch.zeros(1, dtype=torch.double)
    else:
        v = lik.noise
    return (v.detach().reshape(-1) * sd2).to(torch.double)


class BuildScatter:
    """A constraint on what a new build would be (V1): ``Z[..., k] + sd * e - bar``, with ``e`` fixed seeded standard
    normal draws, one per Monte Carlo sample and point, shared by every candidate (and, for a fully Bayesian model, by
    every MCMC draw, each with its own ``sd``). The draws are fixed per (Monte Carlo sample count, points in the call):
    BoTorch applies the constraints to the baseline's samples (all its points) and, separately, to the candidate's (q
    points), so a candidate's draws are independent of every baseline point's (with draws by position alone the
    candidate shared the first baseline point's draws; review of 2026-12-31), and the same for every candidate (common
    random numbers across the search). ``var``: a float, or a 1-D tensor with one value per MCMC draw (the samples'
    dimension -3 before the output is taken)."""

    BLOCK = 256

    def __init__(self, k: int, bar: float, var, seed: int = 0):
        torch = _t()
        self.k, self.bar, self.seed = int(k), float(bar), int(seed)
        v = torch.as_tensor(var, dtype=torch.double).reshape(-1).clamp_min(0.0)
        self.sd = v.sqrt()
        self._blocks = {}

    def _eps(self, mc: int, n: int):
        torch = _t()
        blocks = self._blocks.setdefault((int(mc), int(n)), [])
        while len(blocks) * self.BLOCK < n:
            b = len(blocks)
            ss = np.random.SeedSequence([int(self.seed), NOISE_SEED, int(mc), int(n), b])
            g = torch.Generator().manual_seed(int(ss.generate_state(1, np.uint64)[0]) % (1 << 62))
            blocks.append(torch.randn(int(mc), self.BLOCK, generator=g, dtype=torch.double))
        return torch.cat(blocks, -1)[:, :n] if len(blocks) > 1 else blocks[0][:, :n]

    def __call__(self, Z):
        z = Z[..., self.k]                                     # (mc, *batch, n)
        mc, n = z.shape[0], z.shape[-1]
        e = self._eps(mc, n).to(z).reshape((mc,) + (1,) * (z.dim() - 2) + (n,))
        sd = self.sd.to(z)
        if sd.numel() > 1:                                     # one per MCMC draw: the samples' dimension -2 of z
            sd = sd.reshape(-1, 1)
        else:
            sd = sd.reshape(())
        return z + sd * e - self.bar

    def __repr__(self):
        return f"BuildScatter(k={self.k}, bar={self.bar:.4f}, sd={self.sd.tolist()})"


def scatter_cons(al: bool, models: dict, ix: dict, seed: int = 0) -> list:
    """V1's two constraints (density bar, crack-free) for models ``models`` (by quantity) at output indices ``ix``:
    ``[BuildScatter(log_por), BuildScatter(log_crack)]``, the bars of ``bo7.Acq``."""
    from twin.opt import bo7
    lp = math.log(1.0 - (bo7.AL_DENSE if al else bo7.CU_DENSE))
    lc = math.log(bo7.CRACK_FREE + bo7.CRACK_OFF)
    return [BuildScatter(ix["log_por"], lp, new_build_var(models["log_por"]), seed=2 * int(seed)),
            BuildScatter(ix["log_crack"], lc, new_build_var(models["log_crack"]), seed=2 * int(seed) + 1)]


def scatter_info(cons) -> dict:
    """The build-scatter sd of each V1 constraint (for the decision log)."""
    out = {}
    for name, c in zip(("log_por", "log_crack"), cons or []):
        if isinstance(c, BuildScatter):
            sd = c.sd.reshape(-1)
            out[name] = round(float(sd.median()), 5) if sd.numel() > 1 else round(float(sd[0]), 5)
    return out
