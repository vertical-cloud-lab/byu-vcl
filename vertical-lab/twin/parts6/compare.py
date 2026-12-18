"""Before and after, for the two reruns of the six-part benchmark. Every number is simulated.

    python -m twin.parts6.compare           # compare.md: P3 without the engine tests (394e5fa against runs/runs.jsonl)
    python -m twin.parts6.compare checks    # before-394e5fa/compare.md: thread 3's property checks (4cd5c94 against
                                            # 394e5fa), as reported at 394e5fa

``p3`` (the default) sets the benchmark reported at 394e5fa (``before-394e5fa/``) against the current one, in which
P3-fuelnozzle's 96 campaigns were rerun with thread 3 at DAL 0270678: P3-T09, the engine tests, is gone, and P3-T10
depends on the component and material rows (DAL PR 629, ``market/synthesis/CONSISTENCY.md``, C10). The parts are
valued with thread 1 at DAL 1fa0c42, which changes P2's value of a month (C11); the before keeps thread 1 at 8d87766.

The engine row sits between a program's design values (G3) and its qualification (G4), so nothing before a
campaign's first G3 can change; each P3 campaign is checked against its before up to there. After that, two things
change. Every program's G4 and G5 come the row's own duration sooner, at the seed's pace. And the G4 verdict is drawn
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


def every_gate(Sb, Sa, parts, keys, lab, skip=()):
    from twin.parts6 import policies as P
    L = ["| Part | Arm | " + " | ".join(f"{k} {lab[k]}" for k in keys) + " | design values failed (median) |",
         "|---|---|" + "---|" * (len(keys) + 1)]
    for pid in parts:
        if pid in skip:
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


def verdicts(r, rows, horizon):
    """[(G3 day, G4 event day, 'pass' | 'fail' | 'past the horizon')] for each program that reached G3."""
    e, _ = gate_ends(rows, r["q_theta"])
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


def prefix(r, t):
    """What a campaign did up to day t: D1, D2, its programs' gates to G3, and its best coupon margin so far."""
    procs = [{k: v for k, v in p.items() if not k.startswith(("G4", "G5"))} for p in r.get("processes") or []
             if p.get("D3") is not None and p["D3"] <= t]
    return (r["gates_d"].get("D1"), r["gates_d"].get("D2"), procs, [b for b in r.get("best") or [] if b[0] <= t])


def classify(o, n, rows_b, rows_a, horizon):
    """One P3 campaign, before (o) and after (n)."""
    from twin.parts6 import engine as E
    row = next(x for x in rows_b if x["id"] == ENGINE_ROW)
    dur = E._interp(row["dlo"], row["dhi"], o["q_theta"])
    vb, va = verdicts(o, rows_b, horizon), verdicts(n, rows_a, horizon)
    t = first_g3(o)
    out = dict(arm=o["arm"], seed=o["seed"], th=o["q_theta"], dur=dur, vb=vb, va=va,
               g4b=o["gates_d"].get("G4"), g4a=n["gates_d"].get("G4"),
               g5b=o["gates_d"].get("G5"), g5a=n["gates_d"].get("G5"))
    if _same(o, n):
        out["cls"] = "identical"
    elif t is None or first_g3(n) != t or prefix(o, t) != prefix(n, t):
        out["cls"] = "differs before its first G3"
    else:
        f_b, f_a = vb[0][2], va[0][2]
        if f_b == f_a == "pass":
            out["cls"] = "first G4 passed in both"
        elif f_b == f_a == "fail":
            out["cls"] = "first G4 failed in both"
        elif f_b == "past the horizon":
            out["cls"] = f"first G4 now inside the horizon ({f_a})"
        else:
            out["cls"] = f"first G4 verdict redrawn: {f_b} → {f_a}"
    return out


