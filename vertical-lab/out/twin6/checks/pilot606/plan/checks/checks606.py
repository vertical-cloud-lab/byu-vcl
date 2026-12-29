"""PR 606 plan, section 8's model checks, tried on the pilot's saved data: stage 0's first step, done early.

    cd vertical-lab
    python out/twin6/checks/pilot606/plan/checks/checks606.py run [workers]   # -> rows/<run>.jsonl (resumable)
    python out/twin6/checks/pilot606/plan/checks/checks606.py report          # -> checks606.json, checks606.md, figures

For every finished pilot run at days 120, 240 and 365, the planner's aluminum view on that date is rebuilt from the
trace (``replay606.view_at``: the builds and tests back by then, exactly what the lab had). The recommendation's four
quantity models are fitted as the recorded rule fits them (``bo7.Fit``: BoTorch's ``SingleTaskGP``, one learned noise
level each), and part 2's crack model beside them (V2 + V3: the nine cubes' mean, its known variance and a learned
extra noise, ``replay606.fit_fixed``). Then, at the fitted hyperparameters and in closed form (Rasmussen and Williams
2006, eq. 5.12, and its block form for a group):

* **leave-one-out (LOO)**: each row predicted from all the others;
* **leave-one-alloy-out (LOAO)**: every build of one alloy predicted from the other alloys' rows. This is the case a
  recommendation faces, an alloy at a setting the model has not seen.

Each prediction is of a new reading (the model's noise included), scored against the lab's own reading: the sd of the
z-scores (1 if the stated uncertainty is right), the share inside the 90 % interval (0.90 if right), the RMSE and the
mean log predictive density. For porosity and cracks the latent prediction is also scored against the build's true
value, which separates the model's error at a new alloy from the reading's (the truth is read only here, to score).
And each model's inverse ARD lengthscales, by input, as feature importances.

The hyperparameters are not refitted for each fold. That is what makes it closed-form, and with tens to thousands of
rows the bias is small; stage 0 can check it by refitting a sample of folds. The acquisition search check needs each
planner's own state at a decision and is left to stage 0. Everything is simulated."""
from __future__ import annotations

import json
import lzma
import math
import os
import resource
import sys
import time
import warnings
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PILOT = HERE.parents[1]
RUNS = PILOT / "results" / "runs"
NOISE = PILOT / "results" / "noise"
OUT = HERE / "rows"
VL = HERE.parents[5]
sys.path.insert(0, str(VL))
sys.path.insert(0, str(NOISE))
KEY = "flaime_al"
DAYS = (120, 240, 365)
LABS = ("vertical", "conventional")
LAB_NAME = {"vertical": "automated", "conventional": "conventional"}
MEM_GB = float(os.environ.get("CHECKS_MEM_GB", "3.5"))
Z90 = 1.6448536269514722
QNAME = {"ys": "yield strength (MPa)", "log_el": "log elongation", "log_por": "log porosity",
         "log_crack": "log crack density", "log_crack_V23": "log crack density, part 2's model"}


def _torch():
    import torch
    torch.set_num_threads(1)
    return torch


# ------------------------------------------------------------------------------------------------- closed form
def noise_std(model):
    """Each training row's noise variance in the model's standardized outcome units."""
    torch = _torch()
    lik = model.likelihood
    n = model.train_targets.shape[-1]
    if hasattr(lik, "second_noise_covar"):
        nz = lik.noise.reshape(-1)
        if lik.second_noise_covar is not None:
            nz = nz + lik.second_noise.reshape(-1)
        return nz.expand(n) if nz.numel() == 1 else nz
    return lik.noise.reshape(-1).expand(n).clone() if lik.noise.numel() == 1 else lik.noise.reshape(-1)


