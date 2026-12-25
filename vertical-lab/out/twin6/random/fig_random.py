"""The main figure of issue 592: every planner's best new alloy against random search's, by campaign and lab.

    python out/twin6/random/compare.py      # makes fig/best_vs_random.png and fig/days_vs_random.png (this module)

Small multiples, campaign by lab, one row a planner. ``best_vs_random.png``: the median best new alloy's utility by
the end of years two (hollow circle), three (triangle) and five (square), the line joining them its progress, the thin
bar the middle half of the seeds at year five; random search's year-five middle half is the gray band behind every
row and its median the gray line. ``days_vs_random.png``: the median day the campaign first reached T1 (circle), T2
(triangle) and T3 (square, with its middle half; hollow at the horizon when half or more of the seeds never reached
it), random search's T3 as the band and line. Targets are round 6g's (twin/like6.py). Color is the planner, in a fixed
order (the dataviz reference palette's slots 1-6; random search, Sobol and the old sampler in grays, as the baseline);
every row is named, so color is never the only key, and compare.md is the table view. Everything is simulated.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
COL = {"pkgfn3": "#257de0", "bofn3": "#f47230", "gpbo": "#00b894", "expert": "#f2a600", "fast": "#ee7fac",
       "saasbo": "#008a17", "random6": "#4d4d4d", "sobol6": "#8c8c8c", "random6_old": "#b3b3b3"}
ORDER = ("random6", "sobol6", "random6_old", "expert", "fast", "bofn3", "pkgfn3", "gpbo", "saasbo")
CAMPS = (("flaime_al", "Aluminum"), ("onr_cu", "Copper"))
LABS = (("vertical", "automated lab"), ("conventional", "conventional lab"))
H5 = 1826


def _rows(res, lab, k):
    """One row per planner: round 6g's arms, then the SAAS comparison's SAASBO and GP-BO (its GP-BO only where round
    6g's comparison has none)."""
    out, seen = [], set()
    for comp in ("round 6g", "SAAS"):
        for a in res.get(comp, {}).get(lab, {}).get(k, []):
            if a["key"] in seen or not a["summary"]["n"]:
                continue
            seen.add(a["key"])
            out.append((comp, a))
    out.sort(key=lambda ca: ORDER.index(ca[1]["key"]) if ca[1]["key"] in ORDER else 99)
    return out


def _label(comp, a, k):
    name = a["label"]
    if a["key"] == "fast":
        name = "heuristic" if k == "flaime_al" else "funnel"
    if comp == "SAAS":
        name += " (SAAS comparison)"
    prov = "  provisional" if a["provisional"] else ""
    return f"{name}  (n={a['summary']['n']}){prov}"


def _style(ax):
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.tick_params(axis="y", length=0, labelsize=8, colors=INK)
    ax.tick_params(axis="x", colors=INK2, labelsize=8)


def fig_best(res, T, out):
    fig, axes = plt.subplots(2, 2, figsize=(15, 9.5), sharex=True)
    for i, (k, kname) in enumerate(CAMPS):
        for j, (lab, lname) in enumerate(LABS):
            ax = axes[i][j]
            rows = _rows(res, lab, k)
            n = len(rows)
            rnd = next((a for c, a in rows if a["key"] == "random6"), None)
            if rnd:
                b = rnd["summary"]["best1826"]
                ax.axvspan(b["q25"], b["q75"], color="#d9d9d9", alpha=0.6, lw=0, zorder=0)
                ax.axvline(b["median"], color=COL["random6"], lw=1.2, zorder=1)
            for tn in ("T1", "T2", "T3"):
                ax.axvline(T[tn][k], color=INK2, lw=0.8, ls=":", zorder=1)
                ax.text(T[tn][k], n - 0.35, tn, color=INK2, fontsize=7.5, ha="center", va="bottom")
            labels = []
            for r_, (comp, a) in enumerate(rows):
                y = n - 1 - r_
                S = a["summary"]
                c = COL.get(a["key"], INK2)
                b2, b3, b5 = (S[f"best{d}"]["median"] for d in (730, 1096, 1826))
                ax.plot([S["best1826"]["q25"], S["best1826"]["q75"]], [y, y], color=c, lw=5, alpha=0.25,
                        solid_capstyle="round", zorder=2)
                ax.plot([b2, b5], [y, y], color=c, lw=2, zorder=3)
                ax.plot([b2], [y], "o", mfc="white", mec=c, mew=1.6, ms=8, zorder=4)
                ax.plot([b3], [y], "^", color=c, mec="white", mew=1.0, ms=9, zorder=4)
                ax.plot([b5], [y], "s", color=c, mec="white", mew=1.0, ms=9, zorder=5)
                ax.text(b5 + 0.006, y + 0.2, f"{b5:.3f}", color=INK, fontsize=7.5, va="bottom")
                labels.append((y, _label(comp, a, k)))
            ax.set_yticks([y for y, _ in labels])
            ax.set_yticklabels([s for _, s in labels])
            ax.set_ylim(-0.7, n - 0.1)
            _style(ax)
            ax.set_title(f"{kname}, {lname}", fontsize=10.5, color=INK, loc="left")
            if i == 1:
                ax.set_xlabel("utility of the best new alloy (median over seeds)", fontsize=9, color=INK2)
    handles = [plt.Line2D([], [], marker="o", ls="", mfc="white", mec=INK, ms=8, label="by year 2"),
               plt.Line2D([], [], marker="^", ls="", color=INK, ms=8, label="by year 3"),
               plt.Line2D([], [], marker="s", ls="", color=INK, ms=8, label="by year 5 (bar: middle half of seeds)"),
               matplotlib.patches.Patch(color="#d9d9d9", label="random search, year 5: middle half (line: median)")]
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.005, 0.962), frameon=False, fontsize=8.5,
               ncol=4)
    fig.suptitle("Best new alloy found by years 2, 3 and 5, every planner beside random search (simulated; "
                 "provisional: the BO planners' acquisition search was weak, issue 591)", fontsize=11, color=INK,
                 x=0.01, y=0.995, ha="left", va="top")
    fig.tight_layout(rect=(0, 0, 1, 0.925))
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return out


