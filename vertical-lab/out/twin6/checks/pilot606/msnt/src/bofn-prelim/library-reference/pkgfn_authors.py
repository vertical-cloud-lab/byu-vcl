"""pKGFN from the authors' code, adapted to the alloy network (issue 655).

The acquisition (`PartialKnowledgeGradientFN`), its optimizer
(`optimize_discrete_acqf_for_function_network`), the GP network model, the node GP
initializer, the inner-max candidate set (10 Thompson-sample maximizers, 10 local points,
the posterior-mean maximizer) and the node choice (`get_suggested_node_and_input`, algo
"pKGFN", impose_assump=True) are imported unchanged from
frazier-lab/partial_kgfn (MIT license) at commit 501924b, the code of Buathong et al.,
ICML 2024. Run it in the authors' pinned environment (Python 3.9, BoTorch 0.8.4,
GPyTorch 1.10); see README.md.

What this file adds, and why the authors' code can't do it as is (every change is also
listed in README.md and in `upstream.patch`):

1. The problem: the alloy network's DAG, node groups, inputs and costs, as one
   `SyntheticTestFunction` like the authors' own test problems.
2. The starting data, the budget and the scoring of the stored runs (`policies.initial_data`,
   $100k of new spend, best tested alloy). The authors' `run_one_trial` starts from Sobol
   designs and keeps no physical inventory.
3. The objective subtracts the known critical-mineral burden, which depends on the
   composition, so it needs X. The authors' acquisition and Thompson sampler call the
   objective without X; `upstream.patch` passes X in those two places.
4. Which parent outputs may be combined. With impose_assump=True the authors combine every
   observed output of every parent group (a cartesian product). Here parent outputs come
   bundled in physical items: a composition's CALPHAD result, a powder lot (f, g, q), an
   untested build (s, rho). `available_parent_outputs` replaces
   `retrieve_available_evaluations` with that inventory, and the CALPHAD group feeds the
   atomizer node, which the authors' subset test (`set(group).issubset(parents)`) skips.
5. Mapping the chosen node input back to the item (composition, lot or build) and running
   it through `bofn_alloy.Lab`, which enforces the physical rules and the costs.

    /tmp/pkgfn-venv/bin/python pkgfn_authors.py --kappa 1 --seed 0
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
import warnings
from pathlib import Path

HERE = Path(__file__).resolve().parent
PRELIM = HERE.parent
UPSTREAM = Path(os.environ.get("PKGFN_SRC", "/tmp/upstream/partial_kgfn"))
sys.path.insert(0, str(PRELIM))
sys.path.insert(0, str(UPSTREAM))

import torch  # noqa: E402

torch.set_default_dtype(torch.double)

from botorch.acquisition.objective import GenericMCObjective  # noqa: E402
from botorch.test_functions import SyntheticTestFunction  # noqa: E402

_cwd = os.getcwd()
os.chdir(UPSTREAM)  # the authors' modules read a data file relative to their repo root at import
import partial_kgfn.optim.discrete_kgfn_optim as dko  # noqa: E402
import partial_kgfn.run_one_trial as rot  # noqa: E402
from partial_kgfn.models.dag import DAG  # noqa: E402
from partial_kgfn.models.decoupled_gp_network import (  # noqa: E402
    GaussianProcessNetwork,
    fit_gp_network,
    initialize_GP,
)

os.chdir(_cwd)

import bofn_alloy  # noqa: E402
import policies  # noqa: E402
from common import at_bound, versions  # noqa: E402
from bofn_alloy import COMP, COSTS, LAMBDA, ORDER, AlloyTruth, burden, design_of_build  # noqa: E402

# node indices in the authors' layout: s, f, g, q, rho, U
NODE = {n: i for i, n in enumerate(ORDER)}
assert ORDER == ["s", "f", "g", "q", "rho", "U"]
GROUP_NAME = {(0, 1, 2): "C", (3,): "A", (4,): "L", (5,): "T"}


class AlloyNetworkProblem(SyntheticTestFunction):
    """The alloy network in the authors' problem format (compare their PharmaFunctionNetwork)."""

    impose_assumption = True
    dim = 7
    n_nodes = 6
    _bounds = [(0.0, 1.0) for _ in range(7)]
    parent_nodes = [[], [], [], [2], [1, 2, 3], [0, 4]]
    dag = DAG(parent_nodes=parent_nodes)
    active_input_indices = [[0, 1, 2, 3], [0, 1, 2, 3], [0, 1, 2, 3], [4], [5, 6], []]
    node_groups = [[0, 1, 2], [3], [4], [5]]
    node_dims = [4, 4, 4, 2, 5, 2]

    def __init__(self, **kwargs) -> None:
        # group cost = sum over the group's nodes, so CALPHAD's $10 sits on its first node
        self.node_costs = [COSTS["C"], 0.0, 0.0, COSTS["A"], COSTS["L"], COSTS["T"]]
        self.parent_bounds = None
        super().__init__(**kwargs)

    def evaluate_true(self, X):  # evaluations go through bofn_alloy.Lab
        return None


