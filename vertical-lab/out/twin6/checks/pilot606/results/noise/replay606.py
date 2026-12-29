"""PR 606 pilot, part 2: the recommendation replayed on the saved data, with four ways of handling noise.

    cd vertical-lab
    python out/twin6/checks/pilot606/results/noise/replay606.py [workers] [run ...]  # -> replay/<run>.jsonl
    python out/twin6/checks/pilot606/results/noise/replay606.py check                  # one small run, verbose

For each finished pilot run and each recommendation date (days 120-365, about monthly, the dates the pilot recorded),
the planner's aluminum view on that date is rebuilt from the run's trace: every build back by then, its nine measured
cubes, and every test back by then, exactly what the lab had. The view is that of ``mbs/rescore606.view_at``, checked
there against the recorded top five. The rule is then applied:

* **V0, the recorded rule** (``confirm606.rank``): the common quantity models (BoTorch ``SingleTaskGP`` per quantity,
  one learned noise level each, a fresh MAP fit) on each build's bars cube. Each new alloy is scored by the posterior
  mean of its utility with the density bar and crack rule as hard constraints, over the latent value. The largest is
  recommended. V0 must give the recorded recommendation; ``match`` records whether it does.
* **V1, observation noise**: the same models, the utility's draws taken from the predictive distribution of a new
  measurement (the posterior plus each model's noise, as ``posterior(X, observation_noise=True)`` gives it) rather
  than the latent value.
* **V2, the nine cubes in the crack model**: one row per build, the mean of its nine crack readings (cracks per
  mm^2, then the model's log(x + 0.01)) at the bars cube's settings. The build is the unit: its nine readings
  measure one crack density, and the truth's crack density varies by a median of 0.9 % across a build's cubes
  (``causes606``), so the mean is the build's statistic and the
  model's learned noise is then the build-to-build scatter plus what is left of the reading's. The arithmetic mean of
  the nine readings was chosen over their log-mean on seeds 0-3 (``causes606.nine_choice``): a section often finds
  no crack at all, and on seeds 0-3 a log-mean of nine readings misses more cracked parts than one reading does. **The porosity model
  keeps the bars cube**: the other eight cubes are printed at settings perturbed around the bars cube's, which the
  trace does not record, so they cannot be placed. That needs a new campaign, or a trace that keeps each cube's
  settings.
* **V3, noise that varies by design** (BoTorch's ``train_Yvar`` route): the crack model's rows carry a known variance
  from their own replicates, the nine cubes of the build (the reading's variance; with V2, the mean's), and the
  model learns only an extra noise on top (GPyTorch's ``FixedNoiseGaussianLikelihood(learn_additional_noise=True)``,
  given to ``SingleTaskGP`` as its likelihood, the extra noise with BoTorch's own LogNormal(-4, 1) prior). The only
  custom part is that combination: BoTorch 0.18 has no heteroskedastic GP, and ``train_Yvar`` alone fixes the noise to
  the replicates' and leaves out the scatter between builds. The porosity model stays at one noise level: the lab has
  replicates at the same settings only from repeat builds (too few to give each design a variance), and on the model's
  log scale the reading's scatter is nearly level across porosity (sd 0.68-0.89, ``causes606``).
* **V4, two passing builds**: only an alloy with at least two tested builds that the lab's own reading passed
  (observed utility above 0; with V2 the crack reading is the nine cubes' mean) can be recommended. None qualifying:
  no recommendation, R = 0.

Every combination of the model sets (V0, V2, V3, V2+V3) with the rules (plain, V1, V4, V1+V4) is scored: 16 in all,
from four fits. Each record holds the recommended alloy, its stated posterior mean and probability of passing every
rule (``p_feas``), its tests and passing builds, and, for scoring only, the true utility of its tested parts by that
date (``Campaign.demonstrated``: the same R as ``confirm606.recommend``'s) and the share of them that truly pass. The
truth is never read by a rule. Everything is simulated."""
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
RUNS = HERE.parent / "runs"
OUT = HERE / "replay"
VL = HERE.parents[5]
sys.path.insert(0, str(VL))
KEY = "flaime_al"
REC_DAYS = (120, 150, 180, 210, 240, 270, 300, 330, 365)
CRACK_OFF, DENSE, CRACK_FREE = 0.01, 0.995, 0.05
MODELS = ("V0", "V2", "V3", "V23")
RULES = ("plain", "obs", "two", "obs+two")
MEM_GB = float(os.environ.get("REPLAY_MEM_GB", "3.5"))
YVAR_FLOOR = 0.01                      # the smallest replicate variance used, log units squared (sd 0.1)


