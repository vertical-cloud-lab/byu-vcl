"""Tables and figures from ``modelcheck.py``'s results (``python modelcheck.py report``, or ``python report.py``).

Reads ``results/<dataset>/<feature set>/n<size>.json.xz``, ``results/loocheck/*.json.xz``, ``results/verify.json`` and
``results/oracle_sobol_{al,cu}.json`` (and ``oracle_local_{al,cu}.json`` if present), and writes ``report.md``,
``summary.json`` and the figures in ``figures/``. Everything is simulated.
"""
from __future__ import annotations

import glob
import json
from collections import Counter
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
        if parts[-2] in ("picks", "loocheck") or (fs is not None and parts[-2] != fs):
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
def baseline_rmse(r, ch, M):
    """The RMSE of predicting the training rows' mean (leave-one-out mean, the mean outside the held-out group, or
    the mean of the first n): the reference a model has to beat to know anything."""
    n = r["n"]
    y_all = np.array(r["rows"]["y"], float)
    y = y_all[:n]
    if ch == "loo":
        pred = (y.sum() - y) / (n - 1)
        return float(np.sqrt(np.mean((pred - y) ** 2)))
    if ch == "next":
        nx = np.array(r["next_rows"], int)
        return float(np.sqrt(np.mean((y.mean() - y_all[nx]) ** 2))) if len(nx) else None
    grp = np.array(r["groups"]["of_row"], int)
    done = np.array(M["logo"]["rows_scored"], int)
    pred = np.array([y[grp != grp[i]].mean() for i in done])
    return float(np.sqrt(np.mean((pred - y[done]) ** 2)))


def metric_rows(R):
    """One row per (dataset, feature set, n, model, check) with the check's metrics."""
    rows = []
    for r in R:
        for m, M in r["models"].items():
            for ch in CHECKS:
                if ch not in M:
                    continue
                mt = dict(M[ch]["metrics"], base_rmse=baseline_rmse(r, ch, M))
                rows.append(dict(dataset=r["dataset"], lab=r["lab"], policy=r["policy"], seed=r["seed"],
                                 metal=metal_of(r), fs=r["fs"], s=r["size_requested"], n=r["n"], d=r["d"], model=m,
                                 check=ch, **{k: mt.get(k) for k in ("rmse", "lpd", "coverage95", "spearman",
                                                                     "top_rmse", "top_bias", "top_n", "mean_sd",
                                                                     "base_rmse")},
                                 n_scored=mt.get("n")))
    return rows


def paired(rows, fs="raw", informative=False):
    """GP and SAAS side by side: {(dataset, n, check): {model: row}}. ``informative``: only checks whose targets are not
    all equal to the training mean (e.g. the conventional lab's first 10 results, all 0), which every model gets
    exactly right; the win counts and skills leave those out."""
    P = defaultdict(dict)
    for x in rows:
        if x["fs"] == fs:
            P[(x["dataset"], x["n"], x["check"])][x["model"]] = x
    out = {k: v for k, v in P.items() if "gp" in v and "saas" in v}
    if informative:
        out = {k: v for k, v in out.items() if v["gp"].get("base_rmse") is None or v["gp"]["base_rmse"] > 1e-9}
    return out


def table_metrics(rows, check, fs="raw"):
    P = paired(rows, fs)
    keys = sorted((k for k in P if k[2] == check), key=lambda k: (k[0].split("_")[-1], k[0], k[1]))
    out = [f"| dataset | n | RMSE, training mean | RMSE GP | RMSE SAAS | LPD GP | LPD SAAS | cov. GP | cov. SAAS | "
           f"rho GP | rho SAAS | top RMSE GP | top RMSE SAAS |",
           "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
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
        out.append(f"| {k[0]} | {k[1]} | {fmt(g.get('base_rmse'))} | " + " | ".join(cells) + " |")
    return "\n".join(out)


def wins(rows, fs="raw", metals=("al", "cu")):
    """How often SAAS beats GP, per check, metric and metal, by size bucket; and the medians of both."""
    P = paired(rows, fs, informative=True)
    out = {}
    for metal in metals:
        for ch in CHECKS:
            for m in ("rmse", "lpd", "spearman", "top_rmse"):
                by = defaultdict(list)
                for k, v in P.items():
                    if k[2] != ch or v["gp"]["metal"] != metal:
                        continue
                    a, b = v["gp"].get(m), v["saas"].get(m)
                    if a is None or b is None:
                        continue
                    by[v["gp"]["s"]].append((a, b))
                if by:
                    out[f"{metal}:{ch}:{m}"] = {
                        s: dict(pairs=len(ab), saas_better=int(sum(((b > a) if BETTER[m] > 0 else (b < a))
                                                                   for a, b in ab)),
                                median_gp=float(np.median([a for a, _ in ab])),
                                median_saas=float(np.median([b for _, b in ab])))
                        for s, ab in sorted(by.items())}
    return out


def table_wins(W):
    sizes = sorted({s for v in W.values() for s in v})
    head = "| metal | check | metric | " + " | ".join(f"n ≈ {s}" for s in sizes) + " |"
    out = [head, "|---|---|---|" + "---:|" * len(sizes)]
    for key, v in W.items():
        metal, ch, m = key.split(":")
        cells = []
        for s in sizes:
            if s in v:
                x = v[s]
                cells.append(f"{x['saas_better']}/{x['pairs']} ({fmt(x['median_gp'], 3)} vs "
                             f"{fmt(x['median_saas'], 3)})")
            else:
                cells.append("–")
        out.append(f"| {metal} | {CHECK_NAME[ch]} | {METRIC_NAME[m]} | " + " | ".join(cells) + " |")
    return "\n".join(out)


# ===================================================================================================================
# importances
# ===================================================================================================================
def settling(I):
    """How the importance ranking settles: Spearman's rho between a model's importances at one size and at the next,
    and at the largest size, per campaign; and, for SAAS, the median rho between pairs of its draws."""
    from scipy.stats import spearmanr
    out = []
    for ds in sorted({x["dataset"] for x in I}):
        for m in ("gp", "saas"):
            X = sorted([x for x in I if x["dataset"] == ds and x["model"] == m], key=lambda x: x["n"])
            for k, x in enumerate(X):
                rec = dict(dataset=ds, model=m, n=x["n"],
                           rho_next=float(spearmanr(x["imp"], X[k + 1]["imp"]).statistic) if k + 1 < len(X) else None,
                           rho_last=float(spearmanr(x["imp"], X[-1]["imp"]).statistic) if k + 1 < len(X) else None)
                out.append(rec)
    return out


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
    from scipy.stats import spearmanr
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
                rr = [spearmanr(per[a], per[b]).statistic for a in range(len(per)) for b in range(a + 1, len(per))]
                rec["draw_pair_rho_median"] = float(np.nanmedian(rr))
                rec["draw_top1_distinct"] = len(set(rec["draw_top1"]))
            loc = oracle_local(metal_of(r))
            if loc is not None and loc["names"] == r["names"] and loc["anchors"]:
                from scipy.stats import spearmanr
                stl = np.mean([[0.0 if v is None else v for v in a_["ST"]] for a_ in loc["anchors"]], 0)
                rec["rho_vs_local_ST"] = float(spearmanr(imp, stl).statistic)
                rec["top5_overlap_local"] = len(set(np.argsort(-imp)[:5]) & set(np.argsort(-stl)[:5]))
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
    elif len(rs) > 3:                                   # 25, 100 and the largest the campaign reached
        keep = [r for r in rs if r["size_requested"] in (25, 100)] + [rs[-1]]
        rs = sorted({id(r): r for r in keep}.values(), key=lambda r: r["n"])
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
            if m == "rmse":                                   # the baseline: predicting the training mean
                bv = defaultdict(list)
                for x in X:
                    if x["check"] == ch and x["model"] == "gp" and x.get("base_rmse") is not None:
                        bv[min((10, 25, 50, 100, 200, 400), key=lambda s: abs(s - x["n"]))].append(x["base_rmse"])
                if bv:
                    ss = sorted(bv)
                    ax.plot(ss, [np.median(bv[s]) for s in ss], color=C["diag"], lw=1.4, ls="--", zorder=2,
                            label="predicting the training mean, median" if (i == 0 and j == 0) else None)
            if m == "lpd":                                    # a few tiny-n folds score -100 or worse
                ax.set_yscale("symlog", linthresh=1.0)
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
    fig.legend(h, l_, loc="lower center", frameon=False, ncol=3)
    fig.suptitle(f"{'Aluminum' if metal == 'al' else 'Copper'}, {fs} inputs: thin lines one campaign each "
                 f"({len(dsets)}), thick the median (simulated)", color=C["text"], fontsize=9, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0.04, 1, 0.96))
    path = path or FIG / f"metrics_{metal}{'' if fs == 'raw' else '_' + fs}.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


