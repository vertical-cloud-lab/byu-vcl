"""PR 606, stage 0: fast606's ``rows`` cut (twin/opt/fast606.py) on a small qLogNEI like ``bo7.Acq``'s: a fully
Bayesian model and a MAP model in a ``ModelListGP``, the root cached, a constraint, marginalized over the MCMC draws.
The cut's values agree with BoTorch's own path to round-off; a check that finds more than round-off sends the
acquisition BoTorch's way. No twin is run. Everything is simulated."""
import sys
import warnings
from pathlib import Path

VL = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(VL))

import pytest  # noqa: E402
import torch  # noqa: E402

from twin.opt import fast606  # noqa: E402

warnings.simplefilter("ignore")


def _models(seed=0, n=24, d=3, draws=4):
    from botorch.models import ModelListGP, SingleTaskGP
    from botorch.models.fully_bayesian import FullyBayesianSingleTaskGP
    g = torch.Generator().manual_seed(seed)
    X = torch.rand(n, d, generator=g, dtype=torch.double)
    y1 = X.sin().sum(-1, keepdim=True) + 0.05 * torch.randn(n, 1, generator=g, dtype=torch.double)
    y2 = X.cos().prod(-1, keepdim=True) + 0.05 * torch.randn(n, 1, generator=g, dtype=torch.double)
    fb = FullyBayesianSingleTaskGP(X, y1)
    fb.load_mcmc_samples(dict(lengthscale=0.3 + torch.rand(draws, 1, d, generator=g, dtype=torch.double),
                              outputscale=1.0 + torch.rand(draws, generator=g, dtype=torch.double),
                              mean=0.1 * torch.randn(draws, generator=g, dtype=torch.double),
                              noise=1e-3 + 1e-2 * torch.rand(draws, generator=g, dtype=torch.double)))
    mp = SingleTaskGP(X, y2)
    return ModelListGP(fb, mp).eval(), X


def _acq(model, X):
    from botorch.acquisition.logei import qLogNoisyExpectedImprovement
    from botorch.acquisition.objective import GenericMCObjective
    from botorch.posteriors.fully_bayesian import MCMC_DIM
    from botorch.sampling.normal import SobolQMCNormalSampler
    return qLogNoisyExpectedImprovement(
        model=model, X_baseline=X[:12], sampler=SobolQMCNormalSampler(torch.Size([64]), seed=0),
        objective=GenericMCObjective(lambda Z, X=None: Z[..., 0]), constraints=[lambda Z: Z[..., 1] - 0.5],
        prune_baseline=False, cache_root=True, marginalize_dim=MCMC_DIM)


@pytest.fixture
def rows():
    fast606.install(["rows"])
    for k in ("fast", "mismatch", "fallback"):
        fast606.STATS[k] = 0
    yield
    fast606.uninstall()


def test_rows_agree_with_botorch(rows):
    model, X = _models()
    Xc = torch.rand(10, 1, 3, generator=torch.Generator().manual_seed(1), dtype=torch.double)
    with torch.no_grad():
        v0 = _acq(model, X)(Xc)                       # BoTorch's own path (``_fast606`` unset)
        a = _acq(model, X)
        a._fast606 = True
        v1 = a(Xc)
        v2 = a(Xc[:4])                                # a later call, other candidates in the call
    assert fast606.STATS["fast"] == 2 and fast606.STATS["mismatch"] == 0 and fast606.STATS["fallback"] == 0
    assert torch.allclose(v1, v0, rtol=1e-10, atol=1e-10)
    assert torch.allclose(v2, v0[:4], rtol=1e-10, atol=1e-10)


def test_a_mismatch_goes_botorchs_way(rows, monkeypatch):
    model, X = _models(seed=2)
    Xc = torch.rand(6, 1, 3, generator=torch.Generator().manual_seed(3), dtype=torch.double)
    orig = fast606._model_rows

    def off(*a, **kw):                                # a model the rows would get wrong
        mu, cxb, cxx, fb = orig(*a, **kw)
        return mu + 1e-3, cxb, cxx, fb

    monkeypatch.setattr(fast606, "_model_rows", off)
    with torch.no_grad():
        v0 = _acq(model, X)(Xc)
        a = _acq(model, X)
        a._fast606 = True
        v1 = a(Xc)
        v2 = a(Xc)
    assert fast606.STATS["mismatch"] == 1 and a._fast606 is False
    assert torch.allclose(v1, v0, rtol=1e-12, atol=1e-12) and torch.equal(v1, v2)


