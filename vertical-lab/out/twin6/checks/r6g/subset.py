"""Round 6g: the bounded GP's subset rule against fitting on every row (Sterling, issue 557: "propose a rule ... and
test it against fitting on everything at the sizes where both are affordable").

    python out/twin6/checks/r6g/subset.py [--n flaime_al=800 onr_cu=1000] [--evals 600]     # from vertical-lab

**The data** are PR 552's timing data (``saas6.bench_data``): the first N + 100 alloys a real campaign tested (tier
1's automated-lab ``fast`` arm, in its order), each at the oracle's best of 8 process settings, with the measurement's
scatter, encoded as GP-BO encodes designs. A GP-BO GP (``gp.Node('gp')``'s MAP fit, BoTorch's ``fit_gpytorch_mll``,
stopped after ``--evals`` evaluations of the marginal likelihood if it hasn't converged, the same cap for every fit)
fits on the first N rows (``full``) or on m of them chosen by a rule, and each is judged on

* **the next 100 results** (rows N to N + 99, which no GP saw): RMSE and the mean log predictive density;
* **agreement with the full GP** on GP-BO's pool of 384 candidates (``timing._pool``): the rank correlation of the
  posterior means, and their mean absolute difference in units of the full GP's posterior sd;
* **the acquisition** (GP-BO's three picks of EI over the pool, the kriging believer for 8 designs in flight,
  ``timing.acquire``): how many of the full GP's three picks it shares, the full GP's EI at its first pick over the
  full GP's best EI, and the true utility (the oracle's) of its three picks against the full GP's.

**The rules** (m of the N rows): ``6g`` (``gp.subset_rows``: the newest quarter, the best quarter of the rest, a
space-filling half of what is left in the inputs scaled by the full fit's lengthscales, as at a node's switch),
``6g_both`` (the same with the highest and lowest eighths, a network node's version), ``newest`` (the newest m),
``half`` (round 6e's cap: the newest half and a random half of the rest) and ``random`` (m at random), at m = N/2 and
N/4. Each is also timed.

Writes ``subset.json`` and ``subset.md`` beside this file. Everything is simulated.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
VL = HERE.parents[3]
for p in (str(VL), str(HERE.parent / "r6f")):
    if p not in sys.path:
        sys.path.insert(0, p)

NEXT = 100


class _Held:
    """What ``TinyGP`` reads from a node: the fitted model and the targets' scaling."""

    def __init__(self, m, ymean, ystd):
        self.model, self.ymean, self.ystd = m, ymean, ystd


def fit(X, y, evals):
    import timing
    t0 = time.perf_counter()
    m, n_ev, full, w, c = timing.map_fit(X, y, max_evals=evals)
    m.eval()
    return _Held(m, float(y.mean()), float(y.std() + 1e-6)), dict(evals=n_ev, converged=full,
                                                                     wall_s=round(time.perf_counter() - t0, 2))


