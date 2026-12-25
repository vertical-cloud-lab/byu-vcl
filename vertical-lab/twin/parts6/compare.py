"""Before and after, for the two reruns of the six-part benchmark. Every number is simulated.

    python -m twin.parts6.compare           # compare.md: P3 without the engine tests (394e5fa against runs/runs.jsonl)
    python -m twin.parts6.compare checks    # before-394e5fa/compare.md: thread 3's property checks (4cd5c94 against
                                            # 394e5fa), as reported at 394e5fa

``p3`` (the default) sets the benchmark reported at 394e5fa (``before-394e5fa/``) against the current one, in which
P3-fuelnozzle's 96 campaigns were rerun with thread 3 at DAL 0270678: P3-T09, the engine tests, is gone, and P3-T10
depends on the component and material rows (DAL PR 629, ``market/synthesis/CONSISTENCY.md``, C10). The parts are
valued with thread 1 at DAL 1fa0c42, which changes P2's value of a month (C11); the before keeps thread 1 at 8d87766.

The rerun ran on an AMD EPYC 7763, which has no AVX-512, and 394e5fa on a Xeon 6975P-C, which does, so P3 was also
run on the old matrix (DAL a92010e) on the same kind of runner: the control, ``runs/p3_control_a92010e.jsonl``. The
control against the after is the engine row alone; the control against the before is the machine.

The engine row sits between a program's design values (G3) and its qualification (G4), so on one machine nothing
before a campaign's first G3 can change; each P3 campaign is checked against the control up to there. After that, two
things change. Every program's G4 and G5 come the row's own duration sooner, at the seed's pace. And the G4 verdict is drawn
again: the twin draws the qualification unit's scatter from the measurement stream that discovery's coupons and bars
also use (``truth.qualification``), so a G4 that comes sooner takes another draw, as a different unit would. Each
program's G4 event is a fixed number of days after its G3 at the seed's pace, so its verdict (pass, fail, or past the
horizon) can be read from the record.

``checks`` remakes the comparison for thread 3's property checks and lot counts (DAL PR 629, C5 and C6): the benchmark
at 4cd5c94 against the one at 394e5fa, both valued with thread 1 at 8d87766.

Both profiles summarize each file the same way (``report.summarize``: median seed, 25th-75th percentile, seeds
reaching the gate). pKGFN is set against BOFN and the standard GP seed by seed (the arms share each seed's random
numbers), with a bootstrap interval for the median difference.
"""
from __future__ import annotations

import collections
import csv
import math
import sys
from pathlib import Path

import numpy as np

from twin.parts6 import report as R

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "out" / "parts6"
B394 = OUT / "before-394e5fa"
CHANGED_CHECKS = {"P1-injector": "hot yield at 538 C (was 650 C)",
                  "P2-tank": "unchanged",
                  "P3-fuelnozzle": "hot yield at 650 and 870 C (was 760 C), fatigue at 650 C (was room temperature), "
                                   "10 powder lots for G1 (was 5)",
                  "P4-pylonbracket": "unchanged",
                  "P5-kickbracket": "tensile and fatigue against a 7075-T6 aluminum bracket (stand-in) instead of "
                                    "Ti-6Al-4V's F2924 minima",
                  "P6-horn": "tensile only (ASTM F3318), density and defects; fatigue and conductivity dropped"}
CHANGED_P3 = {"P3-fuelnozzle": "P3-T09 (the engine tests) gone; P3-T10 after the component and material rows"}
ENGINE_ROW = "P3-T09"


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


def gate_tables(Sb, Sa, g, parts, names, changed):
    from twin.parts6 import policies as P
    L = []
    for name, S in zip(names, (Sb, Sa)):
        L.append(f"**{name}**\n")
        L.append("| Part | " + " | ".join(P.ARM_LABEL[a] for a in R.PLANNER_ARMS) + " |")
        L.append("|---|" + "---|" * len(R.PLANNER_ARMS))
        for pid in parts:
            d = S["parts"].get(pid, {})
            L.append(f"| {pid} | " + " | ".join(R.cell(d[a]["gates"][g]) if a in d else "not run" for a in R.PLANNER_ARMS)
                     + " |")
        L.append("")
    L.append("**Change in the median seed's days (after minus before; negative is sooner), and in seeds reaching "
             f"{g}**\n")
    L.append("| Part | What changed | " + " | ".join(P.ARM_LABEL[a] for a in R.PLANNER_ARMS) + " |")
    L.append("|---|---|" + "---|" * len(R.PLANNER_ARMS))
    for pid in parts:
        db, da = Sb["parts"].get(pid, {}), Sa["parts"].get(pid, {})
        row = []
        for a in R.PLANNER_ARMS:
            if a not in db or a not in da:
                row.append("not run")
                continue
            gb, ga = db[a]["gates"][g], da[a]["gates"][g]
            row.append(f"{delta(gb, ga)} ({gb['reached']}/{gb['n']} → {ga['reached']}/{ga['n']})")
        L.append(f"| {pid} | {changed.get(pid, '')} | " + " | ".join(row) + " |")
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

    others = [a for a in ("bofn", "gp") if a in R.PLANNER_ARMS]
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


