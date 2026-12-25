"""Issue 557: GP-BO's default GP against SAASBO's SAAS GP, on the same data, as a campaign grows (offline).

Sterling asked why SAASBO doesn't clearly beat GP-BO (``../compare_orc.md``) with 23 inputs for aluminum and 14 for
copper. This compares the two *models* on the data real campaigns collected, at about 10, 25, 50, 100, 200 and 400
results, with nothing in the engine or the planners changed:

* **Data**: ``regen.py``'s records (the committed event logs lack the process settings and the measured utility). A
  dataset is one campaign (aluminum or copper) of one run: its rows in the order the planner saw them arrive, each
  the encoded design (the planner's own inputs) and the utility the planner computed from the lab's measurements.
* **Models**, fitted as the twin fits them (``twin/opt/gp.py`` ``Node``, ``twin/opt/saas6.py`` ``SaasNode``): the
  targets standardized, then BoTorch's ``SingleTaskGP`` fitted by ``fit_gpytorch_mll`` (GP-BO's), or
  ``SaasFullyBayesianSingleTaskGP`` with a NUTS chain at BoTorch's defaults (512 warm-up, 256 samples, thinned to 16;
  ``saas6.fit_nuts``, which also returns the chain's diagnostics). Predictions are computed in numpy from the fitted
  hyperparameters, as the planners' ``TinyGP``/``TinySAAS`` do, but with the kernel built from direct differences and
  a jitter ladder only where a Cholesky fails (PR 590's fix), every retry recorded.
* **Checks at each size, both models**: LOO-CV (closed form at the fitted hyperparameters; ``loocheck`` compares it
  with refitting for every point at a small size), LOGO-CV refitting for every group (alloy families: which elements
  are switched on, small families merged into the most similar, see ``groups``), the next 25 results predicted from
  the first n, and feature importances (Ax's ``feature_importances`` convention, inverse lengthscales, and Sobol
  indices of the posterior mean). RMSE, Spearman's rank correlation, log predictive density, 95 % coverage, and the
  RMSE on the top-scoring tenth.
* **Feature sets**: ``raw`` (the planners' inputs), ``calphad`` (raw plus the open-CALPHAD outputs BOFN's nodes get,
  ``policies2.BOFN.sim_of``), ``elem`` (raw plus CBFV's composition-weighted Oliynyk element properties, the
  featurization Honegumi's tutorial uses, constant and duplicate columns dropped), ``featonly`` (the CALPHAD and element
  features and the process settings, without the element amounts).
* **Picks**: at the decisions ``regen.py`` kept the candidate list of, each model picks three as the planner does
  (expected improvement per dollar, the kriging believer for designs in flight and for its own picks), and the oracle
  scores every candidate (``oracle.true_utility`` at the design's own settings, the mean of 8 draws).

    python modelcheck.py run --data data/*.json.xz --fs raw --sizes 10 25 50 100 200 400
    python modelcheck.py loocheck --data data/r6c_vertical_parallel_gpbo_generous_s0.json.xz --size 25
    python modelcheck.py sobol                       # the oracle's Sobol indices
    python modelcheck.py report                      # tables and figures from results/

``run`` writes ``results/<dataset>/<feature set>/n<size>.json.xz`` per size and skips one that exists, so it can be
stopped, restarted and split over processes (one CPU each: ``taskset -c k``). Everything is simulated.
"""
from __future__ import annotations

import argparse
import glob
import json
import lzma
import math
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
VL = HERE.parents[3]
sys.path.insert(0, str(VL))
os.environ.setdefault("TWIN_PIN", "portable")
os.environ.setdefault("TWIN_SAAS_OUT", "/tmp/modelcheck_saasrec/analysis")
import twin  # noqa: E402,F401  (applies the pin before numpy and torch)

import numpy as np  # noqa: E402
from scipy.linalg import cho_solve, solve_triangular  # noqa: E402
from scipy.spatial.distance import cdist  # noqa: E402
from scipy.stats import norm, spearmanr  # noqa: E402

RESULTS = HERE / "results"
FEATURE_SETS = ("raw", "calphad", "elem", "featonly")
SIZES = (10, 25, 50, 100, 200, 400)
NEXT_B = 25
JITTERS = (1e-8, 1e-7, 1e-6)          # PR 590's ladder, times the mean diagonal
COLLAPSE_LS = 1e-3                     # a draw whose shortest lengthscale is below this has collapsed onto a column
TOP_SHARE = 0.10
ORACLE_DRAWS = 8
ELEM_STATS = os.environ.get("MODELCHECK_ELEM", "weighted")   # "weighted" (avg, dev) or "all" (CBFV's six)
SOBOL_N = 512                          # base points for the Sobol indices of a model's posterior mean
NAMES = None


def _r(a, k=6):
    a = np.asarray(a, float)
    return np.round(a, k).tolist()


# ===================================================================================================================
# data
# ===================================================================================================================
def load_run(path):
    return json.loads(lzma.open(path, "rt").read())


def datasets(paths, metals=("flaime_al", "onr_cu")):
    """One dataset per (run, campaign): rows in arrival order, and the candidate lists kept at milestones."""
    out = []
    for p in paths:
        d = load_run(p)
        cfg = d["cfg"]
        for key in metals:
            c = d["campaigns"].get(key)
            if not c or not c["rows"]:
                continue
            metal = "al" if key == "flaime_al" else "cu"
            name = f"{cfg['lab']}_{cfg['policy']}_s{cfg['seed']}_{metal}"
            out.append(dict(name=name, path=str(p), lab=cfg["lab"], policy=cfg["policy"], seed=int(cfg["seed"]),
                            key=key, metal=metal, rows=c["rows"], cands=c["candidates"], run_id=d["run_id"],
                            stopped=d.get("stopped"), final=bool(d.get("final")), code=d.get("code")))
    return out


def sizes_for(ds, wanted):
    """The sizes analysed for a dataset: for each wanted size s, the n of the first candidate list with s <= n <= 1.1 s
    (so that the picks are made on exactly the rows the planner had), else s itself; only sizes the data reach, and
    with at least 3 rows still to come for the next-results test."""
    n_all = len(ds["rows"])
    out = []
    for s in wanted:
        n = s
        for c in ds["cands"]:
            if s <= c["n"] <= 1.1 * s + 1:
                n = c["n"]
                break
        # a record still being written must hold the whole next batch; a finished one only 3 of it
        if n + (3 if ds.get("final") else NEXT_B) <= n_all:
            out.append((s, n))
    return out


# ===================================================================================================================
# features
# ===================================================================================================================
_OLIYNYK = None


def oliynyk():
    global _OLIYNYK
    if _OLIYNYK is None:
        import pandas as pd
        try:
            from importlib.resources import files
            path = files("CBFV").joinpath("element_properties/oliynyk.csv")
            df = pd.read_csv(str(path), index_col=0)
        except Exception:
            import CBFV
            df = pd.read_csv(Path(CBFV.__file__).parent / "element_properties" / "oliynyk.csv", index_col=0)
        _OLIYNYK = df
    return _OLIYNYK


def cbfv_features(comp_wt: dict):
    """CBFV's ``generate_features`` (elem_prop='oliynyk') for one composition, computed directly: the composition in
    atomic fractions, then for each of Oliynyk's 44 properties the fraction-weighted mean (avg), the fraction-weighted
    absolute deviation (dev), range, max, min and the most prominent element's value (mode). CBFV 1.1's own wrapper
    fails under pandas 3 at its last step (a ``fillna`` with a column index); no property is missing for these
    elements, so that step has nothing to do here."""
    df = oliynyk()
    els = [e for e, w in comp_wt.items() if w > 0]
    aw = df.loc[els, "Atomic_Weight"].to_numpy(float)
    mol = np.array([comp_wt[e] for e in els], float) / aw
    f = mol / mol.sum()
    P = df.loc[els].to_numpy(float)
    avg = (P * f[:, None]).sum(0)
    dev = (np.abs(P - avg) * f[:, None]).sum(0)
    rng_ = P.max(0) - P.min(0)
    prom = np.isclose(f, f.max())
    mode = P[prom].min(0)
    vals = np.concatenate([avg, dev, rng_, P.max(0), P.min(0), mode])
    cols = [f"{s}_{c}" for s in ("avg", "dev", "range", "max", "min", "mode") for c in df.columns]
    if ELEM_STATS != "all":                            # the composition-weighted ones: avg and dev
        k = 2 * len(df.columns)
        return vals[:k], cols[:k]
    return vals, cols


