"""Issue 605, item 3: a fair test of the network. At frozen points of the paired ``bofn7`` runs (``TWIN605_FREEZE``:
the decision's own data at chosen days), ``gpbo7``'s models and ``bofn7``'s network are fitted on the same data, and
compared on what they predict and on the true utility of what they pick.

    cd vertical-lab
    python out/twin6/checks/bofn605/frozen605.py FREEZE_DIR --out DIR [--max-alloys 40] [--days 180,244,300] [--wait-next]

The two differ only in the model: ``gpbo7`` has one BoTorch ``SingleTaskGP`` per measured quantity on the design's
unit vector (``bo7.Fit``); ``bofn7`` has the network (``bofn7.NodeFit`` per node, ``bofn7.NetModel``). Same rows, same
fitting (``fit_gpytorch_mll`` at BoTorch's defaults). Per frozen point and quantity (yield strength, log elongation,
log porosity, log crack density; copper adds the log corrosion rate) and for the planner's utility:

* **Leave one alloy out**: every row of one composition (its CALPHAD row, its lots' powder, its builds or deposits and
  its tests) out of every model, the models rebuilt on the rest with their fitted hyperparameters (BoTorch's
  ``load_state_dict``; no refit), and the alloy's rows predicted from its design alone. The network samples every node,
  as the acquisition does for a new design. Up to ``--max-alloys`` alloys a point, drawn at random.
* **Leave one family out**: the same with every alloy of a family held out together. A family is the largest
  alloying addition (aluminum: Mg, Si, Cu, Zn, Mn, ...; copper: Al, Ni, Mn, ...), for families of at least three alloys.
* **Next 30 days**: models fitted on the point's data, predicting the rows that are new in the same run's dump 25 to
  40 days later (the closest to 30).
* **Calibration**: the share of held-out readings inside the central 50 % and 90 % predictive intervals (noise
  included: the GP's fitted noise; for the network, its Monte Carlo spread plus the output node's noise), and the
  mean negative log predictive density under a normal approximation.
* **True utility of the picks**: ``bofn7``'s picks at that decision (the ones it made in the run), and ``gpbo7``'s
  picks from the same data (``bo7.Acq`` and ``acqopt.optimize`` with the dump's cost line, seeds, taboo set and
  designs in flight), each scored by the twin's truth at its own settings (``oracle.true_utility``, the mean of 8
  draws of the part's scatter, the seed's own truth).

Writes ``DIR/frozen605.json`` and ``DIR/frozen605.md``. Everything is simulated.
"""
from __future__ import annotations

import json
import lzma
import math
import pickle
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3]))
warnings.simplefilter("ignore")
torch.set_num_threads(1)

from twin.opt import acqopt as AO  # noqa: E402
from twin.opt import bo7 as B7  # noqa: E402
from twin.opt import bofn7 as BF  # noqa: E402

FAMILY_MIN = 3


def load(p):
    return pickle.load(lzma.open(p))


RUN_GA = dict(pop=64, gens=25, n_seed=12, polish_top=1, polish_rand=0, polish_iter=40)   # e218c76's, the paired runs'


def planner(rec):
    """A bofn7 for the dump's campaign and seed, searching with the paired runs' GA (``e218c76``: 64 x 25 and a 40-step
    polish), so that gpbo7's picks here come from the search bofn7's picks in the run came from."""
    pol = BF.BOFN7(rec["campaign"], rec["seed"], None)
    pol.GA = dict(RUN_GA)
    pol._setup_opt()
    return pol


def comp_of(U, E):
    return [tuple(np.round(u[:E], 6)) for u in np.atleast_2d(U)]


def family_of(dom, c):
    """The largest alloying addition (weight %)."""
    w = np.asarray(c) * dom.hi
    return dom.elements[int(np.argmax(w))] if w.max() > 0 else "none"


# ------------------------------------------------------------------------------------------------ models
def fit_gpbo7(rec, pol, keep=None, like=None):
    """gpbo7's models on the dump's rows (``keep``: a row mask per quantity); with ``like``, rebuilt with those
    models' hyperparameters instead of refitted."""
    out = {}
    for i, k in enumerate(pol.out):
        X, Y = np.array(rec["D"]["q"][k][0]), np.array(rec["D"]["q"][k][1])
        if keep is not None:
            X, Y = X[keep[k]], Y[keep[k]]
        f = B7.Fit(k, "gp", seed=int(rec["seed"]) * 31 + i)
        if like is None:
            f.update(X, Y)
        else:
            Xt = torch.as_tensor(X, dtype=torch.double)
            Yt = torch.as_tensor(Y, dtype=torch.double).reshape(-1, 1)
            m = f._new(Xt, Yt)
            m.load_state_dict(like[k].state_dict(), strict=False)
            f.model = m.eval()
        out[k] = f.model
    return out


