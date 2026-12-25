"""A fitted node's Gaussian process in numpy, for round 3's acquisitions (twin/opt/policies3.py).

BoTorch fits each node (``twin.opt.gp.Node``: ``SingleTaskGP``, an ARD RBF kernel with unit variance, a constant
mean, Gaussian noise and a ``Standardize`` outcome transform on targets the Node has already standardized). Round 3
needs the same posterior many times a decision, with extra rows that the fit never saw, so ``TinyGP`` copies the
fitted hyperparameters and training data into numpy and does the algebra itself:

* ``predict`` and ``cov`` (posterior mean, variance, and covariance with a point), equal to ``Node.predict`` to
  rounding (checked in twin/tests/test_round3.py);
* ``with_rows``: the same GP conditioned on extra (pseudo-)observations at fixed hyperparameters. With the posterior
  mean as the value this is the kriging believer (Ginsbourger et al. 2010) for evaluations still in flight; with a
  sampled value, a Monte Carlo fantasy.

**A factorization that fails** (issue 557, 2026-12-25; ``safe_factor``). ``_k`` expands each squared distance as
|a|^2 + |b|^2 - 2 a.b, on the inputs divided by the lengthscales. When a lengthscale is very short, those terms are huge
and their difference keeps only its rounding: on a column where rows share a value that isn't zero, a lengthscale of
1e-5 leaves the matrix's smallest eigenvalue below zero, though the kernel itself is positive definite (BoTorch computes
its distances from direct differences, ``compute_dists``, and loses nothing). Two of the automated lab's SAASBO seeds
stopped there (``saas6.TinySAAS``, which shares this code). So a matrix that ``np.linalg.cholesky`` refuses is built
again from direct differences, and only if that fails too is jitter added, as GPyTorch's ``psd_safe_cholesky`` adds it
(``safe_cholesky``); past the largest, ``NotPSD`` says where. A matrix that factors at the first attempt goes through
the same call as before, so every result that never needed a retry is the same, bit for bit. Each retry is kept on its
node (``chol_retries``: the day, the rows, the jitter) for the run's row (``round6c.report6f``).
"""
from __future__ import annotations

import numpy as np

# GPyTorch's psd_safe_cholesky (linear_operator.utils.cholesky, settings.cholesky_jitter and cholesky_max_tries) adds
# 1e-8, then 1e-7, then 1e-6 to a double-precision matrix's diagonal; here the same factors times the matrix's mean
# diagonal, so that the jitter scales with the kernel (a SAAS draw's outputscale is often near 10)
JITTER = 1e-8
JITTER_TRIES = 3


class NotPSD(np.linalg.LinAlgError):
    """A kernel matrix that would not factor, from direct differences and with the largest jitter."""


def safe_cholesky(K, tries: int = JITTER_TRIES):
    """``(np.linalg.cholesky(K), None)``; or, only if that raises, the factor of ``K + j I`` for the first jitter ``j``
    in ``JITTER`` times the mean diagonal times 1, 10, 100 that works, and what it took (``jitter``, ``jitter_rel``,
    ``tries``). Each try adds its jitter to ``K`` as given. Deterministic: the same ``K`` gives the same factor."""
    try:
        return np.linalg.cholesky(K), None
    except np.linalg.LinAlgError:
        pass
    n = len(K)
    bad = int(np.size(K) - np.count_nonzero(np.isfinite(K)))
    if bad:
        raise NotPSD(f"its {n} x {n} matrix has {bad} entries that aren't finite")
    scale = float(np.mean(np.diag(K)))
    eye = np.eye(n)
    for i in range(tries):
        rel = JITTER * 10.0 ** i
        try:
            return np.linalg.cholesky(K + (scale * rel) * eye), dict(jitter=scale * rel, jitter_rel=rel, tries=i + 1)
        except np.linalg.LinAlgError:
            continue
    lo = float(np.linalg.eigvalsh(K).min())
    rel = JITTER * 10.0 ** (tries - 1)
    raise NotPSD(f"its {n} x {n} matrix (mean diagonal {scale:.4g}, smallest eigenvalue {lo:.4g}) is not positive "
                 f"definite even with {scale * rel:.3g} added to its diagonal ({rel:g} of its mean diagonal, the last "
                 f"of {tries} tries)")


