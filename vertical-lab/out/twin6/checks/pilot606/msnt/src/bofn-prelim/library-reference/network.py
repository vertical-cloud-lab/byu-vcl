"""The alloy function network as a BoTorch `Model` (issue 655).

Custom code, because BoTorch has no function-network model: one `SingleTaskGP` per node
(BoTorch defaults, plus fixed 1e-6 noise for the noise-free observations, `Standardize`
outcomes and `Normalize` inputs, as in the BOFN and pKGFN authors' network models), and a
posterior that walks the DAG in topological order, feeding each node the sampled outputs of
its parents (Astudillo & Frazier 2021). Everything downstream of it (samplers, MC
objective, `qLogExpectedImprovement`, `optimize_acqf`) is BoTorch's own.

The node layout and the per-node training data are the stored benchmark's
(`bofn_alloy.SPEC`, `Data.obs`), so this model sees exactly the data the hand-written
`Network` sees; only the GP scaling and fitting differ.
"""

from __future__ import annotations

import torch
from botorch.fit import fit_gpytorch_mll
from botorch.models import SingleTaskGP
from botorch.models.model import Model
from botorch.models.transforms.input import Normalize
from botorch.models.transforms.outcome import Standardize
from botorch.posteriors import Posterior
from gpytorch.mlls import ExactMarginalLogLikelihood

import common  # noqa: F401  (puts ../ on sys.path)
from bofn_alloy import LAMBDA, ORDER, SPEC, burden

NODE = {n: i for i, n in enumerate(ORDER)}
FIT_LOG = {"calls": 0, "failures": 0}


def fit_node(X, y):
    Y = y.unsqueeze(-1)
    gp = SingleTaskGP(
        X, Y, train_Yvar=torch.full_like(Y, 1e-6),
        outcome_transform=Standardize(m=1), input_transform=Normalize(d=X.shape[-1]),
    )
    FIT_LOG["calls"] += 1
    try:
        fit_gpytorch_mll(ExactMarginalLogLikelihood(gp.likelihood, gp))
    except Exception:
        FIT_LOG["failures"] += 1
    gp.eval()
    return gp


class NetworkPosterior(Posterior):
    def __init__(self, net: "GPNetwork", X: torch.Tensor):
        self.net, self.X = net, X

    @property
    def device(self):
        return self.X.device

    @property
    def dtype(self):
        return self.X.dtype

    @property
    def base_sample_shape(self) -> torch.Size:
        return self.X.shape[:-1] + torch.Size([len(ORDER)])  # batch x q x n_nodes

    @property
    def batch_range(self):
        return (0, -2)

    def _extended_shape(self, sample_shape=torch.Size()):
        return sample_shape + self.base_sample_shape

    def rsample(self, sample_shape=torch.Size()):
        return self.rsample_from_base_samples(sample_shape, torch.randn(sample_shape + self.base_sample_shape, dtype=self.dtype))

    def rsample_from_base_samples(self, sample_shape, base_samples):
        S = sample_shape
        X = self.X
        vals = {}
        for k, n in enumerate(ORDER):
            dims, parents = SPEC[n]
            gp = self.net.gps[n]
            # single-output GPyTorch posteriors take base samples without the output dim
            eps = base_samples[..., k]  # S x batch x q
            if not parents:
                post = gp.posterior(X[..., dims])
                vals[n] = post.rsample_from_base_samples(S, eps)[..., 0]
            else:
                par = torch.stack([vals[p] for p in parents], -1)  # S x batch x q x n_par
                if dims:
                    xd = X[..., dims].expand(*par.shape[:-1], len(dims))
                    inp = torch.cat([xd, par], -1)
                else:
                    inp = par
                post = gp.posterior(inp)  # batch S x batch, q x 1
                vals[n] = post.rsample_from_base_samples(torch.Size([1]), eps.unsqueeze(0))[0, ..., 0]
        return torch.stack([vals[n] for n in ORDER], -1)


class GPNetwork(Model):
    def __init__(self, data, gps=None):
        super().__init__()
        self.gps = gps if gps is not None else {n: fit_node(*data.tensors(n)) for n in ORDER}
        self._modules_list = torch.nn.ModuleList(self.gps.values())

    def refit(self, data, names):
        for n in names:
            self.gps[n] = fit_node(*data.tensors(n))
        self._modules_list = torch.nn.ModuleList(self.gps.values())

    @property
    def num_outputs(self):
        return 1

    @property
    def batch_shape(self):
        return torch.Size([])

    def posterior(self, X, output_indices=None, observation_noise=False, posterior_transform=None, **kwargs):
        return NetworkPosterior(self, X)

    def state(self):
        return {n: {k: v.detach().clone() for k, v in gp.state_dict().items()} for n, gp in self.gps.items()}


def objective_fn(Y, X):
    """True-objective form: strength minus the known critical-mineral burden of the composition."""
    return Y[..., NODE["U"]] - LAMBDA * burden(X)
