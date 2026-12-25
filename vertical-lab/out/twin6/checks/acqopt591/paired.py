"""Issue 591: the short paired campaigns, old search against new, with random search alongside, as a check (not a
result: one seed an arm).

Each arm is three rows of ``bench6.simulate`` with the same lab, stock, seed and switches, one planner each: the old
planner, its replacement, and ``random_uniform`` (random search: every new design uniform on the same constrained
region). Read at the same day (the shortest run's last), both campaigns: the best new alloy's utility (its true value, from the campaign's record), how
many new alloys were tested, the first day a new alloy scored above 0, the share above 0, the thinking time charged
and the run's wall time (a shared runner: a rough guide only). The figure is each campaign's best new alloy so far
against the day.

    python out/twin6/checks/acqopt591/paired.py OLD_ROW NEW_ROW RANDOM_ROW [OLD NEW RANDOM ...] [--days D]

A row may be given as ``PATH=label`` to name it in place of its policy (two runs of one planner).

Everything is simulated.
"""
from __future__ import annotations

import json
import lzma
import pickle
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
NEW, OLD, RAND = "#257de0", "#f47230", "#00b894"   # as in study.py: categorical slots 1-3 (validated)


def load(p):
    with lzma.open(p, "rb") as fh:
        return pickle.load(fh)


def at_day(c, day):
    """A campaign's numbers at ``day`` (from its curve of new alloys and its list of demonstrated ones)."""
    cur = [x for x in c["curve_new"] if x[0] <= day]
    new = [d for d in c.get("demonstrated", []) if not d.get("ref") and d["t_h"] / 24.0 <= day]
    pos = [d["t_h"] / 24.0 for d in new if d["u"] > 0]
    return dict(best_new=cur[-1][2] if cur else 0.0, n_new=len({d["design"] for d in new}),
                first_pos=round(min(pos), 1) if pos else None, spent_new=cur[-1][1] if cur else None,
                mean_u=round(float(np.mean([d["u"] for d in new])), 4) if new else None,
                share_pos=round(float(np.mean([d["u"] > 0 for d in new])), 3) if new else None)


def think_h(row, key):
    """Round 6f's thinking time charged to a campaign (hours on the reference machine, by kind), and the delay it
    caused."""
    c = (((row.get("r6") or {}).get("r6c") or {}).get("r6f") or {}).get("campaigns", {}).get(key)
    if not c:
        return None
    return dict(charged_h=round(c["charged_h"], 3), delay_h=round(c["delay_h"], 3),
                by={k: round(v["h"], 3) for k, v in c["by"].items()})


def label(row):
    c = row["cfg"]
    return f"{c['lab']} s{c['seed']}"


def compare(arms, days=None):
    rows = []
    for spec in arms:
        paths = [x.split("=")[0] for x in spec]                   # ROW or ROW=label (the label replaces the policy)
        names = [x.split("=", 1)[1] if "=" in x else None for x in spec]
        R = [load(p) for p in paths]
        d = days or min(r["days_run"] for r in R)
        for k in R[0]["campaigns"]:
            rows.append(dict(campaign=k, day=d, arm=label(R[0]),
                             planners=[nm or r["cfg"]["policy"] for r, nm in zip(R, names)],
                             at=[at_day(r["campaigns"][k], d) for r in R],
                             counts=[r["campaigns"][k]["policy_counts"] for r in R],
                             seconds=[r.get("seconds") for r in R], dirty=[r["code"].get("twin_dirty") for r in R],
                             commit=[r["code"].get("commit") for r in R],
                             tree_start=[r["code"].get("twin_tree_start") for r in R],
                             curves=[r["campaigns"][k]["curve_new"] for r in R], rows=[Path(p).name for p in paths],
                             think=[think_h(r, k) for r in R], switches=sorted((R[0]["cfg"].get("opts") or {}).keys())))
    return rows


COLORS = (OLD, NEW, RAND)                        # old search, new search, random search
NAMES = ("old search", "new search", "random search")


