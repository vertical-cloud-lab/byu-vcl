"""PR 606, step 3: does any of BoTorch's own model options fix gpbo7's overconfidence on new designs?

    cd vertical-lab
    OMP_NUM_THREADS=1 python out/twin6/checks/pilot606/calib/calib606.py run --options base,matern_dim,matern_gamma,warp \
        --names log_por,log_crack --step 10 --tag exact
    OMP_NUM_THREADS=1 python out/twin6/checks/pilot606/calib/calib606.py run --options fb,saas,fb_warp --names log_por \
        --step 20 --tag fb
    python out/twin6/checks/pilot606/calib/calib606.py report        # calib606.json and calib606.md

**What is judged: the next 30 days' rows, not leave-one-out.** Round 8 (``acqopt591/round8/calib/calib.md``) found
gpbo7's porosity model calibrated on leave-one-out (z sd 0.99-1.04) and leave-one-family-out, but overconfident on the
rows the next 30 days bring, which are the planner's own new picks: z sd 1.44-1.46 and 82-83 % inside the 95 %
interval, at either refit growth and for a refit on the day. So each option here is fitted on the rows a run had at a
day and scored on the rows that came back in the 30 days after it.

**The rows** are round 8's own replay (``calib8.rows_in_order``: ``round8/search/frozen.py``'s ``frozen_point``, one row
a build as ``bo7.data_al`` makes them, in the order they came back), for several traced gpbo7 runs (``RUNS``): round 7's
paired run (automated lab, seed 0; the run round 8's calibration study replayed) and round 8's paired gpbo7 runs
(automated lab seeds 0, 2 and 3; conventional lab seeds 0 and 1). Days: every ``--step`` days from day 160 to day 330
(``--step 20`` gives a subset of ``--step 10``'s days, so the slow fully Bayesian options are paired with the others at
the same windows); a window needs at least 8 training rows and 3 rows to come.

**The options** (``twin/opt/calib606.py``, BoTorch built-ins only; ``base`` is ``bo7.Fit`` as gpbo7 uses it): each a
fresh fit on the day's rows (round 8: a refit on the day is as overconfident as the held model), seeded as gpbo7 seeds
its models (``seed * 31 + i``).

**The scores**, per window: the log predictive density of each row with the observation noise (a fully Bayesian model's
predictive is its mixture over MCMC draws: log of the mean of the draws' densities), the probability integral transform
F(y) (the mixture's CDF; Phi(z) for one Gaussian), the share of rows inside the central 68 % and 95 % intervals
(0.1587 < F < 0.8413, 0.025 < F < 0.975), the z-scores Phi^-1(F) (equal to (y - mu) / sd for one Gaussian) with their
mean and sd, and the RMSE of the predictive mean. Leave-one-out of the exact GPs (``calib8.loo_fixed``, the closed form
under the model's own hyperparameters) comes for free and is reported for reference. Summaries: the mean over windows
with at least 10 rows to come (round 8's ``F_MIN``), the pooled rows, and per-window differences from ``base``.

Writes ``calib606_<tag>.jsonl`` (one line a run, day, option and quantity) and, with ``report``, ``calib606.json`` and the
tables of ``calib606.md`` (hand-written notes below its marker are kept). Everything is simulated.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import json                 # noqa: E402
import math                 # noqa: E402
import sys                  # noqa: E402
import time                 # noqa: E402
import warnings             # noqa: E402
from pathlib import Path    # noqa: E402

import numpy as np          # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]                                      # vertical-lab
R8 = ROOT / "out/twin6/checks/acqopt591/round8"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(R8 / "calib"))
sys.path.insert(0, str(R8 / "search"))
sys.path.insert(0, str(ROOT / "out/twin6/checks/acqopt591/round7"))
warnings.simplefilter("ignore")

RUNS = {
    "r7_vertical_s0": "out/twin6/checks/acqopt591/round7/paired/runs/vertical_gpbo7_s0.trace.json.xz",
    "r8_vertical_s0": "out/twin6/checks/acqopt591/round8/paired/runs/vertical_gpbo7_s0.trace.json.xz",
    "r8_vertical_s2": "out/twin6/checks/acqopt591/round8/paired/runs/vertical_gpbo7_s2.trace.json.xz",
    "r8_vertical_s3": "out/twin6/checks/acqopt591/round8/paired/runs/vertical_gpbo7_s3.trace.json.xz",
    "r8_conventional_s0": "out/twin6/checks/acqopt591/round8/paired/runs/conventional_gpbo7_s0.trace.json.xz",
    "r8_conventional_s1": "out/twin6/checks/acqopt591/round8/paired/runs/conventional_gpbo7_s1.trace.json.xz",
}
SEED_OF = {"r7_vertical_s0": 0, "r8_vertical_s0": 0, "r8_vertical_s2": 2, "r8_vertical_s3": 3,
           "r8_conventional_s0": 0, "r8_conventional_s1": 1}
HORIZON = 30.0
D0, D1 = 160.0, 330.0
N_TRAIN_MIN, N_TEST_MIN, F_MIN = 8, 3, 10
QI = {"ys": 0, "log_el": 1, "log_por": 2, "log_crack": 3}         # bo7.AL_OUT's order: the planner's model seeds
LO68, HI68 = 0.15865525393145707, 0.8413447460685429


def _torch():
    import torch
    torch.set_num_threads(1)
    return torch


def predictive(m, X):
    """Per MCMC draw (one for an exact GP): means and sds of a new reading at X, shape (S, n)."""
    torch = _torch()
    with torch.no_grad():
        p = m.posterior(torch.as_tensor(np.asarray(X, float), dtype=torch.double), observation_noise=True)
        mu = p.mean.detach().numpy().astype(float)
        var = p.variance.detach().clamp_min(1e-12).numpy().astype(float)
    mu, var = mu.reshape(-1, len(X)), var.reshape(-1, len(X))
    return mu, np.sqrt(var)


def scores(y, mu, sd):
    """The window's scores from per-draw predictives (S, n): LPD of the mixture, the PIT, the coverages, z = Phi^-1(F)."""
    from scipy.special import logsumexp, ndtr, ndtri
    y = np.asarray(y, float)
    z_s = (y[None, :] - mu) / sd
    logp = -0.5 * (math.log(2 * math.pi) + 2 * np.log(sd) + z_s ** 2)
    lpd = logsumexp(logp, axis=0) - math.log(mu.shape[0])
    F = ndtr(z_s).mean(0)
    z = ndtri(np.clip(F, 1e-12, 1 - 1e-12))
    m = mu.mean(0)
    return dict(n=int(len(y)), lpd=float(lpd.mean()), z_mean=float(z.mean()), z_sd=float(z.std()),
                cover68=float(((F > LO68) & (F < HI68)).mean()), cover95=float(((F > 0.025) & (F < 0.975)).mean()),
                rmse=float(np.sqrt(((y - m) ** 2).mean())), pred_sd=float(np.median(np.sqrt((sd ** 2).mean(0) +
                                                                                            mu.var(0)))),
                _y=y.tolist(), _F=F.tolist(), _lpd=lpd.tolist(), _z=z.tolist())


