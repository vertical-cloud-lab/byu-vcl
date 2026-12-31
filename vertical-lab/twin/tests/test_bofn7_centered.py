"""PR 606, before stage 2 (2026-12-31): ``bofn7._rbf`` computes the kernel's squared distances centered, as gpytorch's
``sq_dist`` does for the GP being fitted (``bofn7.CENTERED``). Exact in algebra; these tests check that it agrees with
stage 0's formula to round-off on ordinary inputs, keeps its shapes, gives a set's kernel with itself exact ones on the
diagonal, keeps the digits stage 0's formula loses on inputs far from the origin, and leaves ``_GPPart`` equal to
BoTorch's own posterior. Everything is simulated."""
import numpy as np
import pytest


def _direct(A, B):
    import torch
    return torch.exp(-0.5 * ((A.unsqueeze(-2) - B.unsqueeze(-3)) ** 2).sum(-1))


@pytest.fixture
def BF(monkeypatch):
    from twin.opt import bofn7
    monkeypatch.setattr(bofn7, "CENTERED", True)
    return bofn7


def test_centered_is_the_default():
    from twin.opt import bofn7
    assert bofn7.CENTERED is True


def test_centered_agrees_with_stage0s_formula_and_keeps_shapes(BF, monkeypatch):
    import torch
    g = np.random.default_rng(0)
    X = torch.tensor(g.random((410, 9)))                                  # training rows over their lengthscales
    Zr = torch.tensor(g.random((18, 9)))                                  # a root node's candidates
    Zs = torch.tensor(g.random((64, 18, 9)))                              # a child node's, one batch a sample
    ZB = torch.tensor(g.random((64, 11, 9)))                              # a baseline's, one batch a sample
    pairs = [(Zr, X), (Zs, X), (X, ZB), (Zs, ZB), (Zr, Zr), (X, X)]
    new = [BF._rbf(a, b) for a, b in pairs]
    monkeypatch.setattr(BF, "CENTERED", False)
    old = [BF._rbf(a, b) for a, b in pairs]
    for (a, b), n, o in zip(pairs, new, old):
        assert n.shape == o.shape == _direct(a, b).shape
        assert (n - o).abs().max().item() < 1e-12
        assert (n - _direct(a, b)).abs().max().item() < 1e-12


def test_a_sets_kernel_with_itself_has_ones_on_its_diagonal(BF):
    import torch
    g = np.random.default_rng(1)
    for X in (torch.tensor(g.random((50, 6)) * 40.0 + 3.0), torch.tensor(g.random((8, 30, 6)) * 40.0)):
        K = BF._rbf(X, X)
        assert torch.equal(K.diagonal(dim1=-2, dim2=-1), torch.ones(K.shape[:-1], dtype=K.dtype))


def test_centered_keeps_the_digits_far_from_the_origin(BF, monkeypatch):
    """Rows a unit apart but 1e7 from the origin, as a column stretched by a narrow range puts them: stage 0's formula
    loses about 0.01 of each squared distance (|a|^2 is 1e14, whose last bit is 0.016), which no CPU's kernels can
    avoid; centered, the distances are exact to round-off."""
    import torch
    g = np.random.default_rng(2)
    A = torch.tensor(np.column_stack([g.random((30, 4)), 1e7 + g.random(30)]))
    B = torch.tensor(np.column_stack([g.random((20, 4)), 1e7 + g.random(20)]))
    ref = _direct(A, B)
    assert (BF._rbf(A, B) - ref).abs().max().item() < 1e-12
    monkeypatch.setattr(BF, "CENTERED", False)
    assert (BF._rbf(A, B) - ref).abs().max().item() > 1e-4


def test_gp_part_is_botorchs_posterior_with_centered_distances(BF):
    """``_GPPart`` (bofn7's explicit posterior) against the fitted ``SingleTaskGP``'s own, at inputs off the unit cube's
    origin, as ``test_bofn7_gp_part_matches_botorch`` checks it on fresh fits."""
    import torch
    g = np.random.default_rng(3)
    n, nu = 60, 4
    U, por = g.random((n, nu)), g.normal(-3.0, 1.5, n)
    X = torch.tensor(np.column_stack([U, por]))
    Y = torch.tensor((U @ g.random(nu) + 0.2 * por + 0.05 * g.normal(size=n))[:, None])
    f = BF.NodeFit("ys", nu, seed=0)
    f.update(X, Y)
    part = BF._GPPart(f.model)
    Z = torch.tensor(np.column_stack([g.random((16, nu)), g.normal(-3.0, 1.5, 16)]))
    f.model.eval()
    with torch.no_grad():
        p = f.model.posterior(Z)
    mu, cov = part.mean_cov(part.scaled(Z))
    assert (part.raw(mu) - p.mean.reshape(-1)).abs().max().item() < 1e-6
    var = cov.diagonal() * part.ysd ** 2
    assert (var - p.variance.reshape(-1)).abs().max().item() < 1e-6