def p3_section(rb, ra, Sb, Sa, horizon):
    from twin.parts6 import policies as P
    pid = "P3-fuelnozzle"
    rows_b = matrix_rows(B394 / "sources" / "test_matrix.csv", pid)
    rows_a = matrix_rows(OUT / "sources" / "test_matrix.csv", pid)
    ob = {(r["arm"], r["seed"]): r for r in rb if r["part"] == pid}
    oa = {(r["arm"], r["seed"]): r for r in ra if r["part"] == pid}
    C = [classify(ob[k], oa[k], rows_b, rows_a, horizon) for k in sorted(ob) if k in oa]
    row = next(x for x in rows_b if x["id"] == ENGINE_ROW)
    durs = [c["dur"] for c in C]
    L = ["## Where the change acts\n",
         f"{ENGINE_ROW} took {row['dlo']:.0f}-{row['dhi']:.0f} days and ${row['clo'] / 1e6:,.0f}M-${row['chi'] / 1e6:,.0f}M "
         f"at thread 3's low and high. At the seeds' paces it took {min(durs):.0f}-{max(durs):.0f} days "
         f"(median {np.median(durs):.0f}). It sat between a program's design values (G3) and its qualification (G4), so "
         "every P3 campaign should repeat its before up to its first G3, and a program whose G4 verdict is the same "
         "should reach G4 and G5 exactly that many days sooner. The verdict need not be the same: the twin draws the "
         "qualification unit's scatter from the measurement stream that discovery also uses, so a G4 that comes sooner "
         "takes another draw, as a different unit would. Each campaign, by what its first G4 did:\n"]
    cls_order = ["identical", "first G4 passed in both", "first G4 failed in both",
                 "first G4 verdict redrawn: pass → fail", "first G4 verdict redrawn: fail → pass",
                 "first G4 now inside the horizon (pass)", "first G4 now inside the horizon (fail)",
                 "differs before its first G3"]
    cls_all = cls_order + sorted({c["cls"] for c in C} - set(cls_order))
    used = [k for k in cls_all if any(c["cls"] == k for c in C)]
    L.append("| Campaign | " + " | ".join(P.ARM_LABEL[a] for a in R.ARMS) + " | all |")
    L.append("|---|" + "---|" * (len(R.ARMS) + 1))
    for k in used:
        L.append(f"| {k} | " + " | ".join(str(sum(c['cls'] == k and c['arm'] == a for c in C)) for a in R.ARMS) +
                 f" | {sum(c['cls'] == k for c in C)} |")
    L.append(f"| total | " + " | ".join(str(sum(c['arm'] == a for c in C)) for a in R.ARMS) + f" | {len(C)} |")
    L.append("")
    # the timing alone, where the verdict did not change
    ex = [c for c in C if c["cls"] == "first G4 passed in both"]
    ok4 = [c for c in ex if c["g4b"] is not None and c["g4a"] is not None and abs((c["g4b"] - c["g4a"]) - c["dur"]) < 0.02]
    ok5 = [c for c in ex if c["g5b"] is not None and c["g5a"] is not None and abs((c["g5b"] - c["g5a"]) - c["dur"]) < 0.02]
    L.append(f"**Timing.** In the {len(ex)} campaigns whose first program passed G4 in both runs, G4 came exactly the "
             f"row's duration sooner in {len(ok4)} and G5 in {len(ok5)} (to 0.02 day; the records keep two decimals). "
             "No campaign differs before its first G3 because of the change, since nothing there reads the row; "
             "a campaign that does differs there because of the machine (see below).\n")
    if ex:
        L.append("| Arm | campaigns | days sooner at G4, median (range) | at G5 |")
        L.append("|---|---|---|---|")
        for a in R.ARMS:
            cc = [c for c in ex if c["arm"] == a]
            if not cc:
                continue
            d4 = [c["g4b"] - c["g4a"] for c in cc if c["g4b"] is not None and c["g4a"] is not None]
            d5 = [c["g5b"] - c["g5a"] for c in cc if c["g5b"] is not None and c["g5a"] is not None]
            f = lambda d: f"{np.median(d):,.0f} ({min(d):,.0f}-{max(d):,.0f})" if d else "-"  # noqa: E731
            L.append(f"| {P.ARM_LABEL[a]} | {len(cc)} | {f(d4)} | {f(d5)} |")
        L.append("")
    # verdicts
    nb = {a: [v for c in C if c["arm"] == a for v in c["vb"] if v[2] != "past the horizon"] for a in R.ARMS}
    na = {a: [v for c in C if c["arm"] == a for v in c["va"] if v[2] != "past the horizon"] for a in R.ARMS}
    L.append("**Verdicts.** Every G4 verdict reached within the five years, all programs counted (a program "
             "whose G3 fails never gets one):\n")
    L.append("| Arm | G4 verdicts before: pass / fail | after: pass / fail | programs whose G4 fell past the horizon, before → after |")
    L.append("|---|---|---|---|")
    for a in R.ARMS:
        pb = sum(v[2] == "pass" for v in nb[a]); fb = sum(v[2] == "fail" for v in nb[a])  # noqa: E702
        pa = sum(v[2] == "pass" for v in na[a]); fa = sum(v[2] == "fail" for v in na[a])  # noqa: E702
        hb = sum(v[2] == "past the horizon" for c in C if c["arm"] == a for v in c["vb"])
        ha = sum(v[2] == "past the horizon" for c in C if c["arm"] == a for v in c["va"])
        L.append(f"| {P.ARM_LABEL[a]} | {pb} / {fb} | {pa} / {fa} | {hb} → {ha} |")
    L.append("")
    # DAL PR 629's estimate (C10): the before's verdicts kept, each G4 and G5 the row's duration sooner
    L.append("**Against DAL PR 629's estimate (C10).** C10 kept the before's verdicts and took the row's duration off "
             "each campaign that reached G4: an upper bound on the median, since a campaign whose earlier program "
             "failed would also start its next candidate sooner. The rerun draws the verdicts again.\n")
    L.append("| Arm | G4, median seed: before → C10's estimate → rerun | G5: before → estimate → rerun | seeds reaching G4: before → rerun |")
    L.append("|---|---|---|---|")
    for a in R.ARMS:
        cc = [c for c in C if c["arm"] == a]
        est4 = [None if c["g4b"] is None else c["g4b"] - c["dur"] for c in cc]
        est5 = [None if c["g5b"] is None else c["g5b"] - c["dur"] for c in cc]
        m = lambda v: R.fmt_d(R.q(v, 50))  # noqa: E731
        L.append(f"| {P.ARM_LABEL[a]} | {m([c['g4b'] for c in cc])} → {m(est4)} → {m([c['g4a'] for c in cc])} | "
                 f"{m([c['g5b'] for c in cc])} → {m(est5)} → {m([c['g5a'] for c in cc])} | "
                 f"{sum(c['g4b'] is not None for c in cc)} → {sum(c['g4a'] is not None for c in cc)} |")
    L.append("")
    # campaign by campaign
    L.append("<details><summary>Campaign by campaign</summary>\n")
    L.append("Days to G4 and G5 before → after, the engine row's duration at the seed's pace, and each program's G4 "
             "verdict in order (p pass, f fail, h past the horizon).\n")
    L.append("| Arm | Seed | pace | row's days | G4 | G5 | verdicts before → after | campaign |")
    L.append("|---|---|---|---|---|---|---|---|")
    code = {"pass": "p", "fail": "f", "past the horizon": "h"}
    for c in sorted(C, key=lambda c: (R.ARMS.index(c["arm"]), c["seed"])):
        L.append(f"| {P.ARM_LABEL[c['arm']].split(' (')[0]} | {c['seed']} | {c['th']:.3f} | {c['dur']:.0f} | "
                 f"{R.fmt_d(c['g4b'])} → {R.fmt_d(c['g4a'])} | {R.fmt_d(c['g5b'])} → {R.fmt_d(c['g5a'])} | "
                 f"{''.join(code[v[2]] for v in c['vb']) or '-'} → {''.join(code[v[2]] for v in c['va']) or '-'} | "
                 f"{c['cls']} |")
    L.append("\n</details>\n")
    return L, C


