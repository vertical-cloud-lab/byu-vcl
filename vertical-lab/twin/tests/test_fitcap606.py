"""PR 606, five years (2027-01-01): fitcap606's labeled approximation ``fit_max=M`` (twin/opt/fitcap606.py). At or
under ``M`` rows a fit is BoTorch's own, bit for bit; over it, the hyperparameters are those of the same fit on a keyed
subset of ``M`` rows in the model's own units, and the model keeps every row. No twin is run. Everything is
simulated."""
import copy
import sys
import warnings
from pathlib import Path

VL = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(VL))

import pytest  # noqa: E402
import torch  # noqa: E402

from twin.opt import fitcap606  # noqa: E402

warnings.simplefilter("ignore")


def _data(n, d=3, seed=0):
    g = torch.Generator().manual_seed(seed)
    X = torch.rand(n, d, generator=g, dtype=torch.double)
    Y = (X.sin().sum(-1, keepdim=True) + 0.1 * torch.randn(n, 1, generator=g, dtype=torch.double))
    return X, Y


def _map(X, Y, fixed=False):
    from botorch.models import SingleTaskGP
    from botorch.models.transforms import Normalize, Standardize
    kw = dict(train_Yvar=torch.full_like(Y, 0.01)) if fixed else {}
    return SingleTaskGP(X, Y, input_transform=Normalize(X.shape[1]), outcome_transform=Standardize(1), **kw)


def _fit(m):
    import botorch.fit as BF
    from gpytorch.mlls import ExactMarginalLogLikelihood
    torch.manual_seed(0)
    BF.fit_gpytorch_mll(ExactMarginalLogLikelihood(m.likelihood, m))
    return m


@pytest.fixture
def cap():
    for k in fitcap606.STATS:
        fitcap606.STATS[k] = 0
    yield fitcap606
    fitcap606.uninstall()


def _params(m):
    return {k: v.detach().clone() for k, v in m.named_parameters()}


def test_off_and_under_the_cap_is_botorchs_fit(cap):
    X, Y = _data(30)
    ref = _params(_fit(_map(X, Y)))
    cap.install(30)
    got = _params(_fit(_map(X, Y)))
    assert cap.STATS["map_full"] >= 1 and cap.STATS["map_capped"] == 0
    assert all(torch.equal(ref[k], got[k]) for k in ref)


@pytest.mark.parametrize("fixed", [False, True])
def test_over_the_cap_fits_the_subset_and_keeps_every_row(cap, fixed):
    X, Y = _data(60, seed=1)
    m_full = _map(X, Y, fixed)
    # the reference: the same model's copy on the keyed subset, in the model's own units, fitted by BoTorch
    m_full.train()
    idx = torch.as_tensor(fitcap606.subset(60, 25, fitcap606._key(m_full.train_targets)))
    ref = copy.deepcopy(m_full)
    ref.set_train_data(inputs=(ref.train_inputs[0][idx],), targets=ref.train_targets[idx], strict=False)
    if fixed:
        ref.likelihood.noise_covar.noise = ref.likelihood.noise_covar.noise[..., idx]
    ref = _params(_fit(ref))
    cap.install(25)
    m = _fit(_map(X, Y, fixed))
    assert cap.STATS["map_capped"] == 1
    got = _params(m)
    assert all(torch.equal(ref[k], got[k]) for k in ref)
    assert m.train_targets.shape[-1] == 60                     # every row kept
    if fixed:
        assert m.likelihood.noise_covar.noise.shape[-1] == 60
    with torch.no_grad():
        p = m.posterior(X[:5])
    assert torch.isfinite(p.mean).all()


def test_subset_is_keyed_on_the_data():
    a = fitcap606.subset(100, 10, b"abc")
    assert (a == fitcap606.subset(100, 10, b"abc")).all()
    assert not (a == fitcap606.subset(100, 10, b"abd")).all()
    assert len(set(a.tolist())) == 10 and (a[:-1] < a[1:]).all()


def test_nuts_over_the_cap(cap):
    pytest.importorskip("numpyro")
    import botorch.fit as BF
    from botorch.models.fully_bayesian import FullyBayesianSingleTaskGP
    from botorch.models.transforms import Normalize, Standardize
    X, Y = _data(40, seed=2)
    cap.install(20)
    m = FullyBayesianSingleTaskGP(X, Y, input_transform=Normalize(3), outcome_transform=Standardize(1))
    BF.fit_fully_bayesian_model_nuts(m, warmup_steps=16, num_samples=16, thinning=4, disable_progbar=True, seed=3)
    assert cap.STATS["nuts_capped"] == 1
    assert m.pyro_model.train_Y.shape[-2] == 40                # every row kept
    with torch.no_grad():
        p = m.posterior(X[:5])
    assert p.mean.shape[0] == 4 and torch.isfinite(p.mean).all()