def every_gate(Sb, Sa, parts, keys, lab, skip=()):
    from twin.parts6 import policies as P
    L = ["| Part | Arm | " + " | ".join(f"{k} {lab[k]}" for k in keys) + " | design values failed (median) |",
         "|---|---|" + "---|" * (len(keys) + 1)]
    for pid in parts:
        if pid in skip:
            continue
        for a in R.PLANNER_ARMS:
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
    return L


def reproduced(rb, ra, parts, changed, carried=()):
    na = {(r["part"], r["arm"], r["seed"]): r for r in ra}
    L = ["A campaign counts as reproduced when its gate days, counts and spend are identical in both files.\n",
         "| Part | What changed | Campaigns in both | Identical | Arms with any difference |", "|---|---|---|---|---|"]
    for pid in parts:
        if pid in carried:
            continue
        both = [(r, na[(r["part"], r["arm"], r["seed"])]) for r in rb if r["part"] == pid and
                (r["part"], r["arm"], r["seed"]) in na]
        same = sum(_same(a, b) for a, b in both)
        arms = sorted({a["arm"] for a, b in both if not _same(a, b)})
        L.append(f"| {pid} | {changed.get(pid, '')} | {len(both)} | {same} | {', '.join(arms) or '-'} |")
    L.append("")
    return L


# ---------------------------------------------------------------------------------------------- the P3 rerun
def matrix_rows(path, pid):
    """A part's rows of a copy of thread 3's matrix, as ``sources_map.apply_gates`` reads them."""
    from twin.parts6 import network as N
    from twin.parts6 import sources_map as M
    import copy
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    parts = {pid: copy.deepcopy(N.PARTS[pid])}
    M.apply_gates(parts, rows)
    return parts[pid].extra["qual_rows"]


def gate_ends(rows, th):
    """Each gate's end in days from a program's start, by ``engine._qual_program``'s forward pass (lots made at 0)."""
    from twin.parts6 import engine as E
    end, out = {}, {}
    for r in E._topo(rows):
        s = 0.0
        for dep in r["deps"]:
            if dep in end:
                s = max(s, end[dep])
        end[r["id"]] = s + E._interp(r["dlo"], r["dhi"], th)
    for g in ("G1", "G2", "G3", "G4", "G5"):
        ends = [end[r["id"]] for r in rows if r["gate"] == g]
        if ends:
            out[g] = max(ends)
    return out, end


def pace(r):
    """The seed's qualification pace as the engine draws it (``Run.q_theta``); the record keeps four decimals."""
    th = float(np.random.default_rng(579_700 + int(r["seed"])).uniform())
    assert abs(th - r["q_theta"]) <= 5.1e-5, (th, r["q_theta"])
    return th


def verdicts(r, rows, horizon):
    """[(G3 day, G4 event day, 'pass' | 'fail' | 'past the horizon')] for each program that reached G3."""
    e, _ = gate_ends(rows, pace(r))
    off = e["G4"] - e["G3"]
    out = []
    for p in r.get("processes") or []:
        if p.get("G3") is None:
            continue
        t4 = p["G3"] + off
        v = "pass" if p.get("G4") is not None else ("fail" if t4 <= horizon + 1e-6 else "past the horizon")
        out.append((p["G3"], round(t4, 2), v))
    return out


def first_g3(r):
    ds = [p["G3"] for p in r.get("processes") or [] if p.get("G3") is not None]
    return min(ds) if ds else None


def failed_g3(r):
    """Programs that stopped after G2 before the campaign's first passed G3: design values failed (or, for the last
    program, G3 fell past the horizon). The record keeps no day for a failed G3, so its G2 stands in, a lower bound."""
    t3 = first_g3(r)
    return [p for p in r.get("processes") or [] if p.get("G3") is None and p.get("G2") is not None
            and (t3 is None or p["D3"] < t3)]