def _maps(seed=0, n=24, d=3):
    from botorch.models import ModelListGP, SingleTaskGP
    g = torch.Generator().manual_seed(seed)
    X = torch.rand(n, d, generator=g, dtype=torch.double)
    y1 = X.sin().sum(-1, keepdim=True) + 0.05 * torch.randn(n, 1, generator=g, dtype=torch.double)
    y2 = X.cos().prod(-1, keepdim=True) + 0.05 * torch.randn(n, 1, generator=g, dtype=torch.double)
    return ModelListGP(SingleTaskGP(X, y1), SingleTaskGP(X, y2)).eval(), X


def _acq_map(model, X):
    """``bo7.Acq``'s qLogNEI on a list of MAP models: no draw dimension to marginalize."""
    from botorch.acquisition.logei import qLogNoisyExpectedImprovement
    from botorch.acquisition.objective import GenericMCObjective
    from botorch.sampling.normal import SobolQMCNormalSampler
    return qLogNoisyExpectedImprovement(
        model=model, X_baseline=X[:12], sampler=SobolQMCNormalSampler(torch.Size([64]), seed=0),
        objective=GenericMCObjective(lambda Z, X=None: Z[..., 0]), constraints=[lambda Z: Z[..., 1] - 0.5],
        prune_baseline=False, cache_root=True)


def test_rows_agree_with_botorch_on_map_lists(rows):
    """Five years (2027-01-01): the cut on a list of MAP models (gpbo7, gpbo7_score), whose ``baseline_L`` has no draw
    dimension, agrees with BoTorch's own path to round-off, at one and at several candidates a call."""
    model, X = _maps(seed=4)
    Xc = torch.rand(10, 1, 3, generator=torch.Generator().manual_seed(5), dtype=torch.double)
    with torch.no_grad():
        v0 = _acq_map(model, X)(Xc)
        a = _acq_map(model, X)
        a._fast606 = True
        v1 = a(Xc)
        v2 = a(Xc[3:4])
    assert fast606.STATS["fast"] == 2 and fast606.STATS["mismatch"] == 0 and fast606.STATS["fallback"] == 0
    assert v1.shape == v0.shape
    assert torch.allclose(v1, v0, rtol=1e-10, atol=1e-10)
    assert torch.allclose(v2, v0[3:4], rtol=1e-10, atol=1e-10)


def test_engages_follows_map_lists(monkeypatch):
    model, X = _models()
    maps, Xm = _maps()
    for flag in (False, True):
        monkeypatch.setattr(fast606, "MAP_LISTS", flag)
        assert fast606.engages(_acq(model, X))
        assert fast606.engages(_acq_map(maps, Xm)) is flag


def test_map_only_lists_stay_on_botorchs_path():
    """Stage 0's cut check (2026-12-31): a list of MAP models alone (gpbo7, gpbo7_score) is not given the cut, which
    raised on every one of their calls and fell back at 8 candidates a call; a list with a fully Bayesian model is."""
    from botorch.models import ModelListGP, SingleTaskGP
    model, X = _models()
    assert fast606.has_ensemble(_acq(model, X))
    Y = X.sin().sum(-1, keepdim=True)
    maps = ModelListGP(SingleTaskGP(X, Y), SingleTaskGP(X, -Y)).eval()
    assert not fast606.has_ensemble(_acq(maps, X))