OBJECTIVE = GenericMCObjective(lambda Y, X: Y[..., NODE["U"]] - LAMBDA * burden(X))


def available_parent_outputs(model, node_idx):
    """Replacement for the authors' `retrieve_available_evaluations` (change 4)."""
    d = model.inventory
    k = int(node_idx)
    if k == NODE["q"]:  # atomize: any composition that has a CALPHAD result
        rows = [[v["g"]] for v in d.calphad.values()]
    elif k == NODE["rho"]:  # print: an existing powder lot
        rows = []
        for L in d.lots:
            cal = d.calphad[_key(L["c"])]
            rows.append([cal["f"], cal["g"], L["q"]])
    elif k == NODE["U"]:  # tensile: an untested build
        rows = []
        for B in d.builds:
            if not B["tested"]:
                cal = d.calphad[_key(d.lots[B["lot"]]["c"])]
                rows.append([cal["s"], B["rho"]])
    else:
        raise KeyError(k)
    # No available input (e.g. no untested build yet): return an empty table, not None. The
    # authors' caller does `.to(torch.double)` before its own None check, so None crashes it; an
    # empty table takes their own "no valid input" path and returns (None, -inf) for the group.
    ncol = {NODE["q"]: 1, NODE["rho"]: 3, NODE["U"]: 2}[k]
    return torch.tensor(rows, dtype=torch.double) if rows else torch.zeros(0, ncol, dtype=torch.double)


dko.retrieve_available_evaluations = available_parent_outputs

# Change 6 (memory only): score raw samples in chunks. The authors evaluate all raw samples
# in one batch (`init_batch_limit = raw_samples`); with this network's six nodes and more
# training data, one batch of 700 KG evaluations needs over 4 GB (killed at a 4 GB cap). Each
# candidate's value does not depend on the chunk it is scored in, so results are unchanged.
# Measured (check/profile_pkgfn_acqf.py): about 100 MB and 130-180 ms per KG candidate.
INIT_CHUNK = int(os.environ.get("PKGFN_INIT_CHUNK", 8))
_optimize_acqf = dko.optimize_acqf
STATS = {}

# Change 7 (optimizer effort, only with PKGFN_EFFORT=reduced; README.md gives the measured
# cost of the authors' settings and what the cut loses). The authors use 10·d restarts and
# 100·d raw samples (d = 7) for every node input and every Thompson-sample maximizer, one
# restart at a time. "reduced" keeps the acquisition, the discretization set, the node choice
# and the posterior-mean maximizer as they are, and runs each of those searches with fewer
# restarts and raw samples, optimized as one batch (BoTorch's default).
EFFORT = os.environ.get("PKGFN_EFFORT", "authors")
PRESETS = {
    "authors": {},
    "reduced": {"kg": (int(os.environ.get("PKGFN_KG_RESTARTS", 2)), int(os.environ.get("PKGFN_KG_RAW", 16))),
                "ts": (int(os.environ.get("PKGFN_TS_RESTARTS", 10)), int(os.environ.get("PKGFN_TS_RAW", 100)))},
}


def _kind(acq):
    name = type(acq).__name__
    if name == "ThompsonSamplingFN":
        return "ts"
    if name == "qSimpleRegret":
        return "pm"
    return "kg"  # PartialKnowledgeGradientFN, or FixedFeatureAcquisitionFunction around it


def _chunked_optimize_acqf(*args, **kwargs):
    opts = dict(kwargs.get("options") or {})
    kind = _kind(kwargs.get("acq_function", args[0] if args else None))
    preset = PRESETS[EFFORT].get(kind)
    if preset is not None:
        kwargs["num_restarts"], kwargs["raw_samples"] = preset
        opts["batch_limit"] = preset[0]
    raw = kwargs.get("raw_samples") or INIT_CHUNK
    chunk = INIT_CHUNK if kind == "kg" else 64  # KG needs ~100 MB per candidate; TS and the posterior mean are light
    opts["init_batch_limit"] = min(int(opts.get("init_batch_limit", raw)), chunk)
    kwargs["options"] = opts
    t0 = time.time()
    out = _optimize_acqf(*args, **kwargs)
    st = STATS.setdefault(kind, {"calls": 0, "s": 0.0})
    st["calls"] += 1
    st["s"] += time.time() - t0
    return out