def loo(m, X, Y):
    import calib8
    try:
        mu, sd = calib8.loo_fixed(m, X, Y)
    except Exception as e:                                    # noqa: BLE001
        return dict(error=repr(e)[:200])
    s = scores(Y, mu[None, :], sd[None, :])
    return {k: v for k, v in s.items() if not k.startswith("_")}


def hyper(m) -> dict:
    out = {}
    try:
        ck = m.covar_module
        base = getattr(ck, "base_kernel", None) or ck
        ls = base.lengthscale.detach().reshape(-1, base.lengthscale.shape[-1])
        out["ls_median"] = float(ls.median())
        out["noise"] = float(m.likelihood.noise.detach().reshape(-1).median())
        if hasattr(ck, "outputscale") and getattr(ck, "base_kernel", None) is not None:
            out["outputscale"] = float(ck.outputscale.detach().reshape(-1).median())
        it = getattr(m, "input_transform", None)
        if it is not None and hasattr(it, "keys") and "warp" in it.keys():
            out["warp_c1_median"] = float(it["warp"].concentration1.detach().median())
            out["warp_c0_median"] = float(it["warp"].concentration0.detach().median())
    except Exception as e:                                    # noqa: BLE001
        out["error"] = repr(e)[:120]
    return out


def windows(t, step, days=None):
    days = np.arange(D0, D1 + 1e-9, step) if days is None else np.asarray(days, float)
    out = []
    for d in days:
        n = int(np.searchsorted(t, d, side="right"))
        H = (t > d) & (t <= d + HORIZON)
        if n >= N_TRAIN_MIN and H.sum() >= N_TEST_MIN:
            out.append((float(d), n, H))
    return out


