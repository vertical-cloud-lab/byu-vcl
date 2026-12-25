"""What the finished SAASBO rows can say before the runs that crash are rerun (issue 557, item 5).

    python out/twin6/checks/chol557/survivors.py     # from vertical-lab; survivors.json and survivors.md beside it

Rows, read with ``git show`` so the inputs are fixed: ORC's saas_orc slices as fetched on 25 December
(``claude/issue-557-saas-rows-20261225`` at b74588b, twin tree 8a547b5), and the conventional lab's GP-BO from round
6f on Actions (``claude/twin-round6`` at e73a3fe, twin tree 619127a), the same rows and the same target days as that
branch's ``out/twin6/saas/compare_orc.py``. For each lab, campaign and target (T1-T3, W5: within 5 % of the oracle's
best), and for the best by years two, three and five:

* the paired comparison on the seeds both planners have finished: the median of each, and how many seeds SAASBO was
  earlier, later or level (a seed that never reaches a target counts as later than any day);
* how far SAASBO's median over all 16 seeds could still move: its missing seeds set to the best case (day 0, or the
  oracle's best) and to the worst (never, or nothing found), so the interval holds whatever the reruns give;
* GP-BO's median over every seed it has finished, for scale.

Everything is simulated.
"""
from __future__ import annotations

import json
import math
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
VL = HERE.parents[3]
ORC_REF, R6F_REF = "b74588b4", "e73a3fee"
ORC_FILES = [f"vertical-lab/out/twin6/runs/saas.slice-saas_orc-{k}.jsonl" for k in range(1, 7)]
R6F_FILES = [f"vertical-lab/out/twin6/runs/saas.slice-saas-{k}.jsonl" for k in (1, 2, 3, 4)]
T = {"T1": {"flaime_al": 0.4232, "onr_cu": 0.5559}, "T2": {"flaime_al": 0.6393, "onr_cu": 0.6565},
     "T3": {"flaime_al": 0.7474, "onr_cu": 0.7069}}          # twin/like6.py's targets, as compare_orc.py has them
CAMPS = ("flaime_al", "onr_cu")
NAMES = {"flaime_al": "aluminum", "onr_cu": "copper"}
ORACLE = {k: v["best_found"]["utility"] for k, v in json.loads((VL / "out" / "twin2" / "oracle.json").read_text()).items()
          if k in CAMPS}
T["W5"] = {k: 0.95 * ORACLE[k] for k in CAMPS}
YEARS = {"y2": 730, "y3": 1096, "y5": 1826}
SEEDS = list(range(16))
WHY = {  # SAASBO seeds without a row at the fetch, and why (status.md and the errors files on b74588b)
    "vertical": {7: "raises LinAlgError (day 600.7)", 10: "raises LinAlgError (day 442.5)",
                 14: "raises LinAlgError (from its day-729 save, about day 734.6)", 5: "still running (day 1478)",
                 8: "still running (day 1633)"},
    "conventional": {4: "raises LinAlgError (before its first save)", 6: "raises LinAlgError (before its first save)"}}


def show(ref, path):
    return subprocess.run(["git", "show", f"{ref}:{path}"], cwd=VL, capture_output=True, text=True,
                          check=True).stdout


def load():
    A = {}
    for ref, files, keep in ((ORC_REF, ORC_FILES, lambda c: True),
                             (R6F_REF, R6F_FILES, lambda c: c["lab"] == "conventional" and c["policy"] == "gpbo")):
        for p in files:
            for ln in show(ref, p).splitlines():
                if not ln.strip():
                    continue
                r = json.loads(ln)
                c = r["cfg"]
                sm = ((r.get("r6") or {}).get("r6c") or {}).get("r6f", {}).get("saas_max_h")
                if not keep(c) or int(r.get("days_run") or c["days"]) != 1826 or sm not in (None, 0.5):
                    continue
                A.setdefault((c["lab"], c["policy"]), {})[c["seed"]] = dict(
                    ref=ref, tree=r["code"]["twin_tree"][:7],
                    day={tn: {k: hit(r["campaigns"][k]["curve_new"], T[tn][k]) for k in CAMPS} for tn in T},
                    best={y: {k: best_by(r["campaigns"][k]["curve_new"], d) for k in CAMPS} for y, d in YEARS.items()})
    return A


def hit(curve, tv):
    for d, _, b in curve:
        if b >= tv - 1e-12:
            return float(d)
    return None


def best_by(curve, day):
    b = 0.0
    for d, _, u in curve:
        if d <= day:
            b = u
    return b


