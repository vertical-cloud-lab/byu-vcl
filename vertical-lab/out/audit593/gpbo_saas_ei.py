"""SAASBO's acquisition: GPBO3.propose computes EI from the SAAS mixture's mean and variance (TinySAAS.predict,
a moment-matched Gaussian). SAASBO (Eriksson & Jankowiak 2021) and BoTorch average the acquisition over the
hyperparameter draws. This compares the two on the same fitted SaasNode, pool and cost."""
import os, sys, time
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("TWIN_SAAS_NUTS", "256,128,8")       # 16 draws, shorter warm-up than BoTorch's 512 (speed)
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[2]))
import numpy as np, torch
torch.set_num_threads(1)
from scipy.stats import norm
from twin import oracle
from twin.opt import saas6 as S, policies3 as P3

def ei(mu, sd, best):
    z = (mu - best) / np.maximum(sd, 1e-9)
    return np.maximum((mu - best) * norm.cdf(z) + sd * norm.pdf(z), 1e-12)

def run(key, n, seed):
    t0 = time.time()
    X, y, _ = S.bench_data(key, n, seed)
    pol = P3.GPBO3(key, seed); sp = pol.space
    camp = oracle._camp(key); v = dict(estimate=camp.estimate, crucible_cm3=225)
    nd = S.SaasNode(seed=seed); nd.fit(X, y)
    g = S.TinySAAS(nd)
    cands = sp.sample(192, seed=1000 + seed, kind="sobol")
    for i in np.argsort(-y)[:6]:
        base = sp.decode(X[i])
        for _ in range(32):
            d = pol.perturb_design(base)
            if d is not None:
                cands.append(d)
    Xc = np.array([sp.encode(d) for d in cands])
    cost = np.array([pol.cost_new(v, d) for d in cands])
    best = y.max()
    mu, sd = g.predict(Xc)                                   # what the code uses
    e_mm = ei(mu, sd, best)
    with torch.no_grad():                                    # per-draw posteriors (BoTorch's ensemble)
        post = nd.model.posterior(torch.as_tensor(Xc, dtype=torch.double))
        mus = post.mean.squeeze(-1).numpy() * nd.ystd + nd.ymean          # (S, M)
        sds = np.sqrt(np.clip(post.variance.squeeze(-1).numpy(), 1e-12, None)) * nd.ystd
    e_avg = np.mean([ei(mus[s], sds[s], best) for s in range(mus.shape[0])], axis=0)
    a, b = e_mm / cost, e_avg / cost
    ja, jb = int(np.argmax(a)), int(np.argmax(b))
    top3a, top3b = set(np.argsort(-a)[:3]), set(np.argsort(-b)[:3])
    rel = np.abs(e_mm - e_avg) / np.maximum(e_avg, 1e-12)
    rng = np.random.default_rng(7)
    tu = lambda j: float(np.mean([oracle.true_utility(camp, cands[j], [dict()], rng)[0] for _ in range(6)]))
    from scipy.stats import spearmanr
    print(f"{key} n={n} seed={seed}: draws {mus.shape[0]}, median |EI_mm-EI_avg|/EI_avg {np.median(rel):.2f}, "
          f"max {rel.max():.1f}; Spearman {spearmanr(a, b)[0]:.3f}; first pick differs: {ja != jb}; "
          f"top-3 overlap {len(top3a & top3b)}/3; true u of first pick mm/avg {tu(ja):.3f}/{tu(jb):.3f}; {time.time()-t0:.0f}s",
          flush=True)

for key, n in (("flaime_al", 40), ("onr_cu", 40), ("flaime_al", 100), ("onr_cu", 100)):
    for seed in (0, 1, 2):
        run(key, n, seed)