# ------------------------------------------------------------------------------------------------- the view
def view_at(camp, g, space):
    """The planner's aluminum view at hour ``g`` (``rescore606.view_at``), each build's nine measured cubes, and the
    truth of each tested part (scoring only)."""
    v = dict(key=KEY, designs={}, design_inputs={}, lots={}, builds={}, tests=[], now_h=g)
    dem, nine = [], {}
    for D in camp["designs"]:
        did = int(D["id"])
        des = dict(D["design"])
        v["design_inputs"][did] = des
        v["designs"][did] = space.composition({e: round(float(des.get(e, 0.0)), 3) for e in space.elements})
        for L in D.get("lots", []):
            v["lots"][int(L["id"])] = dict(design=did, proc=L.get("proc"), measured=dict(cut_g=L.get("cut_g") or 0.0),
                                           remaining_g=L.get("remaining_g"))
        tests = sorted(D.get("tests", []), key=lambda t: t["t_d"])
        tb = sorted((B for B in D.get("builds", []) if B.get("tested")), key=lambda B: B["t_d"])
        tmap = {int(B["id"]): t for B, t in zip(tb, tests)}
        tru = sorted(D.get("true", []), key=lambda t: t["t_d"])
        for k, t in enumerate(tests):
            if t["t_d"] * 24.0 <= g + 1e-9 and k < len(tru):
                x = tru[k]
                dem.append(dict(t_h=t["t_d"] * 24.0, design=did, u=float(x["u"]),
                                ok=bool(x.get("feasible", float(x["u"]) > 0))))
        for B in D.get("builds", []):
            if B["t_d"] * 24.0 > g + 1e-9:
                continue
            bid = int(B["id"])
            v["builds"][bid] = dict(lot=int(B["lot"]), design=did, bars_at=0,
                                    measured=[dict(params=dict(B.get("params") or {}),
                                                   rel_density=float(B["meas_density"]),
                                                   crack_density=float(B["meas_crack"]))])
            nine[bid] = [(float(m[0]), float(m[1])) for m in (B.get("all_meas") or []) if None not in m]
            t = tmap.get(bid)
            if t is not None and t["t_d"] * 24.0 <= g + 1e-9:
                v["tests"].append(dict(build=bid, design=did, measured=dict(ys_MPa=float(t["ys"]),
                                                                            el_pct=float(t["el"]))))
    v["builds"] = dict(sorted(v["builds"].items()))
    return v, dem, nine


# ------------------------------------------------------------------------------------------------- the models
def _torch():
    import torch
    torch.set_num_threads(1)
    return torch


def fit_fixed(X, Y, Yvar, seed):
    """``SingleTaskGP`` with each row's known variance and a learned extra noise (see V3), fitted as ``bo7.Fit``
    fits (same transforms, same seed rule, ``fit_gpytorch_mll``)."""
    torch = _torch()
    from botorch.fit import fit_gpytorch_mll
    from botorch.models import SingleTaskGP
    from botorch.models.transforms import Normalize, Standardize
    from gpytorch.constraints import GreaterThan
    from gpytorch.likelihoods import FixedNoiseGaussianLikelihood
    from gpytorch.mlls import ExactMarginalLogLikelihood
    from gpytorch.priors import LogNormalPrior
    X = torch.as_tensor(np.asarray(X, float), dtype=torch.double)
    Y = torch.as_tensor(np.asarray(Y, float), dtype=torch.double).reshape(-1, 1)
    Yv = torch.as_tensor(np.asarray(Yvar, float), dtype=torch.double).reshape(-1)
    sd = Y.std(dim=0)
    sd = torch.where(sd >= 1e-8, sd, torch.ones_like(sd))           # Standardize's own rule
    pr = LogNormalPrior(loc=-4.0, scale=1.0)
    lik = FixedNoiseGaussianLikelihood(noise=Yv / sd ** 2, learn_additional_noise=True, noise_prior=pr,
                                       noise_constraint=GreaterThan(1e-4, transform=None, initial_value=pr.mode))
    d = X.shape[1]
    bounds = torch.stack([torch.zeros(d, dtype=torch.double), torch.ones(d, dtype=torch.double)])
    torch.manual_seed(int(seed) * 7919)
    m = SingleTaskGP(X, Y, likelihood=lik, input_transform=Normalize(d, bounds=bounds),
                     outcome_transform=Standardize(1))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        fit_gpytorch_mll(ExactMarginalLogLikelihood(m.likelihood, m))
    m.eval()
    return m


