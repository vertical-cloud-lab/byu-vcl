"""Issue 557: a kernel matrix that ``np.linalg.cholesky`` refuses (twin/opt/tinygp.py ``safe_factor`` and
``safe_cholesky``, used by ``saas6.TinySAAS`` and ``tinygp.TinyGP``).

Two of the automated lab's SAASBO seeds stopped at ``LinAlgError: Matrix is not positive definite`` in
``TinySAAS._factor``. The cause: ``_k`` expands each squared distance as |a|^2 + |b|^2 - 2 a.b on the inputs divided by
the lengthscales, so with a very short lengthscale on a column whose rows share a value that isn't zero, the terms are
huge and their difference is rounding, and the matrix is indefinite though the kernel is not. These tests check that a
matrix that factors at once gives the same numbers as round 6g's code, bit for bit; that the failing condition now
factors, with the kernel BoTorch defines (direct differences); that jitter is the second resort and has a limit; and
that each retry reaches the run's row."""
from __future__ import annotations

import math
from types import SimpleNamespace

import numpy as np
import pytest

from twin.opt import tinygp as TG


# ------------------------------------------------------------------------------------------------- round 6g's code
def _k_old(X, ls, os_):
    """Round 6g's ``TinySAAS._k`` on (X, X), line for line."""
    A = np.asarray(X, float) / ls
    d2 = (A * A).sum(-1)[:, None] + (A * A).sum(-1)[None, :] - 2.0 * A @ A.T
    r = np.sqrt(np.maximum(d2, 0.0))
    s5 = math.sqrt(5.0) * r
    return os_ * (1.0 + s5 + 5.0 / 3.0 * r * r) * np.exp(-s5)


def _factor_old(g):
    """Round 6g's ``TinySAAS._factor``, line for line: the factors and the weights."""
    L, alpha = [], []
    n = len(g.X)
    for s in range(len(g.os)):
        K = g._k(g.X, g.X, s) + (g.noise[s] + 1e-8) * np.eye(n)
        Ls = np.linalg.cholesky(K)
        L.append(Ls)
        alpha.append(np.linalg.solve(Ls.T, np.linalg.solve(Ls, g.Yt - g.c[s])))
    return L, alpha


def _post_old(g, U):
    """Round 6g's ``TinySAAS._post_t``, line for line."""
    U2 = np.asarray(U, float).reshape(-1, U.shape[-1])
    mus, vs = [], []
    for s in range(len(g.os)):
        Ks = g._k(U2, g.X, s)
        mus.append(g.c[s] + Ks @ g.alpha[s])
        V = np.linalg.solve(g.L[s], Ks.T)
        vs.append(np.maximum(g.os[s] - (V * V).sum(0), 0.0))
    mu, var = np.array(mus), np.array(vs)
    m = mu.mean(0)
    return m, (var + mu ** 2).mean(0) - m ** 2


# ------------------------------------------------------------------------------------------------- data
def _data(n=40, d=6, seed=0, const=0.7, groups=10, spread=0.003):
    """Inputs in [0, 1] in tight groups, as a campaign's designs cluster near its best (so that the noiseless kernel is
    nearly singular and the noise, near its floor, is what keeps the matrix positive definite), whose last column is
    the same for every row (a setting a campaign never varies), and targets that don't depend on it."""
    r = np.random.default_rng(seed)
    X = np.clip(r.random((groups, d))[np.arange(n) % groups] + spread * r.standard_normal((n, d)), 0.0, 1.0)
    X[:, -1] = const
    y = np.sin(3 * X[:, 0]) + 0.5 * X[:, 1] ** 2 + 0.05 * r.standard_normal(n)
    return X, y


