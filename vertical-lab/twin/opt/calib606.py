"""PR 606, step 3: BoTorch's own options for a quantity model, as drop-in ``bo7.Fit`` subclasses, so that a planner can
swap the model of one quantity (``log_por``, say) and nothing else.

``bo7.Fit`` is BoTorch 0.18.1's ``SingleTaskGP`` at its defaults. In 0.18.1 those defaults are already the
dimension-scaled priors of Hvarfner, Hellsten and Nardi (2024, "Vanilla Bayesian optimization performs great in high
dimensions", ICML): an RBF kernel with a LogNormal(sqrt(2) + log(d) / 2, sqrt(3)) prior on every lengthscale
(``get_covar_module_with_dim_scaled_prior``) and a LogNormal(-4, 1) prior on the noise
(``get_gaussian_likelihood_with_lognormal_prior``), fitted by ``fit_gpytorch_mll`` (MAP). The options here are
BoTorch's own alternatives; none is hand-written:

* ``FitMaternDim``: the same priors on a Matern-5/2 kernel (``get_covar_module_with_dim_scaled_prior(...,
  use_rbf_kernel=False)``), the kernel BoTorch's fully Bayesian default uses.
* ``FitMaternGamma``: BoTorch's defaults before 0.12, a scaled Matern-5/2 kernel with Gamma(3, 6) lengthscale and
  Gamma(2, 0.15) outputscale priors and a Gamma(1.1, 0.05) noise prior (``get_matern_kernel_with_gamma_prior``,
  ``get_gaussian_likelihood_with_gamma_prior``).
* ``FitWarp``: the default model with learned input warping (Snoek, Swersky, Zemel and Adams 2014, "Input warping
  for Bayesian optimization of non-stationary functions", ICML): BoTorch's ``Warp`` input transform (a Kumaraswamy
  CDF per input, its two concentrations learned with the GP's hyperparameters under LogNormal(0, 0.75^0.5) priors, as
  BoTorch's input-warping tutorial sets them), chained after ``Normalize`` with ``ChainedInputTransform``.
* ``FitFB``: fully Bayesian, ``FullyBayesianSingleTaskGP`` (Matern-5/2 with the same dimension-scaled priors, the
  hyperparameters sampled by NUTS, ``fit_fully_bayesian_model_nuts``); ``FitFBWarp`` adds BoTorch's own fully Bayesian
  input warping (``use_input_warping=True``); ``FitSaas``: ``SaasFullyBayesianSingleTaskGP`` (Eriksson and Jankowiak
  2021, the SAAS prior). NUTS runs at ``WARMUP`` / ``SAMPLES`` / ``THIN`` (BoTorch's defaults are 512 / 256 / 16).
  ``kind`` is ``"saas"`` so that ``bo7.Fit``'s callers treat them as fully Bayesian (``Acq`` scores 8 candidates at a
  time and marginalizes the MCMC dimension).

Each class keeps ``bo7.Fit``'s refit schedule, seeds, conditioning (``condition_on_observations``) and log. Everything is
simulated.
"""
from __future__ import annotations

import time
import warnings

from twin.opt import bo7


def _t():
    import torch
    return torch


def _bounds(d):
    torch = _t()
    return torch.stack([torch.zeros(d, dtype=torch.double), torch.ones(d, dtype=torch.double)])


class FitMaternDim(bo7.Fit):
    """``bo7.Fit`` with a Matern-5/2 kernel under the same dimension-scaled lengthscale prior."""

    def __init__(self, name, kind="gp", growth=0.10, n_min=8, seed=0):
        super().__init__(name, "gp", growth, n_min, seed)

    def _new(self, X, Y):
        from botorch.models import SingleTaskGP
        from botorch.models.transforms import Normalize, Standardize
        from botorch.models.utils.gpytorch_modules import get_covar_module_with_dim_scaled_prior
        d = X.shape[1]
        return SingleTaskGP(X, Y, covar_module=get_covar_module_with_dim_scaled_prior(d, use_rbf_kernel=False),
                            input_transform=Normalize(d, bounds=_bounds(d)), outcome_transform=Standardize(1))


