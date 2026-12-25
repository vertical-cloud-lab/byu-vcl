"""Round 7 (issue 591) at frozen decision points of gpbo7: how good the models are, what they rely on, SAAS against
the MAP GP, and the search against pymoo's ``MixedVariableGA``.

    cd vertical-lab
    python out/twin6/checks/acqopt591/round7/points.py --out DIR [--no-saas] [--no-search] NPZ[:LATER_NPZ] ...

Each ``NPZ`` is one decision's log (``TWIN_ACQOPT_LOG``: the rows each model held, the lots, the baseline, the designs
in flight). ``LATER_NPZ``, a later decision of the same run, supplies the rows measured in between (held out).

* **LOO-CV and LOGO-CV** of each measured-quantity model (BoTorch ``gen_loo_cv_folds`` + ``batch_cross_validation``;
  leave-one-group-out with a design's rows as the group): parity plots, RMSE, R^2, the sd of the z-scores (1 if the
  model's uncertainty is right) and the share inside the 95 % interval.
* **Feature importances**: inverse lengthscales, normalised to sum to 1 (what Ax reports for these models); SAAS: the
  median over its NUTS draws (``median_lengthscale``).
* **SAAS against the MAP GP** on the held-out rows (``SaasFullyBayesianSingleTaskGP``, ``fit_fully_bayesian_model_nuts``
  at BoTorch's defaults): mean log predictive density, RMSE, and fit seconds.
* **The search**: gpbo7's (``acqopt.optimize``: the GA with its own operators, then the gradient polish) against
  pymoo's ``MixedVariableGA`` (each element a ``Binary`` present/absent times a ``Real`` amount between the floor and
  its bound, each setting a ``Real``; every limit a constraint, ``Domain.violations``), alone and followed by the same
  polish, on the same acquisition and the same number of generations and population; each result made exact on the
  lab's grid and scored exactly. Cost per design is held constant here (it is not in the logs).

Writes ``DIR/points.json``, ``DIR/points.md`` and the figures. Everything is simulated.
"""
from __future__ import annotations

import json
import math
import sys
import time
import warnings
from pathlib import Path

import numpy as np

sys.path.insert(0, ".")
warnings.simplefilter("ignore")

BLUE, TEXT, TEXT2, GRID = "#257de0", "#191919", "#666666", "#e6e6e6"


def _torch():
    import torch
    torch.set_num_threads(1)
    return torch


def load(path, key):
    from twin.opt import bo7
    z = np.load(path)
    q = {k: (z[k + "_X"], z[k + "_Y"]) for k in (bo7.AL_OUT if key == "flaime_al" else bo7.CU_OUT) if k + "_X" in z.files}
    return dict(q=q, made=(z["made_X"], z["made_y"]), base=z["base"], Xp=z["Xp"], obs=z["obs"])


def _metrics(y, mu, sd):
    y, mu, sd = map(np.asarray, (y, mu, sd))
    zz = (y - mu) / np.maximum(sd, 1e-9)
    sst = float(((y - y.mean()) ** 2).sum()) or 1.0
    return dict(n=int(len(y)), rmse=float(np.sqrt(((y - mu) ** 2).mean())), r2=float(1 - ((y - mu) ** 2).sum() / sst),
                z_sd=float(zz.std()), cover95=float((np.abs(zz) < 1.96).mean()),
                lpd=float((-0.5 * (math.log(2 * math.pi) + 2 * np.log(np.maximum(sd, 1e-9)) + zz ** 2)).mean()))


def _gp(X, Y):
    torch = _torch()
    from botorch.fit import fit_gpytorch_mll
    from botorch.models import SingleTaskGP
    from botorch.models.transforms import Normalize, Standardize
    from gpytorch.mlls import ExactMarginalLogLikelihood
    d = X.shape[-1]
    b = torch.stack([torch.zeros(d, dtype=torch.double), torch.ones(d, dtype=torch.double)])
    m = SingleTaskGP(torch.as_tensor(X), torch.as_tensor(Y).reshape(-1, 1), input_transform=Normalize(d, bounds=b),
                     outcome_transform=Standardize(1))
    fit_gpytorch_mll(ExactMarginalLogLikelihood(m.likelihood, m))
    return m.eval()


