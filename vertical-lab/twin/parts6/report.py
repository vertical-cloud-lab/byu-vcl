"""Calendar time to each qualification gate, per part and arm: the median seed and the band across seeds; the
benchmark table across arms; the figures.

    python -m twin.parts6.report [runs.jsonl]       # out/parts6/summary.json, tables.md, fig/gates.png, fig/curves.png

A gate a seed never reached within the horizon counts as later than the horizon: medians and bands are taken over
all seeds with those runs ordered last, and a median that falls on one is reported as "not reached".
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "out" / "parts6"
GATES = ("G1", "G2", "G3", "G4")
GATE_NAME = {"G1": "print window", "G2": "coupon allowables", "G3": "first article", "G4": "qualified"}
ARMS = ("pkgfn", "bofn", "gp", "conventional")


def load(path=None):
    path = Path(path) if path else OUT / "runs" / "runs.jsonl"
    rows = [json.loads(x) for x in path.read_text().splitlines() if x.strip()]
    return rows


def q(vals, horizon, p):
    """Percentile ``p`` of gate days with not-reached as +inf; None if it falls on a not-reached run."""
    v = np.array([x if x is not None else math.inf for x in vals], float)
    v.sort()
    k = (len(v) - 1) * p / 100.0
    lo, hi = int(math.floor(k)), int(math.ceil(k))
    if not np.isfinite(v[hi]):
        return None
    return float(v[lo] + (v[hi] - v[lo]) * (k - lo))


def stats(rows, horizon):
    out = {}
    for g in GATES:
        vals = [r["gates_d"][g] for r in rows]
        usd = [r["gates_usd"][g] for r in rows if r["gates_usd"][g] is not None]
        out[g] = dict(n=len(vals), reached=sum(v is not None for v in vals), median=q(vals, horizon, 50),
                      p25=q(vals, horizon, 25), p75=q(vals, horizon, 75),
                      min=min([v for v in vals if v is not None], default=None),
                      max=max([v for v in vals if v is not None], default=None) if all(v is not None for v in vals)
                      else None, usd_median=float(np.median(usd)) if usd else None,
                      days=vals)
    return out


def median_seed(rows, gate="G4"):
    """The seed whose time to the gate is the median (not-reached last); falls back to earlier gates."""
    for g in (gate, "G3", "G2", "G1"):
        vals = [(r["gates_d"][g] if r["gates_d"][g] is not None else math.inf, r["seed"]) for r in rows]
        if sum(np.isfinite(v) for v, _ in vals) * 2 >= len(vals):
            vals.sort()
            return vals[(len(vals) - 1) // 2][1], g
    return rows[0]["seed"], None


def summarize(rows):
    from twin.parts6 import network as N
    horizon = max(r["days"] for r in rows)
    S = {"horizon_days": horizon, "parts": {}, "sources": rows[0].get("sources"), "commit": rows[0].get("tag")}
    for pid, part in N.PARTS.items():
        S["parts"][pid] = {}
        for arm in ARMS:
            rr = [r for r in rows if r["part"] == pid and r["arm"] == arm]
            if not rr:
                continue
            st = stats(rr, horizon)
            ms, mg = median_seed(rr)
            vpy = part.volume_per_yr * part.price_usd
            g4 = st["G4"]["median"]
            S["parts"][pid][arm] = dict(
                seeds=len(rr), gates=st, median_seed=ms, median_seed_gate=mg,
                spend_total_median=float(np.median([r["spend_total"] for r in rr])),
                cpu_s_median=float(np.median([r["cpu_s"] for r in rr])),
                lots_median=float(np.median([r["counts"]["lots"] for r in rr])),
                runs_median=float(np.median([r["counts"]["runs"] for r in rr])),
                bars_median=float(np.median([r["counts"]["bars"] for r in rr])),
                fa_fail_median=float(np.median([r["counts"]["fa_fail"] for r in rr])),
                room_d_median=float(np.median([r["room_d"] for r in rr])) if rr[0].get("room_d") else None,
                value_per_yr=vpy, value_source=part.value_source,
                value_forgone_to_G4=None if g4 is None else round(vpy * g4 / 365.0, 0))
    return S


def fmt_d(x):
    return "not reached" if x is None else f"{x:,.0f}"


def band(g):
    lo = "-" if g["p25"] is None else f"{g['p25']:,.0f}"
    hi = "not reached" if g["p75"] is None else f"{g['p75']:,.0f}"
    return f"{lo} to {hi}"


def tables(S) -> str:
    from twin.parts6 import network as N
    from twin.parts6 import policies as P
    H = S["horizon_days"]
    L = []
    L.append(f"Everything here is simulated. Horizon {H:,} days (five years), no stopping rule, "
             f"{min(a['seeds'] for p in S['parts'].values() for a in p.values())} seeds per arm and part. Days from "
             "the day the money arrives; the vertical lab's facility is ready between day 60 and day 100 (drawn per "
             "seed). Median seed, then the band across seeds (25th to 75th percentile); \"not reached\" means "
             "later than the horizon.\n")
    L.append("## Benchmark: days to qualification (G4) by part and arm\n")
    L.append("| Part | " + " | ".join(P.ARM_LABEL[a] for a in ARMS) + " |")
    L.append("|---|" + "---|" * len(ARMS))
    for pid, d in S["parts"].items():
        cells = []
        for a in ARMS:
            if a not in d:
                cells.append("")
                continue
            g = d[a]["gates"]["G4"]
            cells.append(f"**{fmt_d(g['median'])}** ({band(g)}; {g['reached']}/{g['n']})")
        L.append(f"| {pid} | " + " | ".join(cells) + " |")
    # aggregate: speed-up against the conventional lab, by gate (geometric mean over parts with both reached)
    L.append("\n## Benchmark across arms: every gate, all six parts\n")
    L.append("| Arm | G1 median days (range over parts) | G2 | G3 | G4 | parts qualified (median seed) | seeds "
             "qualified | speed-up to G2 vs conventional | speed-up to G4 vs conventional | spend to G4, median "
             "($k) |")
    L.append("|---|---|---|---|---|---|---|---|---|---|")
    for a in ARMS:
        row = [P.ARM_LABEL[a]]
        for g in GATES:
            ms = [d[a]["gates"][g]["median"] for d in S["parts"].values() if a in d]
            fin = [m for m in ms if m is not None]
            row.append(f"{np.median(fin):,.0f} ({min(fin):,.0f}-{max(fin):,.0f}; {len(fin)}/6)" if fin else
                       "not reached")
        nq = sum(1 for d in S["parts"].values() if a in d and d[a]["gates"]["G4"]["median"] is not None)
        row.append(f"{nq}/6")
        sq = sum(d[a]["gates"]["G4"]["reached"] for d in S["parts"].values() if a in d)
        tot = sum(d[a]["gates"]["G4"]["n"] for d in S["parts"].values() if a in d)
        row.append(f"{sq}/{tot}")
        for g in ("G2", "G4"):
            r = []
            for d in S["parts"].values():
                if a in d and "conventional" in d:
                    x, c = d[a]["gates"][g]["median"], d["conventional"]["gates"][g]["median"]
                    if x is not None and c is not None and x > 0:
                        r.append(c / x)
            row.append(f"{math.exp(np.mean(np.log(r))):.2f}x (n={len(r)})" if r else "-")
        us = [d[a]["gates"]["G4"]["usd_median"] for d in S["parts"].values() if a in d and
              d[a]["gates"]["G4"]["usd_median"] is not None]
        row.append(f"{np.median(us) / 1000:,.0f}" if us else "-")
        L.append("| " + " | ".join(row) + " |")
    L.append("\nSpeed-up: the conventional lab's median days over the arm's, geometric mean over the parts where both "
             "reached the gate at the median seed.\n")
    for pid, d in S["parts"].items():
        part = N.PARTS[pid]
        L.append(f"## {pid}: {part.name} ({part.material})\n")
        L.append(f"Value: {part.volume_per_yr:,.0f} a year at ${part.price_usd:,.0f} ({part.value_source}). "
                 f"FT-1 piece: {part.ft1_piece}.\n")
        L.append("| Arm | G1 print window | G2 coupon allowables | G3 first article | G4 qualified | spend to G4 "
                 "(median, $k) | value forgone to G4 ($k) | lots / atomizer runs / bars (median) | first articles "
                 "failed (median) | median seed |")
        L.append("|---|---|---|---|---|---|---|---|---|---|")
        for a in ARMS:
            if a not in d:
                continue
            x = d[a]
            cells = []
            for g in GATES:
                gg = x["gates"][g]
                cells.append(f"**{fmt_d(gg['median'])}** ({band(gg)}; {gg['reached']}/{gg['n']})")
            u4 = x["gates"]["G4"]["usd_median"]
            vf = x["value_forgone_to_G4"]
            L.append(f"| {P.ARM_LABEL[a]} | " + " | ".join(cells) +
                     f" | {'-' if u4 is None else f'{u4 / 1000:,.0f}'} | {'-' if vf is None else f'{vf / 1000:,.0f}'}"
                     f" | {x['lots_median']:.0f} / {x['runs_median']:.0f} / {x['bars_median']:.0f} | "
                     f"{x['fa_fail_median']:.0f} | {x['median_seed']} ({x['median_seed_gate']}) |")
        L.append("")
    return "\n".join(L)


def fig_gates(S, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from twin.parts6 import policies as P
    H = S["horizon_days"]
    col = {"G1": "#fb8c00", "G2": "#d81b60", "G3": "#00897b", "G4": "#37474f"}
    fig, axs = plt.subplots(3, 2, figsize=(15, 11), sharex=True)
    for ax, (pid, d) in zip(axs.ravel(), S["parts"].items()):
        ylab = []
        for i, a in enumerate(ARMS):
            if a not in d:
                continue
            y0 = len(ARMS) - 1 - i
            ylab.append((y0, P.ARM_LABEL[a]))
            for j, g in enumerate(GATES):
                gg = d[a]["gates"][g]
                y = y0 + 0.27 - j * 0.18
                days = [v for v in gg["days"] if v is not None]
                if days:
                    ax.plot([min(days), max(days)], [y, y], color=col[g], lw=0.8, alpha=0.6)
                lo = gg["p25"]
                hi = gg["p75"] if gg["p75"] is not None else H
                if lo is not None:
                    ax.plot([lo, hi], [y, y], color=col[g], lw=4.5, alpha=0.45, solid_capstyle="butt")
                if gg["median"] is not None:
                    ax.plot(gg["median"], y, "o", color=col[g], ms=6, mec="white", mew=0.8, zorder=3)
                nr = gg["n"] - gg["reached"]
                if nr:
                    ax.text(H + 15, y, f"{nr} not", fontsize=6.5, color=col[g], va="center")
        ax.set_yticks([y for y, _ in ylab])
        ax.set_yticklabels([t for _, t in ylab], fontsize=8.5)
        ax.set_xlim(0, H + 120)
        ax.axvspan(60, 100, color="#90a4ae", alpha=0.15, lw=0)
        ax.set_title(pid, fontsize=11, fontweight="bold", loc="left")
        ax.grid(axis="x", color="#e0e0e0", lw=0.6)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    for ax in axs[-1]:
        ax.set_xlabel("days from the day the money arrives")
    hs = [plt.Line2D([], [], color=col[g], marker="o", lw=4, alpha=0.7, label=f"{g} {GATE_NAME[g]}") for g in GATES]
    hs.append(plt.Rectangle((0, 0), 1, 1, color="#90a4ae", alpha=0.3, label="facility ready (day 60-100)"))
    fig.legend(handles=hs, loc="lower center", ncol=5, fontsize=9, frameon=False)
    fig.suptitle("Calendar time to each qualification gate: median seed (dot), 25th-75th percentile (bar), range (line); "
                 f"{S['horizon_days']:,}-day horizon, simulated", fontsize=12, fontweight="bold")
    fig.tight_layout(rect=(0, 0.04, 1, 0.96))
    fig.savefig(path, dpi=110)
    plt.close(fig)


def fig_curves(rows, S, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from twin.parts6 import policies as P
    H = S["horizon_days"]
    col = {"pkgfn": "#d81b60", "bofn": "#1e88e5", "gp": "#fb8c00", "conventional": "#546e7a"}
    grid = np.arange(0, H + 1, 5.0)
    fig, axs = plt.subplots(2, 3, figsize=(15, 8), sharex=True)
    for ax, pid in zip(axs.ravel(), S["parts"]):
        for a in ARMS:
            rr = [r for r in rows if r["part"] == pid and r["arm"] == a]
            if not rr:
                continue
            M = np.full((len(rr), len(grid)), np.nan)
            for i, r in enumerate(rr):
                b = r["best"]
                if not b:
                    continue
                dd = np.array([x[0] for x in b])
                mm = np.array([x[1] for x in b])
                idx = np.searchsorted(dd, grid, side="right") - 1
                M[i] = np.where(idx >= 0, mm[np.maximum(idx, 0)], np.nan)
            Mf = np.where(np.isnan(M), -1.0, M)
            med = np.median(Mf, axis=0)
            lo, hi = np.percentile(Mf, 25, axis=0), np.percentile(Mf, 75, axis=0)
            ax.plot(grid, med, color=col[a], lw=1.8, label=P.ARM_LABEL[a])
            ax.fill_between(grid, lo, hi, color=col[a], alpha=0.15, lw=0)
        ax.axhline(0, color="#37474f", lw=0.8, ls="--")
        ax.set_ylim(-0.6, 0.35)
        ax.set_title(pid, fontsize=11, fontweight="bold", loc="left")
        ax.grid(color="#eeeeee", lw=0.6)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    for ax in axs[-1]:
        ax.set_xlabel("days")
    for ax in axs[:, 0]:
        ax.set_ylabel("best measured coupon margin\n(G2 passes above 0)")
    axs[0, 0].legend(fontsize=8, frameon=False, loc="lower right")
    fig.suptitle("Best measured coupon margin so far (median seed, 25th-75th percentile band); simulated",
                 fontsize=12, fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(path, dpi=105)
    plt.close(fig)


def main(argv=None):
    argv = argv or []
    rows = load(argv[0] if argv else None)
    S = summarize(rows)
    (OUT / "fig").mkdir(parents=True, exist_ok=True)
    slim = json.loads(json.dumps(S))
    (OUT / "summary.json").write_text(json.dumps(slim, indent=1))
    (OUT / "tables.md").write_text("# Six parts on the twin: benchmark tables\n\n" + tables(S) + "\n")
    fig_gates(S, OUT / "fig" / "gates.png")
    fig_curves(rows, S, OUT / "fig" / "curves.png")
    print("wrote", OUT / "summary.json", OUT / "tables.md", OUT / "fig" / "gates.png", OUT / "fig" / "curves.png")


if __name__ == "__main__":
    main(sys.argv[1:])