class FitMaternGamma(bo7.Fit):
    """``bo7.Fit`` with BoTorch's pre-0.12 defaults: scaled Matern-5/2, Gamma priors on lengthscale, outputscale and
    noise."""

    def __init__(self, name, kind="gp", growth=0.10, n_min=8, seed=0):
        super().__init__(name, "gp", growth, n_min, seed)

    def _new(self, X, Y):
        from botorch.models import SingleTaskGP
        from botorch.models.transforms import Normalize, Standardize
        from botorch.models.utils.gpytorch_modules import (get_gaussian_likelihood_with_gamma_prior,
                                                           get_matern_kernel_with_gamma_prior)
        d = X.shape[1]
        return SingleTaskGP(X, Y, covar_module=get_matern_kernel_with_gamma_prior(d),
                            likelihood=get_gaussian_likelihood_with_gamma_prior(),
                            input_transform=Normalize(d, bounds=_bounds(d)), outcome_transform=Standardize(1))


class FitWarp(bo7.Fit):
    """``bo7.Fit`` (the default kernel and priors) with BoTorch's learned ``Warp`` on every input, after
    ``Normalize``."""

    C_PRIOR = (0.0, 0.75 ** 0.5)          # LogNormal(loc, scale) on both Kumaraswamy concentrations (BoTorch's tutorial)

    def __init__(self, name, kind="gp", growth=0.10, n_min=8, seed=0):
        super().__init__(name, "gp", growth, n_min, seed)

    def _new(self, X, Y):
        from botorch.models import SingleTaskGP
        from botorch.models.transforms import Normalize, Standardize
        from botorch.models.transforms.input import ChainedInputTransform, Warp
        from gpytorch.priors import LogNormalPrior
        d = X.shape[1]
        tf = ChainedInputTransform(
            normalize=Normalize(d, bounds=_bounds(d)),
            warp=Warp(d, indices=list(range(d)), concentration1_prior=LogNormalPrior(*self.C_PRIOR),
                      concentration0_prior=LogNormalPrior(*self.C_PRIOR), bounds=_bounds(d)))
        return SingleTaskGP(X, Y, input_transform=tf, outcome_transform=Standardize(1))

    def hyper(self) -> dict:
        out = super().hyper()
        try:
            w = self.model.input_transform["warp"]
            out["warp_c1_median"] = float(w.concentration1.detach().median())
            out["warp_c0_median"] = float(w.concentration0.detach().median())
        except Exception:                                     # noqa: BLE001
            pass
        return out


class _FitNUTS(bo7.Fit):
    """A fully Bayesian model fitted by BoTorch's ``fit_fully_bayesian_model_nuts`` at this class's NUTS settings."""

    WARMUP, SAMPLES, THIN = 128, 128, 8

    def __init__(self, name, kind="saas", growth=0.10, n_min=8, seed=0):
        super().__init__(name, "saas", growth, n_min, seed)

    def _model_cls(self):
        raise NotImplementedError

    def _model_kw(self):
        return {}

    def _new(self, X, Y):
        from botorch.models.transforms import Normalize, Standardize
        d = X.shape[1]
        return self._model_cls()(X, Y, input_transform=Normalize(d, bounds=_bounds(d)),
                                 outcome_transform=Standardize(1), **self._model_kw())

    def _fit(self, X, Y):
        torch = _t()
        from botorch.fit import fit_fully_bayesian_model_nuts
        t0 = time.perf_counter()
        torch.manual_seed(self.seed * 7919 + self.n_fit)
        m = self._new(X, Y)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            fit_fully_bayesian_model_nuts(m, warmup_steps=self.WARMUP, num_samples=self.SAMPLES, thinning=self.THIN,
                                          disable_progbar=True, seed=int(self.seed * 7919 + self.n_fit) % (1 << 31))
        m.eval()
        self.n_fit_rows = len(X)
        self.n_fit += 1
        self.log.append((len(X), "fit", round(time.perf_counter() - t0, 4)))
        return m

    def hyper(self) -> dict:
        m = self.model
        out = dict(n=int(len(self.X)), n_fit_rows=int(getattr(self, "n_fit_rows", 0)))
        try:
            ls = m.covar_module.lengthscale if hasattr(m.covar_module, "lengthscale") else \
                m.covar_module.base_kernel.lengthscale
            out["ls"] = ls.detach().reshape(-1, ls.shape[-1]).median(0).values.tolist()
            out["noise"] = float(m.likelihood.noise.detach().reshape(-1).median())
            out["draws"] = int(ls.reshape(-1, ls.shape[-1]).shape[0])
        except Exception:                                     # noqa: BLE001
            pass
        return out


