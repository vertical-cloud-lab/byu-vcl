#!/usr/bin/env python3
"""Issue 557: which condition makes TinySAAS's kernel matrix fail np.linalg.cholesky? Real designs (saas6.bench_data,
the automated lab's aluminum designs, d = 23) with one SAAS draw's hyperparameters set by hand; _k's expanded distances
(k_expand) against direct differences (k_direct). Run from vertical-lab with TWIN_PIN=portable PYTHONHASHSEED=0
PYTHONPATH=$PWD; its output is synth.txt beside it. Everything is simulated."""
import math, os, sys
import twin
import numpy as np
from twin.opt import saas6

X, y, h = saas6.bench_data("flaime_al", 263, 0)
n, d = X.shape
print("X", X.shape, "distinct rows", len({tuple(r) for r in X}), "min pairwise distance",
      float(np.min([np.linalg.norm(X[i] - X[j]) for i in range(n) for j in range(i)])))
vals = [(j, len(set(np.round(X[:, j], 12))), int((X[:, j] > 0).sum())) for j in range(d)]
print("per column: (col, distinct values, nonzero rows)", vals)


def k_expand(A, B, ls, os_):
    A = A / ls; B = B / ls
    d2 = (A * A).sum(-1)[:, None] + (B * B).sum(-1)[None, :] - 2.0 * A @ B.T
    r = np.sqrt(np.maximum(d2, 0.0))
    s5 = math.sqrt(5.0) * r
    return os_ * (1.0 + s5 + 5.0 / 3.0 * r * r) * np.exp(-s5)


def k_direct(A, B, ls, os_):
    A = A / ls; B = B / ls
    d2 = ((A[:, None, :] - B[None, :, :]) ** 2).sum(-1)
    r = np.sqrt(np.maximum(d2, 0.0))
    s5 = math.sqrt(5.0) * r
    return os_ * (1.0 + s5 + 5.0 / 3.0 * r * r) * np.exp(-s5)


def test(name, Xm, ls, os_, noise):
    out = []
    for kf in (k_expand, k_direct):
        K = kf(Xm, Xm, ls, os_) + (noise + 1e-8) * np.eye(len(Xm))
        try:
            np.linalg.cholesky(K); ok = "ok"
        except np.linalg.LinAlgError:
            ok = "FAILS"
        lo = float(np.linalg.eigvalsh(K).min())
        need = None
        if ok == "FAILS":
            sc = float(np.mean(np.diag(K)))
            for i in range(12):
                try:
                    np.linalg.cholesky(K + sc * 1e-8 * 10 ** i * np.eye(len(K))); need = 1e-8 * 10 ** i; break
                except np.linalg.LinAlgError:
                    pass
        out.append(f"{kf.__name__}: {ok:5s} min eig {lo:+.3e}" + (f" (needs jitter {need:g} x mean diag)" if need else ""))
    print(f"{name:58s} | " + " | ".join(out))


base = np.full(d, 30.0); base[[0, 1, 2]] = [0.5, 0.8, 1.2]
amax = lambda ls: float(((X / ls) ** 2).sum(-1).max())
test("typical draw: os 10, noise 1e-4 (floor)", X, base, 10.0, 1e-4)
test("os 1e4, noise 1e-4", X, base, 1e4, 1e-4)
test("os 1e8, noise 1e-4", X, base, 1e8, 1e-4)
# exact duplicates and near-duplicates (pending designs equal to observed ones)
Xd = np.vstack([X, X[:5], X[5:10] + 1e-9])
test("10 duplicated rows (5 exact, 5 within 1e-9), os 10", Xd, base, 10.0, 1e-4)
# one short lengthscale on a column with many equal nonzero values
cnt = [(int((np.unique(np.round(X[:, j], 12), return_counts=True)[1][np.unique(np.round(X[:, j], 12)) > 0]).max()) if (X[:, j] > 0).any() else 0, j) for j in range(d)]
j = max(cnt)[1]
print("column with the most equal nonzero values:", j, "count", max(cnt)[0])
for lsj in (1e-2, 1e-3, 1e-4, 1e-5, 1e-6, 1e-7, 1e-8):
    ls = base.copy(); ls[j] = lsj
    test(f"ls[{j}] = {lsj:g} (max |x/ls|^2 {amax(ls):.2g}), os 10", X, ls, 10.0, 1e-4)
for lsj in (1e-5, 1e-6, 1e-7):
    ls = base.copy(); ls[j] = lsj
    test(f"ls[{j}] = {lsj:g}, os 10, with the duplicated rows", Xd, ls, 10.0, 1e-4)
# every lengthscale short
for v in (1e-3, 1e-5):
    test(f"all ls = {v:g}, os 10", X, np.full(d, v), 10.0, 1e-4)

# The believer only (seed 10 failed in with_rows, after its own posterior factored): designs in flight that share a
# nonzero value in a column every observed row leaves at zero. The observed rows alone add exactly 0 there whatever
# the lengthscale; the rows in flight cancel like column 17's.
zcol = [j for j in range(d) if (X[:, j] == 0).all()]
print("columns zero in every observed row:", zcol)
if zcol:
    z = zcol[0]
    for npend in (5, 20):
        P = X[:npend].copy(); P[:, z] = 0.3
        Xp = np.vstack([X, P])
        for lsz in (1e-4, 1e-5, 1e-6):
            ls = base.copy(); ls[z] = lsz
            test(f"observed rows only, ls[{z}] = {lsz:g}", X, ls, 10.0, 1e-4) if npend == 5 else None
            test(f"+ {npend} in flight at x[{z}] = 0.3, ls[{z}] = {lsz:g}", Xp, ls, 10.0, 1e-4)
# A very large output scale with long lengthscales (a nearly rank-one kernel): the matrix is ill-conditioned however
# its distances are built, so direct differences don't help; jitter scaled to the diagonal does. Not plausible under
# SAAS's Gamma(2, 0.15) prior on the output scale, but it is what the jitter is for.
for os_ in (1e10, 1e12):
    test(f"all ls = 100, os {os_:g}", X, np.full(d, 100.0), os_, 1e-4)
