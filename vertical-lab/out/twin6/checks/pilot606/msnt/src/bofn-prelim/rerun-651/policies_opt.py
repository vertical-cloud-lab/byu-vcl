"""Planners with optimized acquisition functions (issue 651), beside `policies.py`.

Same truth, network, GPs, costs, starting data, seeds, budget and scoring as the
stored planners; only the search for the next purchase changes. Each kind keeps
the acquisition function of its stored counterpart:

  pkgfn        KG per dollar for CALPHAD (any composition), atomize (simulated alloys),
               print (existing lots), tensile (untested builds); EI-per-dollar fallback
  pkgfn_free   pkgfn, plus atomizing any alloy (CALPHAD auto-run, outputs at GP means)
               and the atomize-and-print lookahead valued by the print's KG
  eifn_reuse   network EI per dollar over new designs and reprints of existing lots
  eifn         network EI, full pipeline
  ei           single-GP EI, full pipeline
  tiered       256-composition CALPHAD screen, then GP EI over the four shortlisted
               alloys' process settings, reusing lots
  tiered_naive the same screen, a new lot every time
  random       unchanged (no acquisition), run with the stored code

Search: multi-start L-BFGS-B on exact gradients over the continuous settings
(10 restarts per continuous dimension from 100 raw samples per dimension, as the
reference BOFN/pKGFN code uses, unless stated), with existing lots, builds and
simulated alloys enumerated. The stored code's own best candidate is always added
as one more starting point for the EI-type planners, so the new pick can never
score lower on the same model than the old one would have.
"""

from __future__ import annotations

import json
import os
import time
from pathlib import Path

import torch

import bofn_alloy
import netacq as NA
import policies as OLD
from bofn_alloy import COMP, COSTS, D, GROUPS, IA, IPV, LAMBDA, AlloyTruth, Network, TinyGP, burden, design_of_build
from policies import N_CALPHAD0, Recorder, calphad_shortlist, initial_data

NC = len(COMP)
S_EI = 64  # base samples for network EI, as in the stored planners
S_KG = {"pkgfn": int(os.environ.get("BOFN_SACQ_PKGFN", 64)), "pkgfn_free": int(os.environ.get("BOFN_SACQ_FREE", 32))}
MAXITER = int(os.environ.get("OPT_MAXITER", 200))
CKPT_EVERY = 5
CLAIMS = Path(__file__).resolve().parent / "ckpt" / "claims"