def first_verdict(r):
    """The day up to which the engine row cannot touch a campaign: its first G3 verdict, pass or fail. Every gate
    event of a program is booked when the program starts, and G4's and G5's come after G3's, so nothing differs
    before it; a failed G3 counts at its program's G2 (see ``failed_g3``)."""
    ds = [p["G2"] for p in failed_g3(r)] + ([first_g3(r)] if first_g3(r) is not None else [])
    return min(ds) if ds else None


def prefix(r, t):
    """What a campaign did up to day t: D1 and D2, each program's gates and spend up to t, and its best coupon
    margin so far."""
    procs = []
    for p in r.get("processes") or []:
        if p.get("D3") is None or p["D3"] > t:
            continue
        procs.append({k: v for k, v in p.items() if not k.endswith("_usd") and isinstance(v, (int, float)) and v <= t} |
                     {k: v for k, v in p.items() if k.endswith("_usd") and p.get(k[:-4]) is not None
                      and p[k[:-4]] <= t})
    g = r["gates_d"]
    return ([g.get(k) if g.get(k) is not None and g[k] <= t else None for k in ("D1", "D2")], procs,
            [b for b in r.get("best") or [] if b[0] <= t])


def classify(o, n, rows_b, rows_a, horizon):
    """One P3 campaign, before (o) and after (n)."""
    from twin.parts6 import engine as E
    row = next(x for x in rows_b if x["id"] == ENGINE_ROW)
    dur = E._interp(row["dlo"], row["dhi"], pace(o))
    vb, va = verdicts(o, rows_b, horizon), verdicts(n, rows_a, horizon)
    t = first_verdict(o)
    out = dict(arm=o["arm"], seed=o["seed"], th=o["q_theta"], dur=dur, vb=vb, va=va,
               g4b=o["gates_d"].get("G4"), g4a=n["gates_d"].get("G4"),
               g5b=o["gates_d"].get("G5"), g5a=n["gates_d"].get("G5"))
    t3 = first_g3(o)
    if _same(o, n):
        out["cls"] = "identical"
    elif t is None or first_verdict(n) != t or prefix(o, t) != prefix(n, t):
        out["cls"] = "differs before its first G3"
    elif t3 is None or first_g3(n) != t3 or prefix(o, t3) != prefix(n, t3):     # only after a program failed G3
        out["cls"] = "parted after a failed G3"
    else:
        f_b, f_a = vb[0][2], va[0][2]
        if f_b == f_a == "pass":
            out["cls"] = "first G4 passed in both"
        elif f_b == f_a == "fail":
            out["cls"] = "first G4 failed in both"
        elif f_b == f_a:
            out["cls"] = f"first G4 {f_b} in both"
        elif f_b == "past the horizon":
            out["cls"] = f"first G4 now inside the horizon ({f_a})"
        else:
            out["cls"] = f"first G4 verdict redrawn: {f_b} → {f_a}"
    return out


def first_split(o, n):
    """The first day two campaigns' best-margin curves part (where their searches first differ), or None."""
    bo, bn = o.get("best") or [], n.get("best") or []
    for x, y in zip(bo, bn):
        if x != y:
            return min(x[0], y[0])
    if len(bo) != len(bn):
        k = min(len(bo), len(bn))
        return (bo[k] if len(bo) > k else bn[k])[0]
    return None


CLS_ORDER = ["identical", "first G4 passed in both", "first G4 failed in both",
             "first G4 verdict redrawn: pass → fail", "first G4 verdict redrawn: fail → pass",
             "first G4 now inside the horizon (pass)", "first G4 now inside the horizon (fail)",
             "parted after a failed G3", "differs before its first G3"]


def class_table(C):
    from twin.parts6 import policies as P
    used = [k for k in CLS_ORDER + sorted({c["cls"] for c in C} - set(CLS_ORDER)) if any(c["cls"] == k for c in C)]
    L = ["| Campaign | " + " | ".join(P.ARM_LABEL[a] for a in R.PLANNER_ARMS) + " | all |", "|---|" + "---|" * (len(R.PLANNER_ARMS) + 1)]
    for k in used:
        L.append(f"| {k} | " + " | ".join(str(sum(c['cls'] == k and c['arm'] == a for c in C)) for a in R.PLANNER_ARMS) +
                 f" | {sum(c['cls'] == k for c in C)} |")
    L.append("| total | " + " | ".join(str(sum(c['arm'] == a for c in C)) for a in R.PLANNER_ARMS) + f" | {len(C)} |")
    L.append("")
    return L


