"""Compatibility shims: the authors' pKGFN code (pinned to BoTorch 0.8.4, GPyTorch 1.10) on the twin's BoTorch 0.18.1.

Applied by ``install()`` before the vendored modules are imported, by monkeypatching BoTorch's namespace, never by
editing the authors' files. Each shim restores one 0.8.4 name or contract the vendored code uses, with BoTorch
0.18.1's own replacement for it:

1. ``botorch.fit_gpytorch_model`` (removed): ``botorch.fit.fit_gpytorch_mll``, which 0.8.4's ``fit_gpytorch_model``
   already called (it was a deprecated alias). The authors' ``fit_gp_network`` calls it.
2. ``botorch.models.FixedNoiseGP`` (removed): ``SingleTaskGP`` with ``train_Yvar``, BoTorch's stated replacement.
   Only the authors' ``noisy=False`` branch of ``initialize_GP`` uses it; the twin's adapter uses ``noisy=True``
   (``SingleTaskGP`` with a fitted noise level), so the name only has to import.
3. ``botorch.utils.gp_sampling.get_gp_samples`` (removed with the module): one deterministic sample path of a GP,
   drawn by BoTorch's pathwise (Matheron) sampler, ``botorch.sampling.pathwise.get_matheron_path_model``. 0.8.4 drew
   it from 1,024 random Fourier features; the path here is a decoupled sample (random features for the prior and an
   exact pathwise update), the same posterior in law. The authors' Thompson sampler (``tsfn.ThompsonSamplingFN``) uses
   only ``.posterior(X).mean`` of a single path (``n_samples=1``).
4. ``condition_on_observations``'s input contract changed: 0.8.4 took inputs already passed through the model's input
   transform (so the authors' ``GaussianProcessNetwork.condition_on_observations`` calls ``transform_inputs`` first),
   0.18.1 applies the transform itself, so their call would normalize twice and every fantasy model would be
   conditioned at the wrong points, silently. The shim gives the vendored module a ``SingleTaskGP`` subclass
   (``SingleTaskGP084``) whose ``condition_on_observations`` maps such inputs back through ``untransform`` before
   0.18.1's method transforms them again (round-off only). Their ``initialize_GP`` builds its GPs from the name
   ``SingleTaskGP`` in their module, so every node GP and fantasy model gets it.
5. ``GPyTorchPosterior.rsample(sample_shape, base_samples)`` (0.8.4) no longer takes base samples; 0.18.1 has
   ``rsample_from_base_samples`` instead, and the authors' ``MultivariateNormalNetwork.rsample_from_base_samples``
   calls the old form at every node. ``SingleTaskGP084.posterior`` returns its posterior as ``GPyTorchPosterior084``,
   whose ``rsample`` takes ``base_samples`` again and does what 0.8.4 did with them (expand them to the posterior's
   shape, drop the single output's dimension, draw with them). Only the vendored network's node GPs get it; any other
   BoTorch model in the process is untouched.
6. ``partial_kgfn.test_functions.manufacter_gp`` (one of the authors' test problems) is a stand-in module:
   ``decoupled_gp_network`` imports ``ManufacturingGPNetwork`` only for an ``isinstance`` check (that problem's
   modified lengthscale prior), and the real module draws GP samples at import with 0.8.4's kernel layout
   (``covar_module.base_kernel``), which 0.18.1's default GP does not have. The twin's problem is never one, so the
   check is False either way.

Everything is simulated.
"""
from __future__ import annotations

import sys
import types

SHIMS = (
    "botorch.fit_gpytorch_model -> botorch.fit.fit_gpytorch_mll",
    "botorch.models.FixedNoiseGP -> SingleTaskGP(train_Yvar=...)",
    "botorch.utils.gp_sampling.get_gp_samples -> botorch.sampling.pathwise.get_matheron_path_model (one path)",
    "decoupled_gp_network.SingleTaskGP -> SingleTaskGP084 (condition_on_observations takes transformed inputs, as in "
    "0.8.4)",
    "GPyTorchPosterior.rsample(sample_shape, base_samples) -> GPyTorchPosterior084 (0.8.4's base-samples form) on the "
    "node GPs' posteriors",
    "partial_kgfn.test_functions.manufacter_gp -> stand-in module (ManufacturingGPNetwork for an isinstance check)",
)

_DONE = False


def _fit_gpytorch_model(mll, optimizer=None, **kwargs):
    """0.8.4's ``fit_gpytorch_model(mll)``: fits in place and returns the mll (``fit_gpytorch_mll`` at its defaults)."""
    from botorch.fit import fit_gpytorch_mll
    fit_gpytorch_mll(mll)
    return mll


def _fixed_noise_gp(train_X, train_Y, train_Yvar, outcome_transform=None, input_transform=None, **kwargs):
    from botorch.models import SingleTaskGP
    return SingleTaskGP(train_X=train_X, train_Y=train_Y, train_Yvar=train_Yvar, outcome_transform=outcome_transform,
                        input_transform=input_transform, **kwargs)