dko.optimize_acqf = _chunked_optimize_acqf
rot.optimize_acqf = _chunked_optimize_acqf  # Thompson-sample maximizers and the posterior-mean maximizer


def _key(c):
    return tuple(round(float(v), 6) for v in c)


def node_data(d):
    X, Y = [], []
    for n in ORDER:
        x, y = d.tensors(n)
        X.append(x)
        Y.append(y.unsqueeze(-1))
    return X, Y


def act(lab, d, group, z):
    """Run the chosen node input through the lab (change 5); returns a short label."""
    z = z.detach().reshape(-1)
    if group == "C":
        lab.calphad(z.clone())
        return {"comp": [round(float(v), 5) for v in z]}
    if group == "A":
        a, g = float(z[0]), float(z[1])
        comps = list(d.calphad.items())
        i = min(range(len(comps)), key=lambda j: abs(comps[j][1]["g"] - g))  # first exact match
        c = torch.tensor(comps[i][0])
        lab.atomize(c, a)
        return {"comp": [round(float(v), 5) for v in c], "a": round(a, 5), "g_gap": abs(comps[i][1]["g"] - g)}
    if group == "L":
        P, v, f, g, q = (float(t) for t in z)
        best, gap = None, 1e9
        for i, L in enumerate(d.lots):
            cal = d.calphad[_key(L["c"])]
            e = abs(cal["f"] - f) + abs(cal["g"] - g) + abs(L["q"] - q)
            if e < gap:
                best, gap = i, e
        lab.print_(best, [P, v])
        return {"lot": best, "pv": [round(P, 5), round(v, 5)], "gap": gap}
    s, rho = float(z[0]), float(z[1])
    best, gap = None, 1e9
    for j, B in enumerate(d.builds):
        if B["tested"]:
            continue
        cal = d.calphad[_key(d.lots[B["lot"]]["c"])]
        e = abs(cal["s"] - s) + abs(B["rho"] - rho)
        if e < gap:
            best, gap = j, e
    lab.tensile(best)
    return {"build": best, "gap": gap}


def score(truth, d, model):
    best = max(v for _, v in d.full)
    Xb = torch.stack([design_of_build(d, j) for j in range(len(d.builds))])
    from botorch.sampling.normal import SobolQMCNormalSampler

    with torch.no_grad():  # network posterior mean of the objective at every printed design
        Xq = Xb.unsqueeze(-2)
        smp = SobolQMCNormalSampler(torch.Size([512]), seed=0)(model.posterior(Xq))
        nub = OBJECTIVE(smp, X=Xq).mean(0).reshape(-1)
    rec_printed = float(truth.objective(Xb[nub.argmax()]))
    return best, rec_printed


FREE = {"C": 4, "A": 1, "L": 2, "T": 0}  # free node inputs per group: composition, atomizer setting, power and speed


def save_state(path, **state):
    """Everything a run needs to continue: inventory, GP network (shares the inventory), rows, RNG."""
    tmp = Path(str(path) + ".tmp")
    torch.save(state, tmp)
    tmp.rename(path)


