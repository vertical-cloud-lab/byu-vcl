"""Which linear algebra the default marginal likelihood uses above gpytorch's 800-row Cholesky limit: profile one
evaluation of BoTorch's loss closure on the checkpoint's print-node rows (first N rows) and list the solver calls."""
import os, sys, pickle, time, cProfile, pstats, io
sys.path.insert(0, "/home/runner/work/byu-vcl/byu-vcl/vertical-lab")
os.environ.setdefault("TWIN_PIN", "portable")
from twin import repro  # noqa
import numpy as np, torch
from twin.opt import gp as GP
d = pickle.load(open(sys.argv[1], "rb"))
n = int(sys.argv[2])
X, y = d["X"][:n], d["y"][:n]
ymean, ystd = float(y.mean()), float(y.std() + 1e-6)
Xt = torch.tensor(X, dtype=GP.DT); Yt = torch.tensor(((y - ymean) / ystd).reshape(-1, 1), dtype=GP.DT)
from botorch.models import SingleTaskGP
from gpytorch.mlls import ExactMarginalLogLikelihood
from botorch.optim.closures import get_loss_closure_with_grads
from botorch.optim.utils import get_parameters
m = SingleTaskGP(Xt, Yt); mll = ExactMarginalLogLikelihood(m.likelihood, m); mll.train()
cl = get_loss_closure_with_grads(mll, parameters=get_parameters(mll, requires_grad=True))
pr = cProfile.Profile(); t = time.time(); pr.enable(); loss, g = cl(); pr.disable()
print("n", n, "loss", float(loss), "s", round(time.time() - t, 2))
s = io.StringIO(); pstats.Stats(pr, stream=s).sort_stats("cumulative").print_stats("linear_cg|lanczos|cholesky|inv_quad_logdet|InvQuadLogdet|_solve|cholesky_solve|logdet|pivoted")
print("\n".join(l for l in s.getvalue().splitlines() if any(k in l for k in ("linear_cg", "lanczos", "cholesky", "inv_quad", "InvQuad", "pivoted", "logdet")))[:3000])
