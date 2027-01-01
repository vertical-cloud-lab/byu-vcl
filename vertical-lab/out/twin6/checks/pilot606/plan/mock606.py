"""PR 606's benchmark plan: mock-ups of its two headline figures, drawn from the pilot's data and labeled as such.

* ``fig_mock_spend606.png``: best new aluminum alloy demonstrated, as a share of its seed's oracle optimum, against the
  lab's new spend, every pilot arm, mean over seeds with a 90 % t-band (the MS&T talk's figure, one panel per lab);
* ``fig_mock_fourway606.png``: the lab-against-planner comparison, best alloy against simulated days, conventional or
  automated lab by researcher-led or AI-planned. The pilot ran no researcher-led planner, so those two panels are
  empty and say which stage fills them.

    python out/twin6/checks/pilot606/plan/mock606.py

Reads ``results/runs/`` (as ``analyze606.load``) and ``oracle/oracle606.json``. Everything is simulated.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "results"))
import analyze606 as A                                    # noqa: E402

ORACLE = json.loads((HERE.parent / "oracle" / "oracle606.json").read_text())["seeds"]
INK, INK2, GRID = A.INK, A.INK2, A.GRID


def table():
    T = {}
    for r in A.load():
        T.setdefault((r["lab"], r["pol"]), {})[r["seed"]] = r
    return T


def pct(r, y):
    return 100.0 * np.asarray(y) / ORACLE[str(r["seed"])][A.KEY]["oracle"]


def new_spend_curve(r):
    """(day, new spend since the start, best) with the spend counted from the run's first spend record."""
    s0 = r["spend_curve"][0][1] if r["spend_curve"] else 0.0
    return [(d, s - s0, u) for d, s, u in r["curve"]]


def band(Y):
    n = len(Y)
    m = Y.mean(0)
    h = stats.t.ppf(0.95, n - 1) * Y.std(0, ddof=1) / math.sqrt(n) if n > 1 else np.zeros_like(m)
    return m, m - h, m + h


def style(ax):
    A._style(ax)
    ax.grid(axis="y", color=GRID, lw=0.8)


def fig_spend(T, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.0))
    for ax, lab in zip(axes, A.LABS):
        style(ax)
        arms = [a for a in A.ARMS if (lab, a) in T]
        s0 = {a: [r["spend_curve"][0][1] for r in T[(lab, a)].values()] for a in arms}
        hi = min(r["spent"] - r["spend_curve"][0][1] for a in arms for r in T[(lab, a)].values())
        grid = np.linspace(0, hi, 300)
        ends = []
        for a in arms:
            Y = np.array([pct(r, A.step_on(new_spend_curve(r), grid, 1)) for r in T[(lab, a)].values()])
            m, lo, up = band(Y)
            ax.fill_between(grid / 1e3, lo, up, color=A.COL[a], alpha=0.10, lw=0)
            ax.plot(grid / 1e3, m, color=A.COL[a], lw=2, label=A.disp(a))     # the random searches: uncapped
            ends.append((m[-1], a))
        t1 = np.mean([100 * ORACLE[str(s)][A.KEY]["T1"] / ORACLE[str(s)][A.KEY]["oracle"] for s in range(8)])
        t1_line = ax.axhline(t1, color=INK2, lw=1, ls="--")
        ax.set_ylim(0, 100)
        ax.set_xlim(0, grid[-1] / 1e3)
        ax.set_xlabel("new spend since the start, $k (to the smallest total among the lab's runs)", fontsize=8,
                      color=INK2)
        ax.set_ylabel("best new alloy demonstrated, % of the seed's optimum", fontsize=8, color=INK2)
        ns = sorted({len(T[(lab, a)]) for a in arms})
        ax.set_title(f"{A.LAB_NAME[lab]} lab: {len(arms)} pilot arms, {'-'.join(str(n) for n in ns)} seeds",
                     fontsize=8.5, color=INK, loc="left")
        h, l = ax.get_legend_handles_labels()
        order = [l.index(A.disp(a)) for _, a in sorted(ends, reverse=True)]
        ax.legend([h[i] for i in order] + [t1_line],
                  [f"{l[i]}  {dict((A.disp(a), e) for e, a in ends)[l[i]]:.0f} %" for i in order]
                  + [f"best known alloy (T1)  {t1:.0f} %"],
                  fontsize=7, frameon=False, labelspacing=0.25, handlelength=1.8,
                  title="at the right edge, % of the optimum", title_fontsize=7,
                  # clear of the curves: below the T1 line on the left, under the curves on the right
                  **(dict(loc="lower right") if lab == "vertical" else
                     dict(loc="upper left", bbox_to_anchor=(0.0, 0.84))))
    fig.suptitle("PILOT DATA, MOCK-UP (simulated, one year): the benchmark's headline figure. Line: mean over seeds; "
                 "band: 90 % t-interval. The benchmark adds tiered screening, the researcher-led campaign, BOFN "
                 "without reuse, pKGFN and SAASBO in the automated lab, 16+ seeds and longer horizons. Uncapped: the "
                 "pilot's random searches lacked the mineral-burden cap (fault 2); the benchmark's have it.",
                 fontsize=8, color=INK2, x=0.01, ha="left", wrap=True)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(path, dpi=150)
    plt.close(fig)


