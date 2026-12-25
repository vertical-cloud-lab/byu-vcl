"""Issue 591: the short paired campaigns, old search against new, as a check (not a result: one seed a pair).

Each pair is two rows of ``bench6.simulate`` (saved by ``snap.py`` as ``row_<run id>_d<days>.pkl.xz``, or by the
command in README.md) with the same lab, stock, seed and switches, one planner each. Read at the same day (the
shorter run's last), both campaigns: the best new alloy's measured utility, how many new alloys were tested, the
first day a new alloy scored above 0, the money spent, the targets' days, the thinking time charged, the planner's
counters and the run's wall time. The figure is each campaign's best new alloy so far against the day.

    python out/twin6/checks/acqopt591/paired.py OLD_ROW NEW_ROW [OLD_ROW NEW_ROW ...] [--days D]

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
INK, INK2, GRID, BLUE, GRAY = "#191919", "#666666", "#e6e6e6", "#257de0", "#9c9c9c"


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


def compare(pairs, days=None):
    rows, lines = [], []
    for po, pn in pairs:
        o, n = load(po), load(pn)
        d = days or min(o["days_run"], n["days_run"])
        for k in o["campaigns"]:
            a, b = at_day(o["campaigns"][k], d), at_day(n["campaigns"][k], d)
            rows.append(dict(campaign=k, day=d, old=o["cfg"]["policy"], new=n["cfg"]["policy"], arm=label(o),
                             a=a, b=b,
                             old_counts=o["campaigns"][k]["policy_counts"], new_counts=n["campaigns"][k]["policy_counts"],
                             old_s=o.get("seconds"), new_s=n.get("seconds"), old_dirty=o["code"].get("twin_dirty"),
                             new_dirty=n["code"].get("twin_dirty"), old_commit=o["code"].get("commit"),
                             new_commit=n["code"].get("commit"), curve_old=o["campaigns"][k]["curve_new"],
                             curve_new=n["campaigns"][k]["curve_new"], old_row=Path(po).name, new_row=Path(pn).name,
                             think_old=think_h(o, k), think_new=think_h(n, k)))
    return rows


def report(rows, out=HERE / "paired"):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out.mkdir(parents=True, exist_ok=True)
    L = ["# Issue 591: short paired campaigns, old search against new (a check, one seed a pair)", "",
         "| Arm | Planners | Campaign | Day | Best new (old → new) | New alloys tested | First new alloy above 0 (day) | "
         "Share of new alloys above 0 | Thinking charged, h | Run wall s |", "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        a, b = r["a"], r["b"]
        th = lambda t: "-" if not t else f"{t['charged_h']:.2f}"
        L.append(f"| {r['arm']} | `{r['old']}` → `{r['new']}` | {r['campaign']} | {r['day']:.0f} | "
                 f"{a['best_new']:.3f} → {b['best_new']:.3f} | {a['n_new']} → {b['n_new']} | "
                 f"{a['first_pos']} → {b['first_pos']} | {a['share_pos']} → {b['share_pos']} | "
                 f"{th(r['think_old'])} → {th(r['think_new'])} | "
                 f"{r['old_s'] and round(r['old_s'])} → {r['new_s'] and round(r['new_s'])} |")
    L += ["", "Counters of the new planners (decisions, picks, polished picks, GA runs and finalists, settings polished):", ""]
    for r in rows:
        c = {k: v for k, v in r["new_counts"].items() if isinstance(v, (int, float)) and v}
        L.append(f"- {r['arm']} `{r['new']}`, {r['campaign']}: {json.dumps(c)}")
    (out / "paired.md").write_text("\n".join(L) + "\n")
    n = len(rows)
    fig, axes = plt.subplots(1, n, figsize=(3.4 * n, 3.1), sharey=True, squeeze=False)
    for ax, r in zip(axes[0], rows):
        for cur, col, lab in ((r["curve_old"], GRAY, "old search"), (r["curve_new"], BLUE, "new search")):
            xs = [0.0] + [x[0] for x in cur if x[0] <= r["day"]] + [r["day"]]
            ys = [0.0] + [x[2] for x in cur if x[0] <= r["day"]]
            ys = ys + [ys[-1]]
            ax.step(xs, ys, where="post", color=col, lw=2, label=lab)
        ax.set_title(f"{r['arm']}, {r['campaign']}\n{r['old']} vs {r['new']}", fontsize=8.5, color=INK, loc="left")
        ax.set_xlabel("day", color=INK2, fontsize=8.5)
        ax.grid(axis="y", color=GRID, lw=0.8)
        ax.tick_params(colors=INK2, labelsize=8, length=0)
        for s in ax.spines.values():
            s.set_visible(False)
    axes[0][0].set_ylabel("best new alloy so far (utility)", color=INK2, fontsize=8.5)
    axes[0][0].legend(frameon=False, fontsize=8, labelcolor=INK, loc="upper left")
    fig.suptitle("Paired campaigns, old search (gray) against new (blue), one seed each (simulated)", x=0.01,
                 ha="left", color=INK, fontsize=10)
    fig.tight_layout()
    fig.savefig(out / "paired.png", dpi=150)
    plt.close(fig)
    (out / "paired.json").write_text(json.dumps([{k: v for k, v in r.items() if not k.startswith("curve")}
                                                 for r in rows], indent=1, default=str))
    return rows


if __name__ == "__main__":
    a = sys.argv[1:]
    days = None
    if "--days" in a:
        i = a.index("--days")
        days = float(a[i + 1])
        a = a[:i] + a[i + 2:]
    pairs = list(zip(a[0::2], a[1::2]))
    report(compare(pairs, days))