def node_arrays(rec, nd, keep=None):
    U, Pa, Y = rec["rows"][nd.name]
    U, Pa, Y = np.array(U), np.array(Pa).reshape(len(U), -1), np.array(Y)
    if keep is not None:
        U, Pa, Y = U[keep[nd.name]], Pa[keep[nd.name]], Y[keep[nd.name]]
    return np.hstack([U[:, nd.cols], Pa]) if len(U) else np.zeros((0, len(nd.cols) + len(nd.parents))), Y


def fit_net(rec, pol, keep=None, like=None):
    """bofn7's network on the dump's rows; with ``like`` (a fitted network's NodeFits), rebuilt with their
    hyperparameters and input bounds."""
    fits = {}
    for i, nd in enumerate(pol.nodes):
        X, Y = node_arrays(rec, nd, keep)
        f = BF.NodeFit(nd.name, len(nd.cols), seed=int(rec["seed"]) * 31 + 100 + i)
        if like is None:
            f.update(X, Y)
        else:
            f.bounds = like[nd.name].bounds
            Xt = torch.as_tensor(X, dtype=torch.double)
            Yt = torch.as_tensor(Y, dtype=torch.double).reshape(-1, 1)
            m = f._new(Xt, Yt)
            m.load_state_dict(like[nd.name].model.state_dict(), strict=False)
            f.model = m.eval()
        fits[nd.name] = f
    return fits, BF.NetModel(pol.nodes, {k: f.model for k, f in fits.items()}, pol.out)


def pred_gpbo7(models, X, out):
    Xt = torch.as_tensor(np.atleast_2d(X), dtype=torch.double)
    mu, var = [], []
    with torch.no_grad():
        for k in out:
            p = models[k].posterior(Xt, observation_noise=True)
            mu.append(p.mean.reshape(-1).numpy())
            var.append(p.variance.reshape(-1).numpy())
    return np.stack(mu, -1), np.stack(var, -1)


def pred_net(net, fits, X, out, n=512):
    mu, var = net.predict(np.atleast_2d(X), n=n)
    noise = np.array([float(fits[k].model.likelihood.noise.detach().reshape(-1)[0]) *
                      float(fits[k].model.outcome_transform.stdvs.reshape(-1)[0]) ** 2 for k in out])
    return mu, var + noise


def util_pred(model_kind, models, X, pol, ref_rate, n=256):
    """E[utility] at designs X: gpbo7's objective on samples of each model (feasibility as the planner scores a
    result: utility times the density bar and the crack-free rule met)."""
    obj, cons = pol.objective(ref_rate)
    Xt = torch.as_tensor(np.atleast_2d(X), dtype=torch.double).unsqueeze(-2)          # (N, 1, d)
    from botorch.sampling import SobolQMCNormalSampler
    smp = SobolQMCNormalSampler(sample_shape=torch.Size([n]), seed=0)
    with torch.no_grad():
        if model_kind == "net":
            Z = smp(models.posterior(Xt))                                              # (n, N, 1, m)
        else:
            from botorch.models.model_list_gp_regression import ModelListGP
            Z = smp(ModelListGP(*[models[k] for k in pol.out]).posterior(Xt))
        u = obj(Z, Xt)
        feas = torch.ones_like(u)
        for c in cons:
            feas = feas * (c(Z) <= 0).double()
    return (u * feas).mean(0).reshape(-1).numpy()


# ------------------------------------------------------------------------------------------------ scores
def scores(y, mu, var):
    y, mu, sd = np.asarray(y, float), np.asarray(mu, float), np.sqrt(np.maximum(np.asarray(var, float), 1e-12))
    if not len(y):
        return None
    from scipy.stats import norm, spearmanr
    z = (y - mu) / sd
    return dict(n=int(len(y)), rmse=float(np.sqrt(np.mean((y - mu) ** 2))),
                spearman=float(spearmanr(mu, y).statistic) if len(y) > 2 and np.ptp(y) > 0 and np.ptp(mu) > 0 else None,
                cover50=float(np.mean(np.abs(z) <= norm.ppf(0.75))), cover90=float(np.mean(np.abs(z) <= norm.ppf(0.95))),
                nlpd=float(np.mean(0.5 * z ** 2 + np.log(sd) + 0.5 * math.log(2 * math.pi))))