def med(xs):
    """Median, None (never) sorting after every day; None if the median itself is never."""
    v = sorted(math.inf if x is None else x for x in xs)
    n = len(v)
    if not n:
        return None
    m = v[(n - 1) // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2.0
    return None if math.isinf(m) else round(m, 1)


def medv(xs):
    v = sorted(xs)
    n = len(v)
    return round(v[(n - 1) // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2.0, 4)


def lab_summary(A, lab):
    S, G = A.get((lab, "saasbo"), {}), A.get((lab, "gpbo"), {})
    paired = sorted(set(S) & set(G))
    miss = [s for s in SEEDS if s not in S]
    out = dict(saasbo_seeds=sorted(S), gpbo_seeds=sorted(G), paired=paired, saasbo_missing=miss,
               why={str(s): WHY[lab].get(s, "no row") for s in miss},
               sources=sorted({f"{v['ref'][:7]} (twin tree {v['tree']})" for d in (S, G) for v in d.values()}),
               campaigns={})
    for k in CAMPS:
        cs = {}
        for tn in T:
            a = [S[s]["day"][tn][k] for s in paired]
            b = [G[s]["day"][tn][k] for s in paired]
            inf = lambda x: math.inf if x is None else x
            earlier = sum(inf(x) < inf(y) for x, y in zip(a, b))
            later = sum(inf(x) > inf(y) for x, y in zip(a, b))
            known = [S[s]["day"][tn][k] for s in sorted(S)]
            cs[tn] = dict(saasbo_paired=med(a), gpbo_paired=med(b), saasbo_earlier=earlier, saasbo_later=later,
                          level=len(paired) - earlier - later,
                          saasbo_16_best_case=med(known + [0.0] * len(miss)),
                          saasbo_16_worst_case=med(known + [None] * len(miss)),
                          gpbo_all=med([G[s]["day"][tn][k] for s in sorted(G)]),
                          per_seed={str(s): [x, y] for s, x, y in zip(paired, a, b)})
        for y in YEARS:
            a = [S[s]["best"][y][k] for s in paired]
            b = [G[s]["best"][y][k] for s in paired]
            known = [S[s]["best"][y][k] for s in sorted(S)]
            cs[f"best_{y}"] = dict(saasbo_paired=medv(a), gpbo_paired=medv(b),
                                   saasbo_higher=sum(x > z for x, z in zip(a, b)),
                                   saasbo_lower=sum(x < z for x, z in zip(a, b)),
                                   saasbo_16_best_case=medv(known + [ORACLE[k]] * len(miss)),
                                   saasbo_16_worst_case=medv(known + [0.0] * len(miss)),
                                   gpbo_all=medv([G[s]["best"][y][k] for s in sorted(G)]))
        out["campaigns"][k] = cs
    return out


def fmt(x):
    return "never" if x is None else f"{x:g}"


def main():
    A = load()
    res = dict(what=__doc__.split("\n\n")[0].strip(), orc_ref=ORC_REF, r6f_ref=R6F_REF, oracle=ORACLE, targets=T,
               labs={lab: lab_summary(A, lab) for lab in ("vertical", "conventional")})
    (HERE / "survivors.json").write_text(json.dumps(res, indent=1) + "\n")
    L = ["# SAASBO before the reruns: the finished seeds, and how far the missing ones could move it", "",
         "Made by `python out/twin6/checks/chol557/survivors.py` (in `vertical-lab/`) from ORC's saas_orc rows as fetched on "
         f"25 December (`claude/issue-557-saas-rows-20261225` at {ORC_REF[:7]}) and the conventional lab's GP-BO from round "
         f"6f (`claude/twin-round6` at {R6F_REF[:7]}). A day is the first simulated day a new alloy reached the target; "
         "*never* sorts after every day. **Paired** is the median over the seeds both planners have finished. **SAASBO, "
         "16 seeds** is the range its median over all 16 seeds can still take: the missing seeds at the best case (day 0, "
         "or the oracle's best) and the worst (never, or nothing found). Everything is simulated.", ""]
    for lab, nm in (("vertical", "Automated lab"), ("conventional", "Conventional lab")):
        S = res["labs"][lab]
        L += [f"## {nm}", "",
              f"SAASBO (0.5 h) has {len(S['saasbo_seeds'])} of 16 seeds; missing: "
              + "; ".join(f"{s} ({S['why'][str(s)]})" for s in S["saasbo_missing"]) + f". GP-BO has "
              f"{len(S['gpbo_seeds'])}. Paired: {len(S['paired'])} seeds ({', '.join(map(str, S['paired']))}).", "",
              "| Campaign | Target | SAASBO, paired | GP-BO, paired | SAASBO earlier / later / level | SAASBO, 16 seeds | GP-BO, all its seeds |",
              "|---|---|---:|---:|---:|---:|---:|"]
        for k in CAMPS:
            for tn in T:
                c = S["campaigns"][k][tn]
                L.append(f"| {NAMES[k]} | {tn} day | {fmt(c['saasbo_paired'])} | {fmt(c['gpbo_paired'])} | "
                         f"{c['saasbo_earlier']} / {c['saasbo_later']} / {c['level']} | "
                         f"{fmt(c['saasbo_16_best_case'])} to {fmt(c['saasbo_16_worst_case'])} | {fmt(c['gpbo_all'])} |")
            for y in YEARS:
                c = S["campaigns"][k][f"best_{y}"]
                L.append(f"| {NAMES[k]} | best by {y} | {c['saasbo_paired']:.3f} | {c['gpbo_paired']:.3f} | "
                         f"higher {c['saasbo_higher']} / lower {c['saasbo_lower']} | "
                         f"{c['saasbo_16_worst_case']:.3f} to {c['saasbo_16_best_case']:.3f} | {c['gpbo_all']:.3f} |")
        L.append("")
    (HERE / "survivors.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
