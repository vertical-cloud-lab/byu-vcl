"""Step 5 of round 7 (issue 591): what refitting at growing intervals saves, and what it changes.

    cd vertical-lab
    python out/twin6/checks/acqopt591/round7/fitcost.py TRACE.trace.json.xz --out DIR [--growth 0.1] [--every 7]

From a traced run (``trace_row.py``) it rebuilds, in the order the lab measured them, the rows ``gpbo7``'s models
would hold (``bo7.data_al``'s definitions: each build's bars part at the composition, the lot's atomizer settings and
the part's print settings; each test's yield strength and elongation; each lot's powder made or not), and replays
them every ``--every`` days two ways:

* **refit every time**: ``SingleTaskGP`` + ``fit_gpytorch_mll`` on all rows at every decision point (the old
  planners refitted every 4 rows);
* **growing interval** (``bo7.Fit``): a refit when the rows have grown by ``--growth`` since the last, else
  ``condition_on_observations``.

At each point both models predict the rows the next 30 days bring: the mean log predictive density and RMSE of each
quantity, and the change in posterior mean and sd at those rows (``what changes``). Fit seconds are timed against rows
(``fit_vs_rows``), for ``SingleTaskGP`` (MAP) and, at small sizes, ``SaasFullyBayesianSingleTaskGP`` (NUTS at
BoTorch's defaults). Writes ``DIR/fitcost.json`` and ``DIR/fitcost.md``. Everything is simulated.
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

sys.path.insert(0, ".")
warnings.simplefilter("ignore")


def rows_from_trace(path, key="flaime_al"):
    """Time-stamped rows of each model: name -> list of (t_d, x, y)."""
    from twin import spaces as SP
    from twin.opt import acqopt as AO
    from twin.opt import bo7
    tr = json.load(lzma.open(path, "rt"))
    c = tr["campaigns"][key]
    dom = AO.Domain(SP.SPACES[key])
    out = {k: [] for k in bo7.AL_OUT}
    out["made"] = []
    for rec in c["designs"]:
        des = rec["design"]
        for L in rec["lots"]:
            z = bo7._z(dom, des, L.get("proc"))
            out["made"].append((L["t_d"], dom.to_unit(z)[0], 1.0 if (L.get("cut_g") or 0) >= bo7.PRINT_G else 0.0))
        lot_proc = {L["id"]: L.get("proc") for L in rec["lots"]}
        tests = sorted(rec.get("tests") or [], key=lambda t: t["t_d"])
        for B in rec["builds"]:
            proc = dict(lot_proc.get(B["lot"]) or {})
            proc.update({k: v for k, v in (B.get("params") or {}).items() if k not in proc})
            x = dom.to_unit(bo7._z(dom, des, proc))[0]
            md, mc = B.get("meas_density"), B.get("meas_crack")
            if md is None:
                continue
            out["log_por"].append((B["t_d"], x, math.log(max(1 - md, bo7.LOG_POR_FLOOR))))
            out["log_crack"].append((B["t_d"], x, math.log(max(mc or 0.0, 0.0) + bo7.CRACK_OFF)))
            if B.get("tested") and tests:
                t = tests.pop(0)
                out["ys"].append((t["t_d"], x, float(t["ys"])))
                out["log_el"].append((t["t_d"], x, math.log(max(float(t["el"]), bo7.EL_FLOOR))))
    for k in out:
        out[k].sort(key=lambda r: r[0])
    return out, dom, tr


def _fit_gp(X, Y):
    import torch
    from botorch.fit import fit_gpytorch_mll
    from botorch.models import SingleTaskGP
    from botorch.models.transforms import Normalize, Standardize
    from gpytorch.mlls import ExactMarginalLogLikelihood
    d = X.shape[1]
    b = torch.stack([torch.zeros(d, dtype=torch.double), torch.ones(d, dtype=torch.double)])
    m = SingleTaskGP(X, Y, input_transform=Normalize(d, bounds=b), outcome_transform=Standardize(1))
    fit_gpytorch_mll(ExactMarginalLogLikelihood(m.likelihood, m))
    m.eval()
    return m


def _pred(m, X, Y):
    import torch
    with torch.no_grad():
        p = m.posterior(X, observation_noise=True)
        mu, var = p.mean.reshape(-1), p.variance.reshape(-1).clamp_min(1e-12)
    y = Y.reshape(-1)
    lpd = (-0.5 * (math.log(2 * math.pi) + torch.log(var) + (y - mu) ** 2 / var)).mean().item()
    rmse = float(torch.sqrt(((y - mu) ** 2).mean()))
    return mu, var.sqrt(), lpd, rmse


def replay(rows, growth=0.10, every=7.0, horizon=30.0, t0=None, names=None):
    import torch
    from twin.opt import bo7
    torch.set_num_threads(1)
    names = names or ["ys", "log_el", "log_por", "log_crack"]
    tmax = max(r[0] for k in names for r in rows[k])
    tmin = t0 if t0 is not None else min(rows[k][0][0] for k in names if rows[k])
    out = []
    fits = {k: bo7.Fit(k, "gp", growth, 8) for k in names}
    t = tmin
    while t <= tmax:
        rec = dict(day=round(t, 1))
        for k in names:
            R = [r for r in rows[k] if r[0] <= t]
            H = [r for r in rows[k] if t < r[0] <= t + horizon]
            if len(R) < 4:
                continue
            X = torch.as_tensor(np.array([r[1] for r in R]), dtype=torch.double)
            Y = torch.as_tensor(np.array([r[2] for r in R]), dtype=torch.double).reshape(-1, 1)
            s0 = time.process_time()
            what = fits[k].update(X.numpy(), Y.numpy())
            s_g = time.process_time() - s0
            s0 = time.process_time()
            m_all = _fit_gp(X, Y)
            s_a = time.process_time() - s0
            r = dict(n=len(R), what=what, cpu_growth=round(s_g, 3), cpu_refit=round(s_a, 3))
            if H:
                Xh = torch.as_tensor(np.array([h[1] for h in H]), dtype=torch.double)
                Yh = torch.as_tensor(np.array([h[2] for h in H]), dtype=torch.double)
                mu_g, sd_g, lpd_g, rm_g = _pred(fits[k].model, Xh, Yh)
                mu_a, sd_a, lpd_a, rm_a = _pred(m_all, Xh, Yh)
                ysd = float(Y.std()) or 1.0
                r.update(n_next=len(H), lpd_growth=round(lpd_g, 4), lpd_refit=round(lpd_a, 4),
                         rmse_growth=round(rm_g, 4), rmse_refit=round(rm_a, 4),
                         dmu_over_ysd=round(float((mu_g - mu_a).abs().mean()) / ysd, 4),
                         sd_ratio=round(float((sd_g / sd_a).median()), 4))
            rec[k] = r
        out.append(rec)
        t += every
    return out


def fit_vs_rows(rows, sizes=(25, 50, 100, 200, 400, 800), saas_sizes=(25, 50, 100), name="log_por", reps=1):
    """Seconds (CPU) for a MAP fit, a condition_on_observations of one row, and (small sizes) a NUTS fit, against
    rows; rows beyond the trace's are drawn with replacement from it, with a small jitter in x."""
    import torch
    torch.set_num_threads(1)
    R = rows[name]
    rng = np.random.default_rng(0)
    Xa = np.array([r[1] for r in R])
    Ya = np.array([r[2] for r in R])
    out = []
    for n in sizes:
        idx = rng.integers(0, len(R), n) if n > len(R) else np.arange(n)
        X = Xa[idx] + (rng.normal(0, 0.01, (n, Xa.shape[1])) if n > len(R) else 0)
        X = np.clip(X, 0, 1)
        Y = Ya[idx]
        Xt = torch.as_tensor(X, dtype=torch.double)
        Yt = torch.as_tensor(Y, dtype=torch.double).reshape(-1, 1)
        s0 = time.process_time()
        m = _fit_gp(Xt, Yt)
        s_fit = time.process_time() - s0
        with torch.no_grad():
            m.posterior(Xt[:1])
            s0 = time.process_time()
            m.condition_on_observations(Xt[:1] + 0.001, Yt[:1])
            s_cond = time.process_time() - s0
        rec = dict(n=n, map_fit_cpu=round(s_fit, 3), cond_cpu=round(s_cond, 4))
        if n in saas_sizes:
            from botorch.fit import fit_fully_bayesian_model_nuts
            from botorch.models.fully_bayesian import SaasFullyBayesianSingleTaskGP
            from botorch.models.transforms import Normalize, Standardize
            d = X.shape[1]
            b = torch.stack([torch.zeros(d, dtype=torch.double), torch.ones(d, dtype=torch.double)])
            ms = SaasFullyBayesianSingleTaskGP(Xt, Yt, input_transform=Normalize(d, bounds=b),
                                               outcome_transform=Standardize(1))
            s0 = time.process_time()
            fit_fully_bayesian_model_nuts(ms, disable_progbar=True)
            rec["nuts_fit_cpu"] = round(time.process_time() - s0, 2)
        out.append(rec)
        print(rec, flush=True)
    return out