def held_out_masks(rec, pol, comps_out):
    """Row masks (keep) per node and per gpbo7 quantity with every row of the compositions ``comps_out`` removed."""
    E = pol.dom.E
    keep_n = {nd.name: np.array([c not in comps_out for c in comp_of(np.array(rec["rows"][nd.name][0]), E)], bool)
              if len(rec["rows"][nd.name][0]) else np.zeros(0, bool) for nd in pol.nodes}
    keep_q = {k: np.array([c not in comps_out for c in comp_of(np.array(rec["D"]["q"][k][0]), E)], bool)
              if len(rec["D"]["q"][k][0]) else np.zeros(0, bool) for k in pol.out}
    return keep_n, keep_q


def evaluate_holdout(rec, pol, groups, fitted):
    """Predictions of each held-out group's rows by both models (rebuilt without the group)."""
    E = pol.dom.E
    g7, fits, _net = fitted
    obs_u = {}
    base = np.array(rec["D"]["base"])
    for x, u in zip(base, rec["D"]["obs"]):
        obs_u.setdefault(comp_of(x, E)[0], []).append((x, u))
    Y = {m: {k: ([], [], []) for k in list(pol.out) + ["utility"]} for m in ("gpbo7", "bofn7")}
    ref = (rec["D"].get("cu_ref") or (None, 9.0))[1]
    for grp in groups:
        keep_n, keep_q = held_out_masks(rec, pol, set(grp))
        if any(keep_n[nd.name].sum() < 2 for nd in pol.nodes) or any(keep_q[k].sum() < 2 for k in pol.out):
            continue
        m7 = fit_gpbo7(rec, pol, keep_q, like=g7)
        fn, net = fit_net(rec, pol, keep_n, like=fits)
        for k in pol.out:
            X = np.array(rec["D"]["q"][k][0])[~keep_q[k]]
            y = np.array(rec["D"]["q"][k][1])[~keep_q[k]]
            if not len(X):
                continue
            j = pol.out.index(k)
            mu7, v7 = pred_gpbo7(m7, X, pol.out)
            muN, vN = pred_net(net, fn, X, pol.out)
            for m, mu, v in (("gpbo7", mu7, v7), ("bofn7", muN, vN)):
                Y[m][k][0].extend(y)
                Y[m][k][1].extend(mu[:, j])
                Y[m][k][2].extend(v[:, j])
        xs = [xu for c in grp for xu in obs_u.get(c, [])]
        if xs:
            X = np.array([x for x, _ in xs])
            u = np.array([u for _, u in xs])
            for m, pu in (("gpbo7", util_pred("gp", m7, X, pol, ref)), ("bofn7", util_pred("net", net, X, pol, ref))):
                Y[m]["utility"][0].extend(u)
                Y[m]["utility"][1].extend(pu)
                Y[m]["utility"][2].extend(np.full(len(u), np.nan))
    out = {}
    for m in Y:
        out[m] = {}
        for k, (y, mu, v) in Y[m].items():
            if not y:
                continue
            if k == "utility":
                y, mu = np.array(y), np.array(mu)
                from scipy.stats import spearmanr
                out[m][k] = dict(n=len(y), rmse=float(np.sqrt(np.mean((y - mu) ** 2))),
                                 spearman=float(spearmanr(mu, y).statistic) if len(y) > 2 and np.ptp(y) > 0
                                 and np.ptp(mu) > 0 else None)
            else:
                out[m][k] = scores(y, mu, v)
    return out


def next30(rec, rec30, pol, fitted):
    """Rows in the later point that the earlier one doesn't have, predicted by the models fitted at the earlier point."""
    g7, fits, net = fitted
    out = {"gpbo7": {}, "bofn7": {}}
    for k in pol.out:
        X0 = {tuple(np.round(x, 9)) for x in np.array(rec["D"]["q"][k][0])}
        X1, Y1 = np.array(rec30["D"]["q"][k][0]), np.array(rec30["D"]["q"][k][1])
        new = np.array([tuple(np.round(x, 9)) not in X0 for x in X1], bool) if len(X1) else np.zeros(0, bool)
        if not new.any():
            continue
        X, y = X1[new], Y1[new]
        j = pol.out.index(k)
        mu7, v7 = pred_gpbo7(g7, X, pol.out)
        muN, vN = pred_net(net, fits, X, pol.out)
        out["gpbo7"][k] = scores(y, mu7[:, j], v7[:, j])
        out["bofn7"][k] = scores(y, muN[:, j], vN[:, j])
    return out