def _pred(m, X):
    torch = _torch()
    with torch.no_grad():
        p = m.posterior(torch.as_tensor(X), observation_noise=True)
        mu, var = p.mean, p.variance
        if mu.dim() == 3:                                  # fully Bayesian: a mixture over the draws
            m1 = mu.mean(0)
            var = (var + mu ** 2).mean(0) - m1 ** 2
            mu = m1
    return mu.reshape(-1).numpy(), var.clamp_min(1e-12).sqrt().reshape(-1).numpy()


def loo(X, Y):
    """BoTorch's own leave-one-out: ``gen_loo_cv_folds`` and ``batch_cross_validation`` (a batch of n models)."""
    torch = _torch()
    from botorch.cross_validation import batch_cross_validation, gen_loo_cv_folds
    from botorch.models import SingleTaskGP
    from botorch.models.transforms import Normalize, Standardize
    from gpytorch.mlls import ExactMarginalLogLikelihood
    Xt, Yt = torch.as_tensor(X), torch.as_tensor(Y).reshape(-1, 1)
    n, d = Xt.shape
    b = torch.stack([torch.zeros(d, dtype=torch.double), torch.ones(d, dtype=torch.double)])
    folds = gen_loo_cv_folds(train_X=Xt, train_Y=Yt)
    cv = batch_cross_validation(model_cls=SingleTaskGP, mll_cls=ExactMarginalLogLikelihood, cv_folds=folds,
                                model_init_kwargs=dict(input_transform=Normalize(d, bounds=b, batch_shape=torch.Size([n])),
                                                       outcome_transform=Standardize(1, batch_shape=torch.Size([n]))),
                                observation_noise=True)
    mu = cv.posterior.mean.reshape(-1).detach().numpy()
    sd = cv.posterior.variance.clamp_min(1e-12).sqrt().reshape(-1).detach().numpy()
    return mu, sd


LOGO_MAX = 40
SAAS_SEARCH = False         # --saas-search: also time saasbo7's search at each point


def logo(X, Y, E, max_groups=LOGO_MAX):
    """Leave one design out: the rows of one composition (and its lot) form a group. Hand-written because BoTorch's
    folds are equal-sized and groups are not; each fold is a ``SingleTaskGP`` fitted the same way. At most
    ``max_groups`` groups (a fixed random subset), scored on their own rows."""
    keys = [tuple(np.round(x[:E], 6)) for x in X]
    groups = sorted(set(keys))
    if len(groups) < 2:
        return None
    pick = groups if len(groups) <= max_groups else [groups[i] for i in sorted(
        np.random.default_rng(0).choice(len(groups), max_groups, replace=False))]
    idx, mu, sd = [], [], []
    for g in pick:
        te = np.array([k == g for k in keys])
        m = _gp(X[~te], Y[~te])
        a, b = _pred(m, X[te])
        idx += list(np.flatnonzero(te)); mu += list(a); sd += list(b)
    idx = np.array(idx)
    return np.array(mu), np.array(sd), len(groups), idx


def importances(model, names, saas=False):
    ls = model.median_lengthscale if saas else model.covar_module.lengthscale
    inv = 1.0 / ls.detach().reshape(-1).numpy()
    w = inv / inv.sum()
    return {n: float(x) for n, x in sorted(zip(names, w), key=lambda t: -t[1])}


