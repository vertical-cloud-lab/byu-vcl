"""Round 6g (PR 427, 2026-12-18): days and money to each target, by lab and planner, from the rows (notes 18).

    python out/twin6/checks/r6g/table6g.py [ROWS_DIR ...]     # table6g.md and table6g.json beside this file

Reads round 6's rows (out/twin6/runs/*.jsonl and *.jsonl.xz) and any extra row files or directories given (pilot rows,
one JSON row a file or JSON lines). For every arm (engine prefix, lab, plan, planner, horizon) and campaign, per seed:
the first day a new alloy reaches each target (T1-T3, twin/like6.py, and W5: within 5 % of the oracle's best, round
6c's decade measure, from out/twin2/oracle.json), the money spent by that day, the new alloys
tested by two, three and five years and the best new alloy by then. Money is read off each row's weekly spend
(``r6.spend``), linearly between weeks: ``direct``, the campaign's own stock, consumables and partners and services
(bench6's ``spend_to_target``); ``all-in``, that plus the campaign's share of the lab's capital, facility and labor
(2 : 1 aluminum to copper, as round 5's budgets were). A seed that never reaches a target is censored at its horizon:
medians and quartiles count it as later than any hit ("never" when that share of the seeds doesn't reach it).
Everything is simulated.
"""
from __future__ import annotations

import collections
import glob
import json
import lzma
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
RUNS = ROOT / "out" / "twin6" / "runs"
T = {"T1": {"flaime_al": 0.4232, "onr_cu": 0.5559}, "T2": {"flaime_al": 0.6393, "onr_cu": 0.6565},
     "T3": {"flaime_al": 0.7474, "onr_cu": 0.7069}}
CAMPS = ("flaime_al", "onr_cu")
ORACLE = {k: v["best_found"]["utility"] for k, v in json.loads((ROOT / "out" / "twin2" / "oracle.json").read_text()).items()
          if k in CAMPS}
T["W5"] = {k: 0.95 * ORACLE[k] for k in CAMPS}       # within 5 % of the oracle's best (round6c.readouts' 0.05)
TARGETS = ("T1", "T2", "T3", "W5")
YEARS = (730, 1096, 1826)
DIRECT = ("stock", "consumables", "partners_services")
R6G_ALL = ("keepsim", "atomstd")       # twin.round6g.R6G
RANDOM = ("random6", "sobol6", "random6_old")    # random search (issue 592: twin/opt/random6.py), in every table
# the BO planners scored a random candidate list instead of optimizing their acquisition function (issue 591): their
# rows are provisional until that search is fixed
PROVISIONAL = ("gpbo", "saasbo", "bofn", "pkgfn")


def provisional(policy):
    return str(policy).startswith(PROVISIONAL)


def _lines(p):
    op = lzma.open if str(p).endswith(".xz") else open
    with op(p, "rt") as fh:
        txt = fh.read()
    txt = txt.strip()
    if not txt:
        return []
    if txt.startswith("{") and "\n{" not in txt:
        return [json.loads(txt)]
    return [json.loads(x) for x in txt.splitlines() if x.strip()]