def value_moves(Sb, Sa, gs=("G4", "G5")):
    """What moved the value of the speed-up: each part's change, after minus before, per arm and gate."""
    from twin.parts6 import policies as P
    parts = list(Sa["parts"])
    L = ["| Arm | Gate | before | " + " | ".join(parts) + " | after |", "|---|---|---|" + "---|" * len(parts) + "---|"]
    for a in R.ARMS:
        if a == "conventional":
            continue
        for g in gs:
            vb = {pid: Sb["parts"][pid][a].get(f"value_saved_{g}_usd") for pid in parts}
            va = {pid: Sa["parts"][pid][a].get(f"value_saved_{g}_usd") for pid in parts}
            lbb = any(Sb["parts"][pid][a].get(f"months_saved_{g}_is_lower_bound") for pid in parts)
            lba = any(Sa["parts"][pid][a].get(f"months_saved_{g}_is_lower_bound") for pid in parts)
            tot = lambda v, lb: (">= " if lb else "") + R.money(sum(x for x in v.values() if x is not None), 1e6, "M")  # noqa: E731

            def mv(pid):
                b, x = vb[pid], va[pid]
                if b is None and x is None:
                    return "-"
                b, x = b or 0.0, x or 0.0
                return "0" if abs(x - b) < 1 else (f"+{R.money(x - b, 1e6, 'M')}" if x > b else
                                                   f"-{R.money(b - x, 1e6, 'M')}")
            L.append(f"| {P.ARM_LABEL[a]} | {g} | {tot(vb, lbb)} | " + " | ".join(mv(pid) for pid in parts) +
                     f" | {tot(va, lba)} |")
    L.append("")
    return L


