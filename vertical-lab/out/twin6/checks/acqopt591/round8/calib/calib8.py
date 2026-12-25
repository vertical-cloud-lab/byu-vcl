"""Round 8 of issue 591, item 6: does refitting gpbo7's porosity model at 5 % row growth, instead of 10 %, make it
better calibrated, and what does it cost?

    cd vertical-lab
    OMP_NUM_THREADS=1 python out/twin6/checks/acqopt591/round8/calib/calib8.py [--trace TRACE] [--out DIR]
        [--growth 0.10,0.05] [--names log_por,log_crack] [--days 150.67,180,214,240,270,300,330,365]
        [--fold-refit-max N] [--until DAY] [--tag _por]
    python out/twin6/checks/acqopt591/round8/calib/calib8.py --report [--out DIR]     # DIR/calib_tables.md
    python out/twin6/checks/acqopt591/round8/calib/calib8.py --check-loo [--out DIR]  # DIR/check_loo.json

**The replay.** The aluminum rows of a traced run (default: round 7's paired ``gpbo7``, automated lab, seed 0) are
rebuilt with ``round8/search/frozen.py`` (``frozen_point``: one row a build, as ``bo7.data_al`` makes them) in the
order they came back, and fed to ``bo7.Fit`` at the run's own decision days (its decision log, 254 searches from day
150.7), once per refit growth, with the planner's seeds (``seed * 31 + i``). ``Fit`` refits when the rows have grown
by the growth since its last fit and otherwise conditions on the new rows, exactly as in the run.

**What is scored**, at each report day (the last decision at or before it; the first decision for a day before it),
for the model each replay holds then and for a model refitted on that day's rows (``fresh``, what refitting at every
decision would hold):

* **leave-one-out (LOO)**: each row predicted from all the others, *with the model's own hyperparameters and
  standardisation* (closed form, Rasmussen and Williams 2006, eq. 5.12), so that a held model is scored as the planner
  holds it: the z-scores (y - mu) / sd with sd including the noise, their mean and sd (0 and 1 if the model is
  calibrated), the shares inside the 68 % (|z| < 1) and 95 % (|z| < 1.96) intervals, and the mean log predictive
  density (LPD). ``--fold-refit-max N`` adds round 7's own LOO (``round7/points.py`` ``loo``: BoTorch's
  ``batch_cross_validation``, the hyperparameters refitted in every fold) at days with at most N rows, as a check.
* **leave-one-family-out (LOFO) parity**: a family is an alloy's element set (the elements present, aluminum the
  balance); every family's rows predicted from the other families' at once (the block form of the same closed form,
  hyperparameters again the model's own): RMSE, R^2, z mean and sd, the same coverages.
* **the next 30 days** (as round 7's ``fitcost.py``): the rows that come back in the 30 days after the day, predicted
  by the model of the day: z mean and sd, LPD.

Over every decision of the replay the LOO metrics of the held model, and its z-scores and LPD on the next 30 days'
rows, are also kept (``series``), so the two growths can be compared on average, not only on the report days. Fit CPU
seconds and the refit count of each replay are recorded. Metrics reuse ``round7/points.py``'s ``_metrics`` (n, RMSE,
R^2, z sd, 95 % coverage, LPD) and add z mean and 68 % coverage. Writes ``DIR/calib8{TAG}.json``; ``--report`` turns
them into ``DIR/calib_tables.md``, and ``--check-loo`` checks both closed forms against brute force
(``DIR/check_loo.json``). Everything is simulated.
"""
from __future__ import annotations

import json
import lzma
import math
import sys
import time
import warnings
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[5]                                   # vertical-lab
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE.parent / "search"))           # frozen.py
sys.path.insert(0, str(HERE.parents[1] / "round7"))       # points.py
warnings.simplefilter("ignore")

TRACE = ROOT / "out/twin6/checks/acqopt591/round7/paired/runs/vertical_gpbo7_s0.trace.json.xz"
KEY = "flaime_al"
DAYS = (150.67, 180.0, 214.0, 240.0, 270.0, 300.0, 330.0, 365.0)
KEEP_ROWS_AT = (270.0, 365.0)          # per-row LOO and LOFO predictions kept in the JSON at these report days
HORIZON = 30.0
F_MIN = 10                             # the next 30 days' averages: decisions whose window holds at least this many rows


