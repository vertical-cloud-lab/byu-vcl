"""Before and after thread 3's property checks: the benchmark as reported at 4cd5c94 against the rerun.

    python -m twin.parts6.compare [before.jsonl] [after.jsonl] [out.md]

Defaults: ``out/parts6/before-4cd5c94/runs.jsonl``, ``out/parts6/runs/runs.jsonl`` and ``out/parts6/compare.md``.
Both files are summarized the same way (``report.summarize``: median seed, 25th-75th percentile, seeds reaching the
gate), and every table is given twice, before and after, with the change in the median. Campaigns that appear in
both files with the same part, arm and seed are compared line by line, so a part whose inputs did not change (P2, P4)
shows whether the rerun reproduced it bit for bit. pKGFN is also set against BOFN and the standard GP seed by seed
(the arms share each seed's random numbers), with a bootstrap interval for the median difference. Every number is
simulated.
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


def paired(rb, ra, parts, g, n_boot=4000):
    """pKGFN against BOFN and the standard GP, seed by seed (the arms share each seed's random numbers)."""
    from twin.parts6 import policies as P
    ib = {(r["part"], r["arm"], r["seed"]): r for r in rb}
    ia = {(r["part"], r["arm"], r["seed"]): r for r in ra}

    def day(r):
        v = r["gates_d"].get(g)
        return float(r.get("days", 1826) if v is None else v)

    def cell(ix, pid, other):
        seeds = sorted(s for (p_, a_, s) in ix if p_ == pid and a_ == "pkgfn" and (pid, other, s) in ix)
        if not seeds:
            return "-"
        d = np.array([day(ix[(pid, "pkgfn", s)]) - day(ix[(pid, other, s)]) for s in seeds])
        boot = np.median(np.random.default_rng(0).choice(d, size=(n_boot, len(d))), axis=1)
        lo, hi = np.percentile(boot, [5, 95])
        sg = lambda x: f"{int(round(x)) + 0:+,d}"  # noqa: E731  (no "-0")
        return f"**{sg(np.median(d))}** ({sg(lo)} to {sg(hi)}; sooner in {int((d < 0).sum())}/{len(d)})"

    others = [a for a in ("bofn", "gp") if a in R.ARMS]
    L = ["| Part | " + " | ".join(f"pKGFN - {P.ARM_LABEL[o].split(' (')[0]}, {w}" for o in others
                                   for w in ("before", "after")) + " |",
         "|---|" + "---|" * (2 * len(others))]
    for pid in parts:
        L.append(f"| {pid} | " + " | ".join(cell(ix, pid, o) for o in others for ix in (ib, ia)) + " |")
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
    L.append("## pKGFN against the other optimizers, seed by seed\n")
    L.append("The arms share each seed's random numbers, so two arms are best compared seed by seed. A cell is the "
             "median over the seeds of pKGFN's days minus the other arm's (negative: pKGFN sooner) in bold, then a 90 % "
             "bootstrap interval for that median (4,000 resamples of the seeds) and the seeds in which pKGFN was "
             "sooner. A seed that misses the gate counts at the horizon (day 1,826), so a difference involving a miss "
             "is a bound.\n")
    for g in ("G4", "G5"):
        if g in keys:
            L.append(f"**{g} ({lab[g]})**\n")
            L += paired(rb, ra, parts, g)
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
