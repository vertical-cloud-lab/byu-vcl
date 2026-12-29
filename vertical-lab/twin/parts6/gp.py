"""A small Gaussian process in numpy for the part networks' nodes (ARD RBF kernel, constant mean, Gaussian noise).

Round 6's own BOFN and pKGFN fit every node with BoTorch (``twin/opt/gp.py``) over pools of thousands of simulated
candidates; one of its two-year runs costs 4 to 18 CPU-hours (``out/twin6/checks/batch.md``). The part campaigns
need 288 runs in about two hours on three workers, so each node here is this GP: the same kernel and mean, its
hyperparameters fitted by maximizing the marginal likelihood (L-BFGS-B, analytic gradient) on at most ``FIT_MAX``
points every ``REFIT`` new observations and held fixed in between, and at most ``KEEP`` training points (the newest
and the best). ``predict`` returns the latent mean and variance in the target's units.
"""
from __future__ import annotations

import numpy as np
from scipy.linalg import cho_factor, cho_solve, solve_triangular
from scipy.optimize import minimize

FIT_MAX = 100
KEEP = 160
REFIT = 15


class GP:
    def __init__(self, dim: int, name: str = ""):
        self.dim, self.name = dim, name
        self.X = np.zeros((0, dim))
        self.y = np.zeros(0)
        self.theta = np.r_[np.log(np.full(dim, 0.35)), np.log(1.0), np.log(0.05)]   # log ls, log sf2, log sn2
        self.n_fit = 0
        self.ready = False

    # ------------------------------------------------------------------------------------------ data
    def add(self, X, y):
        X = np.atleast_2d(np.asarray(X, float))
        y = np.asarray(y, float).reshape(-1)
        ok = np.isfinite(y) & np.all(np.isfinite(X), axis=1)
        self.X = np.vstack([self.X, X[ok]])
        self.y = np.r_[self.y, y[ok]]

    def _train(self):
        X, y = self.X, self.y
        if len(y) > KEEP:                       # the newest half and the best half of what is kept
            new = np.arange(len(y) - KEEP // 2, len(y))
            best = np.argsort(-y[:len(y) - KEEP // 2])[:KEEP - KEEP // 2]
            idx = np.r_[best, new]
            X, y = X[idx], y[idx]
        return X, y

    # ------------------------------------------------------------------------------------------ fitting
    @staticmethod
    def _nll(theta, X, yz):
        d = X.shape[1]
        ls = np.exp(theta[:d])
        sf2, sn2 = np.exp(theta[d]), np.exp(theta[d + 1])
        Z = X / ls
        sq = (Z * Z).sum(1)
        D2 = np.maximum(sq[:, None] + sq[None, :] - 2 * Z @ Z.T, 0.0)
        K = sf2 * np.exp(-0.5 * D2)
        n = len(yz)
        Ky = K + (sn2 + 1e-8) * np.eye(n)
        try:
            L = np.linalg.cholesky(Ky)
        except np.linalg.LinAlgError:
            return 1e10, np.zeros_like(theta)
        a = cho_solve((L, True), yz)
        nll = 0.5 * yz @ a + np.log(np.diag(L)).sum() + 0.5 * n * np.log(2 * np.pi)
        Ki = cho_solve((L, True), np.eye(n))
        W = np.outer(a, a) - Ki
        g = np.zeros_like(theta)
        for j in range(d):
            Dj = (X[:, j][:, None] - X[:, j][None, :]) ** 2 / ls[j] ** 2
            g[j] = -0.5 * np.sum(W * (K * Dj))
        g[d] = -0.5 * np.sum(W * K)
        g[d + 1] = -0.5 * np.trace(W) * sn2
        # a weak prior keeps the lengthscales in a sensible range on [0, 1] inputs
        nll += 0.5 * np.sum((theta[:d] - np.log(0.4)) ** 2) / 1.5 ** 2
        g[:d] += (theta[:d] - np.log(0.4)) / 1.5 ** 2
        return nll, g

    def fit(self, force=False):
        n = len(self.y)
        if n < 2:
            self.ready = False
            return
        X, y = self._train()
        self.mu, self.sd = float(np.mean(y)), float(np.std(y) + 1e-9)
        yz = (y - self.mu) / self.sd
        if force or n - self.n_fit >= REFIT or not self.ready:
            m = min(len(yz), FIT_MAX)
            sel = np.linspace(0, len(yz) - 1, m).astype(int) if len(yz) > m else np.arange(len(yz))
            d = self.dim
            bounds = [(np.log(0.03), np.log(6.0))] * d + [(np.log(0.05), np.log(20.0)), (np.log(1e-4), np.log(1.5))]
            try:
                r = minimize(self._nll, self.theta, args=(X[sel], yz[sel]), jac=True, method="L-BFGS-B",
                             bounds=bounds, options=dict(maxiter=60))
                if np.all(np.isfinite(r.x)):
                    self.theta = r.x
            except Exception:
                pass
            self.n_fit = n
        d = self.dim
        self.ls = np.exp(self.theta[:d])
        self.sf2, self.sn2 = float(np.exp(self.theta[d])), float(np.exp(self.theta[d + 1]))
        self.Xt = X
        Z = X / self.ls
        sq = (Z * Z).sum(1)
        K = self.sf2 * np.exp(-0.5 * np.maximum(sq[:, None] + sq[None, :] - 2 * Z @ Z.T, 0.0))
        K[np.diag_indices_from(K)] += self.sn2 + 1e-8
        try:
            self.L = np.linalg.cholesky(K)
        except np.linalg.LinAlgError:
            K[np.diag_indices_from(K)] += 1e-4
            self.L = np.linalg.cholesky(K)
        self.alpha = cho_solve((self.L, True), yz)
        self.ready = True

    # ------------------------------------------------------------------------------------------ prediction
    def predict(self, Xs):
        """Latent mean and variance at ``Xs`` (n x dim), in the target's units."""
        Xs = np.atleast_2d(np.asarray(Xs, float))
        if not self.ready:
            mu = float(np.mean(self.y)) if len(self.y) else 0.0
            sd = float(np.std(self.y)) if len(self.y) > 1 else 1.0
            return np.full(len(Xs), mu), np.full(len(Xs), max(sd, 1e-6) ** 2 * 4.0)
        A = Xs / self.ls
        B = self.Xt / self.ls
        Ks = self.sf2 * np.exp(-0.5 * np.maximum((A * A).sum(1)[:, None] + (B * B).sum(1)[None, :] - 2 * A @ B.T,
                                                 0.0))
        m = Ks @ self.alpha
        v = solve_triangular(self.L, Ks.T, lower=True)
        var = np.maximum(self.sf2 - (v * v).sum(0), 1e-10)
        return self.mu + self.sd * m, var * self.sd ** 2


def ei(mu, sd, best):
    from scipy.stats import norm
    sd = np.maximum(sd, 1e-9)
    z = (mu - best) / sd
    return sd * (z * norm.cdf(z) + norm.pdf(z))
