"""Optimized acquisition functions for the bofn-prelim alloy network (issue 651).

The stored planners (`policies.py`) score fixed candidate lists. Here every
acquisition is maximized over the continuous design space with multi-start
L-BFGS-B on exact autograd gradients, and the discrete choices (which powder lot
to reprint, which build to test, which simulated alloy to atomize) are enumerated,
with the continuous settings optimized for each.

The model is untouched: the same `bofn_alloy.Network` of `TinyGP` node GPs, the
same Monte Carlo propagation through the DAG and the same knowledge-gradient
estimator (Gauss-Hermite fantasies, a 2^3 product rule for CALPHAD's three outputs,
current value from the same fantasy-averaged estimator, so KG >= 0). What changes:

* base samples are common random numbers: one draw per node per iteration, shared
  by every candidate, so candidates are compared on the same draws;
* the posterior-mean maximizer (the incumbent) is found by L-BFGS-B from 20 starts
  chosen among 1,024 Sobol points plus every printed design (as in the reference
  `optimize_posterior_mean`);
* KG's inner maximization is continuous, one-shot style (Balandat et al. 2020):
  each fantasy's maximizer is a decision variable optimized jointly with the
  candidate, warm-started from the best point of a reference-style discrete set
  (incumbent, other local maxima of the posterior mean, local points within radius
  0.2 of the incumbent, printed designs, and the candidate's own design).
"""

from __future__ import annotations

import math
import time

import numpy as np
import torch
from scipy.optimize import minimize

from bofn_alloy import COMP, GROUPS, IA, IPV, LAMBDA, ORDER, SPEC, D, burden

NC = len(COMP)
OPT_LOG = {"lbfgs_calls": 0, "fun_evals": 0, "seconds": 0.0}


# --------------------------------------------------------------------------- base samples
def crn_eps(S, seed):
    """One standard-normal draw per node (common random numbers for every candidate)."""
    g = torch.Generator().manual_seed(seed)
    return {n: torch.randn(S, generator=g) for n in SPEC}


def sobol(n, d, seed):
    eng = torch.quasirandom.SobolEngine(d, scramble=True, seed=seed)
    return eng.draw(n).double()


# --------------------------------------------------------------------------- network evaluation
def nu(net, X, eps):
    """Network posterior mean of the objective at designs X [..., D] -> [...]."""
    vals = {}
    for n in ORDER:
        gp = net.gp[n]
        dims, parents = SPEC[n]
        if parents:
            S = eps[n].shape[-1]
            lead = X.shape[:-1]
            parts = [X[..., dims].unsqueeze(-2).expand(*lead, S, len(dims))] if dims else []
            parts += [vals[p].expand(*lead, S).unsqueeze(-1) for p in parents]
            inp = torch.cat(parts, -1)
        else:
            inp = X[..., dims].unsqueeze(-2)
        m, v = gp.post_std(inp)
        vals[n] = (m + v.sqrt() * eps[n]) * gp.ys + gp.ym
    return vals["U"] - LAMBDA * burden(X).unsqueeze(-1)


def nu_mean(net, X, eps):
    return nu(net, X, eps).mean(-1)


def net_ei(net, X, eps, best):
    """Network expected improvement over `best` (sample average, CRN)."""
    return (nu(net, X, eps) - best).clamp_min(0).mean(-1)


def nu_fantasy(net, group, Z, X, eps, w):
    """Posterior mean of the objective after a fantasy observation of `group`.

    Z [B, dz]: input of the fantasized node(s) (gradients flow through it);
    X [B, J, M, D]: inner designs; w [J, r]: fantasy scores, one column per node
    of the group. Returns [B, J, M]. The update is the closed-form rank-one GP
    conditioning used by `bofn_alloy.Network.kg`.
    """
    nodes = GROUPS[group]
    B, J, M, _ = X.shape
    vals = {}
    for n in ORDER:
        gp = net.gp[n]
        dims, parents = SPEC[n]
        if parents:
            S = eps[n].shape[-1]
            parts = [X[..., dims].unsqueeze(-2).expand(B, J, M, S, len(dims))] if dims else []
            parts += [vals[p].expand(B, J, M, S).unsqueeze(-1) for p in parents]
            inp = torch.cat(parts, -1)
        else:
            inp = X[..., dims].unsqueeze(-2)  # [B, J, M, 1, 4]
        if n in nodes:
            r = nodes.index(n)
            mu, var, VU = gp.post_std(inp, return_V=True)
            _, vz, VZ = gp.post_std(Z, return_V=True)  # [B], [B, n]
            Zs = (Z / gp.ls).view(B, 1, 1, 1, -1)
            kz = torch.exp(-0.5 * ((inp / gp.ls - Zs) ** 2).sum(-1))
            cov = kz - (VU * VZ.view(B, 1, 1, 1, -1)).sum(-1)
            c = cov / (vz + gp.noise).sqrt().view(B, 1, 1, 1)
            mu = mu + c * w[:, r].view(1, J, 1, 1)
            var = (var - c * c).clamp_min(1e-12)
        else:
            mu, var = gp.post_std(inp)
        vals[n] = (mu + var.sqrt() * eps[n]) * gp.ys + gp.ym
    obj = vals["U"] - LAMBDA * burden(X).unsqueeze(-1)
    return obj.mean(-1)