def fig_days(res, out):
    fig, axes = plt.subplots(2, 2, figsize=(15, 9.5), sharex=True)
    for i, (k, kname) in enumerate(CAMPS):
        for j, (lab, lname) in enumerate(LABS):
            ax = axes[i][j]
            rows = _rows(res, lab, k)
            n = len(rows)
            rnd = next((a for c, a in rows if a["key"] == "random6"), None)
            if rnd:
                t3 = rnd["summary"]["T3"]
                if t3["q25"] is not None:
                    ax.axvspan(t3["q25"], t3["q75"] if t3["q75"] is not None else H5, color="#d9d9d9", alpha=0.6,
                               lw=0, zorder=0)
                if t3["median"] is not None:
                    ax.axvline(t3["median"], color=COL["random6"], lw=1.2, zorder=1)
            labels = []
            for r_, (comp, a) in enumerate(rows):
                y = n - 1 - r_
                S = a["summary"]
                c = COL.get(a["key"], INK2)
                for tn, mk, ms in (("T1", "o", 7), ("T2", "^", 8)):
                    d = S[tn]["median"]
                    if d is not None:
                        ax.plot([d], [y], mk, color=c, mec="white", mew=1.0, ms=ms, zorder=3)
                t3 = S["T3"]
                if t3["q25"] is not None:
                    hi = t3["q75"] if t3["q75"] is not None else H5
                    ax.plot([t3["q25"], hi], [y, y], "-" if t3["q75"] is not None else "--", color=c, lw=2,
                            alpha=0.45, zorder=2)
                if t3["median"] is not None:
                    ax.plot([t3["median"]], [y], "s", color=c, mec="white", mew=1.0, ms=9, zorder=4)
                    ax.text(t3["median"] + 20, y + 0.2, f"{t3['median']:,.0f} d ({t3['n_hit']}/{S['n']})", fontsize=7.5,
                            color=INK, va="bottom")
                else:
                    ax.plot([H5], [y], "s", mfc="white", mec=c, mew=1.5, ms=9, zorder=4)
                    ax.text(H5 - 20, y + 0.2, f"T3 not reached by half ({t3['n_hit']}/{S['n']})", fontsize=7.5,
                            color=INK2, va="bottom", ha="right")
                labels.append((y, _label(comp, a, k)))
            ax.set_yticks([y for y, _ in labels])
            ax.set_yticklabels([s for _, s in labels])
            ax.set_ylim(-0.7, n - 0.1)
            ax.set_xlim(0, 1900)
            _style(ax)
            ax.set_title(f"{kname}, {lname}", fontsize=10.5, color=INK, loc="left")
            if i == 1:
                ax.set_xlabel("days from the money arriving (median over seeds)", fontsize=9, color=INK2)
    handles = [plt.Line2D([], [], marker="o", ls="", color=INK, ms=7, label="T1"),
               plt.Line2D([], [], marker="^", ls="", color=INK, ms=8, label="T2"),
               plt.Line2D([], [], marker="s", ls="", color=INK, ms=8, label="T3 (bar: middle half of seeds)"),
               matplotlib.patches.Patch(color="#d9d9d9", label="random search's T3: middle half (line: median)")]
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.005, 0.962), frameon=False, fontsize=8.5,
               ncol=4)
    fig.suptitle("Days to each target, every planner beside random search (simulated; provisional: the BO "
                 "planners' acquisition search was weak, issue 591)", fontsize=11, color=INK, x=0.01, y=0.995, ha="left", va="top")
    fig.tight_layout(rect=(0, 0, 1, 0.925))
    fig.savefig(out, dpi=150)
    plt.close(fig)
    return out


def main(res):
    import importlib.util
    spec = importlib.util.spec_from_file_location("table6g", HERE.parents[0] / "checks" / "r6g" / "table6g.py")
    T6 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(T6)
    (HERE / "fig").mkdir(exist_ok=True)
    a = fig_best(res, T6.T, HERE / "fig" / "best_vs_random.png")
    b = fig_days(res, HERE / "fig" / "days_vs_random.png")
    return a, b
