"""What thread 1's and thread 3's real files changed against the labeled placeholders (byu-vcl issue 588).

    python -m twin.parts6.compare_beyond          # out/parts6-beyond/compare_placeholder.md
    python -m twin.parts6.compare_beyond readme   # its tables and tables.md's, copied into the README

The same campaigns (part, arm, seed), on the same code, once on the placeholder test matrix
(``out/parts6-beyond/runs/placeholder.jsonl``, sources ``sources/placeholder/``) and once on thread 3's matrix (the grid,
``runs/runs.jsonl``), paired seed by seed. The values are read at report time, so they are compared for every part
without rerunning anything: the placeholder's month of sales (PR 630's volume and price, geometric means) against
thread 1's value of a month earlier.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "out" / "parts6-beyond"
ARMS = ("pkgfn", "bofn", "gp", "conventional")


def _load(p):
    return [json.loads(x) for x in Path(p).read_text().splitlines() if x.strip()]


def _crit(rows, gate):
    """The longest low and high path (days) through a gate's rows, from the matrix's own dependencies (the
    program's calendar inside that gate, ignoring rows of other gates)."""
    by = {r["id"]: r for r in rows if r["gate"] == gate}
    memo = {}

    def f(i, k):
        if (i, k) in memo:
            return memo[(i, k)]
        r = by[i]
        v = r[k] + max([f(d, k) for d in r["deps"] if d in by] or [0.0])
        memo[(i, k)] = v
        return v
    return (max([f(i, "dlo") for i in by] or [0.0]), max([f(i, "dhi") for i in by] or [0.0]))


def main(argv=None):
    from twin.parts6 import beyond as B
    from twin.parts6 import network as N
    from twin.parts6 import sources as SRC
    real = _load(OUT / "runs" / "runs.jsonl")
    ph_path = OUT / "runs" / "placeholder.jsonl"
    ph = _load(ph_path) if ph_path.exists() else []
    key = lambda r: (r["part"], r["arm"], r["seed"])  # noqa: E731
    R = {key(r): r for r in real}
    Pd = {key(r): r for r in ph}
    pairs = [(Pd[k], R[k]) for k in Pd if k in R]
    gk = real[0]["gate_keys"]
    L = ["# What the real files changed against the placeholders\n",
         "Every number here is simulated. Thread 1's and thread 3's cross-field files (DAL PRs 643 and 642) landed at "
         "minute 50 of this session, before the grid started, so the grid ran on them from the start. To say what "
         "they changed, the same campaigns were also run on the labeled placeholder matrix: same code, same seeds, "
         "same arms, paired campaign by campaign.\n"]
    # values
    L.append("## Values: the placeholder's month of sales against thread 1's value of a month earlier\n")
    L.append("| Part | placeholder: units a year x price (PR 630, geometric means) | its month of sales | thread 1: units a "
             "year x price | thread 1's value of a month earlier | ratio |")
    L.append("|---|---|---|---|---|---|")
    ph_vals = {}
    for pid in B.ORDER:
        p = B._parts()[pid]
        ph_vals[pid] = (p.volume_per_yr, p.price_usd, p.volume_per_yr * p.price_usd / 12.0)
    SRC.apply(None, "beyond")
    for pid in B.ORDER:
        v, pr, m = ph_vals[pid]
        p = N.PARTS[pid]
        vm = (p.extra or {}).get("value_month_usd")
        L.append(f"| {pid} | {v:,.0f} x ${pr:,.0f} | ${m / 1e3:,.0f}k | {p.volume_per_yr:,.0f} x ${p.price_usd:,.0f} | "
                 f"${vm / 1e3:,.0f}k | {vm / m:.2f} |")
    L.append("\nThe twin's value of a speed-up is months earlier times the value of a month, so every value figure in "
             "the tables scales by the ratio above; the campaigns don't read values. Most of the ratio is a change "
             "of definition: the placeholder valued a month at a month of sales (PR 580's fallback, volume x price / "
             "12), and thread 1 values it at its benefit a year over twelve. The volumes and prices themselves moved "
             "less, except E1's (thread 1 counts every premix burner assembly, not one turbine model's), E2's "
             "(first-stage vane segments, not engine sets) and N2's price.\n")
    # matrices
    L.append("## Gates: the placeholder matrix against thread 3's\n")
    L.append("Per gate, the longest path through its own rows at the low and the high case (days), the number of "
             "rows, and the inputs the twin reads from the matrix (powder lots at G1, design-value specimens at G3, the "
             "first article's rows).\n")
    L.append("| Part | matrix | rows | " + " | ".join(f"{g} days" for g in ("G1", "G2", "G3", "G4", "G5")) +
             " | G1 lots | G3 specimens | first article (days, $) |")
    L.append("|---|---|---|" + "---|" * 5 + "---|---|---|")
    from twin.parts6 import sources_map as M
    import csv
    for label, path in (("placeholder", OUT / "sources" / "placeholder" / "test_matrix.csv"),
                        ("thread 3", OUT / "sources" / "test_matrix.csv")):
        with open(path, newline="") as f:
            rows = list(csv.DictReader(f))
        parts = {pid: B._parts()[pid] for pid in B.ORDER}
        M.apply_gates(parts, rows)
        for pid, p in parts.items():
            q = p.extra["qual_rows"]
            cells = []
            for g in ("G1", "G2", "G3", "G4", "G5"):
                lo, hi = _crit(q, g)
                cells.append(f"{lo:,.0f}-{hi:,.0f}")
            L.append(f"| {pid} | {label} | {len(q)} | " + " | ".join(cells) +
                     f" | {p.extra['q_lots']} | {p.extra['dv_specimens']} | {p.accept_days:,.0f} d, "
                     f"${p.accept_usd:,.0f} |")
    L.append("")
    if not pairs:
        L.append("The placeholder campaigns have not run yet.\n")
        (OUT / "compare_placeholder.md").write_text("\n".join(L))
        return
    seeds = sorted({k[2] for k in Pd})
    L.append(f"## Campaigns: {len(pairs)} pairs (seeds {seeds[0]}-{seeds[-1]}, four arms, six parts)\n")
    L.append("A pair is the same part, arm and seed on both matrices. The discovery gates can differ only after the "
             "first first-article verdict: the matrix sets the first article's rows, the qualification lots share the "
             "atomizer with discovery, and every verdict draws from the measurement stream that later coupons use.\n")
    L.append("| Gate | pairs where it changed | median change where both reached (days; real - placeholder) | reached: "
             "placeholder / real |")
    L.append("|---|---|---|---|")
    for g in gk:
        ch, dd, a_, b_ = 0, [], 0, 0
        for p_, r_ in pairs:
            x, y = p_["gates_d"].get(g), r_["gates_d"].get(g)
            a_ += x is not None
            b_ += y is not None
            if x != y:
                ch += 1
            if x is not None and y is not None:
                dd.append(y - x)
        med = f"{np.median(dd):+,.0f}" if dd else "-"
        L.append(f"| {g} | {ch}/{len(pairs)} | {med} | {a_} / {b_} |")
    L.append("")
    L.append("### By part and arm: median seed over the paired seeds, placeholder → real\n")
    L.append("| Part | Arm | " + " | ".join(gk) + " |")
    L.append("|---|---|" + "---|" * len(gk))

    def med(vals):
        v = sorted(x if x is not None else math.inf for x in vals)
        m = v[(len(v) - 1) // 2] if len(v) % 2 else 0.5 * (v[len(v) // 2 - 1] + v[len(v) // 2])
        return "nr" if not np.isfinite(m) else f"{m:,.0f}"
    for pid in B.ORDER:
        for a in ARMS:
            pp = [(p_, r_) for p_, r_ in pairs if p_["part"] == pid and p_["arm"] == a]
            if not pp:
                continue
            cells = []
            for g in gk:
                x = med([p_["gates_d"].get(g) for p_, _ in pp])
                y = med([r_["gates_d"].get(g) for _, r_ in pp])
                cells.append(x if x == y else f"{x} → {y}")
            L.append(f"| {pid} | {a} | " + " | ".join(cells) + " |")
    L.append("\n\"nr\": the median seed is past the horizon. With "
             f"{len(seeds)} seeds a cell, these medians are rough; the grid's {len({k[2] for k in R})} seeds are in "
             "[`tables.md`](tables.md).\n")
    (OUT / "compare_placeholder.md").write_text("\n".join(L))
    print("wrote", OUT / "compare_placeholder.md")


def _sections(md, heads, level=3):
    """The sections of a markdown file under the given headings (each up to the next heading of the same or a
    higher level), in the order asked, their headings moved so that each section starts at ``level``."""
    lines = md.splitlines()
    lev_of = lambda x: len(x) - len(x.lstrip("#")) if x.startswith("#") else 0  # noqa: E731
    out = []
    for h in heads:
        i = lines.index(h)
        lev = lev_of(h)
        j = i + 1
        while j < len(lines) and not (0 < lev_of(lines[j]) <= lev):
            j += 1
        out.append("\n".join("#" * (lev_of(x) + level - lev) + x.lstrip("#") if lev_of(x) else x
                             for x in lines[i:j]).rstrip())
    return "\n\n".join(out)


def _put(s, tag, body):
    a, b = f"<!-- {tag}-START -->", f"<!-- {tag}-END -->"
    i, j = s.index(a) + len(a), s.index(b)
    return s[:i] + "\n" + body.strip() + "\n" + s[j:]


def readme(argv=None):
    """Copy the grid's tables (``tables.md``) and the placeholder comparison's campaign table
    (``compare_placeholder.md``) between the README's markers, so its numbers are the report's own."""
    t = (OUT / "tables.md").read_text()
    head = t.split("\n\n")[1]
    srcs = t.split("\n\n")[2].replace("\n", "  \n")         # values, gates and code, one line each
    res = ["## Results", "", head, "", srcs, "",
           "![Days to G4 and G5, twelve parts and every arm](fig/beside_aerospace.png)", "",
           "[`fig/gates.png`](fig/gates.png) has every gate for this wave's six, and "
           "[`fig/curves.png`](fig/curves.png) the best measured coupon margin over time. [`tables.md`](tables.md) "
           "holds a detail table per part (every gate, spend, failures, months sooner) and is the table view of both "
           "figures."]
    tab = [_sections(t, ["### Days to G4 (part qualified), twelve parts",
                         "### Days to G5 (approved for flight or service), twelve parts",
                         "### The median part at every gate, both waves",
                         "### Seeds reaching G4 and G5, and the value of reaching them sooner"]), ""]
    if "## Against random search, seed by seed" in t.splitlines():       # issue 592: every comparison has it
        tab += [_sections(t, ["## Against random search, seed by seed"]), ""]
    tab += [_sections(t, ["## The parts' own nodes: what the campaigns read"])]
    s = (OUT / "README.md").read_text()
    s = _put(s, "RESULTS", "\n".join(res))
    s = _put(s, "TABLES", "\n".join(tab))
    c = (OUT / "compare_placeholder.md").read_text()
    ch = [x for x in c.splitlines() if x.startswith("## Campaigns")]
    body = []
    if ch:
        body += [_sections(c, [ch[0]]), ""]
    body += ["The values and the gates' own calendars, placeholder against real, are in "
             "[`compare_placeholder.md`](compare_placeholder.md)."]
    s = _put(s, "CHANGED", "\n".join(body))
    (OUT / "README.md").write_text(s)
    print("README tables from", OUT / "tables.md", "and", OUT / "compare_placeholder.md")


if __name__ == "__main__":
    import sys
    if sys.argv[1:2] == ["readme"]:
        readme(sys.argv[2:])
    else:
        main(sys.argv[1:])