def _tinysaas(X, y, ls, os_, noise, c, node=None):
    """A ``TinySAAS`` with its draws given (no BoTorch model), as ``TinySAAS.__init__`` sets it up."""
    from twin.opt import saas6 as S
    g = object.__new__(S.TinySAAS)
    g._node = node
    g.X, g.Yt = np.asarray(X, float), (y - y.mean()) / y.std()
    g.ls, g.os = np.atleast_2d(np.asarray(ls, float)), np.asarray(os_, float).reshape(-1)
    g.noise, g.c = np.asarray(noise, float).reshape(-1), np.asarray(c, float).reshape(-1)
    g.m_ot, g.s_ot, g.ymean, g.ystd = 0.0, 1.0, float(y.mean()), float(y.std())
    g._factor()
    return g


def _draws(d, S=4, short=None, seed=3, floor=True):
    """S SAAS-like draws: a few short lengthscales, the rest long; ``short`` = (draw, value) puts that lengthscale on
    the last (constant) column of that draw, whose noise is then near the floor."""
    r = np.random.default_rng(seed)
    ls = np.exp(r.normal(1.5, 1.0, (S, d)))
    ls[:, 0], ls[:, 1] = 0.4, 0.9
    noise = 1e-4 + r.gamma(0.9, 0.1, S)
    if short is not None:
        ls[short[0], -1] = short[1]
        if floor:
            noise[short[0]] = 1.2e-4                 # near SAAS's floor (BoTorch's MIN_INFERRED_NOISE_LEVEL, 1e-4)
    return ls, r.gamma(2.0, 1 / 0.15, S), noise, r.normal(0, 0.3, S)


# ------------------------------------------------------------------------------------------------- safe_cholesky
def test_safe_cholesky_is_the_bare_call_when_it_factors():
    """A matrix that factors: ``np.linalg.cholesky``'s own factor, bit for bit, and no record."""
    r = np.random.default_rng(0)
    B = r.random((30, 30))
    K = B @ B.T + 30 * np.eye(30)
    L, rec = TG.safe_cholesky(K)
    assert rec is None and np.array_equal(L, np.linalg.cholesky(K))


def test_safe_cholesky_adds_jitter_scaled_to_the_kernel():
    """A singular matrix (rank 1) fails the bare call and factors with the first jitter, 1e-8 of its mean diagonal; the
    same matrix gives the same factor every time."""
    K = 7.0 * np.ones((12, 12))
    with pytest.raises(np.linalg.LinAlgError):
        np.linalg.cholesky(K)
    L, rec = TG.safe_cholesky(K)
    assert rec == dict(jitter=7.0 * 1e-8, jitter_rel=1e-8, tries=1)
    assert np.array_equal(L, np.linalg.cholesky(K + 7.0 * 1e-8 * np.eye(12)))
    assert np.array_equal(L, TG.safe_cholesky(K)[0])
    # one that needs the third try (a negative eigenvalue of -5e-7 of the mean diagonal)
    Q, _ = np.linalg.qr(np.random.default_rng(1).standard_normal((12, 12)))
    K2 = Q @ np.diag(np.r_[np.full(11, 1.0), -5e-7]) @ Q.T
    L2, rec2 = TG.safe_cholesky(K2)
    assert rec2["tries"] == 3 and rec2["jitter_rel"] == pytest.approx(1e-6)


def test_safe_cholesky_gives_up_with_a_clear_error():
    """Past the largest jitter (1e-6 of the mean diagonal), or with entries that aren't finite: ``NotPSD`` (a
    ``LinAlgError``), saying why."""
    K = np.diag(np.r_[np.ones(9), -1e-3])
    with pytest.raises(TG.NotPSD, match="smallest eigenvalue -0.001"):
        TG.safe_cholesky(K)
    # numpy's OpenBLAS factors a matrix of NaNs into NaNs without raising (NaN fails no comparison), as round 6g's
    # code did, so that is left alone; one that raises and holds a NaN is named as such
    K = np.diag(np.r_[-1.0, np.ones(9)])
    K[5, 5] = np.nan
    with pytest.raises(np.linalg.LinAlgError, match="1 entries that aren't finite"):
        TG.safe_cholesky(K)


