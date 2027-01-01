"""BOFN with powder reuse from BoTorch's own functions (issue 655, planner 4).

Each step chooses, by network expected improvement per dollar, between
- a new alloy carried through all four stages ($4,210), with the design found by
  `optimize_acqf` over the whole 7-D box, and
- a reprint of an existing powder lot plus its tensile test ($2,700), with the lot and its
  laser settings found by `optimize_acqf_mixed` over one fixed-feature set per lot
  (composition and atomizer setting fixed, power and speed free).

The acquisition is `qLogExpectedImprovement` on the network posterior (`network.GPNetwork`,
node GPs with `Standardize` and `Normalize`) with a `GenericMCObjective` that subtracts the
known mineral burden, 128 Sobol QMC samples and `best_f` = the best tested objective.
Optimizer settings are Ax's defaults for `optimize_acqf` (20 restarts, 1,024 raw samples);
raw samples are scored 128 at a time (`init_batch_limit`, memory only).

Scored like the stored runs: `best_validated` (best tested alloy) and `rec_printed` (the
printed design with the highest network posterior mean, tested or not) at every step, and at
the end `rec`, the true objective of the network posterior-mean maximizer over the whole box
(`optimize_acqf` on `qSimpleRegret`, the pKGFN authors' recommendation).

Custom code, one line each:
- the network model (`network.py`): BoTorch has no function-network model;
- per-dollar comparison of the two options (log EI minus log cost): BoTorch's cost-aware
  utilities are for multi-fidelity KG, not for a choice between discrete item types;
- running the choice through `bofn_alloy.Lab`: the lab's inventory and costs are this benchmark's.
"""

from __future__ import annotations

import math
import time

import torch
from botorch.acquisition import qLogExpectedImprovement, qSimpleRegret
from botorch.acquisition.objective import GenericMCObjective
from botorch.optim import optimize_acqf, optimize_acqf_mixed
from botorch.sampling import SobolQMCNormalSampler

import network
from bofn_alloy import COMP, COSTS, IA, IPV, design_of_build
from common import at_bound, initial, run_record, versions

NUM_RESTARTS, RAW_SAMPLES, MC, CHUNK = 20, 1024, 128, 128
OPTS = {"init_batch_limit": CHUNK}
BOUNDS = torch.stack([torch.zeros(7), torch.ones(7)]).double()
COST_NEW = COSTS["C"] + COSTS["A"] + COSTS["L"] + COSTS["T"]
COST_REUSE = COSTS["L"] + COSTS["T"]
OBJ = GenericMCObjective(network.objective_fn)


def choose(net, d, left, it, seed, reuse=True):  # msnt606: `reuse` added; reuse=False is full-pipeline BOFN (eifn)
    best_f = max(v for _, v in d.full)
    acq = qLogExpectedImprovement(
        model=net, best_f=best_f,
        sampler=SobolQMCNormalSampler(sample_shape=torch.Size([MC]), seed=1000 * seed + it),
        objective=OBJ,
    )
    opts = []
    if COST_NEW <= left:
        x, v = optimize_acqf(acq, bounds=BOUNDS, q=1, num_restarts=NUM_RESTARTS, raw_samples=RAW_SAMPLES, options=OPTS)
        opts.append(("full", float(v) - math.log(COST_NEW), x.reshape(-1).detach(), float(v), -1))
    if reuse and COST_REUSE <= left and d.lots:
        ffl = [{**{i: float(L["c"][i]) for i in range(4)}, IA: float(L["a"])} for L in d.lots]
        x, v = optimize_acqf_mixed(acq, bounds=BOUNDS, q=1, num_restarts=NUM_RESTARTS, raw_samples=RAW_SAMPLES, fixed_features_list=ffl, options=OPTS)
        x = x.reshape(-1).detach()
        lot = next(i for i, L in enumerate(d.lots) if torch.allclose(L["c"], x[COMP]) and abs(L["a"] - float(x[IA])) < 1e-9)
        opts.append(("reuse", float(v) - math.log(COST_REUSE), x, float(v), lot))
    return opts


def post_mean(net, X, seed=0, chunk=256):
    """Network posterior mean of the objective at designs X [n, 7], in chunks."""
    out = []
    with torch.no_grad():
        for i in range(0, X.shape[0], chunk):
            Xq = X[i:i + chunk].unsqueeze(-2)
            smp = SobolQMCNormalSampler(torch.Size([512]), seed=seed)(net.posterior(Xq))
            out.append(network.objective_fn(smp, Xq).mean(0).reshape(-1))
    return torch.cat(out)


def rec_printed(net, d, truth):
    Xb = torch.stack([design_of_build(d, j) for j in range(len(d.builds))])
    return float(truth.objective(Xb[post_mean(net, Xb).argmax()]))