def three_way(Sb, Sc, Sa, g, pid="P3-fuelnozzle"):
    """One gate of one part: before, control and after, and the change split into the machine's and the row's."""
    from twin.parts6 import policies as P
    db, dc, da = (S["parts"][pid] for S in (Sb, Sc, Sa))
    L = [f"| {pid}, {g} | " + " | ".join(P.ARM_LABEL[a] for a in R.PLANNER_ARMS) + " |", "|---|" + "---|" * len(R.PLANNER_ARMS)]
    for name, d in (("before: `394e5fa` (Xeon 6975P-C), thread 3 at `a92010e`", db),
                    ("control: this runner (EPYC 7763), thread 3 at `a92010e`", dc),
                    ("after: this runner, thread 3 at `0270678`", da)):
        L.append(f"| {name} | " + " | ".join(R.cell(d[a]["gates"][g]) for a in R.PLANNER_ARMS) + " |")
    for name, x, y in (("change, after minus before", db, da), ("the engine row: after minus control", dc, da),
                       ("the machine: control minus before", db, dc)):
        L.append(f"| {name} | " + " | ".join(
            f"{delta(x[a]['gates'][g], y[a]['gates'][g])} ({x[a]['gates'][g]['reached']}/{x[a]['gates'][g]['n']} → "
            f"{y[a]['gates'][g]['reached']}/{y[a]['gates'][g]['n']})" for a in R.PLANNER_ARMS) + " |")
    L.append("")
    return L


