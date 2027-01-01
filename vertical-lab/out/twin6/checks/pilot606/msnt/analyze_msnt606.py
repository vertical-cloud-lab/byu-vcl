"""PR 606's MS&T level: the talk's figure again, spend to fixed targets, and paired differences against standard BO.

    python analyze_msnt606.py [--results DIR] [--out DIR] [--ref REF_RUNS.json]    # numpy and matplotlib only

Reads every run JSON under results/k<kappa>/<method>_s<seed>.json and writes, under --out (default analysis/):
fig_best_vs_spend.png, fig_paired_vs_ax.png, tables.md and summary.json. With --ref (fetch_ref_msnt606.py's file),
also ref_tables.md and ref_summary.json: the runs PRs 652 and 656 committed with the same code as a method here,
scored by the same rules.

**Rules fixed before any result was looked at** (written into this file before it first ran; msnt606.md repeats them):

1. *B*, the measure: the true objective of the best alloy printed and tensile-tested so far (the problem is
   noise-free, so the best found is the best true value), as a percentage of each kappa's known optimum
   (`optimum606.json`: 0.4848, 0.5307 and 0.6937 at kappa = 0, 0.5 and 1, the normalizer PRs 652 and 656 use),
   against new spend from $0 to $100k on a $250 grid. The shared starting data are sunk and not counted.
2. The figure: per kappa, every method's mean over seeds with a 90 % t-interval of the mean. A method with fewer
   than 20 seeds at a kappa is labeled "partial: N of 20 seeds".
3. Targets: T80 and T90, 80 % and 90 % of each kappa's optimum. Why not 95 %: in PRs 652 and 656 almost no
   method's mean reaches 95 % by $100k, so a 95 % target would say little about spend; 80 % separates the
   model-based methods and 90 % the best of them.
4. Spend to a target, per run: the new spend at which its best tested alloy first reaches the target (0 if the
   starting data already do). Runs that never reach it by $100k count at $100k: the restricted mean spend to
   $100k, reported with the share of runs that reach the target.
5. Paired differences against standard BO (Ax), on the seeds both have: B at $25k, $50k and $100k (points of the
   optimum) and the restricted mean spend to T80 and T90 ($k), each with a 90 % paired t-interval, the share of
   seeds won and lost, and a two-sided exact sign-flip permutation p-value. All exploratory: the plan's
   correction for multiple comparisons is for the twin's seven named comparisons, not this level.
"""
from __future__ import annotations

import argparse
import itertools
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OPT = {float(k): v for k, v in json.loads((HERE / "optimum606.json").read_text())["optimum"].items()}
KAPPAS = (0.0, 0.5, 1.0)
N_SEEDS = 20
BUDGET = 100_000.0
GRID = np.arange(0, BUDGET + 1, 250.0)
AT = (25_000.0, 50_000.0, 100_000.0)
TARGETS = (0.80, 0.90)
REF = "ax_bo"
# label, color (the reference palette's categorical slots in order; gray for the model-free baseline), dash
STYLE = {
    "ax_bo": ("Standard BO (Ax)", "#257de0", "-"),
    "ei": ("Plain EI (ablation)", "#257de0", (0, (4, 2))),
    "tiered": ("Tiered CALPHAD screening", "#f47230", "-"),
    "researcher": ("Researcher-led, one factor at a time", "#00b894", "-"),
    "saasbo": ("SAASBO", "#f2a600", "-"),
    "pkgfn_twin": ("pKGFN, hand-written stand-in (not the authors')", "#ee7fac", "-"),
    "bofn_reuse": ("BOFN with powder reuse", "#008a17", "-"),
    "eifn": ("BOFN without reuse (ablation)", "#008a17", (0, (4, 2))),
    "random": ("Uniform random", "#7a7a7a", "-"),
    "random_feasible": ("Feasible-only random", "#7a7a7a", (0, (4, 2))),
}
ORDER = ["random", "random_feasible", "tiered", "researcher", "ax_bo", "ei", "saasbo", "bofn_reuse", "eifn", "pkgfn_twin"]
T95 = {1: 6.314, 2: 2.920, 3: 2.353, 4: 2.132, 5: 2.015, 6: 1.943, 7: 1.895, 8: 1.860, 9: 1.833, 10: 1.812, 11: 1.796,
       12: 1.782, 13: 1.771, 14: 1.761, 15: 1.753, 16: 1.746, 17: 1.740, 18: 1.734, 19: 1.729, 20: 1.725, 21: 1.721,
       22: 1.717, 23: 1.714, 24: 1.711, 25: 1.708, 26: 1.706, 27: 1.703, 28: 1.701, 29: 1.699, 30: 1.697}