class Featurizer:
    """The four feature sets for one campaign. Derived features are scaled to [0, 1] by their range over a reference
    sample of the design space (4,096 designs from ``Space.sample``, fixed seed) together with the dataset's own
    designs, clipped, so that no fold sees another fold's scaling; constant and duplicate columns (identical after
    scaling) are dropped once, on that reference."""

    def __init__(self, key, seed, designs):
        from twin import oracle, spaces
        self.key, self.sp = key, spaces.SPACES[key]
        self.camp = oracle._camp(key, seed)
        self.ne = len(self.sp.elements)
        ref = self.sp.sample(4096, seed=557, kind="random") + list(designs)
        F, self.calphad_names = self._calphad_raw(ref)
        self.c_lo, self.c_hi = F.min(0), F.max(0)
        E, names = self._elem_raw(ref)
        lo, hi = E.min(0), E.max(0)
        keep = hi - lo > 1e-12 * np.maximum(1.0, np.abs(hi))
        Es = (E[:, keep] - lo[keep]) / (hi[keep] - lo[keep])
        names = [n for n, k in zip(names, keep) if k]
        _, first = np.unique(np.round(Es, 9), axis=1, return_index=True)
        first = np.sort(first)
        self.e_cols = np.flatnonzero(keep)[first]
        self.e_lo, self.e_hi = lo[self.e_cols], hi[self.e_cols]
        self.elem_names = [names[i] for i in first]
        self.n_elem_all, self.n_elem_nonconst = E.shape[1], int(keep.sum())

    def _comp(self, d):
        return self.sp.composition(d)

    def _calphad_raw(self, designs):
        rows = []
        for d in designs:
            o = self.camp.truth.sim_open(self._comp(d))
            if self.key == "flaime_al":                 # BOFN.sim_of's features, before its own scaling
                rows.append([min(1.3 * o["kou_K"] / 500, 2), (o["liquidus_C"] - 600) / 300])
            else:
                rows.append([o["freezing_range_K"] / 200, o["beta_900"], o["kappa_700"] * 5,
                             (o["liquidus_C"] - 1000) / 300])
        names = ["kou_index", "liquidus"] if self.key == "flaime_al" else ["freezing_range", "beta_900", "kappa_700",
                                                                             "liquidus"]
        return np.array(rows, float), names

    def _elem_raw(self, designs):
        rows, names = [], None
        for d in designs:
            v, names = cbfv_features(self._comp(d))
            rows.append(v)
        return np.array(rows, float), names

    def raw(self, designs):
        return np.array([self.sp.encode(d) for d in designs], float)

    def calphad(self, designs):
        F, _ = self._calphad_raw(designs)
        return np.clip((F - self.c_lo) / np.maximum(self.c_hi - self.c_lo, 1e-12), 0, 1)

    def elem(self, designs):
        E, _ = self._elem_raw(designs)
        return np.clip((E[:, self.e_cols] - self.e_lo) / np.maximum(self.e_hi - self.e_lo, 1e-12), 0, 1)

    def names(self, fs):
        raw = self.sp.names()
        if fs == "raw":
            return raw
        if fs == "calphad":
            return raw + ["calphad:" + n for n in self.calphad_names]
        if fs == "elem":
            return raw + ["elem:" + n for n in self.elem_names]
        return ["calphad:" + n for n in self.calphad_names] + ["elem:" + n for n in self.elem_names] + raw[self.ne:]

    def sobol_X(self, fs, N=SOBOL_N):
        """The model inputs of ``sobol_designs`` for feature set ``fs``, (d + 2, N, p), computed once."""
        c = self.__dict__.setdefault("_sob", {})
        if "designs" not in c:
            c["designs"] = sobol_designs(self.key, N)
        if fs not in c:
            flat = [x for blk in c["designs"] for x in blk]
            c[fs] = self(fs, flat).reshape(len(c["designs"]), N, -1)
        return c[fs]

    def __call__(self, fs, designs, raw=None):
        """The feature set's inputs; ``raw`` (the planner's own encoded vectors, as recorded) replaces re-encoding."""
        R = self.raw(designs) if raw is None else np.asarray(raw, float)
        if fs == "raw":
            return R
        if fs == "calphad":
            return np.hstack([R, self.calphad(designs)])
        if fs == "elem":
            return np.hstack([R, self.elem(designs)])
        if fs == "featonly":
            return np.hstack([self.calphad(designs), self.elem(designs), R[:, self.ne:]])
        raise ValueError(fs)


# ===================================================================================================================
# models: fitted with BoTorch as the twin fits them, predicted in numpy
# ===================================================================================================================
class Post:
    """A fitted GP's posterior over S hyperparameter draws (S = 1 for the default GP), in numpy.

    Units: ``Yt`` are the model's targets (the twin's standardization, then BoTorch's outcome transform); ``from_t``
    maps back. Kernels from direct differences (``cdist``), so that a collapsed lengthscale can't make a valid kernel
    indefinite by rounding (PR 590); a Cholesky that fails anyway is retried with PR 590's jitter ladder, recorded."""

    def __init__(self, kind, X, Yt, ls, os_, noise, c, m_ot, s_ot, ymean, ystd, retries=None, ctx=None):
        self.kind = kind                                   # "rbf" (GP-BO) or "matern52" (SAAS)
        self.X, self.Yt = np.asarray(X, float), np.asarray(Yt, float)
        self.ls = np.atleast_2d(np.asarray(ls, float))
        self.S = self.ls.shape[0]
        self.os = np.asarray(os_, float).reshape(self.S)
        self.noise = np.asarray(noise, float).reshape(self.S)
        self.c = np.asarray(c, float).reshape(self.S)
        self.m_ot, self.s_ot, self.ymean, self.ystd = float(m_ot), float(s_ot), float(ymean), float(ystd)
        self.retries = retries if retries is not None else []
        self.ctx = ctx or {}
        self._factor()

    # ---- algebra
    def k(self, A, B, s):
        A = np.asarray(A, float) / self.ls[s]
        B = np.asarray(B, float) / self.ls[s]
        d2 = cdist(A, B, "sqeuclidean")
        if self.kind == "rbf":
            return self.os[s] * np.exp(-0.5 * d2)
        r = np.sqrt(d2)
        s5 = math.sqrt(5.0) * r
        return self.os[s] * (1.0 + s5 + 5.0 / 3.0 * d2) * np.exp(-s5)

    def _chol(self, K, s):
        try:
            return np.linalg.cholesky(K)
        except np.linalg.LinAlgError:
            pass
        md = float(np.mean(np.diag(K)))
        for j in JITTERS:
            try:
                L = np.linalg.cholesky(K + j * md * np.eye(len(K)))
                self.retries.append(dict(draw=int(s), n=int(len(K)), jitter=j * md, rel=j, **self.ctx))
                return L
            except np.linalg.LinAlgError:
                continue
        ev = float(np.linalg.eigvalsh(K).min())
        raise np.linalg.LinAlgError(f"not positive definite after jitter {JITTERS[-1]} x mean diagonal (draw {s}, "
                                    f"n {len(K)}, smallest eigenvalue {ev:.3g}, {self.ctx})")

    def _factor(self):
        n = len(self.X)
        self.L, self.alpha = [], []
        for s in range(self.S):
            K = self.k(self.X, self.X, s) + (self.noise[s] + 1e-8) * np.eye(n)
            L = self._chol(K, s)
            self.L.append(L)
            self.alpha.append(cho_solve((L, True), self.Yt - self.c[s]))

    def to_t(self, y):
        return ((np.asarray(y, float) - self.ymean) / self.ystd - self.m_ot) / self.s_ot

    @property
    def scale(self):
        return self.s_ot * self.ystd

    def from_t_mean(self, m):
        return (np.asarray(m) * self.s_ot + self.m_ot) * self.ystd + self.ymean

    # ---- predictions (model units, per draw)
    def draws(self, U, noise=True):
        """Per-draw predictive means and variances (S, M), model units; ``noise`` adds each draw's noise (the
        distribution of a new measurement, for scoring against measured values)."""
        U = np.asarray(U, float).reshape(-1, self.X.shape[1])
        mus, vs = [], []
        for s in range(self.S):
            Ks = self.k(U, self.X, s)
            mus.append(self.c[s] + Ks @ self.alpha[s])
            V = solve_triangular(self.L[s], Ks.T, lower=True)
            vs.append(np.maximum(self.os[s] - (V * V).sum(0), 1e-12) + (self.noise[s] if noise else 0.0))
        return np.array(mus), np.array(vs)

    def predict(self, U, noise=False):
        """Mixture mean and standard deviation, original units (``noise=False``: the latent function, as the
        planners' ``TinyGP``/``TinySAAS.predict``)."""
        mu, var = self.draws(U, noise)
        m = mu.mean(0)
        v = (var + mu ** 2).mean(0) - m ** 2
        return self.from_t_mean(m), np.sqrt(np.maximum(v, 1e-12)) * self.scale

    def loo(self):
        """Leave-one-out predictive means and variances (S, n), model units, at fixed hyperparameters: for each
        draw, mu_i = y_i - [K^-1 (y - c)]_i / [K^-1]_ii and var_i = 1 / [K^-1]_ii (the variance of a new
        measurement, noise included; Rasmussen and Williams 2006, eq. 5.12)."""
        mus, vs = [], []
        n = len(self.X)
        for s in range(self.S):
            Li = solve_triangular(self.L[s], np.eye(n), lower=True)
            dinv = (Li * Li).sum(0)
            mus.append(self.Yt - self.alpha[s] / dinv)
            vs.append(1.0 / dinv)
        return np.array(mus), np.array(vs)

    def lgo(self, grp):
        """Leave-one-group-out predictive means and variances (S, n), model units, at fixed hyperparameters (the
        block form of ``loo``): for group G and each draw, mu_G = y_G - B^-1 [K^-1 (y - c)]_G and the marginal
        variances diag(B^-1), with B = [K^-1]_GG. No refits: the cheap version of LOGO-CV a planner could run."""
        grp = np.asarray(grp)
        n = len(self.X)
        mus, vs = np.zeros((self.S, n)), np.zeros((self.S, n))
        for s in range(self.S):
            Li = solve_triangular(self.L[s], np.eye(n), lower=True)
            Kinv = Li.T @ Li
            for g in np.unique(grp):
                G = np.flatnonzero(grp == g)
                Binv = np.linalg.inv(Kinv[np.ix_(G, G)])
                mus[s, G] = self.Yt[G] - Binv @ self.alpha[s][G]
                vs[s, G] = np.diag(Binv)
        return mus, np.maximum(vs, 1e-12)

    def with_rows(self, Xn, yn):
        """Conditioned on extra rows (original units) at fixed hyperparameters: the kriging believer."""
        g = object.__new__(Post)
        g.__dict__.update(self.__dict__)
        Xn = np.asarray(Xn, float).reshape(-1, self.X.shape[1])
        if len(Xn) == 0:
            return g
        g.X = np.vstack([self.X, Xn])
        g.Yt = np.concatenate([self.Yt, self.to_t(np.asarray(yn, float).reshape(-1))])
        g.retries = self.retries
        g._factor()
        return g

    def spec(self):
        """Everything needed to rebuild this model (with the training data stored alongside)."""
        return dict(kind=self.kind, S=self.S, ls=_r(self.ls, 8), outputscale=_r(self.os, 8), noise=_r(self.noise, 10),
                    mean=_r(self.c, 8), m_ot=self.m_ot, s_ot=self.s_ot, ymean=self.ymean, ystd=self.ystd)


def _versions():
    import botorch
    import gpytorch
    import scipy
    import torch
    v = dict(python=sys.version.split()[0], numpy=np.__version__, scipy=scipy.__version__, torch=torch.__version__,
             botorch=botorch.__version__, gpytorch=gpytorch.__version__)
    try:
        import jax
        import numpyro
        v.update(jax=jax.__version__, numpyro=numpyro.__version__)
    except Exception:
        pass
    try:
        from importlib.metadata import version
        v["CBFV"] = version("CBFV")
    except Exception:
        pass
    from twin import repro as R
    v["cpu"] = R.cpu_model()
    v["pin"] = os.environ.get("TWIN_PIN")
    return v


