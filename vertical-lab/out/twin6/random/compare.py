"""Random search beside every planner of the twin's current comparisons (issue 592): round 6g's and the SAAS one.

    python out/twin6/random/compare.py [--saas-ref COMMIT]   # from vertical-lab: compare.md, compare.json, fig/*.png

Rows: everything in out/twin6/runs (as ``checks/r6g/table6g.py`` reads it, with its targets and its readers, so the
numbers are the round 6g table's), plus the SAAS comparison's rows from BYU's supercomputer, which are on the branch
``claude/issue-557-saas-rows-20261225`` only: read with ``git show`` at ``--saas-ref`` (default 37417f9, the commit
``out/twin6/saas/compare_orc.md`` there was made from), out/twin6/runs/saas.slice-saas_orc-{1..6}.jsonl.

**Which rows each comparison uses.** Round 6g's comparison: its engine (r6g), generous stock, five years, both labs:
random search (``random6``), Sobol (``sobol6``), random search with the old sampler (``random6_old``), the conventional
planner (``expert``), BOFN and pKGFN with round 6g's switches (the automated lab's from ``r6g_arms_orc``, uncapped, or
``r6g_arms_cap``, capped, whichever has rows; neither had finished on 25 December), and for context the heuristic and
funnel (tier 1b, round 6c's engine: round 6g's switches leave them as they were) and the conventional lab's GP-BO
(round 6f). The SAAS comparison: SAASBO and GP-BO as ``compare_orc.py`` reads them (ORC, twin tree 8a547b5; the
conventional lab's GP-BO from round 6f on Actions), beside the same random-search rows: on the SAAS comparison's
engine (round 6c's switches, round 6g's off) a random arm's rows are round 6g's, which ``rand6c`` checks on seeds 0 and
1 (checks/stream_identity.md), so the 16 seeds of ``rand6g`` serve both. Each SAAS table keeps the seeds all three
arms have, as compare_orc.py keeps the seeds its two have. The random arms run the HPC stream at 1x, the planners at
64x; random search does not read the stream, but its campaigns at 64x part from those at 1x (on seed 0, day 676 in the
conventional lab and day 374 in the automated lab) because the stream shares the lab's id counter
(checks/stream_divergence.md), so the random rows are another sample of the same random search.

**Measures** (per campaign, per seed, the first five years): the first day a new alloy reaches T1, T2, T3 (round 6g's
targets, twin/like6.py) and W5 (within 5 % of the oracle's best); the best new alloy by years two, three and five; the
new alloys tested by year five and the share of them that passed the campaign's feasibility rule. Medians over seeds, a seed that never reaches a target counted as later than any that
did ("never" when half or more don't). **Against random search, paired by seed** (seed s of every arm draws the same
market, breakdowns and measurement noise streams): for each planner, the seeds both have, how many are better, worse or
level, the median of the paired differences (days to a target: a seed that never reaches it counted at the horizon,
1,826 days, so the difference is a bound), and the two-sided sign test's p (ties dropped). A planner "beats random
search" on a measure when it is better in more seeds and p < 0.05; "loses to it" when worse and p < 0.05; otherwise
"no clear difference".

**Provisional.** The model-based planners here (BOFN, pKGFN, GP-BO, SAASBO) scored a random candidate list instead of
optimizing their acquisition function (issue 591), so their rows are labeled provisional: a better acquisition search
may move them. Everything is simulated.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VL = HERE.parents[2]
_spec = importlib.util.spec_from_file_location("table6g", VL / "out" / "twin6" / "checks" / "r6g" / "table6g.py")
T6 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(T6)

CAMPS = T6.CAMPS
NAMES = {"flaime_al": "aluminum", "onr_cu": "copper"}
LABS = {"vertical": "automated lab", "conventional": "conventional lab"}
TARGETS = T6.TARGETS
YEARS = T6.YEARS
H5 = 1826
SAAS_REF = "37417f92"
SAAS_FILES = [f"vertical-lab/out/twin6/runs/saas.slice-saas_orc-{k}.jsonl" for k in range(1, 7)]
PROVISIONAL = {"bofn3", "pkgfn3", "gpbo", "saasbo"}
LABEL = {"random6": "random search", "sobol6": "Sobol", "random6_old": "random search, old sampler",
         "expert": "conventional planner", "bofn3": "BOFN", "pkgfn3": "pKGFN", "fast": "heuristic / funnel",
         "gpbo": "GP-BO", "saasbo": "SAASBO"}
RANDOM = "random6"


# ------------------------------------------------------------------------------------------------- rows
def load_saas(ref):
    out = []
    for p in SAAS_FILES:
        r = subprocess.run(["git", "show", f"{ref}:{p}"], cwd=VL, capture_output=True, text=True)
        if r.returncode:
            continue
        for ln in r.stdout.splitlines():
            if ln.strip():
                x = json.loads(ln)
                if "campaigns" in x and "cfg" in x:
                    x["_src"] = f"ORC, {p.split('/')[-1]} at {ref[:7]}"
                    out.append(x)
    return out


def seeds_of(rows, eng, lab, pol, extra="", days=H5, stock="generous"):
    """{seed: row} of one arm in table6g's grouping (``arm_of``)."""
    return dict(rows.get((eng, lab, "parallel" if lab == "vertical" else "external", pol, stock, days, extra), {}))