def run(options, names, step, tag, runs, days=None):
    torch = _torch()
    import calib8
    from twin.opt import calib606 as C
    out = HERE / f"calib606_{tag}.jsonl"
    done = set()
    if out.exists():
        for line in out.read_text().splitlines():
            r = json.loads(line)
            done.add((r["run"], r["day"], r["option"], r["name"]))
    fh = out.open("a")
    for opt in options:                                      # option-major, so a slow option's partial set is usable
        for run_name in runs:
            P, t = calib8.rows_in_order(ROOT / RUNS[run_name])
            seed = SEED_OF[run_name]
            for name in names:
                X_all, Y_all = P["q"][name]
                for d, n, H in windows(t, step, days):
                    if (run_name, d, opt, name) in done:
                        continue
                    X, Y = X_all[:n], Y_all[:n]
                    f = C.make_fit(opt, name, 0.0, 8, seed=int(seed) * 31 + QI[name])
                    c0, w0 = time.process_time(), time.time()
                    try:
                        f.update(X, Y)
                    except Exception as e:                    # noqa: BLE001 (reported, the window skipped)
                        rec = dict(run=run_name, day=d, option=opt, name=name, n_train=n, error=repr(e)[:300])
                        fh.write(json.dumps(rec) + "\n")
                        fh.flush()
                        print("ERROR", rec, flush=True)
                        continue
                    cpu_fit = time.process_time() - c0
                    mu, sd = predictive(f.model, X_all[H])
                    rec = dict(run=run_name, day=d, option=opt, name=name, n_train=n, n_test=int(H.sum()),
                               fit_cpu_s=round(cpu_fit, 2), fit_wall_s=round(time.time() - w0, 2),
                               draws=int(mu.shape[0]), next30=scores(Y_all[H], mu, sd), hyper=hyper(f.model))
                    if opt not in C.FULLY_BAYESIAN:
                        rec["loo"] = loo(f.model, X, Y)
                    fh.write(json.dumps(rec) + "\n")
                    fh.flush()
                    s = rec["next30"]
                    print(f"{opt:12s} {name:9s} {run_name:18s} day {d:5.0f} n {n:3d} next {s['n']:3d}: lpd {s['lpd']:+.3f} "
                          f"z {s['z_mean']:+.2f}/{s['z_sd']:.2f} c68 {s['cover68']:.2f} c95 {s['cover95']:.2f} "
                          f"({cpu_fit:.1f} s)", flush=True)
    fh.close()


# ------------------------------------------------------------------------------------------------------ the report
def _load():
    recs = []
    for f in sorted(HERE.glob("calib606_*.jsonl")):
        for line in f.read_text().splitlines():
            r = json.loads(line)
            if "error" not in r:
                recs.append(r)
    return recs


