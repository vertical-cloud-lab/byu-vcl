"""Tables and figures from ``modelcheck.py``'s results (``python modelcheck.py report``, or ``python report.py``).

Reads ``results/<dataset>/<feature set>/n<size>.json.xz``, ``results/loocheck/*.json.xz``, ``results/verify.json`` and
``results/oracle_sobol_{al,cu}.json`` (and ``oracle_local_{al,cu}.json`` if present), and writes ``report.md``,
``summary.json`` and the figures in ``figures/``. Everything is simulated.
"""
from __future__ import annotations

import glob
import json
import lzma
import math
import os
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RES = HERE / "results"
FIG = HERE / "figures"

# palette (the dataviz skill's reference instance): series 1 blue for GP, series 2 orange for SAAS
C = dict(gp="#257de0", saas="#f47230", planner="#00b894", text="#191919", muted="#666666", grid="#e7e7e7",
         diag="#9a9a9a", ramp=["#ffffff", "#cce3fd", "#99c7fb", "#5fa4f2", "#257de0", "#1a5fb4", "#0e3d7e"])
MODEL_NAME = dict(gp="GP (GP-BO's)", saas="SAAS (SAASBO's)")
CHECKS = ("loo", "logo", "next")
CHECK_NAME = dict(loo="LOO-CV", logo="LOGO-CV", next="next 25 results")
METRICS = ("rmse", "lpd", "coverage95", "spearman", "top_rmse")
METRIC_NAME = dict(rmse="RMSE", lpd="mean log predictive density", coverage95="95 % interval coverage",
                   spearman="Spearman's rho", top_rmse="RMSE on the top tenth")
BETTER = dict(rmse=-1, lpd=1, coverage95=None, spearman=1, top_rmse=-1)


def load(p):
    return json.loads(lzma.open(p, "rt").read())


def results(fs=None):
    out = []
    for p in sorted(glob.glob(str(RES / "*" / "*" / "n*.json.xz"))):
        parts = Path(p).parts
        if fs is not None and parts[-2] != fs:
            continue
        try:
            r = load(p)
        except Exception as e:                                  # a file still being written
            print("skipping", p, e, file=sys.stderr)
            continue
        r["_path"] = str(Path(p).relative_to(HERE))
        out.append(r)
    return out


def metal_of(r):
    return "al" if r["key"] == "flaime_al" else "cu"


def fmt(v, k=3):
    if v is None or (isinstance(v, float) and not math.isfinite(v)):
        return "–"
    return f"{v:.{k}f}"


def style(ax, grid=True):
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(C["muted"])
        ax.spines[s].set_linewidth(0.6)
    ax.tick_params(colors=C["muted"], labelsize=7, width=0.6, length=3)
    ax.xaxis.label.set_color(C["text"])
    ax.yaxis.label.set_color(C["text"])
    ax.title.set_color(C["text"])
    if grid:
        ax.grid(True, color=C["grid"], linewidth=0.6, zorder=0)
        ax.set_axisbelow(True)


def plt_():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 8, "axes.titlesize": 8, "axes.labelsize": 8, "legend.fontsize": 7,
                         "text.color": C["text"], "axes.edgecolor": C["muted"]})
    return plt


# ===================================================================================================================
# tables
# ===================================================================================================================
def metric_rows(R):
    """One row per (dataset, feature set, n, model, check) with the check's metrics."""
    rows = []
    for r in R:
        for m, M in r["models"].items():
            for ch in CHECKS:
                if ch not in M:
                    continue
                mt = M[ch]["metrics"]
                rows.append(dict(dataset=r["dataset"], lab=r["lab"], policy=r["policy"], seed=r["seed"],
                                 metal=metal_of(r), fs=r["fs"], s=r["size_requested"], n=r["n"], d=r["d"], model=m,
                                 check=ch, **{k: mt.get(k) for k in ("rmse", "lpd", "coverage95", "spearman",
                                                                     "top_rmse", "top_bias", "top_n", "mean_sd")},
                                 n_scored=mt.get("n")))
    return rows


def paired(rows, fs="raw"):
    """GP and SAAS side by side: {(dataset, n, check): {model: row}}."""
    P = defaultdict(dict)
    for x in rows:
        if x["fs"] == fs:
            P[(x["dataset"], x["n"], x["check"])][x["model"]] = x
    return {k: v for k, v in P.items() if "gp" in v and "saas" in v}