def _get_gp_samples(model, num_outputs, n_samples, num_rff_features=512):
    """One sample path (``n_samples=1``) as a deterministic model; more as a batch of paths."""
    import torch
    from botorch.sampling.pathwise import get_matheron_path_model
    if num_outputs != 1:
        raise NotImplementedError("the vendored code draws single-output paths only")
    if int(n_samples) == 1:
        return get_matheron_path_model(model)
    return get_matheron_path_model(model, sample_shape=torch.Size([int(n_samples)]))


def _single_task_gp_084():
    import torch
    from botorch.models import SingleTaskGP
    from botorch.posteriors.gpytorch import GPyTorchPosterior

    class GPyTorchPosterior084(GPyTorchPosterior):
        """0.8.4's ``rsample(sample_shape, base_samples)`` (shim 5 of ``compat``)."""

        def rsample(self, sample_shape=None, base_samples=None):
            if base_samples is None:
                return super().rsample(sample_shape=sample_shape)
            sample_shape = torch.Size([1]) if sample_shape is None else torch.Size(sample_shape)
            if base_samples.shape[: len(sample_shape)] != sample_shape:
                raise RuntimeError("sample_shape disagrees with shape of base_samples.")
            base_samples = base_samples.expand(self._extended_shape(sample_shape))      # as 0.8.4
            if not self._is_mt:
                base_samples = base_samples.squeeze(-1)                                    # as 0.8.4
            return self.rsample_from_base_samples(sample_shape=sample_shape, base_samples=base_samples)

    class SingleTaskGP084(SingleTaskGP):
        """``SingleTaskGP`` with BoTorch 0.8.4's contracts for ``condition_on_observations`` (X already
        input-transformed, shim 4) and ``posterior(...).rsample(sample_shape, base_samples)`` (shim 5)."""

        def condition_on_observations(self, X, Y, noise=None, **kwargs):
            tf = getattr(self, "input_transform", None)
            if tf is not None:
                X = tf.untransform(X)
            return super().condition_on_observations(X=X, Y=Y, noise=noise, **kwargs)

        def posterior(self, *args, **kwargs):
            p = super().posterior(*args, **kwargs)
            if type(p) is GPyTorchPosterior:
                p.__class__ = GPyTorchPosterior084
            return p

    return SingleTaskGP084


def install():
    """Apply shims 1-3 (BoTorch's namespace). Shim 6 is ``stand_in_test_functions``, shims 4 and 5
    ``patch_vendored`` (after the vendored modules are imported). Idempotent."""
    global _DONE
    if _DONE:
        return
    import botorch
    import botorch.models
    if not hasattr(botorch, "fit_gpytorch_model"):
        botorch.fit_gpytorch_model = _fit_gpytorch_model
    if not hasattr(botorch.models, "FixedNoiseGP"):
        botorch.models.FixedNoiseGP = _fixed_noise_gp
    if "botorch.utils.gp_sampling" not in sys.modules:
        try:
            import botorch.utils.gp_sampling  # noqa: F401 (an older BoTorch still has it)
        except ImportError:
            m = types.ModuleType("botorch.utils.gp_sampling")
            m.get_gp_samples = _get_gp_samples
            m.__doc__ = "compat shim 3: get_gp_samples on BoTorch's pathwise sampler"
            sys.modules["botorch.utils.gp_sampling"] = m
            import botorch.utils
            botorch.utils.gp_sampling = m
    _DONE = True


def stand_in_test_functions():
    """Shim 6: the stand-in ``partial_kgfn.test_functions`` package and its ``manufacter_gp`` module."""
    if "partial_kgfn.test_functions.manufacter_gp" in sys.modules:
        return
    pkg = types.ModuleType("partial_kgfn.test_functions")
    pkg.__path__ = []
    pkg.__doc__ = "compat shim 6: stand-in (the authors' test problems are not vendored)"
    mod = types.ModuleType("partial_kgfn.test_functions.manufacter_gp")

    class ManufacturingGPNetwork:  # never instantiated: only ``isinstance(problem, ManufacturingGPNetwork)`` uses it
        pass

    mod.ManufacturingGPNetwork = ManufacturingGPNetwork
    pkg.manufacter_gp = mod
    sys.modules["partial_kgfn.test_functions"] = pkg
    sys.modules["partial_kgfn.test_functions.manufacter_gp"] = mod


def patch_vendored(dgn_module):
    """Shims 4 and 5, on the imported ``partial_kgfn.models.decoupled_gp_network``."""
    if getattr(dgn_module, "_compat_stgp", False):
        return
    dgn_module.SingleTaskGP = _single_task_gp_084()
    dgn_module._compat_stgp = True