INK, INK2, GRIDC = "#191919", "#666666", "#e6e6e6"


def tq(n):
    return T95.get(n - 1, 1.67) if n >= 2 else float("nan")


def mean_ci(x):
    x = np.asarray(x, float)
    n = len(x)
    m = float(x.mean()) if n else float("nan")
    if n < 2:
        return m, float("nan"), float("nan")
    h = tq(n) * float(x.std(ddof=1)) / math.sqrt(n)
    return m, m - h, m + h


def signflip_p(d):
    """Two-sided exact paired sign-flip permutation p-value of the mean difference (Monte Carlo past 20 pairs)."""
    d = np.asarray(d, float)
    n = len(d)
    if n == 0 or np.allclose(d, 0):
        return float("nan") if n == 0 else 1.0
    obs = abs(d.mean())
    if n <= 20:
        signs = np.array(list(itertools.product((-1.0, 1.0), repeat=n))) if n <= 14 else None
        if signs is None:  # 2^n rows in blocks to keep memory small
            cnt, tot = 0, 0
            tail = np.array(list(itertools.product((-1.0, 1.0), repeat=12)))
            for block in itertools.product((-1.0, 1.0), repeat=n - 12):
                s = np.hstack([np.tile(block, (tail.shape[0], 1)), tail])
                cnt += int((np.abs(s @ d / n) >= obs - 1e-12).sum())
                tot += s.shape[0]
            return cnt / tot
        return float((np.abs(signs @ d / n) >= obs - 1e-12).mean())
    rng = np.random.default_rng(0)
    s = rng.choice((-1.0, 1.0), size=(200_000, n))
    return float((np.abs(s @ d / n) >= obs - 1e-12).mean())


def load(results: Path):
    runs = {}
    for p in sorted(results.glob("k*/*.json")):
        try:
            d = json.loads(p.read_text())
        except ValueError:
            continue
        if abs(float(d.get("budget", BUDGET)) - BUDGET) > 1e-6:  # a smoke test's shorter budget
            continue
        m = d.get("method") or p.stem.rsplit("_s", 1)[0]
        k = float(d["kappa"])
        runs.setdefault((m, k), {})[int(d["seed"])] = d
    return runs


def curve(rows, kappa):
    sp = np.array([r["spent"] for r in rows], float)
    bv = np.maximum.accumulate(np.array([r["best_validated"] for r in rows], float))
    idx = np.searchsorted(sp, GRID, side="right") - 1
    return 100.0 * bv[np.clip(idx, 0, None)] / OPT[kappa]


def spend_to(rows, kappa, frac):
    tgt = frac * OPT[kappa]
    for r in rows:
        if r["best_validated"] >= tgt - 1e-12:
            return float(r["spent"]), True
    return BUDGET, False


def fmt_ci(m, lo, hi, nd=0, unit=""):
    if math.isnan(m):
        return "–"
    if math.isnan(lo):
        return f"{m:.{nd}f}{unit}"
    return f"{m:.{nd}f}{unit} ({lo:.{nd}f} to {hi:.{nd}f})"


def label(m, runs):
    """The legend's label: the method, and if any kappa has fewer than 20 seeds, the seed count at each kappa."""
    base = STYLE[m][0]
    ns = [len(runs.get((m, k), {})) for k in KAPPAS]
    if min(ns) >= N_SEEDS:
        return base
    return f"{base} — partial: {'/'.join(str(n) for n in ns)} of {N_SEEDS} seeds at κ = 0/0.5/1"