def fit_gp(q, X, Y, seed):
    """The recorded rule's fit (``confirm606.rank``: ``bo7.Fit(q, 'gp', growth=0.0, n_min=1, seed=...)``)."""
    from twin.opt import bo7
    f = bo7.Fit(q, "gp", growth=0.0, n_min=1, seed=seed)
    f.update(np.asarray(X, float), np.asarray(Y, float))
    return f.model


def noise_orig(model, rows_var=None):
    """A model's noise variance in the outcome's own units, per row: a homoskedastic model's learned noise, or a
    fixed-noise model's known row variance plus its learned extra."""
    sd2 = float(model.outcome_transform.stdvs.reshape(-1)[0]) ** 2
    lik = model.likelihood
    if hasattr(lik, "second_noise_covar"):
        extra = float(lik.second_noise_covar.noise.reshape(-1)[0]) * sd2 if lik.second_noise_covar is not None else 0.0
        return np.asarray(rows_var, float) + extra
    return float(lik.noise.reshape(-1)[0]) * sd2


def scores(models, Xb, dom, noise=None, mc=512, seed=0):
    """``confirm606.posterior_scores``'s rule at each row of ``Xb``: the mean of utility x every constraint met, over
    512 Sobol draws (seed 0, as recorded) of the latent posterior, or, with ``noise`` (rows x outputs, variances in the
    outputs' units), of the predictive distribution of a new measurement (V1). Also each row's probability of passing
    every constraint."""
    torch = _torch()
    from botorch.sampling import SobolQMCNormalSampler
    from botorch.sampling.qmc import NormalQMCEngine
    from twin.opt import acqopt as AO
    from twin.opt import bo7
    Xb = np.asarray(Xb, float).reshape(-1, dom.d)
    acq = bo7.Acq(KEY, models, Xb, np.zeros((0, dom.d)), bo7.MadeModel([0]), AO.CostModel(1000.0, np.zeros(dom.E)),
                  dom, seed=seed, ref_rate=bo7.CU_REF_STATED, mc=8)
    X = torch.as_tensor(Xb, dtype=torch.double)
    mean, pf = np.empty(len(Xb)), np.empty(len(Xb))
    m_out = len(bo7.AL_OUT)
    Z = None
    if noise is not None:
        Z = NormalQMCEngine(d=m_out, seed=int(seed) + 7717).draw(int(mc)).to(torch.double)     # (mc, m)
        NV = torch.as_tensor(np.asarray(noise, float), dtype=torch.double)                    # (n, m)
    with torch.no_grad(), warnings.catch_warnings():
        warnings.simplefilter("ignore")
        sampler = SobolQMCNormalSampler(sample_shape=torch.Size([int(mc)]), seed=int(seed))
        for i in range(0, len(Xb), 64):
            x = X[i:i + 64].unsqueeze(-2)
            S = sampler(acq.model.posterior(x))                    # (mc, b, 1, m)
            if Z is not None:
                S = S + NV[i:i + 64].sqrt()[None, :, None, :] * Z[:, None, None, :]
            u = acq.objective_fn(S, x)
            feas = torch.ones_like(u)
            for c in acq.cons:
                feas = feas * (c(S) <= 0).to(u)
            mean[i:i + 64] = (u * feas).reshape(int(mc), -1).mean(0).numpy()
            pf[i:i + 64] = feas.reshape(int(mc), -1).mean(0).numpy()
    return mean, pf


