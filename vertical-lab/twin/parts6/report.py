"""Benchmark tables and figures from the part campaigns.

    python -m twin.parts6.report [runs.jsonl] [outdir]   # summary.json, tables.md, fig/gates.png, fig/curves.png

Reads whatever gates the runs carry: with thread 3's test matrix, the three discovery milestones (D1 print window,
D2 coupon screen, D3 first article on FT-1) and thread 3's five qualification gates (G1 feedstock accepted, G2
process locked, G3 design values in hand, G4 part qualified, G5 approved for flight or service); without it, the
four placeholder gates G1-G4. Days count from the day the money arrives. Every number is simulated.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "out" / "parts6"
OUT_X = HERE.parents[1] / "out" / "parts6-beyond"      # the next wave (issue 588)
GATE_LABEL_OLD = {"G1": "print window", "G2": "coupon allowables", "G3": "first article", "G4": "qualified"}
PLANNER_ARMS = ("pkgfn", "bofn", "gp", "conventional")
# random search (issue 592): every comparison includes it, in each lab, so it is in every table and figure; an arm with
# no runs in a file is left out of that file's figures and its table cells are blank
RANDOM_ARMS = ("random", "sobol", "random_conv")
ARMS = ("pkgfn", "bofn", "gp", "random", "sobol", "conventional", "random_conv")     # vertical lab first, then conventional
# categorical slots 1-4 of the dataviz reference palette, in fixed order (validated: CVD and normal-vision separation
# pass on white; three sit below 3:1 contrast, so every mark also has a legend and tables.md is the table view);
# random search in grays (no hue: the baseline, not a planner), told apart by marker shape as well
ARM_COL = {"pkgfn": "#257de0", "bofn": "#f47230", "gp": "#00b894", "conventional": "#f2a600",
           "random": "#4d4d4d", "sobol": "#8c8c8c", "random_conv": "#b3b3b3"}
DPM = 365.25 / 12.0          # days a month


def present(*Ss):
    """The arms with campaigns in any of the summaries, in ARMS order (a file without random search keeps its own)."""
    return [a for a in ARMS if any(a in d for S in Ss for d in S["parts"].values())]


def load(path=None):
    path = Path(path) if path else OUT / "runs" / "runs.jsonl"
    return [json.loads(x) for x in path.read_text().splitlines() if x.strip()]


def keys_of(rows):
    r = rows[0]
    keys = list(r.get("gate_keys") or GATE_LABEL_OLD)
    lab = dict(r.get("gate_labels") or GATE_LABEL_OLD)
    return keys, lab


def q(vals, p):
    """Percentile ``p`` of gate days with not-reached as +inf; None if it falls on a not-reached run."""
    v = np.array([x if x is not None else math.inf for x in vals], float)
    if not len(v):                       # a partial grid: an arm with no campaigns yet
        return None
    v.sort()
    k = (len(v) - 1) * p / 100.0
    lo, hi = int(math.floor(k)), int(math.ceil(k))
    if not np.isfinite(v[hi]):
        return None
    return float(v[lo] + (v[hi] - v[lo]) * (k - lo))


def stats(rows, keys):
    out = {}
    for g in keys:
        vals = [r["gates_d"].get(g) for r in rows]
        usd = [r["gates_usd"].get(g) for r in rows if r["gates_usd"].get(g) is not None]
        fin = [v for v in vals if v is not None]
        out[g] = dict(n=len(vals), reached=len(fin), median=q(vals, 50), p25=q(vals, 25), p75=q(vals, 75),
                      min=min(fin, default=None), max=max(fin) if fin and len(fin) == len(vals) else None,
                      usd_median=float(np.median(usd)) if usd else None, days=vals)
    return out


def median_seed(rows, keys):
    """The seed whose time to the last gate is the median (not reached counts as last); else an earlier gate."""
    for g in reversed(keys):
        vals = sorted((r["gates_d"].get(g) if r["gates_d"].get(g) is not None else math.inf, r["seed"])
                      for r in rows)
        if sum(np.isfinite(v) for v, _ in vals) * 2 >= len(vals):
            return vals[(len(vals) - 1) // 2][1], g
    return rows[0]["seed"], None


def _value_month(part):
    v = (part.extra or {}).get("value_month_usd")
    if v:
        return float(v), "thread 1: value of qualifying a month earlier (benefit a year / 12, middle case)"
    return part.volume_per_yr * part.price_usd / 12.0, "placeholder: a month of sales (volume x price / 12)"


def gates_by_part(rows):
    """{part: [thread 3 commits its campaigns ran on]}: a part rerun on a later matrix says so."""
    out = {}
    for r in rows:
        c = ((r.get("sources") or {}).get("gates") or {}).get("commit")
        out.setdefault(r["part"], set()).add(c)
    return {k: sorted(out[k], key=str) for k in sorted(out)}


def summarize(rows, src=None):
    """The benchmark's numbers. ``src``: the directory of thread 1's and thread 3's copies to value the parts with
    (default ``out/parts6/sources``; ``before-394e5fa/sources`` for the run reported at 394e5fa)."""
    from twin.parts6 import network as N
    from twin.parts6 import sources as SRC
    src0 = rows[0].get("sources") or {}
    wave = N.wave_of(rows[0]["part"])
    values_now = None
    if any((src0.get(k) or {}).get("source", "placeholder") != "placeholder" for k in ("values", "gates")):
        values_now = SRC.apply(src, wave).get("values")
    keys, lab = keys_of(rows)
    H = max(r["days"] for r in rows)
    final = keys[-1]
    S = {"horizon_days": H, "gate_keys": keys, "gate_labels": lab, "final": final,
         "qual_gate": "G4" if "G5" in keys else final, "parts": {}, "sources": src0,
         "gates_commit_by_part": gates_by_part(rows),
         "commit": sorted({r.get("tag") for r in rows if r.get("tag")}), "runs": len(rows),
         "commit_by_arm": {a: sorted({r.get("tag") for r in rows if r["arm"] == a and r.get("tag")}) for a in
                           dict.fromkeys(r["arm"] for r in rows)},
         "values_now": values_now}
    if wave != "aerospace":
        S["wave"] = wave
    for pid, part in N.PARTS.items():
        S["parts"][pid] = {}
        vm, vm_src = _value_month(part)
        for arm in ARMS:
            rr = [r for r in rows if r["part"] == pid and r["arm"] == arm]
            if not rr:
                continue
            st = stats(rr, keys)
            ms, mg = median_seed(rr, keys)
            med = lambda f: float(np.median([f(r) for r in rr]))
            S["parts"][pid][arm] = dict(
                seeds=len(rr), gates=st, median_seed=ms, median_seed_gate=mg,
                seed_days={g: {str(r["seed"]): r["gates_d"].get(g) for r in rr} for g in keys},
                spend_total_median=med(lambda r: r["spend_total"]),
                spend_qual_median=med(lambda r: r["spend_usd"].get("qual", 0.0)),
                cpu_s_median=med(lambda r: r.get("cpu_s", 0.0)),
                lots_median=med(lambda r: r["counts"]["lots"]), runs_median=med(lambda r: r["counts"]["runs"]),
                bars_median=med(lambda r: r["counts"]["bars"]),
                fa_fail_median=med(lambda r: r["counts"]["fa_fail"]),
                dv_fail_median=med(lambda r: r["counts"].get("dv_fail", 0)),
                qual_fail_median=med(lambda r: r["counts"]["qual_fail"]),
                programs_median=med(lambda r: r["counts"].get("programs", r["counts"].get("qual", 0))),
                room_d_median=med(lambda r: r["room_d"] or 0.0),
                value_month_usd=vm, value_source=vm_src)
            if wave != "aerospace":
                S["parts"][pid][arm]["own"] = own_readings(pid, rr)
        conv = S["parts"][pid].get("conventional")
        for arm, x in S["parts"][pid].items():
            for g in (S["qual_gate"], final):
                xm = x["gates"][g]["median"]
                cm = conv["gates"][g]["median"] if conv else None
                months, bound = None, False
                if xm is not None and cm is not None:
                    months = (cm - xm) / DPM
                elif xm is not None and cm is None:
                    months, bound = (H - xm) / DPM, True       # the conventional lab is later than the horizon
                x[f"months_saved_{g}"] = None if months is None else round(months, 2)
                x[f"months_saved_{g}_is_lower_bound"] = bound
                x[f"value_saved_{g}_usd"] = None if months is None else round(months * vm, 0)
    S["parts"] = {k: v for k, v in S["parts"].items() if v}      # a partial grid: only the parts that have runs
    return S


def own_readings(pid, rr):
    """The next wave's part-specific readings, per arm (issue 588)."""
    out = {}
    if pid == "E2-cooled-vane":
        out["creep_censored_median"] = float(np.median([r.get("creep_censored") or 0 for r in rr]))
    if pid == "I1-interbody-cage":
        e = [abs(r["pick_est"] - r["pick_true"]) / r["pick_true"] for r in rr if r.get("pick_est") and
             r.get("pick_true")]
        out["pick_rel_err_median"] = float(np.median(e)) if e else None
    if pid == "I3-patient-specific":
        y = [r["patient"]["yield_"] for r in rr if r.get("patient")]
        ey = [r["patient"]["expected"] for r in rr if r.get("patient")]
        out.update(patient_yield_median=float(np.median(y)) if y else None,
                   patient_expected_median=float(np.median(ey)) if ey else None, patient_seeds=len(y))
    return out


