"""Issue 557: where one real NUTS chain puts the lengthscales of the columns every row shares, and how close its draws
come to the matrix that fails. The automated lab's aluminum bench data at seed 10's size when it failed (259 rows,
``saas6.bench_data``: a campaign's own designs, d = 23), targets standardized as ``SaasNode`` has them, BoTorch's SAAS
model, ``saas6.fit_nuts`` at BoTorch's defaults (512 warmup, 256 samples, thinning 16: 16 draws). For each draw:
the output scale, the noise, the shortest lengthscale on a column with one value in all rows and on the others, and
the smallest eigenvalue of ``_k``'s matrix (expanded) and of the direct one. Then the same draws with that column's
lengthscale divided down until ``_k``'s matrix fails: how far each draw is from failing.

    python out/twin6/checks/chol557/draws.py [SEED ...]     # from vertical-lab, PYTHONPATH=$PWD; draws.json beside it

These are the bench data, not seed 10's own rows (which this runner can't reach: README.md, section 6). Everything is
simulated."""
import json
import math
import sys
import time
from pathlib import Path

import twin  # noqa: F401  (the pin, before numpy and torch load)
import numpy as np
from twin.opt import saas6

HERE = Path(__file__).resolve().parent
N = 259


def k_expand(X, ls, os_):
    A = X / ls
    d2 = (A * A).sum(-1)[:, None] + (A * A).sum(-1)[None, :] - 2.0 * A @ A.T
    r = np.sqrt(np.maximum(d2, 0.0))
    s5 = math.sqrt(5.0) * r
    return os_ * (1.0 + s5 + 5.0 / 3.0 * r * r) * np.exp(-s5)


def k_direct(X, ls, os_):
    A = X / ls
    d2 = ((A[:, None, :] - A[None, :, :]) ** 2).sum(-1)
    r = np.sqrt(np.maximum(d2, 0.0))
    s5 = math.sqrt(5.0) * r
    return os_ * (1.0 + s5 + 5.0 / 3.0 * r * r) * np.exp(-s5)


def lo(K):
    return float(np.linalg.eigvalsh(K).min())


def fails(K):
    try:
        np.linalg.cholesky(K)
        return False
    except np.linalg.LinAlgError:
        return True


def main(seeds):
    X, y, h = saas6.bench_data("flaime_al", N, 0)
    X = np.asarray(X, float)
    y = np.asarray(y, float)
    yt = (y - y.mean()) / y.std()
    const = [j for j in range(X.shape[1]) if len(np.unique(X[:, j])) == 1 and X[0, j] != 0.0]
    zero = [j for j in range(X.shape[1]) if len(np.unique(X[:, j])) == 1 and X[0, j] == 0.0]
    out = dict(what=__doc__.split("\n\n")[0], n=N, d=int(X.shape[1]), data_sha256=h, constant_nonzero_columns=const,
               constant_zero_columns=zero, chains={})
    for seed in seeds:
        m = saas6.saas_model(X, yt)
        t0 = time.time()
        res = saas6.fit_nuts(m, seed=seed)
        ck = m.covar_module
        base = getattr(ck, "base_kernel", ck)
        ls = base.lengthscale.detach().numpy().reshape(-1, X.shape[1]).astype(float)
        S = ls.shape[0]
        os_ = ck.outputscale.detach().numpy().reshape(-1).astype(float)
        noise = m.likelihood.noise.detach().numpy().reshape(S, -1)[:, 0].astype(float)
        draws = []
        for s in range(S):
            eye = (noise[s] + 1e-8) * np.eye(N)
            Ke, Kd = k_expand(X, ls[s], os_[s]) + eye, k_direct(X, ls[s], os_[s]) + eye
            other = [j for j in range(X.shape[1]) if j not in const]
            # how much shorter the shortest constant column's lengthscale would have to be for _k's matrix to fail
            f = None
            if const:
                j = min(const, key=lambda c: ls[s][c])
                for k in range(0, 13):
                    l2 = ls[s].copy()
                    l2[j] = ls[s][j] / 10.0 ** k
                    if fails(k_expand(X, l2, os_[s]) + eye):
                        f = dict(column=int(j), factor=10.0 ** k, lengthscale=float(l2[j]))
                        break
            draws.append(dict(outputscale=float(os_[s]), noise=float(noise[s]),
                              ls_constant_min=float(min(ls[s][c] for c in const)) if const else None,
                              ls_constant=[float(ls[s][c]) for c in const],
                              ls_other_min=float(min(ls[s][c] for c in other)),
                              ls_other_median=float(np.median([ls[s][c] for c in other])),
                              mineig_expanded=lo(Ke), mineig_direct=lo(Kd), fails_expanded=fails(Ke),
                              fails_when=f))
        out["chains"][str(seed)] = dict(seconds=round(time.time() - t0, 1), nuts=res["nuts"], draws=draws)
        c = [d["ls_constant_min"] for d in draws]
        print(f"seed {seed}: {res['wall_s']:.0f} s, step {res['nuts']['step_size']:.3g}, divergences "
              f"{res['nuts']['divergences']}; shortest lengthscale on a constant column, over the 16 draws: "
              f"{min(c):.3g} (median {np.median(c):.3g}); other columns' median lengthscale "
              f"{np.median([d['ls_other_median'] for d in draws]):.3g}; draws whose _k matrix fails: "
              f"{sum(d['fails_expanded'] for d in draws)}; factor to failing, smallest: "
              f"{min((d['fails_when'] or {}).get('factor', math.inf) for d in draws):g}", flush=True)
        (HERE / "draws.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main([int(a) for a in sys.argv[1:]] or [269])