# ---------------------------------------------------------------------------------------------------- the search
def mvga(acq, dom, seed, pop, gens):
    """pymoo's MixedVariableGA on presence x amount and the settings, every limit a constraint."""
    from pymoo.core.mixed import MixedVariableGA
    from pymoo.core.problem import Problem
    from pymoo.core.variable import Binary, Real
    from pymoo.optimize import minimize

    def to_z(xs):
        Z = np.zeros((len(xs), dom.d))
        for i, x in enumerate(xs):
            for j, e in enumerate(dom.elements):
                Z[i, j] = x[f"a_{e}"] if x[f"b_{e}"] else 0.0
            for j, v in enumerate(dom.proc):
                Z[i, dom.E + j] = x[v.name]
        return Z

    class P(Problem):
        def __init__(self):
            vars_ = {}
            for j, e in enumerate(dom.elements):
                vars_[f"b_{e}"] = Binary()
                vars_[f"a_{e}"] = Real(bounds=(dom.floor, float(dom.hi[j])))
            for j, v in enumerate(dom.proc):
                vars_[v.name] = Real(bounds=(float(dom.plo[j]), float(dom.phi[j])))
            super().__init__(vars=vars_, n_obj=1, n_ieq_constr=dom.m)

        def _evaluate(self, X, out, *a, **k):
            Z = to_z(X)
            G = dom.violations(Z)
            F = np.full(len(Z), 1e6)
            ok = ~(G > 0).any(1)
            if ok.any():
                F[ok] = -np.asarray(acq(Z[ok]), float)
            out["F"], out["G"] = F, G

    t0 = time.perf_counter()
    res = minimize(P(), MixedVariableGA(pop_size=pop), ("n_gen", gens), seed=int(seed), verbose=False)
    if res.X is None:
        return None, -np.inf, time.perf_counter() - t0
    z = to_z([res.X])[0]
    return z, None, time.perf_counter() - t0


def exact_value(acq, dom, z):
    if z is None:
        return None, -np.inf
    ze = dom.make_exact(z)
    zg = dom.to_grid(ze if ze is not None else z)
    zg = zg if zg is not None else z
    if dom.check_exact(zg):
        return None, -np.inf
    return zg, float(acq(zg[None])[0])


def search(acq, dom, seeds=(0, 1, 2), pop=64, gens=25):
    from twin.opt import acqopt as AO
    out = []
    for s in seeds:
        n0 = acq.n_eval
        t0 = time.perf_counter()
        r = AO.optimize(acq, dom, None, s, AO.GAConfig(pop=pop, gens=gens, n_seed=12, polish_top=1, polish_rand=0,
                                                       polish_iter=40))
        t_ours = time.perf_counter() - t0
        z1, v1 = exact_value(acq, dom, r.get("z"))
        n_ours = acq.n_eval - n0
        n0 = acq.n_eval
        z2, _, t2 = mvga(acq, dom, s, pop, gens)
        z2e, v2 = exact_value(acq, dom, z2)
        n_mv = acq.n_eval - n0
        v3, t3 = v2, 0.0
        if z2e is not None:
            t0 = time.perf_counter()
            zp, vp, _ = AO.polish(acq, dom, z2e, np.random.default_rng([s, 591]), 0, 40)
            t3 = time.perf_counter() - t0
            if zp is not None:
                zpe, vpe = exact_value(acq, dom, zp)
                v3 = max(v2, vpe)
        edge = lambda z: None if z is None else float(np.mean(
            [min(abs(z[dom.E + j] - dom.plo[j]), abs(dom.phi[j] - z[dom.E + j])) <= 0.05 * (dom.phi[j] - dom.plo[j])
             for j in range(dom.P)]))
        out.append(dict(seed=s, ours=v1, ours_s=round(t_ours, 2), ours_evals=int(n_ours), ours_edge=edge(z1),
                        mvga=v2, mvga_s=round(t2, 2), mvga_evals=int(n_mv), mvga_edge=edge(z2e),
                        mvga_polish=v3, mvga_polish_s=round(t2 + t3, 2)))
        print("  search", out[-1], flush=True)
    return out