def rule_rows(rule, X, y, m, ls, seed=0):
    from twin.opt.gp import subset_rows
    n = len(y)
    if rule == "6g":
        return subset_rows(X, y, m, ls=ls, tail="top")
    if rule == "6g_both":
        return subset_rows(X, y, m, ls=ls, tail="both")
    if rule == "newest":
        return np.arange(n - m, n)
    if rule == "half":                                   # round 6e's cap (gp.Node.fit before round 6f), at m
        keep_new = np.arange(n - m // 2, n)
        r = np.random.default_rng(n)
        old = r.choice(n - m // 2, m - m // 2, replace=False)
        return np.sort(np.concatenate([old, keep_new]))
    if rule == "random":
        return np.sort(np.random.default_rng([557, n, m, seed]).choice(n, m, replace=False))
    raise ValueError(rule)


def judge(g, full_g, Xt, yt, Xc, Xp, best, picks_full, true_u):
    from scipy.stats import norm, spearmanr
    import timing
    mu, sd = g.predict(Xt)
    rmse = float(np.sqrt(np.mean((mu - yt) ** 2)))
    lpd = float(np.mean(norm.logpdf(yt, mu, np.sqrt(sd ** 2 + 0.02 ** 2))))
    mc, sc = g.predict(Xc)
    mf, sf = full_g.predict(Xc)
    rho = float(spearmanr(mc, mf).statistic)
    dmu = float(np.mean(np.abs(mc - mf) / np.maximum(sf, 1e-9)))
    picks = timing.acquire(g, Xc, Xp, best)

    def ei(mu_, sd_):
        z = (mu_ - best) / np.maximum(sd_, 1e-9)
        return np.maximum((mu_ - best) * norm.cdf(z) + sd_ * norm.pdf(z), 1e-12)
    gf = full_g.with_rows(Xp, full_g.predict(Xp)[0]) if len(Xp) else full_g
    ef = ei(*gf.predict(Xc))
    return dict(next_rmse=round(rmse, 5), next_lpd=round(lpd, 4), pool_rank_corr=round(rho, 4),
                pool_mean_diff_sd=round(dmu, 4), picks=[int(j) for j in picks],
                shared_picks=len(set(picks) & set(picks_full)),
                ei_first_pick_vs_best=round(float(ef[picks[0]] / ef.max()), 4),
                true_u_picks=[round(float(true_u[j]), 4) for j in picks])


def study(key, N, evals, ms=(0.5, 0.25), rules=("6g", "6g_both", "newest", "half", "random")):
    from twin import oracle, spaces
    from twin.opt import saas6 as S6
    from twin.opt.tinygp import TinyGP
    import timing
    X, y, sha = S6.bench_data(key, N + NEXT)
    Xtr, ytr, Xt, yt = X[:N], y[:N], X[N:], y[N:]
    Xc, Xp = timing._pool(key)
    sp = spaces.SPACES[key]
    cands = sp.sample(timing.POOL + timing.INFLIGHT, seed=7000, kind="sobol")[:timing.POOL]
    camp = oracle._camp(key)
    true_u = np.array([oracle.true_utility(camp, d, [dict()], np.random.default_rng([557, j]))[0]
                       for j, d in enumerate(cands)])
    best = float(ytr.max())
    out = dict(key=key, N=N, d=int(X.shape[1]), data_sha256=sha, evals_cap=evals, pool=len(Xc), next=NEXT,
               pool_true_best=round(float(true_u.max()), 4), runs=[])
    full_h, info = fit(Xtr, ytr, evals)
    full_g = TinyGP(full_h)
    ls = full_h.model.covar_module.lengthscale.detach().numpy().reshape(-1)
    picks_full = timing.acquire(full_g, Xc, Xp, best)
    r = judge(full_g, full_g, Xt, yt, Xc, Xp, best, picks_full, true_u)
    out["runs"].append(dict(rule="full", m=N, fit=info, **r))
    print(key, N, "full", info, r["next_rmse"], r["true_u_picks"], flush=True)
    for frac in ms:
        m = int(round(N * frac))
        for rule in rules:
            t0 = time.perf_counter()
            idx = rule_rows(rule, Xtr, ytr, m, ls)
            sel_s = time.perf_counter() - t0
            h, info = fit(Xtr[idx], ytr[idx], evals)
            g = TinyGP(h)
            r = judge(g, full_g, Xt, yt, Xc, Xp, best, picks_full, true_u)
            row = dict(rule=rule, m=m, select_s=round(sel_s, 3), fit=info,
                       kept=dict(newest=int(np.sum(idx >= N - m // 4)),
                                 top_decile=int(np.sum(ytr[idx] >= np.quantile(ytr, 0.9))),
                                 best_row=bool(int(np.argmax(ytr)) in set(idx.tolist()))), **r)
            out["runs"].append(row)
            print(key, N, rule, m, info, r["next_rmse"], r["pool_rank_corr"], r["shared_picks"],
                  r["ei_first_pick_vs_best"], flush=True)
    return out


def spread_only(X, y, m, ls):
    """The rule without its best share: the newest quarter, then a space-filling three quarters."""
    from twin.opt import gp
    old = dict(gp.SUBSET)
    try:
        gp.SUBSET.update(best=0.0, spread=0.75)
        return gp.subset_rows(X, y, m, ls=ls, tail="top")
    finally:
        gp.SUBSET.clear()
        gp.SUBSET.update(old)


def study_net(policy="bofn3", min_rows=190, evals=400, ms=(0.5, 0.25),
              rules=("6g", "6g_both", "6g_spread", "newest", "half", "random")):
    """A network's own nodes: round 6's committed day-300 checkpoint of the automated lab (``checks/late/``), every
    node output with at least ``min_rows`` rows, its newest tenth held out as the next results. Judged on those: RMSE
    and log predictive density (the GP's own noise), and agreement with the full GP's mean (in its sd) and ranking."""
    from scipy.stats import norm, spearmanr
    from twin import ckpt6
    from twin.opt.tinygp import TinyGP
    import timing
    st = ckpt6.load(VL / "out" / "twin6" / "checks" / "late" / timing.LATE[policy])
    tw, pols = st["tw"], st["pols"]
    g = tw._loop["g"]
    res = []
    for key in ("flaime_al", "onr_cu"):
        pol, c = pols[key], tw.campaigns[key]
        D = pol.datasets(c.view(g))
        for k, (X, Ys) in D.items():
            X = np.asarray(X, float)
            if len(X) < min_rows:
                continue
            for j, y in enumerate(Ys):
                y = np.asarray(y, float)
                ok = np.isfinite(y) & np.all(np.isfinite(X), axis=1)
                Xk, yk = X[ok], y[ok]
                n = len(yk)
                nt = max(n // 10, 20)
                Xtr, ytr, Xt, yt = Xk[:n - nt], yk[:n - nt], Xk[n - nt:], yk[n - nt:]
                N = len(ytr)
                out = dict(policy=policy, key=key, node=k, output=j, N=N, d=int(X.shape[1]), next=nt, runs=[])

                def judge_n(gg, ff):
                    mu, sd = gg.predict(Xt)
                    sc = gg.s_ot * gg.ystd
                    sdo = np.sqrt(sd ** 2 + gg.noise * sc * sc)
                    mf, sf = ff.predict(Xt)
                    return dict(next_rmse=round(float(np.sqrt(np.mean((mu - yt) ** 2))), 5),
                                next_lpd=round(float(np.mean(norm.logpdf(yt, mu, sdo))), 4),
                                rank_corr_full=round(float(spearmanr(mu, mf).statistic), 4),
                                mean_diff_sd=round(float(np.mean(np.abs(mu - mf) / np.maximum(sf, 1e-9))), 4))
                h, info = fit(Xtr, ytr, evals)
                fg = TinyGP(h)
                ls = h.model.covar_module.lengthscale.detach().numpy().reshape(-1)
                out["runs"].append(dict(rule="full", m=N, fit=info, **judge_n(fg, fg)))
                print(policy, key, k, j, N, "full", info, out["runs"][-1]["next_rmse"], flush=True)
                for frac in ms:
                    m = int(round(N * frac))
                    for rule in rules:
                        idx = spread_only(Xtr, ytr, m, ls) if rule == "6g_spread" else rule_rows(rule, Xtr, ytr, m, ls)
                        hh, info = fit(Xtr[idx], ytr[idx], evals)
                        r = judge_n(TinyGP(hh), fg)
                        out["runs"].append(dict(rule=rule, m=m, fit=info, **r))
                        print(policy, key, k, j, rule, m, info["wall_s"], r, flush=True)
                res.append(out)
    return res


def markdown_net(res, min_rows=190) -> str:
    L = ["", "## A network's nodes (round 6's day-300 checkpoint of the automated lab)", "",
         f"Every node output with at least {min_rows} rows (aluminum's print and atomize nodes; copper's nodes have "
         "at most 24 rows by day 300), its newest tenth held out as the next results. RMSE and log "
         "predictive density on those; the mean's rank correlation with the full GP's there, and their mean "
         "difference in the full GP's sd. `6g_spread`: the rule without its best share (the newest quarter, then a "
         "space-filling three quarters).", "",
         "| policy | campaign | node | output | N | rule | m | next: RMSE | log density | rank corr. with full | "
         "mean diff. (full sd) |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for s in res:
        for r in s["runs"]:
            L.append(f"| {s['policy']} | {s['key']} | {s['node']} | {s['output']} | {s['N']:,} | {r['rule']} | "
                     f"{r['m']:,} | {r['next_rmse']:.4f} | {r['next_lpd']:.3f} | {r['rank_corr_full']:.3f} | "
                     f"{r['mean_diff_sd']:.3f} |")
    return "\n".join(L) + "\n"


def tally() -> str:
    """The network-node studies together (subset_net_bofn3.json, subset_net_pkgfn3.json): each rule's mean rank among
    the subset rules, case by case (a node output at one m), on the next results' RMSE and log density and on the rank
    correlation with the full GP's mean. Writes subset_net.md and subset_net.json."""
    rules = ("6g", "6g_both", "6g_spread", "newest", "half", "random")
    mets = (("next_rmse", 1, "RMSE"), ("next_lpd", -1, "log density"), ("rank_corr_full", -1, "rank corr."))
    tot = {r: {k: 0.0 for _, _, k in mets} for r in rules}
    cases = []
    for pol in ("bofn3", "pkgfn3"):
        R = json.loads((HERE / f"subset_net_{pol}.json").read_text())
        for s_ in R["nodes"]:
            by = {}
            for r in s_["runs"]:
                if r["rule"] != "full":
                    by.setdefault(r["m"], []).append(r)
            for m, rs in by.items():
                cases.append(dict(policy=pol, node=s_["node"], output=s_["output"], N=s_["N"], m=m))
                for key, sign, lab in mets:
                    for i, r in enumerate(sorted(rs, key=lambda r: sign * r[key])):
                        tot[r["rule"]][lab] += i + 1
    n = len(cases)
    res = {r: {k: round(v / n, 2) for k, v in t.items()} for r, t in tot.items()}
    for r in res:
        res[r]["all"] = round(sum(res[r][k] for _, _, k in mets) / len(mets), 2)
    L = ["# Round 6g: which rows a network's node keeps", "",
         f"Both network studies together (`subset_net_bofn3.md`, `subset_net_pkgfn3.md`): {n} cases (a node output "
         "at half and a quarter of its rows), each rule ranked 1-6 among the six on the next results' RMSE and log "
         "density and on its mean's rank correlation with the full GP's; the mean rank, lower is better. Made by "
         "`subset.py --tally`. Everything is simulated.", "",
         "| rule | RMSE | log density | rank corr. | all |", "|---|---|---|---|---|"]
    for r in sorted(res, key=lambda r: res[r]["all"]):
        v = res[r]
        L.append(f"| {r} | {v['RMSE']:.2f} | {v['log density']:.2f} | {v['rank corr.']:.2f} | {v['all']:.2f} |")
    L += ["", "`half` is round 6e's cap rule at m: the newest half and a random half of the rest (gp.recent_rows). "
          "`6g` keeps the newest quarter, the best quarter of the rest and a space-filling half (gp.subset_rows, "
          "tail top), `6g_both` the best eighth and the worst eighth instead of the best quarter, `6g_spread` no best "
          "share (the newest quarter and a space-filling three quarters)."]
    (HERE / "subset_net.json").write_text(json.dumps(dict(cases=cases, mean_rank=res), indent=1) + "\n")
    (HERE / "subset_net.md").write_text("\n".join(L) + "\n")
    return "\n".join(L)


def markdown(res) -> str:
    L = ["# Round 6g: the bounded GP's subset rule against fitting on every row", "",
         f"Made {res['made']} by `out/twin6/checks/r6g/subset.py` on {res['machine']}. A GP-BO GP fitted on the first "
         "N alloys a real campaign tested (`full`) or on m of them chosen by a rule; judged on the next 100 results, "
         "on the pool of 384 candidates against the full GP, and by its three EI picks (the true utility of each is "
         "the oracle's). The same optimizer cap for every fit. Everything is simulated.", "",
         "| campaign | N | rule | m | fit (s, evals) | next 100: RMSE | log density | pool: rank corr. with full | "
         "mean diff. (full sd) | full's picks shared | full EI at 1st pick / best | true utility of picks |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for s in res["studies"]:
        for r in s["runs"]:
            f = r["fit"]
            L.append(f"| {s['key']} | {s['N']:,} | {r['rule']} | {r['m']:,} | {f['wall_s']:.0f} s, {f['evals']}"
                     f"{'' if f['converged'] else ' (cap)'} | {r['next_rmse']:.4f} | {r['next_lpd']:.3f} | "
                     f"{r['pool_rank_corr']:.3f} | {r['pool_mean_diff_sd']:.3f} | {r['shared_picks']}/3 | "
                     f"{r['ei_first_pick_vs_best']:.3f} | {', '.join(f'{u:.3f}' for u in r['true_u_picks'])} |")
        L.append(f"| {s['key']} | | the pool's best true utility | | | | | | | | | {s['pool_true_best']:.3f} |")
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", nargs="*", default=["onr_cu=1000", "flaime_al=800"])
    ap.add_argument("--evals", type=int, default=600)
    ap.add_argument("--net", default=None, help="bofn3 or pkgfn3: the network's nodes instead (subset_net.json)")
    ap.add_argument("--min-rows", type=int, default=190)
    ap.add_argument("--tally", action="store_true", help="the network studies together (subset_net.md)")
    a = ap.parse_args(argv)
    if a.tally:
        print(tally())
        return 0
    if a.net:
        from twin import repro as R
        res = dict(made=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                   machine=f"{R.cpu_model()}, TWIN_PIN={R.STATE.get('pin')}", min_rows=a.min_rows,
                   nodes=study_net(a.net, min_rows=a.min_rows, evals=a.evals))
        (HERE / f"subset_net_{a.net}.json").write_text(json.dumps(res, indent=1) + "\n")
        (HERE / f"subset_net_{a.net}.md").write_text(markdown_net(res["nodes"], a.min_rows))
        print(markdown_net(res["nodes"], a.min_rows))
        return 0
    import platform
    from twin import repro as R
    res = dict(made=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
               machine=f"{R.cpu_model()}, TWIN_PIN={R.STATE.get('pin')}" if hasattr(R, "cpu_model") else platform.machine(),
               studies=[])
    for kv in a.n:
        k, n = kv.split("=")
        res["studies"].append(study(k, int(n), a.evals))
        (HERE / "subset.json").write_text(json.dumps(res, indent=1) + "\n")
    (HERE / "subset.md").write_text(markdown(res))
    print(markdown(res))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