def _torch():
    import torch
    torch.set_num_threads(1)
    return torch


# ------------------------------------------------------------------------------------------------- the rows
def rows_in_order(trace, key=KEY):
    """Every build's row as ``frozen_point`` makes it, in the order the results came back, and each row's release day:
    ``(P, t)`` with ``P = frozen_point(trace, key, inf)`` and ``t[i]`` the day row ``i`` of the porosity and crack models
    came back. ``frozen_point`` sorts those rows by (release day, build id), so the rows at any day are a prefix."""
    import frozen
    P = frozen.frozen_point(trace, key, 1e9, decisions=None)
    C = json.load(lzma.open(trace, "rt"))["campaigns"][key]
    t = np.array(sorted((B["t_d"], B["id"]) for D in C["designs"] if D["lots"] for B in D["builds"]))[:, 0]
    t = t.astype(float)
    assert len(t) == len(P["q"]["log_por"][1]), (len(t), len(P["q"]["log_por"][1]))
    return P, t


def decision_days(trace, key=KEY):
    import frozen
    p = frozen._decisions_path(trace, key)
    recs = [json.loads(line) for line in lzma.open(p, "rt")]
    return [dict(day=float(r["day"]), n_q=r["n_q"], what=r["what"], hyper=r.get("hyper") or {}) for r in recs], str(p)


def families(X, E):
    """An alloy's family: its element set (the composition columns that are not 0)."""
    return [tuple(int(j) for j in np.flatnonzero(x[:E] > 0)) for x in X]


# ------------------------------------------------------------------------------------------------- the closed forms
def _parts(m):
    """A ``SingleTaskGP``'s (or a model ``condition_on_observations`` made from one) hyperparameters: the outcome
    standardisation (mean, sd), the noise and the constant mean, all in standardised units."""
    ot = m.outcome_transform
    return (float(ot.means.reshape(-1)[0]), float(ot.stdvs.reshape(-1)[0]), float(m.likelihood.noise.reshape(-1)[0]),
            float(m.mean_module.constant.reshape(-1)[0]))


def _kinv(m, X, Y):
    torch = _torch()
    from linear_operator.utils.cholesky import psd_safe_cholesky
    mean, sd, noise, c = _parts(m)
    Xt = torch.as_tensor(np.asarray(X, float), dtype=torch.double)
    with torch.no_grad():
        Xn = m.input_transform(Xt) if getattr(m, "input_transform", None) is not None else Xt
        K = m.covar_module(Xn).to_dense() + noise * torch.eye(len(Xt), dtype=torch.double)
        L = psd_safe_cholesky(K)
        Ki = torch.cholesky_inverse(L)
        ys = (torch.as_tensor(np.asarray(Y, float), dtype=torch.double) - mean) / sd - c
        alpha = Ki @ ys
    return Ki, alpha, ys, (mean, sd, noise, c)


def loo_fixed(m, X, Y, groups=None):
    """Leave-one-out (``groups=None``) or leave-one-group-out predictive of each row of (X, Y) from the others, under
    ``m``'s own hyperparameters and standardisation: mu_i = y_i - [K^-1 y]_i / [K^-1]_ii, var_i = 1 / [K^-1]_ii
    (Rasmussen and Williams 2006, eq. 5.12; for a group G, mu_G = y_G - ([K^-1]_GG)^-1 [K^-1 y]_G and the covariance
    ([K^-1]_GG)^-1). K includes the noise, so the sd is of a new reading. Returns (mu, sd) in y's units."""
    torch = _torch()
    Ki, alpha, ys, (mean, sd, noise, c) = _kinv(m, X, Y)
    with torch.no_grad():
        if groups is None:
            d = Ki.diagonal()
            mu_s, var_s = ys - alpha / d, 1.0 / d
        else:
            mu_s, var_s = torch.empty_like(ys), torch.empty_like(ys)
            ix = {}
            keys = np.array([ix.setdefault(g, len(ix)) for g in groups])
            for g in range(len(ix)):
                idx = torch.as_tensor(np.flatnonzero(keys == g))
                A = torch.linalg.inv(Ki[idx][:, idx])
                mu_s[idx] = ys[idx] - A @ alpha[idx]
                var_s[idx] = A.diagonal()
    mu = mean + sd * (mu_s + c)
    s = sd * var_s.clamp_min(1e-12).sqrt()
    return mu.numpy(), s.numpy()