def arm_of(r):
    c = r["cfg"]
    o = c.get("opts") or {}
    eng = "r6g" if o.get("r6g") else ("r6c" if o.get("r6c") else ("r6b" if o.get("dec4") else "r6"))
    extra = []
    if o.get("decisions", "nominal") != "nominal":
        extra.append(f"dec-{o['decisions']}")
    for k in ("xbatch", "xdecide"):
        if o.get(k) is not None:
            extra.append(f"{k}-{o[k]}")
    if isinstance(o.get("r6c"), dict):
        extra.append("no6c-" + "-".join(sorted(k for k, v in o["r6c"].items() if not v)))
    # round 6g's switches change only the network policies (twin/round6g.py), so only their rows are labeled by the
    # switches the run reports (rows made before atomstd existed lack it)
    if o.get("r6g") and str(c["policy"]).startswith(("bofn3", "pkgfn3")):
        sw = ((r.get("r6") or {}).get("r6g") or {}).get("switches")
        if isinstance(sw, dict):
            off = [k for k in R6G_ALL if not sw.get(k, False)]
        elif isinstance(o["r6g"], dict):                    # a dict names the switches that are off
            off = [k for k in R6G_ALL if not o["r6g"].get(k, True)]
        else:
            off = []
        if off:
            extra.append("no6g-" + "-".join(off))
    sc = (o.get("hpc") or {}).get("scale", 64)
    if str(c["policy"]) in RANDOM:
        # random search reads nothing from the HPC stream, so its arms run it at 1x (twin/bench6.py RAND_HPC) and are
        # the main arms there; seed 0 at the grid's 64x checks whether the rows match, and they don't
        # (out/twin6/random/checks/stream_divergence.md): another sample of the same random search
        if sc != 1:
            extra.append(f"hpc{sc}")
    elif sc != 64:
        extra.append(f"hpc{sc}")
    if o.get("atom", "derived") != "derived":
        extra.append(f"atom-{o['atom']}")
    if not o.get("used", True):
        extra.append("noused")
    if (o.get("crucibles") or {}).get("late_d"):
        extra.append("late")
    return (eng, c["lab"], c["plan"], c["policy"], c["stock"], int(r.get("days_run") or c["days"]), "+".join(extra))


def load(extra=()):
    rows = collections.defaultdict(dict)
    files = sorted(glob.glob(str(RUNS / "*.jsonl"))) + sorted(glob.glob(str(RUNS / "*.jsonl.xz")))
    for e in extra:
        p = Path(e)
        files += sorted(str(x) for x in p.glob("*.json*")) if p.is_dir() else [str(p)]
    for f in files:
        for r in _lines(f):
            if "campaigns" not in r or "cfg" not in r:
                continue
            rows[arm_of(r)][r["cfg"]["seed"]] = r
    return rows


def hit(curve, tv):
    for d, _, b in curve:
        if b >= tv - 1e-12:
            return float(d)
    return None


def money_at(r, k, day):
    """(direct, all-in, whole lab, the lab's equipment) dollars spent by ``day``, from the row's weekly spend: the
    campaign's own, that plus its share of the lab's, everything the lab spent (its capital, facility and labor and both
    campaigns' spending, scale-up stages included: the video's money), and of that the equipment it bought (new and
    used capital, which keeps working after the campaign)."""
    sp = r["r6"]["spend"]
    days = sp["days"]
    share = sp["fixed_share"][k]

    def series(i):
        d = sum(sp["campaigns"][k][cat][i] for cat in DIRECT)
        lab = sum(v[i] for v in sp["lab"].values())
        tot = lab + sum(sum(v[i] for v in sp["campaigns"][kk].values()) for kk in sp["campaigns"])
        cap = sum(v[i] for c, v in sp["lab"].items() if c.startswith("capital"))
        return d, d + share * lab, tot, cap

    if day <= days[0]:
        return series(0)
    for i in range(1, len(days)):
        if day <= days[i]:
            a, b = series(i - 1), series(i)
            f = (day - days[i - 1]) / max(days[i] - days[i - 1], 1e-9)
            return tuple(x + f * (y - x) for x, y in zip(a, b))
    return series(len(days) - 1)


def first_tests(r, k):
    first = {}
    for x in r["campaigns"][k]["demonstrated"]:
        if x.get("ref"):
            continue
        first[x["design"]] = min(first.get(x["design"], 1e18), x["t_h"] / 24.0)
    return sorted(first.values())


def best_by(r, k, day):
    b = 0.0
    for d, _, u in r["campaigns"][k]["curve_new"]:
        if d <= day:
            b = u
    return b