def fit_gp(X, y, seed, ctx=None):
    """GP-BO's model: ``gp.Node.fit`` for kind 'gp' (targets standardized, ``SingleTaskGP``, ``fit_gpytorch_mll``)."""
    import torch
    from botorch.fit import fit_gpytorch_mll
    from botorch.models import SingleTaskGP
    from gpytorch.mlls import ExactMarginalLogLikelihood
    torch.manual_seed(int(seed))
    t0, c0 = time.perf_counter(), time.process_time()
    y = np.asarray(y, float)
    ymean, ystd = float(y.mean()), float(y.std() + 1e-6)
    m = SingleTaskGP(torch.tensor(X, dtype=torch.double),
                     torch.tensor(((y - ymean) / ystd).reshape(-1, 1), dtype=torch.double))
    ok = True
    try:
        fit_gpytorch_mll(ExactMarginalLogLikelihood(m.likelihood, m))
    except Exception:
        ok = False
    m.eval()
    ck = m.covar_module
    base = getattr(ck, "base_kernel", ck)
    ls = base.lengthscale.detach().numpy().reshape(1, -1).astype(float)
    os_ = float(ck.outputscale.detach().numpy().reshape(-1)[0]) if hasattr(ck, "outputscale") else 1.0
    ot = getattr(m, "outcome_transform", None)
    Xt = m.train_inputs[0].detach().numpy().astype(float)
    Yt = m.train_targets.detach().numpy().astype(float).reshape(-1)
    post = Post("rbf", Xt, Yt, ls, [os_], [float(m.likelihood.noise.detach().numpy().reshape(-1)[0])],
                [float(m.mean_module.constant.detach().numpy().reshape(-1)[0])],
                float(ot.means.detach().numpy().reshape(-1)[0]) if ot is not None else 0.0,
                float(ot.stdvs.detach().numpy().reshape(-1)[0]) if ot is not None else 1.0, ymean, ystd, ctx=ctx)
    info = dict(wall_s=round(time.perf_counter() - t0, 3), cpu_s=round(time.process_time() - c0, 3), fit_ok=ok,
                seed=int(seed))
    return post, info, m


def fit_saas(X, y, seed, ctx=None):
    """SAASBO's model: ``saas6.SaasNode.fit`` (targets standardized, ``SaasFullyBayesianSingleTaskGP``, a NUTS chain at
    BoTorch's defaults via ``saas6.fit_nuts``, which also returns the chain's diagnostics)."""
    from twin.opt import saas6
    y = np.asarray(y, float)
    ymean, ystd = float(y.mean()), float(y.std() + 1e-6)
    m = saas6.saas_model(X, (y - ymean) / ystd)
    cfg = saas6.nuts_setting()
    res = saas6.fit_nuts(m, seed=int(seed), warmup=cfg["warmup"], samples=cfg["samples"], thinning=cfg["thinning"],
                         max_tree_depth=cfg["max_tree_depth"])
    Xt = m.train_inputs[0].detach().numpy().astype(float)
    Xt = Xt[0] if Xt.ndim == 3 else Xt
    Yt = m.train_targets.detach().numpy().astype(float)
    Yt = Yt[0] if Yt.ndim == 2 else Yt
    ck = m.covar_module
    base = getattr(ck, "base_kernel", ck)
    ls = base.lengthscale.detach().numpy().reshape(-1, Xt.shape[1]).astype(float)
    S = ls.shape[0]
    os_ = ck.outputscale.detach().numpy().reshape(-1).astype(float) if hasattr(ck, "outputscale") else np.ones(S)
    noise = m.likelihood.noise.detach().numpy().reshape(S, -1)[:, 0].astype(float)
    c = m.mean_module.constant.detach().numpy().reshape(-1).astype(float) * np.ones(S)
    ot = getattr(m, "outcome_transform", None)
    post = Post("matern52", Xt, Yt, ls, os_, noise, c,
                float(ot.means.detach().numpy().reshape(-1)[0]) if ot is not None else 0.0,
                float(ot.stdvs.detach().numpy().reshape(-1)[0]) if ot is not None else 1.0, ymean, ystd, ctx=ctx)
    info = dict(wall_s=res["wall_s"], cpu_s=res["cpu_s"], nuts=res["nuts"], seed=int(seed),
                defaults=os.environ.get("TWIN_SAAS_NUTS") is None)
    return post, info, m


def fit(model, X, y, seed, ctx=None):
    return (fit_gp if model == "gp" else fit_saas)(X, y, seed, ctx)


def check_against_botorch(post, m, U):
    """The numpy posterior against BoTorch's own, latent mean and variance (a sanity check, recorded)."""
    import torch
    with torch.no_grad():
        p = m.posterior(torch.as_tensor(U, dtype=torch.double))
        mu = p.mean.squeeze(-1).numpy()
        var = p.variance.squeeze(-1).numpy()
    if mu.ndim == 2:                                       # fully Bayesian: (draws, M)
        mm = mu.mean(0)
        vv = (var + mu ** 2).mean(0) - mm ** 2
        mu, var = mm, vv
    mu = mu * post.ystd + post.ymean
    sd = np.sqrt(np.maximum(var, 1e-12)) * post.ystd
    m2, s2 = post.predict(U)
    return dict(max_abs_mean=float(np.max(np.abs(mu - m2))), max_abs_sd=float(np.max(np.abs(sd - s2))))


# ===================================================================================================================
# scoring
# ===================================================================================================================
def mixture_scores(mu_t, var_t, y, post):
    """Scores of predictive mixtures (S, M) in model units against measured values y (original units): the mixture's
    mean and standard deviation (original units), log predictive density (original units), and the 95 % interval
    (the mixture's 2.5 and 97.5 % quantiles, by bisection)."""
    mu_t, var_t = np.atleast_2d(mu_t), np.atleast_2d(var_t)
    y = np.asarray(y, float)
    yt = post.to_t(y)
    sd_t = np.sqrt(var_t)
    m = mu_t.mean(0)
    v = (var_t + mu_t ** 2).mean(0) - m ** 2
    dens = norm.pdf(yt[None, :], mu_t, sd_t).mean(0)
    lpd = np.log(np.maximum(dens, 1e-300)) - math.log(post.scale)

    def q(p):
        lo = (mu_t - 8 * sd_t).min(0)
        hi = (mu_t + 8 * sd_t).max(0)
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            cdf = norm.cdf(mid[None, :], mu_t, sd_t).mean(0)
            lo = np.where(cdf < p, mid, lo)
            hi = np.where(cdf < p, hi, mid)
        return 0.5 * (lo + hi)

    lo, hi = q(0.025), q(0.975)
    return dict(mu=post.from_t_mean(m), sd=np.sqrt(np.maximum(v, 1e-12)) * post.scale, lpd=lpd,
                lo=post.from_t_mean(lo), hi=post.from_t_mean(hi))


def metrics(y, sc, top=None):
    """RMSE, Spearman's rho, mean LPD, 95 % coverage; and the RMSE on the rows in ``top`` (the top-scoring tenth)."""
    y = np.asarray(y, float)
    mu, lpd = np.asarray(sc["mu"]), np.asarray(sc["lpd"])
    cov = (y >= np.asarray(sc["lo"])) & (y <= np.asarray(sc["hi"]))
    out = dict(n=int(len(y)), rmse=float(np.sqrt(np.mean((mu - y) ** 2))), lpd=float(np.mean(lpd)),
               coverage95=float(np.mean(cov)), mean_sd=float(np.mean(sc["sd"])))
    if len(y) >= 3 and np.std(y) > 0 and np.std(mu) > 0:
        out["spearman"] = float(spearmanr(mu, y).statistic)
    else:
        out["spearman"] = None
    if top is not None and len(top):
        t = np.asarray(top, int)
        out["top_rmse"] = float(np.sqrt(np.mean((mu[t] - y[t]) ** 2)))
        out["top_bias"] = float(np.mean(mu[t] - y[t]))
        out["top_n"] = int(len(t))
    return out


def top_rows(y, share=TOP_SHARE, k_min=3):
    y = np.asarray(y, float)
    k = max(k_min, int(math.ceil(share * len(y))))
    order = np.argsort(-y, kind="stable")[:k]
    return np.sort(order[y[order] > 0]) if (y[order] > 0).any() else np.sort(order)