def nu_fantasy_pool(net, group, Z, pool, eps, w, chunk=4):
    """nu_fantasy on a per-candidate pool [B, M, D] shared by all fantasies -> [B, J, M] (no grad)."""
    J = w.shape[0]
    out = []
    with torch.no_grad():
        for i in range(0, Z.shape[0], chunk):
            P = pool[i : i + chunk]
            out.append(nu_fantasy(net, group, Z[i : i + chunk], P.unsqueeze(1).expand(P.shape[0], J, -1, -1), eps, w))
    return torch.cat(out)


# --------------------------------------------------------------------------- optimizer
def maximize(fun, x0, maxiter=200, lb=0.0, ub=1.0):
    """Batched multi-start L-BFGS-B (scipy) on exact autograd gradients.

    fun maps X [B, k] to values [B] (to maximize); the B problems are independent
    and stacked into one bounded problem, as BoTorch's `gen_candidates_scipy` does.
    Each problem keeps the better of its start and its end point.
    """
    t0 = time.time()
    shape = x0.shape
    x0 = x0.detach().clamp(lb, ub)
    n_eval = [0]

    def f(z):
        X = torch.from_numpy(z).view(shape).clone().requires_grad_(True)
        v = fun(X)
        loss = -v.sum()
        (g,) = torch.autograd.grad(loss, X)
        n_eval[0] += 1
        g = torch.nan_to_num(g, nan=0.0, posinf=0.0, neginf=0.0)
        return float(loss), g.reshape(-1).numpy().astype(np.float64)

    res = minimize(
        f, x0.reshape(-1).numpy().astype(np.float64), jac=True, method="L-BFGS-B",
        bounds=[(lb, ub)] * x0.numel(), options={"maxiter": maxiter},
    )
    X1 = torch.from_numpy(res.x).view(shape).clamp(lb, ub)
    with torch.no_grad():
        v0, v1 = fun(x0), fun(X1)
    keep = v1 >= v0
    X = torch.where(keep.view(-1, *([1] * (len(shape) - 1))), X1, x0)
    v = torch.where(keep, v1, v0)
    OPT_LOG["lbfgs_calls"] += 1
    OPT_LOG["fun_evals"] += n_eval[0]
    OPT_LOG["seconds"] += time.time() - t0
    return X, v, {"nit": int(res.nit), "nfev": n_eval[0], "improved": float(keep.double().mean())}


def pick_starts(scores, k):
    """Indices of up to k starting points: the best ones, as BoTorch's initializer
    does when acquisition values are sharply peaked."""
    k = min(k, scores.numel())
    return scores.topk(k).indices


def distinct(X, v, tol=1e-3, k=10):
    """Up to k distinct points of X ranked by v (the local maxima found)."""
    order = v.argsort(descending=True)
    out = []
    for i in order.tolist():
        if all(float((X[i] - X[j]).abs().max()) > tol for j in out):
            out.append(i)
        if len(out) == k:
            break
    return X[out], v[out]


# --------------------------------------------------------------------------- incumbent
def posterior_max(net, d, eps, seed, n_raw=1024, n_restarts=20, extra=None):
    """Maximize the network posterior mean over [0, 1]^7 (reference
    `optimize_posterior_mean`: 20 restarts chosen from 1,024 raw samples), with every
    printed design also tried as a start. Returns x*, nu*, distinct local maxima."""
    from bofn_alloy import design_of_build

    pool = [sobol(n_raw, D, seed)]
    if d.builds:
        pool.append(torch.stack([design_of_build(d, j) for j in range(len(d.builds))]))
    if extra is not None:
        pool.append(extra)
    P = torch.cat(pool)
    with torch.no_grad():
        v = torch.cat([nu_mean(net, P[i : i + 512], eps) for i in range(0, P.shape[0], 512)])
    idx = pick_starts(v, n_restarts)
    nb = len(d.builds)
    starts = torch.cat([P[idx], P[n_raw : n_raw + nb][v[n_raw : n_raw + nb].topk(min(5, nb)).indices]]) if nb else P[idx]
    X, val, info = maximize(lambda X: nu_mean(net, X, eps), starts)
    Xd, vd = distinct(X, val, k=10)
    return Xd[0], float(vd[0]), Xd, vd, info


def local_ball(x, n, radius, gen):
    """n points uniform in a ball of `radius` around x, clipped to the box
    (reference `generate_X_fantasies_candidates_RaLo`)."""
    dirs = torch.randn(n, D, generator=gen)
    dirs = dirs / dirs.norm(dim=1, keepdim=True)
    rad = torch.rand(n, 1, generator=gen) ** (1 / D)
    return (x + radius * dirs * rad).clamp(0, 1)