# ------------------------------------------------------------------------------------------------- one date
def one_date(camp, g, seed, space, dom, refs, recorded=None):
    from twin import confirm606 as CF
    from twin import policies as P1
    from twin.opt import bo7
    v, dem, nine = view_at(camp, g, space)
    D = bo7.data_al(None, v, dom)
    bids_all = list(v["builds"].keys())                     # rows of log_por and log_crack
    tested = {t["build"]: t for t in v["tests"]}
    bids_t = [b for b in bids_all if b in tested]           # rows of ys, log_el and the baseline
    dids = [v["builds"][b]["design"] for b in bids_t]
    comp = v["designs"]
    new = {d for d in set(dids) if not CF._is_ref(space, comp[d], refs)}
    new = {d for d in new if not CF.over_cap(KEY, comp[d])}
    out = dict(day=round(g / 24.0, 3), n_rows={q: len(D.q[q][1]) for q in D.q}, n_new=len(new))
    if not new or any(len(D.q[q][1]) < 2 for q in bo7.AL_OUT):
        out["none"] = "fewer than 2 rows of a quantity, or no new alloy tested"
        return out
    t0 = time.process_time()
    # the nine cubes of each build: mean crack reading (V2), the replicate variances (V3)
    crack9, var1, var9 = [], [], []
    for b in bids_all:
        cr = np.array([m[1] for m in nine.get(b, [])] or [v["builds"][b]["measured"][0]["crack_density"]])
        lg = np.log(cr + CRACK_OFF)
        mu = float(cr.mean())
        crack9.append(mu)
        var1.append(max(float(lg.var(ddof=1)) if len(cr) > 1 else YVAR_FLOOR, YVAR_FLOOR))
        dv = float(cr.var(ddof=1)) / len(cr) / (mu + CRACK_OFF) ** 2 if len(cr) > 1 else YVAR_FLOOR
        var9.append(max(dv, YVAR_FLOOR / 9.0))
    Xc = np.array(D.q["log_crack"][0])
    y9 = np.log(np.array(crack9) + CRACK_OFF)
    base = {}
    for i, q in enumerate(bo7.AL_OUT):
        base[q] = fit_gp(q, D.q[q][0], D.q[q][1], int(seed) * 31 + i)
    i_cr = bo7.AL_OUT.index("log_crack")
    sets = {"V0": dict(base),
            "V2": dict(base, log_crack=fit_gp("log_crack", Xc, y9, int(seed) * 31 + i_cr)),
            "V3": dict(base, log_crack=fit_fixed(Xc, D.q["log_crack"][1], var1, int(seed) * 31 + i_cr)),
            "V23": dict(base, log_crack=fit_fixed(Xc, y9, var9, int(seed) * 31 + i_cr))}
    rowvar = {"V3": np.array(var1), "V23": np.array(var9)}
    t_fit = time.process_time() - t0
    # each baseline row's build, in the crack model's rows
    pos = {b: k for k, b in enumerate(bids_all)}
    ix = np.array([pos[b] for b in bids_t])
    # the lab's own pass of each tested build: its observed utility (bars cube; V2/V23: the nine cubes' crack mean)
    passed = {"bars": {}, "nine": {}}
    for b in bids_t:
        B, t = v["builds"][b], tested[b]["measured"]
        m = B["measured"][0]
        c = comp[B["design"]]
        passed["bars"][b] = P1.al_obs_utility(t["ys_MPa"], t["el_pct"], c, m["rel_density"],
                                              m["crack_density"] < CRACK_FREE) > 0
        passed["nine"][b] = P1.al_obs_utility(t["ys_MPa"], t["el_pct"], c, m["rel_density"],
                                              crack9[pos[b]] < CRACK_FREE) > 0
    true_by = {}
    for x in dem:
        true_by.setdefault(x["design"], []).append(x)
    recs = {}
    t1 = time.process_time()
    for ms, models in sets.items():
        for obs in (False, True):
            nz = None
            if obs:
                nz = np.zeros((len(bids_t), len(bo7.AL_OUT)))
                for k, q in enumerate(bo7.AL_OUT):
                    m = models[q]
                    nz[:, k] = noise_orig(m, rowvar[ms][ix]) if (q == "log_crack" and ms in rowvar) else noise_orig(m)
            mean, pf = scores(models, np.array(D.base), dom, noise=nz)
            by = {}
            for j, (did, b) in enumerate(zip(dids, bids_t)):
                if did in new:
                    by.setdefault(did, []).append((mean[j], pf[j], b))
            sc = {d: dict(mean=float(np.mean([x[0] for x in xs])), p_feas=float(np.mean([x[1] for x in xs])),
                          n=len(xs), n_pass=int(sum(passed["nine" if ms in ("V2", "V23") else "bars"][x[2]]
                                                    for x in xs)))
                  for d, xs in by.items()}
            for two in (False, True):
                rule = ("obs+two" if two else "obs") if obs else ("two" if two else "plain")
                cand = {d: s for d, s in sc.items() if (s["n_pass"] >= 2 or not two)}
                if not cand:
                    recs[f"{ms}|{rule}"] = None
                    continue
                best = max(cand, key=lambda d: (cand[d]["mean"], -d))
                tr = true_by.get(best, [])
                recs[f"{ms}|{rule}"] = dict(design=int(best), **{k: (round(x, 5) if isinstance(x, float) else x)
                                                                  for k, x in cand[best].items()},
                                            true=round(float(np.mean([x["u"] for x in tr])), 4) if tr else None,
                                            true_pass=round(float(np.mean([x["ok"] for x in tr])), 4) if tr else None,
                                            n_cand=len(cand))
                if ms == "V0" and rule == "plain":
                    recs["V0|plain"]["top5"] = [[int(d), round(sc[d]["mean"], 4)]
                                                for d in sorted(sc, key=lambda d: -sc[d]["mean"])[:5]]
    out.update(recs=recs, cpu_fit=round(t_fit, 2), cpu_score=round(time.process_time() - t1, 2))
    if recorded is not None:
        r0 = recs.get("V0|plain")
        out["recorded"] = dict(design=recorded.get("design"), true=recorded.get("true"))
        out["match"] = bool(r0 is not None and r0["design"] == recorded.get("design"))
    hyp = {}
    for ms in ("V0", "V2", "V3", "V23"):
        m = sets[ms]["log_crack"]
        sd2 = float(m.outcome_transform.stdvs.reshape(-1)[0]) ** 2
        lik = m.likelihood
        hyp[ms] = (float(lik.second_noise_covar.noise.reshape(-1)[0]) * sd2 if hasattr(lik, "second_noise_covar")
                   else float(lik.noise.reshape(-1)[0]) * sd2)
    out["crack_noise"] = {k: round(x, 5) for k, x in hyp.items()}
    out["por_noise"] = round(noise_orig(base["log_por"]), 5)
    return out