def test_sqdist_is_direct():
    """``sqdist`` is the direct-difference distance, block by block, for any number of rows."""
    r = np.random.default_rng(2)
    A, B = r.random((700, 5)), r.random((3000, 5))
    D = TG.sqdist(A, B)
    assert D.shape == (700, 3000)
    assert np.array_equal(D[:3], ((A[:3, None, :] - B[None]) ** 2).sum(-1))
    assert np.allclose(D, ((A[:, None, :] - B[None]) ** 2).sum(-1), rtol=0, atol=0)


# ------------------------------------------------------------------------------------------------- TinySAAS
def test_tinysaas_unchanged_when_it_factors():
    """Draws that factor at once (including the posterior's believer copy): round 6g's factors, weights and
    predictions, bit for bit, and nothing recorded or added."""
    X, y = _data()
    nd = SimpleNamespace(n=len(y), sim_h=48.0)
    g = _tinysaas(X, y, *_draws(X.shape[1]), node=nd)
    L0, a0 = _factor_old(g)
    assert all(np.array_equal(a, b) for a, b in zip(g.L, L0)) and all(np.array_equal(a, b) for a, b in zip(g.alpha, a0))
    U = np.random.default_rng(5).random((50, X.shape[1]))
    assert all(np.array_equal(a, b) for a, b in zip(g._post_t(U), _post_old(g, U)))
    h = g.with_rows(U[:3], g.predict(U[:3])[0])
    hL, ha = _factor_old(h)
    assert all(np.array_equal(a, b) for a, b in zip(h.L, hL)) and all(np.array_equal(a, b) for a, b in zip(h.alpha, ha))
    assert all(np.array_equal(a, b) for a, b in zip(h._post_t(U), _post_old(h, U)))
    assert "_exact" not in g.__dict__ and "_exact" not in h.__dict__ and not hasattr(nd, "chol_retries")


@pytest.mark.parametrize("ls_short", [3e-6, 1e-6, 1e-7])
def test_tinysaas_short_lengthscale_on_a_constant_column(ls_short):
    """The crash's condition: one draw with a very short lengthscale on a column every row shares. Round 6g's code
    refuses the matrix; now that draw is built from direct differences, which is the kernel BoTorch defines: the
    constant column adds nothing, so the posterior is the one without that column, to rounding. The retry is kept on
    the node with the day, the rows and the jitter (none needed). The two posteriors differ only in rounding: the
    constant column's terms are zero in one and absent from the other."""
    X, y = _data()
    ls, os_, noise, c = _draws(X.shape[1], short=(2, ls_short))
    with pytest.raises(np.linalg.LinAlgError):
        np.linalg.cholesky(_k_old(X, ls[2], os_[2]) + (noise[2] + 1e-8) * np.eye(len(X)))
    nd = SimpleNamespace(n=len(y), sim_h=24.0 * 442.542)
    g = _tinysaas(X, y, ls, os_, noise, c, node=nd)
    ref = _tinysaas(X[:, :-1], y, ls[:, :-1], os_, noise, c)           # the same posterior without the column
    U = np.random.default_rng(6).random((40, X.shape[1]))
    U[:, -1] = X[0, -1]
    for a, b in zip(g.predict(U), ref.predict(U[:, :-1])):
        assert np.allclose(a, b, rtol=1e-8, atol=1e-9)
    assert g._exact == frozenset({2})
    (rec,) = nd.chol_retries
    assert rec == dict(day=442.542, n_rows=len(y), n=len(y), draw=2, kernel="direct", jitter=0.0, jitter_rel=0.0,
                       tries=0)
    # the believer copy keeps draw 2 on the direct kernel and adds no record; the original is untouched
    h = g.with_rows(U[:3], g.predict(U[:3])[0])
    ref_h = ref.with_rows(U[:3, :-1], ref.predict(U[:3, :-1])[0])
    for a, b in zip(h.predict(U), ref_h.predict(U[:, :-1])):
        assert np.allclose(a, b, rtol=1e-8, atol=1e-9)
    assert h._exact == frozenset({2}) and len(nd.chol_retries) == 1