def comparisons(rows, saas_rows):
    """The arms of each comparison: [(comparison, lab, key, label, provisional, {seed: row}, source)]."""
    out = []
    for lab in ("vertical", "conventional"):
        arms = []
        for pol in ("random6", "sobol6", "random6_old"):
            arms.append((pol, LABEL[pol], False, seeds_of(rows, "r6g", lab, pol), "rand6g (this PR)"))
        arms.append(("expert", LABEL["expert"], False, seeds_of(rows, "r6g", lab, "expert"), "r6g_arms"))
        for pol in ("bofn3", "pkgfn3"):
            s, src = seeds_of(rows, "r6g", lab, pol), "r6g_arms"
            if lab == "vertical" and not s:
                s, src = seeds_of(rows, "r6g", lab, pol, "no6c-uncap"), "r6g_arms_cap (capped GPs)"
            arms.append((pol, LABEL[pol], True, s, src))
        arms.append(("fast", "heuristic / funnel", False, seeds_of(rows, "r6c", lab, "fast"), "tier 1b (round 6c)"))
        if lab == "conventional":
            arms.append(("gpbo", "GP-BO", True, seeds_of(rows, "r6c", lab, "gpbo"), "round 6f (Actions)"))
        out += [("round 6g", lab) + a for a in arms]
    # the SAAS comparison
    by = {}
    for r in saas_rows:
        c = r["cfg"]
        if int(r.get("days_run") or c["days"]) != H5 or c["policy"] not in ("gpbo", "saasbo"):
            continue
        sm = ((r.get("r6") or {}).get("r6c") or {}).get("r6f", {}).get("saas_max_h")
        if c["policy"] == "saasbo" and sm not in (None, 0.5):
            continue
        by.setdefault((c["lab"], c["policy"]), {})[c["seed"]] = r
    for lab in ("vertical", "conventional"):      # on the seeds all three have, as compare_orc.py pairs its two
        rnd = seeds_of(rows, "r6g", lab, "random6")
        sb = by.get((lab, "saasbo"), {})
        g = by.get((lab, "gpbo"), {})
        src = f"ORC at {SAAS_REF[:7]}"
        if not g and lab == "conventional":
            g, src = seeds_of(rows, "r6c", lab, "gpbo"), "round 6f (Actions)"
        common = set(rnd) & set(sb) & set(g)
        keep = lambda d: {s: r for s, r in d.items() if s in common}  # noqa: E731
        out.append(("SAAS", lab, "random6", LABEL["random6"], False, keep(rnd), "rand6g (this PR)"))
        out.append(("SAAS", lab, "saasbo", "SAASBO", True, keep(sb), f"ORC at {SAAS_REF[:7]}"))
        out.append(("SAAS", lab, "gpbo", "GP-BO", True, keep(g), src))
    return out