def held_out(model, groups):
    """LOO and leave-one-group-out predictions of each training row at the fitted hyperparameters, in the outcome's
    own units: (mean, variance of a new reading, variance of the latent value) for each."""
    torch = _torch()
    with torch.no_grad():
        X = model.train_inputs[0]
        y = model.train_targets.reshape(-1)
        c = model.mean_module(X).reshape(-1)
        K = model.covar_module(X).to_dense()
        nz = noise_std(model)
        K = K + torch.diag(nz)
        L = torch.linalg.cholesky(K)
        Ki = torch.cholesky_inverse(L)
        a = Ki @ (y - c)
        d = torch.diagonal(Ki)
        mu_loo = y - a / d
        v_loo = 1.0 / d
        mu_g = torch.empty_like(y)
        v_g = torch.empty_like(y)
        idx = {}
        for i, g in enumerate(groups):
            idx.setdefault(g, []).append(i)
        for I in idx.values():
            I = torch.as_tensor(I)
            A = Ki[I][:, I]
            Ai = torch.linalg.inv(A)
            mu_g[I] = y[I] - Ai @ a[I]
            v_g[I] = torch.diagonal(Ai)
        tf = model.outcome_transform
        m0 = float(tf.means.reshape(-1)[0])
        s0 = float(tf.stdvs.reshape(-1)[0])
        f = lambda t: t.numpy() * s0 + m0                                       # noqa: E731
        g = lambda t: t.numpy() * s0 ** 2                                       # noqa: E731
        return dict(loo=(f(mu_loo), g(v_loo), g(torch.clamp(v_loo - nz, min=1e-12))),
                    loao=(f(mu_g), g(v_g), g(torch.clamp(v_g - nz, min=1e-12))),
                    y=f(y), noise=g(nz))


def score(y, mu, var):
    """z-score sd, 90 % coverage, RMSE and mean log predictive density of predictions (mu, var) of y."""
    y, mu, var = np.asarray(y, float), np.asarray(mu, float), np.maximum(np.asarray(var, float), 1e-12)
    z = (y - mu) / np.sqrt(var)
    return dict(n=int(len(y)), z_sd=float(np.std(z)), z_mean=float(np.mean(z)),
                cover90=float(np.mean(np.abs(z) <= Z90)), rmse=float(np.sqrt(np.mean((y - mu) ** 2))),
                mlpd=float(np.mean(-0.5 * np.log(2 * math.pi * var) - 0.5 * z ** 2)))


def importances(model, names):
    k = model.covar_module
    k = getattr(k, "base_kernel", k)
    ls = k.lengthscale.detach().reshape(-1).numpy()
    return {n: float(1.0 / l) for n, l in zip(names, ls)}


# ------------------------------------------------------------------------------------------------- one date
def one_date(camp, g, seed, space, dom, truth):
    import replay606 as RP
    from twin.opt import bo7
    v, _, nine = RP.view_at(camp, g, space)
    D = bo7.data_al(None, v, dom)
    bids_all = list(v["builds"].keys())
    tested = {t["build"] for t in v["tests"]}
    bids_t = [b for b in bids_all if b in tested]
    rows = {"ys": bids_t, "log_el": bids_t, "log_por": bids_all, "log_crack": bids_all}
    out = dict(day=round(g / 24.0, 3), n_rows={q: len(D.q[q][1]) for q in D.q})
    if any(len(set(v["builds"][b]["design"] for b in rows[q])) < 3 for q in bo7.AL_OUT):
        out["none"] = "fewer than 3 alloys in a quantity's rows"
        return out
    t0 = time.process_time()
    res, imp = {}, {}
    fits = {}
    for i, q in enumerate(bo7.AL_OUT):
        fits[q] = (RP.fit_gp(q, D.q[q][0], D.q[q][1], int(seed) * 31 + i), D.q[q][0])
    # part 2's crack model: the nine cubes' mean and its known variance (replay606.one_date's V23)
    crack9, var9 = [], []
    for b in bids_all:
        cr = np.array([m[1] for m in nine.get(b, [])] or [v["builds"][b]["measured"][0]["crack_density"]])
        mu = float(cr.mean())
        crack9.append(mu)
        dv = float(cr.var(ddof=1)) / len(cr) / (mu + RP.CRACK_OFF) ** 2 if len(cr) > 1 else RP.YVAR_FLOOR
        var9.append(max(dv, RP.YVAR_FLOOR / 9.0))
    Xc = D.q["log_crack"][0]
    y9 = np.log(np.array(crack9) + RP.CRACK_OFF)
    i_cr = bo7.AL_OUT.index("log_crack")
    fits["log_crack_V23"] = (RP.fit_fixed(Xc, y9, var9, int(seed) * 31 + i_cr), Xc)
    rows["log_crack_V23"] = bids_all
    t_fit = time.process_time() - t0
    for q, (m, _) in fits.items():
        groups = [v["builds"][b]["design"] for b in rows[q]]
        H = held_out(m, groups)
        r = dict(n=len(groups), n_alloys=len(set(groups)), noise_sd=float(np.sqrt(np.mean(H["noise"]))))
        for how in ("loo", "loao"):
            mu, vy, vf = H[how]
            r[how] = score(H["y"], mu, vy)
            if q in ("log_por", "log_crack", "log_crack_V23"):
                tq = "por" if q == "log_por" else "crack"
                yt = np.array([truth[b][tq] for b in rows[q]])
                r[how + "_true"] = score(yt, mu, vf)
        if q in ("ys", "log_por", "log_crack", "log_crack_V23") and g / 24.0 >= 364:
            # the parity figure's points at day 365: (alloy, measured, LOAO mean, LOAO sd, true)
            mu, vy, vf = H["loao"]
            r["points"] = [[int(gr), round(float(a), 4), round(float(b), 4), round(float(np.sqrt(c)), 4),
                            (round(float(truth[bb]["por" if q == "log_por" else "crack"]), 4)
                             if q != "ys" else None)]
                           for gr, a, b, c, bb in zip(groups, H["y"], mu, vy, rows[q])]
        res[q] = r
        imp[q] = importances(m, dom.names)
    out.update(models=res, importances=imp, cpu_fit=round(t_fit, 2),
               cpu_check=round(time.process_time() - t0 - t_fit, 2))
    return out


