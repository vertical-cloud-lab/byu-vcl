"""Round 6: the GP determinism check. A runner runs it before it makes BOFN or pKGFN rows.

    python -m twin.gpcheck6                 # run it under the "portable" pin and compare with the committed reference
                                            # (out/twin6/checks/gpcheck.json): one JSON line; exit 0 if identical,
                                            # 1 if anything differs, 2 if the pin is not in force on this machine
    python -m twin.gpcheck6 --out FILE      # the same, and the full record written to FILE (a slice commits it)
    python -m twin.gpcheck6 write           # run it and write the reference (tier 1's runs: switches off)
    python -m twin.gpcheck6 write-dec4      # run round 6b's runs (the Dec 4 notes on) and write their reference
                                            # (out/twin6/checks/gpcheck_dec4.json); ``check`` compares both
    python -m twin.gpcheck6 write-r6c       # run round 6c's runs (Sterling's answers on) and write their reference
                                            # (out/twin6/checks/gpcheck_r6c.json); ``check`` compares all three
    python -m twin.gpcheck6 write-r6g       # round 6g's runs (the automated BOFN and GP-BO, every GP bounded at
                                            # R6G_M rows) and their reference (out/twin6/checks/gpcheck_r6g.json)
    python -m twin.gpcheck6 probe           # the kernel probe only (seconds), compared with the reference
    python -m twin.gpcheck6 show            # the committed reference
    python -m twin.gpcheck6 resume [DAY]    # checkpoints: each run stopped and saved at DAY (default: half way) in
                                            # one fresh interpreter and carried on in another, against the reference
                                            # (the late runs: stopped half way through their two days)
    TWIN_GPCHECK_WRAP="sde64 -gnr --" python -m twin.gpcheck6 probe     # under an emulated CPU (Intel SDE, QEMU)

Round 5's BOFN and pKGFN rows differed between CPU models under ``TWIN_PIN=avx2`` because numpy's own float64 kernels
and MKL's code branch inside torch still followed the CPU (twin/repro.py, "Round 6"). ``TWIN_PIN=portable`` pins both.
This check is how a machine shows that it computes what the reference machine computed, in two parts:

* **The kernel probe**: every numerical building block the network policies use, on fixed inputs, hashed bit for bit
  in groups: numpy's float64 math, its reductions and BLAS, scipy's (its own OpenBLAS, L-BFGS-B, special functions),
  torch's math functions (MKL's vector math and ATen's kernels), torch's BLAS and LAPACK (MKL) at the sizes a GP fit
  uses, and whole GP fits (BoTorch's ``SingleTaskGP``: the marginal likelihood, its gradient, the fitted
  hyperparameters, the posterior). A group that differs names the library that still follows the CPU.
* **Late runs** (``LATE``): the committed checkpoints of the grid's main BOFN and pKGFN arm at day 300 carried on
  for two days, hashed by event log, GP state and what the network computed (every listed candidate's utility draws,
  value and chance of powder): the network's valuation on full-sized nodes, in 64-point calls, which the short runs
  never reach. Skipped if the checkpoints aren't there.
* **Short BOFN and pKGFN runs** on the round's engine (``twin.bench6`` when it imports, else ``twin.bench5``),
  each in a fresh interpreter: the row (apart from timing and provenance), the event log, and **the GP state**: every
  node's fitted hyperparameters and scaling and the policy's last posterior means, as exact floats. The GP state is
  the sensitive part. In a 150-day run a last-bit difference in a fit changes the GP state at once and no decision
  yet (measured: the row and log hashes of four settings were equal while their GP states all differed), so a check
  of the row and log alone would pass on a machine whose two-year rows then differ.

* **Round 6b's short runs** (Sterling's Dec 4 notes, PR 427; twin/round6b.py): the same three runs with every Dec 4
  switch on and 70 days longer (``DEC4_DAYS``: the literature searches come first), against their own reference
  (``REF_DEC4``), since the notes change what the runs do. The runs above are
  made with the switches off, which is round 6 as tier 1 ran it, so tier 1's reference stands unchanged; the late
  runs carry on tier 1's checkpoints, whose network and GP code round 6b shares.
* **Round 6c's short runs** (Sterling's answers to round 6's decisions, PR 427, 2026-12-05; twin/round6c.py): the
  same three runs as round 6b's, with round 6c's switches on and generous stock, against their own reference
  (``REF_R6C``): the used-equipment rule, heteroscedastic noise and the metal stock change what the runs do, and
  every round 6c run draws ten years of market and breakdowns.
* **Round 6g's short runs** (issue 557; twin/opt/think6.py ``attach_bound``): the automated lab's BOFN of round 6c's
  runs, and its GP-BO, with every GP's row bound fixed at ``R6G_M`` rows (``bound_m``) instead of found from the
  grid's threshold, so that its GPs switch to a subset of their rows within the run and keep fitting on a subset that
  refreshes (a node's ``gp.recent_rows``, GP-BO's ``gp.subset_rows``), against their own reference (``REF_R6G``).
  At the grid's threshold the short runs never get there (its bounds are 1,650-2,400 rows), and at ten seconds a
  suggestion only aluminum's largest nodes would, late in the run, and copper's never.

Every part runs in a fresh interpreter started with the pin's environment and nothing else that could steer the
libraries (``MKL_*``, ``OPENBLAS_*``, ``NPY_*``, ``ATEN_*``, ``ONEDNN_*``, ``OMP_*`` and similar are dropped first).
"""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
REF = HERE.parent / "out" / "twin6" / "checks" / "gpcheck.json"
REF_DEC4 = HERE.parent / "out" / "twin6" / "checks" / "gpcheck_dec4.json"
DEC4 = "_dec4"                          # a run's name with this suffix: the same run with the Dec 4 notes on
# ... and 70 days longer: seed 0's literature searches end on days 45 (aluminium) and 62 (copper), and at 220 days the
# conventional lab's copper had not yet fitted a GP node (``write-dec4`` refuses a run where a campaign fitted none)
DEC4_DAYS = 70
REF_R6C = HERE.parent / "out" / "twin6" / "checks" / "gpcheck_r6c.json"
R6C_SFX = "_r6c"                        # ... with round 6c's switches on (and the Dec 4 notes, and generous stock)
# Round 6g (issue 557): the automated lab's BOFN and GP-BO with round 6c's switches on and every GP's row bound fixed
# at R6G_M (``bound_m``), so that they switch within the run and the check covers fitting on rows that keep refreshing
# (gp.recent_rows, gp.subset_rows), which the grid's runs reach only late, with nodes of thousands of rows. A lowered
# threshold would not do: at ten seconds a suggestion the bounds are still 205-366 rows a node (think6.node_suggest_s;
# aluminum's decision alone is 5.7 s at any n) and 418 for GP-BO's GP, which copper's GPs never reach in a short run
# and aluminum's only in its largest nodes, late. Their own reference
REF_R6G = HERE.parent / "out" / "twin6" / "checks" / "gpcheck_r6g.json"
R6G_SFX = "_r6g"
R6G_RUNS = ("automated_bofn3", "automated_gpbo")
# GP-BO's GP keeps a different subset from a network node's (gp.subset_rows: the newest, the best, a space-filling
# spread; a node keeps gp.recent_rows), so the check runs the automated lab's GP-BO as well, in round 6g only
# 450 days with round 6b's 70 (by day 270 its copper had fitted no GP). BOFN's stays at 270: past that its network
# values candidates, which the late runs cover, and a longer run would lengthen the GP check every ORC task starts with;
# in 270 days its copper nodes never pass the bound (8 rows at most), so GP-BO's run covers copper's switch
R6G_EXTRA = (("automated_gpbo", "vertical", "parallel", "gpbo", "reorder", 0, 380),)
# At 8 rows a node keeps its newest 4 and a random 4 of the rest, GP-BO's GP its newest 2, the best 2 of the rest and a
# spread of 4. In BOFN's run copper's largest node has 8 rows by day 270 (aluminum's print node 531) and in GP-BO's run
# copper's GP 60 by day 450, so a larger bound would leave copper unbounded in BOFN's run and switch it later in GP-BO's
R6G_M = 8
VARIANTS = {DEC4: "runs_dec4", R6C_SFX: "runs_r6c", R6G_SFX: "runs_r6g"}