# ------------------------------------------------------------------------------------------------ picks
def gpbo7_picks(rec, pol, g7):
    """gpbo7's three picks from the dump's data, as ``bo7._BO7.propose`` makes them."""
    dom = pol.dom
    c = rec["cost"]
    cost = AO.CostModel(c["c0"], np.array(c["s"]), c.get("err", 0.0))
    made = B7.MadeModel(list(range(dom.E + 3)), seed=int(rec["seed"]))
    made.update(np.array(rec["D"]["made"][0]), np.array(rec["D"]["made"][1]))
    rng = np.random.default_rng([int(rec["seed"]), 605, int(rec["day"])])
    pend = list(np.asarray(rec["Xp"]).reshape(-1, dom.d))
    picked, out = [], []
    ref = (rec["D"].get("cu_ref") or (None, 9.0))[1]
    for _ in range(3):
        acq = B7.Acq(pol.key, g7, rec["D"]["base"], np.array(pend), made, cost, dom, seed=int(rng.integers(1 << 30)),
                     ref_rate=ref, mc=pol.MC)
        taboo = [(np.asarray(rec["U_made"]).reshape(-1, dom.E), pol.D_TAKEN),
                 (dom.comp_u(np.array(picked)) if picked else np.zeros((0, dom.E)), pol.D_BATCH)]
        res = AO.optimize(acq, dom, np.asarray(rec["seedZ"]).reshape(-1, dom.d), seed=int(rng.integers(1 << 30)),
                          cfg=pol.cfg, exclude=np.array(picked) if picked else None, taboo=taboo)
        z = res["z"]
        if z is None:
            break
        zg = dom.to_grid(z)
        z = zg if zg is not None else z
        picked.append(z)
        pend.append(dom.to_unit(z)[0])
        out.append(dict(kind="new", design=dom.to_design(z)))
    return out


def bofn7_picks(rec, pol):
    dom = pol.dom
    out = []
    for p in rec["picks"]:
        if p["kind"] == "new":
            out.append(dict(kind="new", design=dom.to_design(np.array(p["z"]))))
        else:
            out.append(dict(kind="reuse", design=dom.to_design(dom.from_unit(np.array(p["x"])[None])[0])))
    return out


def true_u(camp, design, n=8):
    from twin import oracle
    us = [oracle.true_utility(camp, design, [{}], np.random.default_rng(1000 + i))[0] for i in range(n)]
    return float(np.mean(us))


# ------------------------------------------------------------------------------------------------ main
def point(rec, rec30, max_alloys, rng):
    pol = planner(rec)
    E = pol.dom.E
    t0 = time.perf_counter()
    g7 = fit_gpbo7(rec, pol)
    fits, net = fit_net(rec, pol)
    t_fit = time.perf_counter() - t0
    fitted = (g7, fits, net)
    tested = sorted({c for c in comp_of(np.array(rec["D"]["base"]), E)}) if len(rec["D"]["base"]) else []
    built = sorted({c for c in comp_of(np.array(rec["D"]["q"]["log_por"][0]), E)})
    pool = built
    sel = [pool[i] for i in rng.permutation(len(pool))[:max_alloys]]
    res = dict(campaign=rec["campaign"], seed=rec["seed"], day=rec["day"], n_tested=len(tested), n_built=len(built),
               rows={k: len(rec["D"]["q"][k][0]) for k in pol.out}, fit_s=round(t_fit, 2))
    res["loao"] = evaluate_holdout(rec, pol, [[c] for c in sel], fitted)
    fam = {}
    for c in built:
        fam.setdefault(family_of(pol.dom, c), []).append(c)
    groups = [g for g in fam.values() if len(g) >= FAMILY_MIN and len(g) < len(built)]
    res["families"] = {f: len(g) for f, g in fam.items()}
    res["lofo"] = evaluate_holdout(rec, pol, groups, fitted) if groups else None
    res["next30"] = next30(rec, rec30, pol, fitted) if rec30 is not None else None
    from twin import oracle
    camp = oracle._camp(rec["campaign"], int(rec["seed"]))
    t1 = time.perf_counter()
    pk7 = gpbo7_picks(rec, pol, g7)
    res["gpbo7_search_s"] = round(time.perf_counter() - t1, 1)
    pkN = bofn7_picks(rec, pol)
    res["picks"] = dict(gpbo7=[dict(p, true=true_u(camp, p["design"])) for p in pk7],
                        bofn7=[dict(p, true=true_u(camp, p["design"])) for p in pkN])
    for m in ("gpbo7", "bofn7"):
        ts = [p["true"] for p in res["picks"][m]]
        res[f"{m}_pick_true_mean"] = float(np.mean(ts)) if ts else None
        res[f"{m}_pick_true_max"] = float(np.max(ts)) if ts else None
    res["best_obs"] = float(max(rec["D"]["obs"])) if rec["D"]["obs"] else None
    return res