def _summ(rs):
    W = [r for r in rs if r["next30"]["n"] >= F_MIN]
    if not rs:
        return None
    pool = dict(y=[], F=[], lpd=[], z=[])
    for r in rs:
        s = r["next30"]
        pool["F"] += s["_F"]
        pool["lpd"] += s["_lpd"]
        pool["z"] += s["_z"]
    F, z = np.array(pool["F"]), np.array(pool["z"])
    out = dict(windows=len(rs), windows_f_min=len(W), rows_pooled=int(len(F)),
               lpd_mean_over_windows=float(np.mean([r["next30"]["lpd"] for r in W])) if W else None,
               z_mean_over_windows=float(np.mean([r["next30"]["z_mean"] for r in W])) if W else None,
               z_sd_mean_over_windows=float(np.mean([r["next30"]["z_sd"] for r in W])) if W else None,
               cover68_mean_over_windows=float(np.mean([r["next30"]["cover68"] for r in W])) if W else None,
               cover95_mean_over_windows=float(np.mean([r["next30"]["cover95"] for r in W])) if W else None,
               rmse_mean_over_windows=float(np.mean([r["next30"]["rmse"] for r in W])) if W else None,
               lpd_pooled=float(np.mean(pool["lpd"])), z_mean_pooled=float(z.mean()), z_sd_pooled=float(z.std()),
               cover68_pooled=float(((F > LO68) & (F < HI68)).mean()),
               cover95_pooled=float(((F > 0.025) & (F < 0.975)).mean()),
               fit_cpu_s_mean=float(np.mean([r["fit_cpu_s"] for r in rs])),
               fit_cpu_s_max=float(np.max([r["fit_cpu_s"] for r in rs])))
    L = [r["loo"] for r in rs if isinstance(r.get("loo"), dict) and "lpd" in r["loo"]]
    if L:
        out.update(loo_lpd=float(np.mean([x["lpd"] for x in L])), loo_z_sd=float(np.mean([x["z_sd"] for x in L])),
                   loo_cover95=float(np.mean([x["cover95"] for x in L])))
    return out


def _paired(rs, base):
    """Per window, option minus base (LPD; |z sd - 1|; 95 % coverage), at windows both have."""
    b = {(r["run"], r["day"], r["name"]): r for r in base}
    d_lpd, d_zsd, d_c95, n = [], [], [], 0
    for r in rs:
        k = (r["run"], r["day"], r["name"])
        if k not in b or r["next30"]["n"] < F_MIN:
            continue
        s, t = r["next30"], b[k]["next30"]
        d_lpd.append(s["lpd"] - t["lpd"])
        d_zsd.append(abs(s["z_sd"] - 1.0) - abs(t["z_sd"] - 1.0))
        d_c95.append(s["cover95"] - t["cover95"])
        n += 1
    if not n:
        return None
    d_lpd = np.array(d_lpd)
    return dict(windows=n, d_lpd_mean=float(d_lpd.mean()), d_lpd_median=float(np.median(d_lpd)),
                lpd_better_share=float(np.mean(d_lpd > 0)), d_abs_zsd_minus_1_mean=float(np.mean(d_zsd)),
                d_cover95_mean=float(np.mean(d_c95)))


LABEL = dict(base="gpbo7's model: SingleTaskGP at BoTorch 0.18.1's defaults (RBF, dimension-scaled priors), MAP",
             matern_dim="Matern-5/2, the same dimension-scaled priors, MAP",
             matern_gamma="BoTorch's pre-0.12 defaults (scaled Matern-5/2, Gamma priors), MAP",
             warp="the defaults + learned input warping (Warp, Kumaraswamy), MAP",
             fb="fully Bayesian: FullyBayesianSingleTaskGP (Matern-5/2, dimension-scaled priors), NUTS",
             fb_warp="fully Bayesian with BoTorch's input warping (FullyBayesianSingleTaskGP, use_input_warping)",
             saas="fully Bayesian: SaasFullyBayesianSingleTaskGP (SAAS prior), NUTS")
ORDER = ("base", "matern_dim", "matern_gamma", "warp", "fb", "fb_warp", "saas")