def across(S, a, g):
    """The median part's days at gate g for arm a (a part whose median seed misses counts as later than all)."""
    ms = [d[a]["gates"][g]["median"] for d in S["parts"].values() if a in d and g in d[a]["gates"]]
    return q(ms, 50) if ms else None, sum(m is not None for m in ms), len(ms)


def beside(S, A) -> str:
    """The next wave's benchmark set beside #568's six aerospace parts (PR 580's summary.json)."""
    from twin.parts6 import policies as P
    arms = present(S, A)
    L = ["## Beside #568's six aerospace parts\n",
         f"The aerospace six are PR 580's grid as committed there (`out/parts6/summary.json`: {A['runs']} campaigns, "
         f"{min(a['seeds'] for p in A['parts'].values() for a in p.values())} seeds per arm and part, thread 3's "
         "aerospace matrix); this wave's six are the grid above (" + f"{S['runs']} campaigns). Same engine, same "
         "arms, same horizon and facility; each wave's own thread 1 and thread 3 files. A cell is the median seed "
         "in bold, the 25th-75th percentile and how many seeds reached the gate.\n"]
    for g in [k for k in ("G4", "G5") if k in S["gate_keys"]]:
        L.append(f"### Days to {g} ({S['gate_labels'][g]}), twelve parts\n")
        L.append("| Wave | Part | " + " | ".join(P.ARM_LABEL[a] for a in arms) + " |")
        L.append("|---|---|" + "---|" * len(arms))
        for wave_name, X in (("aerospace", A), ("outside aerospace", S)):
            for pid, d in X["parts"].items():
                L.append(f"| {wave_name} | {pid} | " + " | ".join(cell(d[a]["gates"][g]) if a in d else ""
                                                                  for a in arms) + " |")
        L.append("")
    L.append("### The median part at every gate, both waves\n")
    keys = S["gate_keys"]
    L.append("| Arm | Wave | " + " | ".join(keys) + " |")
    L.append("|---|---|" + "---|" * len(keys))
    for a in arms:
        for wave_name, X in (("aerospace", A), ("outside aerospace", S)):
            row = [P.ARM_LABEL[a], wave_name]
            for g in keys:
                med, k, n = across(X, a, g)
                row.append(f"{med:,.0f} ({k}/{n})" if med is not None else f"not reached ({k}/{n})")
            L.append("| " + " | ".join(row) + " |")
    L.append("")
    L.append("### Seeds reaching G4 and G5, and the value of reaching them sooner\n")
    L.append("Value as in each wave's own tables: months earlier than the conventional lab at the median seed times "
             "the part's value per month (each wave's thread 1), summed over its six parts; >= where the conventional "
             "lab's median seed misses the horizon.\n")
    L.append("| Arm | Wave | seeds reaching G4 | seeds reaching G5 | value of reaching G4 sooner | value of reaching G5 "
             "sooner |")
    L.append("|---|---|---|---|---|---|")
    for a in arms:
        for wave_name, X in (("aerospace", A), ("outside aerospace", S)):
            row = [P.ARM_LABEL[a], wave_name]
            for g in ("G4", "G5"):
                sq = sum(d[a]["gates"][g]["reached"] for d in X["parts"].values() if a in d)
                tot = sum(d[a]["gates"][g]["n"] for d in X["parts"].values() if a in d)
                row.append(f"{sq}/{tot}")
            for g in ("G4", "G5"):
                vals = [d[a].get(f"value_saved_{g}_usd") for d in X["parts"].values() if a in d]
                lb = any(d[a].get(f"months_saved_{g}_is_lower_bound") for d in X["parts"].values() if a in d)
                v = [x for x in vals if x is not None]
                row.append("-" if a == "conventional" or not v else (">= " if lb else "") + money(sum(v), 1e6, "M"))
            L.append("| " + " | ".join(row) + " |")
    L.append("")
    return "\n".join(L)