def one_run(name):
    resource.setrlimit(resource.RLIMIT_AS, (int(MEM_GB * 2 ** 30), int(MEM_GB * 2 ** 30)))
    _torch()
    from twin import spaces as SP
    from twin.opt import acqopt as AO
    from twin.opt import bo7
    space = SP.SPACES[KEY]
    dom = AO.Domain(space)
    t = json.load(lzma.open(RUNS / name / f"{name}.trace_tested.json.xz", "rt"))
    camp = t["campaigns"][KEY]
    R = json.loads((RUNS / name / f"{name}.rec.json").read_text())
    seed = int(R["cfg"]["seed"])
    # each build's true porosity and crack density (bars cube), in the models' units, for scoring only
    truth = {}
    for Dd in camp["designs"]:
        for B in Dd.get("builds", []):
            if B.get("true_porosity") is not None and B.get("true_crack") is not None:
                truth[int(B["id"])] = dict(por=math.log(max(float(B["true_porosity"]), bo7.LOG_POR_FLOOR)),
                                           crack=math.log(max(float(B["true_crack"]), 0.0) + bo7.CRACK_OFF))
    OUT.mkdir(exist_ok=True)
    f = OUT / f"{name}.jsonl"
    done = set()
    if f.exists():
        done = {int(round(json.loads(x)["day"])) for x in f.read_text().splitlines() if x.strip()}
    for day in DAYS:
        if day in done:
            continue
        t0 = time.time()
        o = one_date(camp, day * 24.0, seed, space, dom, truth)
        o.update(run=name, wall_s=round(time.time() - t0, 1))
        with f.open("a") as fh:
            fh.write(json.dumps(o) + "\n")
        print(name, day, o.get("none") or f"rows {o['n_rows']}", f"{o['wall_s']}s", flush=True)
    return name


def run(argv):
    from concurrent.futures import ProcessPoolExecutor
    workers = int(argv[0]) if argv else 1
    names = [p.name for p in sorted(RUNS.iterdir()) if p.is_dir()]
    names = sorted(names, key=lambda n: -(RUNS / n / f"{n}.trace_tested.json.xz").stat().st_size)
    if workers <= 1:
        for n in names:
            one_run(n)
        return
    with ProcessPoolExecutor(workers) as ex:
        for n in ex.map(one_run, names):
            pass


