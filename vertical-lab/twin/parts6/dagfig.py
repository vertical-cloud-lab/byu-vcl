"""Each part's function network drawn in the style of FLAIME's figures (DAL ``benchmarks/figures/expanded_dag.png``):
a panel per stage, a rounded box per node with its inputs and outputs (``d=in->out``) and its cost on a tag above it,
curved arrows between nodes, the design inputs coming in from below, and the objective at the end. Gates G1-G4 are
marked on the node that decides them.

    python -m twin.parts6.dagfig            # out/parts6/fig/dag_<part>.png and dag_all.png
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

from twin.parts6 import network as N  # noqa: E402

OUT = Path(__file__).resolve().parents[2] / "out" / "parts6" / "fig"
OUT_X = Path(__file__).resolve().parents[2] / "out" / "parts6-beyond" / "fig"     # the next wave (issue 588)

# FLAIME's stage colors (green, blue, orange, pink), plus purple for heat treatment and teal for the part tests
COLOR = {"composition": "#43a047", "powder": "#1e88e5", "print": "#fb8c00", "heat": "#8e24aa",
         "properties": "#d81b60", "part": "#00897b"}
FILL = {"composition": "#d7ecd8", "powder": "#cfe5fa", "print": "#ffe7c6", "heat": "#eadcf0",
        "properties": "#f8d3e1", "part": "#cdeae6"}
PANEL = {"composition": "#f3f9f3", "powder": "#f2f8fe", "print": "#fff8ee", "heat": "#f8f3fa",
         "properties": "#fdf1f5", "part": "#eff8f7"}
INPUT_LABEL = {"composition": "Alloy composition\n({})", "powder": "Atomizer superheat\n({})",
               "print": "FT-1 laser\n({})", "heat": "Heat treatment\n({})"}
GATE_AT = {"print": "G1", "accept": "G3", "qual": "G4"}
GATE_AT_T3 = {"print": "D1", "accept": "D3", "qual": "G1-G5"}


def _t3(part):
    return (part.extra or {}).get("qual_rows")


def _in_out(n, nodes):
    by = {m.key: m for m in nodes}
    d_in = len(n.inputs) + sum(len(by[p].outputs) for p in n.parents)
    return d_in, len(n.outputs)


def layout(nodes):
    """Column per stage; nodes stacked in their column. Returns {key: (x, y)} in axes units."""
    cols = {s: [n for n in nodes if n.stage == s] for s in N.STAGES}
    xs = {"composition": 1.2, "powder": 3.6, "print": 6.0, "heat": 8.4, "properties": 10.8, "part": 13.4}
    pos = {}
    for s, ns in cols.items():
        if s == "powder" and len(ns) == 3:      # the next wave's I1: a powder-reuse node under the sieve
            for n, y in zip(ns, (5.6, 3.4, 1.2)):
                pos[n.key] = (xs[s], y)
            continue
        if s == "powder":                       # the two powder nodes side by side in a wider panel
            pos[ns[0].key] = (xs[s] - 0.0, 4.6)
            pos[ns[1].key] = (xs[s] - 0.0, 2.4)
            continue
        if s == "part":
            pos[ns[0].key] = (xs[s], 4.6)
            pos[ns[1].key] = (xs[s], 2.4)
            continue
        k = len(ns)
        top = 3.5 + 1.1 * (k - 1)
        for i, n in enumerate(ns):
            pos[n.key] = (xs[s], top - 2.2 * i if k > 1 else 3.5)
        if s == "properties" and k > 2:
            span = 5.6
            for i, n in enumerate(ns):
                pos[n.key] = (xs[s], 6.3 - i * span / (k - 1))
    return pos, xs


def draw(part: N.Part, ax=None, title=True):
    nodes = N.build(part)
    pos, xs = layout(nodes)
    own = ax is None
    if own:
        fig, ax = plt.subplots(figsize=(17.5, 10.4 if _t3(part) else 9.4))
    ax.set_xlim(0, 15.4)
    ax.set_ylim(-4.3 if (_t3(part) and own) else -3.1, 7.9)
    ax.axis("off")
    bw, bh = 1.75, 1.15
    # stage panels
    for s in N.STAGES:
        ks = [n for n in nodes if n.stage == s]
        if not ks:
            continue
        ys = [pos[n.key][1] for n in ks]
        x0 = xs[s] - 1.08
        ax.add_patch(FancyBboxPatch((x0, min(ys) - 1.0), 2.16, max(ys) - min(ys) + 2.25,
                                    boxstyle="round,pad=0.02,rounding_size=0.12", fc=PANEL[s], ec=COLOR[s],
                                    lw=0.8, ls=(0, (4, 3)), alpha=0.9, zorder=0))
        ax.text(xs[s], max(ys) + 1.08, N.STAGE_LABEL[s] + "\nstage", ha="center", va="bottom", fontsize=9,
                style="italic", color=COLOR[s])
    # edges
    order = {s: i for i, s in enumerate(N.STAGES)}
    by = {m.key: m for m in nodes}
    for n in nodes:
        for p in n.parents:
            (x0, y0), (x1, y1) = pos[p], pos[n.key]
            if abs(x1 - x0) < 0.05:                       # same column: bottom of the upper box to the top of the lower
                a0, a1 = (x0, y0 - bh / 2), (x1, y1 + bh / 2)
                rad = 0.0
            else:
                skip = order[n.stage] - order[by[p].stage] > 1
                a0, a1 = (x0 + bw / 2, y0), (x1 - bw / 2, y1)
                if skip:                                   # long edges arc around the boxes between
                    rad = -0.28 if y1 >= y0 else 0.28
                else:
                    rad = 0.0 if abs(y1 - y0) < 0.05 else (0.15 if y1 > y0 else -0.15)
            a = FancyArrowPatch(a0, a1, arrowstyle="-|>", mutation_scale=13, lw=1.3,
                                color="#4d4d4d" if not abs(x1 - x0) > 3 else "#7a7a7a",
                                connectionstyle=f"arc3,rad={rad}", zorder=1, shrinkA=2, shrinkB=2)
            ax.add_patch(a)
    # nodes
    for i, n in enumerate(nodes):
        x, y = pos[n.key]
        c = COLOR[n.stage]
        ax.add_patch(FancyBboxPatch((x - bw / 2, y - bh / 2), bw, bh, boxstyle="round,pad=0.02,rounding_size=0.1",
                                    fc=FILL[n.stage], ec=c, lw=1.6, zorder=2))
        ax.text(x, y + 0.16, f"Node {i}\n{n.title}", ha="center", va="center", fontsize=8.6, color=c,
                fontweight="bold", zorder=3, linespacing=1.15)
        d_in, d_out = _in_out(n, nodes)
        ax.text(x, y - 0.43, f"d={d_in}→{d_out}", ha="center", va="center", fontsize=7.5, color="#6b6b6b",
                zorder=3)
        usd = n.usd
        tag = f"${usd:,.0f}" if usd < 10_000 else f"${usd / 1000:,.0f}k"
        if n.key == "qual" and _t3(part):
            q = _t3(part)
            tag = f"${sum(r['clo'] for r in q) / 1e3:,.0f}k-{sum(r['chi'] for r in q) / 1e3:,.0f}k"
        ax.text(x, y + bh / 2 + 0.17, tag, ha="center", va="center", fontsize=8, color=c, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.18", fc="white", ec=c, lw=1.0), zorder=3)
        g = (GATE_AT_T3 if _t3(part) else GATE_AT).get(n.key)
        if g:
            ax.text(x + bw / 2 + 0.02, y + bh / 2 + 0.02, g, ha="center", va="center", fontsize=8, color="white",
                    fontweight="bold", bbox=dict(boxstyle="round,pad=0.2", fc="#37474f", ec="none"), zorder=4)
    # G2 sits on the properties stage as a whole
    props = [pos[n.key] for n in nodes if n.stage == "properties"]
    if props:
        ax.text(xs["properties"] + 1.08, max(p[1] for p in props) + 1.25, "D2" if _t3(part) else "G2",
                ha="center", va="center",
                fontsize=8, color="white", fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.2", fc="#37474f", ec="none"), zorder=4)
    # design inputs from below
    names = part.x_names
    groups = {"composition": ", ".join(names[:3]), "powder": names[3], "print": ", ".join(names[4:7]),
              "heat": names[7]}
    for s, lab in groups.items():
        target = [n for n in nodes if n.stage == s][-1 if s == "powder" else 0]
        x, y = pos[target.key] if s != "powder" else pos["atomize"]
        ys = min(pos[n.key][1] for n in nodes if n.stage == s) - bh / 2 - 0.05
        ax.annotate("", xy=(x, ys), xytext=(x, -0.85),
                    arrowprops=dict(arrowstyle="-|>", ls=(0, (4, 3)), color="#9e9e9e", lw=1.2))
        txt = INPUT_LABEL[s].format(lab)
        if s == "print" and len(names) > 8:     # the next wave's ninth input: the CAD geometry
            txt = f"FT-1 laser ({lab})\nand CAD ({names[8]}, {part.x_units[8]})"
        ax.text(x, -1.2, txt, ha="center", va="center", fontsize=8.2, color="#616161")
    # objective
    xq, yq = pos["qual"]
    ax.annotate("", xy=(xq + 0.0, yq - bh / 2 - 0.62), xytext=(xq, yq - bh / 2 - 0.05),
                arrowprops=dict(arrowstyle="-|>", color=COLOR["properties"], lw=1.6))
    vm = (part.extra or {}).get("value_month_usd")
    if vm:
        vtxt = (f"Objective: qualified sooner\nworth ${vm / 1e3:,.0f}k a month\n[thread 1, "
                f"{part.volume_per_yr:,.0f}/yr at ${part.price_usd:,.0f}]")
    else:
        vtxt = (f"Part value (objective)\n{part.volume_per_yr:,.0f}/yr x ${part.price_usd:,.0f}\n"
                f"x P(qualified)  [thread 1]")
    ax.text(xq, yq - bh / 2 - 1.15, vtxt, ha="center", va="center", fontsize=8.2, color=COLOR["properties"],
            fontweight="bold", bbox=dict(boxstyle="round,pad=0.3", fc="#fde4ee", ec=COLOR["properties"], lw=1.2))
    if title:
        ax.set_title(f"{part.id}: {part.name} ({part.material})\nfunction network, composition to qualification; "
                     f"print piece: {part.ft1_piece}", fontsize=12, fontweight="bold", loc="center")
    if own:
        return fig
    return ax


def gate_legend(ax, part):
    q = _t3(part)
    if q:
        e = part.extra
        days = lambda g: (min(r["dlo"] for r in q if r["gate"] == g), max(r["dhi"] for r in q if r["gate"] == g))
        part_tests = e.get("qual_tests_t3", "")
        rows = [("D1", "Print window", "FT-1 coupons at density >= %.1f %%, no cracks" % part.density_min),
                ("D2", "Coupon screen", N.SCREEN_TEXT.get(part.id, ", ".join(part.needs)) + ", density and "
                 "defects: mean - 1 sd of three bars >= minimum"),
                ("D3", "First article (FT-1)", part.accept_tests),
                ("G1", "Feedstock accepted", f"{e.get('q_lots')} powder lot(s) made on the atomizer, then lot "
                                             "acceptance (chemistry, O/N/H, PSD, flow)"),
                ("G2", "Process locked", "machine qualification, parameter lock or QMP builds, heat treatment"),
                ("G3", "Design values", f"{e.get('dv_specimens')} specimens a property: mean - 1 sd >= minimum"),
                ("G4", "Part qualified", (part_tests[:150] + "...") if len(part_tests) > 150 else part_tests),
                ("G5", "Approved", "data package and sign-off for flight or service")]
        if part.wave != "aerospace":
            rows[-1] = ("G5", "Approved", "release for service (thread 3's G5 rows: " + "; ".join(
                re.split(r" \(|:|,", r["test"])[0].strip()[:44] for r in q if r["gate"] == "G5")[:170] + ")")
        txt = "\n".join(f"{g}  {t}: {r}" for g, t, r in rows)
        src = (f"Qualification: thread 3's test matrix ({len(q)} rows; DAL qualification/test_matrix.csv); value: "
               "thread 1 (DAL market/part_volumes.csv). Commits in out/parts6/sources/sources.json.")
        if part.wave != "aerospace":
            src = (f"Qualification: thread 3's cross-field test matrix ({len(q)} rows; DAL qualification/cross-field/"
                   "test_matrix.csv); value: thread 1 (DAL market/cross-field/part_volumes.csv). Commits in "
                   "out/parts6-beyond/sources/sources.json.")
        ax.text(0.2, -1.75, txt + "\n" + src, fontsize=7.3, color="#37474f", va="top", ha="left")
        return
    rows = [("G1", "Print window", "FT-1 coupons at density >= %.1f %%, no cracks" % part.density_min),
            ("G2", "Coupon allowables", ", ".join(part.needs) + ": mean - 1 sd >= minimum"),
            ("G3", "First article", part.accept_tests),
            ("G4", "Qualified", part.qual_tests)]
    txt = "\n".join(f"{g}  {t}: {r}" for g, t, r in rows)
    ax.text(0.2, -1.75, txt + "\nValues and gates are labeled placeholders until threads 1 and 3 land (README).",
            fontsize=7.6, color="#37474f", va="top", ha="left")


def main(argv=None):
    from twin.parts6 import sources as SRC
    argv = list(argv or [])
    wave = "beyond" if "--wave=beyond" in argv or "beyond" in argv else "aerospace"
    used = SRC.apply(None, wave)
    print("sources:", {k: v.get("source") for k, v in used.items()})
    out = OUT if wave == "aerospace" else OUT_X
    parts = N.wave_parts(wave)
    out.mkdir(parents=True, exist_ok=True)
    for pid, part in parts.items():
        fig = draw(part)
        gate_legend(fig.axes[0], part)
        fig.tight_layout()
        fig.savefig(out / f"dag_{pid}.png", dpi=110)
        plt.close(fig)
        print("wrote", out / f"dag_{pid}.png")
    fig, axs = plt.subplots(3, 2, figsize=(26, 19))
    for ax, (pid, part) in zip(axs.ravel(), parts.items()):
        draw(part, ax=ax, title=False)
        ax.set_title(f"{pid}: {part.name.split(' (')[0]} ({part.material.split(' (')[0]})", fontsize=13,
                     fontweight="bold")
    fig.suptitle(("Six anchor parts outside aerospace" if wave != "aerospace" else "Six anchor parts") +
                 ", one function network each: composition to qualification "
                 + ("(D1-D3 discovery, G1-G5 thread 3's qualification gates)" if _t3(part) else "(gates G1-G4)"),
                 fontsize=16, fontweight="bold")
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    fig.savefig(out / "dag_all.png", dpi=80)
    plt.close(fig)
    print("wrote", out / "dag_all.png")


if __name__ == "__main__":
    main(sys.argv[1:])