# ---------------------------------------------------------------------------------------------------- figures
def parity_fig(res, path, title):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ks = [k for k in res["loo"] if res["loo"][k]]
    fig, axs = plt.subplots(1, len(ks), figsize=(3.1 * len(ks), 3.2), dpi=150)
    axs = np.atleast_1d(axs)
    for ax, k in zip(axs, ks):
        r = res["loo"][k]
        y, mu, sd = map(np.array, (r["y"], r["mu"], r["sd"]))
        lo, hi = float(min(y.min(), mu.min())), float(max(y.max(), mu.max()))
        pad = 0.06 * (hi - lo or 1)
        ax.plot([lo - pad, hi + pad], [lo - pad, hi + pad], color=TEXT2, lw=1, ls=(0, (3, 3)), zorder=1)
        ax.errorbar(y, mu, yerr=2 * sd, fmt="none", ecolor=BLUE, alpha=0.35, lw=1, zorder=2)
        ax.scatter(y, mu, s=22, color=BLUE, edgecolor="white", linewidth=1, zorder=3)
        ax.set_xlim(lo - pad, hi + pad); ax.set_ylim(lo - pad, hi + pad)
        m = r["metrics"]
        ax.set_title(f"{k}  (n={m['n']})\nRMSE {m['rmse']:.3g} · R² {m['r2']:.2f} · z-sd {m['z_sd']:.1f}",
                     fontsize=8.5, color=TEXT, loc="left")
        ax.set_xlabel("measured", fontsize=8, color=TEXT2)
        ax.set_ylabel("LOO prediction (±2 sd)", fontsize=8, color=TEXT2)
        ax.tick_params(labelsize=7, colors=TEXT2)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        for s in ("left", "bottom"):
            ax.spines[s].set_color(GRID)
        ax.grid(color=GRID, lw=0.6)
        ax.set_axisbelow(True)
    fig.suptitle(title, fontsize=9.5, color=TEXT, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def importance_fig(res, path, title, top=8):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ks = [k for k in res["importance"] if res["importance"][k]]
    fig, axs = plt.subplots(1, len(ks), figsize=(3.0 * len(ks), 2.9), dpi=150)
    axs = np.atleast_1d(axs)
    for ax, k in zip(axs, ks):
        it = list(res["importance"][k].items())[:top][::-1]
        ax.barh([n for n, _ in it], [w for _, w in it], color=BLUE, height=0.62)
        for i, (_, w) in enumerate(it):
            ax.text(w, i, f" {w:.2f}", va="center", fontsize=7, color=TEXT)
        ax.set_title(k, fontsize=8.5, color=TEXT, loc="left")
        ax.tick_params(labelsize=7, colors=TEXT2)
        ax.set_xlim(0, max(w for _, w in it) * 1.3)
        ax.set_xticks([])
        for s in ("top", "right", "bottom"):
            ax.spines[s].set_visible(False)
        ax.spines["left"].set_color(GRID)
    fig.suptitle(title, fontsize=9.5, color=TEXT, x=0.01, ha="left")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


# ---------------------------------------------------------------------------------------------------- main
def point(spec, key, outdir, do_saas, do_search, tag):
    from twin import spaces as SP
    from twin.opt import acqopt as AO
    from twin.opt import bo7
    path, later = (spec.split(":") + [None])[:2]
    dom = AO.Domain(SP.SPACES[key])
    if key == "flaime_al":
        bo7.add_cap(dom, bo7.mbs_row(dom), bo7.AL_MBS_MAX, "MBS")
    D = load(path, key)
    res = dict(npz=path, later=later, loo={}, logo={}, importance={}, saas={}, n={k: len(v[1]) for k, v in D["q"].items()})
    fits = {}
    for k, (X, Y) in D["q"].items():
        if len(Y) < 4:
            continue
        mu, sd = loo(X, Y)
        res["loo"][k] = dict(y=Y.tolist(), mu=mu.tolist(), sd=sd.tolist(), metrics=_metrics(Y, mu, sd))
        lg = logo(X, Y, dom.E)
        if lg is not None:
            res["logo"][k] = dict(metrics=_metrics(Y[lg[3]], lg[0], lg[1]), groups=lg[2],
                                  scored_groups=min(lg[2], LOGO_MAX))
        f = bo7.Fit(k, "gp", n_min=2)
        f.update(X, Y)
        fits[k] = f
        res["importance"][k] = importances(f.model, dom.names)
        print(tag, k, "LOO", {a: round(b, 3) for a, b in res["loo"][k]["metrics"].items()}, flush=True)
    if later and do_saas:
        L = load(later, key)
        for k, (X, Y) in D["q"].items():
            if k not in fits or k not in L["q"]:
                continue
            Xl, Yl = L["q"][k]
            if len(Yl) <= len(Y) or not np.allclose(Xl[:len(Y)], X):
                continue
            Xh, Yh = Xl[len(Y):], Yl[len(Y):]
            t0 = time.process_time()
            s = bo7.Fit(k, "saas", n_min=2)
            s.update(X, Y)
            t_s = time.process_time() - t0
            mg, sg = _pred(fits[k].model, Xh)
            ms, ss = _pred(s.model, Xh)
            res["saas"][k] = dict(n_train=len(Y), n_held=len(Yh), gp=_metrics(Yh, mg, sg), saas=_metrics(Yh, ms, ss),
                                  saas_fit_cpu=round(t_s, 1), saas_importance=importances(s.model, dom.names, True))
            print(tag, k, "SAAS vs GP held-out", {"gp_lpd": round(res["saas"][k]["gp"]["lpd"], 3),
                                                   "saas_lpd": round(res["saas"][k]["saas"]["lpd"], 3),
                                                   "cpu": res["saas"][k]["saas_fit_cpu"]}, flush=True)
    if do_search and len(fits) == len(D["q"]) and len(D["base"]):
        made = bo7.MadeModel(list(range(dom.E + 3)))
        made.update(D["made"][0], D["made"][1])
        acq = bo7.Acq(key, {k: f.model for k, f in fits.items()}, D["base"], D["Xp"], made,
                      AO.CostModel(1000.0, np.zeros(dom.E)), dom, seed=0, mc=128)
        res["search"] = search(acq, dom)
        if SAAS_SEARCH:
            # saasbo7's search at the same point: every quantity a SaasFullyBayesianSingleTaskGP (NUTS at BoTorch's
            # defaults), the same acquisition and the same GA as gpbo7's, one seed, timed against gpbo7's search
            t0 = time.process_time()
            sf = {}
            for k, (X, Y) in D["q"].items():
                sf[k] = bo7.Fit(k, "saas", n_min=2)
                sf[k].update(X, Y)
            t_fit = time.process_time() - t0
            acq_s = bo7.Acq(key, {k: f.model for k, f in sf.items()}, D["base"], D["Xp"], made,
                            AO.CostModel(1000.0, np.zeros(dom.E)), dom, seed=0, mc=128)
            t0, w0 = time.process_time(), time.perf_counter()
            r = AO.optimize(acq_s, dom, None, 0, AO.GAConfig(pop=64, gens=25, n_seed=12, polish_top=1, polish_rand=0,
                                                             polish_iter=40))
            res["saas_search"] = dict(fit_cpu=round(t_fit, 1), search_cpu=round(time.process_time() - t0, 1),
                                      search_wall=round(time.perf_counter() - w0, 1), evals=int(acq_s.n_eval),
                                      value=r.get("value"), map_search_wall=res["search"][0]["ours_s"],
                                      map_evals=res["search"][0]["ours_evals"],
                                      rows={k: len(v[1]) for k, v in D["q"].items()})
            print(tag, "SAAS search", res["saas_search"], flush=True)
    stem = outdir / tag
    parity_fig(res, f"{stem}_parity.png", f"{tag}: leave-one-out parity of gpbo7's models (simulated)")
    importance_fig(res, f"{stem}_importance.png", f"{tag}: feature importance, 1 / lengthscale normalised (simulated)")
    return res


def report(allres):
    L = ["### LOO-CV and LOGO-CV", "",
         "| Point | Model | n | LOO RMSE | LOO R² | LOO z-sd | LOO in 95 % | LOGO RMSE (groups) | LOGO z-sd |",
         "|---|---|---|---|---|---|---|---|---|"]
    for tag, r in allres.items():
        for k, v in r["loo"].items():
            m, g = v["metrics"], r["logo"].get(k)
            L.append(f"| {tag} | {k} | {m['n']} | {m['rmse']:.3g} | {m['r2']:.2f} | {m['z_sd']:.2f} | {m['cover95']:.2f} | "
                     + (f"{g['metrics']['rmse']:.3g} ({g['groups']}) | {g['metrics']['z_sd']:.2f} |" if g else "– | – |"))
    L += ["", "### Top features (1 / lengthscale, normalised)", "", "| Point | Model | Top three |", "|---|---|---|"]
    for tag, r in allres.items():
        for k, v in r["importance"].items():
            L.append(f"| {tag} | {k} | " + ", ".join(f"{n} {w:.2f}" for n, w in list(v.items())[:3]) + " |")
    if any(r["saas"] for r in allres.values()):
        L += ["", "### SAAS against the MAP GP on the rows measured next (held out)", "",
              "| Point | Model | Train / held out | LPD, GP / SAAS | RMSE, GP / SAAS | SAAS fit (CPU s) | SAAS top two |",
              "|---|---|---|---|---|---|---|"]
        for tag, r in allres.items():
            for k, v in r["saas"].items():
                L.append(f"| {tag} | {k} | {v['n_train']} / {v['n_held']} | {v['gp']['lpd']:.2f} / {v['saas']['lpd']:.2f} | "
                         f"{v['gp']['rmse']:.3g} / {v['saas']['rmse']:.3g} | {v['saas_fit_cpu']:.0f} | "
                         + ", ".join(f"{n} {w:.2f}" for n, w in list(v["saas_importance"].items())[:2]) + " |")
    if any(r.get("search") for r in allres.values()):
        L += ["", "### The search: gpbo7's GA + polish against pymoo's MixedVariableGA (log acquisition, exact on the grid)",
              "", "| Point | Seed | gpbo7 (s, settings at a bound) | MixedVariableGA (s, at a bound) | MixedVariableGA + polish |",
              "|---|---|---|---|---|"]
        for tag, r in allres.items():
            for s in r.get("search") or []:
                f = lambda v: "none" if v is None or not np.isfinite(v) else f"{v:.3f}"
                L.append(f"| {tag} | {s['seed']} | {f(s['ours'])} ({s['ours_s']:.0f} s, {s['ours_edge'] or 0:.2f}) | "
                         f"{f(s['mvga'])} ({s['mvga_s']:.0f} s, {s['mvga_edge'] or 0:.2f}) | {f(s['mvga_polish'])} |")
    if any(r.get("saas_search") for r in allres.values()):
        L += ["", "### saasbo7's search at the same points (one seed; the same acquisition and GA as gpbo7's)", "",
              "| Point | Rows (per quantity) | SAAS fits, all quantities (CPU s) | Search (wall s) | gpbo7's search (wall s) "
              "| Acquisition evaluations, SAAS / gpbo7 |", "|---|---|---|---|---|---|"]
        for tag, r in allres.items():
            x = r.get("saas_search")
            if x:
                L.append(f"| {tag} | " + ", ".join(f"{k} {n}" for k, n in x["rows"].items()) + f" | {x['fit_cpu']:.0f} | "
                         f"{x['search_wall']:.0f} | {x['map_search_wall']:.0f} | {x['evals']} / {x['map_evals']} |")
    return "\n".join(L) + "\n"


def main(argv):
    outdir = Path(argv[argv.index("--out") + 1]) if "--out" in argv else Path(".")
    outdir.mkdir(parents=True, exist_ok=True)
    global SAAS_SEARCH
    SAAS_SEARCH = "--saas-search" in argv
    specs = [a for a in argv if a.endswith(".npz") or ".npz:" in a]
    allres = {}
    for spec in specs:
        p = Path(spec.split(":")[0])
        key = "onr_cu" if p.parent.name.startswith("onr_cu") else "flaime_al"
        lab = "conventional" if "conventional" in str(p) or "/logs/" in str(p) else "vertical"
        tag = f"{lab}_{p.parent.name}_{p.stem}"
        allres[tag] = point(spec, key, outdir, "--no-saas" not in argv, "--no-search" not in argv, tag)
        (outdir / "points.json").write_text(json.dumps(allres, default=float))
        (outdir / "points.md").write_text(report(allres))
    print(report(allres))


if __name__ == "__main__":
    main(sys.argv[1:])