def fig_importance(R, metal, path=None, dataset=None):
    """Heatmap: inputs (rows) by training size (columns), GP's and SAAS's importances (Ax's convention, normalized),
    averaged over the campaigns of the metal (or one campaign's); and the oracle's total Sobol indices, normalized, as
    the last columns."""
    plt = plt_()
    from matplotlib.colors import LinearSegmentedColormap
    rs = [r for r in R if metal_of(r) == metal and r["fs"] == "raw" and (dataset is None or r["dataset"] == dataset)]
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
        extra.append(("oracle,\nall\ndesigns", st / st.sum()))
    if loc is not None:
        st = np.mean([np.array([0.0 if x is None else x for x in v["ST"]], float)
                      / max(sum(x for x in v["ST"] if x is not None), 1e-12) for v in loc["anchors"]], 0)
        extra.append(("oracle,\nnear\nthe best", st))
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
    ax.set_xlabel("results the model was trained on" + (" (mean over the metal's campaigns)" if dataset is None
                                                         else f" ({dataset})"), color=C["text"])
    ax.set_title(f"{'Aluminum' if metal == 'al' else 'Copper'}: feature importances\n(inverse lengthscales, "
                 f"Ax's convention)\nagainst the oracle's Sobol indices (simulated)", color=C["text"], fontsize=8,
                 pad=24)
    fig.tight_layout()
    path = path or FIG / (f"importance_{metal}.png" if dataset is None else f"importance_{dataset}.png")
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


def fig_ninputs(I, path=None):
    """Inputs that hold 90 % of each model's importance, and inputs with a median lengthscale below 1 (the function
    varies within the input's range), against the size; the oracle's count of inputs with a total Sobol index above
    0.05 (all designs, and near the best) as reference lines."""
    plt = plt_()
    fig, axes = plt.subplots(2, 2, figsize=(8.4, 5.2), squeeze=False)
    for i, metal in enumerate(("al", "cu")):
        X = [x for x in I if x["metal"] == metal]
        if not X:
            continue
        orc = oracle_sobol(metal)
        loc = oracle_local(metal)
        for j, (k, lab) in enumerate((("n90", "inputs holding 90 % of the importance"),
                                      ("n_ls_below_1", "inputs with median lengthscale < 1"))):
            ax = axes[i, j]
            style(ax)
            for m in ("gp", "saas"):
                for ds in sorted({x["dataset"] for x in X}):
                    pts = sorted((x["n"], x[k]) for x in X if x["dataset"] == ds and x["model"] == m)
                    if pts:
                        a = np.array(pts, float)
                        ax.plot(a[:, 0], a[:, 1], color=C[m], lw=0.8, alpha=0.5, marker="o", ms=2.5, zorder=2,
                                label=MODEL_NAME[m] if ds == sorted({x["dataset"] for x in X})[0] else None)
            if orc is not None:
                n_o = int((np.array(orc["ST"]) > 0.05).sum())
                ax.axhline(n_o, color=C["text"], lw=0.9, ls="--", zorder=1)
                ax.text(1.0, n_o, f" oracle, all designs: {n_o}", transform=ax.get_yaxis_transform(), fontsize=6.5,
                        va="center", ha="left", color=C["text"])
            if loc is not None and loc["anchors"]:
                n_l = np.mean([sum(1 for v in a_["ST"] if v is not None and v > 0.05) for a_ in loc["anchors"]])
                ax.axhline(n_l, color=C["muted"], lw=0.9, ls=":", zorder=1)
                ax.text(1.0, n_l, f" oracle, near the best: {n_l:.1f}", transform=ax.get_yaxis_transform(),
                        fontsize=6.5, va="center", ha="left", color=C["muted"])
            ax.set_xscale("log")
            ax.set_xticks([10, 25, 50, 100, 200, 400])
            ax.set_xticklabels(["10", "25", "50", "100", "200", "400"])
            ax.set_ylim(0, (23 if metal == "al" else 14) + 1)
            ax.set_title(f"{'Aluminum (23 inputs)' if metal == 'al' else 'Copper (14 inputs)'}:\n{lab}", fontsize=7.5)
            if i == 1:
                ax.set_xlabel("results the model was trained on")
    h, l_ = axes[0, 0].get_legend_handles_labels()
    fig.legend(h, l_, loc="lower center", frameon=False, ncol=2)
    fig.suptitle("How many inputs each model uses, against how many move the oracle's utility (total Sobol index "
                 "> 0.05; simulated)", fontsize=8.5, color=C["text"], x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0.05, 0.9, 0.95))
    path = path or FIG / "ninputs.png"
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