def rec_box(net, truth, seed):
    """True objective at the network posterior-mean maximizer over the box."""
    sr = qSimpleRegret(model=net, sampler=SobolQMCNormalSampler(torch.Size([512]), seed=seed), objective=OBJ)
    x, _ = optimize_acqf(sr, bounds=BOUNDS, q=1, num_restarts=NUM_RESTARTS, raw_samples=RAW_SAMPLES, options={"init_batch_limit": 32, "batch_limit": 5})
    x = x.reshape(-1).detach()
    return float(truth.objective(x)), [round(float(v), 6) for v in x]


def run(kappa, seed, budget=100_000.0, ckpt_dir=None, log=print, reuse=True):  # msnt606: `reuse` added
    torch.manual_seed(seed)
    network.FIT_LOG.update(calls=0, failures=0)
    truth, d, lab = initial(kappa, seed)
    rec = run_record(d)
    state = ckpt_dir / "state.pt" if ckpt_dir is not None else None
    if state is not None and state.exists():
        st = torch.load(state, weights_only=False)
        d, net, it = st["d"], st["net"], st["it"]
        lab.d, rec.d, rec.rows = d, d, st["rows"]
        network.FIT_LOG.update(st["fit_log"])
        torch.set_rng_state(st["rng"])
        log(f"resumed at it {it}, ${d.spent:.0f}")
    else:
        net = network.GPNetwork(d)
        rec.add("init", extra={"rec_printed": rec_printed(net, d, truth)})
        it = 0
    while d.spent + (COST_REUSE if reuse else COST_NEW) <= budget:
        it += 1
        t0 = time.time()
        opts = choose(net, d, budget - d.spent, it, seed, reuse=reuse)
        if not opts:
            break
        kind, score, x, logei, lot = max(opts, key=lambda o: o[1])
        t_acq = time.time() - t0
        if kind == "reuse":
            lab.tensile(lab.print_(lot, x[IPV]))
            changed = ["rho", "U"]
            free = x[IPV]
        else:
            new_alloy = tuple(round(float(v), 6) for v in x[COMP]) not in d.calphad
            lab.full_eval(x)
            changed = (["s", "f", "g"] if new_alloy else []) + ["q", "rho", "U"]
            free = x
        net.refit(d, changed)
        rec.add(kind, x=x, extra={
            "lot": lot, "log_ei": logei, "log_ei_per_dollar": {o[0]: o[1] for o in opts},
            "at_bound": at_bound(free), "n_free": int(free.numel()), "rec_printed": rec_printed(net, d, truth),
            "t_acq_s": round(t_acq, 2), "t_step_s": round(time.time() - t0, 2),
        })
        log(f"bofn_reuse k{kappa:g} s{seed} it {it:2d} {kind:5s} ${d.spent:7.0f} best {rec.rows[-1]['best_validated']:.4f} logEI {logei:.2f} bound {at_bound(free)}/{free.numel()} {time.time() - t0:.1f}s")
        if ckpt_dir is not None:
            ckpt_dir.mkdir(parents=True, exist_ok=True)
            for gp in net.gps.values():  # drop GPyTorch's test-time caches (12 MB -> 0.2 MB); rebuilt on the next call
                gp.prediction_strategy = None
            torch.save({"d": d, "net": net, "it": it, "rows": rec.rows, "fit_log": dict(network.FIT_LOG), "rng": torch.get_rng_state()}, str(state) + ".tmp")
            (ckpt_dir / "state.pt.tmp").rename(state)
            if it % 5 == 0:
                torch.save({"it": it, "node_gp_state": net.state()}, ckpt_dir / f"model_it{it:03d}.pt")
    r, rx = rec_box(net, truth, seed)
    rec.rows[-1]["rec"], rec.rows[-1]["rec_x"] = r, rx
    out = rec.result("bofn_reuse_lib" if reuse else "eifn_lib", kappa, seed, budget)
    out["settings"] = {"num_restarts": NUM_RESTARTS, "raw_samples": RAW_SAMPLES, "mc_samples": MC, "acqf": "qLogExpectedImprovement",
                       "init_batch_limit": CHUNK, "reuse": reuse}
    out["gp_fits"] = dict(network.FIT_LOG)
    out["versions"] = versions()
    return out


if __name__ == "__main__":
    import argparse

    from common import run_cells

    ap = argparse.ArgumentParser()
    ap.add_argument("--kappas", nargs="+", type=float, default=[1.0])
    ap.add_argument("--seeds", default="0-19")
    a = ap.parse_args()
    run_cells("bofn_reuse_lib", None, a.kappas, a.seeds)
