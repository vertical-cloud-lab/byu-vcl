"""PR 606, step 1: which part of a fully Bayesian decision keeps memory: repeated NUTS fits, or repeated ensemble
acquisitions? NUTS at 128 warm-up, 128 samples, thinning 8 (calib606's FitFB). Prints glibc's bytes in use (mallinfo2) and resident memory after each repeat.
``python probe_leak606.py fit`` (fit_*.txt) or ``... acq`` (acq.txt; the first ``acq =`` line is a leftover and
assigns None). 23 inputs, 25 rows, random data; one thread. Results: each fit leaves about 14.5 MB more in use
whatever the settings; acquisitions leave nothing.
"""
import ctypes, gc, sys, time, warnings
import torch
warnings.filterwarnings("ignore")
torch.set_num_threads(1)
libc = ctypes.CDLL("libc.so.6")
class MI(ctypes.Structure):
    _fields_ = [(n, ctypes.c_size_t) for n in ("arena", "ordblks", "smblks", "hblks", "hblkhd", "usmblks", "fsmblks", "uordblks", "fordblks", "keepcost")]
libc.mallinfo2.restype = MI
def used():
    gc.collect()
    m = libc.mallinfo2()
    rss = int(open("/proc/self/statm").read().split()[1]) * 4096 / 2**20
    return round(m.uordblks / 2**20, 1), round(rss, 1)
from botorch.models import SingleTaskGP, ModelListGP
from botorch.models.fully_bayesian import FullyBayesianSingleTaskGP
from botorch.fit import fit_fully_bayesian_model_nuts
from botorch.acquisition.logei import qLogNoisyExpectedImprovement
from botorch.sampling import SobolQMCNormalSampler
from botorch.posteriors.fully_bayesian import MCMC_DIM
torch.manual_seed(0)
d, n = 23, 25
X = torch.rand(n, d, dtype=torch.double); Y = torch.randn(n, 1, dtype=torch.double)
what = sys.argv[1]
print("start", used(), flush=True)
if what == "fit":
    for i in range(5):
        m = FullyBayesianSingleTaskGP(X, Y)
        fit_fully_bayesian_model_nuts(m, warmup_steps=128, num_samples=128, thinning=8, disable_progbar=True)
        del m
        print("fit", i, used(), flush=True)
else:
    m = FullyBayesianSingleTaskGP(X, Y)
    fit_fully_bayesian_model_nuts(m, warmup_steps=64, num_samples=64, thinning=4, disable_progbar=True)
    others = [SingleTaskGP(X, torch.randn(n, 1, dtype=torch.double)) for _ in range(3)]
    for o in others:
        o.eval()
    ml = ModelListGP(m, *others)
    print("models", used(), flush=True)
    for i in range(6):
        acq = qLogNoisyExpectedImprovement(model=ml, X_baseline=X[:15], sampler=SobolQMCNormalSampler(torch.Size([128]), seed=i),
                                           objective=None, constraints=None, X_pending=X[15:18], prune_baseline=True,
                                           cache_root=True, incremental=True, marginalize_dim=MCMC_DIM) if False else None
        from botorch.acquisition.objective import GenericMCObjective
        obj = GenericMCObjective(lambda Z, X=None: Z[..., 0])
        acq = qLogNoisyExpectedImprovement(model=ml, X_baseline=X[:15], sampler=SobolQMCNormalSampler(torch.Size([128]), seed=i),
                                           objective=obj, X_pending=X[15:18], prune_baseline=True, cache_root=True,
                                           incremental=True, marginalize_dim=MCMC_DIM)
        with torch.no_grad():
            for j in range(200):
                acq(torch.rand(8, 1, d, dtype=torch.double))
        del acq
        print("acq", i, used(), flush=True)