def sqdist(A, B):
    """Squared distances between the rows of A (M, d) and of B (n, d), from direct differences as BoTorch's own
    ``compute_dists`` computes them (no cancellation), a block of A's rows at a time (about 16 MB a block)."""
    A, B = np.asarray(A, float), np.asarray(B, float)
    out = np.empty((len(A), len(B)))
    step = max(1, (1 << 21) // max(1, B.size))
    for i in range(0, len(A), step):
        D = A[i:i + step, None, :] - B[None, :, :]
        out[i:i + step] = (D * D).sum(-1)
    return out


def where(node, extra: str = "") -> str:
    """Which GP, for an error: its kind, the campaign and node it serves, its rows and the simulated day."""
    if node is None:
        return "a GP" + extra
    ctx = getattr(node, "ctx", None) or {}
    bd = getattr(node, "bound", None) or {}
    who = "/".join(str(ctx[k]) for k in ("campaign", "policy", "node") if ctx.get(k) is not None) or bd.get("node")
    sim_h = getattr(node, "sim_h", None)
    return (f"{getattr(node, 'kind', 'gp')} GP" + (f" ({who})" if who else "") + f", {int(getattr(node, 'n', 0) or 0)} "
            f"rows" + ("" if sim_h is None else f", day {float(sim_h) / 24.0:.3f}") + extra)


def note_retry(node, rec: dict) -> dict:
    """Keep a retry on its node, for the run's row (``node.chol_retries``, made at the node's first retry, so that a
    node that never needed one is as it was), with the simulated day and the node's own rows."""
    sim_h = getattr(node, "sim_h", None) if node is not None else None
    r = dict(day=None if sim_h is None else round(float(sim_h) / 24.0, 3),
             n_rows=None if node is None else int(getattr(node, "n", 0) or 0))
    r.update(rec)
    if node is not None:
        node.__dict__.setdefault("chol_retries", []).append(r)
    return r


def safe_factor(K, rebuild, node, extra: str = "", **info):
    """The factor of ``K``, the kernel matrix as ``_k`` builds it (noise included), and the retry if one was needed:
    ``(L, None)`` when ``np.linalg.cholesky(K)`` succeeds, which is every call that succeeded before issue 557;
    otherwise ``rebuild()`` (the same matrix from direct differences) through ``safe_cholesky``, which adds jitter only if
    that fails too, and ``(L, record)``, the record (``info`` included) kept on ``node``. Past the largest jitter,
    ``NotPSD``, naming the GP (``where``, then ``extra``)."""
    try:
        return np.linalg.cholesky(K), None
    except np.linalg.LinAlgError:
        pass
    try:
        L, rec = safe_cholesky(rebuild())
    except NotPSD as e:
        raise NotPSD(f"{where(node, extra)}: the kernel matrix would not factor from _k's expanded distances or from "
                     f"direct differences: {e}") from None
    r = dict(n=int(len(K)), **info, kernel="direct")
    r.update(rec or dict(jitter=0.0, jitter_rel=0.0, tries=0))
    return L, note_retry(node, r)


class TinyGP:
    def __init__(self, node):
        m = node.model
        self._node = node                # issue 557: where a retry is kept, and named
        self.X = m.train_inputs[0].detach().numpy().astype(float)
        self.Yt = m.train_targets.detach().numpy().astype(float).reshape(-1)
        self.ls = m.covar_module.lengthscale.detach().numpy().reshape(-1).astype(float)
        self.noise = float(m.likelihood.noise.detach().numpy().reshape(-1)[0])
        self.c = float(m.mean_module.constant.detach().numpy().reshape(-1)[0])
        ot = getattr(m, "outcome_transform", None)
        self.m_ot = float(ot.means.detach().numpy().reshape(-1)[0]) if ot is not None else 0.0
        self.s_ot = float(ot.stdvs.detach().numpy().reshape(-1)[0]) if ot is not None else 1.0
        self.ymean, self.ystd = float(node.ymean), float(node.ystd)
        self._factor()

    # -------------------------------------------------------------------------------------------- algebra
    def _k(self, A, B):
        A = np.asarray(A, float) / self.ls
        B = np.asarray(B, float) / self.ls
        d2 = (A * A).sum(-1)[..., :, None] + (B * B).sum(-1)[..., None, :] - 2.0 * A @ np.swapaxes(B, -1, -2)
        return np.exp(-0.5 * np.maximum(d2, 0.0))

    def _kd(self, A, B):
        """``_k`` with its squared distances from direct differences (``sqdist``), for a GP whose ``_k`` matrix would
        not factor (issue 557)."""
        return np.exp(-0.5 * sqdist(np.asarray(A, float) / self.ls, np.asarray(B, float) / self.ls))

    def _kern(self, A, B):
        """``_k``, or ``_kd`` once a factorization has needed it (the same kernel throughout one posterior)."""
        return self._kd(A, B) if self.__dict__.get("_exact") else self._k(A, B)

    def _factor(self):
        eye = (self.noise + 1e-8) * np.eye(len(self.X))
        if self.__dict__.get("_exact"):                    # issue 557: a copy of a posterior that needed _kd
            try:
                self.L, rec = safe_cholesky(self._kd(self.X, self.X) + eye)
            except NotPSD as e:
                raise NotPSD(f"{where(self.__dict__.get('_node'))}: the kernel matrix from direct differences would "
                             f"not factor: {e}") from None
            if rec is not None:
                note_retry(self.__dict__.get("_node"), dict(n=int(len(self.X)), kernel="direct", **rec))
        else:
            K = self._k(self.X, self.X) + eye
            self.L, rec = safe_factor(K, lambda: self._kd(self.X, self.X) + eye, self.__dict__.get("_node"))
            if rec is not None:
                self._exact = True
        self.alpha = np.linalg.solve(self.L.T, np.linalg.solve(self.L, self.Yt - self.c))

    def to_t(self, y):
        return ((np.asarray(y, float) - self.ymean) / self.ystd - self.m_ot) / self.s_ot

    def from_t(self, mu_t, var_t):
        sc = self.s_ot * self.ystd
        return (mu_t * self.s_ot + self.m_ot) * self.ystd + self.ymean, np.sqrt(np.maximum(var_t, 1e-12)) * sc

    def _post_t(self, U):
        U = np.asarray(U, float)
        sh = U.shape[:-1]
        U2 = U.reshape(-1, U.shape[-1])
        Ks = self._kern(U2, self.X)
        mu = self.c + Ks @ self.alpha
        V = np.linalg.solve(self.L, Ks.T)
        var = 1.0 - (V * V).sum(0)
        return mu.reshape(sh), var.reshape(sh), V

    # -------------------------------------------------------------------------------------------- public
    def predict(self, U):
        """Posterior mean and standard deviation (original units) at U (..., d)."""
        mu, var, _ = self._post_t(U)
        return self.from_t(mu, var)

    def sample(self, U, S, rng):
        """S independent marginal draws, like Node.sample: (M, d) -> (S, M); (S, M, d) -> (S, M)."""
        U = np.asarray(U, float)
        mu, sd = self.predict(U)
        z = rng.standard_normal((S,) + mu.shape[-1:]) if U.ndim == 2 else rng.standard_normal(mu.shape)
        return mu + sd * z

    def cov_with(self, U, z):
        """Posterior covariance (original units squared) between each row of U (M, d) and one point z (d,), and the
        point's variance including noise: what a fantasy observation at z does to the posterior at U."""
        U = np.asarray(U, float).reshape(-1, len(self.ls))
        z = np.asarray(z, float).reshape(1, -1)
        _, _, Vu = self._post_t(U)
        _, var_z, Vz = self._post_t(z)
        c = self._kern(U, z)[:, 0] - (Vu * Vz).sum(0)
        sc2 = (self.s_ot * self.ystd) ** 2
        return c * sc2, (float(var_z[0]) + self.noise) * sc2

    def with_rows(self, Xn, yn):
        """A copy conditioned on extra observations (original units), hyperparameters fixed."""
        g = object.__new__(TinyGP)
        g.__dict__.update(self.__dict__)
        Xn = np.asarray(Xn, float).reshape(-1, self.X.shape[1])
        if len(Xn) == 0:
            return g
        g.X = np.vstack([self.X, Xn])
        g.Yt = np.concatenate([self.Yt, self.to_t(np.asarray(yn, float).reshape(-1))])
        g._factor()
        return g