def fig_fourway(T, path, arm="gpbo7"):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(2, 2, figsize=(11, 7.0), sharex=True, sharey=True)
    grid = np.linspace(0, 365, 366)
    t1 = np.mean([100 * ORACLE[str(s)][A.KEY]["T1"] / ORACLE[str(s)][A.KEY]["oracle"] for s in range(8)])
    for i, lab in enumerate(("conventional", "vertical")):
        for j, who in enumerate(("researcher-led", "AI-planned")):
            ax = axes[i, j]
            style(ax)
            ax.axhline(t1, color=INK2, lw=1, ls="--")
            if who == "researcher-led":
                ax.text(0.5, 0.55, "not in the pilot\n\nstage 2 runs the researcher-led campaign (expert, round "
                        "6g's\nmeetings, batches and decision time) here, 16+ seeds", ha="center", va="center",
                        fontsize=8, color=INK2, transform=ax.transAxes)
            else:
                rr = list(T[(lab, arm)].values())
                Y = np.array([pct(r, A.step_on(r["curve"], grid, 0)) for r in rr])
                m, lo, up = band(Y)
                ax.fill_between(grid, lo, up, color=A.COL[arm], alpha=0.15, lw=0)
                ax.plot(grid, m, color=A.COL[arm], lw=2)
                for y in Y:
                    ax.plot(grid, y, color=A.COL[arm], lw=0.6, alpha=0.35)
                reach = []
                for r, y in zip(rr, Y):
                    k = np.nonzero(y >= 100 * ORACLE[str(r["seed"])][A.KEY]["T1"] /
                                   ORACLE[str(r["seed"])][A.KEY]["oracle"])[0]
                    reach.append(grid[k[0]] if len(k) else None)
                got = [x for x in reach if x is not None]
                txt = (f"reached its seed's T1 in {len(got)} of {len(rr)} runs"
                       + (f", median day {np.median(got):.0f}" if got else ""))
                # lower right: by then the curves have risen, so only thin risers pass behind the text
                ax.text(0.98, 0.03, f"{arm} (standard BO), pilot, {len(rr)} seeds:\n{txt}", fontsize=7.5,
                        color=INK, transform=ax.transAxes, ha="right", va="bottom")
            ax.set_ylim(0, 100)
            ax.set_xlim(0, 365)
            if i == 0:
                ax.set_title(who, fontsize=9, color=INK)
            if j == 0:
                ax.set_ylabel(f"{A.LAB_NAME[lab]} lab\nbest new alloy, % of optimum", fontsize=8, color=INK)
            if i == 1:
                ax.set_xlabel("simulated day (the benchmark runs the conventional lab to day 1,826)", fontsize=8,
                              color=INK2)
    fig.suptitle("PILOT DATA, MOCK-UP (simulated): lab against planner. Thick line: mean over seeds; band: 90 % "
                 "t-interval; thin lines: seeds; dashed: best known alloy (T1)", fontsize=8.5, color=INK2, x=0.01,
                 ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main():
    T = table()
    fig_spend(T, HERE / "fig_mock_spend606.png")
    fig_fourway(T, HERE / "fig_mock_fourway606.png")


if __name__ == "__main__":
    main()
