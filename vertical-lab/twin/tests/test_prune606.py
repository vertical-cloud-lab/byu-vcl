"""PR 606, five years (2027-01-01): prune606's pruning (twin/opt/prune606.py) keeps the same points as BoTorch's own
``prune_inferior_points``, from the same random state, on lists like ``bo7.Acq``'s: MAP models alone, and a fully
Bayesian model with MAP models and the build-scatter constraints; with the samples in one slice and in many. No twin is
run. Everything is simulated."""
import sys
import warnings
from pathlib import Path

VL = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(VL))

import pytest  # noqa: E402
import torch  # noqa: E402

from twin.opt import prune606  # noqa: E402

warnings.simplefilter("ignore")


def _data(seed, n=30, d=3):
    g = torch.Generator().manual_seed(seed)
    X = torch.rand(n, d, generator=g, dtype=torch.double)
    ys = (X.sin().sum(-1, keepdim=True) + 0.05 * torch.randn(n, 1, generator=g, dtype=torch.double))
    por = (X.cos().prod(-1, keepdim=True) - 1.2 + 0.05 * torch.randn(n, 1, generator=g, dtype=torch.double))
    return X, ys, por, g


def _lists(seed, fb):
    from botorch.models import ModelListGP, SingleTaskGP
    from botorch.models.fully_bayesian import FullyBayesianSingleTaskGP
    from botorch.models.transforms.outcome import Standardize
    X, ys, por, g = _data(seed)
    m_ys = SingleTaskGP(X, ys, outcome_transform=Standardize(1))
    if fb:
        draws = 4
        m_por = FullyBayesianSingleTaskGP(X, por, outcome_transform=Standardize(1))
        m_por.load_mcmc_samples(dict(
            lengthscale=0.3 + torch.rand(draws, 1, X.shape[1], generator=g, dtype=torch.double),
            outputscale=1.0 + torch.rand(draws, generator=g, dtype=torch.double),
            mean=0.1 * torch.randn(draws, generator=g, dtype=torch.double),
            noise=1e-3 + 1e-2 * torch.rand(draws, generator=g, dtype=torch.double)))
    else:
        m_por = SingleTaskGP(X, por, outcome_transform=Standardize(1))
    return ModelListGP(m_ys, m_por).eval(), X


def _obj_cons(fb, scatter):
    from botorch.acquisition.objective import GenericMCObjective
    from twin.opt import noisefix606 as NF
    obj = GenericMCObjective(lambda Z, X=None: Z[..., 0] * (1.0 + X[..., 0]) if X is not None else Z[..., 0])
    if scatter:
        var = torch.full((4,), 0.01, dtype=torch.double) if fb else 0.01
        cons = [NF.BuildScatter(1, -0.5, var, seed=7)]
    else:
        cons = [lambda Z: Z[..., 1] + 0.5]
    return obj, cons


@pytest.mark.parametrize("fb", [False, True])
@pytest.mark.parametrize("scatter", [False, True])
@pytest.mark.parametrize("slice_bytes", [256 << 20, 20_000])
def test_same_points_as_botorch(fb, scatter, slice_bytes, monkeypatch):
    from botorch.acquisition.utils import prune_inferior_points
    from botorch.posteriors.fully_bayesian import MCMC_DIM
    monkeypatch.setattr(prune606, "SLICE_BYTES", slice_bytes)
    model, X = _lists(3, fb)
    obj, cons = _obj_cons(fb, scatter)
    md = MCMC_DIM if fb else None
    for seed in range(3):
        torch.manual_seed(seed)
        ref = prune_inferior_points(model=model, X=X, objective=obj, constraints=cons, marginalize_dim=md)
        after_ref = torch.rand(3)
        torch.manual_seed(seed)
        out = prune606.prune_lean(model, X, objective=obj, constraints=cons, marginalize_dim=md)
        after_out = torch.rand(3)
        assert out is not None and torch.equal(out, ref)
        assert torch.equal(after_ref, after_out)         # the random stream is where BoTorch leaves it
        assert 1 <= len(out) < len(X)