BINS = ((0, 10), (10, 25), (25, 50), (50, 100), (100, 200), (200, 400), (400, 10 ** 6))


def floor_rows():
    """From the reruns' decision records: how often the planner's acquisition had nothing to go on. EI is clamped at
    1e-12 (``policies3.GPBO3.propose``), so when every candidate's EI is at the clamp, EI per dollar picks the cheapest
    candidates whatever the model says. Also the incumbent the EI is measured against, and the designs in flight."""
    out = []
    for f in sorted(glob.glob(str(HERE / "data" / "*.json.xz"))):
        d = load(f)
        cfg = d["cfg"]
        for key, c in d["campaigns"].items():
            dec = c["decisions"]
            if len(dec) < 5:
                continue
            n = np.array([x["n"] for x in dec])
            ei = np.array([max(p_["ei"] for p_ in x["picks"]) if x["picks"] else np.nan for x in dec])
            inf = np.array([x.get("n_inflight", np.nan) for x in dec], float)
            best = np.array([x.get("best", np.nan) for x in dec], float)
            for lo, hi in BINS:
                m = (n >= lo) & (n < hi)
                if m.sum():
                    out.append(dict(dataset=f"{cfg['lab']}_{cfg['policy']}_s{cfg['seed']}_{'al' if key == 'flaime_al' else 'cu'}",
                                    lo=lo, hi=hi, decisions=int(m.sum()), ei_floor=float(np.mean(ei[m] <= 1e-11)),
                                    inflight_median=float(np.nanmedian(inf[m])), best_median=float(np.nanmedian(best[m]))))
    return out


def truth_rows():
    p = RES / "truth_rows.json"
    return json.loads(p.read_text()) if p.exists() else {}


def fig_truth(TR, path=None):
    """Measured utility (what the planners fit) against the oracle's expected utility of the same design."""
    plt = plt_()
    names = [n for n in ("vertical_gpbo_s0_al", "vertical_gpbo_s0_cu", "vertical_saasbo_s1_al") if n in TR]
    if not names:
        return None
    fig, axes = plt.subplots(1, len(names), figsize=(3.0 * len(names), 3.1), squeeze=False)
    for k, nm in enumerate(names):
        ax = axes[0, k]
        style(ax)
        y, t = np.array(TR[nm]["y"], float), np.array(TR[nm]["true_u"], float)
        ax.scatter(t, y, s=9, color=C["gp"] if "gpbo" in nm else C["saas"], edgecolor="white", linewidth=0.3,
                   alpha=0.8, zorder=3)
        ax.plot([0, 1], [0, 1], color=C["diag"], lw=0.8, ls="--", zorder=1)
        r_ = np.corrcoef(y, t)[0, 1] if np.std(t) > 0 and np.std(y) > 0 else float("nan")
        ax.text(0.03, 0.97, f"{len(y)} rows, r = {r_:.2f}\nmeasured > 0, true 0: {int(((y > 0) & (t <= 0)).sum())}"
                f"\nmeasured 0, true > 0: {int(((y <= 0) & (t > 0)).sum())}", transform=ax.transAxes, va="top",
                fontsize=6.5, color=C["text"])
        ax.set_xlim(-0.03, 1)
        ax.set_ylim(-0.03, 1)
        ax.set_xlabel("oracle's expected utility of the design")
        if k == 0:
            ax.set_ylabel("measured utility (what the models fit)")
        ax.set_title(nm, fontsize=7.5)
    fig.suptitle("The measured utility is a noisy, gated copy of the truth (simulated)", fontsize=8.5,
                 color=C["text"], x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    path = path or FIG / "truth.png"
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
        rec["n_inflight"] = c.get("n_inflight")
        for m, M in r["models"].items():
            if "picks" in M:
                rec[m] = M["picks"]["true_u"]
                rec[m + "_idx"] = M["picks"]["idx"]
                rec[m + "_rank"] = M["picks"]["rank_of_picks"]
                rec[m + "_rho_mu"] = M["picks"]["spearman_mu_vs_true"]
            if "picks_no_inflight" in M:
                rec[m + "_free"] = M["picks_no_inflight"]["true_u"]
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
    """Two panels on the same rows: the planners' rule, and EI against the best posterior mean without the designs in
    flight (picks2). Each dot is one pick; the tick is the best candidate on the list."""
    plt = plt_()
    P = [p for p in P if "gp" in p and "saas" in p]
    if not P:
        return None
    pv = {}
    if (RES / "picks_variants.json").exists():
        for x in json.loads((RES / "picks_variants.json").read_text()):
            pv[(x["dataset"], x["n"])] = x
    panels = [("The planners' rule:\nEI per dollar against the largest measured value", lambda p, m: p[m])]
    if pv:
        panels.append(("A noise-aware incumbent:\nEI against the largest posterior mean, no designs in flight",
                       lambda p, m: pv.get((p["dataset"], p["n"]), {}).get(f"{m}_ei_plugin_no_inflight")))
    fig, axes = plt.subplots(1, len(panels), figsize=(4.6 * len(panels) + 1.6, 0.30 * len(P) + 1.7), sharey=True,
                             squeeze=False)
    for a, (title, get) in enumerate(panels):
        ax = axes[0, a]
        style(ax)
        for i, p in enumerate(P):
            ax.plot([0, p["best"]], [i, i], color=C["grid"], lw=4, solid_capstyle="round", zorder=1)
            ax.scatter([p["best"]], [i], marker="|", s=90, color=C["text"], linewidth=1.5, zorder=4,
                       label="best candidate on the list" if i == 0 else None)
            for m, dy, lab in (("gp", -0.17, "GP's three picks"), ("saas", 0.17, "SAAS's three picks")):
                us = get(p, m)
                if us is None:
                    continue
                ax.scatter(us, [i + dy] * len(us), s=16, color=C[m], edgecolor="white", linewidth=0.5, zorder=3,
                           label=lab if i == 0 else None)
        ax.set_yticks(range(len(P)))
        ax.set_yticklabels([f"{p['dataset']}  n = {p['n']}" for p in P], fontsize=6.5)
        ax.set_xlabel("true utility of the pick (oracle, mean of 8 draws)", fontsize=7.5)
        ax.set_title(title, fontsize=8, color=C["text"])
        ax.set_xlim(-0.03, 0.85)
    axes[0, 0].invert_yaxis()
    h, l = axes[0, 0].get_legend_handles_labels()
    fig.legend(h, l, loc="lower center", ncol=3, frameon=False, fontsize=7.5)
    H = fig.get_figheight()                         # margins in inches, so a tall figure keeps them small
    fig.suptitle("The same candidate lists, picked by each model (simulated)", fontsize=9, color=C["text"],
                 y=1 - 0.10 / H)
    fig.tight_layout(rect=(0, 0.40 / H, 1, 1 - 0.40 / H))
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
                        main_below_0_01=sum(c["min_ls"] < 0.01 for c in main),
                        main_below_0_1=sum(c["min_ls"] < 0.1 for c in main),
                        fold_below_0_01=sum(c["min_ls"] < 0.01 for c in folds),
                        main_short_cols=sorted({c["name"] for c in main if c["min_ls"] < 0.01}),
                        fold_collapsed=sum(c["collapsed"] for c in folds), fold_draws=len(folds),
                        fold_bare_fail=sum(c["bare_chol_fails"] for c in folds),
                        retries=len(M.get("retries") or []) + sum(len(f.get("retries") or [])
                                                                  for f in M.get("logo", {}).get("folds", [])),
                        fold_err=fold_err, nuts=M["fit"].get("nuts"), **one_input(r, M)))
    return out