def own_table(S) -> str:
    """The parts' own readings (issue 588): E2's censored rupture sets, I1's pickup estimate, I3's patient parts."""
    from twin.parts6 import policies as P
    L = ["## The parts' own nodes: what the campaigns read\n",
         "| Arm | E2: bars sets with a rupture run-out at 1,000 h (median seed) | I1: error of the lab's oxygen-pickup "
         "estimate (median seed) | I3: patient parts within the envelope after G4 (median over the seeds reaching "
         "G4; the expected share) |", "|---|---|---|---|"]
    for a in present(S):
        o = {pid: (S["parts"].get(pid, {}).get(a) or {}).get("own", {}) for pid in S["parts"]}
        e2 = o.get("E2-cooled-vane", {}).get("creep_censored_median")
        i1 = o.get("I1-interbody-cage", {}).get("pick_rel_err_median")
        i3 = o.get("I3-patient-specific", {})
        i3t = "-" if not i3.get("patient_seeds") else (f"{i3['patient_yield_median']:.0%} of {B_ENV()} "
                                                        f"({i3['patient_expected_median']:.0%} expected; "
                                                        f"{i3['patient_seeds']} seeds)")
        L.append(f"| {P.ARM_LABEL[a]} | {'-' if e2 is None else f'{e2:.0f}'} | "
                 f"{'-' if i1 is None else f'{i1:.0%}'} | {i3t} |")
    return "\n".join(L) + "\n"


def B_ENV():
    from twin.parts6 import beyond as B
    return B.ENV_PARTS