def check_closed_form(m, X, Y, Xq):
    """|difference| between the closed form's posterior mean and sd at new points and ``m.posterior`` (a check that
    ``_parts`` reads the model the planner holds, conditioned rows included)."""
    torch = _torch()
    Ki, alpha, ys, (mean, sd, noise, c) = _kinv(m, X, Y)
    Xt = torch.as_tensor(np.asarray(X, float), dtype=torch.double)
    Xq = torch.as_tensor(np.asarray(Xq, float), dtype=torch.double)
    with torch.no_grad():
        k = m.covar_module(m.input_transform(Xq), m.input_transform(Xt)).to_dense()
        kqq = m.covar_module(m.input_transform(Xq)).to_dense().diagonal()
        mu = mean + sd * (c + k @ alpha)
        var = sd ** 2 * (kqq - (k @ Ki * k).sum(-1) + noise)
        p = m.posterior(Xq, observation_noise=True)
        return float((p.mean.reshape(-1) - mu).abs().max()), float((p.variance.reshape(-1).sqrt() - var.sqrt()).abs().max())


def brute_loo(m, X, Y, groups=None):
    """The same predictive by brute force, for a check of ``loo_fixed``: for each row (or group), a new
    ``SingleTaskGP`` on the other rows with ``m``'s kernel, noise and constant mean, its outcomes standardised by ``m``'s
    own mean and sd (no outcome transform), asked for the left-out rows with the observation noise."""
    import copy
    torch = _torch()
    from botorch.models import SingleTaskGP
    mean, sd, noise, c = _parts(m)
    Xt = torch.as_tensor(np.asarray(X, float), dtype=torch.double)
    ys = (torch.as_tensor(np.asarray(Y, float), dtype=torch.double) - mean) / sd
    keys = list(range(len(Xt))) if groups is None else groups
    ix = {}
    lab = np.array([ix.setdefault(g, len(ix)) for g in keys])
    mu, var = np.empty(len(Xt)), np.empty(len(Xt))
    for g in range(len(ix)):
        te = lab == g
        tr = torch.as_tensor(~te)
        g_m = SingleTaskGP(Xt[tr], ys[tr].reshape(-1, 1), input_transform=copy.deepcopy(m.input_transform),
                           outcome_transform=None, covar_module=copy.deepcopy(m.covar_module))
        g_m.likelihood.noise = noise
        g_m.mean_module.constant.data.fill_(c)
        g_m.eval()
        with torch.no_grad():
            p = g_m.posterior(Xt[torch.as_tensor(te)], observation_noise=True)
            mu[te] = mean + sd * p.mean.reshape(-1).numpy()
            var[te] = sd ** 2 * p.variance.reshape(-1).numpy()
    return mu, np.sqrt(var)


def check_loo(trace, days=(214.0, 270.0)):
    """|closed form - brute force| for LOO and LOFO, a model fitted on the porosity rows at each day."""
    import frozen
    from twin.opt import bo7
    out = {}
    for day in days:
        P = frozen.frozen_point(trace, KEY, day, decisions=None)
        X, Y = P["q"]["log_por"]
        f = bo7.Fit("log_por", "gp", 0.0, 8, seed=2)
        f.update(X, Y)
        fam = families(X, 15)
        a, b = loo_fixed(f.model, X, Y)
        a2, b2 = brute_loo(f.model, X, Y)
        a3, b3 = loo_fixed(f.model, X, Y, groups=fam)
        a4, b4 = brute_loo(f.model, X, Y, groups=fam)
        out[str(day)] = dict(n=int(len(Y)), families=len(set(fam)), loo_mu=float(np.abs(a - a2).max()),
                             loo_sd=float(np.abs(b - b2).max()), lofo_mu=float(np.abs(a3 - a4).max()),
                             lofo_sd=float(np.abs(b3 - b4).max()))
        print("check", day, out[str(day)], flush=True)
    return out