def run(kappa, seed, budget=100_000.0, out=None, ckpt_dir=None, log=print, max_it=None):
    truth = AlloyTruth(kappa)
    problem = AlloyNetworkProblem()
    torch.manual_seed(seed)
    d, lab = policies.initial_data(truth, seed)
    state = ckpt_dir / "latest.pt" if ckpt_dir is not None else None
    t_run = time.time()
    if state is not None and state.exists():
        st = torch.load(state, weights_only=False)
        d, model, rows, it = st["d"], st["model"], st["rows"], st["it"]
        best_design, best_post_mean = st["best_design"], st["best_post_mean"]
        lab.d = d
        model.inventory = d
        torch.set_rng_state(st["rng"])
        bv = rows[-1]["best_validated"]
        t_prev = st.get("wall_s", 0.0)
        log(f"resumed at it {it}, ${d.spent:.0f}")
    else:
        X, Y = node_data(d)
        model = GaussianProcessNetwork(
            train_X=X, train_Y=Y, dag=problem.dag, active_input_indices=problem.active_input_indices,
            node_groups=problem.node_groups, problem=problem, noisy=False,
        )
        model.inventory = d
        fit_gp_network(model)
        best_design, best_post_mean = rot.optimize_posterior_mean(model=model, problem=problem, objective=OBJECTIVE)
        bv, rp = score(truth, d, model)
        rows = [{"spent": d.spent, "best_validated": bv, "rec_printed": rp, "rec": float(truth.objective(best_design.reshape(-1))),
                 "action": "init", "best_post_mean": float(best_post_mean)}]
        it, t_prev = 0, 0.0
    while d.spent + min(COSTS.values()) <= budget and (max_it is None or it < max_it):
        it += 1
        t0 = time.time()
        new_x, new_node, vals, cands = rot.get_suggested_node_and_input(
            algo="pKGFN", remaining_budget=budget - d.spent, problem=problem, model=model,
            best_obs_val=bv, best_post_mean=best_post_mean, best_design=best_design,
            objective=OBJECTIVE, impose_assump=True,
        )
        vals = [float(v) for v in vals]
        if not any(v > -float("inf") for v in vals) or new_x is None or (isinstance(new_x, list) and not new_x):
            log(f"it {it}: nothing affordable or available; stop")
            break
        group = GROUP_NAME[tuple(new_node)]
        if d.spent + COSTS[group] > budget:  # the authors' loop stops when the chosen node does not fit
            log(f"it {it}: chosen {group} does not fit the budget; stop")
            break
        t_acq = time.time() - t0
        detail = act(lab, d, group, new_x)
        X, Y = node_data(d)
        for j in new_node:  # refit the evaluated nodes, as the authors' loop does
            model.train_X[j], model.train_Y[j] = X[j], Y[j]
            model.node_GPs[j] = initialize_GP(train_X=X[j], train_Y=Y[j], modified_prior=False, noisy=False)
            fit_gp_network(model, idx=j)
        best_design, best_post_mean = rot.optimize_posterior_mean(model=model, problem=problem, objective=OBJECTIVE)
        bv, rp = score(truth, d, model)
        z = new_x.reshape(-1)
        free = z[: FREE[group]]
        rows.append({
            "spent": d.spent, "best_validated": bv, "rec_printed": rp,
            "rec": float(truth.objective(best_design.reshape(-1))), "action": group,
            "acq_per_dollar": dict(zip(["C", "A", "L", "T"], vals)), "node_input": [float(v) for v in z],
            "at_bound": at_bound(free) if FREE[group] else 0, "n_free": FREE[group],
            "detail": detail, "best_post_mean": float(best_post_mean),
            "best_design": [round(float(v), 5) for v in best_design.reshape(-1)],
            "t_acq_s": round(t_acq, 2), "t_step_s": round(time.time() - t0, 2),
            "optimize_acqf_s_so_far": {k: round(v["s"], 1) for k, v in STATS.items()},  # this process: ts, pm, kg
        })
        log(f"k{kappa:g} s{seed} it {it:3d} {group} ${d.spent:8.0f} best {bv:.4f} rec_printed {rp:.4f} acq/$ {['%.2e' % v for v in vals]} {time.time() - t0:.0f}s")
        if ckpt_dir is not None:
            ckpt_dir.mkdir(parents=True, exist_ok=True)
            st = dict(d=d, model=model, rows=rows, it=it, best_design=best_design, best_post_mean=best_post_mean,
                      rng=torch.get_rng_state(), wall_s=t_prev + time.time() - t_run)
            save_state(state, **st)
            if it % 5 == 0:
                torch.save({"it": it, "node_gp_state": [gp.state_dict() for gp in model.node_GPs]}, ckpt_dir / f"model_it{it:03d}.pt")
    counts = {grp: sum(1 for g, _ in d.log if g == grp) for grp in COSTS}
    return {
        "kind": "pkgfn_ref", "kappa": kappa, "seed": seed, "budget": budget, "rows": rows, "counts": counts,
        "settings": {"source": "frazier-lab/partial_kgfn@501924b", "effort": EFFORT, "presets": PRESETS[EFFORT],
                     "authors_restarts_raw": [problem.dim * 10, problem.dim * 100], "num_fantasies": 8, "inner_samples": 64,
                     "X_fantasies": "10 TS + 10 local (r=0.2) + posterior-mean maximizer", "init_chunk": INIT_CHUNK},
        "optimize_acqf_time": STATS, "wall_s": t_prev + time.time() - t_run, "versions": versions(),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--kappa", type=float, default=1.0)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--budget", type=float, default=100_000.0)
    ap.add_argument("--out", default=str(HERE / "results"))
    ap.add_argument("--ckpt", default=str(HERE / "ckpt"))
    a = ap.parse_args()
    warnings.filterwarnings("ignore")
    torch.set_num_threads(1)
    path = Path(a.out) / f"k{a.kappa:g}" / f"pkgfn_ref_s{a.seed}.json"
    if path.exists():
        print("exists", path)
        return
    res = run(a.kappa, a.seed, a.budget, ckpt_dir=Path(a.ckpt) / f"k{a.kappa:g}" / f"pkgfn_ref_s{a.seed}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(res))


if __name__ == "__main__":
    main()