def test_tinysaas_error_names_the_gp():
    """A draw that won't factor even from direct differences with the largest jitter stops the run with an error that
    names the GP, the day, the draw and the matrix."""
    X, y = _data(n=10)
    ls, os_, noise, c = _draws(X.shape[1], S=2)
    from twin.opt import saas6 as S
    nd = S.SaasNode(seed=0, ctx=dict(campaign="flaime_al", policy="saasbo", node="utility"))
    nd.n, nd.sim_h = 10, 24.0 * 600.708
    g = object.__new__(S.TinySAAS)
    g.__dict__.update(_node=nd, X=X, Yt=y, ls=ls, os=os_, noise=np.array([-50.0, noise[1]]), c=c)
    with pytest.raises(TG.NotPSD, match=r"saas_nuts GP \(flaime_al/saasbo/utility\), 10 rows, day 600\.708, draw 1 of "
                                        r"2: .*smallest eigenvalue"):
        g._factor()


def test_tinysaas_matches_botorch_in_the_failing_case():
    """With BoTorch's own model holding the draws, one of them the crash's condition, ``TinySAAS`` predicts what the
    node predicts, as ``test_saas6.test_tinysaas_is_the_node`` checks for draws that factor (designs spread out and the
    noise as drawn, so that both are well conditioned), and exactly what it predicts for the same draws with that
    lengthscale long, which round 6g's code factors."""
    pytest.importorskip("numpyro")
    import torch
    from twin.opt import saas6 as S
    X, y = _data(n=30, groups=30, spread=0.0)
    t = lambda a: torch.as_tensor(np.asarray(a, float), dtype=torch.double)
    U = np.random.default_rng(7).random((25, X.shape[1]))
    U[:, -1] = X[0, -1]
    out = []
    for v in (1e-7, 3.0):
        ls, os_, noise, c = _draws(X.shape[1], short=(1, v), floor=False)
        nd = S.SaasNode(seed=1)
        nd.ymean, nd.ystd = float(y.mean()), float(y.std() + 1e-6)
        m = S.saas_model(X, (y - nd.ymean) / nd.ystd)
        m.load_mcmc_samples(dict(lengthscale=t(ls), outputscale=t(os_), noise=t(noise), mean=t(c)))
        m.eval()
        nd.model, nd.n, nd.n_fit = m, len(y), len(y)
        g = S.TinySAAS(nd)
        if v < 1:
            with pytest.raises(np.linalg.LinAlgError):
                np.linalg.cholesky(_k_old(X, ls[1], os_[1]) + (noise[1] + 1e-8) * np.eye(len(X)))
            assert g._exact == frozenset({1}) and len(nd.chol_retries) == 1
        else:
            assert "_exact" not in g.__dict__ and not hasattr(nd, "chol_retries")
        m1, s1 = nd.predict(U)
        m2, s2 = g.predict(U)
        assert np.allclose(m1, m2, atol=1e-7) and np.allclose(s1, s2, atol=1e-7)
        out.append((m2, s2))
    assert np.allclose(out[0][0], out[1][0], rtol=0, atol=1e-10) and np.allclose(out[0][1], out[1][1], rtol=0, atol=1e-10)


# ------------------------------------------------------------------------------------------------- TinyGP
def _tinygp(X, y, ls, noise=1e-3, node=None):
    g = object.__new__(TG.TinyGP)
    g._node = node
    g.X, g.Yt = np.asarray(X, float), (y - y.mean()) / y.std()
    g.ls, g.noise, g.c = np.asarray(ls, float), float(noise), 0.1
    g.m_ot, g.s_ot, g.ymean, g.ystd = 0.0, 1.0, float(y.mean()), float(y.std())
    g._factor()
    return g