def figure_spend(runs, out: Path):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 3, figsize=(16.5, 6.4), sharey=True)
    ymin = 0.0
    for ax, k in zip(axes, KAPPAS):
        for m in ORDER:
            seeds = runs.get((m, k), {})
            if not seeds:
                continue
            C = np.array([curve(seeds[s]["rows"], k) for s in sorted(seeds)])
            n = C.shape[0]
            mu = C.mean(0)
            lw = 2.6 if m in (REF, "bofn_reuse") else 1.8
            col, dash = STYLE[m][1], STYLE[m][2]
            ax.plot(GRID / 1e3, mu, color=col, lw=lw, ls=dash, zorder=3)
            ymin = min(ymin, float(mu.min()))
            if n >= 2:
                h = tq(n) * C.std(0, ddof=1) / math.sqrt(n)
                ax.fill_between(GRID / 1e3, mu - h, mu + h, color=col, alpha=0.09, lw=0, zorder=1)
                ymin = min(ymin, float((mu - h).min()))
        ax.axhline(0, color=INK2, lw=0.8, zorder=0)
        for t in TARGETS:
            ax.axhline(100 * t, color=INK2, lw=0.8, ls=":", zorder=0)
            ax.text(1, 100 * t + 0.6, f"T{int(100 * t)}", color=INK2, fontsize=8)
        ax.set_title(f"κ = {k:g}  (optimum {OPT[k]:.4f})", fontsize=11, color=INK, loc="left")
        ax.set_xlim(0, 100)
        ax.set_xlabel("New spend ($k)", color=INK)
        ax.grid(color=GRIDC, lw=0.6)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        for s in ("left", "bottom"):
            ax.spines[s].set_color(INK2)
        ax.tick_params(colors=INK2)
    axes[0].set_ylabel("Best alloy tested so far (% of the optimum)", color=INK)  # below 0: none beats a failed alloy
    axes[0].set_ylim(max(-50.0, 5 * math.floor((ymin - 2) / 5)), 100)  # a failed alloy's utility is below zero
    # one legend for all panels, one entry per method that has any run, with its seed count at each kappa
    from matplotlib.lines import Line2D
    keep = [(Line2D([], [], color=STYLE[m][1], ls=STYLE[m][2], lw=2.6 if m in (REF, "bofn_reuse") else 1.8),
             label(m, runs)) for m in ORDER if any(runs.get((m, k)) for k in KAPPAS)]
    fig.legend([x[0] for x in keep], [x[1] for x in keep], loc="lower center", ncol=2, fontsize=8.6, frameon=False,
               bbox_to_anchor=(0.5, -0.01))
    fig.suptitle("MS&T level (simulated, noise-free): best alloy against new spend, $100k, every method. "
                 "Line: mean over seeds; band: 90 % t-interval of the mean; dotted: targets T80 and T90",
                 fontsize=10.5, color=INK, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0.17, 1, 0.95))
    fig.savefig(out / "fig_best_vs_spend.png", dpi=130, bbox_inches="tight")
    plt.close(fig)


def figure_reach(runs, out: Path):
    """Spend to reach each target, misses counted: the share of a method's runs whose best tested alloy has reached
    T80 (top row) or T90 (bottom row) by each new spend. A run that never reaches the target by $100k keeps its
    method's curve below 100 %. Added on 2026-12-31 (review 2: the plan's primary measure at this level)."""
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D

    fig, axes = plt.subplots(len(TARGETS), 3, figsize=(16.5, 8.6), sharex=True, sharey=True)
    for i, t in enumerate(TARGETS):
        for j, k in enumerate(KAPPAS):
            ax = axes[i, j]
            for m in ORDER:
                seeds = runs.get((m, k), {})
                if not seeds:
                    continue
                C = np.array([curve(seeds[s]["rows"], k) for s in sorted(seeds)])
                share = 100.0 * (C >= 100.0 * t - 1e-9).mean(0)
                lw = 2.6 if m in (REF, "bofn_reuse") else 1.8
                ax.plot(GRID / 1e3, share, color=STYLE[m][1], lw=lw, ls=STYLE[m][2], drawstyle="steps-post", zorder=3)
            if i == 0:
                ax.set_title(f"κ = {k:g}  (optimum {OPT[k]:.4f})", fontsize=11, color=INK, loc="left")
            if i == len(TARGETS) - 1:
                ax.set_xlabel("New spend ($k)", color=INK)
            if j == 0:
                ax.set_ylabel(f"Runs that have reached T{int(100 * t)} (%)", color=INK)
            ax.set_xlim(0, 100)
            ax.set_ylim(-2, 102)
            ax.grid(color=GRIDC, lw=0.6)
            for sp in ("top", "right"):
                ax.spines[sp].set_visible(False)
            for sp in ("left", "bottom"):
                ax.spines[sp].set_color(INK2)
            ax.tick_params(colors=INK2)
    keep = [(Line2D([], [], color=STYLE[m][1], ls=STYLE[m][2], lw=2.6 if m in (REF, "bofn_reuse") else 1.8),
             label(m, runs)) for m in ORDER if any(runs.get((m, k)) for k in KAPPAS)]
    fig.legend([x[0] for x in keep], [x[1] for x in keep], loc="lower center", ncol=2, fontsize=8.6, frameon=False,
               bbox_to_anchor=(0.5, -0.01))
    fig.suptitle("MS&T level (simulated, noise-free): spend to reach the target, every method. Each line: the share of "
                 "the method's seeds whose best tested alloy has reached T80 (top) or T90 (bottom) by that new spend;\n"
                 "a run that never reaches it by $100k keeps the line below 100 %. Restricted mean spend with intervals: "
                 "analysis/tables.md", fontsize=10.5, color=INK, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0.13, 1, 0.94))
    fig.savefig(out / "fig_reach_vs_spend.png", dpi=130, bbox_inches="tight")
    plt.close(fig)


