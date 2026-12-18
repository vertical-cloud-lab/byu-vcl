"""Before and after thread 3's property checks: the benchmark as reported at 4cd5c94 against the rerun.

    python -m twin.parts6.compare [before.jsonl] [after.jsonl] [out.md]

Defaults: ``out/parts6/before-4cd5c94/runs.jsonl``, ``out/parts6/runs/runs.jsonl`` and ``out/parts6/compare.md``.
Both files are summarized the same way (``report.summarize``: median seed, 25th-75th percentile, seeds reaching the
gate), and every table is given twice, before and after, with the change in the median. Campaigns that appear in
both files with the same part, arm and seed are compared line by line, so a part whose inputs did not change (P2, P4)
shows whether the rerun reproduced it bit for bit. Every number is simulated.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np

from twin.parts6 import report as R

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "out" / "parts6"
CHANGED = {"P1-injector": "hot yield at 538 C (was 650 C)",
           "P2-tank": "unchanged",
           "P3-fuelnozzle": "hot yield at 650 and 870 C (was 760 C), fatigue at 650 C (was room temperature), "
                            "10 powder lots for G1 (was 5)",
           "P4-pylonbracket": "unchanged",
           "P5-kickbracket": "tensile and fatigue against a 7075-T6 aluminum bracket (stand-in) instead of "
                             "Ti-6Al-4V's F2924 minima",
           "P6-horn": "tensile only (ASTM F3318), density and defects; fatigue and conductivity dropped"}


def _same(a, b):
    return a["gates_d"] == b["gates_d"] and a["counts"] == b["counts"] and a.get("spend_total") == b.get("spend_total")


def _d(x):
    return "-" if x is None else f"{x:+,.0f}"


def delta(gb, ga):
    """Change in the median seed's days (after minus before), or how the gate moved across the horizon."""
    b, a = gb["median"], ga["median"]
    if b is None and a is None:
        return "both not reached"
    if b is None:
        return "now reached"
    if a is None:
        return "now not reached"
    return _d(a - b)


def gate_tables(Sb, Sa, g, lab, parts):
    from twin.parts6 import policies as P
    L = []
    for name, S in (("Before (4cd5c94)", Sb), ("After (this rerun)", Sa)):
        L.append(f"**{name}**\n")
        L.append("| Part | " + " | ".join(P.ARM_LABEL[a] for a in R.ARMS) + " |")
        L.append("|---|" + "---|" * len(R.ARMS))
        for pid in parts:
            d = S["parts"].get(pid, {})
            L.append(f"| {pid} | " + " | ".join(R.cell(d[a]["gates"][g]) if a in d else "not run" for a in R.ARMS)
                     + " |")
        L.append("")
    L.append("**Change in the median seed's days (after minus before; negative is sooner), and in seeds reaching "
             f"{g}**\n")
    L.append("| Part | What changed | " + " | ".join(P.ARM_LABEL[a] for a in R.ARMS) + " |")
    L.append("|---|---|" + "---|" * len(R.ARMS))
    for pid in parts:
        db, da = Sb["parts"].get(pid, {}), Sa["parts"].get(pid, {})
        row = []
        for a in R.ARMS:
            if a not in db or a not in da:
                row.append("not run")
                continue
            gb, ga = db[a]["gates"][g], da[a]["gates"][g]
            row.append(f"{delta(gb, ga)} ({gb['reached']}/{gb['n']} → {ga['reached']}/{ga['n']})")
        L.append(f"| {pid} | {CHANGED.get(pid, '')} | " + " | ".join(row) + " |")
    L.append("")
    return L


def section(S, title):
    """The across-arm table and the value of the speed-up from report.tables, under ``title``."""
    t = R.tables(S).split("\n")
    i0 = next(i for i, x in enumerate(t) if x.startswith("## Benchmark across arms"))
    i1 = next(i for i, x in enumerate(t) if i > i0 and x.startswith("## ") and "What the speed is worth" not in x)
    body = [("### " + x[3:] + f" ({title})") if x.startswith("## ") else x for x in t[i0:i1]]
    return body