def report():
    recs = _load()
    res = dict(groups={})
    lines = []
    for name in ("log_por", "log_crack"):
        for lab in ("vertical", "conventional"):
            R = [r for r in recs if r["name"] == name and lab in r["run"]]
            if not R:
                continue
            opts = [o for o in ORDER if any(r["option"] == o for r in R)]
            fb_keys = {(r["run"], r["day"]) for r in R if r["option"] in ("fb", "saas", "fb_warp")}
            for subset, keyset in (("all windows", None), ("the fully Bayesian windows", fb_keys)):
                if subset != "all windows" and not fb_keys:
                    continue
                G = res["groups"].setdefault(f"{name}|{lab}|{subset}", {})
                rows = []
                base = [r for r in R if r["option"] == "base" and (keyset is None or (r["run"], r["day"]) in keyset)]
                for o in opts:
                    rs = [r for r in R if r["option"] == o and (keyset is None or (r["run"], r["day"]) in keyset)]
                    if not rs:
                        continue
                    s = _summ(rs)
                    p = _paired(rs, base) if o != "base" else None
                    G[o] = dict(summary=s, paired_with_base=p)
                    rows.append((o, s, p))
                runs = sorted({r["run"] for r in R if keyset is None or (r["run"], r["day"]) in keyset})
                lines += [f"#### {name}, {lab} lab, {subset} ({', '.join(runs)})", "",
                          "| Option | Windows (10+ rows) | Next 30 days: LPD | z mean | z sd | 68 % | 95 % | RMSE | "
                          "Pooled rows: LPD | z sd | 68 % | 95 % | Paired with base: LPD change (mean, median), share better | "
                          "Leave-one-out: z sd, 95 % | Fit CPU s, mean (max) |",
                          "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
                for o, s, p in rows:
                    if s is None:
                        continue
                    f = lambda x, fmt: (fmt.format(x) if x is not None else "–")       # noqa: E731
                    lines.append(
                        f"| {o}: {LABEL[o]} | {s['windows']} ({s['windows_f_min']}) | {f(s['lpd_mean_over_windows'], '{:+.3f}')} | "
                        f"{f(s['z_mean_over_windows'], '{:+.2f}')} | {f(s['z_sd_mean_over_windows'], '{:.2f}')} | "
                        f"{f(s['cover68_mean_over_windows'], '{:.2f}')} | {f(s['cover95_mean_over_windows'], '{:.2f}')} | "
                        f"{f(s['rmse_mean_over_windows'], '{:.3f}')} | {s['lpd_pooled']:+.3f} | {s['z_sd_pooled']:.2f} | "
                        f"{s['cover68_pooled']:.2f} | {s['cover95_pooled']:.2f} | "
                        + (f"{p['d_lpd_mean']:+.3f} (median {p['d_lpd_median']:+.3f}), {p['lpd_better_share']:.2f} of "
                           f"{p['windows']} |" if p else "– |")
                        + (f" {s['loo_z_sd']:.2f}, {s['loo_cover95']:.2f} |" if "loo_z_sd" in s else " – |")
                        + f" {s['fit_cpu_s_mean']:.1f} ({s['fit_cpu_s_max']:.0f}) |")
                lines.append("")
    import botorch
    import torch
    res["versions"] = dict(botorch=botorch.__version__, torch=torch.__version__)
    res["runs"] = RUNS
    (HERE / "calib606.json").write_text(json.dumps(res, indent=1))
    md = HERE / "calib606.md"
    keep = ""
    marker = "<!-- notes: hand-written below this line; kept when the report is written again -->"
    if md.exists() and marker in md.read_text():
        keep = md.read_text().split(marker, 1)[1]
    head = ("# PR 606, step 3: BoTorch's options for gpbo7's porosity model, judged on the next 30 days' rows\n\n"
            "Generated by [`calib606.py`](calib606.py) from `calib606_*.jsonl`; the options are in "
            "[`twin/opt/calib606.py`](../../../../../twin/opt/calib606.py). Each window: a fresh fit on the rows a traced gpbo7 run "
            "had at the day, scored on the rows that came back in the next 30 days (the planner's own new picks). LPD: mean log "
            "predictive density with the observation noise (higher is better); z = Phi^-1(PIT) (mean 0 and sd 1 if calibrated); "
            "68 % / 95 %: shares inside the central intervals. Windows from day 160 to 330, every 10 days (exact GPs) or 20 days "
            "(the fully Bayesian ones, also scored on their own windows below). Everything is simulated.\n\n")
    md.write_text(head + "\n".join(lines) + "\n" + marker + keep)
    print("\n".join(lines))


def main(argv):
    def arg(name, default):
        return argv[argv.index(name) + 1] if name in argv else default
    if argv and argv[0] == "report":
        report()
        return
    if argv and argv[0] == "run":
        options = arg("--options", "base").split(",")
        names = arg("--names", "log_por").split(",")
        runs = arg("--runs", ",".join(RUNS)).split(",")
        days = [float(x) for x in arg("--days", "").split(",") if x]          # explicit days instead of --step's grid
        run(options, names, float(arg("--step", "10")), arg("--tag", "x"), runs, days or None)
        return
    raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
