"""Round 6g (PR 427, 2026-12-18): days and money to each aluminum and copper target, by lab and planner (notes 18).

    python out/twin6/checks/r6g/fig6g.py        # fig6g.png beside this file, from table6g.json (table6g.py)

Two panels a campaign, never one chart with two scales: the days to T1, T2 and T3 (medians over the seeds, T3 with
its interquartile range, dashed to the horizon where a quarter or more never reach it; a hollow T3 marker where fewer
than half the seeds reach it, plotted at the horizon) and to within 5 % of the oracle's best (W5, a diamond where half
the seeds or more reach it; how many did is written beside T3), and the
money spent by the day T3 was reached (median over the seeds that reached it): the campaign's own spending, and that
plus its share of the lab's capital, facility and labor. Color is the lab; each row names its planner and its rows.
Random search (issue 592) is the first row of each lab, and the BO rows are labeled provisional (issue 591). Everything
is simulated.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
LAB = {"vertical": ("#257de0", "automated lab"), "conventional": ("#f47230", "conventional lab")}
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
PLANNER = {"fast": "heuristic", "pkgfn3": "pKGFN", "bofn3": "BOFN", "expert": "expert planner", "gpbo": "GP-BO",
           "random6": "random search", "sobol6": "Sobol", "random6_old": "random search, old sampler"}
PROVISIONAL = {"pkgfn3", "bofn3", "gpbo"}     # weak acquisition search (issue 591)

# the arms shown, top to bottom: (engine, lab, plan, policy, stock, days, extra, label suffix)
# Random search (issue 592: twin/opt/random6.py) is the first row of each lab, so every reading has the baseline beside
# it; then round 6g's own five-year arms (r6g_arms, 16 seeds; the automated lab's networks from r6g_arms_orc, uncapped,
# or r6g_arms_cap, capped, when their rows land). A row with no rows yet is left out.
ROWS = [
    ("r6g", "vertical", "parallel", "random6", "generous", 1826, "", "uniform on the constrained space, 5 y"),
    ("r6g", "vertical", "parallel", "sobol6", "generous", 1826, "", "the same, scrambled Sobol, 5 y"),
    ("r6g", "vertical", "parallel", "random6_old", "generous", 1826, "", "Space.sample (k first, repaired), 5 y"),
    ("r6g", "vertical", "parallel", "expert", "generous", 1826, "", "r6g_arms, 5 y"),
    ("r6g", "vertical", "parallel", "pkgfn3", "generous", 1826, "", "r6g_arms_orc (uncapped), 5 y"),
    ("r6g", "vertical", "parallel", "bofn3", "generous", 1826, "", "r6g_arms_orc (uncapped), 5 y"),
    ("r6g", "vertical", "parallel", "pkgfn3", "generous", 1826, "no6c-uncap", "r6g_arms_cap (GPs capped), 5 y"),
    ("r6g", "vertical", "parallel", "bofn3", "generous", 1826, "no6c-uncap", "r6g_arms_cap (GPs capped), 5 y"),
    ("r6c", "vertical", "parallel", "fast", "generous", 1826, "", "tier 1b (the video's), 5 y"),
    ("r6g", "vertical", "parallel", "expert", "generous", 730, "", "pilot, 2 y"),
    ("r6", "vertical", "parallel", "pkgfn3", "reorder", 730, "", "tier 1: older engine, GPs capped, 2 y"),
    ("r6", "vertical", "parallel", "bofn3", "reorder", 730, "", "tier 1: older engine, GPs capped, 2 y"),
    ("r6g", "conventional", "external", "random6", "generous", 1826, "", "uniform on the constrained space, 5 y"),
    ("r6g", "conventional", "external", "sobol6", "generous", 1826, "", "the same, scrambled Sobol, 5 y"),
    ("r6g", "conventional", "external", "random6_old", "generous", 1826, "", "Space.sample (k first, repaired), 5 y"),
    ("r6g", "conventional", "external", "expert", "generous", 1826, "", "r6g_arms, 5 y"),
    ("r6g", "conventional", "external", "pkgfn3", "generous", 1826, "", "r6g_arms, both fixes, 5 y"),
    ("r6g", "conventional", "external", "bofn3", "generous", 1826, "", "r6g_arms, both fixes, 5 y"),
    ("r6c", "conventional", "external", "fast", "generous", 1826, "", "tier 1b (the video's), 5 y"),
    ("r6g", "conventional", "external", "expert", "generous", 730, "", "pilot, 2 y"),
    ("r6c", "conventional", "external", "pkgfn3", "generous", 1826, "", "tier 1b, before the fixes, 5 y"),
    ("r6g", "conventional", "external", "pkgfn3", "generous", 730, "no6g-atomstd", "first fix (keepsim), pilot, 2 y"),
    ("r6g", "conventional", "external", "pkgfn3", "generous", 730, "", "both fixes, pilot, 2 y"),
    ("r6c", "conventional", "external", "bofn3", "generous", 1826, "", "tier 1b, before the fixes, 5 y"),
    ("r6g", "conventional", "external", "bofn3", "generous", 730, "no6g-atomstd", "first fix (keepsim), pilot, 2 y"),
    ("r6g", "conventional", "external", "bofn3", "generous", 730, "", "both fixes, pilot, 2 y"),
    ("r6c", "conventional", "external", "gpbo", "generous", 1826, "", "16 seeds, 5 y"),
    ("r6", "conventional", "external", "pkgfn3", "reorder", 730, "", "tier 1: older engine, GPs capped, 2 y"),
    ("r6", "conventional", "external", "bofn3", "reorder", 730, "", "tier 1: older engine, GPs capped, 2 y"),
]


def find(S, row):
    eng, lab, plan, pol, stock, days, extra, _ = row
    for rec in S.values():
        a = rec["arm"]
        if (a["engine"], a["lab"], a["plan"], a["policy"], a["stock"], int(a["days"]), a["extra"]) == \
                (eng, lab, plan, pol, stock, days, extra):
            return rec
    return None


def main(argv):
    S = json.loads((HERE / "table6g.json").read_text())
    rows = [(r, find(S, r)) for r in ROWS]
    rows = [(r, rec) for r, rec in rows if rec is not None]
    camps = (("flaime_al", "Aluminum"), ("onr_cu", "Copper"))
    fig, axes = plt.subplots(2, 2, figsize=(15, 2.2 + 0.42 * len(rows) * 2), gridspec_kw=dict(width_ratios=(1.5, 1)))
    for i, (k, title) in enumerate(camps):
        axd, axm = axes[i]
        ylabels = []
        for j, (r, rec) in enumerate(rows):
            y = len(rows) - 1 - j
            col = LAB[r[1]][0]
            C = rec["campaigns"][k]["targets"]
            horizon = int(rec["arm"]["days"])
            for tn, mk, ms in (("T1", "o", 6), ("T2", "^", 7)):
                d = C[tn]["median_day"]
                if d is not None:
                    axd.plot([d], [y], mk, color=col, ms=ms, mec="white", mew=1.0, zorder=3)
            t3 = C["T3"]
            if t3["q25"] is not None:                 # the middle half; to the horizon, dashed, past the last hit
                hi = t3["q75"] if t3["q75"] is not None else horizon
                axd.plot([t3["q25"], hi], [y, y], "-" if t3["q75"] is not None else "--", color=col, lw=2,
                         alpha=0.45, zorder=2, solid_capstyle="round")
            w5 = C["W5"]
            if w5["median_day"] is not None:
                axd.plot([w5["median_day"]], [y], "D", color=col, ms=7, mec="white", mew=1.0, zorder=4)
            near = f"; within 5 %: {w5['n_hit']}/{rec['n']}"
            if t3["median_day"] is not None:
                axd.plot([t3["median_day"]], [y], "s", color=col, ms=8, mec="white", mew=1.0, zorder=4)
                axd.text(t3["median_day"] + 25, y + 0.18, f"{t3['median_day']:.0f} d{near}", color=INK, fontsize=8,
                         va="bottom")
            else:
                axd.plot([horizon], [y], "s", mfc="white", mec=col, mew=1.5, ms=8, zorder=4)
                late = horizon > 1200                  # a five-year horizon: the note ends at the marker
                axd.text(horizon + (-25 if late else 25), y + 0.18,
                         f"T3 not reached by half ({t3['n_hit']}/{rec['n']}){near}", color=INK2, fontsize=8,
                         va="bottom", ha="right" if late else "left")
            if t3["direct_usd"] is not None:
                axm.barh([y + 0.17], [t3["direct_usd"] / 1e3], height=0.3, color=col, alpha=0.55)
                axm.barh([y - 0.17], [t3["allin_usd"] / 1e3], height=0.3, color=col)
                few = "" if t3["median_day"] is not None else f"  (the {t3['n_hit']} of {rec['n']} that reached it)"
                axm.text(t3["allin_usd"] / 1e3 * 1.04, y - 0.17, f"${t3['allin_usd'] / 1e3:,.0f}k{few}", va="center",
                         fontsize=8, color=INK)
                axm.text(t3["direct_usd"] / 1e3 * 1.04, y + 0.17, f"${t3['direct_usd'] / 1e3:,.0f}k", va="center",
                         fontsize=8, color=INK2)
            pl = "funnel" if (r[3] == "fast" and k == "onr_cu") else PLANNER.get(r[3], r[3])   # copper's `fast`
            prov = ", provisional" if r[3] in PROVISIONAL else ""
            ylabels.append((y, f"{pl}, {LAB[r[1]][1]}{prov}\n{r[7]}  (n={rec['n']})"))
        for ax in (axd, axm):
            ax.set_yticks([y for y, _ in ylabels])
            ax.set_yticklabels([s for _, s in ylabels] if ax is axd else [], fontsize=8, color=INK)
            ax.grid(axis="x", color=GRID, lw=0.8)
            ax.set_axisbelow(True)
            for sp in ("top", "right", "left"):
                ax.spines[sp].set_visible(False)
            ax.tick_params(axis="y", length=0)
            ax.tick_params(axis="x", colors=INK2, labelsize=8)
        axd.set_xlim(0, 2050)
        axd.set_xlabel("days from the money arriving (median over seeds)", fontsize=9, color=INK2)
        axd.set_title(f"{title}: days to T1 (\u25cf), T2 (\u25b2), T3 (\u25a0, bar: its middle half)\n"
                      "and to within 5 % of the oracle's best (\u25c6, where half the seeds got there)", fontsize=10,
                      color=INK, loc="left")
        axm.set_xscale("log")
        axm.set_xlabel("$k, median over the seeds that reached T3 (log scale)", fontsize=9, color=INK2)
        axm.set_title("Money by the day T3 was reached\nlight: the campaign's own; dark: plus its share of the lab",
                      fontsize=10, color=INK, loc="left")
    handles = [plt.Line2D([], [], marker="s", ls="", color=c, ms=8, label=l) for c, l in LAB.values()]
    fig.legend(handles=handles, loc="upper right", frameon=False, fontsize=9, ncol=2)
    fig.suptitle("Round 6g: days and money to each target, by lab and planner, random search first (simulated)\n"
                 "The pilots are 2-year runs of a few seeds (n beside each); tier 1 is an older engine; BO rows are "
                 "provisional (issue 591)", fontsize=11, color=INK, x=0.01, y=0.998, ha="left", va="top")
    fig.tight_layout(rect=(0, 0, 1, 0.978))
    out = HERE / "fig6g.png"
    fig.savefig(out, dpi=150)
    print(out)


if __name__ == "__main__":
    main(sys.argv[1:])