def one_run(name):
    """Every recorded date of run ``name``; writes ``replay/<name>.jsonl`` (one line per date, resumable)."""
    resource.setrlimit(resource.RLIMIT_AS, (int(MEM_GB * 2 ** 30), int(MEM_GB * 2 ** 30)))
    _torch()
    from twin import spaces as SP
    from twin.opt import acqopt as AO
    space = SP.SPACES[KEY]
    dom = AO.Domain(space)
    refs = [{e: w.get(e, 0.0) for e in space.elements} for w in SP.REFERENCE[KEY].values()]
    t = json.load(lzma.open(RUNS / name / f"{name}.trace_tested.json.xz", "rt"))
    camp = t["campaigns"][KEY]
    R = json.loads((RUNS / name / f"{name}.rec.json").read_text())
    seed = int(R["cfg"]["seed"])
    rec = {int(round((r.get(KEY) or {}).get("day", -1))): (r.get(KEY) or {}).get("rec") for r in R["rec"]}
    OUT.mkdir(exist_ok=True)
    f = OUT / f"{name}.jsonl"
    done = set()
    if f.exists():
        for line in f.read_text().splitlines():
            if line.strip():
                done.add(int(round(json.loads(line)["day"])))
    for day in REC_DAYS:
        if day in done:
            continue
        t0 = time.time()
        o = one_date(camp, day * 24.0, seed, space, dom, refs, rec.get(day) or {})
        o.update(run=name, wall_s=round(time.time() - t0, 1))
        with f.open("a") as fh:
            fh.write(json.dumps(o) + "\n")
        print(name, day, "match" if o.get("match") else ("NO MATCH" if "match" in o else o.get("none")),
              f"{o['wall_s']}s", flush=True)
    return name


def main(argv):
    if argv[:1] == ["check"]:
        one_run(argv[1] if len(argv) > 1 else "conventional_gpbo7_s0")
        return
    workers = int(argv[0]) if argv else 4
    names = argv[1:] or sorted(p.name for p in RUNS.iterdir() if p.is_dir())
    # the largest first, so the pool ends evenly
    names = sorted(names, key=lambda n: -(RUNS / n / f"{n}.trace_tested.json.xz").stat().st_size)
    from multiprocessing import get_context
    with get_context("spawn").Pool(workers, maxtasksperchild=1) as pool:
        for n in pool.imap_unordered(one_run, names):
            print("done", n, flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