def gate(kind, kappa, seed):
    """Let several runner pools share one queue without changing any result.

    A cell (kind, kappa, seed) is claimed by creating ckpt/claims/k<kappa>_<kind>_s<seed>
    exclusively. If another process holds the claim, or ckpt/claims/deadlines.json
    ({kind or "*": unix time}) says no new cell of this kind may start any more (so no
    run is left half-done at the time limit), this process idles without using CPU
    and is stopped from outside. run_queue.py claims its cells itself (BOFN_QUEUE=1)."""
    if os.environ.get("BOFN_QUEUE"):
        return
    CLAIMS.mkdir(parents=True, exist_ok=True)
    try:
        dl = json.loads((CLAIMS / "deadlines.json").read_text())
        late = time.time() > float(dl.get(kind, dl.get("*", float("inf"))))
    except (OSError, ValueError):
        late = False
    if not late:
        try:
            fd = os.open(CLAIMS / f"k{kappa:g}_{kind}_s{seed}", os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            os.write(fd, f"{os.getpid()} {time.strftime('%H:%M:%S')}\n".encode())
            os.close(fd)
            return
        except FileExistsError:
            pass
    while True:
        time.sleep(600)


# --------------------------------------------------------------------------- helpers
def select_starts(X, vals, n, seed):
    """Half the starts are the best raw points, half are Boltzmann-sampled
    (BoTorch's `initialize_q_batch`), under a fixed generator."""
    from botorch.optim.initializers import initialize_q_batch

    n = min(n, X.shape[0])
    top = vals.topk((n + 1) // 2).indices
    rest = torch.ones(X.shape[0], dtype=torch.bool)
    rest[top] = False
    Xr, vr = X[rest], vals[rest]
    k = n - top.numel()
    if k <= 0 or Xr.shape[0] == 0:
        return X[top]
    with torch.random.fork_rng():
        torch.manual_seed(seed)
        if k >= Xr.shape[0]:
            Xb = Xr
        else:
            import warnings

            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                Xb, _ = initialize_q_batch(Xr.unsqueeze(1), vr, k)
            Xb = Xb.squeeze(1)
    return torch.cat([X[top], Xb])


def log_ei(gp, P, best):
    """log EI of the single-output GP (BoTorch's numerically stable form)."""
    from botorch.acquisition.analytic import _log_ei_helper

    m, v = gp.post_std(P)
    mu, sd = m * gp.ys + gp.ym, v.sqrt() * gp.ys
    return sd.log() + _log_ei_helper((mu - best) / sd)


def optimize_over(fun, k, n_restarts, n_raw, seed, extra=None):
    """Maximize fun(theta [B, k]) over [0, 1]^k from Sobol raw samples."""
    raw = NA.sobol(n_raw, k, seed)
    if extra is not None:
        raw = torch.cat([raw, extra])
    with torch.no_grad():
        v = torch.cat([fun(raw[i : i + 1024]) for i in range(0, raw.shape[0], 1024)])
    starts = select_starts(raw, v, n_restarts, seed)
    if extra is not None:  # always start from the supplied points too
        starts = torch.cat([starts, extra])
    X, val, info = NA.maximize(fun, starts, maxiter=MAXITER)
    j = int(val.argmax())
    return X[j], float(val[j]), {"raw_best": float(v.max()), **info}


def save_ckpt(path, d, net, it):
    path.parent.mkdir(parents=True, exist_ok=True)
    state = {
        "it": it,
        "obs": {n: (torch.stack(X) if X else None, torch.tensor(y)) for n, (X, y) in d.obs.items()},
        "calphad": {k: v for k, v in d.calphad.items()},
        "lots": [{"c": L["c"], "a": L["a"], "q": L["q"]} for L in d.lots],
        "builds": [dict(B) for B in d.builds],
        "full": [(x, v) for x, v in d.full],
        "spent": d.spent,
        "log": list(d.log),
        "gp": {n: {"ls": g.ls, "const": g.const, "ym": g.ym, "ys": g.ys} for n, g in net.gp.items()},
    }
    torch.save(state, path)


def load_ckpt(path):
    """Rebuild Data and Network from a checkpoint (the GPs are refit, which is
    deterministic, and checked against the stored hyperparameters)."""
    st = torch.load(path, weights_only=False)
    d = bofn_alloy.Data()
    for n, (X, y) in st["obs"].items():
        d.obs[n] = ([x for x in X] if X is not None else [], [float(v) for v in y])
    d.calphad = st["calphad"]
    d.lots = st["lots"]
    d.builds = st["builds"]
    d.full = st["full"]
    d.spent = st["spent"]
    d.log = st["log"]
    net = Network(d)
    dev = max(float((net.gp[n].ls - st["gp"][n]["ls"]).abs().max()) for n in net.gp)
    return d, net, st, dev


class TinyGPNoFloor(TinyGP):
    """TinyGP with the output scale set to the observed spread (as BoTorch's Standardize
    does), without the 0.25 floor meant for node outputs on [0, 1]. Used only by the
    `*_nofloor` variants, to show separately what the floor does to GP-EI once EI is
    actually maximized. Same code as `bofn_alloy.TinyGP.__init__` otherwise."""

    def __init__(self, X, y, noise=1e-6):
        from botorch.fit import fit_gpytorch_mll
        from botorch.models import SingleTaskGP
        from gpytorch.mlls import ExactMarginalLogLikelihood

        n, d = X.shape
        self.X, self.y = X, y
        self.ym = y.mean()
        self.ys = y.std().clamp_min(1e-6) if n > 1 else torch.tensor(0.25)
        Y = ((y - self.ym) / self.ys).unsqueeze(-1)
        model = SingleTaskGP(X, Y, train_Yvar=torch.full_like(Y, noise), outcome_transform=None)
        bofn_alloy.FIT_LOG["calls"] += 1
        try:
            fit_gpytorch_mll(ExactMarginalLogLikelihood(model.likelihood, model))
        except Exception:
            bofn_alloy.FIT_LOG["failures"] += 1
        self.ls = model.covar_module.lengthscale.detach().reshape(-1)
        self.const = model.mean_module.constant.detach().reshape(())
        self.noise = noise
        self.Xs = X / self.ls
        K = self._k(self.Xs, self.Xs) + (noise + 1e-8) * torch.eye(n)
        L = torch.linalg.cholesky(K)
        self.Linv = torch.linalg.solve_triangular(L, torch.eye(n), upper=False)
        self.alpha = self.Linv.T @ (self.Linv @ (Y.squeeze(-1) - self.const))


# --------------------------------------------------------------------------- full-evaluation planners
def run_full_opt(kind, truth, seed, budget, log):
    nofloor = kind.endswith("_nofloor")
    kind = kind.replace("_nofloor", "")
    GP = TinyGPNoFloor if nofloor else TinyGP
    d, lab = initial_data(truth, seed)
    rec = Recorder(truth, d)
    net = Network(d)
    rec(net, 0, "init")
    g = torch.Generator().manual_seed(3000 + seed)  # the stored planners' local-move generator
    it = 0
    if kind.startswith("tiered"):
        shortlist = calphad_shortlist(d, lab, seed)
        net = Network(d)
        it += 1
        rec(net, it, "C-screen")
    reuse = kind in ("tiered", "eifn_reuse")
    cheapest = COSTS["L"] + COSTS["T"] if reuse else COSTS["A"] + COSTS["L"] + COSTS["T"] + COSTS["C"]
    while d.spent + cheapest <= budget:
        it += 1
        t0 = time.time()
        X = torch.stack([x for x, _ in d.full])
        y = torch.tensor([v for _, v in d.full])
        best = float(y.max())
        left = budget - d.spent
        entry = {"it": it, "spent_before": d.spent}
        if kind in ("eifn", "eifn_reuse"):
            eps = NA.crn_eps(S_EI, 7_000_000 + 1000 * seed + it)
            xstar, nustar, *_ = NA.posterior_max(net, d, eps, seed=9000 + it + 50 * seed)
            # the stored planner's own pick, as one more start
            Pold = torch.cat([OLD.sobol(1024, D, seed=it + 50 * seed), OLD.local_perturb(X, 16, 0.05, g)])
            with torch.no_grad():
                eold = NA.net_ei(net, Pold, eps, best)
            x_old = Pold[eold.argmax()]
            f_new = lambda Z: NA.net_ei(net, Z, eps, best)
            xn, en, info = optimize_over(f_new, D, 10 * D, 100 * D, seed=10_000 * seed + it, extra=torch.stack([xstar, x_old] + [x for x in X]))
            options = [("full", -1, xn, en, COSTS["C"] + COSTS["A"] + COSTS["L"] + COSTS["T"])]
            entry.update(x_star=xstar.tolist(), nu_star=nustar, ei_new_design=en, ei_old_list=float(eold.max()), opt_new=info)
            if kind == "eifn_reuse":
                lot_log = []
                for i, L in enumerate(d.lots):
                    def f_lot(th, L=L):
                        Z = torch.cat([L["c"].expand(th.shape[0], NC), torch.full((th.shape[0], 1), L["a"]), th], -1)
                        return NA.net_ei(net, Z, eps, best)

                    pv_old = OLD.sobol(64, 2, seed=it + 50 * seed + i)
                    with torch.no_grad():
                        e_old = f_lot(pv_old)
                    th, e, inf = optimize_over(f_lot, 2, 20, 200, seed=10_000 * seed + 100 * it + i, extra=pv_old[e_old.argmax()].unsqueeze(0))
                    xl = torch.cat([L["c"], torch.tensor([L["a"]]), th])
                    options.append(("reuse", i, xl, e, COSTS["L"] + COSTS["T"]))
                    lot_log.append({"lot": i, "ei": e, "ei_old_list": float(e_old.max()), "pv": th.tolist()})
                entry["lots"] = lot_log
            options = [o for o in options if o[4] <= left]
            if not options:
                break
            kindc, lot, x, e, cst = max(options, key=lambda o: o[3] / o[4])
            entry.update(choice=kindc, lot=lot, x=x.tolist(), ei=e, ei_per_k=1000 * e / cst)
            if kindc == "reuse":
                lab.tensile(lab.print_(lot, x[IPV]))
            else:
                lab.full_eval(x)
        elif kind in ("ei", "tiered_naive"):
            gp = GP(X, y)
            if kind == "ei":
                Pold = torch.cat([OLD.sobol(2048, D, seed=it + 50 * seed), OLD.local_perturb(X[y.topk(min(5, len(y))).indices], 64, 0.05, g)])
                eold = OLD.expected_improvement(gp, Pold, y.max())
                x_old = Pold[eold.argmax()]
                f = lambda Z: log_ei(gp, Z, y.max())
                x, le, info = optimize_over(f, D, 10 * D, 100 * D, seed=10_000 * seed + it, extra=torch.cat([x_old.unsqueeze(0), X]))
                entry.update(ei=float(le), ei_old_list=float(eold.max().log()), opt=info, log_scale=True)
            else:
                apv = OLD.sobol(256, 3, seed=it + 50 * seed)
                best_c = []
                for ci, c in enumerate(shortlist):
                    f = lambda th, c=c: log_ei(gp, torch.cat([c.expand(th.shape[0], NC), th], -1), y.max())
                    with torch.no_grad():
                        lo = f(apv)
                    th, le, info = optimize_over(f, 3, 30, 300, seed=10_000 * seed + 100 * it + ci, extra=apv[lo.argmax()].unsqueeze(0))
                    best_c.append((le, torch.cat([c, th]), float(lo.max())))
                le, x, lo = max(best_c, key=lambda t: t[0])
                entry.update(ei=float(le), ei_old_list=max(t[2] for t in best_c), log_scale=True)
            entry.update(choice="full", x=x.tolist())
            lab.full_eval(x)
        elif kind == "tiered":
            gp = GP(X, y)
            options = []
            for ci, c in enumerate(shortlist):
                for i, L in enumerate(d.lots):
                    if torch.allclose(L["c"], c):
                        f = lambda th, L=L: log_ei(gp, torch.cat([L["c"].expand(th.shape[0], NC), torch.full((th.shape[0], 1), L["a"]), th], -1), y.max())
                        pv = OLD.sobol(64, 2, seed=it + 50 * seed + i)
                        with torch.no_grad():
                            lo = f(pv)
                        th, le, _ = optimize_over(f, 2, 20, 200, seed=10_000 * seed + 100 * it + i, extra=pv[lo.argmax()].unsqueeze(0))
                        options.append(("reuse", i, torch.cat([c, torch.tensor([L["a"]]), th]), le, COSTS["L"] + COSTS["T"], float(lo.max())))
                f = lambda th, c=c: log_ei(gp, torch.cat([c.expand(th.shape[0], NC), th], -1), y.max())
                apv = OLD.sobol(128, 3, seed=it + 50 * seed)
                with torch.no_grad():
                    lo = f(apv)
                th, le, _ = optimize_over(f, 3, 30, 300, seed=10_000 * seed + 100 * it + 50 + ci, extra=apv[lo.argmax()].unsqueeze(0))
                options.append(("full", -1, torch.cat([c, th]), le, COSTS["A"] + COSTS["L"] + COSTS["T"], float(lo.max())))
            options = [o for o in options if o[4] <= left]
            if not options:
                break
            kindc, lot, x, le, cst, _ = max(options, key=lambda o: o[3])  # plain EI, as stored `tiered`
            entry.update(choice=kindc, lot=lot, x=x.tolist(), ei=float(le), ei_old_list=max(o[5] for o in options), log_scale=True)
            if kindc == "reuse":
                lab.tensile(lab.print_(lot, x[IPV]))
            else:
                lab.full_eval(x)
        else:
            raise KeyError(kind)
        net = Network(d)
        rec(net, it, entry.get("choice", "full"))
        entry.update(spent=d.spent, best_validated=rec.rows[-1]["best_validated"], seconds=time.time() - t0)
        log["iters"].append(entry)
        if log.get("ckpt") and it % CKPT_EVERY == 0:
            save_ckpt(Path(log["ckpt"]) / f"it{it:03d}.pt", d, net, it)
    return rec.rows, d


# --------------------------------------------------------------------------- pKGFN
def gmean(net, n, X):
    m, _ = net.gp[n].post_std(X)
    return m * net.gp[n].ys + net.gp[n].ym


def build_families(net, d, lab, xstar, free_comp):
    F = []
    P0 = xstar[IPV]

    def tail(n, a=None):
        return xstar[NC:].expand(n, D - NC)

    F.append(NA.Family(
        "C", "C", [None], 4,
        z_of=lambda th, items: th,
        x_of=lambda th, items, xs: torch.cat([th, xs[NC:].expand(th.shape[0], D - NC)], -1),
        cost=lambda it: COSTS["C"], n_raw=400, n_restarts=10, action="C"))
    comps = [(torch.tensor(list(k)), v) for k, v in d.calphad.items()]
    F.append(NA.Family(
        "A", "A", comps, 1,
        z_of=lambda th, items: torch.stack([th[:, 0], torch.tensor([it[1]["g"] for it in items])], -1),
        x_of=lambda th, items, xs: torch.cat([torch.stack([it[0] for it in items]), th, xs[IPV].expand(th.shape[0], 2)], -1),
        cost=lambda it: COSTS["A"], n_raw=16, n_restarts=2, action="A"))
    lots = [(i, L, lab.calphad(L["c"])) for i, L in enumerate(d.lots)]
    F.append(NA.Family(
        "L", "L", lots, 2,
        z_of=lambda th, items: torch.cat([th, torch.tensor([[it[2]["f"], it[2]["g"], it[1]["q"]] for it in items])], -1),
        x_of=lambda th, items, xs: torch.cat([torch.stack([it[1]["c"] for it in items]), torch.tensor([[it[1]["a"]] for it in items]), th], -1),
        cost=lambda it: COSTS["L"], n_raw=32, n_restarts=3, action="L"))
    untested = [(j, B, lab.calphad(d.lots[B["lot"]]["c"])) for j, B in enumerate(d.builds) if not B["tested"]]
    F.append(NA.Family(
        "T", "T", untested, 0,
        z_of=lambda th, items: torch.tensor([[it[2]["s"], it[1]["rho"]] for it in items]),
        x_of=lambda th, items, xs: torch.stack([design_of_build(d, it[0]) for it in items]),
        cost=lambda it: COSTS["T"], n_raw=1, n_restarts=1, action="T"))
    if free_comp:
        # atomize any alloy: CALPHAD runs first ($10), its outputs enter at GP means
        F.append(NA.Family(
            "A_any", "A", [None], 5,
            z_of=lambda th, items: torch.stack([th[:, 4], gmean(net, "g", th[:, :NC])], -1),
            x_of=lambda th, items, xs: torch.cat([th, xs[IPV].expand(th.shape[0], 2)], -1),
            cost=lambda it: COSTS["C"] + COSTS["A"], n_raw=500, n_restarts=10, action="A"))

        # lookahead: a new powder valued by what printing it would reveal (q at its posterior mean)
        def z_al(th, items):
            g_ = torch.tensor([it[1]["g"] for it in items])
            f_ = torch.tensor([it[1]["f"] for it in items])
            q_ = gmean(net, "q", torch.stack([th[:, 0], g_], -1))
            return torch.stack([th[:, 1], th[:, 2], f_, g_, q_], -1)

        F.append(NA.Family(
            "A+L", "L", comps, 3, z_of=z_al,
            x_of=lambda th, items, xs: torch.cat([torch.stack([it[0] for it in items]), th], -1),
            cost=lambda it: COSTS["A"] + COSTS["L"], n_raw=48, n_restarts=2, action="A"))

        def z_alf(th, items):
            c = th[:, :NC]
            g_, f_ = gmean(net, "g", c), gmean(net, "f", c)
            q_ = gmean(net, "q", torch.stack([th[:, 4], g_], -1))
            return torch.stack([th[:, 5], th[:, 6], f_, g_, q_], -1)

        F.append(NA.Family(
            "A+L_any", "L", [None], 7, z_of=z_alf, x_of=lambda th, items, xs: th,
            cost=lambda it: COSTS["C"] + COSTS["A"] + COSTS["L"], n_raw=700, n_restarts=10, action="A"))
    return F


def fallback_ei(net, d, lab, eps, inc, fams, left, seed):
    """EI per dollar over the atomize, print and tensile options (the stored
    fallback when every KG is zero), with the settings optimized."""
    opts = []
    for F in fams:
        if F.action not in ("A", "L", "T") or not F.items or F.name in ("A+L", "A+L_any"):
            continue
        for ii, item in enumerate(F.items):
            cst = float(F.cost(item))
            if cst > left:
                continue
            if F.name == "T":
                x = F.x_of(torch.zeros(1, 0), [item], None)[0]
                with torch.no_grad():
                    e = float(NA.net_ei(net, x.unsqueeze(0), eps, inc))
                opts.append((e / cst, F, ii, torch.zeros(0), x))
                continue
            if F.name == "A":  # composition fixed, (a, P, v) free
                fx = lambda th, item=item: torch.cat([item[0].expand(th.shape[0], NC), th], -1)
                k = 3
            elif F.name == "A_any":
                fx = lambda th: th
                k = D
            else:  # L
                fx = lambda th, item=item: F.x_of(th, [item] * th.shape[0], None)
                k = 2
            th, e, _ = optimize_over(lambda th: NA.net_ei(net, fx(th), eps, inc), k, 2 * k, 32 * k, seed=seed + ii)
            x = fx(th.unsqueeze(0))[0]
            theta = th[:1] if F.name == "A" else (th[:NC + 1] if F.name == "A_any" else th)
            opts.append((e / cst, F, ii, theta, x))
    opts = [o for o in opts if o[0] > 0]
    return max(opts, key=lambda o: o[0]) if opts else None


def run_pkgfn_opt(truth, seed, budget, log, free_comp=False):
    d, lab = initial_data(truth, seed)
    rec = Recorder(truth, d)
    net = Network(d)
    rec(net, 0, "init")
    S = S_KG["pkgfn_free" if free_comp else "pkgfn"]
    gh_t, gh_w = NA.gauss_hermite(10)
    pm = torch.tensor([-1.0, 1.0])
    quad = {"A": (gh_t.unsqueeze(-1), gh_w), "L": (gh_t.unsqueeze(-1), gh_w), "T": (gh_t.unsqueeze(-1), gh_w),
            "C": (torch.cartesian_prod(pm, pm, pm), torch.full((8,), 1 / 8))}
    gen = torch.Generator().manual_seed(5000 + seed)
    it = 0
    min_cost = min(COSTS.values())
    while d.spent + min_cost <= budget:
        it += 1
        t0 = time.time()
        left = budget - d.spent
        eps = NA.crn_eps(S, 8_000_000 + 1000 * seed + it)
        xstar, nustar, Xloc, vloc, pinfo = NA.posterior_max(net, d, eps, seed=9000 + it + 100 * seed)
        # inner warm-start set (reference style): incumbent, other local maxima of the
        # posterior mean, 10 points within radius 0.2 of the incumbent, top printed designs
        Xb = torch.stack([design_of_build(d, j) for j in range(len(d.builds))])
        with torch.no_grad():
            nb = NA.nu_mean(net, Xb, eps)
        shared = torch.cat([Xloc, NA.local_ball(xstar, 10, 0.2, gen), Xb[nb.topk(min(8, len(nb))).indices]])
        inc = nustar  # EI reference for start screening and the fallback: the posterior-mean incumbent, as stored pKGFN
        fams = build_families(net, d, lab, xstar, free_comp)
        fams = [F for F in fams if F.items and any(float(F.cost(i)) <= left for i in F.items)]
        rows = NA.kg_optimize(net, fams, eps, quad, shared, xstar, inc, seed=100_000 * seed + 1000 * it, maxiter=MAXITER)
        rows = [r for r in NA.best_per_item(rows) if r["cost"] <= left]
        for r in rows:
            r["ratio"] = r["kg"] / r["cost"]
        fam_best = {}
        for r in rows:
            if r["family"] not in fam_best or r["ratio"] > fam_best[r["family"]]["ratio"]:
                fam_best[r["family"]] = r
        choice = max(rows, key=lambda r: r["ratio"]) if rows else None
        fallback = choice is None or choice["ratio"] < 1e-10
        entry = {"it": it, "spent_before": d.spent, "x_star": xstar.tolist(), "nu_star": nustar, "S": S,
                 "families": {k: {"kg": v["kg"], "kg_disc_inner": v["kg_disc_inner"], "ratio_per_k": 1000 * v["ratio"], "item": v["item"],
                                  "theta": [round(t, 5) for t in v["theta"].tolist()], "z": [round(t, 5) for t in v["z"].tolist()], "nfev": v["opt"]["nfev"]}
                              for k, v in fam_best.items()},
                 "n_items": {F.name: len(F.items) for F in fams}}
        if fallback:
            fb = fallback_ei(net, d, lab, eps, inc, fams, left, seed=200_000 * seed + 1000 * it)
            if fb is None:
                break
            ratio, F, ii, theta, x = fb
            choice = {"family": F.name, "item": ii, "theta": theta, "action": F.action, "own": x, "kg": 0.0, "ratio": ratio}
            entry["fallback_ei_per_k"] = 1000 * ratio
        fam = next(F for F in fams if F.name == choice["family"])
        item = fam.items[choice["item"]]
        th = choice["theta"]
        if fam.name == "C":
            c = th[:NC].clone()
            lab.calphad(c)
            changed = GROUPS["C"]
            entry["x"] = c.tolist()
        elif fam.action == "A":
            if fam.name in ("A", "A+L"):
                c, a = item[0], float(th[0])
            else:  # A_any, A+L_any: composition is part of theta
                c, a = th[:NC].clone(), float(th[NC])
            new_alloy = tuple(round(float(v), 6) for v in c) not in d.calphad
            lab.atomize(c, a)
            changed = (GROUPS["C"] if new_alloy else []) + ["q"]
            entry["x"] = c.tolist() + [a]
        elif fam.name == "L":
            lot = item[0]
            lab.print_(lot, th[:2])
            changed = ["rho"]
            entry["x"] = th[:2].tolist()
            entry["lot"] = lot
        else:
            lab.tensile(item[0])
            changed = ["U"]
            entry["build"] = item[0]
        net.refit(d, changed)
        rec(net, it, fam.action)
        rec.rows[-1]["fallback"] = bool(fallback)
        rec.rows[-1]["family"] = fam.name
        entry.update(choice=fam.name, action=fam.action, fallback=bool(fallback), kg=choice["kg"], ratio_per_k=1000 * choice["ratio"],
                     spent=d.spent, best_validated=rec.rows[-1]["best_validated"], seconds=time.time() - t0, posterior_max=pinfo)
        log["iters"].append(entry)
        if os.environ.get("OPT_VERBOSE"):
            fb = " FALLBACK" if fallback else ""
            print(f"it {it:3d} {fam.name:7s} ${d.spent:8.0f} best {rec.rows[-1]['best_validated']:.3f} KG/$k {1000 * choice['ratio']:.2e}{fb} "
                  f"{ {k: round(v['ratio_per_k'], 6) for k, v in entry['families'].items()} } {time.time() - t0:.1f}s", flush=True)
        if log.get("ckpt") and it % CKPT_EVERY == 0:
            save_ckpt(Path(log["ckpt"]) / f"it{it:03d}.pt", d, net, it)
    return rec.rows, d


def run(kind, kappa, seed, budget, ckpt_dir=None):
    if ckpt_dir is not None:  # called by a runner (run_opt.py / run_queue.py)
        gate(kind, kappa, seed)
    truth = AlloyTruth(kappa)
    torch.manual_seed(seed)
    bofn_alloy.FIT_LOG.update(calls=0, failures=0)
    NA.OPT_LOG.update(lbfgs_calls=0, fun_evals=0, seconds=0.0)
    log = {"iters": [], "ckpt": str(ckpt_dir) if ckpt_dir else None}
    if kind in ("pkgfn", "pkgfn_free"):
        rows, d = run_pkgfn_opt(truth, seed, budget, log, free_comp=kind == "pkgfn_free")
    elif kind == "random":
        rows, d = OLD.run_full_policy("random", truth, seed, budget)
    else:
        rows, d = run_full_opt(kind, truth, seed, budget, log)
    counts = {grp: sum(1 for g, _ in d.log if g == grp) for grp in COSTS}
    settings = {"S_EI": S_EI, "S_KG": S_KG.get(kind), "maxiter": MAXITER, "search": "optimized (issue 651)"}
    return {"kind": kind, "kappa": kappa, "seed": seed, "budget": budget, "rows": rows, "counts": counts, "settings": settings,
            "gp_fits": dict(bofn_alloy.FIT_LOG), "opt": dict(NA.OPT_LOG), "iters": log["iters"]}