def predict(m, X):
    torch = _torch()
    with torch.no_grad():
        p = m.posterior(torch.as_tensor(np.asarray(X, float), dtype=torch.double), observation_noise=True)
        return p.mean.reshape(-1).numpy(), p.variance.clamp_min(1e-12).sqrt().reshape(-1).numpy()


def metrics(y, mu, sd):
    """``round7/points.py``'s ``_metrics`` (n, rmse, r2, z_sd, cover95, lpd) with the z-scores' mean and the 68 %
    interval's coverage added."""
    import points
    out = points._metrics(y, mu, sd)
    z = (np.asarray(y) - np.asarray(mu)) / np.maximum(np.asarray(sd), 1e-9)
    out.update(z_mean=float(z.mean()), cover68=float((np.abs(z) < 1.0).mean()))
    return {k: (round(v, 5) if isinstance(v, float) else v) for k, v in out.items()}


def hyper(m) -> dict:
    mean, sd, noise, c = _parts(m)
    ls = m.covar_module.lengthscale.detach().reshape(-1).numpy()
    return dict(y_mean=round(mean, 5), y_sd=round(sd, 5), noise=round(noise, 6), const=round(c, 5),
                ls_median=round(float(np.median(ls)), 4), ls_min=round(float(ls.min()), 4), ls=[round(float(x), 4) for x in ls])


# ------------------------------------------------------------------------------------------------- the replay
def score_point(m, X, Y, fam, Xh, Yh, keep_rows=False, fold_refit=False):
    mu, sd = loo_fixed(m, X, Y)
    out = dict(loo=metrics(Y, mu, sd))
    muf, sdf = loo_fixed(m, X, Y, groups=fam)
    out["lofo"] = metrics(Y, muf, sdf)
    out["lofo"]["families"] = len(set(fam))
    if len(Yh):
        mh, sh = predict(m, Xh)
        out["next30"] = metrics(Yh, mh, sh)
    if keep_rows:
        out["rows"] = dict(y=np.round(Y, 4).tolist(), loo_mu=np.round(mu, 4).tolist(), loo_sd=np.round(sd, 4).tolist(),
                           lofo_mu=np.round(muf, 4).tolist(), lofo_sd=np.round(sdf, 4).tolist())
    if fold_refit:
        import points
        t0 = time.process_time()
        a, b = points.loo(X, Y.reshape(-1, 1))
        out["loo_refit_per_fold"] = metrics(Y, a, b)
        out["loo_refit_per_fold"]["cpu_s"] = round(time.process_time() - t0, 2)
    return out