def one_input(r, M):
    """Collapse onto one input: the draws whose largest normalized importance (inverse lengthscale) is over half the
    total, and the inputs they single out."""
    pd_ = np.array(M["importance"]["per_draw"], float)
    pd_ = pd_ / pd_.sum(axis=1, keepdims=True)
    top = pd_.max(axis=1)
    who = [r["names"][j] for j in pd_.argmax(axis=1)[top > 0.5]]
    c = Counter(who)
    return dict(one_input_draws=int((top > 0.5).sum()), one_input_cols=", ".join(f"{k} ({v})" for k, v in c.most_common()),
                top_share_median=float(np.median(top)))


def hyper_rows(R):
    """What each fit says about the data: the share of the (standardized) variance it puts in noise, how many inputs
    it switches on, and, for SAAS, how the 16 draws split between a noise mode and a short-lengthscale mode, and the
    chain's diagnostics."""
    out = []
    for r in R:
        for m, M in r["models"].items():
            sp = M["model"]
            ls = np.array(sp["ls"], float)
            os_ = np.array(sp["outputscale"], float).reshape(-1)
            nz = np.array(sp["noise"], float).reshape(-1)
            share = nz * (float(sp.get("s_ot", 1.0)) ** 2)   # the targets are standardized: noise is a share of y's variance
            rec = dict(dataset=r["dataset"], fs=r["fs"], n=r["n"], metal=metal_of(r), model=m, d=r["d"],
                       noise_share_median=float(np.median(share)), noise_share=share.round(4).tolist(),
                       draws_noise_mode=int((share > 0.5).sum()), draws=int(len(share)),
                       min_ls_median=float(np.median(ls.min(1))),
                       n_ls_below_0_1=float(np.median((ls < 0.1).sum(1))),
                       n_ls_below_1=float(np.median((ls < 1.0).sum(1))),
                       y_zero_share=float(np.mean(np.array(r["rows"]["y"][:r["n"]]) <= 0)))
            nuts = M["fit"].get("nuts")
            if nuts:
                rec.update(r_hat_max=nuts.get("r_hat_max"), n_eff_min=nuts.get("n_eff_min"),
                           divergences=nuts.get("divergences"), at_max_depth=(nuts.get("tree_depth") or {}).get("at_max"),
                           fit_s=M["fit"].get("wall_s"))
            out.append(rec)
    return out


def logo_kind_rows(R, fs="raw"):
    """LOGO-CV split by fold: the rows of held-out big families against the 'other families' fold (families the model
    has never seen), RMSE, mean LPD and rank correlation of each."""
    from scipy.stats import spearmanr
    out = []
    for r in R:
        if r["fs"] != fs:
            continue
        grp = np.array(r["groups"]["of_row"], int)
        kinds = np.array([r["groups"]["labels"][g]["kind"] for g in grp])
        y = np.array(r["rows"]["y"][:r["n"]], float)
        for m, M in r["models"].items():
            if "logo" not in M:
                continue
            mu = np.array(M["logo"]["pred"]["mu"], float)
            lpd = np.array(M["logo"]["pred"]["lpd"], float)
            done = np.zeros(len(y), bool)
            done[np.array(M["logo"]["rows_scored"], int)] = True
            for kd in ("family", "others", "cluster"):
                sel = done & (kinds == kd)
                if sel.sum() >= 3:
                    out.append(dict(dataset=r["dataset"], n=r["n"], model=m, kind=kd, rows=int(sel.sum()),
                                    rmse=float(np.sqrt(np.mean((mu[sel] - y[sel]) ** 2))),
                                    lpd=float(np.mean(lpd[sel])),
                                    spearman=float(spearmanr(mu[sel], y[sel]).statistic)
                                    if np.std(y[sel]) > 0 and np.std(mu[sel]) > 0 else None,
                                    sd_y=float(np.std(y[sel]))))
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
    """CPU seconds of one fit (the main fit and every LOGO fold's), by model, feature set, size and metal. CPU time,
    not wall time: the runner's cores were shared between up to four processes each for much of the run."""
    by = defaultdict(list)
    for r in R:
        for m, M in r["models"].items():
            fits = [M["fit"]] + [f["fit"] for f in M.get("logo", {}).get("folds", [])]
            by[(m, r["fs"], r["size_requested"], metal_of(r))] += [f.get("cpu_s") for f in fits
                                                                   if f.get("cpu_s") is not None]
    return {f"{k[0]}|{k[1]}|{k[2]}|{k[3]}": dict(median_s=float(np.median(vs)), fits=len(vs))
            for k, vs in sorted(by.items()) if vs}