def med_censored(xs, n, horizon):
    """The median over n seeds of hit days (None: not reached by ``horizon``): None if fewer than half reach it."""
    v = sorted(x for x in xs if x is not None) + [math.inf] * sum(1 for x in xs if x is None)
    if not v:
        return None
    m = v[(n - 1) // 2] if n % 2 else (v[n // 2 - 1] + v[n // 2]) / 2.0
    return None if math.isinf(m) else m


def q(xs, p):
    v = sorted(x for x in xs if x is not None)
    if not v:
        return None
    i = min(len(v) - 1, max(0, int(round(p * (len(v) - 1)))))
    return v[i]


def q_censored(xs, p):
    """The p quantile of hit days with every seed counted, a seed that never reached it as later than any that did
    (None: that quantile is "not reached"), on the same index as ``q``."""
    v = sorted(x for x in xs if x is not None) + [math.inf] * sum(1 for x in xs if x is None)
    if not v:
        return None
    x = v[min(len(v) - 1, max(0, int(round(p * (len(v) - 1)))))]
    return None if math.isinf(x) else x


def summarize(rows):
    out = {}
    for arm, seeds in sorted(rows.items()):
        horizon = arm[5]
        rec = dict(arm=dict(zip(("engine", "lab", "plan", "policy", "stock", "days", "extra"), arm)),
                   seeds=sorted(seeds), n=len(seeds), campaigns={})
        for k in CAMPS:
            C = dict(targets={}, alloys={}, best={})
            for tn in TARGETS:
                hs, md, ma, mt, mc = [], [], [], [], []
                for s, r in seeds.items():
                    h = hit(r["campaigns"][k]["curve_new"], T[tn][k])
                    hs.append(h)
                    if h is not None:
                        d, a, tt, cp = money_at(r, k, h)
                        md.append(d)
                        ma.append(a)
                        mt.append(tt)
                        mc.append(cp)
                    else:
                        md.append(None)
                        ma.append(None)
                        mt.append(None)
                        mc.append(None)
                n = len(seeds)
                m = med_censored(hs, n, horizon)
                # money: the median over the seeds that reached it (with how many did)
                C["targets"][tn] = dict(n_hit=sum(h is not None for h in hs), median_day=m,
                                        q25=q_censored(hs, 0.25), q75=q_censored(hs, 0.75),
                                        direct_usd=q(md, 0.5), allin_usd=q(ma, 0.5), lab_total_usd=q(mt, 0.5),
                                        lab_capital_usd=q(mc, 0.5),
                                        per_seed={str(s): h for s, h in zip(seeds, hs)})
            for y in YEARS:
                if y > horizon:
                    continue
                ns = [sum(1 for t in first_tests(r, k) if t <= y) for r in seeds.values()]
                bs = [best_by(r, k, y) for r in seeds.values()]
                C["alloys"][str(y)] = q(ns, 0.5)
                C["best"][str(y)] = round(q(bs, 0.5), 3)
            rec["campaigns"][k] = C
        cards = {}
        for y in YEARS:
            if y > horizon:
                continue
            tot = [money_at(r, "flaime_al", y)[2] for r in seeds.values()]
            cap = [money_at(r, "flaime_al", y)[3] for r in seeds.values()]
            na = [sum(sum(1 for t in first_tests(r, kk) if t <= y) for kk in CAMPS) for r in seeds.values()]
            cards[str(y)] = dict(lab_total_usd=round(q(tot, 0.5), 2), lab_capital_usd=round(q(cap, 0.5), 2),
                                 new_alloys=q(na, 0.5),
                                 usd_per_alloy=round(q([a / max(b, 1) for a, b in zip(tot, na)], 0.5), 2))
        rec["cards"] = cards
        out["|".join(str(x) for x in arm)] = rec
    return out


def _d(x):
    return "never" if x is None else f"{x:.0f}"


def _usd(x):
    return "" if x is None else f"${x / 1000:.0f}k"


def table(S, k, keep=None):
    lines = ["| arm (engine, lab, plan, planner, stock if not generous, days, extra) | seeds | T1 day | T2 day | T3 day (IQR) | T3 reached | "
             "$ to T3 direct | $ to T3 all-in | W5 day (reached) | alloys y2 / y3 / y5 | best y2 / y3 / y5 |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for key, rec in S.items():
        a = rec["arm"]
        if keep and not keep(a):
            continue
        C = rec["campaigns"][k]
        t = C["targets"]
        al = " / ".join(str(C["alloys"].get(str(y), "")) for y in YEARS)
        be = " / ".join(str(C["best"].get(str(y), "")) for y in YEARS)
        t3 = t["T3"]
        iqr = f" ({_d(t3['q25'])}-{_d(t3['q75'])})" if t3["n_hit"] else ""
        st = "" if a["stock"] == "generous" else f" {a['stock']}"
        pol = f"**{a['policy']}**" if a["policy"] in RANDOM else a["policy"]
        pv = " (provisional)" if provisional(a["policy"]) else ""
        lines.append(f"| {a['engine']} {a['lab']} {a['plan']} {pol}{st} {a['days']} {a['extra']}{pv} | {rec['n']} | "
                     f"{_d(t['T1']['median_day'])} | {_d(t['T2']['median_day'])} | {_d(t3['median_day'])}{iqr} | "
                     f"{t3['n_hit']}/{rec['n']} | {_usd(t3['direct_usd'])} | {_usd(t3['allin_usd'])} | "
                     f"{_d(t['W5']['median_day'])} ({t['W5']['n_hit']}/{rec['n']}) | {al} | {be} |")
    return "\n".join(lines)


def per_seed(rows, S):
    """Per seed, for the main arms (round 6c's and 6g's, generous stock, no sensitivity): each target's day and the
    new alloys tested by two, three and five years, both campaigns."""
    md = ["# Round 6g: days to each target and new alloys tested, per seed (generated by table6g.py)", "",
          "Main arms only (round 6c and 6g engines, generous stock, no sensitivity switch). A day is the first day a new "
          "alloy reached the target (W5: within 5 % of the oracle's best); `-` is not reached within the arm's horizon. "
          "Everything is simulated.", ""]
    for k in CAMPS:
        md += [f"## {k}", "", "| arm | seed | T1 | T2 | T3 | W5 | alloys y2 / y3 / y5 |", "|---|---|---|---|---|---|---|"]
        for key, rec in S.items():
            a = rec["arm"]
            if a["engine"] not in ("r6c", "r6g") or a["stock"] != "generous" or a["extra"] or a["days"] < 730:
                continue
            arm = tuple(a[x] for x in ("engine", "lab", "plan", "policy", "stock", "days", "extra"))
            for s, r in sorted(rows[arm].items()):
                t = rec["campaigns"][k]["targets"]
                ds = [t[tn]["per_seed"][str(s)] for tn in TARGETS]
                ft = first_tests(r, k)
                al = " / ".join(str(sum(1 for x in ft if x <= y)) if y <= a["days"] else "" for y in YEARS)
                md.append(f"| {a['engine']} {a['lab']} {a['policy']} {a['days']} | {s} | "
                          + " | ".join("-" if d is None else f"{d:.0f}" for d in ds) + f" | {al} |")
        md.append("")
    (HERE / "perseed6g.md").write_text("\n".join(md) + "\n")


def main(argv):
    rows = load(argv)
    S = summarize(rows)
    (HERE / "table6g.json").write_text(json.dumps(S, indent=1) + "\n")
    per_seed(rows, S)
    md = ["# Round 6g: days and money to each target, by lab and planner (generated by table6g.py)", "",
          __doc__.strip().splitlines()[0], "",
          "Random search is in every comparison (issue 592), in bold: **random6** draws each new alloy and its process "
          "settings uniformly from the constrained space the planners search, **sobol6** the same from a scrambled "
          "Sobol sequence, **random6_old** from the old `Space.sample` (twin/opt/random6.py; "
          "out/twin6/random/compare.md sets every planner against it seed by seed). Their arms run the HPC stream at 1x, "
          "which they never read; at 64x seed 0's campaigns part from the 1x ones after a year or two, because the "
          "stream shares the lab's id counter, so the random rows are another sample than 64x would draw "
          "(out/twin6/random/checks/stream_divergence.md). Rows of BO planners (GP-BO, SAASBO, BOFN, pKGFN) are marked *provisional*: their "
          "acquisition search scored a random candidate list instead of optimizing (issue 591).", ""]
    for k in CAMPS:
        md += [f"## {k}", "", table(S, k), ""]
    (HERE / "table6g.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main(sys.argv[1:])