def main(argv):
    path = argv[0]
    outdir = Path(argv[argv.index("--out") + 1]) if "--out" in argv else Path(".")
    growth = float(argv[argv.index("--growth") + 1]) if "--growth" in argv else 0.10
    every = float(argv[argv.index("--every") + 1]) if "--every" in argv else 7.0
    outdir.mkdir(parents=True, exist_ok=True)
    rows, dom, tr = rows_from_trace(path)
    res = dict(trace=str(path), run_id=tr["run_id"], growth=growth, every=every,
               n_rows={k: len(v) for k, v in rows.items()})
    if "--no-sizes" not in argv:
        res["fit_vs_rows"] = fit_vs_rows(rows, saas_sizes=() if "--no-saas" in argv else (25, 50, 100))
    res["replay"] = replay(rows, growth, every)
    (outdir / "fitcost.json").write_text(json.dumps(res, indent=1))
    (outdir / "fitcost.md").write_text(report(res))
    print(report(res))


def report(res):
    L = [f"Trace `{res['run_id']}`, decision points every {res['every']:g} days, refit when the rows grow by "
         f"{100 * res['growth']:.0f} %. Rows: " + ", ".join(f"{k} {v}" for k, v in res["n_rows"].items()) + ".", ""]
    if res.get("fit_vs_rows"):
        L += ["| Rows | MAP fit (CPU s) | Condition on one row (CPU s) | NUTS fit, BoTorch defaults (CPU s) |",
              "|---|---|---|---|"]
        for r in res["fit_vs_rows"]:
            L.append(f"| {r['n']} | {r['map_fit_cpu']:.2f} | {r['cond_cpu']:.4f} | "
                     f"{r['nuts_fit_cpu']:.0f} |" if "nuts_fit_cpu" in r else
                     f"| {r['n']} | {r['map_fit_cpu']:.2f} | {r['cond_cpu']:.4f} | – |")
        L.append("")
    L += ["Over every point, then (the last four columns) over the points where the growing interval kept its "
          "hyperparameters (conditioned or unchanged), where the two can differ: at a refit they are the same model.", "",
          "| Model | Points | Refits / conditioned / unchanged | CPU s, growing interval / refit every time | "
          "Next 30 days' LPD, growing / every time | RMSE, growing / every time | Kept points: LPD, growing / every time "
          "| Kept: RMSE | Kept: mean shift / sd of y (median, max) | Kept: sd ratio (median) |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for k in ("ys", "log_el", "log_por", "log_crack"):
        R = [rec[k] for rec in res["replay"] if k in rec]
        if not R:
            continue
        H = [r for r in R if "lpd_growth" in r]
        w = {x: sum(1 for r in R if r["what"] == x) for x in ("fit", "cond", "same", "rebuild")}
        K = [r for r in H if r["what"] in ("cond", "same", "rebuild")]
        mk = lambda key: float(np.mean([r[key] for r in K])) if K else float("nan")           # noqa: E731
        L.append(f"| {k} | {len(R)} (rows {R[0]['n']}-{R[-1]['n']}) | {w['fit']} / {w['cond'] + w['rebuild']} / "
                 f"{w['same']} | {sum(r['cpu_growth'] for r in R):.1f} / {sum(r['cpu_refit'] for r in R):.1f} | "
                 f"{np.mean([r['lpd_growth'] for r in H]):.3f} / {np.mean([r['lpd_refit'] for r in H]):.3f} | "
                 f"{np.mean([r['rmse_growth'] for r in H]):.3f} / {np.mean([r['rmse_refit'] for r in H]):.3f} | "
                 f"{mk('lpd_growth'):.3f} / {mk('lpd_refit'):.3f} | {mk('rmse_growth'):.3f} / {mk('rmse_refit'):.3f} | "
                 + (f"{float(np.median([r['dmu_over_ysd'] for r in K])):.3f}, {max(r['dmu_over_ysd'] for r in K):.3f} | "
                    f"{float(np.median([r['sd_ratio'] for r in K])):.3f} |" if K else "– | – |"))
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    main(sys.argv[1:])
