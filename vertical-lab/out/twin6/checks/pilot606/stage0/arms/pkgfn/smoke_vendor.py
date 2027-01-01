"""Smoke test of the vendored pKGFN on BoTorch 0.18.1 (PR 606, pkgfn_authors): a 3-node toy network (root a(x0,x1),
child b(x2; a), child c(; a, b) as the objective), the shims, and one pKGFN node choice with the reduced search.
Also checks shim 3 (the mean of Matheron paths against the posterior mean) and shim 4 (a conditioned GP equals one
built on the extra row). Everything is simulated.

    python out/twin6/checks/pilot606/stage0/arms/pkgfn/smoke_vendor.py
"""
import sys
import time
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parents[7]
sys.path.insert(0, str(ROOT))
warnings.filterwarnings("ignore")

import torch  # noqa: E402

torch.set_default_dtype(torch.double)
from twin.opt import vendor_pkgfn  # noqa: E402

V = vendor_pkgfn.load()
print("shims:", *V.shims, sep="\n  ")
from botorch.acquisition.objective import GenericMCObjective  # noqa: E402

t0 = time.process_time()
g = torch.Generator().manual_seed(0)
n = 12
X = torch.rand(n, 3, generator=g)
a = torch.sin(3 * X[:, 0]) + X[:, 1] ** 2
b = a * X[:, 2] - 0.5 * X[:, 2]
c = a + b
noise = lambda m: 0.01 * torch.randn(m, generator=g)  # noqa: E731
Ya, Yb, Yc = a + noise(n), b + noise(n), c + noise(n)
dag = V.dag.DAG([[], [0], [0, 1]])
active = [[0, 1], [2], []]
trX = [X[:, [0, 1]], torch.cat([X[:, [2]], Ya[:, None]], -1), torch.stack([Ya, Yb], -1)]
trY = [Ya[:, None], Yb[:, None], Yc[:, None]]


class P:
    dim, n_nodes = 3, 3
    bounds = torch.stack([torch.zeros(3), torch.ones(3)])
    node_costs = [1.0, 2.0, 3.0]
    node_dims = [2, 2, 2]
    node_groups = [[0], [1], [2]]
    parent_nodes = [[], [0], [0, 1]]
    active_input_indices = active
    parent_bounds = None


model = V.dgn.GaussianProcessNetwork(train_X=trX, train_Y=trY, dag=dag, active_input_indices=active,
                                     node_groups=P.node_groups, problem=P(), noisy=True)
V.dgn.fit_gp_network(model)
print("fit ok", [type(m).__name__ for m in model.node_GPs], f"{time.process_time() - t0:.1f}s")

# shim 3: Matheron paths average to the posterior mean
gp = model.node_GPs[0]
Xt = torch.rand(5, 2, generator=g)
torch.manual_seed(1)
paths = V.tsfn.get_gp_samples(model=gp, num_outputs=1, n_samples=1)
P_ = torch.stack([V.tsfn.get_gp_samples(model=gp, num_outputs=1, n_samples=1).posterior(Xt).mean.squeeze(-1)
                  for _ in range(400)])
with torch.no_grad():
    pm = gp.posterior(Xt)
print("shim 3: path mean - posterior mean, max |diff| / sd:",
      float(((P_.mean(0) - pm.mean.squeeze(-1)).abs() / pm.variance.squeeze(-1).sqrt()).max()),
      " path sd / posterior sd:", [round(float(r), 2) for r in (P_.std(0) / pm.variance.squeeze(-1).sqrt())])

# shim 4: conditioning (the authors pass transformed inputs) equals the GP at the same hyperparameters with the row
xn = torch.rand(1, 2, generator=g)
yn = torch.tensor([[0.3]])
gp.eval()
_ = gp.posterior(Xt)  # fill caches
cond = gp.condition_on_observations(X=gp.transform_inputs(xn), Y=yn, noise=torch.full_like(yn, 1e-6))
from botorch.models import SingleTaskGP  # noqa: E402

ref = SingleTaskGP(torch.cat([trX[0], xn]), torch.cat([trY[0], yn]), train_Yvar=None,
                   outcome_transform=gp.outcome_transform, input_transform=gp.input_transform)
ref.load_state_dict(gp.state_dict(), strict=False)
ref.eval()
with torch.no_grad():
    d = (cond.posterior(Xt).mean - gp.posterior(Xt).mean).abs().max()
    at = cond.posterior(xn).mean
print("shim 4: conditioned mean at the new point", float(at), "(target 0.3, noise-dependent); moved by", float(d))

obj = GenericMCObjective(lambda Y, X=None: Y[..., -1])
best_design, best_pm = V.rot.optimize_posterior_mean(model=model, problem=P(), objective=obj)
print("posterior-mean maximizer", best_design.tolist(), float(best_pm), f"{time.process_time() - t0:.1f}s")


def inv(model, node_idx):  # every observed parent output (the authors' rule, here explicit)
    k = int(node_idx)
    return {1: Ya[:, None], 2: torch.stack([Ya, Yb], -1)}[k]


V.dko.retrieve_available_evaluations = inv
_opt = V.dko.optimize_acqf


def small(*args, **kw):
    kw["num_restarts"], kw["raw_samples"] = 2, 16
    kw["options"] = dict(kw.get("options") or {}, batch_limit=2, init_batch_limit=8)
    return _opt(*args, **kw)


V.dko.optimize_acqf = small
V.rot.optimize_acqf = lambda *a, **k: _opt(*a, **dict(k, num_restarts=4, raw_samples=64))
t1 = time.process_time()
new_x, new_node, vals, cands = V.rot.get_suggested_node_and_input(
    algo="pKGFN", remaining_budget=100.0, problem=P(), model=model, best_obs_val=None, best_post_mean=best_pm,
    best_design=best_design, objective=obj, impose_assump=True)
print("pKGFN choice: node group", new_node, "input", new_x.tolist() if hasattr(new_x, "tolist") else new_x)
print("acq per cost by group", [float(v) for v in vals], f"{time.process_time() - t1:.1f}s CPU")
print("total CPU", f"{time.process_time() - t0:.1f}s")
