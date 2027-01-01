"""Tiered screening with BoTorch's own functions (issue 655, planner 2).

Stage 1 is the stored screen, unchanged (`policies.calphad_shortlist`): CALPHAD on 256
compositions ($2,240 of new spend), keep the 4 strongest that CALPHAD calls crack-free.

Stage 2 follows the stored powder-reuse rule (`policies.run_full_policy`, kind "tiered"):
each step compares, by expected improvement (not per dollar), a reprint of every existing lot
of a shortlisted alloy ($2,700: power and speed free) with a new lot of every shortlisted
alloy ($4,200: atomizer setting, power and speed free), and buys the best. Here:

- model: `SingleTaskGP` on every tested design (BoTorch defaults: `Standardize`, inferred
  noise, RBF kernel with BoTorch's dimension-scaled priors), fit with `fit_gpytorch_mll`;
- acquisition: `qLogNoisyExpectedImprovement`, the one Ax's default strategy picks for
  standard BO (ax_standard_bo.py);
- search: `optimize_acqf` with `fixed_features` for each option (Ax's defaults: 20 restarts,
  1,024 raw samples), then the best option across them (what `optimize_acqf_mixed` does, kept
  as a loop so each option's value is logged).

Why not Ax: reuse is a choice among a changing set of existing lots. Doing it in Ax means one
`get_next_trials(fixed_parameters=...)` per option and abandoning the rest, and Ax counts
abandoned trials as pending points for every later step
(`get_pending_observation_features_based_on_trial_status`), which would bias the acquisition.

Custom code, one line each:
- the option list (shortlisted alloys x existing lots): no built-in knows this lab's inventory;
- running the choice through `bofn_alloy.Lab`: the lab's costs and rules are this benchmark's.
"""

from __future__ import annotations

import time

import torch
from botorch.acquisition import qLogNoisyExpectedImprovement
from botorch.fit import fit_gpytorch_mll
from botorch.models import SingleTaskGP
from botorch.optim import optimize_acqf
from gpytorch.mlls import ExactMarginalLogLikelihood

from common import at_bound, initial, run_record, versions  # first: puts ../ on sys.path

import policies  # noqa: E402
from bofn_alloy import COMP, COSTS, IA, IPV, D  # noqa: E402

NUM_RESTARTS, RAW_SAMPLES = 20, 1024
BOUNDS = torch.stack([torch.zeros(D), torch.ones(D)]).double()
COST_NEW = COSTS["A"] + COSTS["L"] + COSTS["T"]  # shortlisted alloys are already simulated
COST_REPRINT = COSTS["L"] + COSTS["T"]


def fit(d):
    X = torch.stack([x for x, _ in d.full]).double()
    Y = torch.tensor([v for _, v in d.full]).double().unsqueeze(-1)
    gp = SingleTaskGP(X, Y)
    fit_gpytorch_mll(ExactMarginalLogLikelihood(gp.likelihood, gp))
    return gp, X, Y


def rec_tested(gp, X, truth):
    """Model-predicted best of the tested designs (what Ax's get_best_parameterization does)."""
    with torch.no_grad():
        mu = gp.posterior(X).mean.reshape(-1)
    return float(truth.objective(X[mu.argmax()]))


def run(kappa, seed, budget=100_000.0, ckpt_dir=None, log=print):
    torch.manual_seed(seed)
    truth, d, lab = initial(kappa, seed)
    rec = run_record(d)
    state = ckpt_dir / "state.pt" if ckpt_dir is not None else None
    if state is not None and state.exists():
        st = torch.load(state, weights_only=False)
        d, shortlist, it = st["d"], st["shortlist"], st["it"]
        lab.d = d
        rec.d, rec.rows = d, st["rows"]
        torch.set_rng_state(st["rng"])
        log(f"resumed at it {it}, ${d.spent:.0f}")
    else:
        gp, X, _ = fit(d)
        rec.add("init", extra={"rec": rec_tested(gp, X, truth)})
        shortlist = policies.calphad_shortlist(d, lab, seed)
        rec.add("C-screen", extra={"shortlist": [[round(float(v), 6) for v in c] for c in shortlist]})
        it = 0
    while d.spent + COST_REPRINT <= budget:
        it += 1
        t0 = time.time()
        left = budget - d.spent
        gp, X, _ = fit(d)
        acq = qLogNoisyExpectedImprovement(model=gp, X_baseline=X)
        options = []  # (kind, lot index or -1, fixed features)
        for i, L in enumerate(d.lots):
            if any(torch.allclose(L["c"], c) for c in shortlist):
                options.append(("reuse", i, {**{j: float(L["c"][j]) for j in COMP}, IA: float(L["a"])}))
        if COST_NEW <= left:
            for c in shortlist:
                options.append(("full", -1, {j: float(c[j]) for j in COMP}))
        if not options:
            break
        scored = []
        for kind, lot, ff in options:
            x, v = optimize_acqf(acq, bounds=BOUNDS, q=1, num_restarts=NUM_RESTARTS, raw_samples=RAW_SAMPLES, fixed_features=ff,
                                 options={"init_batch_limit": 128})
            scored.append((float(v), kind, lot, x.reshape(-1).detach()))
        v, kind, lot, x = max(scored, key=lambda t: t[0])
        t_acq = time.time() - t0
        if kind == "reuse":
            lab.tensile(lab.print_(lot, x[IPV]))
            free = x[IPV]
        else:
            lab.full_eval(x)
            free = x[[IA] + IPV]
        gp2, X2, _ = fit(d)
        rec.add(kind, x=x, extra={
            "lot": lot, "log_nei": v, "n_options": len(options), "best_option_value_by_kind": {
                k: max((s[0] for s in scored if s[1] == k), default=None) for k in ("reuse", "full")},
            "at_bound": at_bound(free), "n_free": int(free.numel()), "rec": rec_tested(gp2, X2, truth),
            "t_acq_s": round(t_acq, 2), "t_step_s": round(time.time() - t0, 2),
        })
        log(f"tiered k{kappa:g} s{seed} it {it:2d} {kind:5s} ${d.spent:7.0f} best {rec.rows[-1]['best_validated']:.4f} logNEI {v:.2f} bound {at_bound(free)}/{free.numel()} {time.time() - t0:.1f}s")
        if ckpt_dir is not None:
            ckpt_dir.mkdir(parents=True, exist_ok=True)
            torch.save({"d": d, "shortlist": shortlist, "it": it, "rows": rec.rows, "rng": torch.get_rng_state()}, str(state) + ".tmp")
            (ckpt_dir / "state.pt.tmp").rename(state)
            if it % 5 == 0:
                torch.save({"it": it, "gp_state": gp2.state_dict()}, ckpt_dir / f"model_it{it:03d}.pt")
    out = rec.result("tiered_lib", kappa, seed, budget)
    out["settings"] = {"model": "SingleTaskGP (BoTorch defaults)", "acqf": "qLogNoisyExpectedImprovement",
                       "num_restarts": NUM_RESTARTS, "raw_samples": RAW_SAMPLES, "rule": "max EI over reprints and new lots of the 4 shortlisted alloys"}
    out["versions"] = versions()
    return out