def fmt_d(x):
    return "not reached" if x is None else f"{x:,.0f}"


def band(g):
    if g["p25"] is None:
        return "not reached"
    hi = "not reached" if g["p75"] is None else f"{g['p75']:,.0f}"
    return f"{g['p25']:,.0f}-{hi}"


def cell(g):
    return f"**{fmt_d(g['median'])}** ({band(g)}; {g['reached']}/{g['n']})"


def money(x, unit=1e3, suf="k"):
    return "-" if x is None else f"${x / unit:,.{0 if unit == 1e3 else 1}f}{suf}"


RANDOM_OF = {"pkgfn": "random", "bofn": "random", "gp": "random", "sobol": "random", "conventional": "random_conv"}


def sign_p(n_plus, n_minus):
    """Two-sided exact sign test, ties dropped."""
    n = n_plus + n_minus
    if not n:
        return 1.0
    k = min(n_plus, n_minus)
    return min(1.0, 2.0 * sum(math.comb(n, i) for i in range(k + 1)) / 2.0 ** n)


def against_random(S, pid, a, g):
    """Arm ``a`` against random search in its own lab on part ``pid``, gate ``g``, seed by seed: the days random search
    took less the arm's (positive: the arm was sooner; a seed past the horizon counted at the horizon, so a difference
    with one is a bound), how many seeds were sooner and later (within half a day: level), and the sign test's p."""
    d = S["parts"][pid]
    ra = RANDOM_OF.get(a)
    if a not in d or ra not in d or "seed_days" not in d[a] or "seed_days" not in d[ra]:
        return None
    H = S["horizon_days"]
    xa, xr = d[a]["seed_days"][g], d[ra]["seed_days"][g]
    seeds = sorted(set(xa) & set(xr), key=int)
    if not seeds:
        return None
    diff = [(H if xr[s] is None else xr[s]) - (H if xa[s] is None else xa[s]) for s in seeds]
    plus, minus = sum(x > 0.5 for x in diff), sum(x < -0.5 for x in diff)
    return dict(n=len(seeds), sooner=plus, later=minus, level=len(seeds) - plus - minus,
                median=float(np.median(diff)), p=sign_p(plus, minus))


def verdict(c):
    if c is None:
        return ""
    if c["p"] < 0.05:
        return "sooner" if c["sooner"] > c["later"] else "later"
    return "no clear difference"


def vs_random(S):
    """Every arm against random search in its own lab, seed by seed (issue 592)."""
    from twin.parts6 import policies as P
    arms = [a for a in present(S) if a in RANDOM_OF and RANDOM_OF[a] in present(S)]
    if not arms:
        return []
    keys, lab = S["gate_keys"], S["gate_labels"]
    gs = [g for g in (S["qual_gate"], S["final"]) if g in keys]
    gs = list(dict.fromkeys(gs))
    L = ["## Against random search, seed by seed\n",
         "Each arm against random search in the same lab: the vertical lab's arms against random search there, the "
         "conventional lab's metallurgist against random search in the conventional lab. Seed s of every arm shares "
         "the seed's random numbers (the facility's ready day, the truth's draws), so the arms are paired by seed. A "
         "cell is the median over the seeds of the days random search took less the arm's (positive: the arm was "
         "sooner; a seed past the horizon counts at the horizon, so a difference with one is a bound), how many seeds "
         "the arm was sooner and later, and the two-sided sign test's p (ties dropped). Random search's own row is in "
         "the tables above. The model-based arms (pKGFN, BOFN, standard GP) are provisional: the twin's acquisition "
         "search was weak (byu-vcl issue 591).\n"]
    for g in gs:
        L.append(f"### Days to {g} ({lab[g]}) against random search\n")
        L.append("| Part | " + " | ".join(P.ARM_LABEL[a] for a in arms) + " |")
        L.append("|---|" + "---|" * len(arms))
        for pid in S["parts"]:
            cells = []
            for a in arms:
                c = against_random(S, pid, a, g)
                cells.append("" if c is None else f"**{c['median']:+,.0f}** ({c['sooner']} sooner, {c['later']} later; "
                             f"p {c['p']:.2g})")
            L.append(f"| {pid} | " + " | ".join(cells) + " |")
        row = []
        for a in arms:
            v = [verdict(against_random(S, pid, a, g)) for pid in S["parts"]]
            row.append(f"sooner on {v.count('sooner')}, later on {v.count('later')}, no clear difference on "
                       f"{v.count('no clear difference')}")
        L.append("| parts where the arm was sooner or later than random search (p < 0.05) | " + " | ".join(row) + " |")
        L.append("")
    return L