def _variant(name: str):
    """(base run name, suffix or '') of a check run's name."""
    for sfx in VARIANTS:
        if name.endswith(sfx):
            return name[:-len(sfx)], sfx
    return name, ""
PIN = "portable"
# (name, lab, plan, policy, stock, seed, simulated days). Both campaigns fit GPs in each (the reference records how
# many nodes; ``write`` refuses a run where a campaign fitted none). The conventional lab's runs are the cheapest that
# fit GPs; the automated lab's adds the in-house routes and the reorder-point stock.
RUNS = (
    ("conventional_bofn3", "conventional", "external", "bofn3", "lean", 0, 220),
    ("conventional_pkgfn3", "conventional", "external", "pkgfn3", "lean", 0, 220),
    ("automated_bofn3", "vertical", "parallel", "bofn3", "reorder", 0, 200),
)
# The simulated candidates at 4 x round 5's (a pool of 512), whatever the grid's main scale: more than the 384 the
# network values in one decision, so BOFN's and pKGFN's cut of the pool (twin/opt/net6.py) runs in the check too.
SCALE = 4
# The late runs (round 6, PR 427): the short runs above end before the network values a candidate (in 200-220 days
# none of them has every node a valuation needs), so they never reach the work that dominates a grid run of the
# automated lab: the atomize search and the network's draws over hundreds of candidates, on nodes of up to 300 points,
# in 64-point GP calls (twin/opt/gp.py ``Node.chunk``). Each late run carries a committed checkpoint of seed 0 of the
# grid's main arm (``r6_vertical_parallel_<policy>_reorder``, 64x: 89 days after the cell was integrated on day 211)
# on for ``LATE_DAYS`` simulated days and hashes what the network computed: every candidate's utility draws, value,
# chance of powder and posterior mean in its last lists, with the GP state and the event log. (name, checkpoint, day)
LATE_DIR = HERE.parent / "out" / "twin6" / "checks" / "late"
LATE = (("automated_bofn3_late", "r6_vertical_parallel_bofn3_reorder_s0_d300.ckpt.xz", 300),
        ("automated_pkgfn3_late", "r6_vertical_parallel_pkgfn3_reorder_s0_d300.ckpt.xz", 300))
LATE_DAYS = 2
NOT_IN_ROW = ("seconds", "timing", "gp", "env", "code", "events_file")       # timing and provenance, as round 5's comparisons
STEERING = ("MKL_", "OPENBLAS_", "NPY_", "ATEN_", "ONEDNN_", "DNNL_", "OMP_", "KMP_", "GOMP_", "BLIS_", "NUMEXPR_",
            "VECLIB_", "TORCH_", "GLIBC_TUNABLES", "LD_PRELOAD")