def main(argv=None):
    argv = argv or []
    before = Path(argv[0]) if argv else OUT / "before-4cd5c94" / "runs.jsonl"
    after = Path(argv[1]) if len(argv) > 1 else OUT / "runs" / "runs.jsonl"
    out = Path(argv[2]) if len(argv) > 2 else OUT / "compare.md"
    rb, ra = R.load(before), R.load(after)
    Sb, Sa = R.summarize(rb), R.summarize(ra)
    keys, lab = Sa["gate_keys"], Sa["gate_labels"]
    parts = list(Sb["parts"])
    na = {(r["part"], r["arm"], r["seed"]): r for r in ra}
    L = ["# The six-part benchmark before and after thread 3's property checks\n",
         "**Every number here is simulated.** Before: byu-vcl `4cd5c94` (576 campaigns, "
         "[`before-4cd5c94/`](before-4cd5c94/)). After: this rerun "
         f"({len(ra)} campaigns, [`runs/runs.jsonl`](runs/runs.jsonl)), commit(s) "
         + ", ".join(f"`{c}`" for c in Sa["commit"]) + ". Both read thread 1 at DAL `8d87766` and thread 3 at "
         "`a92010e`, on the round 6 engine, over 1,826 days with no stopping rule, heteroscedastic noise and common "
         "random numbers across arms. What changed is in the property checks and lot counts, following DAL PR 629's "
         "`market/synthesis/CONSISTENCY.md` (C5, C6); see [README](README.md#the-rerun-with-thread-3s-property-checks)."
         " A cell is the median seed in bold, then the 25th-75th percentile across seeds and how many seeds reached "
         "the gate.\n"]
    # line-by-line identity
    L.append("## Which campaigns the rerun reproduced\n")
    L.append("A campaign counts as reproduced when its gate days, counts and spend are identical in both files.\n")
    L.append("| Part | What changed | Campaigns in both | Identical | Arms with any difference |")
    L.append("|---|---|---|---|---|")
    for pid in parts:
        both = [(r, na[(r["part"], r["arm"], r["seed"])]) for r in rb if r["part"] == pid and
                (r["part"], r["arm"], r["seed"]) in na]
        same = sum(_same(a, b) for a, b in both)
        arms = sorted({a["arm"] for a, b in both if not _same(a, b)})
        L.append(f"| {pid} | {CHANGED.get(pid, '')} | {len(both)} | {same} | {', '.join(arms) or '-'} |")
    L.append("")
    for g in ("G4", "G5"):
        if g not in keys:
            continue
        L.append(f"## Days to {g} ({lab[g]}) by part and arm\n")
        L += gate_tables(Sb, Sa, g, lab, parts)
    L.append("## Across arms\n")
    L += section(Sb, "before")
    L.append("")
    L += section(Sa, "after")
    L.append("")
    # every gate, per changed part, before and after
    L.append("## Every gate of the parts that changed, median seed before → after\n")
    L.append("| Part | Arm | " + " | ".join(f"{k} {lab[k]}" for k in keys) + " | design values failed (median) |")
    L.append("|---|---|" + "---|" * (len(keys) + 1))
    from twin.parts6 import policies as P
    for pid in parts:
        if CHANGED.get(pid) == "unchanged":
            continue
        for a in R.ARMS:
            db, da = Sb["parts"].get(pid, {}).get(a), Sa["parts"].get(pid, {}).get(a)
            if not db or not da:
                continue
            cells = []
            for k in keys:
                gb, ga = db["gates"][k], da["gates"][k]
                cells.append(f"{R.fmt_d(gb['median'])} → {R.fmt_d(ga['median'])} ({gb['reached']} → {ga['reached']})")
            L.append(f"| {pid} | {P.ARM_LABEL[a]} | " + " | ".join(cells) +
                     f" | {db['dv_fail_median']:.0f} → {da['dv_fail_median']:.0f} |")
    L.append("")
    out.write_text("\n".join(L) + "\n")
    print("wrote", out)


if __name__ == "__main__":
    main(sys.argv[1:])