def tables(S) -> str:
    from twin.parts6 import network as N
    from twin.parts6 import policies as P
    H, keys, lab, final, qg = S["horizon_days"], S["gate_keys"], S["gate_labels"], S["final"], S["qual_gate"]
    arms = present(S)
    seeds = min(a["seeds"] for p in S["parts"].values() for a in p.values())
    L = [f"Every number here is simulated. {S['runs']} campaigns: {seeds} seeds per arm and part, a "
         f"{H:,}-day horizon (five years), no stopping rule. Days count from the day the money arrives; the "
         "vertical lab's facility is ready between day 60 and day 100 (drawn per seed). A cell is the median seed "
         "in bold, then the 25th-75th percentile across seeds and how many seeds reached the gate; \"not "
         "reached\" means later than the horizon. Gates: " +
         "; ".join(f"{k} {lab[k]}" for k in keys) + ".\n"]
    src = dict(S.get("sources") or {})
    if S.get("values_now"):                    # values are read at report time (the runs do not depend on them)
        src["values"] = S["values_now"]
    by_part = S.get("gates_commit_by_part") or {}
    mixed = len({c for cs in by_part.values() for c in cs}) > 1
    for k, name in (("values", "Values"), ("gates", "Gates")):
        s = src.get(k) or {}
        if s.get("source", "placeholder") == "placeholder":
            L.append(f"{name}: placeholders (labeled PH1/PH3 in network.py).")
        elif k == "gates" and mixed:                # a part rerun on a later matrix than the rest
            per = {}
            for pid, cs in by_part.items():
                per.setdefault(", ".join(str(c)[:7] for c in cs), []).append(pid)
            L.append(f"{name}: {s.get('source')} (branch `{s.get('branch')}`, issue {s.get('issue')}), at the DAL "
                     "commit each part's campaigns ran on: " +
                     "; ".join(f"{c} for {', '.join(ps)}" for c, ps in sorted(per.items(), key=lambda kv: len(kv[1]))) +
                     " (`runs/runs.jsonl` records it run by run; `sources/sources.json` says what differs).")
        else:
            L.append(f"{name}: {s.get('source')} at DAL commit {str(s.get('commit'))[:7]} (branch "
                     f"`{s.get('branch')}`, issue {s.get('issue')}).")
    cba = S.get("commit_by_arm") or {}
    if S.get("wave") and len({c for cs in cba.values() for c in cs}) > 1:   # an arm rerun on a later commit
        per = {}
        for a in arms:
            if cba.get(a):
                per.setdefault(", ".join(cba[a]), []).append(P.ARM_LABEL[a].replace(" (vertical lab)", ""))
        L.append("Code: the campaigns ran at " + "; ".join(f"`{c}` for {', '.join(v)}" for c, v in per.items()) +
                 ". `runs/runs.jsonl` records each run's commit.")
    L.append("")
    for g in ([qg, final] if qg != final else [final]):
        L.append(f"## Benchmark: days to {g} ({lab[g]}) by part and arm\n")
        L.append("| Part | " + " | ".join(P.ARM_LABEL[a] for a in arms) + " |")
        L.append("|---|" + "---|" * len(arms))
        for pid, d in S["parts"].items():
            L.append(f"| {pid} | " + " | ".join(cell(d[a]["gates"][g]) if a in d else "" for a in arms) + " |")
        L.append("")
    L.append("## Benchmark across arms: the median part at every gate\n")
    L.append("Each cell is the median over the six parts of each part's median-seed days, with a part whose median "
             "seed misses the horizon counted as later than every other (so a row never goes backward), then how "
             "many parts' median seeds reached the gate.\n")
    L.append("| Arm | " + " | ".join(f"{k} {lab[k]}" for k in keys) + " |")
    L.append("|---|" + "---|" * len(keys))
    for a in arms:
        row = [P.ARM_LABEL[a]]
        for g in keys:
            ms = [d[a]["gates"][g]["median"] for d in S["parts"].values() if a in d]
            med = q(ms, 50)
            k = sum(m is not None for m in ms)
            row.append(f"{med:,.0f} ({k}/{len(ms)})" if med is not None else f"not reached ({k}/{len(ms)})")
        L.append("| " + " | ".join(row) + " |")
    L.append("")
    L += vs_random(S)
    L.append("\n## What the speed is worth\n")
    L.append(f"Speed-up: the conventional lab's median days over the arm's, geometric mean over the parts where both "
             f"reached the gate. Value: months earlier than the conventional lab at the median seed times the part's "
             f"value per month, summed over parts; where the conventional lab's median seed misses the horizon the "
             f"months are counted to day {H:,} only (a lower bound, marked >=).\n")
    gs = (qg, final) if qg != final else (final,)
    L.append("| Arm | " + " | ".join(f"seeds reaching {g}" for g in gs) + " | " +
             " | ".join(f"speed-up to {g}" for g in gs) + " | " +
             " | ".join(f"value of reaching {g} sooner" for g in gs) +
             f" | spend to {final} (median part) | qualification programs, all five years (median part) |")
    L.append("|---|" + "---|" * (3 * len(gs) + 2))
    for a in arms:
        row = [P.ARM_LABEL[a]]
        for g in gs:
            sq = sum(d[a]["gates"][g]["reached"] for d in S["parts"].values() if a in d)
            tot = sum(d[a]["gates"][g]["n"] for d in S["parts"].values() if a in d)
            row.append(f"{sq}/{tot}")
        for g in gs:
            r = []
            for d in S["parts"].values():
                if a in d and "conventional" in d:
                    x, c = d[a]["gates"][g]["median"], d["conventional"]["gates"][g]["median"]
                    if x is not None and c is not None and x > 0:
                        r.append(c / x)
            row.append(f"{math.exp(np.mean(np.log(r))):.2f}x (n={len(r)})" if r and a != "conventional" else "-")
        for g in gs:
            vals = [d[a].get(f"value_saved_{g}_usd") for d in S["parts"].values() if a in d]
            lb = any(d[a].get(f"months_saved_{g}_is_lower_bound") for d in S["parts"].values() if a in d)
            v = [x for x in vals if x is not None]
            row.append("-" if a == "conventional" or not v else (">= " if lb else "") + money(sum(v), 1e6, "M"))
        us = [d[a]["gates"][final]["usd_median"] for d in S["parts"].values() if a in d and
              d[a]["gates"][final]["usd_median"] is not None]
        uq = [d[a]["spend_qual_median"] for d in S["parts"].values() if a in d]
        row.append(money(np.median(us)) if us else "-")
        row.append(money(np.median(uq)) if uq else "-")
        L.append("| " + " | ".join(row) + " |")
    L.append("")
    for pid, d in S["parts"].items():
        part = N.PARTS[pid]
        any_x = next(iter(d.values()))
        L.append(f"## {pid}: {part.name} ({part.material})\n")
        e = part.extra or {}
        L.append(f"Value: {money(any_x['value_month_usd'])} a month earlier ({any_x['value_source']}); "
                 f"{part.volume_per_yr:,.0f} a year at {money(part.price_usd)} each"
                 + (f" ({e.get('unit_counted')})" if e.get("unit_counted") else "") + f". FT-1 piece: "
                 f"{part.ft1_piece}.\n")
        if e.get("qual_rows"):
            rows = e["qual_rows"]
            L.append(f"Qualification program (thread 3): {len(rows)} rows, ${sum(r['clo'] for r in rows) / 1e3:,.0f}k-"
                     f"${sum(r['chi'] for r in rows) / 1e3:,.0f}k; {e.get('q_lots')} powder lot(s) for G1; design "
                     f"values from {e.get('dv_specimens')} specimens.\n")
        L.append("| Arm | " + " | ".join(f"{k} {lab[k]}" for k in keys) + f" | spend to {final} (median) | "
                 "first articles / design values / qualifications failed (median) | months sooner than "
                 f"conventional, {final} | median seed |")
        L.append("|---|" + "---|" * (len(keys) + 4))
        for a in arms:
            if a not in d:
                continue
            x = d[a]
            ms = x.get(f"months_saved_{final}")
            msx = "-" if a == "conventional" or ms is None else \
                (">= " if x.get(f"months_saved_{final}_is_lower_bound") else "") + f"{ms:,.1f}"
            L.append(f"| {P.ARM_LABEL[a]} | " + " | ".join(cell(x["gates"][g]) for g in keys) +
                     f" | {money(x['gates'][final]['usd_median'])} | {x['fa_fail_median']:.0f} / "
                     f"{x['dv_fail_median']:.0f} / {x['qual_fail_median']:.0f} | {msx} | {x['median_seed']} "
                     f"({x['median_seed_gate']}) |")
        L.append("")
    return "\n".join(L)