def table_metrics(rows, check, fs="raw"):
    P = paired(rows, fs)
    keys = sorted((k for k in P if k[2] == check), key=lambda k: (k[0].split("_")[-1], k[0], k[1]))
    out = [f"| dataset | n | RMSE GP | RMSE SAAS | LPD GP | LPD SAAS | cov. GP | cov. SAAS | rho GP | rho SAAS | "
           f"top RMSE GP | top RMSE SAAS |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for k in keys:
        g, s = P[k]["gp"], P[k]["saas"]

        def b(m, a, c, k_=3):
            """bold the better of the two"""
            if a is None or c is None or BETTER.get(m) is None or a == c:
                return fmt(a, k_), fmt(c, k_)
            ga = (a > c) if BETTER[m] > 0 else (a < c)
            return (f"**{fmt(a, k_)}**", fmt(c, k_)) if ga else (fmt(a, k_), f"**{fmt(c, k_)}**")
        cells = []
        for m, kk in (("rmse", 3), ("lpd", 2), ("coverage95", 2), ("spearman", 2), ("top_rmse", 3)):
            cells += list(b(m, g.get(m), s.get(m), kk))
        out.append(f"| {k[0]} | {k[1]} | " + " | ".join(cells) + " |")
    return "\n".join(out)


def wins(rows, fs="raw"):
    """How often SAAS beats GP, per check and metric, by size bucket; and the mean difference."""
    P = paired(rows, fs)
    out = {}
    for ch in CHECKS:
        for m in ("rmse", "lpd", "spearman", "top_rmse"):
            by = defaultdict(list)
            for k, v in P.items():
                if k[2] != ch:
                    continue
                a, b = v["gp"].get(m), v["saas"].get(m)
                if a is None or b is None:
                    continue
                s = v["gp"]["s"]
                by[s].append((a, b))
            out[f"{ch}:{m}"] = {s: dict(pairs=len(ab), saas_better=int(sum(((b > a) if BETTER[m] > 0 else (b < a))
                                                                          for a, b in ab)),
                                        mean_gp=float(np.mean([a for a, _ in ab])),
                                        mean_saas=float(np.mean([b for _, b in ab])))
                                for s, ab in sorted(by.items())}
    return out


def table_wins(W):
    sizes = sorted({s for v in W.values() for s in v})
    head = "| check | metric | " + " | ".join(f"n ≈ {s}" for s in sizes) + " |"
    out = [head, "|---|---|" + "---:|" * len(sizes)]
    for key, v in W.items():
        ch, m = key.split(":")
        cells = []
        for s in sizes:
            if s in v:
                x = v[s]
                cells.append(f"{x['saas_better']}/{x['pairs']} ({fmt(x['mean_gp'], 3)} vs {fmt(x['mean_saas'], 3)})")
            else:
                cells.append("–")
        out.append(f"| {CHECK_NAME[ch]} | {METRIC_NAME[m]} | " + " | ".join(cells) + " |")
    return "\n".join(out)


# ===================================================================================================================
# importances
# ===================================================================================================================
def oracle_sobol(metal):
    p = RES / f"oracle_sobol_{metal}.json"
    if not p.exists():
        return None
    d = json.loads(p.read_text())
    return next(iter(d.values()))


def oracle_local(metal):
    p = RES / f"oracle_local_{metal}.json"
    if not p.exists():
        return None
    return json.loads(p.read_text())


def n_for_share(p, share=0.9):
    p = np.sort(np.asarray(p, float))[::-1]
    if p.sum() <= 0:
        return 0
    return int(np.searchsorted(np.cumsum(p) / p.sum(), share) + 1)


def importance_rows(R):
    out = []
    for r in R:
        if r["fs"] != "raw":
            continue
        orc = oracle_sobol(metal_of(r))
        for m, M in r["models"].items():
            imp = np.array(M["importance"]["median"], float)
            ls = np.array(M["model"]["ls"], float)
            ls_med = np.median(ls, 0)
            per = np.array(M["importance"]["per_draw"], float)
            rec = dict(dataset=r["dataset"], metal=metal_of(r), n=r["n"], s=r["size_requested"], model=m,
                       names=r["names"], imp=imp.tolist(), n90=n_for_share(imp, 0.9),
                       n_ls_below_1=int((ls_med < 1.0).sum()),
                       per_draw_n_ls_below_1=[int((x < 1.0).sum()) for x in ls] if len(ls) > 1 else None,
                       top5=[r["names"][j] for j in np.argsort(-imp)[:5]])
            if len(per) > 1:                                     # how stable the ranking is across SAAS's draws
                ranks = np.argsort(np.argsort(-per, 1), 1)
                rec["draw_rank_sd_top5"] = float(np.mean(np.std(ranks[:, np.argsort(-imp)[:5]], 0)))
                rec["draw_top1"] = [r["names"][j] for j in np.argmax(per, 1)]
            if orc is not None and orc["names"] == r["names"]:
                st = np.array(orc["ST"], float)
                from scipy.stats import spearmanr
                rec["rho_vs_oracle_ST"] = float(spearmanr(imp, st).statistic)
                rec["top5_overlap_oracle"] = len(set(np.argsort(-imp)[:5]) & set(np.argsort(-st)[:5]))
                sm = M.get("sobol_model")
                if sm:
                    rec["model_ST"] = sm["ST"]
                    rec["rho_modelST_vs_oracle_ST"] = float(spearmanr(sm["ST"], st).statistic)
            out.append(rec)
    return out


# ===================================================================================================================
# figures
# ===================================================================================================================
def fig_parity(R, dataset, sizes=None, path=None):
    plt = plt_()
    rs = sorted([r for r in R if r["dataset"] == dataset and r["fs"] == "raw"], key=lambda r: r["n"])
    if not rs:
        return None
    if sizes:
        rs = [r for r in rs if r["size_requested"] in sizes] or rs
    if len(rs) > 4:
        idx = np.unique(np.round(np.linspace(0, len(rs) - 1, 4)).astype(int))
        rs = [rs[i] for i in idx]
    cols = [("loo", "gp"), ("loo", "saas"), ("logo", "gp"), ("logo", "saas")]
    fig, axes = plt.subplots(len(rs), 4, figsize=(9.2, 2.25 * len(rs) + 0.5), squeeze=False)
    for i, r in enumerate(rs):
        y = np.array(r["rows"]["y"][:r["n"]], float)
        top = set(r["top_train"])
        lo_ = min(y.min(), 0)
        hi_ = y.max()
        for j, (ch, m) in enumerate(cols):
            ax = axes[i, j]
            style(ax)
            M = r["models"].get(m, {})
            if ch not in M:
                ax.set_visible(False)
                continue
            pr = M[ch]["pred"]
            idx = np.arange(r["n"]) if ch == "loo" else np.array(M[ch]["rows_scored"], int)
            mu = np.array(pr["mu"], float)[idx]
            lo = np.array(pr["lo"], float)[idx]
            hi = np.array(pr["hi"], float)[idx]
            yy = y[idx]
            lo_ = min(lo_, np.nanmin(lo))
            hi_ = max(hi_, np.nanmax(hi))
            ist = np.array([k in top for k in idx])
            ax.errorbar(yy, mu, yerr=[mu - lo, hi - mu], fmt="none", ecolor=C[m], alpha=0.35, elinewidth=0.7,
                        zorder=2)
            ax.scatter(yy[~ist], mu[~ist], s=9, color=C[m], edgecolor="white", linewidth=0.4, zorder=3)
            ax.scatter(yy[ist], mu[ist], s=14, color=C[m], edgecolor=C["text"], linewidth=0.7, zorder=4,
                       label="top tenth" if (i == 0 and j == 0) else None)
            mt = M[ch]["metrics"]
            ax.text(0.03, 0.97, f"RMSE {fmt(mt['rmse'])}\nLPD {fmt(mt['lpd'], 2)}\ncov. {fmt(mt['coverage95'], 2)}"
                    f"\nrho {fmt(mt.get('spearman'), 2)}", transform=ax.transAxes, va="top", ha="left", fontsize=6.5,
                    color=C["text"])
            if i == 0:
                ax.set_title(f"{CHECK_NAME[ch]}, {MODEL_NAME[m]}", color=C["text"])
            if j == 0:
                ax.set_ylabel(f"n = {r['n']}\npredicted utility")
            if i == len(rs) - 1:
                ax.set_xlabel("measured utility")
        pad = 0.05 * (hi_ - lo_ + 1e-9)
        for j in range(4):
            ax = axes[i, j]
            ax.plot([lo_ - pad, hi_ + pad], [lo_ - pad, hi_ + pad], color=C["diag"], lw=0.8, ls="--", zorder=1)
            ax.set_xlim(lo_ - pad, hi_ + pad)
            ax.set_ylim(lo_ - pad, hi_ + pad)
    g = rs[0]
    fig.suptitle(f"{dataset}: predicted against measured utility, bars the 95 % interval (simulated, twin round 6c)",
                 color=C["text"], fontsize=9)
    h, l_ = axes[0, 0].get_legend_handles_labels()
    if h:
        fig.legend(h, ["top tenth of the measured values (ringed)"], loc="lower right", frameon=False, fontsize=7)
    fig.tight_layout(rect=(0, 0.02, 1, 0.97))
    path = path or FIG / f"parity_{dataset}.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def fig_metrics(rows, metal, path=None, fs="raw"):
    plt = plt_()
    X = [x for x in rows if x["metal"] == metal and x["fs"] == fs]
    if not X:
        return None
    mets = ("rmse", "lpd", "coverage95", "spearman", "top_rmse")
    fig, axes = plt.subplots(len(CHECKS), len(mets), figsize=(11, 6.4), squeeze=False)
    dsets = sorted({x["dataset"] for x in X})
    for i, ch in enumerate(CHECKS):
        for j, m in enumerate(mets):
            ax = axes[i, j]
            style(ax)
            for model in ("gp", "saas"):
                allv = defaultdict(list)
                for ds in dsets:
                    pts = sorted([(x["n"], x[m]) for x in X if x["dataset"] == ds and x["model"] == model and
                                  x["check"] == ch and x[m] is not None])
                    if not pts:
                        continue
                    a = np.array(pts, float)
                    ax.plot(a[:, 0], a[:, 1], color=C[model], lw=0.7, alpha=0.35, marker="o", ms=2.2, zorder=2)
                    for x in sorted({x["s"] for x in X if x["dataset"] == ds and x["model"] == model and
                                     x["check"] == ch and x[m] is not None}):
                        v = [x[m] for x in X if x["dataset"] == ds and x["model"] == model and x["check"] == ch
                             and x["s"] == x["s"] and x[m] is not None and x["s"] == x["s"]]
                    for nn, vv in pts:
                        s_ = min((10, 25, 50, 100, 200, 400), key=lambda s: abs(s - nn))
                        allv[s_].append(vv)
                if allv:
                    ss = sorted(allv)
                    med = [np.median(allv[s]) for s in ss]
                    ax.plot(ss, med, color=C[model], lw=2.0, marker="o", ms=4, zorder=3,
                            label=f"{MODEL_NAME[model]}, median" if (i == 0 and j == 0) else None)
            if m == "coverage95":
                ax.axhline(0.95, color=C["diag"], lw=0.8, ls="--", zorder=1)
            ax.set_xscale("log")
            ax.set_xticks([10, 25, 50, 100, 200, 400])
            ax.set_xticklabels(["10", "25", "50", "100", "200", "400"])
            if i == 0:
                ax.set_title(METRIC_NAME[m])
            if j == 0:
                ax.set_ylabel(CHECK_NAME[ch])
            if i == len(CHECKS) - 1:
                ax.set_xlabel("results the model was trained on")
    h, l_ = axes[0, 0].get_legend_handles_labels()
    fig.legend(h, l_, loc="upper right", frameon=False, ncol=2)
    fig.suptitle(f"{'Aluminum' if metal == 'al' else 'Copper'}, {fs} inputs: thin lines one campaign each "
                 f"({len(dsets)}), thick the median (simulated)", color=C["text"], fontsize=9, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    path = path or FIG / f"metrics_{metal}{'' if fs == 'raw' else '_' + fs}.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def fig_importance(R, metal, path=None):
    """Heatmap: inputs (rows) by training size (columns), GP's and SAAS's importances (Ax's convention, normalized),
    averaged over the campaigns of the metal; and the oracle's total Sobol indices, normalized, as the last column."""
    plt = plt_()
    from matplotlib.colors import LinearSegmentedColormap
    rs = [r for r in R if metal_of(r) == metal and r["fs"] == "raw"]
    if not rs:
        return None
    names = rs[0]["names"]
    sizes = sorted({r["size_requested"] for r in rs})
    orc = oracle_sobol(metal)
    loc = oracle_local(metal)
    cmap = LinearSegmentedColormap.from_list("seq", C["ramp"])
    blocks = []
    for m in ("gp", "saas"):
        A = np.full((len(names), len(sizes)), np.nan)
        for k, s in enumerate(sizes):
            v = [np.array(r["models"][m]["importance"]["median"]) for r in rs if r["size_requested"] == s and
                 m in r["models"]]
            if v:
                A[:, k] = np.mean(v, 0)
        blocks.append((MODEL_NAME[m], A, [str(s) for s in sizes]))
    extra = []
    if orc is not None:
        st = np.array(orc["ST"], float)
        extra.append(("oracle ST\n(all designs)", st / st.sum()))
    if loc is not None:
        st = np.mean([np.array(v["ST"], float) / max(np.sum(v["ST"]), 1e-12) for v in loc["anchors"]], 0)
        extra.append(("oracle ST\n(near the best)", st))
    ncol = sum(len(b[2]) for b in blocks) + len(extra)
    fig, ax = plt.subplots(figsize=(1.6 + 0.42 * ncol + 1.2, 0.26 * len(names) + 1.6))
    M = np.concatenate([b[1] for b in blocks] + [e[1][:, None] for e in extra], 1)
    vmax = np.nanquantile(M, 0.98)
    im = ax.imshow(M, aspect="auto", cmap=cmap, vmin=0, vmax=vmax, interpolation="nearest")
    xt, xl = [], []
    c0 = 0
    for title, A, cols in blocks:
        for k, c in enumerate(cols):
            xt.append(c0 + k)
            xl.append(c)
        ax.text(c0 + (len(cols) - 1) / 2, -1.0, title, ha="center", va="bottom", fontsize=7.5, color=C["text"])
        c0 += len(cols)
        ax.axvline(c0 - 0.5, color="white", lw=2.5)
    for title, _ in extra:
        xt.append(c0)
        xl.append(title)
        c0 += 1
        ax.axvline(c0 - 0.5, color="white", lw=2.5)
    ax.set_xticks(xt)
    ax.set_xticklabels(xl, fontsize=6.5)
    ax.set_yticks(range(len(names)))
    ax.set_yticklabels(names, fontsize=7)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(colors=C["muted"], length=0)
    cb = fig.colorbar(im, ax=ax, fraction=0.04, pad=0.02)
    cb.set_label("share of importance (columns sum to 1)", color=C["text"], fontsize=7)
    cb.ax.tick_params(labelsize=6.5, colors=C["muted"])
    cb.outline.set_visible(False)
    ax.set_xlabel("results the model was trained on (mean over the metal's campaigns)", color=C["text"])
    ax.set_title(f"{'Aluminum' if metal == 'al' else 'Copper'}: feature importances (inverse lengthscales, "
                 f"Ax's convention) against the oracle (simulated)", color=C["text"], fontsize=8.5, pad=22)
    fig.tight_layout()
    path = path or FIG / f"importance_{metal}.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def fig_draws(R, dataset, path=None):
    """SAAS's 16 draws: each input's share of importance in every draw, at each size, against GP's."""
    plt = plt_()
    rs = sorted([r for r in R if r["dataset"] == dataset and r["fs"] == "raw" and "saas" in r["models"]],
                key=lambda r: r["n"])
    if not rs:
        return None
    names = rs[0]["names"]
    fig, axes = plt.subplots(1, len(rs), figsize=(1.9 * len(rs) + 1.2, 0.24 * len(names) + 1.4), sharey=True,
                             squeeze=False)
    for k, r in enumerate(rs):
        ax = axes[0, k]
        style(ax)
        per = np.array(r["models"]["saas"]["importance"]["per_draw"], float)
        for j in range(len(names)):
            ax.scatter(per[:, j], np.full(len(per), j) + np.linspace(-0.25, 0.25, len(per)), s=5, color=C["saas"],
                       alpha=0.6, linewidth=0, zorder=3, label="SAAS, one draw" if (k == 0 and j == 0) else None)
        if "gp" in r["models"]:
            g = np.array(r["models"]["gp"]["importance"]["median"], float)
            ax.scatter(g, np.arange(len(names)), marker="|", s=60, color=C["gp"], linewidth=1.4, zorder=4,
                       label="GP" if k == 0 else None)
        ax.set_xlim(0, 1)
        ax.set_title(f"n = {r['n']}")
        ax.set_xlabel("share of importance")
        ax.set_yticks(range(len(names)))
        ax.set_yticklabels(names, fontsize=7)
        ax.invert_yaxis() if k == 0 else None
    h, l_ = axes[0, 0].get_legend_handles_labels()
    fig.legend(h, l_, loc="upper right", frameon=False, ncol=2)
    fig.suptitle(f"{dataset}: each input's importance in each of SAAS's 16 posterior draws (simulated)",
                 color=C["text"], fontsize=9, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    path = path or FIG / f"draws_{dataset}.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def pick_rows(R, fs="raw"):
    out = []
    for r in R:
        if r["fs"] != fs or "candidates" not in r:
            continue
        c = r["candidates"]
        rec = dict(dataset=r["dataset"], n=r["n"], metal=metal_of(r), n_cand=len(c["true_u"]),
                   best=c["best_true_u"], q90=c["q90_true_u"], frac_zero=c["frac_zero"], best_obs=c["best_obs"],
                   planner=[u for u in c["planner_pick_true_u"] if u is not None])
        for m, M in r["models"].items():
            if "picks" in M:
                rec[m] = M["picks"]["true_u"]
                rec[m + "_idx"] = M["picks"]["idx"]
                rec[m + "_rank"] = M["picks"]["rank_of_picks"]
                rec[m + "_rho_mu"] = M["picks"]["spearman_mu_vs_true"]
        if "gp_idx" in rec and "saas_idx" in rec:
            rec["shared"] = len(set(rec["gp_idx"]) & set(rec["saas_idx"]))
        pl = [j for j in c["planner_picks"] if j is not None]
        if pl:
            for m in ("gp", "saas"):
                if m + "_idx" in rec:
                    rec[m + "_matches_planner"] = len(set(pl) & set(rec[m + "_idx"]))
        out.append(rec)
    return sorted(out, key=lambda x: (x["metal"], x["dataset"], x["n"]))


def fig_picks(P, path=None):
    plt = plt_()
    P = [p for p in P if "gp" in p and "saas" in p]
    if not P:
        return None
    fig, ax = plt.subplots(figsize=(7.5, 0.28 * len(P) + 1.4))
    style(ax)
    for i, p in enumerate(P):
        ax.plot([0, p["best"]], [i, i], color=C["grid"], lw=4, solid_capstyle="round", zorder=1)
        ax.scatter([p["best"]], [i], marker="|", s=90, color=C["text"], linewidth=1.5, zorder=4,
                   label="best candidate on the list" if i == 0 else None)
        for k, u in enumerate(p["gp"]):
            ax.scatter([u], [i - 0.17], s=16, color=C["gp"], edgecolor="white", linewidth=0.5, zorder=3,
                       label="GP's three picks" if (i == 0 and k == 0) else None)
        for k, u in enumerate(p["saas"]):
            ax.scatter([u], [i + 0.17], s=16, color=C["saas"], edgecolor="white", linewidth=0.5, zorder=3,
                       label="SAAS's three picks" if (i == 0 and k == 0) else None)
    ax.set_yticks(range(len(P)))
    ax.set_yticklabels([f"{p['dataset']}  n = {p['n']}" for p in P], fontsize=6.5)
    ax.invert_yaxis()
    ax.set_xlabel("true utility of the pick (the oracle, mean of 8 draws)")
    ax.legend(loc="lower right", frameon=False)
    ax.set_title("The same candidate list, each model's three picks (expected improvement per dollar, as the "
                 "planners pick; simulated)", fontsize=8.5, color=C["text"])
    fig.tight_layout()
    path = path or FIG / "picks.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def fig_features(rows, path=None, check="logo", metric="rmse"):
    plt = plt_()
    fss = ("raw", "calphad", "elem", "featonly")
    X = [x for x in rows if x["check"] == check and x[metric] is not None]
    keys = sorted({(x["dataset"], x["n"]) for x in X if x["fs"] != "raw"})
    if not keys:
        return None
    fig, axes = plt.subplots(1, len(keys), figsize=(2.0 * len(keys) + 0.8, 2.8), squeeze=False, sharey=False)
    for k, (ds, n) in enumerate(keys):
        ax = axes[0, k]
        style(ax)
        for model, dx in (("gp", -0.12), ("saas", 0.12)):
            pts = [(i, x[metric]) for i, f in enumerate(fss) for x in X
                   if x["dataset"] == ds and x["n"] == n and x["fs"] == f and x["model"] == model]
            if pts:
                a = np.array(pts, float)
                ax.scatter(a[:, 0] + dx, a[:, 1], s=22, color=C[model], edgecolor="white", linewidth=0.5, zorder=3,
                           label=MODEL_NAME[model] if k == 0 else None)
        ax.set_xticks(range(len(fss)))
        ax.set_xticklabels(fss, rotation=30, fontsize=6.5)
        ax.set_xlim(-0.5, len(fss) - 0.5)
        ax.set_title(f"{ds}\nn = {n}", fontsize=7)
        if k == 0:
            ax.set_ylabel(f"{CHECK_NAME[check]} {METRIC_NAME[metric]}")
    h, l_ = axes[0, 0].get_legend_handles_labels()
    fig.legend(h, l_, loc="upper right", frameon=False, ncol=2)
    fig.suptitle(f"Feature sets: {CHECK_NAME[check]} {METRIC_NAME[metric]} (lower is better; simulated)",
                 fontsize=9, color=C["text"], x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    path = path or FIG / f"features_{check}_{metric}.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


# ===================================================================================================================
# collapse, timing, the LOO shortcut
# ===================================================================================================================
def collapse_rows(R):
    out = []
    for r in R:
        M = r["models"].get("saas")
        if not M:
            continue
        main = M["collapse"]
        folds = [c for f in M.get("logo", {}).get("folds", []) for c in f["collapse"]]
        fold_err = []
        for f in M.get("logo", {}).get("folds", []):
            te = np.array(f["test"], int)
            mu = np.array(M["logo"]["pred"]["mu"], float)[te]
            y = np.array(r["rows"]["y"], float)[te]
            fold_err.append(dict(collapsed=sum(c["collapsed"] for c in f["collapse"]),
                                 rmse=float(np.sqrt(np.mean((mu - y) ** 2))), n=len(te)))
        out.append(dict(dataset=r["dataset"], fs=r["fs"], n=r["n"], metal=metal_of(r),
                        main_collapsed=sum(c["collapsed"] for c in main), main_draws=len(main),
                        main_bare_fail=sum(c["bare_chol_fails"] for c in main),
                        main_cols=sorted({c["name"] for c in main if c["collapsed"]}),
                        min_ls=min(c["min_ls"] for c in main),
                        fold_collapsed=sum(c["collapsed"] for c in folds), fold_draws=len(folds),
                        fold_bare_fail=sum(c["bare_chol_fails"] for c in folds),
                        retries=len(M.get("retries") or []) + sum(len(f.get("retries") or [])
                                                                  for f in M.get("logo", {}).get("folds", [])),
                        fold_err=fold_err, nuts=M["fit"].get("nuts")))
    return out


def loocheck_rows():
    out = []
    for p in sorted(glob.glob(str(RES / "loocheck" / "*.json.xz"))):
        r = load(p)
        out.append(dict(dataset=r["dataset"], n=r["n"], model=r["model"], shortcut=r["shortcut"], refit=r["refit"],
                        mean_abs_mu_diff=r["mean_abs_mu_diff"], spearman_mu=r["spearman_mu"],
                        refit_wall_s=r["refit_wall_s"]))
    return out


def timing_rows(R):
    by = defaultdict(list)
    for r in R:
        for m, M in r["models"].items():
            by[(m, r["fs"], r["size_requested"], metal_of(r))].append(M["fit"].get("wall_s"))
    return {f"{k[0]}|{k[1]}|{k[2]}|{k[3]}": dict(median_s=float(np.median([v for v in vs if v is not None])),
                                                 fits=len(vs)) for k, vs in sorted(by.items())}


# ===================================================================================================================
def main(a=None):
    FIG.mkdir(exist_ok=True)
    R = results()
    rows = metric_rows(R)
    W = wins(rows)
    I = importance_rows(R)
    P = pick_rows(R)
    CL = collapse_rows(R)
    LC = loocheck_rows()
    T = timing_rows(R)
    ver = json.loads((RES / "verify.json").read_text()) if (RES / "verify.json").exists() else {}
    figs = []
    for ds in sorted({r["dataset"] for r in R}):
        figs.append(fig_parity(R, ds))
        figs.append(fig_draws(R, ds))
    for metal in ("al", "cu"):
        figs.append(fig_metrics(rows, metal))
        figs.append(fig_importance(R, metal))
    figs.append(fig_picks(P))
    figs.append(fig_features(rows))
    figs.append(fig_features(rows, metric="lpd"))
    summary = dict(metric_rows=rows, wins=W, importance=I, picks=P, collapse=CL, loocheck=LC, timing=T, verify=ver,
                   oracle_sobol={m: oracle_sobol(m) for m in ("al", "cu")},
                   oracle_local={m: oracle_local(m) for m in ("al", "cu")},
                   figures=[str(Path(f).relative_to(HERE)) for f in figs if f])
    (HERE / "summary.json").write_text(json.dumps(summary, indent=1, default=float))
    md = ["# Model check tables (generated by report.py; simulated)", ""]
    for ch in CHECKS:
        md += [f"## {CHECK_NAME[ch]}, raw inputs", "", "Bold: the better of the two models.", "",
               table_metrics(rows, ch), ""]
    md += ["## How often SAAS beats GP", "", "SAAS better / pairs (mean GP vs mean SAAS), by training size.", "",
           table_wins(W), ""]
    for fs in ("calphad", "elem", "featonly"):
        if any(x["fs"] == fs for x in rows):
            md += [f"## LOGO-CV, feature set {fs}", "", table_metrics(rows, "logo", fs), ""]
    md += ["## Importances", "", "| dataset | n | model | inputs for 90 % | lengthscales < 1 | top 5 | rho vs oracle ST "
           "| top-5 overlap | rho (model's Sobol) |", "|---|---:|---|---:|---:|---|---:|---:|---:|"]
    for x in sorted(I, key=lambda x: (x["dataset"], x["n"], x["model"])):
        md.append(f"| {x['dataset']} | {x['n']} | {x['model']} | {x['n90']} | {x['n_ls_below_1']} | "
                  f"{', '.join(x['top5'])} | {fmt(x.get('rho_vs_oracle_ST'), 2)} | {x.get('top5_overlap_oracle', '–')}"
                  f" | {fmt(x.get('rho_modelST_vs_oracle_ST'), 2)} |")
    md += ["", "## Picks on the same candidate list", "", "| dataset | n | candidates | zero share | best | GP's picks "
           "| SAAS's picks | planner's | shared |", "|---|---:|---:|---:|---:|---|---|---|---:|"]
    for p in P:
        md.append(f"| {p['dataset']} | {p['n']} | {p['n_cand']} | {fmt(p['frac_zero'], 2)} | {fmt(p['best'])} | "
                  f"{', '.join(fmt(u) for u in p.get('gp', []))} | {', '.join(fmt(u) for u in p.get('saas', []))} | "
                  f"{', '.join(fmt(u) for u in p['planner'])} | {p.get('shared', '–')} |")
    md += ["", "## SAAS collapse", "", "| dataset | fs | n | main: draws collapsed | main: bare Cholesky fails | "
           "LOGO folds: draws collapsed | bare fails | min lengthscale | jitter retries |",
           "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
    for c in CL:
        md.append(f"| {c['dataset']} | {c['fs']} | {c['n']} | {c['main_collapsed']}/{c['main_draws']} | "
                  f"{c['main_bare_fail']} | {c['fold_collapsed']}/{c['fold_draws']} | {c['fold_bare_fail']} | "
                  f"{c['min_ls']:.2g} | {c['retries']} |")
    if LC:
        md += ["", "## LOO shortcut against refitting for every point", "", "| dataset | n | model | RMSE shortcut | "
               "RMSE refit | LPD shortcut | LPD refit | cov. shortcut | cov. refit | mean abs diff of means | rho |",
               "|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for x in LC:
            md.append(f"| {x['dataset']} | {x['n']} | {x['model']} | {fmt(x['shortcut']['rmse'])} | "
                      f"{fmt(x['refit']['rmse'])} | {fmt(x['shortcut']['lpd'], 2)} | {fmt(x['refit']['lpd'], 2)} | "
                      f"{fmt(x['shortcut']['coverage95'], 2)} | {fmt(x['refit']['coverage95'], 2)} | "
                      f"{fmt(x['mean_abs_mu_diff'], 4)} | {fmt(x['spearman_mu'], 3)} |")
    md += ["", "## Fit times (median wall seconds of one fit, this runner)", "", "| model | features | n ≈ | metal | "
           "median s | fits |", "|---|---|---:|---|---:|---:|"]
    for k, v in T.items():
        m, f, s, mt = k.split("|")
        md.append(f"| {m} | {f} | {s} | {mt} | {v['median_s']:.1f} | {v['fits']} |")
    (HERE / "report.md").write_text("\n".join(md) + "\n")
    print("wrote report.md, summary.json and", len([f for f in figs if f]), "figures")


if __name__ == "__main__":
    main()