# ------------------------------------------------------------------------------------------------- measures
def per_seed(r, k):
    curve = r["campaigns"][k]["curve_new"]
    d = {tn: T6.hit(curve, T6.T[tn][k]) for tn in TARGETS}
    d = {tn: (None if (x is None or x > H5) else x) for tn, x in d.items()}
    for y in YEARS:
        d[f"best{y}"] = T6.best_by(r, k, y)
    d["alloys5"] = sum(1 for t in T6.first_tests(r, k) if t <= H5)
    d["feasible5"] = feasible_share(r, k)
    return d


def tested_by_design(r, k, day=H5):
    """{design: [its tests by ``day``]}, new alloys only (a reference alloy's tests left out)."""
    by = {}
    for x in r["campaigns"][k]["demonstrated"]:
        if not x.get("ref") and x["t_h"] / 24.0 <= day:
            by.setdefault(x["design"], []).append(x)
    return by


def feasible_share(r, k, day=H5):
    """The share of the new alloys tested by ``day`` with a test that passed the campaign's feasibility rule
    (twin/campaign.py; an alloy that fails it scores 0): aluminum, a part at least 99.5 % dense, crack-free, and a
    mineral-supply burden at most a tenth of the reference alloy's; copper, at least 99 % dense and crack-free."""
    by = tested_by_design(r, k, day)
    return sum(any(x.get("feasible") for x in xs) for xs in by.values()) / len(by) if by else None