def p3_section(rb, rc, ra, horizon):
    """Where the change acts, P3 only: before (394e5fa), the control (the old matrix on this runner) and after."""
    from twin.parts6 import engine as E
    from twin.parts6 import policies as P
    pid = "P3-fuelnozzle"
    rows_b = matrix_rows(B394 / "sources" / "test_matrix.csv", pid)
    rows_a = matrix_rows(OUT / "sources" / "test_matrix.csv", pid)
    ob = {(r["arm"], r["seed"]): r for r in rb if r["part"] == pid}
    oc = {(r["arm"], r["seed"]): r for r in rc if r["part"] == pid}
    oa = {(r["arm"], r["seed"]): r for r in ra if r["part"] == pid}
    row = next(x for x in rows_b if x["id"] == ENGINE_ROW)
    L = []
    # the machine: the same matrix, before and on this runner
    M = [classify(ob[k], oc[k], rows_b, rows_b, horizon) for k in sorted(ob) if k in oc]
    L.append("### The machine: the old matrix on this runner against `394e5fa`\n")
    L.append("Both read thread 3 at `a92010e`; only the CPU differs. The twin's pin asks for AVX-512 kernels (`twin/repro.py`); "
             "this runner has none, so numpy, OpenBLAS and torch choose their own, and a sum can differ in its last bit. "
             "A near-tie in an optimizer's ranking can then go the other way, and the search takes another path from "
             "that day on. The conventional lab's rules and the truth use Python's `math`, so they cannot move.\n")
    L.append("| Arm | campaigns | identical to `394e5fa` | the same up to the first G3 verdict, parted after it | "
             "parted before the first G3 verdict | day the search first parts, median (range) |")
    L.append("|---|---|---|---|---|---|")
    for a in R.PLANNER_ARMS:
        cc = [c for c in M if c["arm"] == a]
        sp = [first_split(ob[(a, c["seed"])], oc[(a, c["seed"])]) for c in cc if c["cls"] != "identical"]
        sp = [x for x in sp if x is not None]
        L.append(f"| {P.ARM_LABEL[a]} | {len(cc)} | {sum(c['cls'] == 'identical' for c in cc)} | "
                 f"{sum(c['cls'] not in ('identical', 'differs before its first G3') for c in cc)} | "
                 f"{sum(c['cls'] == 'differs before its first G3' for c in cc)} | "
                 + (f"{np.median(sp):,.0f} ({min(sp):,.0f}-{max(sp):,.0f})" if sp else "-") + " |")
    L.append("")
    # the engine row: the same runner, the old matrix against the new
    C = [classify(oc[k], oa[k], rows_b, rows_a, horizon) for k in sorted(oc) if k in oa]
    durs = [c["dur"] for c in C]
    L.append("### The engine row: the new matrix against the old, both on this runner\n")
    L.append(f"{ENGINE_ROW} took {row['dlo']:.0f}-{row['dhi']:.0f} days and ${row['clo'] / 1e6:,.0f}M-"
             f"${row['chi'] / 1e6:,.0f}M at thread 3's low and high; at the seeds' paces, {min(durs):.0f}-"
             f"{max(durs):.0f} days (median {np.median(durs):.0f}). It sat between a program's design values (G3) and "
             "its qualification (G4). A program's gate events are all booked when it starts, and G4's and G5's come "
             "after G3's, so on one machine every P3 campaign should repeat the control up to its first G3 verdict, "
             "pass or fail. A program whose G4 verdict is the same should then reach G4 and G5 exactly that many days "
             "sooner. The verdict need not be the same: the twin draws the qualification unit's scatter from the "
             "measurement stream that discovery's coupons and bars also use (`truth.qualification`), so a G4 that "
             "comes sooner takes another draw, as a different unit would. And a program whose design values fail at "
             "G3 stops there, but the G4 and G5 events booked for it still fire, now on other days, and in the "
             "vertical lab every event wakes the policy; so a campaign can also part from the control after a failed "
             "G3 (the record keeps no day for a failed G3, so its program's G2 stands in). Each campaign, by what "
             "happened at its first G3 verdict and its first G4:\n")
    L += class_table(C)
    ex = [c for c in C if c["cls"] == "first G4 passed in both"]
    ok4 = [c for c in ex if None not in (c["g4b"], c["g4a"]) and abs((c["g4b"] - c["g4a"]) - c["dur"]) < 0.02]
    ex5 = [c for c in ex if None not in (c["g5b"], c["g5a"])]
    ok5 = [c for c in ex5 if abs((c["g5b"] - c["g5a"]) - c["dur"]) < 0.02]
    late5 = [c for c in ex if c["g5b"] is None and c["g5a"] is not None]
    L.append(f"**Timing.** {sum(c['cls'] == 'differs before its first G3' for c in C)} of {len(C)} campaigns differ "
             f"from the control before their first G3 verdict. In the {len(ex)} whose first program passed G4 in both, G4 came "
             f"exactly the row's duration sooner in {len(ok4)}, and G5 in {len(ok5)} of the {len(ex5)} that reached G5 "
             "in both (to 0.02 day; the records keep two decimals)" +
             (f". In {len(late5)} more, G5 had fallen past the horizon with the row and now comes inside it" if late5
              else "") + ":\n")
    L.append("| Arm | campaigns | days sooner at G4, median (range) | at G5 |")
    L.append("|---|---|---|---|")
    for a in R.PLANNER_ARMS:
        cc = [c for c in ex if c["arm"] == a]
        d4 = [c["g4b"] - c["g4a"] for c in cc if None not in (c["g4b"], c["g4a"])]
        d5 = [c["g5b"] - c["g5a"] for c in cc if None not in (c["g5b"], c["g5a"])]
        f = lambda d: f"{np.median(d):,.0f} ({min(d):,.0f}-{max(d):,.0f})" if d else "-"  # noqa: E731
        L.append(f"| {P.ARM_LABEL[a]} | {len(cc)} | {f(d4)} | {f(d5)} |")
    L.append("")
    L.append("**Verdicts.** Every G4 verdict reached within the five years, all programs counted (a program whose "
             "G3 fails gets none):\n")
    L.append("| Arm | before: pass / fail | control: pass / fail | after: pass / fail | programs whose G4 fell past "
             "the horizon: before, control, after |")
    L.append("|---|---|---|---|---|")
    vs = {"b": {k: verdicts(r, rows_b, horizon) for k, r in ob.items()},
          "c": {k: verdicts(r, rows_b, horizon) for k, r in oc.items()},
          "a": {k: verdicts(r, rows_a, horizon) for k, r in oa.items()}}
    for a in R.PLANNER_ARMS:
        cnt = {w: collections.Counter(v[2] for k, vv in vs[w].items() if k[0] == a for v in vv) for w in vs}
        L.append(f"| {P.ARM_LABEL[a]} | " + " | ".join(f"{cnt[w]['pass']} / {cnt[w]['fail']}" for w in "bca") +
                 " | " + ", ".join(str(cnt[w]["past the horizon"]) for w in "bca") + " |")
    L.append("")
    L.append("**Against DAL PR 629's estimate (C10).** C10 kept `394e5fa`'s verdicts and took the row's duration off "
             "each campaign that reached G4, which is exact where a campaign's first program qualified and otherwise an "
             "upper bound on its days, since a campaign whose earlier program failed would also start its next "
             "candidate sooner. The same estimate from the control, and the rerun, which draws the verdicts again:\n")
    for g in ("G4", "G5"):
        L.append(f"| {g}, median seed (seeds reaching it) | " + " | ".join(P.ARM_LABEL[a] for a in R.PLANNER_ARMS) + " |")
        L.append("|---|" + "---|" * len(R.PLANNER_ARMS))
        for name, src, est in (("before (`394e5fa`)", ob, False), ("C10's estimate: before less the row", ob, True),
                               ("control (this runner, `a92010e`)", oc, False),
                               ("control less the row, verdicts kept", oc, True), ("after (this runner, `0270678`)", oa, False)):
            cells = []
            for a in R.PLANNER_ARMS:
                rr = [src[k] for k in sorted(src) if k[0] == a]
                v = [r["gates_d"].get(g) for r in rr]
                if est:                         # the row's duration at the seed's pace
                    v = [None if x is None else x - E._interp(row["dlo"], row["dhi"], r["q_theta"])
                         for x, r in zip(v, rr)]
                cells.append(f"{R.fmt_d(R.q(v, 50))} ({sum(x is not None for x in v)}/{len(v)})")
            L.append(f"| {name} | " + " | ".join(cells) + " |")
        L.append("")
    L.append("<details><summary>Campaign by campaign</summary>\n")
    L.append("Days to G4 and G5 in the control → after, the engine row's duration at the seed's pace, each program's G4 "
             "verdict in order (p pass, f fail, h past the horizon), and the class above. The last column compares "
             "the control with `394e5fa`.\n")
    L.append("| Arm | Seed | pace | row's days | G4 | G5 | verdicts, control → after | the engine row | the machine |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    code = {"pass": "p", "fail": "f", "past the horizon": "h"}
    mm = {(c["arm"], c["seed"]): c["cls"] for c in M}
    for c in sorted(C, key=lambda c: (R.PLANNER_ARMS.index(c["arm"]), c["seed"])):
        L.append(f"| {P.ARM_LABEL[c['arm']].split(' (')[0]} | {c['seed']} | {c['th']:.3f} | {c['dur']:.0f} | "
                 f"{R.fmt_d(c['g4b'])} → {R.fmt_d(c['g4a'])} | {R.fmt_d(c['g5b'])} → {R.fmt_d(c['g5a'])} | "
                 f"{''.join(code[v[2]] for v in c['vb']) or '-'} → {''.join(code[v[2]] for v in c['va']) or '-'} | "
                 f"{c['cls']} | {mm.get((c['arm'], c['seed']), '-')} |")
    L.append("\n</details>\n")
    return L, C, M


def value_moves(Sb, Sc, Sa, gs=("G4", "G5")):
    """What moved the value of reaching a gate sooner, arm by arm: P2's value of a month, and P3's days split into the
    machine's share (control minus before) and the engine row's (after minus control)."""
    from twin.parts6 import policies as P
    parts = list(Sa["parts"])
    L = ["| Arm | Gate | before | P2: value of a month | P3: the machine | P3: the engine row | the other four parts | after |",
         "|---|---|---|---|---|---|---|---|"]

    def v(S, pid, a, g):
        return (S["parts"].get(pid, {}).get(a, {}).get(f"value_saved_{g}_usd")) or 0.0

    def tot(S, a, g):
        x = sum(v(S, pid, a, g) for pid in parts)
        lb = any(S["parts"][pid][a].get(f"months_saved_{g}_is_lower_bound") for pid in parts)
        return (">= " if lb else "") + R.money(x, 1e6, "M")

    def sg(x):                         # under a million in thousands, so that P2's share shows
        m = (lambda y: R.money(y, 1e6, "M")) if abs(x) >= 1e6 else R.money
        return "0" if abs(x) < 500 else (f"+{m(x)}" if x > 0 else f"-{m(-x)}")
    for a in R.PLANNER_ARMS:
        if a == "conventional":
            continue
        for g in gs:
            p2 = v(Sa, "P2-tank", a, g) - v(Sb, "P2-tank", a, g)
            mach = v(Sc, "P3-fuelnozzle", a, g) - v(Sb, "P3-fuelnozzle", a, g)
            row = v(Sa, "P3-fuelnozzle", a, g) - v(Sc, "P3-fuelnozzle", a, g)
            rest = sum(v(Sa, pid, a, g) - v(Sb, pid, a, g) for pid in parts if pid not in ("P2-tank", "P3-fuelnozzle"))
            L.append(f"| {P.ARM_LABEL[a]} | {g} | {tot(Sb, a, g)} | {sg(p2)} | {sg(mach)} | {sg(row)} | {sg(rest)} | "
                     f"{tot(Sa, a, g)} |")
    L.append("")
    return L


CONTROL = OUT / "runs" / "p3_control_a92010e.jsonl"


def main_p3(out=None, after=None, control=None):
    out = Path(out) if out else OUT / "compare.md"
    rb, ra = R.load(B394 / "runs.jsonl"), R.load(after or OUT / "runs" / "runs.jsonl")
    rc = R.load(control or CONTROL)
    Sb = R.summarize(rb, B394 / "sources")
    Sc = R.summarize(rc, B394 / "sources")
    Sa = R.summarize(ra)
    keys, lab = Sa["gate_keys"], Sa["gate_labels"]
    tags = sorted({r.get("tag") for r in ra if r["part"] == "P3-fuelnozzle"})
    ctags = sorted({r.get("tag") for r in rc})
    parts = list(Sb["parts"])
    carried = [p for p in parts if p != "P3-fuelnozzle"]
    L = ["# P3 without the engine tests: the benchmark before and after\n",
         "**Every number here is simulated.** Before: the benchmark as reported at byu-vcl `394e5fa` "
         "([`before-394e5fa/`](before-394e5fa/)). After: the current benchmark ([`runs/runs.jsonl`](runs/runs.jsonl)), "
         f"in which P3-fuelnozzle's 96 campaigns were rerun at {', '.join(f'`{t}`' for t in tags)} with thread 3 at DAL "
         "`0270678` (PR 590). There P3-T09, the engine tests, is gone, and P3-T10 depends on the component and "
         "material rows (DAL PR 629, `market/synthesis/CONSISTENCY.md`, C10). The checks are those of `394e5fa`, on "
         "the round 6 engine, over 1,826 days with no stopping rule, heteroscedastic noise and common random numbers "
         "across arms. The other five parts' 480 campaigns are carried over unchanged: thread 3's rows for them are "
         "the same at both commits as far as the twin reads them (P6-M01 is reworded). The parts are valued with "
         "thread 1 at DAL `1fa0c42` after and `8d87766` before; only P2's value of a month differs, $162,506 → "
         "$148,339 (C11), and no campaign reads it.\n",
         "The rerun ran on another kind of CPU than `394e5fa`, so P3 was also run on the old matrix on the same runner "
         f"(the control, [`runs/{CONTROL.name}`](runs/{CONTROL.name}), at {', '.join(f'`{t}`' for t in ctags)}). The "
         "control against the after is the engine row alone; the control against the before is the machine. See the "
         "[README](README.md#the-p3-rerun-without-the-engine-tests). A cell is the median seed in bold, then the "
         "25th-75th percentile across seeds and how many seeds reached the gate.\n"]
    L.append("## Days to G4 and G5 on P3: before, control and after\n")
    for g in ("G4", "G5"):
        L.append(f"**{g} ({lab[g]})**\n")
        L += three_way(Sb, Sc, Sa, g)
    L.append("## Where the change acts\n")
    sec, C, M = p3_section(rb, rc, ra, Sa["horizon_days"])
    L += sec
    L.append("## pKGFN against the other optimizers on P3, seed by seed\n")
    L.append("The arms share each seed's random numbers, so two arms are best compared seed by seed. A cell is the "
             "median over the seeds of pKGFN's days minus the other arm's (negative: pKGFN sooner) in bold, then a 90 % "
             "bootstrap interval for that median (4,000 resamples of the seeds) and the seeds in which pKGFN was "
             "sooner. A seed that misses the gate counts at the horizon (day 1,826), so a difference involving a miss "
             "is a bound. Before is `394e5fa`; the second table sets the control (before) against the after, both on "
             "this runner.\n")
    for g in ("G4", "G5"):
        L.append(f"**{g} ({lab[g]}), `394e5fa` → after**\n")
        L += paired(rb, ra, ["P3-fuelnozzle"], g)
        L.append(f"**{g} ({lab[g]}), control → after**\n")
        L += paired(rc, ra, ["P3-fuelnozzle"], g)
    L.append("## Across arms, and the value of the speed-up\n")
    L += section(Sb, "before: 394e5fa, P2 at $162,506 a month")
    L.append("")
    L += section(Sa, "after: P3 rerun, P2 at $148,339 a month")
    L.append("")
    L.append("### What moved the value of reaching a gate sooner\n")
    L.append("The change in the value of reaching the gate sooner than the conventional lab (after minus before), "
             "part by part. P2's comes from its value of a month alone, since its days did not move; P3's is split "
             "into the machine's share (control minus before) and the engine row's (after minus control). A total "
             "marked >= is a lower bound, because the conventional lab's median seed misses the horizon on at least "
             "one part.\n")
    L += value_moves(Sb, Sc, Sa)
    L.append("## Which campaigns the rerun carried over\n")
    L.append("The other five parts' campaigns are the same lines in both files.\n")
    L += reproduced(rb, ra, carried, {p: "not rerun" for p in carried})
    L.append("## Every gate of P3, median seed: before → control → after\n")
    L.append("D3 and G1-G5 come from the one program that got furthest, so a redrawn G4 verdict moves D3-G3 too: a "
             "campaign whose first program now fails reports its second program's first article and design values.\n")
    L.append("| Arm | " + " | ".join(f"{k} {lab[k]}" for k in keys) + " | design values failed (median) |")
    L.append("|---|" + "---|" * (len(keys) + 1))
    from twin.parts6 import policies as P
    pid = "P3-fuelnozzle"
    for a in R.PLANNER_ARMS:
        ds = [S["parts"][pid][a] for S in (Sb, Sc, Sa)]
        L.append(f"| {P.ARM_LABEL[a]} | " + " | ".join(" → ".join(R.fmt_d(d["gates"][k]["median"]) for d in ds) +
                                                       f" ({' → '.join(str(d['gates'][k]['reached']) for d in ds)})"
                                                       for k in keys) +
                 " | " + " → ".join(f"{d['dv_fail_median']:.0f}" for d in ds) + " |")
    L.append("")
    out.write_text("\n".join(L) + "\n")
    print("wrote", out)
    return C, M


def main_checks(out=None):
    """The comparison for thread 3's property checks (4cd5c94 against 394e5fa), as reported at 394e5fa."""
    out = Path(out) if out else B394 / "compare.md"
    rb, ra = R.load(OUT / "before-4cd5c94" / "runs.jsonl"), R.load(B394 / "runs.jsonl")
    Sb, Sa = R.summarize(rb, B394 / "sources"), R.summarize(ra, B394 / "sources")
    keys, lab = Sa["gate_keys"], Sa["gate_labels"]
    parts = list(Sb["parts"])
    L = ["# The six-part benchmark before and after thread 3's property checks\n",
         "*Kept as reported at `394e5fa`. P3 has since been rerun without the engine tests; see "
         "[`../compare.md`](../compare.md).*\n",
         "**Every number here is simulated.** Before: byu-vcl `4cd5c94` (576 campaigns, "
         "[`before-4cd5c94/`](../before-4cd5c94/)). After: the rerun with thread 3's property checks "
         f"({len(ra)} campaigns, [`runs.jsonl`](runs.jsonl)), commit(s) "
         + ", ".join(f"`{c}`" for c in Sa["commit"]) + ". Both read thread 1 at DAL `8d87766` and thread 3 at "
         "`a92010e`, on the round 6 engine, over 1,826 days with no stopping rule, heteroscedastic noise and common "
         "random numbers across arms. What changed is in the property checks and lot counts, following DAL PR 629's "
         "`market/synthesis/CONSISTENCY.md` (C5, C6); see "
         "[README](../README.md#the-rerun-with-thread-3s-property-checks). A cell is the median seed in bold, then the "
         "25th-75th percentile across seeds and how many seeds reached the gate.\n"]
    L.append("## Which campaigns the rerun reproduced\n")
    L += reproduced(rb, ra, parts, CHANGED_CHECKS)
    for g in ("G4", "G5"):
        if g not in keys:
            continue
        L.append(f"## Days to {g} ({lab[g]}) by part and arm\n")
        L += gate_tables(Sb, Sa, g, parts, ("Before (4cd5c94)", "After (this rerun)"), CHANGED_CHECKS)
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
    L.append("## Every gate of the parts that changed, median seed before → after\n")
    L += every_gate(Sb, Sa, parts, keys, lab, skip=[p for p in parts if CHANGED_CHECKS.get(p) == "unchanged"])
    out.write_text("\n".join(L) + "\n")
    print("wrote", out)


def main(argv=None):
    argv = list(argv or [])
    prof = argv.pop(0) if argv and argv[0] in ("p3", "checks") else "p3"
    (main_checks if prof == "checks" else main_p3)(argv[0] if argv else None)


if __name__ == "__main__":
    main(sys.argv[1:])