def test_install_serves_bo7_acq_only(monkeypatch):
    import botorch.acquisition.logei as LE
    import botorch.acquisition.utils as BU
    from twin.opt import bo7
    monkeypatch.setattr(BU, "prune_inferior_points", BU.prune_inferior_points)
    monkeypatch.setattr(LE, "prune_inferior_points", LE.prune_inferior_points)
    monkeypatch.setattr(bo7.Acq, "__init__", bo7.Acq.__init__)
    prune606.install()
    try:
        for k in prune606.STATS:
            prune606.STATS[k] = 0
        model, X = _lists(5, True)
        obj, cons = _obj_cons(True, True)
        from botorch.posteriors.fully_bayesian import MCMC_DIM
        BU.prune_inferior_points(model=model, X=X, objective=obj, constraints=cons, marginalize_dim=MCMC_DIM)
        assert prune606.STATS["lean"] == 0                # outside bo7.Acq: BoTorch's own
        prune606._STATE["inside"] += 1
        try:
            BU.prune_inferior_points(model=model, X=X, objective=obj, constraints=cons, marginalize_dim=MCMC_DIM)
        finally:
            prune606._STATE["inside"] -= 1
        assert prune606.STATS["lean"] == 1 and prune606.STATS["checked"] == 1 and prune606.STATS["differ"] == 0
        # past the first checks, every CHECK_EVERY-th prune is checked too (the review of 2027-01-01, finding 9)
        monkeypatch.setattr(prune606, "CHECK_FIRST", 0)
        monkeypatch.setattr(prune606, "CHECK_EVERY", 3)
        prune606._STATE["inside"] += 1
        try:
            for _ in range(4):                            # prunes 2-5 of the process: the 3rd is checked
                BU.prune_inferior_points(model=model, X=X, objective=obj, constraints=cons, marginalize_dim=MCMC_DIM)
        finally:
            prune606._STATE["inside"] -= 1
        assert prune606.STATS["lean"] == 5 and prune606.STATS["checked"] == 2 and prune606.STATS["differ"] == 0
        monkeypatch.setattr(prune606, "CHECK_LATE_MAX_N", 2)
        prune606._STATE["inside"] += 1
        try:
            BU.prune_inferior_points(model=model, X=X, objective=obj, constraints=cons, marginalize_dim=MCMC_DIM)
        finally:
            prune606._STATE["inside"] -= 1
        assert prune606.STATS["lean"] == 6 and prune606.STATS["checked"] == 2   # the 6th: too many points
    finally:
        prune606.uninstall()


def test_a_check_never_ends_a_run(monkeypatch):
    """The second review of 2027-01-01: a check's own BoTorch prune can run out of memory. It is counted, the lean
    result stands and torch's random state is put back; a late check runs only with memory headroom."""
    import resource
    import torch
    import botorch.acquisition.logei as LE
    import botorch.acquisition.utils as BU
    from botorch.posteriors.fully_bayesian import MCMC_DIM
    from twin.opt import bo7

    def boom(*a, **kw):
        raise RuntimeError("DefaultCPUAllocator: can't allocate memory")
    monkeypatch.setattr(BU, "prune_inferior_points", boom)
    monkeypatch.setattr(LE, "prune_inferior_points", LE.prune_inferior_points)
    monkeypatch.setattr(bo7.Acq, "__init__", bo7.Acq.__init__)
    prune606.install()
    try:
        for k in prune606.STATS:
            prune606.STATS[k] = 0
        model, X = _lists(5, True)
        obj, cons = _obj_cons(True, True)
        prune606._STATE["inside"] += 1
        try:
            torch.manual_seed(3)
            out = BU.prune_inferior_points(model=model, X=X, objective=obj, constraints=cons, marginalize_dim=MCMC_DIM)
            after = torch.rand(1)
            torch.manual_seed(3)
            ref = prune606.prune_lean(model, X, objective=obj, constraints=cons, num_samples=2048,
                                      marginalize_dim=MCMC_DIM)
            assert torch.equal(out, ref) and torch.equal(after, torch.rand(1))
        finally:
            prune606._STATE["inside"] -= 1
        assert prune606.STATS["check_failed"] == 1 and prune606.STATS["checked"] == 0 and not prune606._STATE["off"]
    finally:
        prune606.uninstall()
        prune606._STATE["off"] = False
    vm = [int(x.split()[1]) * 1024 for x in open("/proc/self/status") if x.startswith("VmSize:")][0]
    lim = vm + 10 ** 9                                    # 1 GB left: too little for 1,000 points, enough for 100
    monkeypatch.setattr(resource, "getrlimit", lambda r: (lim, lim))
    assert not prune606._headroom(1000) and prune606._headroom(100)
    monkeypatch.setattr(resource, "getrlimit", lambda r: (resource.RLIM_INFINITY, resource.RLIM_INFINITY))
    assert prune606._headroom(1000)


@pytest.mark.parametrize("fb", [False, True])
@pytest.mark.parametrize("slice_bytes", [256 << 20, 20_000])
def test_same_samples_as_botorch(fb, slice_bytes, monkeypatch):
    """The samples themselves, not only the points kept (which are robust to small differences): the objective sees
    BoTorch's samples to round-off, slice by slice."""
    from botorch.acquisition.objective import GenericMCObjective
    from botorch.acquisition.utils import prune_inferior_points
    from botorch.posteriors.fully_bayesian import MCMC_DIM
    monkeypatch.setattr(prune606, "SLICE_BYTES", slice_bytes)
    model, X = _lists(4, fb)
    seen = {"ref": [], "out": []}
    key = {"k": "ref"}

    def rec(Z, X=None):
        seen[key["k"]].append(Z.clone())
        return Z[..., 0]

    obj = GenericMCObjective(rec)
    cons = [lambda Z: Z[..., 1] + 0.5]
    md = MCMC_DIM if fb else None
    torch.manual_seed(1)
    prune_inferior_points(model=model, X=X, objective=obj, constraints=cons, marginalize_dim=md)
    key["k"] = "out"
    torch.manual_seed(1)
    prune606.prune_lean(model, X, objective=obj, constraints=cons, marginalize_dim=md)
    ref, out = seen["ref"][0], torch.cat(seen["out"])
    assert len(seen["out"]) >= (2 if slice_bytes < 1e6 else 1)
    assert out.shape == ref.shape
    assert float((out - ref).abs().max()) <= 1e-12 * (1.0 + float(ref.abs().max()))