def test_tinygp_unchanged_and_safe():
    """``TinyGP`` (the default GP's numpy posterior: GP-BO's, and SAASBO's after its switch) has the same bare
    factorization: unchanged bit for bit when it factors, and the crash's condition handled the same way."""
    X, y = _data()
    ls = np.r_[0.4, 0.9, 2.0, 3.0, 5.0, 4.0]
    g = _tinygp(X, y, ls)
    K = np.exp(-0.5 * np.maximum((lambda A: (A * A).sum(-1)[:, None] + (A * A).sum(-1)[None, :] - 2 * A @ A.T)(
        X / ls), 0.0)) + (g.noise + 1e-8) * np.eye(len(X))
    assert np.array_equal(g.L, np.linalg.cholesky(K))
    U = np.random.default_rng(8).random((30, X.shape[1]))
    Ks = np.exp(-0.5 * np.maximum((lambda A, B: (A * A).sum(-1)[:, None] + (B * B).sum(-1)[None, :] - 2 * A @ B.T)(
        U / ls, X / ls), 0.0))
    assert np.array_equal(g._post_t(U)[0], g.c + Ks @ g.alpha) and "_exact" not in g.__dict__
    ls2 = ls.copy()
    ls2[-1] = 1e-7
    with pytest.raises(np.linalg.LinAlgError):
        np.linalg.cholesky(np.exp(-0.5 * np.maximum((lambda A: (A * A).sum(-1)[:, None] + (A * A).sum(-1)[None, :]
                                                                - 2 * A @ A.T)(X / ls2), 0.0))
                           + (g.noise + 1e-8) * np.eye(len(X)))
    nd = SimpleNamespace(n=len(y), sim_h=None)
    g2 = _tinygp(X, y, ls2, node=nd)
    U[:, -1] = X[0, -1]
    for a, b in zip(g2.predict(U), g.predict(U)):                     # the column adds nothing at any lengthscale
        assert np.allclose(a, b, rtol=1e-8, atol=1e-9)
    assert g2._exact and nd.chol_retries[0]["kernel"] == "direct" and nd.chol_retries[0]["day"] is None
    h = g2.with_rows(U[:2], g2.predict(U[:2])[0])
    c1, v1 = h.cov_with(U[2:6], U[0])
    c0, v0 = g.with_rows(U[:2], g.predict(U[:2])[0]).cov_with(U[2:6], U[0])
    assert np.allclose(c1, c0, atol=1e-9) and np.isclose(v1, v0, atol=1e-9)


# ------------------------------------------------------------------------------------------------- the row
def test_report_has_retries_only_when_there_were_some():
    """``round6c.report6f``: a campaign whose GP never needed a retry has no ``chol_retries`` (its row is as it was);
    one that did lists them."""
    from twin import round6c as R6C
    from twin.opt import saas6 as S
    pols = {k: SimpleNamespace(node=S.SaasNode(seed=0)) for k in ("flaime_al", "onr_cu")}
    tw = SimpleNamespace(r6c=dict(uncap=True, think=False), campaigns={k: SimpleNamespace(policy=p) for k, p in
                                                                        pols.items()})
    out = R6C.report6f(tw)
    assert all("chol_retries" not in c for c in out["campaigns"].values())
    nd = pols["flaime_al"].node
    nd.sim_h = 24.0 * 442.542
    TG.note_retry(nd, dict(n=262, draw=5, kernel="direct", jitter=0.0, jitter_rel=0.0, tries=0))
    out = R6C.report6f(tw)
    assert out["campaigns"]["flaime_al"]["chol_retries"] == [dict(day=442.542, n_rows=0, n=262, draw=5,
                                                                  kernel="direct", jitter=0.0, jitter_rel=0.0,
                                                                  tries=0)]
    assert "chol_retries" not in out["campaigns"]["onr_cu"]