def key_numbers(rows, I, H, FL, TR, PV, PA):
    """The handful of aggregates the README quotes, by metal (raw inputs)."""
    out = {}
    P = paired(rows, informative=True)
    for metal in ("al", "cu"):
        k = {}
        for ch in CHECKS:
            for m in ("rmse", "lpd", "spearman", "top_rmse"):
                pairs = [(v["gp"][m], v["saas"][m]) for kk, v in P.items() if kk[2] == ch and v["gp"]["metal"] == metal
                         and v["gp"][m] is not None and v["saas"][m] is not None]
                if pairs:
                    a = np.array(pairs, float)
                    better = (a[:, 1] > a[:, 0]) if BETTER[m] > 0 else (a[:, 1] < a[:, 0])
                    k[f"{ch}_{m}"] = dict(pairs=len(a), saas_better=int(better.sum()),
                                          median_diff_saas_minus_gp=float(np.median(a[:, 1] - a[:, 0])))
            base = [(v["gp"]["base_rmse"], v["gp"]["rmse"], v["saas"]["rmse"]) for kk, v in P.items()
                    if kk[2] == ch and v["gp"]["metal"] == metal and v["gp"].get("base_rmse") is not None]
            if base:
                b = np.array(base, float)
                k[f"{ch}_beats_mean"] = dict(gp=int((b[:, 1] < b[:, 0]).sum()), saas=int((b[:, 2] < b[:, 0]).sum()),
                                             of=len(b), median_skill_gp=float(np.median(1 - b[:, 1] / b[:, 0])),
                                             median_skill_saas=float(np.median(1 - b[:, 2] / b[:, 0])))
        hs = [h for h in H if h["metal"] == metal and h["fs"] == "raw"]
        for m in ("gp", "saas"):
            big = [h["noise_share_median"] for h in hs if h["model"] == m and h["n"] >= 90]
            if big:
                k[f"noise_share_n100plus_{m}"] = [round(min(big), 2), round(max(big), 2)]
        sa = [h for h in hs if h["model"] == "saas"]
        if sa:
            k["saas_rhat_max"] = float(np.nanmax([h.get("r_hat_max") or np.nan for h in sa]))
            k["saas_draws_noise_mode_n100plus"] = [f"{h['draws_noise_mode']}/{h['draws']}" for h in sa if h["n"] >= 90]
        ii = [x for x in I if x["metal"] == metal and x["model"] == "saas" and x.get("draw_pair_rho_median") is not None]
        if ii:
            k["saas_draw_pair_rho_median"] = float(np.median([x["draw_pair_rho_median"] for x in ii]))
            k["saas_draw_top1_distinct_median"] = float(np.median([x["draw_top1_distinct"] for x in ii]))
        for m in ("gp", "saas"):
            xx = [x for x in I if x["metal"] == metal and x["model"] == m and x["n"] >= 90]
            if xx:
                k[f"rho_local_n100plus_{m}"] = float(np.median([x.get("rho_vs_local_ST", np.nan) for x in xx]))
                k[f"rho_global_n100plus_{m}"] = float(np.median([x.get("rho_vs_oracle_ST", np.nan) for x in xx]))
                k[f"n90_n100plus_{m}"] = float(np.median([x["n90"] for x in xx]))
                k[f"ls_below_1_n100plus_{m}"] = float(np.median([x["n_ls_below_1"] for x in xx]))
        orc, loc = oracle_sobol(metal), oracle_local(metal)
        if orc:
            k["oracle_inputs_ST_over_0_05"] = int((np.array(orc["ST"]) > 0.05).sum())
            k["oracle_sum_S1"] = float(np.sum(orc["S1"]))
            k["oracle_sum_ST"] = float(np.sum(orc["ST"]))
            k["oracle_zero_share"] = orc["frac_zero"]
        if loc and loc["anchors"]:
            k["local_inputs_ST_over_0_05"] = [sum(1 for v in a_["ST"] if v is not None and v > 0.05) for a_ in loc["anchors"]]
            k["local_zero_share"] = [round(a_["frac_zero"], 2) for a_ in loc["anchors"]]
        fl = [x for x in FL if x["dataset"].endswith("_" + metal)]
        if fl:
            k["ei_clamp"] = {f"{x['dataset']} {x['lo']}-{x['hi'] if x['hi'] < 10 ** 6 else ''}": round(x["ei_floor"], 2)
                             for x in fl if x["ei_floor"] > 0}
        tr = {nm: v for nm, v in TR.items() if nm.endswith("_" + metal)}
        if tr:
            k["measured_vs_true_r"] = {nm: round(float(np.corrcoef(v["y"], v["true_u"])[0, 1]), 2) for nm, v in tr.items()
                                       if np.std(v["true_u"]) > 0}
        pa = [x for x in PA if x["dataset"].endswith("_" + metal)]
        if pa:
            for m in ("gp", "saas"):
                for rule in ("planner_rule", "planner_rule_no_inflight", "ei_plugin", "ei_plugin_no_inflight",
                             "greedy"):
                    v = [np.mean(x["models"][m][f"{rule}_true_u"]) for x in pa if m in x["models"]]
                    if v:
                        k[f"picks_{m}_{rule}_mean_true_u"] = round(float(np.mean(v)), 3)
                hit = [np.mean(np.array(x["models"][m]["planner_rule_true_u"]) > 0) for x in pa if m in x["models"]]
                if hit:
                    k[f"picks_{m}_planner_rule_share_nonzero"] = round(float(np.mean(hit)), 2)
                k[f"picks_{m}_decisions"] = sum(1 for x in pa if m in x["models"])
            k["picks_best_candidate_mean_true_u"] = round(float(np.mean([max(x["true_u"]) for x in pa])), 3)
            k["picks_ei_at_clamp_share"] = {m: round(float(np.mean([x["models"][m]["ei_at_clamp"] for x in pa
                                                                       if m in x["models"]])), 2)
                                            for m in ("gp", "saas")}
        out[metal] = k
    return out


def win_groups(rows, fs="raw"):
    """SAAS against GP by group of campaigns (metal, lab, the planner that made the data, size band): for each check and
    metric, how many (dataset, size) pairs SAAS wins, the median difference, and how often each beats the training
    mean. The README's prediction table."""
    P = paired(rows, fs, informative=True)
    groups = {}
    for (ds, n, ch), v in P.items():
        lab, pol, seed, metal = ds.split("_")
        for gk in (f"{metal} all", f"{metal} {lab} {pol}", f"{metal} n<=50" if n <= 55 else f"{metal} n>=100",
                   f"{metal} {seed}"):
            groups.setdefault(gk, {}).setdefault(ch, []).append(v)
    out = {}
    for gk, by in sorted(groups.items()):
        o = {}
        for ch, vs in by.items():
            for m in ("rmse", "lpd", "spearman", "top_rmse"):
                pr = [(v["gp"][m], v["saas"][m]) for v in vs if v["gp"][m] is not None and v["saas"][m] is not None]
                if not pr:
                    continue
                a = np.array(pr, float)
                better = (a[:, 1] > a[:, 0]) if BETTER[m] > 0 else (a[:, 1] < a[:, 0])
                o[f"{ch}_{m}"] = f"{int(better.sum())}/{len(a)} (median diff {np.median(a[:, 1] - a[:, 0]):+.3f})"
            b = [(v["gp"]["base_rmse"], v["gp"]["rmse"], v["saas"]["rmse"]) for v in vs
                 if v["gp"].get("base_rmse") is not None]
            if b:
                b = np.array(b, float)
                o[f"{ch}_beats_mean"] = (f"GP {int((b[:, 1] < b[:, 0]).sum())}/{len(b)} "
                                         f"(median skill {np.median(1 - b[:, 1] / b[:, 0]):+.0%}), "
                                         f"SAAS {int((b[:, 2] < b[:, 0]).sum())}/{len(b)} "
                                         f"(median skill {np.median(1 - b[:, 2] / b[:, 0]):+.0%})")
        out[gk] = o
    return out