# --------------------------------------------------------------------------- knowledge gradient
class Family:
    """A set of candidate purchases that fantasize the same node group.

    item: list of per-item constants (lot, composition, build...).
    k: number of continuous settings theta in [0, 1]^k (0 for tensile tests).
    z_of(theta [B, k], items [B]) -> node input Z [B, dz]
    x_of(theta, items, xstar) -> the candidate's own design [B, D] (inner warm start)
    cost: per-item cost; action: label executed if this family wins.
    """

    def __init__(self, name, group, items, k, z_of, x_of, cost, n_raw, n_restarts, action):
        self.name, self.group, self.items, self.k = name, group, items, k
        self.z_of, self.x_of, self.cost = z_of, x_of, cost
        self.n_raw, self.n_restarts, self.action = n_raw, n_restarts, action


def kg_optimize(net, fams, eps, quad, shared, xstar, ei_best, seed, maxiter=200, chunk=24):
    """One-shot KG for every family, items enumerated, settings optimized.

    quad: {group: (w [J, r], weights [J])}; shared: inner warm-start set [M, D].
    Returns a list of dicts per (family, item) with the optimized theta, KG and cost.
    """
    out = []
    probs = []  # (family, item index, theta0)
    for fi, F in enumerate(fams):
        if not F.items:
            continue
        if F.k == 0:
            for ii in range(len(F.items)):
                probs.append((fi, ii, torch.zeros(0)))
            continue
        raw = sobol(F.n_raw, F.k, seed + 17 * fi)
        for ii in range(len(F.items)):
            items = [F.items[ii]] * F.n_raw
            with torch.no_grad():
                xs = F.x_of(raw, items, xstar)
                sc = net_ei(net, xs, eps, ei_best) + 1e-6 * nu_mean(net, xs, eps)
            for j in pick_starts(sc, F.n_restarts).tolist():
                probs.append((fi, ii, raw[j]))
    if not probs:
        return out
    # group problems by family (same theta size, same quadrature) and optimize
    by_f = {}
    for p in probs:
        by_f.setdefault(p[0], []).append(p)
    for fi, plist in by_f.items():
        F = fams[fi]
        w, ww = quad[F.group]
        J = w.shape[0]
        for c0 in range(0, len(plist), chunk):
            pl = plist[c0 : c0 + chunk]
            B = len(pl)
            items = [F.items[p[1]] for p in pl]
            th0 = torch.stack([p[2] for p in pl]) if F.k else torch.zeros(B, 0)
            # warm start of the inner maximizers: best point of the discrete set per fantasy
            with torch.no_grad():
                Z0 = F.z_of(th0, items)
                own0 = F.x_of(th0, items, xstar)
                pool = torch.cat([shared.unsqueeze(0).expand(B, -1, -1), own0.unsqueeze(1)], 1)  # [B, M+1, D]
                v = nu_fantasy_pool(net, F.group, Z0, pool, eps, w)  # [B, J, M+1]
                xin0 = torch.gather(pool.unsqueeze(1).expand(B, J, -1, -1), 2, v.argmax(-1)[..., None, None].expand(B, J, 1, D)).squeeze(2)
            k = F.k

            def obj(V):
                th, xin = V[:, :k], V[:, k:].view(B, J, 1, D)
                Z = F.z_of(th, items)
                return (nu_fantasy(net, F.group, Z, xin, eps, w).squeeze(-1) * ww).sum(-1)

            V0 = torch.cat([th0, xin0.reshape(B, -1)], -1)
            V, _, info = maximize(obj, V0, maxiter=maxiter)
            th, xin = V[:, :k], V[:, k:].view(B, J, D)
            # final value: inner max over the optimized maximizers and the discrete
            # set; current value from the same fantasy-averaged estimator (KG >= 0)
            with torch.no_grad():
                Z = F.z_of(th, items)
                own = F.x_of(th, items, xstar)
                pool = torch.cat([shared.unsqueeze(0).expand(B, -1, -1), own.unsqueeze(1), xin], 1)
                v = nu_fantasy_pool(net, F.group, Z, pool, eps, w)
                first = (v.max(-1).values * ww).sum(-1)
                base = (v * ww.view(1, J, 1)).sum(1).max(-1).values
                kg = (first - base).clamp_min(0)
                # how much the continuous inner max added over the discrete set alone
                Ms = shared.shape[0] + 1
                first_disc = (v[..., :Ms].max(-1).values * ww).sum(-1)
            for b, p in enumerate(pl):
                out.append({
                    "family": F.name, "group": F.group, "item": p[1], "theta": th[b].clone(),
                    "z": Z[b].clone(), "kg": float(kg[b]), "kg_disc_inner": float((first_disc[b] - base[b]).clamp_min(0)),
                    "cost": float(F.cost(F.items[p[1]])), "own": own[b].clone(), "action": F.action, "opt": info,
                })
    return out


def best_per_item(rows):
    best = {}
    for r in rows:
        key = (r["family"], r["item"])
        if key not in best or r["kg"] > best[key]["kg"]:
            best[key] = r
    return list(best.values())


def gauss_hermite(k):
    t, w = np.polynomial.hermite_e.hermegauss(k)
    return torch.tensor(t), torch.tensor(w / w.sum())