@pytest.mark.parametrize("map_lists", [False, True])
def test_install_gives_the_cut_to_ensembles_only(monkeypatch, map_lists):
    """The wiring itself (the independent review, 2026-12-31: no test built ``bo7.Acq`` with the cut installed). With
    ``rows`` and ``chunk`` installed, an acquisition on MAP models alone keeps BoTorch's path and its 256 a call unless
    ``MAP_LISTS`` (five years, 2027-01-01), when it gets the cut and keeps its 256 a call; one with a fully Bayesian
    model in the list gets the cut and ``CHUNK`` a call either way."""
    import numpy as np
    from botorch.acquisition.logei import qLogNoisyExpectedImprovement as QN
    from botorch.models import SingleTaskGP
    from botorch.models.fully_bayesian import FullyBayesianSingleTaskGP
    from twin import spaces as SP
    from twin.opt import acqopt as AO
    from twin.opt import bo7
    monkeypatch.setattr(bo7.Acq, "__init__", bo7.Acq.__init__)                  # put back after the test
    monkeypatch.setattr(QN, "_get_samples_and_objectives", QN._get_samples_and_objectives)
    monkeypatch.setattr(fast606, "MAP_LISTS", map_lists)
    fast606.install(["rows", "chunk"])
    dom = AO.Domain(SP.SPACES["onr_cu"])
    g = torch.Generator().manual_seed(0)
    X = torch.rand(8, dom.d, dtype=torch.double, generator=g)
    maps = {k: SingleTaskGP(X, torch.rand(8, 1, dtype=torch.double, generator=g)).eval() for k in bo7.CU_OUT}
    args = (X[:2].numpy(), np.zeros((0, dom.d)), bo7.MadeModel([0]), None, dom)
    a = bo7.Acq("onr_cu", maps, *args, mc=4)
    assert getattr(a.acqf, "_fast606", False) is map_lists and a.chunk == 256
    k0 = list(bo7.CU_OUT)[0]
    fb = FullyBayesianSingleTaskGP(X, torch.rand(8, 1, dtype=torch.double, generator=g))
    draws = 4
    fb.load_mcmc_samples(dict(lengthscale=0.3 + torch.rand(draws, 1, dom.d, generator=g, dtype=torch.double),
                              outputscale=1.0 + torch.rand(draws, generator=g, dtype=torch.double),
                              mean=0.1 * torch.randn(draws, generator=g, dtype=torch.double),
                              noise=1e-3 + 1e-2 * torch.rand(draws, generator=g, dtype=torch.double)))
    b = bo7.Acq("onr_cu", dict(maps, **{k0: fb.eval()}), *args, mc=4)
    assert b.acqf._fast606 is True and b.chunk == fast606.CHUNK


def test_rows_agree_with_botorch_on_a_one_model_list(rows):
    """The review of 2027-01-01 (finding 5): ``gpbo7_score``'s list holds one MAP model, whose ``baseline_L`` BoTorch
    gives as (n, n), with neither a draw nor a model dimension. The cut must take it (no fallback to BoTorch's path
    at 8 candidates a chunk) and agree with BoTorch's own path to round-off."""
    from botorch.acquisition.logei import qLogNoisyExpectedImprovement
    from botorch.acquisition.objective import GenericMCObjective
    from botorch.models import ModelListGP, SingleTaskGP
    from botorch.sampling.normal import SobolQMCNormalSampler
    g = torch.Generator().manual_seed(7)
    X = torch.rand(24, 3, generator=g, dtype=torch.double)
    y = X.sin().sum(-1, keepdim=True) + 0.05 * torch.randn(24, 1, generator=g, dtype=torch.double)
    model = ModelListGP(SingleTaskGP(X, y)).eval()

    def acq():
        return qLogNoisyExpectedImprovement(
            model=model, X_baseline=X[:12], sampler=SobolQMCNormalSampler(torch.Size([64]), seed=0),
            objective=GenericMCObjective(lambda Z, X=None: Z[..., 0]), prune_baseline=False, cache_root=True)
    Xc = torch.rand(10, 1, 3, generator=torch.Generator().manual_seed(8), dtype=torch.double)
    with torch.no_grad():
        v0 = acq()(Xc)
        a = acq()
        assert a._baseline_L.dim() == 2
        a._fast606 = True
        v1 = a(Xc)
        v2 = a(Xc[3:4])
    assert fast606.STATS["fast"] == 2 and fast606.STATS["mismatch"] == 0 and fast606.STATS["fallback"] == 0
    assert v1.shape == v0.shape
    assert torch.allclose(v1, v0, rtol=1e-10, atol=1e-10)
    assert torch.allclose(v2, v0[3:4], rtol=1e-10, atol=1e-10)