# ===================================================================================================================
# groups for LOGO-CV
# ===================================================================================================================
def groups(designs, elements, g_max=8, min_share=1 / 20, min_rows=3):
    """Alloy families for LOGO-CV. A family is the exact set of alloying elements switched on (above zero; the space's
    repair zeroes anything below the 0.05 wt% floor), so every repeat of an alloy is in its family's group.

    The campaigns' data are lopsided: once a planner finds a family that works it perturbs it (amounts, and one minor
    element on or off), so a few families hold most rows and the rest are one-offs (initial Sobol designs, the global
    half of the candidate pool). So: each of the ``g_max - 1`` largest families with at least max(3, n/20) rows is its
    own group, and every other row goes into one group, "other families", which is the fold that asks for families
    the model has not seen at all. If that group would have fewer than 3 rows, its rows join the family most similar
    to theirs (Jaccard similarity of the element sets). If no family is big enough (small n), the rows are clustered
    instead: average-linkage clustering on the Jaccard distance between element sets, cut into min(g_max, n/3)
    clusters, any cluster under 3 rows merged into the most similar. Returns (group index per row, labels)."""
    import collections

    from scipy.cluster.hierarchy import fcluster, linkage
    n = len(designs)
    fam = [frozenset(e for e in elements if d.get(e, 0.0) > 0) for d in designs]
    need = max(min_rows, int(math.ceil(min_share * n)))
    cnt = collections.Counter(fam)

    def jac(a, b):
        return len(a & b) / len(a | b) if (a | b) else 1.0

    big = [f for f, c in sorted(cnt.items(), key=lambda kv: (-kv[1], ",".join(sorted(kv[0])))) if c >= need]
    big = big[:g_max - 1]
    labels = []
    if big:
        lab = np.array([big.index(f) if f in big else len(big) for f in fam])
        rest = np.flatnonzero(lab == len(big))
        if 0 < len(rest) < min_rows:
            for i in rest:
                lab[i] = max(range(len(big)), key=lambda k: (jac(fam[i], big[k]), -k))
        for k, f in enumerate(big):
            labels.append(dict(label="+".join(sorted(f)), rows=int((lab == k).sum()), families=1, kind="family"))
        if (lab == len(big)).any():
            fams = {fam[i] for i in np.flatnonzero(lab == len(big))}
            labels.append(dict(label=f"other families ({len(fams)})", rows=int((lab == len(big)).sum()),
                               families=len(fams), kind="others"))
    else:
        k = max(1, min(g_max, n // min_rows))
        if k < 2 or len(cnt) < 2:
            lab = np.zeros(n, int)
        else:
            B = np.array([[e in f for e in elements] for f in fam], bool)
            lab = fcluster(linkage(B, method="average", metric="jaccard"), k, criterion="maxclust") - 1
            J = np.array([[jac(a, b) for b in fam] for a in fam])
            while True:
                ids, c_ = np.unique(lab, return_counts=True)
                if len(ids) < 2 or c_.min() >= min_rows:
                    break
                g = min(ids[c_ == c_.min()], key=lambda h: np.flatnonzero(lab == h).min())
                rest_ = [h for h in ids if h != g]
                lab[lab == g] = rest_[int(np.argmax([J[np.ix_(lab == g, lab == h)].mean() for h in rest_]))]
            _, lab = np.unique(lab, return_inverse=True)
            order = np.argsort([np.flatnonzero(lab == g).min() for g in range(lab.max() + 1)])
            remap = np.empty_like(order)
            remap[order] = np.arange(len(order))
            lab = remap[lab]
        for g in range(lab.max() + 1):
            rows = np.flatnonzero(lab == g)
            c2 = collections.Counter(e for i in rows for e in fam[i])
            common = sorted([e for e, c in c2.items() if c >= 0.5 * len(rows)], key=lambda e: (-c2[e], e))
            labels.append(dict(label="cluster: " + ("+".join(common) if common else "(mixed)"), rows=int(len(rows)),
                               families=len({fam[i] for i in rows}), kind="cluster"))
    return lab.astype(int), labels


# ===================================================================================================================
# importances and collapse
# ===================================================================================================================
def importances(post):
    """Ax's ``feature_importances`` convention for a BoTorch GP: inverse lengthscales (for a fully Bayesian model,
    the inverse of BoTorch's ``median_lengthscale``), normalized here to sum to 1; and the same for every draw."""
    inv = 1.0 / post.ls
    med = 1.0 / np.median(post.ls, axis=0)
    per = inv / inv.sum(1, keepdims=True)
    return dict(median=_r(med / med.sum(), 6), per_draw=_r(per, 5))


def sobol_designs(key, N=SOBOL_N, seed=557):
    """Saltelli's design for the d design inputs: A, B and the d matrices AB_j (A with column j from B), each turned
    into designs by ``oracle_inputs`` (the distribution the oracle's own Sobol indices use)."""
    from twin import spaces
    d = spaces.SPACES[key].dim
    r = np.random.default_rng(seed)
    A, B = r.random((N, d)), r.random((N, d))
    U = [A, B] + [np.where(np.arange(d)[None, :] == j, B, A) for j in range(d)]
    return [oracle_inputs(key, u) for u in U]


def sobol_model(post, Xs):
    """First-order and total Sobol indices of the posterior mean with respect to the design's own inputs (Saltelli
    2010 first-order, Jansen total), the inputs drawn as for the oracle's (``oracle_inputs``): the model's belief about
    what moves the utility, on the scale the oracle's indices are on. ``Xs``: (d + 2, N, p) model inputs for A, B
    and every AB_j. With a few hundred base points the estimates are noisy; the ranking is what is compared."""
    f = np.array([post.predict(X)[0] for X in Xs])
    fA, fB, fAB = f[0], f[1], f[2:]
    var = float(np.var(np.concatenate([fA, fB])))
    if var <= 0:
        z = np.zeros(len(fAB))
        return dict(S1=_r(z), ST=_r(z), var=var, N=int(len(fA)))
    S1 = np.array([np.mean(fB * (fj - fA)) for fj in fAB]) / var
    ST = np.array([0.5 * np.mean((fA - fj) ** 2) for fj in fAB]) / var
    return dict(S1=_r(S1, 5), ST=_r(ST, 5), var=var, N=int(len(fA)))


def bare_cholesky_fails(post, s):
    """Whether round 6g's ``TinySAAS._factor`` (expanded squared distances, noise + 1e-8, one bare Cholesky) would
    raise on this draw's training matrix: the crash PR 590 fixed."""
    A = post.X / post.ls[s]
    d2 = (A * A).sum(-1)[:, None] + (A * A).sum(-1)[None, :] - 2.0 * A @ A.T
    r = np.sqrt(np.maximum(d2, 0.0))
    s5 = math.sqrt(5.0) * r
    K = post.os[s] * (1.0 + s5 + 5.0 / 3.0 * r * r) * np.exp(-s5) + (post.noise[s] + 1e-8) * np.eye(len(A))
    try:
        np.linalg.cholesky(K)
        return False
    except np.linalg.LinAlgError:
        return True


def collapse(post, names=None):
    """Per draw: the shortest lengthscale and its column, the noise, whether it is below ``COLLAPSE_LS`` and whether
    the planner's bare Cholesky would have failed on it."""
    out = []
    for s in range(post.S):
        j = int(np.argmin(post.ls[s]))
        out.append(dict(draw=s, min_ls=float(post.ls[s, j]), col=int(j), name=None if names is None else names[j],
                        noise=float(post.noise[s]), collapsed=bool(post.ls[s, j] < COLLAPSE_LS),
                        bare_chol_fails=bool(post.kind == "matern52" and bare_cholesky_fails(post, s))))
    return out


# ===================================================================================================================
# the oracle
# ===================================================================================================================
_CAMPS = {}


def true_u(key, seed, designs, draws=ORACLE_DRAWS):
    """The oracle's utility of making each design at its own settings (``oracle.true_utility`` with no process grid),
    the mean of ``draws`` draws of the atomizer's and the build's scatter, the same draws for every design."""
    from twin import oracle
    if (key, seed) not in _CAMPS:
        _CAMPS[(key, seed)] = oracle._camp(key, seed)
    camp = _CAMPS[(key, seed)]
    out = []
    for d in designs:
        us = [oracle.true_utility(camp, d, [dict()], np.random.default_rng([557, k]))[0] for k in range(draws)]
        out.append(float(np.mean(us)))
    return np.array(out)


def picks(post, Xc, cost, Xp, best, k=3):
    """The planner's acquisition (``policies3.GPBO3.propose``): the kriging believer for designs in flight, then k
    picks by expected improvement per dollar on the latent posterior's mixture mean and sd, each pick added at its
    predicted mean before the next. Returns the picks, and the first round's EI, mean and sd for every candidate."""
    g = post
    if len(Xp):
        g = g.with_rows(Xp, g.predict(Xp)[0])
    cost = np.array(cost, float).copy()
    out, first = [], None
    for r in range(k):
        mu, sd = g.predict(Xc)
        z = (mu - best) / np.maximum(sd, 1e-9)
        ei = np.maximum((mu - best) * norm.cdf(z) + sd * norm.pdf(z), 1e-12)
        score = ei / cost
        if first is None:
            first = dict(mu=_r(mu), sd=_r(sd), ei=_r(ei, 9), score=_r(score, 12))
        j = int(np.argmax(score))
        out.append(j)
        g = g.with_rows(Xc[j:j + 1], mu[j:j + 1])
        cost[j] = np.inf
    return out, first


# ===================================================================================================================
# one dataset at one size
# ===================================================================================================================
def analyse(ds, fs, s_req, n, models=("gp", "saas"), do_logo=True, do_sobol=True, feat=None, log=print):
    rows = ds["rows"]
    designs = [r["design"] for r in rows]
    y_all = np.array([r["y"] for r in rows], float)
    feat = feat or Featurizer(ds["key"], ds["seed"], designs)
    X_all = feat(fs, designs, raw=[r["x"] for r in rows])
    names = feat.names(fs)
    d = X_all.shape[1]
    tr = np.arange(n)
    nx = np.arange(n, min(n + NEXT_B, len(rows)))
    X, y = X_all[tr], y_all[tr]
    grp, glabels = groups(designs[:n], feat.sp.elements)
    out = dict(dataset=ds["name"], run_id=ds["run_id"], lab=ds["lab"], policy=ds["policy"], seed=ds["seed"],
               key=ds["key"], fs=fs, size_requested=s_req, n=int(n), d=int(d), names=names, versions=_versions(),
               rows=dict(i=[int(r["i"]) for r in rows[:n + len(nx)]], did=[r["did"] for r in rows[:n + len(nx)]],
                         y=_r(y_all[:n + len(nx)], 6), t_h=[r["t_h"] for r in rows[:n + len(nx)]]),
               X=_r(X_all[:n + len(nx)], 7), next_rows=nx.tolist(),
               groups=dict(of_row=grp.tolist(), labels=glabels),
               top_train=top_rows(y).tolist(), models={})
    if fs != "raw":
        out["features"] = dict(elem_all=feat.n_elem_all, elem_nonconstant=feat.n_elem_nonconst,
                               elem_kept=len(feat.elem_names), calphad=feat.calphad_names)
    # the candidate list the planner had at this decision, if one was kept at n
    cl = next((c for c in ds["cands"] if c["n"] == n), None)
    if cl is not None:
        Xc = feat(fs, cl["designs"], raw=cl["x"])
        Xp = np.array(cl["inflight"], float) if cl["inflight"] else np.zeros((0, len(feat.sp.names())))
        if len(Xp) and fs != "raw":                     # in flight: features from the decoded designs
            Xp = feat(fs, [feat.sp.decode(x) for x in Xp])
        tu = true_u(ds["key"], ds["seed"], cl["designs"])
        planner = []
        for p in cl["picks"]:
            dist = np.abs(np.array(cl["x"]) - np.array(p["x"])).max(1)
            planner.append(int(np.argmin(dist)) if dist.min() < 1e-6 else None)
        out["candidates"] = dict(t_h=cl["t_h"], n=cl["n"], best_obs=cl["best"], cost=cl["cost"], true_u=_r(tu, 5),
                                 n_inflight=len(cl["inflight"]), planner_picks=planner,
                                 planner_pick_true_u=[None if j is None else float(tu[j]) for j in planner],
                                 best_true_u=float(tu.max()), q90_true_u=float(np.quantile(tu, 0.9)),
                                 mean_true_u=float(tu.mean()), frac_zero=float((tu <= 0).mean()))
    for mname in models:
        t0 = time.time()
        seed = 557 + ds["seed"] * 1000 + n
        post, info, m = fit(mname, X, y, seed, ctx=dict(dataset=ds["name"], fs=fs, n=int(n), fit="main"))
        M = dict(fit=info, model=post.spec(), train_rows=int(n), check=check_against_botorch(post, m, X_all[nx[:8]])
                 if len(nx) else None)
        del m
        # LOO, closed form
        lm, lv = post.loo()
        sc = mixture_scores(lm, lv, y, post)
        M["loo"] = dict(pred=dict(mu=_r(sc["mu"]), sd=_r(sc["sd"]), lo=_r(sc["lo"]), hi=_r(sc["hi"]),
                                  lpd=_r(sc["lpd"])),
                        metrics=metrics(y, sc, out["top_train"]), method="closed form at the fitted hyperparameters")
        # the next results
        if len(nx):
            mu_t, var_t = post.draws(X_all[nx], noise=True)
            sc = mixture_scores(mu_t, var_t, y_all[nx], post)
            M["next"] = dict(pred=dict(mu=_r(sc["mu"]), sd=_r(sc["sd"]), lo=_r(sc["lo"]), hi=_r(sc["hi"]),
                                       lpd=_r(sc["lpd"])),
                             metrics=metrics(y_all[nx], sc, top_rows(y_all[nx], 0.2, 1)))
        # importances, collapse
        M["importance"] = importances(post)
        if do_sobol:
            M["sobol_model"] = sobol_model(post, feat.sobol_X(fs))
        M["collapse"] = collapse(post, names)
        # picks on the planner's candidate list
        if cl is not None:
            pk, first = picks(post, Xc, cl["cost"], Xp, float(cl["best"]))
            tu = np.array(out["candidates"]["true_u"])
            M["picks"] = dict(idx=pk, true_u=[float(tu[j]) for j in pk], first_round=first,
                              rank_of_picks=[int((tu > tu[j]).sum()) + 1 for j in pk],
                              spearman_score_vs_true=float(spearmanr(first["score"], tu).statistic)
                              if np.std(tu) > 0 else None,
                              spearman_mu_vs_true=float(spearmanr(first["mu"], tu).statistic) if np.std(tu) > 0
                              else None)
            # the same without the designs in flight: GP-BO's and SAASBO's private in-flight set never drops a design
            # that failed on the way (issue 591), so most of it is stale; this is the pick without that distortion
            pk2, _ = picks(post, Xc, cl["cost"], np.zeros((0, d)), float(cl["best"]))
            M["picks_no_inflight"] = dict(idx=pk2, true_u=[float(tu[j]) for j in pk2],
                                          rank_of_picks=[int((tu > tu[j]).sum()) + 1 for j in pk2])
        # LOGO, refit for every group
        if do_logo and len(glabels) > 1:
            folds, mu_all, var_all = [], {}, {}
            pred = dict(mu=np.zeros(n), sd=np.zeros(n), lo=np.zeros(n), hi=np.zeros(n), lpd=np.zeros(n))
            for g in range(len(glabels)):
                te = np.flatnonzero(grp == g)
                trn = np.flatnonzero(grp != g)
                if len(trn) < 3:
                    continue
                p2, i2, _ = fit(mname, X[trn], y[trn], seed + 17 * (g + 1),
                                ctx=dict(dataset=ds["name"], fs=fs, n=int(n), fit=f"logo{g}"))
                mu_t, var_t = p2.draws(X[te], noise=True)
                sc = mixture_scores(mu_t, var_t, y[te], p2)
                for kk in pred:
                    pred[kk][te] = sc[kk]
                folds.append(dict(group=g, test=te.tolist(), fit=i2, model=p2.spec(), collapse=collapse(p2, names),
                                  retries=p2.retries))
            done = np.isin(grp, [f["group"] for f in folds])
            sc = {kk: v[done] for kk, v in pred.items()}
            topm = np.flatnonzero(np.isin(np.arange(n)[done], out["top_train"]))
            M["logo"] = dict(pred={kk: _r(v) for kk, v in pred.items()}, rows_scored=np.flatnonzero(done).tolist(),
                             metrics=metrics(y[done], sc, topm), folds=folds)
        M["retries"] = post.retries
        M["wall_s"] = round(time.time() - t0, 1)
        out["models"][mname] = M
        lm_ = M["loo"]["metrics"]
        lg = M.get("logo", {}).get("metrics", {})
        log(f"  {ds['name']} {fs} n={n} {mname}: LOO rmse {lm_['rmse']:.3f} lpd {lm_['lpd']:.2f} cov "
            f"{lm_['coverage95']:.2f} | LOGO rmse {lg.get('rmse', float('nan')):.3f} lpd "
            f"{lg.get('lpd', float('nan')):.2f} | {M['wall_s']:.0f} s", flush=True)
    return out


def rebuild(path, model="saas", fold=None):
    """The fitted model kept in a result file, rebuilt as the numpy posterior the checks used (``Post``): every draw's
    hyperparameters, the training rows (the inputs as analysed, rounded to 7 decimals) and the target transforms.
    ``fold``: a LOGO fold's model instead of the main fit. ``post.predict(X)`` then gives the mixture's mean and sd in
    utility units for inputs ``X`` of the same feature set (``r["names"]``)."""
    r = load_run(path)
    M = r["models"][model]
    spec = M["model"] if fold is None else M["logo"]["folds"][fold]["model"]
    n = r["n"]
    X = np.array(r["X"][:n], float)
    y = np.array(r["rows"]["y"][:n], float)
    if fold is not None:
        keep = np.setdiff1d(np.arange(n), M["logo"]["folds"][fold]["test"])
        X, y = X[keep], y[keep]
    Yt = ((y - spec["ymean"]) / spec["ystd"] - spec["m_ot"]) / spec["s_ot"]
    return Post(spec["kind"], X, Yt, spec["ls"], spec["outputscale"], spec["noise"], spec["mean"], spec["m_ot"],
                spec["s_ot"], spec["ymean"], spec["ystd"])


def botorch_model(path, model="saas"):
    """A result file's main fit as BoTorch's own model, hyperparameters set from the file: ``SingleTaskGP`` (GP-BO's)
    or ``SaasFullyBayesianSingleTaskGP`` with its 16 draws (SAASBO's), on the training rows as analysed and the
    targets standardized as the planners do. Returns the model (in eval mode) and the numpy posterior it should
    match (``rebuild``)."""
    import torch
    r = load_run(path)
    spec = r["models"][model]["model"]
    n = r["n"]
    X = torch.tensor(np.array(r["X"][:n], float), dtype=torch.double)
    y = np.array(r["rows"]["y"][:n], float)
    Y = torch.tensor(((y - spec["ymean"]) / spec["ystd"]).reshape(-1, 1), dtype=torch.double)
    t = lambda v: torch.as_tensor(np.asarray(v, float), dtype=torch.double)
    if model == "gp":
        from botorch.models import SingleTaskGP
        m = SingleTaskGP(X, Y)
        ck = m.covar_module
        base = getattr(ck, "base_kernel", ck)
        base.lengthscale = t(spec["ls"]).reshape(base.lengthscale.shape)
        if hasattr(ck, "outputscale"):
            ck.outputscale = t(spec["outputscale"]).reshape(ck.outputscale.shape)
        m.likelihood.noise = t(spec["noise"]).reshape(m.likelihood.noise.shape)
        m.mean_module.constant = t(spec["mean"]).reshape(m.mean_module.constant.shape)
    else:
        from botorch.models.fully_bayesian import SaasFullyBayesianSingleTaskGP
        m = SaasFullyBayesianSingleTaskGP(X, Y)
        m.load_mcmc_samples(dict(lengthscale=t(spec["ls"]), outputscale=t(spec["outputscale"]), noise=t(spec["noise"]),
                                 mean=t(spec["mean"])))
    m.eval()
    return m, rebuild(path, model)


def cmd_export(a):
    """Every size's main fit (not the folds') as a BoTorch model: ``models/<dataset>/<features>/n<size>_<model>.pt``
    holds the ``state_dict``, the training inputs and standardized targets, the input names and the targets'
    standardization, and the check against the numpy posterior the checks used. Load with ``torch.load`` and
    ``model.load_state_dict`` after building the same class on the same tensors, or with ``botorch_model``."""
    import torch
    out = []
    for pth in sorted(glob.glob(str(RESULTS / "*" / "*" / "n*.json.xz"))):
        if Path(pth).parent.name in ("picks", "loocheck"):
            continue
        r = load_run(pth)
        for m in r["models"]:
            q = HERE / "models" / r["dataset"] / r["fs"] / f"n{r['n']:04d}_{m}.pt"
            if q.exists() and not a.force:
                continue
            bm, post = botorch_model(pth, m)
            U = np.array(r["X"][:r["n"]], float)
            if r.get("next_rows"):
                U = np.vstack([U, np.array(r["X"][r["n"]:r["n"] + NEXT_B], float)])
            chk = check_against_botorch(post, bm, U)
            q.parent.mkdir(parents=True, exist_ok=True)
            torch.save(dict(model_class=type(bm).__name__, state_dict=bm.state_dict(),
                            train_X=bm.train_inputs[0].detach().clone(),
                            train_Y_standardized=torch.tensor(((np.array(r["rows"]["y"][:r["n"]], float)
                                                                 - post.ymean) / post.ystd).reshape(-1, 1)),
                            y_mean=post.ymean, y_std=post.ystd, names=r["names"], dataset=r["dataset"],
                            features=r["fs"], n=r["n"], source=str(Path(pth).relative_to(HERE)),
                            check_vs_numpy=chk, versions=r.get("versions")), q)
            out.append(dict(file=str(q.relative_to(HERE)), **chk))
            print(q.relative_to(HERE), chk, flush=True)
    if out:
        print("largest mean difference", max(o["max_abs_mean"] for o in out), "sd", max(o["max_abs_sd"] for o in out))
    # an index of every saved model, with its check against the numpy posterior (training rows and the next 25)
    idx = []
    for q in sorted((HERE / "models").glob("*/*/*.pt")):
        d = torch.load(q, weights_only=False)
        idx.append(dict(file=str(q.relative_to(HERE)), bytes=q.stat().st_size, dataset=d["dataset"],
                        features=d["features"], n=d["n"], model_class=d["model_class"], **d["check_vs_numpy"]))
    if idx:
        (HERE / "models" / "index.json").write_text(json.dumps(idx, indent=1))
        print(f"models/index.json: {len(idx)} models, {sum(x['bytes'] for x in idx) / 1e6:.1f} MB")


def result_path(ds, fs, n):
    return RESULTS / ds["name"] / fs / f"n{n:04d}.json.xz"


def cmd_run(a):
    paths = sorted(set(p for g in a.data for p in glob.glob(g)))
    dss = [ds for ds in datasets(paths, metals=a.metals) if not a.only or ds["name"] in a.only]
    for ds in dss:
        feat = None
        for fs in a.fs:
            for s, n in sizes_for(ds, a.sizes):
                p = result_path(ds, fs, n)
                if p.exists() and not a.force:
                    continue
                if feat is None:
                    feat = Featurizer(ds["key"], ds["seed"], [r["design"] for r in ds["rows"]])
                p.parent.mkdir(parents=True, exist_ok=True)
                t0 = time.time()
                res = analyse(ds, fs, s, n, models=a.models, do_logo=not a.no_logo, feat=feat)
                res["wall_s"] = round(time.time() - t0, 1)
                tmp = p.with_suffix(".tmp")
                with lzma.open(tmp, "wt") as fh:
                    json.dump(res, fh, default=float)
                os.replace(tmp, p)
                print(f"{ds['name']} {fs} n={n}: written ({res['wall_s']:.0f} s)", flush=True)


# ===================================================================================================================
# the shortcut checked: closed-form LOO against refitting for every point
# ===================================================================================================================
def cmd_loocheck(a):
    paths = sorted(set(p for g in a.data for p in glob.glob(g)))
    out = []
    for ds in datasets(paths, metals=a.metals):
        if a.only and ds["name"] not in a.only:
            continue
        n = a.size
        if len(ds["rows"]) < n:
            continue
        designs = [r["design"] for r in ds["rows"][:n]]
        X = np.array([r["x"] for r in ds["rows"][:n]], float)
        y = np.array([r["y"] for r in ds["rows"][:n]], float)
        for mname in a.models:
            seed = 557 + ds["seed"] * 1000 + n
            post, info, _ = fit(mname, X, y, seed)
            lm, lv = post.loo()
            short = mixture_scores(lm, lv, y, post)
            full = dict(mu=np.zeros(n), sd=np.zeros(n), lo=np.zeros(n), hi=np.zeros(n), lpd=np.zeros(n))
            t0 = time.time()
            fits = []
            for i in range(n):
                keep = np.arange(n) != i
                p2, i2, _ = fit(mname, X[keep], y[keep], seed + 31 * (i + 1))
                mu_t, var_t = p2.draws(X[i:i + 1], noise=True)
                sc = mixture_scores(mu_t, var_t, y[i:i + 1], p2)
                for kk in full:
                    full[kk][i] = sc[kk][0]
                fits.append(dict(i=i, model=p2.spec(), fit=i2))
            top = top_rows(y)
            rec = dict(dataset=ds["name"], n=n, model=mname, shortcut=metrics(y, short, top),
                       refit=metrics(y, full, top), refit_wall_s=round(time.time() - t0, 1),
                       per_row=dict(y=_r(y), short_mu=_r(short["mu"]), short_sd=_r(short["sd"]),
                                    refit_mu=_r(full["mu"]), refit_sd=_r(full["sd"]),
                                    short_lpd=_r(short["lpd"]), refit_lpd=_r(full["lpd"])),
                       mean_abs_mu_diff=float(np.mean(np.abs(short["mu"] - full["mu"]))),
                       spearman_mu=float(spearmanr(short["mu"], full["mu"]).statistic),
                       main_fit=info, main_model=post.spec(), fold_fits=fits, versions=_versions())
            out.append(rec)
            print(f"loocheck {ds['name']} n={n} {mname}: shortcut rmse {rec['shortcut']['rmse']:.4f} lpd "
                  f"{rec['shortcut']['lpd']:.3f} cov {rec['shortcut']['coverage95']:.2f} | refit rmse "
                  f"{rec['refit']['rmse']:.4f} lpd {rec['refit']['lpd']:.3f} cov {rec['refit']['coverage95']:.2f} | "
                  f"mean |diff| {rec['mean_abs_mu_diff']:.4f} ({rec['refit_wall_s']:.0f} s)", flush=True)
            p = HERE / "results" / "loocheck" / f"{ds['name']}_n{n}_{mname}.json.xz"
            p.parent.mkdir(parents=True, exist_ok=True)
            with lzma.open(p, "wt") as fh:
                json.dump(rec, fh, default=float)
    return out


# ===================================================================================================================
# the oracle's own sensitivity
# ===================================================================================================================
def oracle_inputs(key, U):
    """Designs from points of the unit cube with independent inputs: each element switched on with probability p (its
    share of the space's mean k: 5 of 15 for aluminum, 3.5 of 8 for copper) at an amount uniform between the 0.05 wt%
    floor and its bound, each process setting uniform (log-uniform where the space says so), then the space's repair
    (its caps and rules). An element's amount is then a function of its own coordinate alone, so Sobol's estimators
    apply; the repair's caps couple elements inside the utility, as they do for every design a lab makes."""
    from twin import spaces
    sp = spaces.SPACES[key]
    ne = len(sp.elements)
    p_on = 5.0 / 15.0 if key == "flaime_al" else 3.5 / 8.0
    out = []
    for u in U:
        d = {}
        for i, e in enumerate(sp.elements):
            lo, hi = sp.bounds[e]
            if u[i] < 1.0 - p_on:
                d[e] = 0.0
            else:
                t = (u[i] - (1.0 - p_on)) / p_on
                d[e] = sp.floor + t * (hi - sp.floor)
        for j, v in enumerate(sp.process):
            d[v.name] = float(v.from_unit(u[ne + j]))
        out.append(sp.repair(d))
    return out


def cmd_sobol(a):
    from twin import oracle, spaces
    res = {}
    for key in a.keys:
        sp = spaces.SPACES[key]
        d = sp.dim
        N = a.N
        t0 = time.time()
        r = np.random.default_rng(557)
        A, B = r.random((N, d)), r.random((N, d))
        camp = oracle._camp(key, 0)

        def f(U):
            ds_ = oracle_inputs(key, U)
            vals = []
            for i, dd in enumerate(ds_):
                us = [oracle.true_utility(camp, dd, [dict()], np.random.default_rng([557, k]))[0]
                      for k in range(a.draws)]
                vals.append(np.mean(us))
            return np.array(vals)

        fA, fB = f(A), f(B)
        var = np.var(np.concatenate([fA, fB]))
        S1, ST = np.zeros(d), np.zeros(d)
        # bootstrap over the N base rows for the indices' uncertainty
        fAB = []
        for j in range(d):
            ABj = A.copy()
            ABj[:, j] = B[:, j]
            fAB.append(f(ABj))
        fAB = np.array(fAB)
        for j in range(d):
            S1[j] = np.mean(fB * (fAB[j] - fA)) / var
            ST[j] = 0.5 * np.mean((fA - fAB[j]) ** 2) / var
        bs = np.random.default_rng(1)
        boot = []
        for _ in range(200):
            idx = bs.integers(0, N, N)
            v = np.var(np.concatenate([fA[idx], fB[idx]]))
            boot.append([0.5 * np.mean((fA[idx] - fAB[j][idx]) ** 2) / v for j in range(d)])
        boot = np.array(boot)
        res[key] = dict(names=sp.names(), N=N, draws=a.draws, var=float(var), mean=float(np.mean(fA)),
                        frac_zero=float(np.mean(fA <= 0)), S1=_r(S1, 5), ST=_r(ST, 5),
                        ST_lo=_r(np.quantile(boot, 0.05, 0), 5), ST_hi=_r(np.quantile(boot, 0.95, 0), 5),
                        evaluations=int(N * (d + 2) * a.draws), wall_s=round(time.time() - t0, 1),
                        inputs="independent: each element on with probability p at a uniform amount, process "
                               "uniform; then the space's repair (oracle_inputs)", truth_seed=0)
        print(key, "ST", dict(zip(sp.names(), np.round(ST, 3))), f"({res[key]['wall_s']:.0f} s)", flush=True)
    for key, v in res.items():                         # one file per metal, so the two can run apart
        p = RESULTS / f"oracle_sobol_{'al' if key == 'flaime_al' else 'cu'}.json"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps({key: v}, indent=1))


def cmd_local(a):
    """The oracle's Sobol indices near the best alloys a campaign found: the planner's own neighborhood
    (``policies2.Base2.perturb_design``: N(0, 0.08) on the unit scale for the elements that are on and for every process
    setting), here uniform with the same spread (half-width 0.08 * sqrt(3)) and clipped to [0, 1], elements that are off
    kept off (the perturbation's occasional on/off flip left out). Anchors: the best distinct alloy families the data
    hold by true utility. Inputs held fixed have no index (reported as None)."""
    from twin import oracle, spaces
    paths = sorted(set(p for g in a.data for p in glob.glob(g)))
    for key in a.keys:
        sp = spaces.SPACES[key]
        ne = len(sp.elements)
        cand = []
        for ds in datasets(paths, metals=(key,)):
            rows = sorted(ds["rows"], key=lambda r: -r["y"])[:40]
            tu = true_u(key, ds["seed"], [r["design"] for r in rows])
            for r, u in zip(rows, tu):
                cand.append((float(u), ds["seed"], ds["name"], r))
        cand.sort(key=lambda t: -t[0])
        anchors, fams = [], set()
        for u, seed, name, r in cand:
            fam = frozenset(e for e in sp.elements if r["design"].get(e, 0.0) > 0)
            if fam in fams or u <= 0:
                continue
            fams.add(fam)
            anchors.append((u, seed, name, r))
            if len(anchors) == a.anchors:
                break
        out = dict(key=key, names=sp.names(), N=a.N, draws=a.draws, half_width=round(0.08 * math.sqrt(3), 4),
                   note=cmd_local.__doc__.split("\n\n")[0], anchors=[])
        for u0, seed, name, r in anchors:
            t0 = time.time()
            x0 = np.array(r["x"], float)
            var_idx = [j for j in range(len(x0)) if j >= ne or x0[j] > 0]
            h = 0.08 * math.sqrt(3)
            camp = oracle._camp(key, seed)
            rng = np.random.default_rng(557 + seed)
            k = len(var_idx)
            A, B = rng.random((a.N, k)), rng.random((a.N, k))

            def f(U):
                vals = []
                for uu in U:
                    x = x0.copy()
                    x[var_idx] = np.clip(x0[var_idx] + (2 * uu - 1) * h, 0, 1)
                    for j in var_idx:                          # an element that is on stays on (at the floor)
                        if j < ne:
                            x[j] = max(x[j], sp.floor / sp.bounds[sp.elements[j]][1])
                    d = sp.repair(sp.decode(x))
                    us = [oracle.true_utility(camp, d, [dict()], np.random.default_rng([557, kk]))[0]
                          for kk in range(a.draws)]
                    vals.append(np.mean(us))
                return np.array(vals)

            fA, fB = f(A), f(B)
            var = float(np.var(np.concatenate([fA, fB])))
            S1 = [None] * len(x0)
            ST = [None] * len(x0)
            for i, j in enumerate(var_idx):
                ABj = A.copy()
                ABj[:, i] = B[:, i]
                fj = f(ABj)
                S1[j] = round(float(np.mean(fB * (fj - fA)) / var), 5) if var > 0 else 0.0
                ST[j] = round(float(0.5 * np.mean((fA - fj) ** 2) / var), 5) if var > 0 else 0.0
            rec = dict(dataset=name, truth_seed=seed, did=r["did"], design=r["design"], true_u=round(u0, 5),
                       measured_y=r["y"], varied=[sp.names()[j] for j in var_idx], S1=S1, ST=ST, var=var,
                       mean=float(np.mean(fA)), frac_zero=float(np.mean(fA <= 0)), wall_s=round(time.time() - t0, 1))
            out["anchors"].append(rec)
            top = sorted([(st, n_) for st, n_ in zip(ST, sp.names()) if st is not None], reverse=True)[:8]
            print(f"{key} anchor {name} did {r['did']} u {u0:.3f}: zero share {rec['frac_zero']:.2f}, top ST "
                  f"{[(n_, round(st, 3)) for st, n_ in top]} ({rec['wall_s']:.0f} s)", flush=True)
        q = RESULTS / f"oracle_local_{'al' if key == 'flaime_al' else 'cu'}.json"
        q.parent.mkdir(parents=True, exist_ok=True)
        q.write_text(json.dumps(out, indent=1, default=float))


def cmd_truth(a):
    """The oracle's utility of every row's design (the mean of ``ORACLE_DRAWS`` draws of the atomizer's and the
    build's scatter, as for the candidates), next to the utility the planner measured: how much of the measured
    values' variance no model of the design could explain."""
    paths = sorted(set(p for g in a.data for p in glob.glob(g)))
    q = RESULTS / "truth_rows.json"
    old = json.loads(q.read_text()) if q.exists() else {}
    out = {}
    for ds in datasets(paths):
        prev = old.get(ds["name"])
        if prev and prev.get("n") == len(ds["rows"]) and not getattr(a, "force", False):
            out[ds["name"]] = prev                    # the same rows as last time: the oracle is deterministic
            continue
        t0 = time.time()
        designs = [r["design"] for r in ds["rows"]]
        y = np.array([r["y"] for r in ds["rows"]], float)
        tu = true_u(ds["key"], ds["seed"], designs)
        rec = dict(n=len(y), y=_r(y, 6), true_u=_r(tu, 6), wall_s=round(time.time() - t0, 1))
        for k in (25, 50, 100, 200, 400, len(y)):
            if k <= len(y):
                yy, tt = y[:k], tu[:k]
                v = float(np.var(yy))
                rec[f"n{k}"] = dict(var_y=v, var_resid=float(np.var(yy - tt)),
                                    unexplainable_share=float(np.var(yy - tt) / v) if v > 0 else None,
                                    rmse_truth=float(np.sqrt(np.mean((yy - tt) ** 2))),
                                    zero_y=float(np.mean(yy <= 0)), zero_true=float(np.mean(tt <= 0)),
                                    spearman=float(spearmanr(yy, tt).statistic) if np.std(tt) > 0 else None)
        out[ds["name"]] = rec
        last = rec[f"n{len(y)}"]
        print(f"{ds['name']}: {len(y)} rows, measured vs oracle RMSE {last['rmse_truth']:.3f}, unexplainable share "
              f"{last['unexplainable_share']:.2f}, zero share measured {last['zero_y']:.2f} / true "
              f"{last['zero_true']:.2f} ({rec['wall_s']:.0f} s)", flush=True)
    q.parent.mkdir(parents=True, exist_ok=True)
    q.write_text(json.dumps(out))


def cmd_lgofixed(a):
    """LOGO-CV at the main fit's hyperparameters (``Post.lgo``, no refits) against the refitted LOGO-CV of every
    result file: is the cheap version good enough to run at every check?"""
    out = []
    for pth in sorted(glob.glob(str(RESULTS / "*" / "*" / "n*.json.xz"))):
        if Path(pth).parent.name in ("picks", "loocheck"):
            continue
        r = load_run(pth)
        n = r["n"]
        y = np.array(r["rows"]["y"][:n], float)
        grp = np.array(r["groups"]["of_row"], int)
        for m, M in r["models"].items():
            if "logo" not in M:
                continue
            post = rebuild(pth, m)
            mu_t, var_t = post.lgo(grp)
            done = np.array(M["logo"]["rows_scored"], int)
            sc = mixture_scores(mu_t[:, done], var_t[:, done], y[done], post)
            topm = np.flatnonzero(np.isin(done, r["top_train"]))
            fixed = metrics(y[done], sc, topm)
            refit = M["logo"]["metrics"]
            mu_ref = np.array(M["logo"]["pred"]["mu"], float)[done]
            out.append(dict(dataset=r["dataset"], fs=r["fs"], n=n, model=m, fixed=fixed, refit=refit,
                            mean_abs_mu_diff=float(np.mean(np.abs(sc["mu"] - mu_ref))),
                            spearman_mu=float(spearmanr(sc["mu"], mu_ref).statistic) if np.std(mu_ref) > 0 else None))
            print(f"{r['dataset']} {r['fs']} n={n} {m}: LOGO rmse fixed {fixed['rmse']:.3f} refit {refit['rmse']:.3f}"
                  f" | lpd fixed {fixed['lpd']:.2f} refit {refit['lpd']:.2f}", flush=True)
    q = RESULTS / "logo_fixed.json"
    q.write_text(json.dumps(out, indent=1))


def picks_rule(post, Xc, cost, Xp, best, rule, k=3):
    """Three picks by a variant of the planner's rule, the kriging believer between picks as the planner does:
    ``ei_plugin``: expected improvement per dollar, but against the largest posterior mean at the observed designs
    instead of the largest measured value (a noise-aware incumbent); ``greedy``: the largest posterior mean;
    ``logei``: the planner's incumbent, but log EI minus log cost, without the clamp (BoTorch's ``_log_ei_helper``,
    as in its ``LogExpectedImprovement``), so candidates far below the incumbent still rank by the model."""
    g = post
    if len(Xp):
        g = g.with_rows(Xp, g.predict(Xp)[0])
    if rule == "ei_plugin":
        best = float(np.max(post.predict(post.X)[0]))
    cost = np.array(cost, float).copy()
    out = []
    for _ in range(k):
        mu, sd = g.predict(Xc)
        if rule == "greedy":
            score = mu.copy()
        elif rule == "logei":
            import torch
            from botorch.acquisition.analytic import _log_ei_helper
            sdc = np.maximum(sd, 1e-9)
            z = torch.as_tensor((mu - best) / sdc, dtype=torch.float64)
            score = np.log(sdc) + _log_ei_helper(z).numpy() - np.log(np.where(np.isfinite(cost), cost, 1.0))
        else:
            z = (mu - best) / np.maximum(sd, 1e-9)
            score = np.maximum((mu - best) * norm.cdf(z) + sd * norm.pdf(z), 1e-12) / cost
        score[~np.isfinite(cost)] = -np.inf
        j = int(np.argmax(score))
        out.append(j)
        g = g.with_rows(Xc[j:j + 1], mu[j:j + 1])
        cost[j] = np.inf
    return out


def cmd_picks2(a):
    """The picks again, at every raw result file with a candidate list, under two variants of the planner's rule
    (``picks_rule``), with and without the designs in flight: would better predictions lead to better picks if the
    acquisition did not stall at EI's clamp?"""
    paths = sorted(set(p for g in a.data for p in glob.glob(g)))
    dss = {ds["name"]: ds for ds in datasets(paths)}
    out = []
    for pth in sorted(glob.glob(str(RESULTS / "*" / "raw" / "n*.json.xz"))):
        r = load_run(pth)
        if "candidates" not in r or r["dataset"] not in dss:
            continue
        ds = dss[r["dataset"]]
        cl = next((c for c in ds["cands"] if c["n"] == r["n"]), None)
        if cl is None:
            continue
        Xc = np.array(cl["x"], float)
        Xp = np.array(cl["inflight"], float) if cl["inflight"] else np.zeros((0, Xc.shape[1]))
        tu = np.array(r["candidates"]["true_u"], float)
        rec = dict(dataset=r["dataset"], n=r["n"], best_true=float(tu.max()), n_inflight=len(Xp))
        for m in r["models"]:
            post = rebuild(pth, m)
            for rule in ("ei_plugin", "greedy", "logei"):
                for inf_ in (True, False):
                    pk = picks_rule(post, Xc, cl["cost"], Xp if inf_ else Xp[:0], float(cl["best"]), rule)
                    rec[f"{m}_{rule}{'' if inf_ else '_no_inflight'}"] = [float(tu[j]) for j in pk]
        out.append(rec)
        print(r["dataset"], r["n"], {k: [round(v, 3) for v in vv] for k, vv in rec.items() if isinstance(vv, list)},
              flush=True)
    q = RESULTS / "picks_variants.json"
    q.write_text(json.dumps(out, indent=1))


def cmd_picksall(a):
    """Picks at every decision the reruns kept a candidate list for (every 25 results), not only at the analysed
    sizes: both models fitted on exactly the rows the planner had (main fit only), every candidate's true utility, and
    three picks under the planner's rule and the two variants of ``picks_rule``, with and without the designs in
    flight. Writes ``results/<dataset>/picks/n<size>.json.xz`` (the fit's hyperparameters, every candidate's mean, sd
    and true utility, and the picks) and skips files that exist."""
    paths = sorted(set(p for g in a.data for p in glob.glob(g)))
    for ds in datasets(paths, metals=a.metals):
        if a.only and ds["name"] not in a.only:
            continue
        X_all = np.array([r["x"] for r in ds["rows"]], float)
        y_all = np.array([r["y"] for r in ds["rows"]], float)
        for cl in ds["cands"]:
            n = int(cl["n"])
            if n < 10 or n > a.max_n:
                continue
            q = RESULTS / ds["name"] / "picks" / f"n{n:04d}.json.xz"
            old = None
            if q.exists():
                old = load_run(q)
                if all(m in old["models"] for m in a.models):
                    continue
            q.parent.mkdir(parents=True, exist_ok=True)
            t0 = time.time()
            Xc = np.array(cl["x"], float)
            Xp = np.array(cl["inflight"], float) if cl["inflight"] else np.zeros((0, Xc.shape[1]))
            tu = true_u(ds["key"], ds["seed"], cl["designs"])
            planner = []
            for pk_ in cl["picks"]:
                dist = np.abs(Xc - np.array(pk_["x"])).max(1)
                planner.append(int(np.argmin(dist)) if dist.min() < 1e-6 else None)
            rec = dict(dataset=ds["name"], n=n, t_h=cl["t_h"], best_obs=cl["best"], n_inflight=len(Xp),
                       true_u=_r(tu, 5), cost=cl["cost"], planner_picks=planner,
                       planner_true_u=[None if j is None else float(tu[j]) for j in planner], models={})
            if old is not None:                            # keep the models already there, add the rest
                rec["models"] = dict(old["models"])
            for m in a.models:
                if m in rec["models"]:
                    continue
                seed = 557 + ds["seed"] * 1000 + n
                post, info, _ = fit(m, X_all[:n], y_all[:n], seed, ctx=dict(dataset=ds["name"], n=n, fit="picks"))
                pk, first = picks(post, Xc, cl["cost"], Xp, float(cl["best"]))
                M = dict(fit=info, model=post.spec(), first_round=first, planner_rule=pk,
                         planner_rule_true_u=[float(tu[j]) for j in pk],
                         ei_at_clamp=bool(max(first["ei"]) <= 1e-11))
                pk2, _ = picks(post, Xc, cl["cost"], Xp[:0], float(cl["best"]))
                M["planner_rule_no_inflight_true_u"] = [float(tu[j]) for j in pk2]
                for rule in ("ei_plugin", "greedy", "logei"):
                    for inf_ in (True, False):
                        pk3 = picks_rule(post, Xc, cl["cost"], Xp if inf_ else Xp[:0], float(cl["best"]), rule)
                        M[f"{rule}{'' if inf_ else '_no_inflight'}_true_u"] = [float(tu[j]) for j in pk3]
                mu = np.array(first["mu"])
                M["spearman_mu_vs_true"] = float(spearmanr(mu, tu).statistic) if np.std(tu) > 0 else None
                rec["models"][m] = M
            rec["wall_s"] = round(time.time() - t0, 1)
            tmp = q.with_suffix(".tmp")
            with lzma.open(tmp, "wt") as fh:
                json.dump(rec, fh, default=float)
            os.replace(tmp, q)
            print(f"{ds['name']} n={n}: " + " | ".join(
                f"{m}: planner {np.round(rec['models'][m]['planner_rule_true_u'], 2).tolist()} plug-in "
                f"{np.round(rec['models'][m]['ei_plugin_true_u'], 2).tolist()}" for m in rec["models"])
                + f" ({rec['wall_s']:.0f} s)", flush=True)


def cmd_orclogs(a):
    """What each ORC run tested, from the committed event logs alone (``out/twin6/events/r6c_*.json.xz``): for the first
    k demonstrated results of each campaign, the share with a true utility above 0, the distinct designs among them
    that have one, the share that repeat an earlier design, the best true utility so far, and the day."""
    out = {}
    for ev in sorted((VL / "out" / "twin6" / "events").glob("r6c_*.json.xz")):
        rid = ev.name.replace(".json.xz", "")
        if "_saas_max_h" in rid:
            continue
        e = load_run(ev)
        rec = {}
        for key in ("flaime_al", "onr_cu"):
            dem = sorted((x for x in e["results"] if x.get("type") == "demonstrated" and x["campaign"] == key),
                         key=lambda x: x["t_h"])
            ids = [int(x["design"]) for x in dem]
            ut = np.array([x.get("u_true", np.nan) for x in dem], float)
            seen, rep = set(), []
            for i in ids:
                rep.append(i in seen)
                seen.add(i)
            rep = np.array(rep, bool)
            ks = {}
            lo = 0
            for k in (25, 50, 100, 200, 400):
                if k > len(ids):
                    break
                ks[k] = dict(share_true_above_0=round(float(np.mean(ut[:k] > 0)), 3),
                             distinct_designs_above_0=len({i for i, u in zip(ids[:k], ut[:k]) if u > 0}),
                             repeat_share_since_previous=round(float(np.mean(rep[lo:k])), 3),
                             best_true=round(float(np.nanmax(ut[:k])), 3), day=round(dem[k - 1]["t_h"] / 24, 1))
                lo = k
            rec[key] = dict(results=len(ids), first_six=ids[:6], by_k=ks)
        out[rid] = rec
        print(rid, {k: (v["results"], {kk: (vv["share_true_above_0"], vv["best_true"]) for kk, vv in v["by_k"].items()})
                    for k, v in rec.items()}, flush=True)
    (RESULTS / "orc_logs.json").write_text(json.dumps(out, indent=1))


def cmd_verify(a):
    """Whether each regenerated campaign is the ORC run's: its rows' design ids, in order, against the committed event
    log's ``demonstrated`` results (``out/twin6/events/<run id>.json.xz``), and their compositions."""
    paths = sorted(set(p for g in a.data for p in glob.glob(g)))
    out = {}
    for p in paths:
        d = load_run(p)
        ev = VL / "out" / "twin6" / "events" / f"{d['run_id']}.json.xz"
        rec = dict(event_log=str(ev.relative_to(VL)) if ev.exists() else None, final=d.get("final"),
                   stopped=d.get("stopped"), pin=(d.get("versions") or {}).get("pin"), campaigns={})
        if not ev.exists():
            out[d["run_id"]] = rec
            print(d["run_id"], "no event log to check against", flush=True)
            continue
        e = load_run(ev)
        for key, c in d["campaigns"].items():
            dem = sorted((x for x in e["results"] if x.get("type") == "demonstrated" and x["campaign"] == key),
                         key=lambda x: x["t_h"])
            seq_e = [int(x["design"]) for x in dem]
            seq_r = [int(r["did"]) for r in c["rows"]]
            n = len(seq_r)
            first = next((i for i in range(n) if i >= len(seq_e) or seq_r[i] != seq_e[i]), None)
            comps = e["designs"].get(key, {})
            dmax = 0.0
            for r in c["rows"]:
                ce = comps.get(str(r["did"]))
                if ce is None:
                    continue
                for el, v in r["design"].items():
                    if el in ce or (el[0].isupper() and len(el) <= 2 and v > 0):
                        dmax = max(dmax, abs(float(v) - float(ce.get(el, 0.0))))
            from collections import Counter     # rows in common among the first k (repeats of an alloy counted)
            sizes = {k: sum((Counter(seq_r[:k]) & Counter(seq_e[:k])).values()) for k in (10, 25, 50, 100, 200, 400)
                     if k <= n}
            rec["campaigns"][key] = dict(rows=n, log_rows=len(seq_e), first_mismatch=first,
                                         same_order_rows=n if first is None else first, prefix_overlap=sizes,
                                         max_abs_wt_diff=round(dmax, 6))
            print(f"{d['run_id']} {key}: {n} rows, first mismatch {first}, overlap {sizes}, "
                  f"max |wt% diff| {dmax:.2g}", flush=True)
        out[d["run_id"]] = rec
    q = RESULTS / "verify.json"
    q.parent.mkdir(parents=True, exist_ok=True)
    q.write_text(json.dumps(out, indent=1))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--data", nargs="+", default=[str(HERE / "data" / "*.json.xz")])
    r.add_argument("--fs", nargs="+", default=["raw"], choices=FEATURE_SETS)
    r.add_argument("--sizes", nargs="+", type=int, default=list(SIZES))
    r.add_argument("--models", nargs="+", default=["gp", "saas"], choices=["gp", "saas"])
    r.add_argument("--metals", nargs="+", default=["flaime_al", "onr_cu"])
    r.add_argument("--only", nargs="*", default=None, help="dataset names, e.g. vertical_gpbo_s0_al")
    r.add_argument("--no-logo", action="store_true")
    r.add_argument("--force", action="store_true")
    lc = sub.add_parser("loocheck")
    lc.add_argument("--data", nargs="+", required=True)
    lc.add_argument("--size", type=int, default=25)
    lc.add_argument("--models", nargs="+", default=["gp", "saas"])
    lc.add_argument("--metals", nargs="+", default=["flaime_al"])
    lc.add_argument("--only", nargs="*", default=None)
    so = sub.add_parser("sobol")
    so.add_argument("--keys", nargs="+", default=["flaime_al", "onr_cu"])
    so.add_argument("--N", type=int, default=1024)
    so.add_argument("--draws", type=int, default=2)
    lo_ = sub.add_parser("local")
    lo_.add_argument("--data", nargs="+", default=[str(HERE / "data" / "*.json.xz")])
    lo_.add_argument("--keys", nargs="+", default=["flaime_al", "onr_cu"])
    lo_.add_argument("--N", type=int, default=1024)
    lo_.add_argument("--draws", type=int, default=2)
    lo_.add_argument("--anchors", type=int, default=3)
    tr_ = sub.add_parser("truth")
    tr_.add_argument("--data", nargs="+", default=[str(HERE / "data" / "*.json.xz")])
    tr_.add_argument("--force", action="store_true")
    sub.add_parser("lgofixed")
    pa = sub.add_parser("picksall")
    pa.add_argument("--data", nargs="+", default=[str(HERE / "data" / "*.json.xz")])
    pa.add_argument("--models", nargs="+", default=["gp", "saas"])
    pa.add_argument("--metals", nargs="+", default=["flaime_al", "onr_cu"])
    pa.add_argument("--only", nargs="*", default=None)
    pa.add_argument("--max-n", type=int, default=400)
    pv = sub.add_parser("picks2")
    pv.add_argument("--data", nargs="+", default=[str(HERE / "data" / "*.json.xz")])
    ve = sub.add_parser("verify")
    ve.add_argument("--data", nargs="+", default=[str(HERE / "data" / "*.json.xz")])
    sub.add_parser("orclogs")
    ex = sub.add_parser("export")
    ex.add_argument("--force", action="store_true")
    rep = sub.add_parser("report")
    rep.add_argument("--out", default=str(HERE))
    a = ap.parse_args(argv)
    if a.cmd == "run":
        cmd_run(a)
    elif a.cmd == "loocheck":
        cmd_loocheck(a)
    elif a.cmd == "sobol":
        cmd_sobol(a)
    elif a.cmd == "verify":
        cmd_verify(a)
    elif a.cmd == "local":
        cmd_local(a)
    elif a.cmd == "truth":
        cmd_truth(a)
    elif a.cmd == "lgofixed":
        cmd_lgofixed(a)
    elif a.cmd == "picks2":
        cmd_picks2(a)
    elif a.cmd == "picksall":
        cmd_picksall(a)
    elif a.cmd == "orclogs":
        cmd_orclogs(a)
    elif a.cmd == "export":
        cmd_export(a)
    elif a.cmd == "report":
        from report import main as rmain           # noqa: E402  (report.py, next to this file)
        rmain(a)


if __name__ == "__main__":
    from twin import repro as _repro
    if not _repro.hash_pinned():
        os.environ["PYTHONHASHSEED"] = "0"
        sys.stdout.flush()
        os.execv(sys.executable, [sys.executable] + sys.argv)
    main()