def picksall_rows():
    out = []
    for f in sorted(glob.glob(str(RES / "*" / "picks" / "n*.json.xz"))):
        try:
            out.append(load(f))
        except Exception:
            pass
    return out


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
    H = hyper_rows(R)
    ver = json.loads((RES / "verify.json").read_text()) if (RES / "verify.json").exists() else {}
    figs = []
    for ds in sorted({r["dataset"] for r in R}):
        figs.append(fig_parity(R, ds))
        figs.append(fig_draws(R, ds))
        figs.append(fig_importance(R, ds.split("_")[-1], dataset=ds))
    for metal in ("al", "cu"):
        figs.append(fig_metrics(rows, metal))
        figs.append(fig_importance(R, metal))
    figs.append(fig_picks(P))
    figs.append(fig_ninputs(I))
    TR = truth_rows()
    figs.append(fig_truth(TR))
    figs.append(fig_features(rows))
    figs.append(fig_features(rows, metric="lpd"))
    summary = dict(metric_rows=rows, wins=W, importance=I, picks=P, collapse=CL, loocheck=LC, timing=T, hyper=H,
                   verify=ver,
                   oracle_sobol={m: oracle_sobol(m) for m in ("al", "cu")},
                   oracle_local={m: oracle_local(m) for m in ("al", "cu")},
                   figures=[str(Path(f).relative_to(HERE)) for f in figs if f])
    md = ["# Model check tables (generated by report.py; simulated)", ""]
    for ch in CHECKS:
        md += [f"## {CHECK_NAME[ch]}, raw inputs", "", "Bold: the better of the two models.", "",
               table_metrics(rows, ch), ""]
    md += ["## How often SAAS beats GP", "", "SAAS better / pairs (median GP vs median SAAS), by training size.", "",
           table_wins(W), ""]
    for fs in ("calphad", "elem", "featonly"):
        if any(x["fs"] == fs for x in rows):
            md += [f"## LOGO-CV, feature set {fs}", "", table_metrics(rows, "logo", fs), ""]
    md += ["## Importances", "", "rho: Spearman's rank correlation of the model's importances with the oracle's total "
           "Sobol indices, over all designs and near the best alloys (`oracle_local`).", "",
           "| dataset | n | model | inputs for 90 % | lengthscales < 1 | top 5 | rho vs oracle ST | top-5 overlap | "
           "rho vs ST near the best | top-5 overlap | rho (model's own Sobol vs oracle) |",
           "|---|---:|---|---:|---:|---|---:|---:|---:|---:|---:|"]
    for x in sorted(I, key=lambda x: (x["dataset"], x["n"], x["model"])):
        md.append(f"| {x['dataset']} | {x['n']} | {x['model']} | {x['n90']} | {x['n_ls_below_1']} | "
                  f"{', '.join(x['top5'])} | {fmt(x.get('rho_vs_oracle_ST'), 2)} | {x.get('top5_overlap_oracle', '–')}"
                  f" | {fmt(x.get('rho_vs_local_ST'), 2)} | {x.get('top5_overlap_local', '–')} | "
                  f"{fmt(x.get('rho_modelST_vs_oracle_ST'), 2)} |")
    ST_ = settling(I)
    summary["settling"] = ST_
    md += ["", "### How the ranking settles", "", "Spearman's rho between a model's importances at one size and at the "
           "next size, and at the largest size the campaign reached; for SAAS at each size, the median rho between "
           "pairs of its 16 draws and how many different inputs its draws rank first.", "",
           "| dataset | model | n | rho with the next size | rho with the largest | SAAS draws: median pair rho | "
           "SAAS draws: distinct top inputs |", "|---|---|---:|---:|---:|---:|---:|"]
    for x in ST_:
        imp = next((i for i in I if i["dataset"] == x["dataset"] and i["model"] == x["model"] and i["n"] == x["n"]),
                   {})
        md.append(f"| {x['dataset']} | {x['model']} | {x['n']} | {fmt(x['rho_next'], 2)} | {fmt(x['rho_last'], 2)} | "
                  f"{fmt(imp.get('draw_pair_rho_median'), 2)} | {imp.get('draw_top1_distinct', '–')} |")
    md += ["", "## Picks on the same candidate list", "", "True utility of each model's three picks (the oracle, "
           "mean of 8 draws); 'no in-flight' is the same without the planner's in-flight designs, most of them stale "
           "(issue 591).", "", "| dataset | n | candidates | zero share | best | in flight | GP's picks | SAAS's picks | "
           "planner's | shared | GP, no in-flight | SAAS, no in-flight |",
           "|---|---:|---:|---:|---:|---:|---|---|---|---:|---|---|"]
    for p in P:
        md.append(f"| {p['dataset']} | {p['n']} | {p['n_cand']} | {fmt(p['frac_zero'], 2)} | {fmt(p['best'])} | "
                  f"{p.get('n_inflight', '–')} | {', '.join(fmt(u) for u in p.get('gp', []))} | "
                  f"{', '.join(fmt(u) for u in p.get('saas', []))} | {', '.join(fmt(u) for u in p['planner'])} | "
                  f"{p.get('shared', '–')} | {', '.join(fmt(u) for u in p.get('gp_free', []))} | "
                  f"{', '.join(fmt(u) for u in p.get('saas_free', []))} |")
    LK = logo_kind_rows(R)
    summary["logo_by_kind"] = LK
    if LK:
        md += ["", "## LOGO-CV by fold", "", "Held-out big families ('family') against the 'other families' fold "
               "(families never seen in training). sd(y): the spread of the measured values in those rows, the RMSE of "
               "always predicting their mean.", "",
               "| dataset | n | rows | sd(y) | fold | RMSE GP | RMSE SAAS | LPD GP | LPD SAAS | rho GP | rho SAAS |",
               "|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|"]
        keys = sorted({(x["dataset"], x["n"], x["kind"]) for x in LK}, key=lambda k: (k[0].split("_")[-1], k[0], k[1], k[2]))
        for k in keys:
            g = next((x for x in LK if (x["dataset"], x["n"], x["kind"]) == k and x["model"] == "gp"), None)
            sa = next((x for x in LK if (x["dataset"], x["n"], x["kind"]) == k and x["model"] == "saas"), None)
            if g is None or sa is None:
                continue
            md.append(f"| {k[0]} | {k[1]} | {g['rows']} | {g['sd_y']:.3f} | {k[2]} | {fmt(g['rmse'])} | "
                      f"{fmt(sa['rmse'])} | {fmt(g['lpd'], 2)} | {fmt(sa['lpd'], 2)} | {fmt(g['spearman'], 2)} | "
                      f"{fmt(sa['spearman'], 2)} |")
    FL = floor_rows()
    summary["ei_floor"] = FL
    if FL:
        md += ["", "## How often the acquisition had nothing to go on", "", "Share of the planner's own decisions (the "
               "reruns' records) at which every candidate's expected improvement was at the 1e-12 clamp, so that EI per "
               "dollar picked the cheapest candidates; by the number of results the planner had. Also the median "
               "number of designs in flight (the kriging believer's extra rows) and the incumbent EI is measured "
               "against (the largest measured utility so far).", "",
               "| dataset | results | decisions | EI at the clamp | in flight (median) | incumbent (median) |",
               "|---|---|---:|---:|---:|---:|"]
        for x in FL:
            md.append(f"| {x['dataset']} | {x['lo']}–{x['hi'] if x['hi'] < 10 ** 6 else ''} | {x['decisions']} | "
                      f"{x['ei_floor']:.2f} | {x['inflight_median']:.0f} | {x['best_median']:.3f} |")
    if TR:
        md += ["", "## How much of the measured utility belongs to the design", "", "The oracle's expected utility of "
               "each row's design (mean of 8 draws of the process scatter) against the utility the planner measured.",
               "", "| dataset | rows | r | measured > 0, true 0 | measured 0, true > 0 | zero share measured | zero share "
               "true |", "|---|---:|---:|---:|---:|---:|---:|"]
        for nm, v in sorted(TR.items()):
            y, t = np.array(v["y"], float), np.array(v["true_u"], float)
            r_ = np.corrcoef(y, t)[0, 1] if np.std(t) > 0 and np.std(y) > 0 else float("nan")
            md.append(f"| {nm} | {len(y)} | {r_:.2f} | {int(((y > 0) & (t <= 0)).sum())} | "
                      f"{int(((y <= 0) & (t > 0)).sum())} | {np.mean(y <= 0):.2f} | {np.mean(t <= 0):.2f} |")
    md += ["", "## What the fits say about the data", "", "Noise share: the fitted noise variance as a share of the "
           "targets' variance (the targets are standardized, so this is the share the model leaves unexplained); for "
           "SAAS the median over its 16 draws, and how many draws leave more than half unexplained. Lengthscales on the "
           "unit scale of each input (median over draws).", "",
           "| dataset | fs | n | zero share of y | model | noise share | draws in noise mode | inputs ls < 0.1 | "
           "inputs ls < 1 | r-hat max | n_eff min | divergences | fit s |",
           "|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for h in sorted(H, key=lambda h: (h["fs"], h["metal"], h["dataset"], h["n"], h["model"])):
        md.append(f"| {h['dataset']} | {h['fs']} | {h['n']} | {fmt(h['y_zero_share'], 2)} | {h['model']} | "
                  f"{fmt(h['noise_share_median'], 2)} | {h['draws_noise_mode']}/{h['draws']} | "
                  f"{h['n_ls_below_0_1']:.0f} | {h['n_ls_below_1']:.0f} | {fmt(h.get('r_hat_max'), 2)} | "
                  f"{fmt(h.get('n_eff_min'), 1)} | {h.get('divergences', '–')} | {fmt(h.get('fit_s'), 0)} |")
    md += ["", "## SAAS collapse", "", "Per draw, the shortest lengthscale (unit scale). Collapsed: below 1e-3. Bare "
           "Cholesky fails: round 6g's `TinySAAS._factor` would have raised on the draw (the crash PR 590 fixed).", "",
           "One input: draws whose largest importance is over half the total, and the input (draws).", "",
           "| dataset | fs | n | main fit: draws < 1e-3 | < 0.01 | < 0.1 | inputs < 0.01 | one input | which | "
           "bare Cholesky fails | LOGO folds: draws < 1e-3 | < 0.01 | bare fails | shortest | jitter retries |",
           "|---|---|---:|---:|---:|---:|---|---:|---|---:|---:|---:|---:|---:|---:|"]
    for c in CL:
        md.append(f"| {c['dataset']} | {c['fs']} | {c['n']} | {c['main_collapsed']}/{c['main_draws']} | "
                  f"{c['main_below_0_01']} | {c['main_below_0_1']} | {', '.join(c['main_short_cols']) or '–'} | "
                  f"{c['one_input_draws']}/{c['main_draws']} | {c['one_input_cols'] or '–'} | "
                  f"{c['main_bare_fail']} | {c['fold_collapsed']}/{c['fold_draws']} | {c['fold_below_0_01']} | "
                  f"{c['fold_bare_fail']} | {c['min_ls']:.2g} | {c['retries']} |")
    if LC:
        md += ["", "## LOO shortcut against refitting for every point", "", "| dataset | n | model | RMSE shortcut | "
               "RMSE refit | LPD shortcut | LPD refit | cov. shortcut | cov. refit | mean abs diff of means | rho |",
               "|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for x in LC:
            md.append(f"| {x['dataset']} | {x['n']} | {x['model']} | {fmt(x['shortcut']['rmse'])} | "
                      f"{fmt(x['refit']['rmse'])} | {fmt(x['shortcut']['lpd'], 2)} | {fmt(x['refit']['lpd'], 2)} | "
                      f"{fmt(x['shortcut']['coverage95'], 2)} | {fmt(x['refit']['coverage95'], 2)} | "
                      f"{fmt(x['mean_abs_mu_diff'], 4)} | {fmt(x['spearman_mu'], 3)} |")
    md += ["", "## Fit times (median CPU seconds of one fit on one core of the runner, an AMD EPYC 9V45)", "",
           "| model | features | n ≈ | metal | median CPU s | fits |", "|---|---|---:|---|---:|---:|"]
    for k, v in T.items():
        m, f, s, mt = k.split("|")
        md.append(f"| {m} | {f} | {s} | {mt} | {v['median_s']:.1f} | {v['fits']} |")
    PV = json.loads((RES / "picks_variants.json").read_text()) if (RES / "picks_variants.json").exists() else []
    PA = picksall_rows()
    KN = key_numbers(rows, I, H, FL, TR, PV, PA)
    if PV:
        md += ["", "## Picks under two other rules (`picks2`)", "", "The same candidate lists and fits as the table "
               "above, picked by EI against the largest posterior mean at the training rows (plug-in, a noise-aware "
               "incumbent) and by the largest posterior mean (greedy), with and without the designs in flight. True "
               "utility of each pick.", "",
               "| dataset | n | best on the list | in flight | GP plug-in | GP plug-in, no in-flight | GP greedy | "
               "SAAS plug-in | SAAS plug-in, no in-flight | SAAS greedy |", "|---|---:|---:|---:|---|---|---|---|---|---|"]
        f3 = lambda v: ", ".join(f"{u:.2f}" for u in v)
        for x in sorted(PV, key=lambda x: (x["dataset"].split("_")[-1], x["dataset"], x["n"])):
            md.append(f"| {x['dataset']} | {x['n']} | {fmt(x['best_true'])} | {x['n_inflight']} | "
                      + " | ".join(f3(x.get(k, [])) for k in ("gp_ei_plugin", "gp_ei_plugin_no_inflight", "gp_greedy",
                                                             "saas_ei_plugin", "saas_ei_plugin_no_inflight",
                                                             "saas_greedy")) + " |")
        for metal in ("al", "cu"):
            xs = [x for x in PV if x["dataset"].endswith("_" + metal)]
            if xs:
                KN[metal]["picks2_mean_true_u"] = {k: round(float(np.mean([np.mean(x[k]) for x in xs if k in x])), 3)
                                                   for k in xs[0] if k.startswith(("gp_", "saas_"))}
                KN[metal]["picks2_share_nonzero"] = {k: round(float(np.mean([np.mean(np.array(x[k]) > 0) for x in xs
                                                                             if k in x])), 2)
                                                     for k in xs[0] if k.startswith(("gp_", "saas_"))}
                KN[metal]["picks2_decisions"] = len(xs)
    summary["key_numbers"] = KN
    summary["win_groups"] = win_groups(rows)
    if PA:
        md += ["", "## Picks at every 25 results (`picksall`)", "", "Mean true utility of each model's three picks, by "
               "rule: the planner's (EI per dollar against the largest measured value, the kriging believer for the "
               "designs in flight), the same without the designs in flight, EI against the largest posterior mean "
               "(plug-in), and the largest posterior mean (greedy). 'clamp': every candidate's EI at 1e-12.", "",
               "| dataset | n | best on the list | planner's own | GP: planner rule | GP: no in-flight | GP: plug-in | "
               "GP: greedy | GP clamp | SAAS: planner rule | SAAS: no in-flight | SAAS: plug-in | SAAS: greedy | "
               "SAAS clamp |", "|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---|"]
        for x in sorted(PA, key=lambda x: (x["dataset"].split("_")[-1], x["dataset"], x["n"])):
            cells = []
            for m in ("gp", "saas"):
                M = x["models"].get(m)
                if M is None:
                    cells += ["–"] * 5
                    continue
                cells += [fmt(np.mean(M["planner_rule_true_u"])), fmt(np.mean(M["planner_rule_no_inflight_true_u"])),
                          fmt(np.mean(M["ei_plugin_true_u"])), fmt(np.mean(M["greedy_true_u"])),
                          "yes" if M["ei_at_clamp"] else ""]
            pl = [u for u in x["planner_true_u"] if u is not None]
            md.append(f"| {x['dataset']} | {x['n']} | {fmt(max(x['true_u']))} | {fmt(np.mean(pl)) if pl else '–'} | "
                      + " | ".join(cells) + " |")
    if PA:
        md += ["", "### Picks at every 25 results, by campaign", "", "Decisions at which at least one of the model's "
               "three picks has a true utility above 0, and the mean true utility of the picks.", "",
               "| dataset | model | decisions | best on the list (mean) | planner's own | planner rule | no in-flight | "
               "plug-in | plug-in, no in-flight | log EI | greedy |", "|---|---|---:|---:|---|---|---|---|---|---|---|"]
        KN["picksall_by_dataset"] = {}
        for ds in sorted({x["dataset"] for x in PA}, key=lambda d: (d.split("_")[-1], d)):
            xs = [x for x in PA if x["dataset"] == ds]
            both = [x for x in xs if "gp" in x["models"] and "saas" in x["models"]]
            variants = [("gp", "gp", [x for x in xs if "gp" in x["models"]])]
            if both and len(both) < len(variants[0][2]):
                # SAAS's picks only reach a smaller n: GP on the same decisions, for a like-for-like comparison
                variants.append(("gp", "gp, SAAS's decisions", both))
            variants.append(("saas", "saas", [x for x in xs if "saas" in x["models"]]))
            for m, mlab, ys in variants:
                if not ys:
                    continue
                def cell(key, ys=ys, m=m):
                    v = [x["models"][m].get(key) for x in ys if x["models"][m].get(key) is not None]
                    if not v:
                        return "–", None
                    hit = sum(1 for u in v if max(u) > 0)
                    return f"{hit}/{len(v)} ({np.mean([np.mean(u) for u in v]):.2f})", (hit, len(v))
                pl = [[u for u in x["planner_true_u"] if u is not None] for x in ys]
                pl = [u for u in pl if u]
                plc = f"{sum(1 for u in pl if max(u) > 0)}/{len(pl)} ({np.mean([np.mean(u) for u in pl]):.2f})" if pl else "–"
                keys = ("planner_rule_true_u", "planner_rule_no_inflight_true_u", "ei_plugin_true_u",
                        "ei_plugin_no_inflight_true_u", "logei_true_u", "greedy_true_u")
                cells = [cell(k) for k in keys]
                KN["picksall_by_dataset"][f"{ds} {mlab}"] = {k: c[1] for k, c in zip(keys, cells)}
                md.append(f"| {ds} | {mlab} | {len(ys)} | {np.mean([max(x['true_u']) for x in ys]):.2f} | {plc} | "
                          + " | ".join(c[0] for c in cells) + " |")
    OL = json.loads((RES / "orc_logs.json").read_text()) if (RES / "orc_logs.json").exists() else {}
    if OL:
        md += ["", "## What each ORC run tested (`orclogs`, from the event logs alone)", "",
               "For the first k demonstrated results of each campaign: the share with a true utility above 0, the "
               "distinct designs among them with one, the share of the results since the previous k that repeat an "
               "earlier design, the best true utility so far, and the day.", "",
               "| run | campaign | k | true utility > 0 | distinct designs > 0 | repeats since previous k | best true | day |",
               "|---|---|---:|---:|---:|---:|---:|---:|"]
        for rid, rec in OL.items():
            for key, v in rec.items():
                for k, x in v["by_k"].items():
                    md.append(f"| {rid} | {key} | {k} | {x['share_true_above_0']:.2f} | {x['distinct_designs_above_0']} | "
                              f"{x['repeat_share_since_previous']:.2f} | {x['best_true']:.3f} | {x['day']:.0f} |")
        summary["orc_logs"] = OL
    def _r(o):
        if isinstance(o, float):
            return round(o, 4)
        if isinstance(o, dict):
            return {k: _r(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [_r(v) for v in o]
        return o
    md += ["", "## Key numbers", "", "The aggregates the README quotes (also `key_numbers` in `summary.json`).", "",
           "```json", json.dumps(_r(KN), indent=1, default=float), "```", ""]
    (HERE / "report.md").write_text("\n".join(md) + "\n")
    (HERE / "summary.json").write_text(json.dumps(summary, indent=1, default=float))
    print("wrote report.md, summary.json and", len([f for f in figs if f]), "figures")


if __name__ == "__main__":
    main()