def figure_paired(pairs, out: Path):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, 3, figsize=(15.5, 5.2), sharey=True)
    ms = [m for m in ORDER if m != REF]
    for ax, k in zip(axes, KAPPAS):
        for i, m in enumerate(ms):
            r = pairs.get((m, k), {}).get("B@100k")
            if not r or r["n"] == 0:
                continue
            y = len(ms) - 1 - i
            col = STYLE[m][1]
            ax.plot([r["lo"], r["hi"]], [y, y], color=col, lw=2.2, solid_capstyle="round")
            ax.plot([r["mean"]], [y], "o", color=col, ms=8, mec="white", mew=1.5)
            xt = r["hi"] if not math.isnan(r["hi"]) else r["mean"]
            ax.text(xt, y, f"  n={r['n']}", fontsize=7, color=INK2, va="center")
        ax.axvline(0, color=INK2, lw=1)
        ax.set_title(f"κ = {k:g}", loc="left", color=INK, fontsize=11)
        if k == 0.5:  # one label for the row of panels, so the three don't collide
            ax.set_xlabel("B at $100k, method minus standard BO (Ax), points of the optimum", color=INK, fontsize=9)
        ax.grid(axis="x", color=GRIDC, lw=0.6)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.tick_params(colors=INK2)
    axes[0].set_yticks(range(len(ms)))
    axes[0].set_yticklabels([STYLE[m][0] for m in reversed(ms)], fontsize=8.5)
    fig.suptitle("Paired by seed against standard BO (Ax): mean difference in B at $100k with a 90 % paired t-interval "
                 "(exploratory; simulated)", fontsize=10.5, color=INK, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(out / "fig_paired_vs_ax.png", dpi=130, bbox_inches="tight")
    plt.close(fig)


# the committed runs made by the same code as a method here (check_repro_msnt606.py's pairs), for --ref
REF_SAME_CODE = {("pr656", "random_stored"): "random", ("pr656", "ax_ei"): "ax_bo", ("pr656", "tiered_lib"): "tiered",
                 ("pr656", "bofn_reuse_lib"): "bofn_reuse", ("pr652", "ei_nofloor"): "ei", ("pr652", "pkgfn"): "pkgfn_twin"}


def load_ref(path: Path):
    """The runs PRs 652 and 656 committed with the same code as a method here (fetch_ref_msnt606.py's file)."""
    runs = {}
    for key, r in json.loads(path.read_text()).items():
        src, k, kind, seed = key.split("|")
        m = REF_SAME_CODE.get((src, kind))
        if m is None:
            continue
        rows = [{"spent": x[0], "best_validated": x[1], "action": x[2]} for x in r["rows"]]
        runs.setdefault((m, float(k[1:])), {})[int(seed)] = {"rows": rows, "wall_s": r.get("wall_s")}
    return runs


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default=str(HERE / "results"))
    ap.add_argument("--out", default=str(HERE / "analysis"))
    ap.add_argument("--ref", default="", help="fetch_ref_msnt606.py's file: also score PRs 652/656's runs by these rules")
    a = ap.parse_args(argv)
    res, out = Path(a.results), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    runs = load(res)
    L, summary, pairs = tables(runs, "# MS&T level (PR 606): tables",
                               "Generated by `analyze_msnt606.py` from the run files; simulated, noise-free.")
    (out / "tables.md").write_text("\n".join(L) + "\n")
    (out / "summary.json").write_text(json.dumps(summary, indent=1, default=float))
    figure_spend(runs, out)
    figure_reach(runs, out)
    figure_paired(pairs, out)
    print(f"{sum(len(v) for v in runs.values())} runs; tables, figures and summary in {out}")
    if a.ref:
        L, summary, _ = tables(load_ref(Path(a.ref)), "# PRs 652 and 656's committed runs, scored by this level's rules",
                               "The runs digital-alloy-lab PRs 652 (`rerun-651/results-opt`, a14314c) and 656 "
                               "(`library-reference/results`, b9c08a0) committed with the same code as a method here "
                               "(Ax: PR 656 `ax_ei`; BOFN with reuse: PR 656 `bofn_reuse_lib`; tiered: PR 656 "
                               "`tiered_lib`; random: PR 656 `random_stored`; plain EI: PR 652 `ei_nofloor`; pKGFN "
                               "stand-in: PR 652 `pkgfn`), read by `fetch_ref_msnt606.py` and scored by "
                               "`analyze_msnt606.py --ref` with the rules above. Their seed counts are the PRs' own.",
                               timing=False)
        (out / "ref_tables.md").write_text("\n".join(L) + "\n")
        (out / "ref_summary.json").write_text(json.dumps(summary, indent=1, default=float))
        print(f"PRs' runs scored: {out / 'ref_tables.md'}")