def med_days(xs):
    v = sorted(x for x in xs if x is not None) + [math.inf] * sum(1 for x in xs if x is None)
    if not v:
        return None
    n = len(v)
    m = v[(n - 1) // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2.0
    return None if math.isinf(m) else m


def quant(xs, p):
    v = sorted(xs)
    if not v:
        return None
    i = min(len(v) - 1, max(0, int(round(p * (len(v) - 1)))))
    return v[i]


def median(xs):
    v = sorted(xs)
    if not v:
        return None
    n = len(v)
    return v[(n - 1) // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2.0


def summary(seeds, k):
    P = {s: per_seed(r, k) for s, r in seeds.items()}
    out = dict(n=len(P), seeds=sorted(P))
    for tn in TARGETS:
        xs = [p[tn] for p in P.values()]
        out[tn] = dict(median=med_days(xs), n_hit=sum(x is not None for x in xs),
                       q25=T6.q_censored(xs, 0.25), q75=T6.q_censored(xs, 0.75))
    for y in YEARS:
        b = [p[f"best{y}"] for p in P.values()]
        out[f"best{y}"] = dict(median=median(b), q25=quant(b, 0.25), q75=quant(b, 0.75))
    out["alloys5"] = median([p["alloys5"] for p in P.values()])
    out["feasible5"] = median([p["feasible5"] for p in P.values() if p["feasible5"] is not None])
    return out, P


def sign_p(n_plus, n_minus):
    """Two-sided exact sign test (ties dropped)."""
    n = n_plus + n_minus
    if n == 0:
        return 1.0
    k = min(n_plus, n_minus)
    tail = sum(math.comb(n, i) for i in range(0, k + 1)) / 2.0 ** n
    return min(1.0, 2.0 * tail)


def paired(Pa, Pr):
    """Planner a against random search, seed by seed: for days, positive = a earlier; for best, positive = a higher."""
    common = sorted(set(Pa) & set(Pr))
    out = dict(seeds=common, n=len(common))
    for tn in TARGETS:
        diffs, plus, minus, level = [], 0, 0, 0
        for s in common:
            a, r = Pa[s][tn], Pr[s][tn]
            if a is None and r is None:
                level += 1
                diffs.append(0.0)
                continue
            aa = H5 if a is None else a
            rr = H5 if r is None else r
            d = rr - aa
            diffs.append(d)
            if abs(d) < 0.5:
                level += 1
            elif d > 0:
                plus += 1
            else:
                minus += 1
        out[tn] = dict(earlier=plus, later=minus, level=level, median_days_earlier=median(diffs),
                       p=sign_p(plus, minus))
    for y in YEARS:
        diffs, plus, minus, level = [], 0, 0, 0
        for s in common:
            d = Pa[s][f"best{y}"] - Pr[s][f"best{y}"]
            diffs.append(d)
            if abs(d) < 5e-4:
                level += 1
            elif d > 0:
                plus += 1
            else:
                minus += 1
        out[f"best{y}"] = dict(higher=plus, lower=minus, level=level, median_gain=median(diffs),
                               p=sign_p(plus, minus))
    return out


def verdict(c, up, down):
    if c["p"] < 0.05 and c[up] > c[down]:
        return "beats random"
    if c["p"] < 0.05 and c[down] > c[up]:
        return "loses to random"
    return "no clear difference"


# ------------------------------------------------------------------------------------------------- tables
def fd(x):
    return "never" if x is None else f"{x:,.0f}"


def fu(x):
    return "" if x is None else f"{x:.3f}"


def table_arms(rows_):
    L = ["| Planner | Rows | Seeds | T1 day | T2 day | T3 day (IQR; reached) | W5 day (reached) | Best y2 / y3 / y5 "
         "(y5 IQR) | New alloys by y5 | Feasible share |", "|---|---|---|---|---|---|---|---|---|---|"]
    for lab_, key, label, prov, S, src in rows_:
        if not S["n"]:
            L.append(f"| {label}{' (provisional)' if prov else ''} | {src} | 0 | | | | | not run yet | | |")
            continue
        fs = "" if S.get("feasible5") is None else f"{100 * S['feasible5']:.0f} %"
        t3 = S["T3"]
        iqr = f"{fd(t3['q25'])}-{fd(t3['q75'])}; " if t3["n_hit"] else ""
        b5 = S["best1826"]
        L.append(f"| {'**' if key == RANDOM else ''}{label}{'**' if key == RANDOM else ''}"
                 f"{' (provisional)' if prov else ''} | {src} | {S['n']} | {fd(S['T1']['median'])} | "
                 f"{fd(S['T2']['median'])} | {fd(t3['median'])} ({iqr}{t3['n_hit']}/{S['n']}) | "
                 f"{fd(S['W5']['median'])} ({S['W5']['n_hit']}/{S['n']}) | "
                 f"{fu(S['best730']['median'])} / {fu(S['best1096']['median'])} / {fu(b5['median'])} "
                 f"({fu(b5['q25'])}-{fu(b5['q75'])}) | {S['alloys5']:.0f} | {fs} |")
    return L


def table_vs(rows_):
    L = ["| Planner | Paired seeds | Best y2: higher / lower / level (median gain) | Best y5: higher / lower / level "
         "(median gain) | T3: earlier / later / level (median days earlier) | T1: earlier / later / level (median days "
         "earlier) | Verdict (best y5; T3) |", "|---|---|---|---|---|---|---|"]
    for lab_, key, label, prov, C in rows_:
        if C is None or not C["n"]:
            continue
        b2, b5, t3, t1 = C["best730"], C["best1826"], C["T3"], C["T1"]
        v5 = verdict(b5, "higher", "lower")
        vt = verdict(t3, "earlier", "later")

        def g(x):
            return f"{x:+.3f}"

        def dd(x):
            return f"{x:+,.0f}"
        L.append(f"| {label}{' (provisional)' if prov else ''} | {C['n']} | {b2['higher']} / {b2['lower']} / "
                 f"{b2['level']} ({g(b2['median_gain'])}, p {b2['p']:.2g}) | {b5['higher']} / {b5['lower']} / "
                 f"{b5['level']} ({g(b5['median_gain'])}, p {b5['p']:.2g}) | {t3['earlier']} / {t3['later']} / "
                 f"{t3['level']} ({dd(t3['median_days_earlier'])}, p {t3['p']:.2g}) | {t1['earlier']} / "
                 f"{t1['later']} / {t1['level']} ({dd(t1['median_days_earlier'])}, p {t1['p']:.2g}) | "
                 f"**{v5}; {vt}** |")
    return L


def build(rows, saas_rows):
    comps = comparisons(rows, saas_rows)
    res = {}
    for comp, lab, key, label, prov, seeds, src in comps:
        for k in CAMPS:
            S, P = summary(seeds, k)
            res.setdefault(comp, {}).setdefault(lab, {}).setdefault(k, []).append(
                dict(key=key, label=label, provisional=prov, source=src, summary=S, per_seed=P))
    for comp, labs in res.items():
        for lab, camps in labs.items():
            for k, arms in camps.items():
                rnd = next((a for a in arms if a["key"] == RANDOM), None)
                old = next((a for a in arms if a["key"] == "random6_old" and a["summary"]["n"]), None)
                for a in arms:
                    a["vs_random"] = (paired(a["per_seed"], rnd["per_seed"])
                                      if rnd and a["key"] != RANDOM and a["summary"]["n"] else None)
                    # the planners against random search with the old sampler too (issue 592: how much the two
                    # samplers differ, on campaigns)
                    a["vs_old"] = (paired(a["per_seed"], old["per_seed"])
                                   if old and a["key"] not in (RANDOM, "sobol6", "random6_old") and a["summary"]["n"]
                                   else None)
    return res


def _v(c, up, down, fmt):
    """One measure against random search in a cell: the median paired difference, the seeds better / worse, the
    verdict word."""
    v = verdict(c, up, down)
    word = {"beats random": "**better**", "loses to random": "**worse**", "no clear difference": "no clear difference"}[v]
    return f"{word}: {fmt(c[[k for k in c if k.startswith('median')][0]])} ({c[up]}/{c[up] + c[down] + c['level']} seeds better, p {c['p']:.2g})"


def verdicts(res):
    """The headline: every planner against random search on the best new alloy by years two and five and the days to
    T3, one row a comparison, lab, campaign and planner."""
    L = ["## Which planners beat random search", "",
         "Each planner against random search in the same lab and campaign, paired by seed: the median difference "
         "(best new alloy's utility: the planner's less random search's; days to T3: random search's less the "
         "planner's, so positive is better either way, a seed that never reached T3 counted at the horizon), how many "
         "seeds were better, and the sign test's p. **better** or **worse** when p < 0.05. Rows marked provisional are "
         "BO planners (issue 591). The tables below have every target and the seeds each arm has.", "",
         "| Comparison | Lab | Campaign | Planner | Paired seeds | Best by year 2 | Best by year 5 | Days to T3 |",
         "|---|---|---|---|---|---|---|---|"]
    for comp in ("round 6g", "SAAS"):
        for lab in ("vertical", "conventional"):
            for k in CAMPS:
                for a in res.get(comp, {}).get(lab, {}).get(k, []):
                    C = a.get("vs_random")
                    if a["key"] == RANDOM or not C or not C["n"]:
                        continue
                    if comp == "SAAS" and a["key"] not in ("saasbo", "gpbo"):
                        continue
                    name = ("heuristic" if k == "flaime_al" else "funnel") if a["key"] == "fast" else a["label"]
                    L.append(f"| {comp} | {LABS[lab]} | {NAMES[k]} | {name}"
                             f"{' (provisional)' if a['provisional'] else ''} | {C['n']} | "
                             f"{_v(C['best730'], 'higher', 'lower', lambda x: f'{x:+.3f}')} | "
                             f"{_v(C['best1826'], 'higher', 'lower', lambda x: f'{x:+.3f}')} | "
                             f"{_v(C['T3'], 'earlier', 'later', lambda x: f'{x:+,.0f} d')} |")
    return L + [""]


def verdicts_old(res):
    """The planners against random search with the old sampler (``random6_old``, Space.sample), as ``verdicts`` sets
    them against the uniform sampler: round 6g's comparison, where the old sampler has its rows."""
    L = ["## The same against random search with the old sampler", "",
         "Random search drawn with the old `Space.sample` (k elements first, a design that breaks a cap scaled back "
         "onto it) instead of uniformly: the same measures and test as the table above, round 6g's comparison. The "
         "row *random search, old sampler* in the table above sets the two samplers against each other.", "",
         "| Lab | Campaign | Planner | Paired seeds | Best by year 2 | Best by year 5 | Days to T3 |",
         "|---|---|---|---|---|---|---|"]
    n0 = len(L)
    for lab in ("vertical", "conventional"):
        for k in CAMPS:
            for a in res.get("round 6g", {}).get(lab, {}).get(k, []):
                C = a.get("vs_old")
                if not C or not C["n"]:
                    continue
                name = ("heuristic" if k == "flaime_al" else "funnel") if a["key"] == "fast" else a["label"]
                L.append(f"| {LABS[lab]} | {NAMES[k]} | {name}{' (provisional)' if a['provisional'] else ''} | "
                         f"{C['n']} | {_v(C['best730'], 'higher', 'lower', lambda x: f'{x:+.3f}')} | "
                         f"{_v(C['best1826'], 'higher', 'lower', lambda x: f'{x:+.3f}')} | "
                         f"{_v(C['T3'], 'earlier', 'later', lambda x: f'{x:+,.0f} d')} |")
    return (L + [""]) if len(L) > n0 else []


def al_rule(rows):
    """Why random search's aluminum alloys score 0 so often: each part of aluminum's feasibility rule, as the share of
    the new alloys tested by year five that met it in any test, pooled over seeds, for round 6g's arms."""
    if str(VL) not in sys.path:
        sys.path.insert(0, str(VL))
    from twin import usgs
    ref_m = usgs.mineral_burden({"Al": 94.4, "Mg": 4.6, "Sc": 0.7, "Zr": 0.3})["mbs_lin"]  # campaign.py's reference
    L = ["## Why random search's aluminum alloys score 0", "",
         "An alloy that fails its campaign's feasibility rule scores 0 (twin/campaign.py). For aluminum the rule has "
         "three parts: a printed part at least 99.5 % dense, crack-free, and a mineral-supply burden (`mbs`) at most a "
         "tenth of the reference alloy's. Below, the share of the new alloys tested by year five that met each part in "
         "at least one test, pooled over the seeds (round 6g's comparison). Random search draws the composition and the "
         "printing settings uniformly, so most of its alloys miss at least one part.", "",
         "| Lab | Planner | Seeds | New alloys tested | Dense | Crack-free | Supply burden | All three |",
         "|---|---|---|---|---|---|---|---|"]
    for comp, lab, key, label, prov, seeds, src in comparisons(rows, []):
        if comp != "round 6g" or not seeds:
            continue
        n = dense = crack = mbs = every = 0
        for r in seeds.values():
            for xs in tested_by_design(r, "flaime_al").values():
                n += 1
                dense += any(x.get("rel_density", 0.0) >= 0.995 for x in xs)
                crack += any(x.get("crack_free") for x in xs)
                mbs += any(x.get("mbs", math.inf) <= 0.10 * ref_m for x in xs)
                every += any(x.get("feasible") for x in xs)
        if n:
            name = "heuristic" if key == "fast" else label
            L.append(f"| {LABS[lab]} | {name}{' (provisional)' if prov else ''} | {len(seeds)} | {n:,} | "
                     f"{100 * dense / n:.0f} % | {100 * crack / n:.0f} % | {100 * mbs / n:.0f} % | "
                     f"{100 * every / n:.0f} % |")
    return L + [""]


def markdown(res, saas_ref, rows=None):
    L = ["# Random search beside every planner (generated by compare.py)", "",
         "Made by `python out/twin6/random/compare.py` (in `vertical-lab/`). Every number is simulated. The method, "
         "the rows each comparison uses and the paired test are in the script's docstring; in short: a day is the "
         "median over seeds of the first simulated day a new alloy reached the target (a seed that never did counts "
         "as later than any, *never* when half or more didn't), best y2 / y3 / y5 is the median best new alloy's "
         "utility by the end of years two, three and five, feasible share is the median share of the new alloys tested by year five that passed the campaign's feasibility rule (one that fails it scores 0; the last section takes aluminum's rule apart), and the paired table sets each planner against random "
         "search seed by seed (two-sided sign test, ties dropped; days to a target that a seed never reached counted "
         "at the 1,826-day horizon). **Provisional:** BOFN, pKGFN, GP-BO and SAASBO scored a random candidate list "
         "instead of optimizing their acquisition function (issue 591); a better search may move their rows. "
         "**The stream's scale:** the random arms run the HPC stream at 1x and the planners at the grid's 64x. "
         "Random search never reads the stream, but its campaign at 64x is not the same as at 1x: on seed 0 the "
         "two part on day 676 (conventional lab) and day 374 (automated lab), because the stream shares the lab's id "
         "counter (checks/stream_divergence.md). So the random rows are another sample of random search than 64x "
         "would draw; whether the scale shifts its average is not yet tested.", ""]
    L += verdicts(res)
    L += verdicts_old(res)
    for comp, title in (("round 6g", "Round 6g's comparison (its engine, generous stock, five years)"),
                        ("SAAS", f"The SAAS comparison (SAASBO and GP-BO as `out/twin6/saas/compare_orc.py` reads "
                                 f"them at {saas_ref[:7]})")):
        if comp not in res:
            continue
        L += [f"## {title}", ""]
        for lab in ("vertical", "conventional"):
            for k in CAMPS:
                arms = res[comp].get(lab, {}).get(k, [])
                if not arms:
                    continue
                L += [f"### {LABS[lab].capitalize()}, {NAMES[k]}", ""]
                L += table_arms([(lab, a["key"], a["label"], a["provisional"], a["summary"], a["source"])
                                 for a in arms])
                L += ["", "Against random search, paired by seed:", ""]
                L += table_vs([(lab, a["key"], a["label"], a["provisional"], a["vs_random"]) for a in arms
                               if a["key"] != RANDOM])
                L.append("")
    if rows is not None:
        L += al_rule(rows)
    return "\n".join(L) + "\n"


def _jsonable(x):
    if isinstance(x, dict):
        return {str(k): _jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_jsonable(v) for v in x]
    if isinstance(x, float) and (math.isinf(x) or math.isnan(x)):
        return None
    return x


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("--saas-ref", default=SAAS_REF)
    ap.add_argument("extra", nargs="*", help="more row files or directories (as table6g.py takes them)")
    a = ap.parse_args(argv)
    rows = T6.load(a.extra)
    saas_rows = load_saas(a.saas_ref)
    res = build(rows, saas_rows)
    (HERE / "compare.json").write_text(json.dumps(_jsonable(
        {c: {lab: {k: [{kk: vv for kk, vv in arm.items() if kk != "per_seed"} | dict(
            per_seed={str(s): p for s, p in arm["per_seed"].items()}) for arm in arms]
                   for k, arms in labs.items()} for lab, labs in v.items()} for c, v in res.items()}), indent=1)
        + "\n")
    (HERE / "compare.md").write_text(markdown(res, a.saas_ref, rows))
    from importlib import import_module  # noqa: F401
    sys.path.insert(0, str(HERE))
    import fig_random
    print(fig_random.main(res))
    print(HERE / "compare.md")


if __name__ == "__main__":
    main(sys.argv[1:])