def replay(P, t, decisions, names, growths, report_days, seed=0, fold_refit_max=0):
    torch = _torch()
    from twin.opt import bo7
    E = 15 if KEY == "flaime_al" else None
    res = dict(replays={}, fresh={}, fidelity={})
    # the report points: the last decision at or before each report day (the first decision for a day before it)
    dd = [r["day"] for r in decisions]
    rep = {}
    for day in report_days:
        j = max([i for i, x in enumerate(dd) if x <= day + 1e-9], default=0)
        rep[j] = day
    # rows each decision held, and how that agrees with the run's own decision log
    n_at = [int(np.searchsorted(t, r["day"], side="right")) for r in decisions]
    res["fidelity"]["n_rows_equal_to_run"] = {k: int(sum(n == r["n_q"][k] for n, r in zip(n_at, decisions))) for k in names}
    res["fidelity"]["decisions"] = len(decisions)
    res["fidelity"]["n_rows_off_by"] = {k: sorted({int(n - r["n_q"][k]) for n, r in zip(n_at, decisions)}) for k in names}
    res["report_points"] = {str(day): dict(decision=j, day=dd[j], n=n_at[j]) for j, day in sorted(rep.items())}
    for g in growths:
        R = res["replays"][f"{g:g}"] = {}
        for i, k in enumerate(bo7.AL_OUT):
            if k not in names:
                continue
            X_all, Y_all = P["q"][k]
            fam_all = families(X_all, E)
            f = bo7.Fit(k, "gp", g, bo7._BO7.REFIT_MIN, seed=int(seed) * 31 + i)
            series, points_ = [], {}
            cpu = dict(fit=0.0, cond=0.0)
            counts = dict(fit=0, cond=0, same=0, rebuild=0)
            agree = 0
            for j, r in enumerate(decisions):
                n = n_at[j]
                if n < 1:
                    continue
                X, Y = X_all[:n], Y_all[:n]
                s0 = time.process_time()
                what = f.update(X, Y)
                dt = time.process_time() - s0
                counts[what] += 1
                if what in ("fit", "cond", "rebuild"):
                    cpu["fit" if what == "fit" else "cond"] += dt
                agree += int(what == r["what"].get(k))
                rec = dict(day=r["day"], n=n, what=what, n_fit_rows=int(f.n_fit_rows))
                if n >= 4:
                    if what != "same" or not series or "lpd" not in series[-1]:
                        mu, sd = loo_fixed(f.model, X, Y)
                        mm = metrics(Y, mu, sd)
                    rec.update({a: mm[a] for a in ("z_mean", "z_sd", "cover68", "cover95", "lpd", "rmse")})
                    H = (t > r["day"]) & (t <= r["day"] + HORIZON)        # the next 30 days' rows, by the same model
                    if H.sum() >= 2:
                        if what != "same" or "f_lpd" not in series[-1] or series[-1].get("f_n") != int(H.sum()):
                            mh, sh = predict(f.model, X_all[H])
                            fm = metrics(Y_all[H], mh, sh)
                        rec.update(f_n=int(H.sum()), **{"f_" + a: fm[a] for a in ("z_mean", "z_sd", "cover95", "lpd", "rmse")})
                series.append(rec)
                if j in rep:
                    day = rep[j]
                    H = (t > r["day"]) & (t <= r["day"] + HORIZON)
                    pt = score_point(f.model, X, Y, fam_all[:n], X_all[H], Y_all[H],
                                     keep_rows=any(abs(day - x) < 1e-6 for x in KEEP_ROWS_AT))
                    pt.update(day=r["day"], n=n, n_fit_rows=int(f.n_fit_rows), rows_since_fit=int(n - f.n_fit_rows),
                              what=what, hyper=hyper(f.model), run_hyper=r["hyper"].get(k))
                    if what == "cond" and "check" not in res["fidelity"]:
                        rng = np.random.default_rng(0)
                        res["fidelity"]["check"] = dict(zip(("max_abs_mean", "max_abs_sd"), check_closed_form(
                            f.model, X, Y, rng.random((16, X.shape[1])))), day=r["day"], name=k, growth=g)
                    points_[str(day)] = pt
                    print(f"growth {g:g} {k} day {r['day']:.2f} n {n} fit@{f.n_fit_rows} {what}: "
                          f"LOO z {pt['loo']['z_mean']:+.2f}/{pt['loo']['z_sd']:.2f} c68 {pt['loo']['cover68']:.2f} "
                          f"c95 {pt['loo']['cover95']:.2f} lpd {pt['loo']['lpd']:.2f} | LOFO rmse {pt['lofo']['rmse']:.3f} "
                          f"r2 {pt['lofo']['r2']:.2f} z {pt['lofo']['z_mean']:+.2f}/{pt['lofo']['z_sd']:.2f}", flush=True)
            R[k] = dict(counts=counts, cpu_s={a: round(b, 2) for a, b in cpu.items()}, agree_with_run=agree,
                        fit_rows=[x[0] for x in f.log if x[1] == "fit"], series=series, points=points_)
            print(f"growth {g:g} {k}: {counts}, CPU {cpu}, decisions agreeing with the run's own {agree}/{len(decisions)}",
                  flush=True)
    # a refit on each report day's rows: the model refitting at every decision would hold then
    for i, k in enumerate(bo7.AL_OUT):
        if k not in names:
            continue
        X_all, Y_all = P["q"][k]
        fam_all = families(X_all, E)
        res["fresh"][k] = {}
        for j, day in sorted(rep.items()):
            n = n_at[j]
            X, Y = X_all[:n], Y_all[:n]
            f = bo7.Fit(k, "gp", 0.0, bo7._BO7.REFIT_MIN, seed=int(seed) * 31 + i)
            s0 = time.process_time()
            f.update(X, Y)
            dt = time.process_time() - s0
            H = (t > dd[j]) & (t <= dd[j] + HORIZON)
            pt = score_point(f.model, X, Y, fam_all[:n], X_all[H], Y_all[H],
                             keep_rows=any(abs(day - x) < 1e-6 for x in KEEP_ROWS_AT),
                             fold_refit=0 < n <= fold_refit_max)
            pt.update(day=dd[j], n=n, fit_cpu_s=round(dt, 2), hyper=hyper(f.model))
            res["fresh"][k][str(day)] = pt
            print(f"fresh {k} day {dd[j]:.2f} n {n} ({dt:.1f} s): LOO z {pt['loo']['z_mean']:+.2f}/{pt['loo']['z_sd']:.2f} "
                  f"c68 {pt['loo']['cover68']:.2f} c95 {pt['loo']['cover95']:.2f} lpd {pt['loo']['lpd']:.2f} | LOFO rmse "
                  f"{pt['lofo']['rmse']:.3f} r2 {pt['lofo']['r2']:.2f}" + (
                      f" | refit-per-fold LOO z sd {pt['loo_refit_per_fold']['z_sd']:.2f}" if "loo_refit_per_fold" in pt else ""),
                  flush=True)
    return res