def report(results):
    L = ["| Point | Tested / built | Model | " + " | ".join(
        f"{w}: RMSE, rank corr., in 90 %" for w in ("LOAO ys", "LOAO log por", "LOAO log crack")) +
         " | LOAO utility RMSE, rank corr. | LOFO ys RMSE | LOFO utility RMSE | next 30 d ys RMSE, in 90 % | next 30 d log por RMSE |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    f = lambda d, k, nd=3: "–" if not d or d.get(k) is None else f"{d[k]:.{nd}f}"       # noqa: E731
    for r in results:
        for m in ("gpbo7", "bofn7"):
            lo, lf, nx = r["loao"].get(m, {}), (r.get("lofo") or {}).get(m, {}), (r.get("next30") or {}).get(m, {})
            cells = []
            for k in ("ys", "log_por", "log_crack"):
                s = lo.get(k)
                cells.append("–" if not s else f"{s['rmse']:.3g}, {f(s, 'spearman', 2)}, {s['cover90']:.2f}")
            u = lo.get("utility")
            uc = "–" if not u else f"{u['rmse']:.3f}, {f(u, 'spearman', 2)}"
            lys = "–" if not lf.get("ys") else f"{lf['ys']['rmse']:.3g}"
            lu = "–" if not lf.get("utility") else f"{lf['utility']['rmse']:.3f}"
            nys = "–" if not nx.get("ys") else f"{nx['ys']['rmse']:.3g}, {nx['ys']['cover90']:.2f}"
            npo = "–" if not nx.get("log_por") else f"{nx['log_por']['rmse']:.3g}"
            L.append(f"| {r['campaign']} s{r['seed']} d{r['day']:.0f} | {r['n_tested']} / {r['n_built']} | {m} | "
                     + " | ".join(cells) + f" | {uc} | {lys} | {lu} | {nys} | {npo} |")
    L += ["", "True utility of the picks at each point (the mean of 8 draws of each pick's part, the seed's truth):", "",
          "| Point | Best measured so far | gpbo7: mean, best pick | bofn7: mean, best pick | bofn7's picks |", "|---|---|---|---|---|"]
    for r in results:
        kinds = ", ".join(p["kind"] for p in r["picks"]["bofn7"])
        L.append(f"| {r['campaign']} s{r['seed']} d{r['day']:.0f} | {f(r, 'best_obs')} | {f(r, 'gpbo7_pick_true_mean')}, "
                 f"{f(r, 'gpbo7_pick_true_max')} | {f(r, 'bofn7_pick_true_mean')}, {f(r, 'bofn7_pick_true_max')} | {kinds} |")
    L += ["", "Over all points, by campaign (mean over points; ``bofn7 better`` counts the points where the network's "
          "number is the better one):", "",
          "| Campaign | Measure | Points | gpbo7 | bofn7 | bofn7 better |", "|---|---|---|---|---|---|"]
    for camp in sorted({r["campaign"] for r in results}):
        rs = [r for r in results if r["campaign"] == camp]
        meas = []
        for blk, lbl in (("loao", "leave one alloy out"), ("lofo", "leave one family out"), ("next30", "next 30 days")):
            for q in ("ys", "log_el", "log_por", "log_crack", "log_rate", "utility"):
                for stat, better in (("rmse", -1), ("spearman", 1), ("cover90", 0), ("nlpd", -1)):
                    meas.append((blk, lbl, q, stat, better))
        for blk, lbl, q, stat, better in meas:
            pairs = []
            for r in rs:
                a = ((r.get(blk) or {}).get("gpbo7") or {}).get(q) or {}
                b = ((r.get(blk) or {}).get("bofn7") or {}).get(q) or {}
                if a.get(stat) is not None and b.get(stat) is not None:
                    pairs.append((float(a[stat]), float(b[stat])))
            if not pairs:
                continue
            A, B = np.array(pairs).T
            if better == 0:                                   # coverage: closer to 0.90 is better
                wins = int(np.sum(np.abs(B - 0.9) < np.abs(A - 0.9) - 1e-12))
            else:
                wins = int(np.sum(better * (B - A) > 1e-12))
            L.append(f"| {camp} | {lbl}, {q}, {stat} | {len(pairs)} | {A.mean():.3g} | {B.mean():.3g} | {wins} of {len(pairs)} |")
        pk = [(r["gpbo7_pick_true_mean"], r["bofn7_pick_true_mean"]) for r in rs
              if r.get("gpbo7_pick_true_mean") is not None and r.get("bofn7_pick_true_mean") is not None]
        if pk:
            A, B = np.array(pk).T
            L.append(f"| {camp} | true utility of the picks (mean over a decision's picks) | {len(pk)} | {A.mean():.3f} | "
                     f"{B.mean():.3f} | {int(np.sum(B > A + 1e-12))} of {len(pk)} |")
        pk = [(r["gpbo7_pick_true_max"], r["bofn7_pick_true_max"]) for r in rs
              if r.get("gpbo7_pick_true_max") is not None and r.get("bofn7_pick_true_max") is not None]
        if pk:
            A, B = np.array(pk).T
            L.append(f"| {camp} | true utility of the picks (best of a decision's picks) | {len(pk)} | {A.mean():.3f} | "
                     f"{B.mean():.3f} | {int(np.sum(B > A + 1e-12))} of {len(pk)} |")
    return "\n".join(L) + "\n"


def main(argv):
    d = Path(argv[0])
    outdir = Path(argv[argv.index("--out") + 1]) if "--out" in argv else d
    max_alloys = int(argv[argv.index("--max-alloys") + 1]) if "--max-alloys" in argv else 40
    only = argv[argv.index("--only") + 1].split(",") if "--only" in argv else None
    days = {int(x) for x in argv[argv.index("--days") + 1].split(",")} if "--days" in argv else None
    wait_next = "--wait-next" in argv          # leave a point until the dump 25-40 days later exists
    outdir.mkdir(parents=True, exist_ok=True)
    files = sorted(d.glob("*.pkl.xz"))
    recs = {p.name: p for p in files}
    results = []
    prev = json.loads((outdir / "frozen605.json").read_text()) if (outdir / "frozen605.json").exists() else []
    seen = {(r["campaign"], r["seed"], round(r["day"])) for r in prev}
    results = list(prev)
    for p in files:
        if only and not any(o in p.name for o in only):
            continue
        rec = load(p)
        if (rec["campaign"], rec["seed"], round(rec["day"])) in seen:
            continue
        day = int(p.name.rsplit("_d", 1)[1].split(".")[0])
        stem = p.name.rsplit("_d", 1)[0]
        # the same run's dump closest to 30 days later (25 to 40 days)
        later = [(abs(int(q.rsplit("_d", 1)[1].split(".")[0]) - day - 30), q) for q in recs
                 if q.rsplit("_d", 1)[0] == stem and 25 <= int(q.rsplit("_d", 1)[1].split(".")[0]) - day <= 40]
        nxt = recs[min(later)[1]] if later else None
        if days is not None and day not in days:
            continue
        if wait_next and nxt is None:
            continue
        rec30 = load(nxt) if nxt is not None else None
        t0 = time.perf_counter()
        r = point(rec, rec30, max_alloys, np.random.default_rng(day))
        r["wall_s"] = round(time.perf_counter() - t0, 1)
        r["file"] = p.name
        results.append(r)
        print(p.name, "done", r["wall_s"], "s", flush=True)
        (outdir / "frozen605.json").write_text(json.dumps(results, indent=1, default=float))
        (outdir / "frozen605.md").write_text(report(results))
    print(report(results))


if __name__ == "__main__":
    main(sys.argv[1:])