# ------------------------------------------------------------------------------------------------- the report
def load():
    out = {}
    for f in sorted(OUT.glob("*.jsonl")):
        name = f.stem
        lab, rest = name.split("_", 1)
        pol, s = rest.rsplit("_s", 1)
        recs = [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
        out[name] = dict(lab=lab, pol=pol, seed=int(s), dates={int(round(o["day"])): o for o in recs})
    return out


def summarize(runs):
    """Mean over runs of each score, by lab, day, model and how (LOO, LOAO, LOAO against the truth)."""
    S = {}
    for r in runs.values():
        for day, o in r["dates"].items():
            for q, m in (o.get("models") or {}).items():
                for how in ("loo", "loao", "loo_true", "loao_true"):
                    if how in m:
                        S.setdefault((r["lab"], day, q, how), []).append(m[how])
    out = []
    for (lab, day, q, how), xs in sorted(S.items()):
        out.append(dict(lab=lab, day=day, model=q, how=how, runs=len(xs),
                        **{k: float(np.mean([x[k] for x in xs])) for k in ("z_sd", "z_mean", "cover90", "rmse",
                                                                             "mlpd")},
                        n=float(np.mean([x["n"] for x in xs]))))
    return out


def imp_table(runs, day=365):
    I = {}
    for r in runs.values():
        o = r["dates"].get(day)
        if not o or "importances" not in o:
            continue
        for q, d in o["importances"].items():
            I.setdefault((r["lab"], q), []).append(d)
    out = {}
    for (lab, q), ds in I.items():
        names = list(ds[0].keys())
        M = np.array([[d[n] for n in names] for d in ds])
        out[f"{lab}|{q}"] = dict(zip(names, M.mean(0).tolist()))
    return out


def fig_parity(runs, path, name_by_lab):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    qs = ("ys", "log_por", "log_crack", "log_crack_V23")
    fig, axes = plt.subplots(2, 4, figsize=(15, 7.6))
    INK, INK2 = "#1f1f1f", "#5f5f5f"
    for i, lab in enumerate(LABS):
        name = name_by_lab[lab]
        o = runs[name]["dates"].get(365) or {}
        for j, q in enumerate(qs):
            ax = axes[i, j]
            m = (o.get("models") or {}).get(q) or {}
            P = m.get("points") or []
            if not P:
                ax.set_axis_off()
                continue
            y = np.array([p[1] for p in P])
            mu = np.array([p[2] for p in P])
            sd = np.array([p[3] for p in P])
            inside = np.abs(y - mu) <= Z90 * sd
            lo, hi = float(min(y.min(), mu.min())), float(max(y.max(), mu.max()))
            pad = 0.04 * (hi - lo)
            ax.plot([lo - pad, hi + pad], [lo - pad, hi + pad], color=INK2, lw=1, ls="--", zorder=1)
            ax.errorbar(mu[~inside], y[~inside], xerr=Z90 * sd[~inside], fmt="none", ecolor="#ec4647", alpha=0.25,
                        lw=0.6, zorder=2)
            ax.errorbar(mu[inside], y[inside], xerr=Z90 * sd[inside], fmt="none", ecolor="#257de0", alpha=0.18,
                        lw=0.6, zorder=2)
            ax.scatter(mu[inside], y[inside], s=9, color="#257de0", lw=0, alpha=0.75, zorder=3,
                       label=f"inside the 90 % interval ({inside.mean():.0%})")
            ax.scatter(mu[~inside], y[~inside], s=9, color="#ec4647", lw=0, alpha=0.85, zorder=3,
                       label="outside")
            ax.set_xlim(lo - pad, hi + pad)
            ax.set_ylim(lo - pad, hi + pad)
            ax.set_title(f"{LAB_NAME[lab]} lab, {QNAME[q]}\n{name}, day 365: {len(y)} rows, "
                         f"{m.get('n_alloys')} alloys", fontsize=8.5, color=INK, loc="left")
            ax.set_xlabel("predicted with its alloy left out (90 % interval)", fontsize=8, color=INK2)
            ax.set_ylabel("the lab's reading", fontsize=8, color=INK2)
            ax.legend(fontsize=7, frameon=False, loc="lower right")
            for s in ("top", "right"):
                ax.spines[s].set_visible(False)
            ax.tick_params(labelsize=7.5, colors=INK2)
            ax.grid(color="#e8e8e8", lw=0.6)
            ax.set_axisbelow(True)
    fig.suptitle("PR 606 pilot (simulated): leave-one-alloy-out parity of the recommendation's models at day 365. "
                 "Each point is a build, predicted from the other alloys' builds at the fitted hyperparameters. "
                 "Crack readings of 0 sit at log 0.01 = -4.6.", fontsize=9, color=INK2, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(path, dpi=110)
    plt.close(fig)


def fig_calibration(summary, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    INK, INK2 = "#1f1f1f", "#5f5f5f"
    qs = ("ys", "log_el", "log_por", "log_crack", "log_crack_V23")
    col = {"loo": "#257de0", "loao": "#f47230", "loao_true": "#6a4ce2"}
    lab_how = {"loo": "LOO, against the reading", "loao": "leave one alloy out, against the reading",
               "loao_true": "leave one alloy out, latent, against the truth"}
    fig, axes = plt.subplots(1, 2, figsize=(13, 5.6), sharey=True)
    for k, lab in enumerate(LABS):
        ax = axes[k]
        shown = set()
        for jq, q in enumerate(qs):
            j = len(qs) - 1 - jq                                   # the first quantity at the top
            for dk, day in enumerate(DAYS):
                for hk, how in enumerate(("loo", "loao", "loao_true")):
                    x = [s for s in summary if s["lab"] == lab and s["day"] == day and s["model"] == q
                         and s["how"] == how]
                    if not x:
                        continue
                    yy = j + (dk - 1) * 0.26 + (hk - 1) * 0.07     # day 365 highest in each row
                    ax.scatter([x[0]["cover90"]], [yy], s=24 if day == 365 else 12, color=col[how],
                               alpha=1.0 if day == 365 else 0.45, lw=0, zorder=3,
                               label=(lab_how[how] if (how not in shown and day == 365) else None))
                    if day == 365:
                        shown.add(how)
        ax.axvline(0.9, color=INK2, lw=1, ls="--")
        ax.set_yticks(range(len(qs)))
        ax.set_yticklabels([QNAME[q] for q in qs][::-1], fontsize=8)
        ax.set_xlim(0.3, 1.0)
        ax.set_xlabel("share of held-out readings inside the stated 90 % interval (0.90 if calibrated)", fontsize=8,
                      color=INK2)
        ax.set_title(f"{LAB_NAME[lab]} lab: days 120, 240 and 365 (bottom to top in each row; larger dot: 365)",
                     fontsize=8.5, color=INK, loc="left")
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.tick_params(labelsize=7.5, colors=INK2)
        ax.grid(axis="x", color="#e8e8e8", lw=0.6)
    axes[0].legend(fontsize=7.5, frameon=False, loc="lower left")
    fig.suptitle("PR 606 pilot (simulated): are the models' 90 % intervals right? Mean over every finished run, "
                 "every arm. Dashed: 0.90.", fontsize=9, color=INK2, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(path, dpi=110)
    plt.close(fig)


def report():
    runs = load()
    S = summarize(runs)
    I = imp_table(runs)
    out = dict(n_runs=len(runs), summary=S, importances_365=I,
               cpu=dict(fit_h=sum(o.get("cpu_fit", 0) for r in runs.values() for o in r["dates"].values()) / 3600,
                        check_h=sum(o.get("cpu_check", 0) for r in runs.values() for o in r["dates"].values()) / 3600))
    (HERE / "checks606.json").write_text(json.dumps(out, indent=1))
    L = [f"Runs: {len(runs)}. Mean over runs of each score (z sd: 1 if the stated uncertainty is right; cover90: 0.90 "
         "if right).", "",
         "| Lab | Day | Model | Held out | Runs | Rows | z sd | z mean | cover90 | RMSE | MLPD |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    HOW = {"loo": "one row, against the reading", "loao": "one alloy, against the reading",
           "loo_true": "one row, latent, against the truth", "loao_true": "one alloy, latent, against the truth"}
    for s in S:
        L.append(f"| {LAB_NAME[s['lab']]} | {s['day']} | {QNAME[s['model']]} | {HOW[s['how']]} | {s['runs']} | "
                 f"{s['n']:.0f} | {s['z_sd']:.2f} | {s['z_mean']:+.2f} | {s['cover90']:.2f} | {s['rmse']:.3f} | "
                 f"{s['mlpd']:.2f} |")
    L += ["", "**Feature importances at day 365: mean inverse ARD lengthscale (unit coordinates) over runs, the top "
          "five inputs of each model**", "", "| Lab | Model | Top five inputs (inverse lengthscale) |", "|---|---|---|"]
    for k, d in sorted(I.items()):
        lab, q = k.split("|")
        top = sorted(d.items(), key=lambda kv: -kv[1])[:5]
        L.append(f"| {LAB_NAME[lab]} | {QNAME[q]} | " + ", ".join(f"{n} {x:.2f}" for n, x in top) + " |")
    (HERE / "checks606_tables.md").write_text("\n".join(L) + "\n")
    print("\n".join(L[:80]))
    fig_calibration(S, HERE / "fig_checks_calibration606.png")
    pick = {lab: max((n for n, r in runs.items() if r["lab"] == lab and r["pol"] == "gpbo7" and 365 in r["dates"]
                      and "models" in r["dates"][365]), key=lambda n: runs[n]["seed"] == 0) for lab in LABS}
    fig_parity(runs, HERE / "fig_checks_parity606.png", pick)


if __name__ == "__main__":
    if sys.argv[1:2] == ["run"]:
        run(sys.argv[2:])
    elif sys.argv[1:2] == ["report"]:
        report()
    else:
        print(__doc__)