# ------------------------------------------------------------------------------------------------- the tables
def _fmt_z(m):
    return f"{m['z_mean']:+.2f} / {m['z_sd']:.2f}"


def report(out: Path) -> str:
    """Markdown tables from ``DIR/calib8*.json`` (one file a quantity or one for all)."""
    from twin.opt import think6
    res = {}
    for f in sorted(out.glob("calib8*.json")):
        r = json.loads(f.read_text())
        for k in r["names"]:
            res[k] = r
    L = []
    for k, r in res.items():
        gs = [f"{g:g}" for g in r["growths"]]
        R = {g: r["replays"][g][k] for g in gs}
        F = r["fresh"][k]
        days = list(F)
        L += [f"#### {k}: leave-one-out, the model each replay holds (z mean / sd; share inside the 68 % and 95 % "
              f"intervals; LPD), and a refit on the day's rows", "",
              "| Day | Rows | Rows since the last refit: " + " / ".join(f"{100 * float(g):.0f} %" for g in gs) + " | "
              + " | ".join(f"{100 * float(g):.0f} %: z | c68 / c95 | LPD" for g in gs) + " | refit on the day: z | c68 / c95 | LPD |",
              "|---|---|---|" + "---|---|---|" * (len(gs) + 1)]
        for d in days:
            P = {g: R[g]["points"][d] for g in gs}
            row = f"| {F[d]['day']:.1f} | {F[d]['n']} | " + " / ".join(str(P[g]["rows_since_fit"]) for g in gs) + " | "
            for m in [P[g]["loo"] for g in gs] + [F[d]["loo"]]:
                row += f"{_fmt_z(m)} | {m['cover68']:.2f} / {m['cover95']:.2f} | {m['lpd']:.2f} | "
            L.append(row.rstrip())
        L += ["", f"#### {k}: leave-one-family-out parity (a family is an alloy's element set; RMSE in log units, R^2, "
              "z mean / sd), and the next 30 days' rows predicted by the model of the day (z mean / sd)", "",
              "| Day | Families | " + " | ".join(f"{100 * float(g):.0f} %: RMSE | R^2 | z" for g in gs)
              + " | refit on the day: RMSE | R^2 | z | Next 30 days: rows | " + " | ".join(
                  f"{100 * float(g):.0f} %: z" for g in gs) + " | refit: z |",
              "|---|---|" + "---|---|---|" * (len(gs) + 1) + "---|" * (len(gs) + 2)]
        for d in days:
            P = {g: R[g]["points"][d] for g in gs}
            row = f"| {F[d]['day']:.1f} | {F[d]['lofo']['families']} | "
            for m in [P[g]["lofo"] for g in gs] + [F[d]["lofo"]]:
                row += f"{m['rmse']:.3f} | {m['r2']:.2f} | {_fmt_z(m)} | "
            nx = F[d].get("next30")
            few = not nx or nx["n"] < 5                            # the run's last day: too few rows for an sd
            row += f"{nx['n'] if nx else 0} | " + " | ".join(
                (_fmt_z(P[g]["next30"]) if "next30" in P[g] and not few else "–") for g in gs) + " | " + (
                _fmt_z(nx) if not few else "–") + " |"
            L.append(row)
        # every decision: averages of the held model's LOO metrics
        L += ["", f"#### {k}: every decision of the replay (LOO of the model held at it, averaged over decisions)", "",
              "| Growth | Decisions | Refits / conditioned / unchanged | Fit CPU s (measured) | Charged by the twin "
              "(think6), s | z mean | z sd | c68 | c95 | LPD | Decisions where the two differ: z sd | c68 | c95 | LPD "
              f"| Next 30 days (windows of {F_MIN}+ rows): z mean | z sd | c95 | LPD | Where the two differ: z sd | LPD |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
        S = {g: [x for x in R[g]["series"] if x["n"] >= 20] for g in gs}
        days_differ = None
        if len(gs) == 2:
            a = {x["day"]: x["n_fit_rows"] for x in S[gs[0]]}
            days_differ = {x["day"] for x in S[gs[1]] if a.get(x["day"]) != x["n_fit_rows"]}
        for g in gs:
            X = S[g]
            c = R[g]["counts"]
            charged = sum(think6.map_fit_s(n, 23) for n in R[g]["fit_rows"]) + sum(  # the planner's thinking ledger
                think6.rebuild_s(x["n"], 23) for x in R[g]["series"] if x["what"] == "cond")
            mean = lambda key, xs: float(np.mean([x[key] for x in xs])) if xs else float("nan")  # noqa: E731
            D = [x for x in X if days_differ is not None and x["day"] in days_differ]
            L.append(f"| {100 * float(g):.0f} % | {len(X)} (n >= 20) | {c['fit']} / {c['cond'] + c['rebuild']} / {c['same']} | "
                     f"{R[g]['cpu_s']['fit'] + R[g]['cpu_s']['cond']:.0f} | {charged:.0f} | {mean('z_mean', X):+.3f} | "
                     f"{mean('z_sd', X):.3f} | {mean('cover68', X):.3f} | {mean('cover95', X):.3f} | {mean('lpd', X):.3f} | "
                     + (f"{len(D)}: {mean('z_sd', D):.3f} | {mean('cover68', D):.3f} | {mean('cover95', D):.3f} | "
                        f"{mean('lpd', D):.3f} |" if D else "– | – | – | – |")
                     + (lambda Xf, Df: f" {mean('f_z_mean', Xf):+.3f} | {mean('f_z_sd', Xf):.3f} | {mean('f_cover95', Xf):.3f} | "
                        f"{mean('f_lpd', Xf):.3f} | " + (f"{mean('f_z_sd', Df):.3f} | {mean('f_lpd', Df):.3f} |" if Df else "– | – |"))(
                         [x for x in X if x.get("f_n", 0) >= F_MIN], [x for x in D if x.get("f_n", 0) >= F_MIN]))
        if days_differ:
            A = {x["day"]: x for x in S[gs[0]]}
            B = {x["day"]: x for x in S[gs[1]]}
            L += ["", f"#### {k}: {100 * float(gs[1]):.0f} % minus {100 * float(gs[0]):.0f} %, decision by decision where the "
                  "two hold different models, by the model's rows (positive: the smaller growth predicts better)", "",
                  "| Rows | Decisions | LOO LPD: mean | median | share better | LOO z sd: mean | Next 30 days' LPD "
                  f"(windows of {F_MIN}+ rows): mean | median | share better |", "|---|---|---|---|---|---|---|---|---|"]
            for lo, hi in ((20, 100), (100, 250), (250, 10 ** 6)):
                dd_ = sorted(d for d in days_differ if d in A and d in B and lo <= A[d]["n"] < hi)
                if not dd_:
                    continue
                dl = np.array([B[d]["lpd"] - A[d]["lpd"] for d in dd_])
                dz = np.array([B[d]["z_sd"] - A[d]["z_sd"] for d in dd_])
                df = np.array([B[d]["f_lpd"] - A[d]["f_lpd"] for d in dd_
                               if A[d].get("f_n", 0) >= F_MIN and B[d].get("f_n", 0) >= F_MIN])
                L.append(f"| {lo}-{hi - 1 if hi < 10 ** 6 else ''} | {len(dd_)} | {dl.mean():+.3f} | {np.median(dl):+.3f} | "
                         f"{np.mean(dl > 0):.2f} | {dz.mean():+.3f} | "
                         + (f"{df.mean():+.3f} | {np.median(df):+.3f} | {np.mean(df > 0):.2f} |" if len(df) else "– | – | – |"))
        L += ["", f"Replay fidelity ({k}): rows equal to the run's own at {r['fidelity']['n_rows_equal_to_run'][k]} of "
              f"{r['fidelity']['decisions']} decisions; the 10 % replay did what the run did (refit, conditioned, "
              f"unchanged) at {R[gs[0]]['agree_with_run']} of {r['fidelity']['decisions']}.", ""]
        fr = {d: F[d].get("loo_refit_per_fold") for d in days if F[d].get("loo_refit_per_fold")}
        if fr:
            L += [f"Round 7's own LOO ({k}; ``points.loo``, hyperparameters refitted in every fold), on the day's rows: "
                  + "; ".join(f"day {F[d]['day']:.1f}, {F[d]['n']} rows: z {_fmt_z(m)}, c68 {m['cover68']:.2f}, c95 "
                              f"{m['cover95']:.2f}, LPD {m['lpd']:.2f}" for d, m in fr.items()) + ".", ""]
    txt = "\n".join(L) + "\n"
    (out / "calib_tables.md").write_text(txt)
    return txt


def main(argv):
    def arg(name, default):
        return argv[argv.index(name) + 1] if name in argv else default
    trace = Path(arg("--trace", str(TRACE)))
    out = Path(arg("--out", str(HERE)))
    growths = [float(x) for x in arg("--growth", "0.10,0.05").split(",")]
    names = arg("--names", "log_por,log_crack").split(",")
    days = [float(x) for x in arg("--days", ",".join(f"{d:g}" for d in DAYS)).split(",")]
    fold_refit_max = int(arg("--fold-refit-max", "0"))
    if "--report" in argv:
        print(report(out))
        return
    if "--check-loo" in argv:                       # the closed forms against brute force (DIR/check_loo.json)
        out.mkdir(parents=True, exist_ok=True)
        (out / "check_loo.json").write_text(json.dumps(check_loo(trace), indent=1))
        return
    out.mkdir(parents=True, exist_ok=True)
    t_start = time.process_time()
    P, t = rows_in_order(trace)
    decisions, dpath = decision_days(trace)
    until = float(arg("--until", "inf"))                  # a shorter replay (a smoke test)
    decisions = [r for r in decisions if r["day"] <= until]
    import frozen
    # the rows at a report day are frozen_point's own rows at that day (a prefix of the full list)
    for day in days:
        Q = frozen.frozen_point(trace, KEY, day, decisions=None)
        n = int(np.searchsorted(t, day, side="right"))
        for k in names:
            assert np.array_equal(Q["q"][k][0], P["q"][k][0][:n]) and np.array_equal(Q["q"][k][1], P["q"][k][1][:n]), (k, day)
    res = dict(trace=str(trace.relative_to(ROOT)) if trace.is_relative_to(ROOT) else str(trace),
               decisions=str(Path(dpath).relative_to(ROOT)) if Path(dpath).is_relative_to(ROOT) else dpath,
               key=KEY, growths=growths, names=names, report_days=days, horizon_d=HORIZON,
               n_rows={k: int(len(P["q"][k][1])) for k in names},
               families_at_end=len(set(families(P["q"]["log_por"][0], 15))))
    res.update(replay(P, t, decisions, names, growths, days, fold_refit_max=fold_refit_max))
    res["cpu_s_total"] = round(time.process_time() - t_start, 1)
    import botorch
    import gpytorch
    import torch
    res["versions"] = dict(botorch=botorch.__version__, gpytorch=gpytorch.__version__, torch=torch.__version__)
    name = f"calib8{arg('--tag', '')}.json"           # --tag _por: calib8_por.json (one process a quantity)
    (out / name).write_text(json.dumps(res, indent=1))
    print("CPU s", res["cpu_s_total"], "->", out / name)


if __name__ == "__main__":
    main(sys.argv[1:])