def _sha(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


# ------------------------------------------------------------------------------------------------- the kernel probe
def probe() -> dict:
    """Fixed inputs through every numerical building block, hashed per group (run in a pinned child)."""
    import numpy as np
    import scipy.linalg
    import scipy.optimize
    import scipy.spatial.distance
    import scipy.special
    import scipy.stats
    import torch
    torch.set_num_threads(1)
    groups = {}

    def put(group, name, a):
        a = np.ascontiguousarray(np.asarray(a, dtype="<f8"))
        groups.setdefault(group, hashlib.sha256()).update(name.encode() + a.tobytes())

    rng = np.random.default_rng(20261127)
    N = 200_000
    x = rng.normal(0, 2.0, N)
    p = np.abs(x) + 1e-3
    u = rng.uniform(-1, 1, N)
    y = rng.uniform(0.1, 3.0, N)
    # numpy's own float64 kernels (dispatched by CPU feature unless capped)
    for name, f, a in [("exp", np.exp, x), ("expm1", np.expm1, x), ("exp2", np.exp2, x), ("log", np.log, p),
                       ("log2", np.log2, p), ("log10", np.log10, p), ("log1p", np.log1p, p), ("sqrt", np.sqrt, p),
                       ("cbrt", np.cbrt, x), ("sin", np.sin, x), ("cos", np.cos, x), ("tan", np.tan, x),
                       ("arcsin", np.arcsin, u), ("arccos", np.arccos, u), ("arctan", np.arctan, x),
                       ("sinh", np.sinh, x), ("cosh", np.cosh, x), ("tanh", np.tanh, x), ("arcsinh", np.arcsinh, x),
                       ("arctanh", np.arctanh, u * 0.999), ("square", np.square, x),
                       ("reciprocal", np.reciprocal, p)]:
        put("numpy_math", name, f(a))
    put("numpy_math", "power", np.power(p, y))
    put("numpy_math", "power10", 10.0 ** x)
    put("numpy_math", "arctan2", np.arctan2(x, y))
    put("numpy_math", "hypot", np.hypot(x, y))
    put("numpy_math", "scalar_exp", [float(np.exp(v)) for v in x[:2000]])
    put("numpy_math", "scalar_log", [float(np.log(v)) for v in p[:2000]])
    put("numpy_reduce", "sums", [x.sum(), (x * y).sum(), np.add.reduce(x[:1001]), x.mean(), x.std(), x.var(),
                                 np.linalg.norm(x), np.prod(1.0 + 1e-6 * x)])
    put("numpy_reduce", "cumsum", np.cumsum(x))
    put("numpy_reduce", "sort", np.sort(x))
    put("numpy_reduce", "argsort", np.argsort(x).astype(float))
    put("numpy_reduce", "norm_axis", np.linalg.norm(x.reshape(-1, 8), axis=1))
    put("numpy_reduce", "percentile", np.percentile(x, [5, 50, 90]))
    for n in (8, 30, 120, 300):
        A = rng.normal(size=(n, n))
        B = rng.normal(size=(n, 7))
        v = rng.normal(size=n)
        S = A @ A.T + n * np.eye(n)
        put("numpy_blas", f"matmul{n}", A @ B)
        put("numpy_blas", f"gram{n}", S)
        put("numpy_blas", f"mv{n}", A @ v)
        put("numpy_blas", f"dot{n}", [v @ v, np.dot(v, A[0])])
        put("numpy_blas", f"einsum{n}", np.einsum("ij,jk->ik", A, B))
        put("numpy_blas", f"chol{n}", np.linalg.cholesky(S))
        put("numpy_blas", f"solve{n}", np.linalg.solve(S, B))
        put("numpy_blas", f"eigh{n}", np.linalg.eigvalsh(S))
        # scipy's own BLAS and LAPACK (a second OpenBLAS)
        L = scipy.linalg.cholesky(S, lower=True)
        put("scipy", f"chol{n}", L)
        put("scipy", f"cho_solve{n}", scipy.linalg.cho_solve((L, True), B))
        put("scipy", f"solve_triangular{n}", scipy.linalg.solve_triangular(L, B, lower=True))
        put("scipy", f"cdist{n}", scipy.spatial.distance.cdist(A, A[: n // 2]))
    put("scipy", "ndtr", scipy.special.ndtr(x))
    put("scipy", "norm_cdf", scipy.stats.norm.cdf(x))
    put("scipy", "norm_pdf", scipy.stats.norm.pdf(x))
    put("scipy", "erf", scipy.special.erf(x))
    put("scipy", "gammaln", scipy.special.gammaln(p))
    put("scipy", "logsumexp", [scipy.special.logsumexp(x[:5000])])
    put("scipy", "expit", scipy.special.expit(x))
    put("scipy", "sobol", scipy.stats.qmc.Sobol(9, seed=3).random(256))
    Q = rng.normal(size=(12, 12))
    Q = Q @ Q.T + 12 * np.eye(12)
    b = rng.normal(size=12)

    def fun(z):                                             # a smooth non-quadratic objective, as an MLL is
        return float(0.5 * z @ Q @ z - b @ z + np.sum(np.log1p(np.exp(z)))), Q @ z - b + scipy.special.expit(z)
    r = scipy.optimize.minimize(fun, np.zeros(12), jac=True, method="L-BFGS-B", bounds=[(-2.0, 2.0)] * 12)
    put("scipy", "lbfgsb", list(r.x) + [r.fun, float(r.nit), float(r.nfev)])
    # torch: MKL's vector math and ATen's kernels
    tx, tp, tu = torch.tensor(x), torch.tensor(p), torch.tensor(u)
    for name, f, a in [("exp", torch.exp, tx), ("expm1", torch.expm1, tx), ("log", torch.log, tp),
                       ("log1p", torch.log1p, tp), ("log10", torch.log10, tp), ("sqrt", torch.sqrt, tp),
                       ("rsqrt", torch.rsqrt, tp), ("erf", torch.erf, tx), ("erfc", torch.erfc, tx),
                       ("erfinv", torch.erfinv, tu * 0.999), ("tanh", torch.tanh, tx), ("sigmoid", torch.sigmoid, tx),
                       ("sin", torch.sin, tx), ("cos", torch.cos, tx), ("atan", torch.atan, tx),
                       ("lgamma", torch.lgamma, tp), ("softplus", torch.nn.functional.softplus, tx),
                       ("logsigmoid", torch.nn.functional.logsigmoid, tx)]:
        put("torch_math", name, f(a).numpy())
    put("torch_math", "pow", torch.pow(tp, 1.7).numpy())
    put("torch_math", "pow_t", torch.pow(tp, torch.tensor(y)).numpy())
    put("torch_math", "strided_exp", torch.exp(tx[::3]).numpy())
    put("torch_math", "sums", [tx.sum().item(), (tx * tp).sum().item(), tx.mean().item(), tx.std().item(),
                               tx.norm().item(), torch.logsumexp(tx[:5000], 0).item()])
    put("torch_math", "cumsum", torch.cumsum(tx, 0).numpy())
    # torch: MKL's BLAS and LAPACK at the sizes a GP fit uses
    for n in (8, 30, 120, 300):
        A = torch.tensor(rng.normal(size=(n, n)))
        B = torch.tensor(rng.normal(size=(n, 7)))
        v = torch.tensor(rng.normal(size=n))
        S = A @ A.T + n * torch.eye(n, dtype=torch.double)
        put("torch_blas", f"matmul{n}", (A @ B).numpy())
        put("torch_blas", f"gram{n}", S.numpy())
        put("torch_blas", f"mv{n}", (A @ v).numpy())
        put("torch_blas", f"dot{n}", [(v @ v).item(), torch.dot(v, A[0]).item()])
        L = torch.linalg.cholesky(S)
        put("torch_blas", f"chol{n}", L.numpy())
        put("torch_blas", f"trsm{n}", torch.linalg.solve_triangular(L, B, upper=False).numpy())
        put("torch_blas", f"cholsolve{n}", torch.cholesky_solve(B, L).numpy())
        put("torch_blas", f"logdet{n}", [torch.logdet(S).item(), 2 * L.diagonal().log().sum().item()])
        put("torch_blas", f"cdist{n}", torch.cdist(A, A[: n // 2]).numpy())
        put("torch_blas", f"eigh{n}", torch.linalg.eigvalsh(S).numpy())
        put("torch_blas", f"einsum{n}", torch.einsum("ij,ij->i", A, A).numpy())
        put("torch_blas", f"baddbmm{n}", torch.baddbmm(torch.zeros(2, n, 7, dtype=torch.double),
                                                       torch.stack([A, A.T]), torch.stack([B, B])).numpy())
    # whole GP fits, as twin/opt/gp.py makes them (two sizes: a young node and a node at its 300-row cap)
    from botorch.fit import fit_gpytorch_mll
    from botorch.models import SingleTaskGP
    from gpytorch.mlls import ExactMarginalLogLikelihood
    for n, d in ((40, 9), (300, 24)):
        X = torch.tensor(rng.uniform(size=(n, d)))
        w = rng.normal(size=d) * (rng.uniform(size=d) < 0.4)
        Y = torch.tensor((np.sin(3.0 * X.numpy() @ w) + 0.1 * rng.normal(size=n)).reshape(-1, 1))
        Y = (Y - Y.mean()) / Y.std()
        m = SingleTaskGP(X, Y)
        mll = ExactMarginalLogLikelihood(m.likelihood, m)
        m.train()
        loss = -mll(m(X), m.train_targets)
        loss.backward()
        put("gp_fit", f"mll{n}", [loss.item()])
        put("gp_fit", f"grad{n}", np.concatenate([q.grad.reshape(-1).numpy() for q in m.parameters()
                                                  if q.grad is not None]))
        fit_gpytorch_mll(mll)
        m.eval()
        Xs = torch.tensor(rng.uniform(size=(400, d)))
        with torch.no_grad():
            post = m.posterior(Xs)
            put("gp_fit", f"mean{n}", post.mean.reshape(-1).numpy())
            put("gp_fit", f"var{n}", post.variance.reshape(-1).numpy())
        put("gp_fit", f"hyper{n}", np.concatenate([q.detach().reshape(-1).numpy() for q in m.parameters()]))
    return {g: h.hexdigest() for g, h in sorted(groups.items())}


# ------------------------------------------------------------------------------------------------- the short runs
def _bench():
    """The round's engine: twin.bench6 when it imports, else round 5's (the interface is the same).
    ``TWIN_GPCHECK_ENGINE=bench5`` (or ``bench6``) names one."""
    want = os.environ.get("TWIN_GPCHECK_ENGINE", "")
    if want != "bench5":
        try:
            from twin import bench6 as B
            return B, "twin.bench6"
        except ImportError:
            if want == "bench6":
                raise
    from twin import bench5 as B
    return B, "twin.bench5"


def gp_state(tw) -> dict:
    """Every GP node's fitted hyperparameters and scaling, and the policy's last posterior means, as exact floats."""
    st = {}
    for k, c in tw.campaigns.items():
        pol = c.policy
        d = {}
        nets = getattr(pol, "nodes", None)
        if not nets and getattr(pol, "node", None) is not None:   # GP-BO's one GP (round 6g's runs only)
            nets = {"utility": [pol.node]}
        for name, nodes in sorted((nets or {}).items()):
            for j, nd in enumerate(nodes):
                hyp = {kk: [float(v).hex() for v in vv.detach().reshape(-1).double().tolist()]
                       for kk, vv in sorted((nd.state or {}).items())}
                d[f"{name}/{j}"] = dict(n=nd.n, n_fit=nd.n_fit, ymean=float(nd.ymean).hex(),
                                        ystd=float(nd.ystd).hex(), hyper=hyp)
        d["_mus"] = [float(v).hex() for v in (getattr(pol, "_mus", None) or [])]
        d["_best_kb"] = float(getattr(pol, "_best_kb", 0.0) or 0.0).hex()
        st[k] = d
    return st


def run(name: str, ckpt=None, stop_day=None) -> dict:
    """One short run in this (pinned, fresh) interpreter: hashes of its row, event log and GP state. With ``ckpt``
    and ``stop_day``, the run stops at that day and is saved to ``ckpt`` instead (twin/ckpt6.py); with ``ckpt``
    alone, a run saved there is carried on to its end and hashed."""
    base, sfx = _variant(name)
    dec4, r6c = sfx in (DEC4, R6C_SFX, R6G_SFX), sfx in (R6C_SFX, R6G_SFX)
    _, lab, plan, policy, stock, seed, days = next(r for r in RUNS + R6G_EXTRA if r[0] == base)
    days += DEC4_DAYS if dec4 else 0
    if r6c:
        stock = "generous"
    os.environ["TWIN6_DAYS"] = os.environ["TWIN5_DAYS"] = str(days)
    B, engine = _bench()
    from twin import bench2 as B2
    t0 = time.time()
    # bench6: the check's scale, and the Dec 4 switches named either way (off: round 6 as tier 1 ran it, the same
    # config as before the switches existed)
    cfg = B._cfg(lab, plan, policy, stock, seed,
                 **(dict(hpc=dict(scale=SCALE), dec4=dec4, **(dict(r6c=True) if r6c else {}),
                         **(dict(bound_m=R6G_M) if sfx == R6G_SFX else {}))
                    if engine == "twin.bench6" else {}))
    if ckpt is not None:
        out, tw = B.simulate(cfg, ckpt=ckpt, stop_day=stop_day)
        if out is None:
            return dict(stopped=tw, seconds=round(time.time() - t0, 1))
    else:
        out, tw = B.simulate(cfg)
    row = json.loads(json.dumps(B2._jsonable(out)))
    if engine == "twin.bench6":                             # the log a grid row's event file holds, named after
        log = B.event_log(tw, cfg)                          # the check's run (not the grid's run id, which names
        log["meta"]["run_id"] = name                        # the scale relative to the grid's main one)
    else:                                                   # as bench5.run_one builds it
        log = tw.event_log(meta=dict(cfg=cfg, run_id=B.run_id(cfg)))
        log["round5"] = dict(stock={k: dict(use=c.use_log, orders=c.stock_orders, stockouts=c.stockouts)
                                    for k, c in tw.campaigns.items()}, held=tw.held_log, daily=dict(tw.daily))
    log = json.loads(json.dumps(B2._jsonable(log)))
    gps = gp_state(tw)
    extra = {}
    if sfx == R6G_SFX:                                      # round 6g: which GPs switched to a subset, and when
        r6f = ((((row.get("r6") or {}).get("r6c") or {}).get("r6f") or {}).get("campaigns") or {})
        bnd = {k: (v or {}).get("bound") for k, v in r6f.items()}
        extra["bounded"] = {k: [dict(node=x.get("node"), n=x.get("n"), m=x.get("m"), day=x.get("sim_day"),
                                     fits=x.get("fits"), rebuilds=x.get("rebuilds"))
                                for x in (b or {}).get("switched", [])] for k, b in bnd.items()}
        extra["bound_rows"] = {k: (b or {}).get("rows_all") for k, b in bnd.items()}
    return dict(run_id=B.run_id(cfg), days=days, engine=engine, **extra,
                row=_sha({k: v for k, v in row.items() if k not in NOT_IN_ROW}), log=_sha(log), gp=_sha(gps),
                gp_nodes_fitted={k: sum(1 for v in d.values() if isinstance(v, dict) and v["n_fit"] > 0)
                                 for k, d in gps.items()},
                gp_fits=row.get("gp", {}).get("fits"), n_bookings=len(log["events"]), n_results=len(log["results"]),
                torch_rng_used=row.get("torch_rng_used"), seconds=round(time.time() - t0, 1))


def _hx(x):
    return None if x is None else float(x).hex()


def net_state(tw) -> dict:
    """What the network policies computed last: each candidate in their lists of new designs (``_new``) and of parts
    (``_down``), with its utility draws (sha256 of the exact floats), value, score, chance of powder and mean."""
    st = {}
    for k, c in tw.campaigns.items():
        pol = c.policy
        out = {}
        for lst in ("_new", "_down"):
            items = []
            for cand in getattr(pol, lst, None) or []:
                u = cand.get("u")
                items.append(dict(did=cand.get("did"), what=cand.get("what"), mu=_hx(cand.get("mu")),
                                  value=_hx(cand.get("value")), score=_hx(cand.get("score")),
                                  p_ok=_hx(cand.get("p_ok")), den=_hx(cand.get("den")),
                                  u=None if u is None else hashlib.sha256(
                                      __import__("numpy").ascontiguousarray(u, dtype="<f8").tobytes()).hexdigest()))
            out[lst] = items
        out["counts"] = dict(getattr(pol, "counts", {}) or {})
        st[k] = out
    return st


def late_cfg(B, rid: str) -> dict:
    """The config of a late run's checkpoint: tier 1's arms, which are the experiment ``arms_pre`` since round 6b
    (``arms`` is tier 1b, the same runs with the Dec 4 notes, ids ``r6b_...``)."""
    for name in ("arms_pre", "arms"):
        for c in B.EXPERIMENTS.get(name, ()):
            if B.run_id(c) == rid:
                return c
    raise KeyError(f"no experiment has the late run {rid}")


def late_run(name: str, split=None, stop=False) -> dict:
    """One late run in this (pinned, fresh) interpreter: the committed checkpoint carried on ``LATE_DAYS`` days. With
    ``split`` (a path) and ``stop``, the run stops half way through its window and is saved there instead; with
    ``split`` alone, a run saved there is carried on to the window's end and hashed (``resume``)."""
    import shutil
    import tempfile

    import numpy as np

    from twin import ckpt6
    from twin.opt import gp as GP
    _, fname, day = next(r for r in LATE if r[0] == name)
    B, engine = _bench()
    from twin import bench2 as B2
    src = LATE_DIR / fname
    st = ckpt6.load(src)
    rid, days = st["run_id"], st["days"]
    os.environ["TWIN6_DAYS"] = str(days)
    cfg = late_cfg(B, rid)
    del st
    n = dict(calls=0, over=0)
    orig = GP.Node._predict

    def _counted(self, X, _orig=orig):
        n["calls"] += 1
        return _orig(self, X)

    pred = GP.Node.predict

    def _pred(self, X, _p=pred):
        X = np.asarray(X, float)
        if X.ndim >= 2 and X.shape[-2] > (getattr(self, "chunk", None) or 1 << 30):
            n["over"] += 1
        return _p(self, X)

    GP.Node._predict, GP.Node.predict = _counted, _pred
    t0 = time.time()
    if split is not None and stop:                          # the first half, saved to ``split``
        shutil.copyfile(src, split)
        out, info = B.simulate(cfg, ckpt=split, stop_day=day + LATE_DAYS / 2)
        return dict(stopped=dict(day=info["day"], bytes=info["bytes"]), seconds=round(time.time() - t0, 1))
    with tempfile.TemporaryDirectory(prefix="gpcheck6-late-") as tmp:
        ck = Path(tmp) / fname
        shutil.copyfile(split if split is not None else src, ck)
        out, info = B.simulate(cfg, ckpt=ck, stop_day=day + LATE_DAYS)
        if out is not None:
            raise RuntimeError("the late run ended before its window did")
        tw = ckpt6.load(ck)["tw"]
    log = B.event_log(tw, cfg)
    log["meta"]["run_id"] = name
    log = json.loads(json.dumps(B2._jsonable(log)))
    gps, nets = gp_state(tw), net_state(tw)
    n_new = {k: len(v["_new"]) for k, v in nets.items()}
    return dict(run_id=rid, from_day=day, to_day=info["day"], engine=engine, log=_sha(log), gp=_sha(gps),
                net=_sha(nets), n_bookings=len(log["events"]), n_results=len(log["results"]), new_listed=n_new,
                gp_nodes_fitted={k: sum(1 for v in d.values() if isinstance(v, dict) and v["n_fit"] > 0)
                                 for k, d in gps.items()},
                predict_calls=n["calls"], calls_over_chunk=n["over"], seconds=round(time.time() - t0, 1))


# ------------------------------------------------------------------------------------------------- the driver
def _env() -> dict:
    env = {k: v for k, v in os.environ.items() if not k.startswith(STEERING)}
    env.update(TWIN_PIN=PIN, PYTHONHASHSEED="0")
    return env


def _child(what: str, name: str = "") -> dict:
    # TWIN_GPCHECK_WRAP runs each part under an emulator that presents another CPU to the libraries, for example
    # "/path/to/sde64 -gnr --" (Intel SDE, an Intel Granite Rapids CPUID) or "qemu-x86_64 -cpu EPYC-Milan"
    wrap = os.environ.get("TWIN_GPCHECK_WRAP", "").split()
    p = subprocess.run(wrap + [sys.executable, "-m", "twin.gpcheck6", "_child", what, name], cwd=HERE.parent,
                       env=_env(), capture_output=True, text=True)
    lines = [ln for ln in p.stdout.splitlines() if ln.startswith("{")]
    if p.returncode != 0 or not lines:
        return dict(error=(p.stderr or p.stdout)[-1500:])
    return json.loads(lines[-1])


def measure(runs=True, dec4=False, base=True, r6c=False, r6g=False) -> dict:
    """The probe and (unless ``runs`` is False) the short runs, each in its own pinned interpreter: tier 1's runs and
    the late runs (``base``), and round 6b's (``dec4``: the same short runs with the Dec 4 notes on, as
    ``runs_dec4``)."""
    t0 = time.time()
    late = [r[0] for r in LATE if (LATE_DIR / r[1]).exists()] if (runs and base) else []
    short = ([r[0] for r in RUNS] if base else []) + ([r[0] + DEC4 for r in RUNS] if dec4 else []) \
        + ([r[0] + R6C_SFX for r in RUNS] if r6c else []) \
        + ([r[0] + R6G_SFX for r in RUNS + R6G_EXTRA if r[0] in R6G_RUNS] if r6g else [])
    jobs = [("probe", "")] + [("late", n) for n in late] + ([("run", n) for n in short] if runs else [])
    with ThreadPoolExecutor(max(1, int(os.environ.get("TWIN_WORKERS", "1")))) as ex:
        res = list(ex.map(lambda j: _child(*j), jobs))
    res_late = dict(zip(late, res[1:1 + len(late)]))
    res = res[:1] + res[1 + len(late):]
    jobs = jobs[:1] + jobs[1 + len(late):]
    pr = res[0]
    out = dict(what="twin/gpcheck6.py: the kernel probe and short BOFN and pKGFN runs under TWIN_PIN=portable; "
                    "sha256 of each probe group, and of each run's row, event log and GP state",
               pin=PIN, env=pr.get("env"), problems=pr.get("problems"), code=pr.get("code"),
               probe=pr.get("probe"), probe_seconds=pr.get("seconds"), errors={})
    if os.environ.get("TWIN_GPCHECK_WRAP"):
        out["wrap"] = os.environ["TWIN_GPCHECK_WRAP"]
    if "error" in pr:
        out["errors"]["probe"] = pr["error"]
    if runs:
        out["runs"] = {}
        if dec4:
            out["runs_dec4"] = {}
        if r6c:
            out["runs_r6c"] = {}
        if r6g:
            out["runs_r6g"] = {}
        for (_, name), r in zip(jobs[1:], res[1:]):
            if "error" in r:
                out["errors"][name] = r["error"]
            else:
                out[VARIANTS.get(_variant(name)[1], "runs")][name] = r
        engines = {r["engine"] for r in list(out["runs"].values()) + list(out.get("runs_dec4", {}).values())
                   + list(out.get("runs_r6c", {}).values()) + list(out.get("runs_r6g", {}).values())}
        out["engine"] = engines.pop() if len(engines) == 1 else None
        out["late"] = {}
        for name, r in res_late.items():
            if "error" in r:
                out["errors"][name] = r["error"]
            else:
                out["late"][name] = r
    out["seconds"] = round(time.time() - t0, 1)
    return out


VERSION_KEYS = ("python", "numpy", "scipy", "torch", "botorch", "gpytorch", "linear_operator")


def compare(got: dict, ref: dict, ref_dec4: dict | None = None, ref_r6c: dict | None = None,
            ref_r6g: dict | None = None) -> dict:
    """What matches the reference: each probe group, and each run's row, log and GP state (round 6b's runs against
    their own reference, ``ref_dec4``, when there is one)."""
    out = dict(probe={g: got["probe"].get(g) == h for g, h in ref["probe"].items()} if got.get("probe") else None)
    if "runs" in got:
        out["runs"] = {}
        for name, r in ref["runs"].items():
            g = got["runs"].get(name)
            out["runs"][name] = None if g is None else {k: g[k] == r[k] for k in ("row", "log", "gp")}
        for key, rf in (("runs_dec4", ref_dec4), ("runs_r6c", ref_r6c), ("runs_r6g", ref_r6g)):
            if rf is not None and key in got:
                out[key] = {}
                for name, r in rf[key].items():
                    g = got[key].get(name)
                    out[key][name] = None if g is None else {k: g[k] == r[k] for k in ("row", "log", "gp")}
        out["engine_same"] = got.get("engine") == ref.get("engine")
        if ref.get("late"):
            out["late"] = {}
            for name, r in ref["late"].items():
                g = (got.get("late") or {}).get(name)
                out["late"][name] = None if g is None else {k: g[k] == r[k] for k in ("log", "gp", "net")}
    ge, re_ = got.get("env") or {}, ref.get("env") or {}
    out["versions_differ"] = {k: [ge.get(k), re_.get(k)] for k in VERSION_KEYS if ge.get(k) != re_.get(k)}
    ok = bool(out["probe"]) and all(out["probe"].values())
    if "runs" in out:
        ok = ok and out["engine_same"] and all(v is not None and all(v.values()) for v in out["runs"].values())
    for key in ("runs_dec4", "runs_r6c", "runs_r6g"):
        if key in out:
            ok = ok and all(v is not None and all(v.values()) for v in out[key].values())
    if out.get("late"):
        ok = ok and all(v is not None and all(v.values()) for v in out["late"].values())
    out["match"] = bool(ok) and not got.get("errors")
    return out


def _line(got: dict, cmp_: dict | None) -> dict:
    env = got.get("env") or {}
    line = dict(check="gpcheck6", match=None if cmp_ is None else cmp_["match"], pin=got["pin"],
                engine=got.get("engine"), cpu=env.get("cpu"), cpu_vendor=env.get("cpu_vendor"),
                problems=got.get("problems"), seconds=got["seconds"])
    if got.get("wrap"):
        line["wrap"] = got["wrap"]                          # the CPU the libraries saw is the emulator's, not ``cpu``
    if cmp_ is not None:
        line.update(probe=cmp_["probe"], runs=cmp_.get("runs"))
        for key in ("runs_dec4", "runs_r6c", "runs_r6g"):
            if cmp_.get(key) is not None:
                line[key] = cmp_[key]
        if cmp_.get("late") is not None:
            line["late"] = cmp_["late"]
        if cmp_["versions_differ"]:
            line["versions_differ"] = cmp_["versions_differ"]
        if cmp_.get("engine_same") is False:
            line["engine_same"] = False
    line["hashes"] = dict(probe={g: h[:16] for g, h in (got.get("probe") or {}).items()},
                          runs={n: {k: r[k][:16] for k in ("row", "log", "gp")}
                                for n, r in list((got.get("runs") or {}).items())
                                + list((got.get("runs_dec4") or {}).items())
                                + list((got.get("runs_r6c") or {}).items())
                                + list((got.get("runs_r6g") or {}).items())},
                          late={n: {k: r[k][:16] for k in ("log", "gp", "net")}
                                for n, r in (got.get("late") or {}).items()})
    if got.get("errors"):
        line["errors"] = {k: v[-300:] for k, v in got["errors"].items()}
    return line


def resume(stop_day=None, out_file=None) -> int:
    """Checkpoints: each of the three short runs stopped at ``stop_day`` (default: half way), and each late run half
    way through its window, saved in one fresh pinned interpreter, carried on to its end in a second, and its row (the
    late runs: what the network computed), event log and GP state compared with the reference (made by unbroken
    runs). The runs go side by side (``TWIN_WORKERS``). Exit 0 if all match."""
    import tempfile
    ref = json.loads(REF.read_text())
    ref_dec4 = json.loads(REF_DEC4.read_text()) if REF_DEC4.exists() else None
    ref_r6c = json.loads(REF_R6C.read_text()) if REF_R6C.exists() else None
    ref_r6g = json.loads(REF_R6G.read_text()) if REF_R6G.exists() else None
    t0 = time.time()
    res = {}
    with tempfile.TemporaryDirectory(prefix="gpcheck6-") as tmp:
        def short(r, sfx=""):
            name, days = r[0] + sfx, r[-1] + (DEC4_DAYS if sfx else 0)
            d = stop_day if stop_day is not None else float(days // 2)
            ck = str(Path(tmp) / f"{name}.ckpt.xz")
            first = _child_args(["split", name, ck, str(d)])
            second = _child_args(["split", name, ck]) if "stopped" in first else first
            want = ({DEC4: ref_dec4, R6C_SFX: ref_r6c, R6G_SFX: ref_r6g}[sfx][VARIANTS[sfx]][name] if sfx
                    else ref["runs"][name])
            return name, first, second, want, ("row", "log", "gp")

        def late(r):
            name = r[0]
            ck = str(Path(tmp) / f"{name}.ckpt.xz")
            first = _child_args(["late-split", name, ck, "stop"])
            second = _child_args(["late-split", name, ck]) if "stopped" in first else first
            return name, first, second, ref["late"][name], ("log", "gp", "net")

        jobs = [(short, r) for r in RUNS] + [(late, r) for r in LATE if r[0] in (ref.get("late") or {})
                                             and (LATE_DIR / r[1]).exists()]
        if ref_dec4 is not None:                            # round 6b's runs: the Dec 4 notes' state saved too
            jobs += [(lambda r: short(r, DEC4), r) for r in RUNS if r[0] + DEC4 in ref_dec4["runs_dec4"]]
        if ref_r6c is not None:                             # round 6c's: its stock, noise and ten years' draws
            jobs += [(lambda r: short(r, R6C_SFX), r) for r in RUNS if r[0] + R6C_SFX in ref_r6c["runs_r6c"]]
        if ref_r6g is not None:                             # round 6g's: stopped after its nodes switched
            jobs += [(lambda r: short(r, R6G_SFX), r) for r in RUNS + R6G_EXTRA
                     if r[0] + R6G_SFX in ref_r6g["runs_r6g"]]
        with ThreadPoolExecutor(max(1, int(os.environ.get("TWIN_WORKERS", "1")))) as ex:
            outs = list(ex.map(lambda j: j[0](j[1]), jobs))
    ok = True
    for name, first, second, want, keys in outs:
        if "error" in second or keys[0] not in second:
            res[name] = dict(error=(second.get("error") or first.get("error") or str(first))[-800:])
            ok = False
            continue
        m = {k: second[k] == want[k] for k in keys}
        ok = ok and all(m.values())
        res[name] = dict(stopped_at_day=first.get("stopped", {}).get("day"),
                         checkpoint_bytes=first.get("stopped", {}).get("bytes"), match=m,
                         seconds=[first.get("seconds"), second.get("seconds")])
    line = dict(check="gpcheck6 resume", match=ok, runs=res, seconds=round(time.time() - t0, 1))
    if out_file is not None:
        out_file.parent.mkdir(parents=True, exist_ok=True)
        cw = [str(x.relative_to(HERE.parent)) for x, rf in ((REF, ref), (REF_DEC4, ref_dec4), (REF_R6C, ref_r6c),
                                                             (REF_R6G, ref_r6g)) if rf is not None]
        out_file.write_text(json.dumps(dict(line, compared_with=cw[0] if len(cw) == 1 else cw), indent=1) + "\n")
    print(json.dumps(line))
    return 0 if ok else 1


def _child_args(args) -> dict:
    wrap = os.environ.get("TWIN_GPCHECK_WRAP", "").split()
    p = subprocess.run(wrap + [sys.executable, "-m", "twin.gpcheck6", "_child", *args], cwd=HERE.parent,
                       env=_env(), capture_output=True, text=True)
    lines = [ln for ln in p.stdout.splitlines() if ln.startswith("{")]
    if p.returncode != 0 or not lines:
        return dict(error=(p.stderr or p.stdout)[-1500:])
    return json.loads(lines[-1])


def main(argv) -> int:
    if argv[:1] == ["_child"]:                              # a pinned child: one part, one JSON line
        from twin import repro as R
        t0 = time.time()
        if argv[1] == "probe":
            pr = probe()
            fp = R.fingerprint()
            try:
                B, _ = _bench()
                code = B._code()
            except Exception:
                code = None
            print(json.dumps(dict(probe=pr, env=fp, problems=R.problems6(fp), code=code,
                                  seconds=round(time.time() - t0, 1))))
        elif argv[1] == "late":
            print(json.dumps(late_run(argv[2])))
        elif argv[1] == "late-split":                       # _child late-split NAME CKPT [stop]
            print(json.dumps(late_run(argv[2], split=argv[3], stop=len(argv) > 4)))
        elif argv[1] == "split":                            # _child split NAME CKPT [STOP_DAY]
            print(json.dumps(run(argv[2], ckpt=argv[3], stop_day=float(argv[4]) if len(argv) > 4 else None)))
        else:
            print(json.dumps(run(argv[2])))
        return 0
    out_file = None
    if "--out" in argv:
        i = argv.index("--out")
        out_file = Path(argv[i + 1])
        argv = argv[:i] + argv[i + 2:]
    cmd = argv[0] if argv else "check"
    if cmd == "show":
        print(REF.read_text())
        return 0
    if cmd == "resume":
        return resume(float(argv[1]) if len(argv) > 1 else None, out_file)
    if cmd not in ("check", "write", "write-dec4", "write-r6c", "write-r6g", "probe"):
        raise SystemExit(__doc__)
    if cmd in ("write-dec4", "write-r6c", "write-r6g"):     # round 6b's, 6c's or 6g's runs only, to their own reference
        r6c, r6g = cmd == "write-r6c", cmd == "write-r6g"
        key, dest = (("runs_r6g", REF_R6G) if r6g else ("runs_r6c", REF_R6C) if r6c else ("runs_dec4", REF_DEC4))
        got = measure(runs=True, dec4=not (r6c or r6g), base=False, r6c=r6c, r6g=r6g)
        if got["errors"] or got["problems"]:
            print(json.dumps(_line(got, None)))
            raise SystemExit("not written: " + json.dumps(got["errors"] or got["problems"])[:2000])
        vac = [n for n, r in got[key].items() if min(r["gp_nodes_fitted"].values()) < 1]
        if vac:
            raise SystemExit(f"not written: a campaign fitted no GP node in {vac}; lengthen the run (RUNS)")
        if r6g:                                             # each run switches somewhere, each campaign in one
            idle = [n for n, r in got[key].items() if not any(r.get("bounded", {}).values())]
            camps = {k for r in got[key].values() for k, v in r.get("bounded", {}).items() if v}
            if idle or camps != {"flaime_al", "onr_cu"}:
                raise SystemExit(f"not written: no GP switched to a subset in {idle}, or only in {sorted(camps)}")
        ref = json.loads(REF.read_text()) if REF.exists() else None
        if ref is not None and any(got["probe"].get(g) != h for g, h in ref["probe"].items()):
            raise SystemExit("not written: this machine's kernel probe differs from tier 1's reference")
        got["what"] = (f"twin/gpcheck6.py: round {'6g' if r6g else '6c' if r6c else '6b'}'s short runs ("
                       + ("Sterling's answers on and every node bounded at R6G_M rows, twin/round6c.py" if r6g else
                          "Sterling's answers on, twin/round6c.py" if r6c else "the Dec 4 notes on, twin/round6b.py")
                       + ") under TWIN_PIN=portable; sha256 of each run's row, event log and GP state (and the kernel "
                         "probe, which matched tier 1's reference)")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(json.dumps(got, indent=1) + "\n")
        print(json.dumps(_line(got, None)))
        return 0
    ref_dec4 = json.loads(REF_DEC4.read_text()) if (cmd == "check" and REF_DEC4.exists()) else None
    ref_r6c = json.loads(REF_R6C.read_text()) if (cmd == "check" and REF_R6C.exists()) else None
    ref_r6g = json.loads(REF_R6G.read_text()) if (cmd == "check" and REF_R6G.exists()) else None
    got = measure(runs=cmd != "probe", dec4=ref_dec4 is not None, r6c=ref_r6c is not None, r6g=ref_r6g is not None)
    if cmd == "write":
        if got["errors"] or got["problems"]:
            print(json.dumps(_line(got, None)))
            raise SystemExit("not written: " + json.dumps(got["errors"] or got["problems"])[:2000])
        vac = [n for n, r in got["runs"].items() if min(r["gp_nodes_fitted"].values()) < 1]
        if vac:
            raise SystemExit(f"not written: a campaign fitted no GP node in {vac}; lengthen the run (RUNS)")
        idle = [n for n, r in (got.get("late") or {}).items() if not r["calls_over_chunk"]]
        if idle:
            raise SystemExit(f"not written: {idle} made no GP call over a chunk; they would not check the batching")
        REF.parent.mkdir(parents=True, exist_ok=True)
        REF.write_text(json.dumps(got, indent=1) + "\n")
        print(json.dumps(_line(got, None)))
        return 0
    ref = json.loads(REF.read_text()) if REF.exists() else None
    cmp_ = compare(got, ref, ref_dec4, ref_r6c, ref_r6g) if ref is not None and got.get("probe") else None
    if out_file is not None:
        out_file.parent.mkdir(parents=True, exist_ok=True)
        cw = [str(REF.relative_to(HERE.parent))] + ([str(REF_DEC4.relative_to(HERE.parent))] if ref_dec4 else []) \
            + ([str(REF_R6C.relative_to(HERE.parent))] if ref_r6c else []) \
            + ([str(REF_R6G.relative_to(HERE.parent))] if ref_r6g else [])
        out_file.write_text(json.dumps(dict(got, compared_with=cw[0] if len(cw) == 1 else cw,
                                            comparison=cmp_), indent=1) + "\n")
    line = _line(got, cmp_)
    if ref is None:
        line["note"] = f"no reference at {REF.relative_to(HERE.parent)}: run 'python -m twin.gpcheck6 write'"
    print(json.dumps(line))
    if got.get("problems") or (got.get("errors") and not got.get("probe")):
        return 2
    return 0 if (cmp_ is not None and cmp_["match"]) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
