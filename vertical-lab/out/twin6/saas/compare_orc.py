"""SAASBO against GP-BO in the same lab, on the seeds both have finished (PR 427's ORC session, 2026-12-25).

    python out/twin6/saas/compare_orc.py [--r6f-ref COMMIT]      # from vertical-lab; writes compare_orc.md/.json here

Provisional while seeds 7 and 10 of the automated lab's SAASBO raise LinAlgError (and the runs still going on ORC
haven't finished). Rows: ORC's saas_orc, saas_max and saas_bofn slices in out/twin6/runs (plan commit dbcb303, twin
tree 8a547b5, issue 557's round 6g engine, every switch on, ``bound`` included). The conventional lab's GP-BO was
never in an ORC plan; it ran on Actions on round 6f's engine (twin tree 619127a) and its 16 rows are read from
``claude/twin-round6`` at ``--r6f-ref`` (``git show``), out/twin6/runs/saas.slice-saas-{1..4}.jsonl. The BOFN-SAAS
rows (saas_bofn) are counted but not compared: no five-year BOFN row of the conventional lab exists on 8a547b5.

Per campaign: the first day a new alloy reaches each target (T1-T3 as twin/like6.py, and W5: within 5 % of the
oracle's best), as in round 6g's table6g.py; the median over the paired seeds, a seed that never reaches it counted
as later than any that did ("never" when half or more don't); and the best new alloy by two, three and five years
(median). Also SAASBO's switch to the default GP (``r6.r6c.r6f``) and each arm's suggestion delay. Everything is
simulated.
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
VL = HERE.parents[2]
RUNS = VL / "out" / "twin6" / "runs"
T = {"T1": {"flaime_al": 0.4232, "onr_cu": 0.5559}, "T2": {"flaime_al": 0.6393, "onr_cu": 0.6565},
     "T3": {"flaime_al": 0.7474, "onr_cu": 0.7069}}          # twin/like6.py's targets, as table6g.py has them
CAMPS = ("flaime_al", "onr_cu")
NAMES = {"flaime_al": "aluminum", "onr_cu": "copper"}
ORACLE = {k: v["best_found"]["utility"] for k, v in json.loads((VL / "out" / "twin2" / "oracle.json").read_text()).items()
          if k in CAMPS}
T["W5"] = {k: 0.95 * ORACLE[k] for k in CAMPS}
TARGETS = ("T1", "T2", "T3", "W5")
YEARS = (730, 1096, 1826)
R6F_FILES = [f"vertical-lab/out/twin6/runs/saas.slice-saas-{k}.jsonl" for k in (1, 2, 3, 4)]


def rows_of(lines):
    for ln in lines:
        if ln.strip():
            yield json.loads(ln)


def arm(r):
    c = r["cfg"]
    o = c.get("opts") or {}
    extra = ""
    sm = ((r.get("r6") or {}).get("r6c") or {}).get("r6f", {}).get("saas_max_h")
    if c["policy"] in ("saasbo", "bofn3_saas") and sm not in (None, 0.5):
        extra = f"saas_max {sm} h"
    return (c["lab"], c["plan"], c["policy"], c["stock"], int(r.get("days_run") or c["days"]), extra)


def hit(curve, tv):
    for d, _, b in curve:
        if b >= tv - 1e-12:
            return float(d)
    return None


def best_by(r, k, day):
    b = 0.0
    for d, _, u in r["campaigns"][k]["curve_new"]:
        if d <= day:
            b = u
    return b


def med_censored(xs):
    n = len(xs)
    v = sorted(x for x in xs if x is not None) + [math.inf] * sum(1 for x in xs if x is None)
    if not v:
        return None
    m = v[(n - 1) // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2.0
    return None if math.isinf(m) else m


def median(xs):
    v = sorted(xs)
    n = len(v)
    return None if not n else (v[(n - 1) // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2.0)


def load(r6f_ref):
    A = {}
    for f in sorted(glob.glob(str(RUNS / "saas*.slice-saas_*.jsonl"))):
        if f.endswith(".errors.jsonl"):
            continue
        for r in rows_of(Path(f).read_text().splitlines()):
            r["_src"] = f"ORC, {Path(f).name}, twin tree {r['code']['twin_tree'][:7]}"
            A.setdefault(arm(r), {})[r["cfg"]["seed"]] = r
    for p in R6F_FILES:
        txt = subprocess.run(["git", "show", f"{r6f_ref}:{p}"], cwd=VL, capture_output=True, text=True, check=True).stdout
        for r in rows_of(txt.splitlines()):
            if r["cfg"]["lab"] == "conventional" and r["cfg"]["policy"] == "gpbo":
                r["_src"] = f"Actions, claude/twin-round6 {r6f_ref[:7]}, twin tree {r['code']['twin_tree'][:7]}"
                A.setdefault(arm(r), {})[r["cfg"]["seed"]] = r
    return A


def src_line(srcs):
    """'ORC, twin tree 8a547b5 (file, file)' from the per-row source labels."""
    by = {}
    for x in srcs:
        where, what, tree = x.split(", ")
        by.setdefault(f"{where}, {tree}", []).append(what)
    return "; ".join(f"{k} ({', '.join(sorted(v))})" for k, v in sorted(by.items()))


def switch_of(r, k):
    """SAASBO's first switch to the default GP in campaign k, (simulated day, rows), from ``r6.r6c.r6f``'s
    ``campaigns[k].saas.switched``; None if it never switched."""
    c = (((r.get("r6") or {}).get("r6c") or {}).get("r6f") or {}).get("campaigns", {}).get(k, {})
    sw = (c.get("saas") or {}).get("switched") or []
    return (float(sw[0]["sim_day"]), int(sw[0]["n"])) if sw else None


def delay_h(r):
    cs = (((r.get("r6") or {}).get("r6c") or {}).get("r6f") or {}).get("campaigns", {})
    return sum(float(v.get("delay_h") or 0.0) for v in cs.values())


def summarize(A, a_arm, b_arm):
    seeds = sorted(set(A.get(a_arm, {})) & set(A.get(b_arm, {})))
    out = dict(seeds=seeds, n=len(seeds), arms={})
    for name, key in (("A", a_arm), ("B", b_arm)):
        rs = [A[key][s] for s in seeds]
        rec = dict(arm=list(key), src=sorted({r["_src"] for r in rs}), campaigns={},
                   delay_h=median([delay_h(r) for r in rs]))
        for k in CAMPS:
            C = dict(targets={}, best={})
            for tn in TARGETS:
                hs = [hit(r["campaigns"][k]["curve_new"], T[tn][k]) for r in rs]
                C["targets"][tn] = dict(median_day=med_censored(hs), n_hit=sum(h is not None for h in hs),
                                        per_seed={str(s): h for s, h in zip(seeds, hs)})
            for y in YEARS:
                C["best"][str(y)] = median([best_by(r, k, y) for r in rs])
            sw = [switch_of(r, k) for r in rs]
            C["switched"] = dict(n=sum(1 for x in sw if x), days=[x[0] for x in sw if x], rows=[x[1] for x in sw if x])
            rec["campaigns"][k] = C
        out["arms"][name] = rec
    return out


def fmt_day(t):
    d = t["median_day"]
    return f"{'never' if d is None else f'{d:.0f}'} ({t['n_hit']})"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--r6f-ref", default="e73a3fee")
    a = ap.parse_args()
    A = load(a.r6f_ref)
    pairs = [("automated lab", ("vertical", "parallel", "saasbo", "generous", 1826, ""),
              ("vertical", "parallel", "gpbo", "generous", 1826, "")),
             ("conventional lab", ("conventional", "external", "saasbo", "generous", 1826, ""),
              ("conventional", "external", "gpbo", "generous", 1826, ""))]
    res = {}
    md = ["# SAASBO against GP-BO on ORC's finished rows (provisional)", "",
          "**Provisional while seeds 7 and 10 are missing.** The automated lab's SAASBO seeds 7 and 10 raise `LinAlgError` "
          "(a Cholesky factor in `saas6.TinySAAS`) and have no rows; they will be rerun once that is fixed. Also missing so far: "
          "automated SAASBO seeds 5 and 8 (still running) and 14 (raises `LinAlgError` from its day-729 checkpoint), automated "
          "GP-BO seed 4 (has stopped at day 1667 and times out every 24 h), and conventional SAASBO seeds 4 and 6 (raise "
          "`LinAlgError` from day 0). Each table uses only the seeds both planners have finished, so it will change as those land.", "",
          "T1, T2 and T3 are round 6g's targets (`out/twin6/checks/r6g/table6g.py` on `claude/twin-round6`); within 5 % is 95 % of the oracle's best. A day is the "
          "median over the seeds of the first simulated day the campaign's best reached the target, with a seed that never "
          "reached it counted as later than any day, so *never* means fewer than half reached it; the number in brackets is how "
          "many seeds did. Best y2 / y3 / y5 is the median best utility at the end of years two, three and five.", "",
          "The ORC rows are from twin tree 8a547b5 (issue 557's branch). The conventional lab's GP-BO rows are round 6f's, from "
          "twin tree 619127a on GitHub Actions: issue 557's notes say 8a547b5 gives round 6f's rows below its bound's threshold, "
          "and the conventional lab's GPs stay far below it (largest call about 0.04 h), but it is not the same code.", "",
          f"Made by `python out/twin6/saas/compare_orc.py --r6f-ref {a.r6f_ref[:7]}` (in `vertical-lab/`).", ""]
    for lab, sa, gp in pairs:
        S = summarize(A, sa, gp)
        res[lab] = S
        md += [f"### {lab.capitalize()}: SAASBO against GP-BO, {S['n']} paired seeds ({', '.join(map(str, S['seeds']))})", "",
               "| Campaign | Planner | T1 day (seeds) | T2 day (seeds) | T3 day (seeds) | Within 5 % day (seeds) | Best y2 / y3 / y5 |",
               "|---|---|---|---|---|---|---|"]
        for k in CAMPS:
            for nm, who in (("SAASBO", "A"), ("GP-BO", "B")):
                C = S["arms"][who]["campaigns"][k]
                b = " / ".join(f"{C['best'][str(y)]:.3f}" for y in YEARS)
                md.append(f"| {NAMES[k]} | {nm} | " + " | ".join(fmt_day(C["targets"][tn]) for tn in TARGETS) + f" | {b} |")
        notes = []
        for k in CAMPS:
            w = S["arms"]["A"]["campaigns"][k]["switched"]
            notes.append(f"{NAMES[k]} {w['n']} of {S['n']}" + (f" (median day {median(w['days']):.0f}, at {median(w['rows']):.0f} rows)" if w["n"] else ""))
        md += ["", f"SAASBO switched to the default GP (0.5 h a suggestion): {'; '.join(notes)}. Suggestion time the lab waited, "
               f"median over the seeds: SAASBO {S['arms']['A']['delay_h']:.1f} h, GP-BO {S['arms']['B']['delay_h']:.1f} h in five years.", "",
               f"Rows: SAASBO from {src_line(S['arms']['A']['src'])}; GP-BO from {src_line(S['arms']['B']['src'])}.", ""]
    # SAASBO's threshold (saas_max): 0.25 h and 1 h against the grid's 0.5 h and GP-BO, on the seeds all have finished
    for h in (0.25, 1.0):
        key = ("vertical", "parallel", "saasbo", "generous", 1826, f"saas_max {h} h")
        if key not in A:
            continue
        sa, gp = ("vertical", "parallel", "saasbo", "generous", 1826, ""), ("vertical", "parallel", "gpbo", "generous", 1826, "")
        seeds = sorted(set(A[key]) & set(A.get(sa, {})) & set(A.get(gp, {})))
        if not seeds:
            continue
        md += [f"### Automated lab, SAASBO's threshold at {h:g} h ({len(seeds)} seeds: {', '.join(map(str, seeds))})", "",
               "| Campaign | Planner | T1 day (seeds) | T2 day (seeds) | T3 day (seeds) | Within 5 % day (seeds) | Best y2 / y3 / y5 |",
               "|---|---|---|---|---|---|---|"]
        res[f"saas_max_{h:g}"] = {}
        for k in CAMPS:
            for nm, kk in ((f"SAASBO, {h:g} h", key), ("SAASBO, 0.5 h", sa), ("GP-BO", gp)):
                rs = [A[kk][s] for s in seeds]
                tg = {}
                for tn in TARGETS:
                    hs = [hit(r["campaigns"][k]["curve_new"], T[tn][k]) for r in rs]
                    tg[tn] = dict(median_day=med_censored(hs), n_hit=sum(x is not None for x in hs))
                b = [median([best_by(r, k, y) for r in rs]) for y in YEARS]
                res[f"saas_max_{h:g}"][f"{k}|{nm}"] = dict(targets=tg, best=b, seeds=seeds)
                md.append(f"| {NAMES[k]} | {nm} | " + " | ".join(fmt_day(tg[tn]) for tn in TARGETS) + " | "
                          + " / ".join(f"{x:.3f}" for x in b) + " |")
        md.append("")
    others = {}
    for key, seeds in sorted(A.items()):
        others["|".join(map(str, key))] = sorted(seeds)
    res["rows_by_arm"] = others
    (HERE / "compare_orc.json").write_text(json.dumps(res, indent=1, default=str) + "\n")
    (HERE / "compare_orc.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    for k, v in others.items():
        print(k, len(v), v)


if __name__ == "__main__":
    main()