def tables(runs, title, note, timing=True):
    summary = {"rules": __doc__.split("**Rules fixed")[1].strip(), "optimum": {f"{k:g}": v for k, v in OPT.items()},
               "methods": {}, "pairs": {}, "timing": {}}
    L = [title, "", note,
         "B is the best alloy printed and tested so far, as % of each kappa's optimum. Intervals are 90 % t-intervals "
         "of the mean over seeds (paired, for differences). \"–\" means no runs.", ""]
    # ---------------------------------------------------------------- B and spend to targets
    for k in KAPPAS:
        L += [f"## kappa = {k:g} (optimum {OPT[k]:.4f})", "",
              "| Method | Seeds | B at $25k | B at $50k | B at $100k | Reach T80 by $100k | Restricted mean $ to T80 ($k) | Reach T90 | Restricted mean $ to T90 ($k) |",
              "|---|---|---|---|---|---|---|---|---|"]
        for m in ORDER:
            seeds = runs.get((m, k), {})
            n = len(seeds)
            if not n:
                L.append(f"| {STYLE[m][0]} | 0 | – | – | – | – | – | – | – |")
                continue
            C = np.array([curve(seeds[s]["rows"], k) for s in sorted(seeds)])
            cells, rec = [], {"n": n, "seeds": sorted(seeds)}
            for x in AT:
                j = int(np.searchsorted(GRID, x))
                mm = mean_ci(C[:, j])
                cells.append(fmt_ci(*mm, nd=1))
                rec[f"B@{int(x / 1e3)}k"] = mm
            for t in TARGETS:
                sp = [spend_to(seeds[s]["rows"], k, t) for s in sorted(seeds)]
                share = sum(h for _, h in sp) / n
                rm = mean_ci([v / 1e3 for v, _ in sp])
                cells += [f"{100 * share:.0f}% ({sum(h for _, h in sp)}/{n})", fmt_ci(*rm, nd=1)]
                rec[f"T{int(100 * t)}"] = {"share": share, "rmean_k": rm}
            summary["methods"][f"{m}|{k:g}"] = rec
            nm = STYLE[m][0] + ("" if n >= N_SEEDS else f" *(partial: {n} of {N_SEEDS})*")
            L.append(f"| {nm} | {n} | " + " | ".join(cells) + " |")
        L.append("")
    # ---------------------------------------------------------------- paired against Ax
    pairs = {}
    L += ["## Paired differences against standard BO (Ax), exploratory", "",
          "Method minus Ax on the seeds both have: B in points of the optimum (positive: better than Ax); restricted "
          "mean spend to the target in $k (negative: cheaper than Ax). Wins/losses: share of seeds where the method is "
          "better/worse than Ax (ties are neither). p: two-sided exact sign-flip permutation test.", ""]
    for k in KAPPAS:
        ref = runs.get((REF, k), {})
        L += [f"### kappa = {k:g}", "",
              "| Method | Pairs | B at $25k | B at $50k | B at $100k (wins/losses; p) | $ to T80 ($k; p) | $ to T90 ($k; p) |",
              "|---|---|---|---|---|---|---|"]
        for m in ORDER:
            if m == REF:
                continue
            seeds = runs.get((m, k), {})
            common = sorted(set(seeds) & set(ref))
            if not common:
                L.append(f"| {STYLE[m][0]} | 0 | – | – | – | – | – |")
                continue
            Cm = np.array([curve(seeds[s]["rows"], k) for s in common])
            Cr = np.array([curve(ref[s]["rows"], k) for s in common])
            cells, rec = [], {}
            for x in AT:
                j = int(np.searchsorted(GRID, x))
                dd = Cm[:, j] - Cr[:, j]
                mm = mean_ci(dd)
                p = signflip_p(dd)
                rec[f"B@{int(x / 1e3)}k"] = {"n": len(common), "mean": mm[0], "lo": mm[1], "hi": mm[2], "p": p,
                                             "wins": float((dd > 1e-9).mean()), "losses": float((dd < -1e-9).mean())}
                if x == BUDGET:
                    cells.append(f"{fmt_ci(*mm, nd=1)} ({100 * (dd > 1e-9).mean():.0f}%/{100 * (dd < -1e-9).mean():.0f}%; p={p:.2g})")
                else:
                    cells.append(fmt_ci(*mm, nd=1))
            for t in TARGETS:
                a_ = np.array([spend_to(seeds[s]["rows"], k, t)[0] for s in common]) / 1e3
                b_ = np.array([spend_to(ref[s]["rows"], k, t)[0] for s in common]) / 1e3
                dd = a_ - b_
                mm = mean_ci(dd)
                p = signflip_p(dd)
                rec[f"T{int(100 * t)}"] = {"n": len(common), "mean": mm[0], "lo": mm[1], "hi": mm[2], "p": p}
                cells.append(f"{fmt_ci(*mm, nd=1)}; p={p:.2g}")
            pairs[(m, k)] = rec
            summary["pairs"][f"{m}|{k:g}"] = rec
            L.append(f"| {STYLE[m][0]} | {len(common)} | " + " | ".join(cells) + " |")
        L.append("")
    if not timing:
        return L, summary, pairs
    # ---------------------------------------------------------------- timings
    L += ["## CPU per run (this process's CPU seconds; one thread)", "",
          "| Method | kappa | Runs | Mean CPU s | Min | Max | Total CPU-h | Host CPU |", "|---|---|---|---|---|---|---|---|"]
    tot = 0.0
    for m in ORDER:
        for k in KAPPAS:
            seeds = runs.get((m, k), {})
            if not seeds:
                continue
            c = np.array([seeds[s].get("cpu_s", float("nan")) for s in seeds], float)
            hosts = sorted({seeds[s].get("host_cpu", "?") for s in seeds})
            tot += float(np.nansum(c)) / 3600
            summary["timing"][f"{m}|{k:g}"] = {"n": len(c), "mean_s": float(np.nanmean(c)), "min_s": float(np.nanmin(c)),
                                               "max_s": float(np.nanmax(c)), "total_h": float(np.nansum(c)) / 3600}
            L.append(f"| {STYLE[m][0]} | {k:g} | {len(c)} | {np.nanmean(c):.0f} | {np.nanmin(c):.0f} | {np.nanmax(c):.0f} | "
                     f"{np.nansum(c) / 3600:.2f} | {'; '.join(hosts)} |")
    L += [f"| **total** | | | | | | **{tot:.2f}** | |", ""]
    summary["timing_total_h"] = tot
    return L, summary, pairs


if __name__ == "__main__":
    main()