def report(rows, out=HERE / "paired"):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out.mkdir(parents=True, exist_ok=True)
    L = ["# Issue 591: short paired campaigns, old search against new, random search alongside (a check, one seed an "
         "arm)", "",
         "Each cell is old → new · random. Everything is simulated.", "",
         "| Arm | Planners | Campaign | Day | Best new alloy | New alloys tested | First new alloy above 0 (day) | "
         "Share of new alloys above 0 | Thinking charged, h | Run wall s |", "|---|---|---|---|---|---|---|---|---|---|"]
    f3 = lambda xs, f: f"{f(xs[0])} → {f(xs[1])} · {f(xs[2])}" if len(xs) > 2 else " → ".join(f(x) for x in xs)
    _th = lambda t: "-" if not t else f"{t['charged_h']:.2f}"           # noqa: E731
    for r in rows:
        a = r["at"]
        L.append(f"| {r['arm']} | {' / '.join('`' + p + '`' for p in r['planners'])} | {r['campaign']} | {r['day']:.0f} | "
                 f"{f3([x['best_new'] for x in a], lambda x: f'{x:.3f}')} | {f3([x['n_new'] for x in a], str)} | "
                 f"{f3([x['first_pos'] for x in a], str)} | {f3([x['share_pos'] for x in a], str)} | "
                 f"{f3(r['think'], _th)} | "
                 f"{f3(r['seconds'], lambda x: '-' if x is None else str(round(x)))} |")
    L += ["", "The new planners' counters (decisions, picks, polished picks, failed designs, designs in flight, GA runs "
          "and finalists, settings polished):", ""]
    for r in rows:
        c = {k: v for k, v in r["counts"][1].items() if isinstance(v, (int, float)) and v}
        L.append(f"- {r['arm']} `{r['planners'][1]}`, {r['campaign']}: {json.dumps(c)}")
    L += ["", "Rows: the twin/ tree each run started from, the commit at its end, and `twin_dirty` (true when twin/ "
          "changed while the run went, which commits during this session did; each run imports its code at the "
          "start):", ""]
    seen = set()
    for r in rows:
        for nm, t, c, d in zip(r["rows"], r["tree_start"], r["commit"], r["dirty"]):
            if nm not in seen:
                seen.add(nm)
                L.append(f"- `{nm}`: tree {str(t)[:7]} at the start, commit {str(c)[:7]} at the end, dirty {d}")
    (out / "paired.md").write_text("\n".join(L) + "\n")
    arms = []                                               # columns: one per comparison; rows: one per campaign
    for r in rows:
        if (r["arm"], tuple(r["planners"])) not in arms:
            arms.append((r["arm"], tuple(r["planners"])))
    camps = sorted({r["campaign"] for r in rows}, key=lambda c: (c != "flaime_al", c))
    lab_name = {"vertical": "automated lab", "conventional": "conventional lab"}
    camp_name = {"flaime_al": "aluminum", "onr_cu": "copper"}
    fig, axes = plt.subplots(len(camps), len(arms), figsize=(3.5 * len(arms), 2.8 * len(camps) + 0.6), sharey=True,
                             squeeze=False)
    for r in rows:
        ax = axes[camps.index(r["campaign"])][arms.index((r["arm"], tuple(r["planners"])))]
        curves = []
        for cur in r["curves"]:
            xs = [0.0] + [x[0] for x in cur if x[0] <= r["day"]] + [r["day"]]
            ys = [0.0] + [x[2] for x in cur if x[0] <= r["day"]]
            curves.append((xs, ys + [ys[-1]]))
        same = len(curves) > 1 and curves[0] == curves[1]          # e.g. the GA never started: draw new dashed on old
        for i, ((xs, ys), col, lab) in enumerate(zip(curves, COLORS, NAMES)):
            ax.step(xs, ys, where="post", color=col, lw=2, label=lab, ls=(0, (4, 3)) if same and i == 1 else "-")
        if all(max(ys) <= 0 for _, ys in curves):
            ax.text(0.5, 0.5, "no new alloy above 0 in any of the three", transform=ax.transAxes, ha="center",
                    va="center", fontsize=7.5, color=INK2)
        lab0 = r["arm"].split()[0]
        ax.set_title(f"{lab_name.get(lab0, lab0)}, {camp_name.get(r['campaign'], r['campaign'])}\n"
                     f"{' / '.join(r['planners'])}{' (old = new)' if same else ''}", fontsize=8, color=INK,
                     loc="left")
        ax.set_xlabel("day", color=INK2, fontsize=8.5)
        ax.grid(axis="y", color=GRID, lw=0.8)
        ax.tick_params(colors=INK2, labelsize=8, length=0)
        for sp_ in ax.spines.values():
            sp_.set_visible(False)
    for i in range(len(camps)):
        axes[i][0].set_ylabel("best new alloy so far\n(true utility)", color=INK2, fontsize=8.5)
    axes[0][0].legend(frameon=False, fontsize=8, labelcolor=INK, loc="upper left")
    fig.suptitle("Paired campaigns: old search, new search and random search; one seed each, a check (simulated)",
                 x=0.01, ha="left", color=INK, fontsize=10)
    fig.tight_layout()
    fig.savefig(out / "paired.png", dpi=150)
    plt.close(fig)
    (out / "paired.json").write_text(json.dumps([{k: v for k, v in r.items() if k != "curves"} for r in rows],
                                                indent=1, default=str))
    return rows


if __name__ == "__main__":
    a = sys.argv[1:]
    days = None
    if "--days" in a:
        i = a.index("--days")
        days = float(a[i + 1])
        a = a[:i] + a[i + 2:]
    report(compare([a[i:i + 3] for i in range(0, len(a), 3)], days))