def main_p3(out=None):
    out = Path(out) if out else OUT / "compare.md"
    rb, ra = R.load(B394 / "runs.jsonl"), R.load(OUT / "runs" / "runs.jsonl")
    Sb = R.summarize(rb, B394 / "sources")
    Sa = R.summarize(ra)
    keys, lab = Sa["gate_keys"], Sa["gate_labels"]
    tags = sorted({r.get("tag") for r in ra if r["part"] == "P3-fuelnozzle"})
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
         "$148,339 (C11), and no campaign reads it. See the "
         "[README](README.md#the-p3-rerun-without-the-engine-tests). A cell is the median seed in bold, then the "
         "25th-75th percentile across seeds and how many seeds reached the gate.\n"]
    L.append("## Which campaigns the rerun reproduced\n")
    L += reproduced(rb, ra, parts, CHANGED_P3, carried=carried)
    sec, C = p3_section(rb, ra, Sb, Sa, Sa["horizon_days"])
    L += sec
    for g in ("G4", "G5"):
        L.append(f"## Days to {g} ({lab[g]}): P3\n")
        L += gate_tables(Sb, Sa, g, ["P3-fuelnozzle"], ("Before (394e5fa)", "After (this rerun)"), CHANGED_P3)
    L.append("## pKGFN against the other optimizers on P3, seed by seed\n")
    L.append("The arms share each seed's random numbers, so two arms are best compared seed by seed. A cell is the "
             "median over the seeds of pKGFN's days minus the other arm's (negative: pKGFN sooner) in bold, then a 90 % "
             "bootstrap interval for that median (4,000 resamples of the seeds) and the seeds in which pKGFN was "
             "sooner. A seed that misses the gate counts at the horizon (day 1,826), so a difference involving a miss "
             "is a bound.\n")
    for g in ("G4", "G5"):
        L.append(f"**{g} ({lab[g]})**\n")
        L += paired(rb, ra, ["P3-fuelnozzle"], g)
    L.append("## Across arms, and the value of the speed-up\n")
    L += section(Sb, "before: 394e5fa, P2 at $162,506 a month")
    L.append("")
    L += section(Sa, "after: P3 rerun, P2 at $148,339 a month")
    L.append("")
    L.append("### What moved the value of reaching a gate sooner\n")
    L.append("Each part's change in the value of reaching the gate sooner than the conventional lab (after minus "
             "before). P3's comes from its days; P2's from its value of a month alone, since its days did not move. "
             "A total marked >= is a lower bound, because the conventional lab's median seed misses the horizon on "
             "at least one part.\n")
    L += value_moves(Sb, Sa)
    L.append("## Every gate of P3, median seed before → after\n")
    L += every_gate(Sb, Sa, ["P3-fuelnozzle"], keys, lab)
    out.write_text("\n".join(L) + "\n")
    print("wrote", out)
    return C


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