class FitFB(_FitNUTS):
    """``FullyBayesianSingleTaskGP``: Matern-5/2 with the dimension-scaled priors, hyperparameters sampled by NUTS."""

    def _model_cls(self):
        from botorch.models.fully_bayesian import FullyBayesianSingleTaskGP
        return FullyBayesianSingleTaskGP


class FitFBWarp(FitFB):
    """``FullyBayesianSingleTaskGP`` with BoTorch's fully Bayesian input warping on every input."""

    def _model_kw(self):
        return dict(use_input_warping=True)


class FitSaas(_FitNUTS):
    """``SaasFullyBayesianSingleTaskGP`` (the SAAS prior), NUTS at this class's settings."""

    def _model_cls(self):
        from botorch.models.fully_bayesian import SaasFullyBayesianSingleTaskGP
        return SaasFullyBayesianSingleTaskGP


OPTIONS = dict(base=bo7.Fit, matern_dim=FitMaternDim, matern_gamma=FitMaternGamma, warp=FitWarp, fb=FitFB,
               fb_warp=FitFBWarp, saas=FitSaas)
FULLY_BAYESIAN = ("fb", "fb_warp", "saas")


def make_fit(option, name, growth=0.10, n_min=8, seed=0):
    """A model of quantity ``name`` with ``option``'s class (``OPTIONS``), at ``bo7.Fit``'s refit schedule."""
    cls = OPTIONS[option]
    return cls(name, "saas" if option in FULLY_BAYESIAN else "gp", growth, n_min, seed)


CAL_NOTE = ("log_por: FullyBayesianSingleTaskGP (Matern-5/2, BoTorch's dimension-scaled priors; hyperparameters "
            "sampled by NUTS, 128 warmup, 128 samples, thinning 8: 16 draws) in place of gpbo7's MAP SingleTaskGP; every "
            "other model gpbo7's. Chosen by next-30-day predictive checks on traced gpbo7 runs "
            "(out/twin6/checks/pilot606/calib/calib606.md)")


def use_in_arms606():
    """Step 3's verdict for ``gpbo7_cal`` (``twin/opt/arms606.py``): the fully Bayesian porosity model, ``FitFB`` on
    ``log_por`` alone, the one option that beat gpbo7's model on the next 30 days' rows window by window: better log
    predictive density at 13 of 14 paired windows with 10 or more rows to come (four traced automated-lab runs; median
    gain 0.31), z sd 1.10 against 1.53, 95 % coverage 0.87 against 0.76 (pooled rows 0.90 against 0.81), and no bias
    (z mean 0.00 against +0.32). Input warping made it worse; the MAP Matern options helped on average but less
    consistently (``out/twin6/checks/pilot606/calib/calib606.md``).

    Costs a planner must carry: each porosity refit is a NUTS run (about 15-60 CPU s at 30-300 rows here, measured
    with 4+ threads on 2 cores, so inflated about 2x), and with one fully Bayesian model in gpbo7's ``ModelListGP`` the
    list is an ensemble: ``Acq`` scores 8 candidates at a time and every evaluation carries the 16 draws, about 7 times
    the CPU of gpbo7's acquisition at round 7's day-270 point (2.19 against 0.31 s for 256 candidates; building it
    1.5 against 0.7 s). ``bo7._BO7`` charges thinking time by ``KIND``, which stays ``"gp"``, so it would under-charge
    both the NUTS fits and the acquisition unless the arm charges them itself."""
    from twin.opt import arms606
    arms606.use_cal({"log_por": FitFB}, CAL_NOTE)