def _style(ax):
    ax.grid(axis="x", color="#e6e6e6", lw=0.6)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    ax.spines["bottom"].set_color("#999999")
    ax.tick_params(colors="#666666", labelsize=8)


def fig_gates(S, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from twin.parts6 import policies as P
    H, keys, lab = S["horizon_days"], S["gate_keys"], S["gate_labels"]
    fig, axs = plt.subplots(3, 2, figsize=(15, 13), sharex=True)
    arms = [a for a in ARMS if any(a in d for d in S["parts"].values())]
    step = min(0.17, 0.84 / max(len(arms) - 1, 1))
    off = {a: (i - (len(arms) - 1) / 2) * step for i, a in enumerate(arms)}
    for ax, (pid, d) in zip(axs.ravel(), S["parts"].items()):
        for j, g in enumerate(keys):
            y0 = len(keys) - 1 - j
            if j % 2 == 0:
                ax.axhspan(y0 - 0.45, y0 + 0.45, color="#f6f6f6", lw=0, zorder=0)
            for a in arms:
                if a not in d:
                    continue
                gg = d[a]["gates"][g]
                y = y0 - off[a]
                c = ARM_COL[a]
                lo = gg["p25"]
                hi = gg["p75"] if gg["p75"] is not None else H
                if lo is not None:
                    ax.plot([lo, hi], [y, y], color=c, lw=2.0, solid_capstyle="round", zorder=2)
                if gg["median"] is not None:
                    ax.plot(gg["median"], y, ARM_MK[a], color=c, ms=6.5, mec="white", mew=1.2, zorder=3)
                else:
                    ax.plot(H + 25, y, ">", color=c, ms=5.5, mfc="white", mew=1.2, zorder=3)
        ax.set_yticks(range(len(keys)))
        ax.set_yticklabels([f"{k} {lab[k]}" for k in reversed(keys)], fontsize=8.5, color="#191919")
        ax.set_ylim(-0.6, len(keys) - 0.4)
        ax.set_xlim(0, H + 60)
        ax.axvspan(60, 100, color="#666666", alpha=0.12, lw=0, zorder=0)
        ax.axvline(H, color="#999999", lw=0.8, ls=":")
        ax.set_title(pid, fontsize=11, fontweight="bold", loc="left", color="#191919")
        _style(ax)
    for ax in axs[-1]:
        ax.set_xlabel("days from the day the money arrives", color="#666666")
    hs = [plt.Line2D([], [], color=ARM_COL[a], marker=ARM_MK[a], lw=2, mec="white", label=P.ARM_LABEL[a])
          for a in arms]
    hs.append(plt.Line2D([], [], color="#666666", marker=">", lw=0, mfc="white", label="median seed past the horizon"))
    hs.append(plt.Rectangle((0, 0), 1, 1, color="#666666", alpha=0.2, label="facility ready (day 60-100)"))
    fig.legend(handles=hs, loc="lower center", ncol=5 if len(arms) > 4 else 6, fontsize=9.5, frameon=False)
    fig.suptitle(f"Simulated: calendar days to each gate, six parts"
                 + (" outside aerospace" if S.get("wave") else "") + f", {S['runs']} campaigns (dot: median seed; "
                 f"line: 25th-75th percentile; {H:,}-day horizon)", fontsize=12.5, fontweight="bold",
                 color="#191919")
    fig.tight_layout(rect=(0, 0.05 if len(arms) > 4 else 0.035, 1, 0.97))
    fig.savefig(path, dpi=110)
    plt.close(fig)


ARM_MK = {"pkgfn": "o", "bofn": "s", "gp": "D", "conventional": "^",     # shape: identity beyond color
          "random": "v", "sobol": "P", "random_conv": "X"}


def fig_beside(S, A, path):
    """The next wave beside #568's six: days to G4 and to G5 for all twelve parts and four arms (dot: median seed;
    line: 25th-75th percentile; a hollow arrow: the median seed past the horizon). Shape and color both carry the arm;
    tables.md is the table view."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from twin.parts6 import policies as P
    H = S["horizon_days"]
    waves = [("aerospace (#568, PR 580)", A), ("outside aerospace (this run)", S)]
    parts = [(w, pid, X["parts"][pid]) for w, X in waves for pid in X["parts"]]
    gs = [g for g in ("G4", "G5") if g in S["gate_keys"]]
    arms = [a for a in ARMS if any(a in d for _, _, d in parts)]
    fig, axs = plt.subplots(1, len(gs), figsize=(8.2 * len(gs), 10.5 if len(arms) <= 4 else 13.5), sharey=True)
    axs = np.atleast_1d(axs)
    step = min(0.19, 0.86 / max(len(arms) - 1, 1))
    off = {a: (i - (len(arms) - 1) / 2) * step for i, a in enumerate(arms)}
    n = len(parts)
    for ax, g in zip(axs, gs):
        for i, (w, pid, d) in enumerate(parts):
            y0 = n - 1 - i + (0.9 if i < 6 else 0.0)
            if i % 2 == 0:
                ax.axhspan(y0 - 0.47, y0 + 0.47, color="#f6f6f6", lw=0, zorder=0)
            for a in arms:
                if a not in d:
                    continue
                gg = d[a]["gates"][g]
                y = y0 - off[a]
                c = ARM_COL[a]
                lo = gg["p25"]
                hi = gg["p75"] if gg["p75"] is not None else H
                if lo is not None:
                    ax.plot([lo, hi], [y, y], color=c, lw=2.0, solid_capstyle="round", zorder=2)
                if gg["median"] is not None:
                    ax.plot(gg["median"], y, ARM_MK[a], color=c, ms=7, mec="white", mew=1.2, zorder=3)
                else:
                    ax.plot(H + 30, y, ">", color=c, ms=6, mfc="white", mew=1.3, zorder=3)
        ax.axhline(n - 6 - 0.5 + 0.45, color="#999999", lw=0.8)
        ax.set_xlim(0, H + 70)
        ax.axvspan(60, 100, color="#666666", alpha=0.12, lw=0, zorder=0)
        ax.axvline(H, color="#999999", lw=0.8, ls=":")
        ax.set_title(f"days to {g} ({S['gate_labels'][g]})", fontsize=11.5, fontweight="bold", loc="left",
                     color="#191919")
        ax.set_xlabel("days from the day the money arrives", color="#666666")
        _style(ax)
    ys = [n - 1 - i + (0.9 if i < 6 else 0.0) for i in range(n)]
    axs[0].set_yticks(ys)
    axs[0].set_yticklabels([pid for _, pid, _ in parts], fontsize=9, color="#191919")
    axs[0].set_ylim(-0.7, n + 0.6)
    for k, (w, _) in enumerate(waves):
        axs[0].text(-0.02, (n + 0.45) if k == 0 else (n - 6 - 0.08), w, transform=axs[0].get_yaxis_transform(),
                    ha="right", va="bottom" if k == 0 else "top", fontsize=9.5, fontweight="bold", color="#455a64")
    hs = [plt.Line2D([], [], color=ARM_COL[a], marker=ARM_MK[a], lw=2, mec="white", ms=7, label=P.ARM_LABEL[a])
          for a in arms]
    hs.append(plt.Line2D([], [], color="#666666", marker=">", lw=0, mfc="white", label="median seed past the horizon"))
    hs.append(plt.Rectangle((0, 0), 1, 1, color="#666666", alpha=0.2, label="facility ready (day 60-100)"))
    fig.legend(handles=hs, loc="lower center", ncol=3, fontsize=9.5, frameon=False)
    seeds_a = min(a["seeds"] for p in A["parts"].values() for a in p.values())
    seeds_s = min(a["seeds"] for p in S["parts"].values() for a in p.values())
    fig.suptitle(f"Simulated: twelve parts on one engine, {seeds_a} seeds a cell (aerospace) and {seeds_s} (outside "
                 f"aerospace); dot: median seed, line: 25th-75th percentile, {H:,}-day horizon", fontsize=12,
                 fontweight="bold", color="#191919")
    fig.tight_layout(rect=(0.04, 0.07, 1, 0.96))
    fig.savefig(path, dpi=105)
    plt.close(fig)


def fig_curves(rows, S, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from twin.parts6 import policies as P
    H = S["horizon_days"]
    grid = np.arange(0, H + 1, 5.0)
    fig, axs = plt.subplots(2, 3, figsize=(15, 8), sharex=True)
    for ax, pid in zip(axs.ravel(), S["parts"]):
        for a in ARMS:
            rr = [r for r in rows if r["part"] == pid and r["arm"] == a]
            if not rr:
                continue
            M = np.full((len(rr), len(grid)), -1.0)
            for i, r in enumerate(rr):
                b = r["best"]
                if not b:
                    continue
                dd = np.array([x[0] for x in b])
                mm = np.array([x[1] for x in b])
                idx = np.searchsorted(dd, grid, side="right") - 1
                M[i] = np.where(idx >= 0, mm[np.maximum(idx, 0)], -1.0)
            med = np.median(M, axis=0)
            lo, hi = np.percentile(M, 25, axis=0), np.percentile(M, 75, axis=0)
            ax.plot(grid, med, color=ARM_COL[a], lw=2.0, label=P.ARM_LABEL[a])
            ax.fill_between(grid, lo, hi, color=ARM_COL[a], alpha=0.12, lw=0)
        ax.axhline(0, color="#666666", lw=0.8, ls="--")
        ax.set_ylim(-0.6, 0.35)
        ax.set_title(pid, fontsize=11, fontweight="bold", loc="left", color="#191919")
        _style(ax)
        ax.grid(axis="y", color="#eeeeee", lw=0.6)
    for ax in axs[-1]:
        ax.set_xlabel("days", color="#666666")
    for ax in axs[:, 0]:
        ax.set_ylabel("best measured coupon margin\n(the screen passes above 0)", color="#666666")
    axs[0, 0].legend(fontsize=8.5, frameon=False, loc="lower right")
    fig.suptitle("Simulated: best measured coupon margin so far (median seed, 25th-75th percentile band)",
                 fontsize=12, fontweight="bold", color="#191919")
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(path, dpi=105)
    plt.close(fig)


def main(argv=None):
    argv = argv or []
    rows = load(argv[0] if argv else None)
    out = Path(argv[1]) if len(argv) > 1 else OUT
    src = argv[2] if len(argv) > 2 else None                  # thread 1's and 3's copies to value the parts with
    S = summarize(rows, src)
    (out / "fig").mkdir(parents=True, exist_ok=True)
    (out / "summary.json").write_text(json.dumps(S, indent=1))
    if S.get("wave"):                                          # the next wave: beside the aerospace six, own nodes
        A = json.loads((OUT / "summary.json").read_text())
        (out / "tables.md").write_text("# Six parts outside aerospace on the twin: benchmark tables\n\n" + tables(S)
                                       + "\n" + beside(S, A) + "\n" + own_table(S))
        (out / "fig").mkdir(parents=True, exist_ok=True)
        fig_beside(S, A, out / "fig" / "beside_aerospace.png")
    else:
        (out / "tables.md").write_text("# Six parts on the twin: benchmark tables\n\n" + tables(S) + "\n")
    fig_gates(S, out / "fig" / "gates.png")
    fig_curves(rows, S, out / "fig" / "curves.png")
    print("wrote", out / "summary.json", out / "tables.md", out / "fig" / "gates.png", out / "fig" / "curves.png")


if __name__ == "__main__":
    main(sys.argv[1:])
