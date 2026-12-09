"""Round 6f: what each GP arm's suggestions cost once every GP keeps all its rows, in the lab's hours and the grid's.

    python -m twin.opt.think6_cost        # out/twin6/checks/r6f/cost6f.json and cost6f.md (round 6f: unbounded)
    python -m twin.opt.think6_cost 6g     # out/twin6/checks/r6g/cost6g.json and cost6g.md (round 6g: bounded)

A GP arm's suggestions are charged to the lab what they take on the reference machine (``think6.REF``), and the twin
computes those same suggestions on a runner of the same kind, so one number is both: the hours the lab waits for its
computer (``think``) and the CPU-hours the run spends on its GPs. This prices one run of each GP arm, by lab and
horizon, from the laws (``think6.LAWS``) and how big each GP gets when:

* **GP-BO and SAASBO** (one GP a campaign): the results by day of round 6c's kept GP-BO runs (``saas6_cost.results``:
  the automated lab's five-year GP-BO run, the conventional lab's pilot), the median run. GP-BO refits its
  hyperparameters every 4 new results and rebuilds its GP on each other new result; each new result and each day is
  an acquisition. SAASBO runs a NUTS chain at each new result as its own runs did (``saas6_cost.calibration``: fits
  per new result), each charged ``nuts_s``, until the next suggestion would take longer than its threshold
  (``SaasNode._switch``), then GP-BO's GP from there.
* **BOFN and pKGFN** (a network of nodes, each with its outputs): each node's rows grow with the step it learns from,
  at tier 1's rate (``out/twin6/runs/arms_pre.jsonl.xz``, the median run's ``done`` counts over two years, linear in
  days) times its rows a step (from round 6's day-300 checkpoints, ``NET_NODES``). Each output refits when its rows
  have grown by 40 % and its ``refit_every`` (``net3.GROWTH``), and is rebuilt at each decision that brings it rows (at
  most one a new row); each decision is charged the network's law at the nodes' sizes (``net_acq``), as many a day as
  tier 1's runs made (``recompute`` for a whole decision, ``new_recompute`` for the new designs).

* **BOFN-SAAS** (``saas6.BOFN6SAAS``): BOFN's network, its rates and decisions, with a SAAS GP on each node BOFN
  builds with its node kind (``SAAS_NET``: aluminum's print, section and pip, copper's ded, pip and screen). Each output
  of those runs a NUTS chain at each decision that brings its node rows, each charged ``nuts_s``, until its next
  suggestion would take longer than the threshold; then the node is BOFN's default GP at BOFN's refit rule. Its
  decisions are charged BOFN's law, which leaves out the SAAS mixture's extra work: a lower bound.

``capped`` is the same with round 6e's rule (``gp.Node.fit`` before round 6f): a GP stops changing once its rows pass
its cap (600 for GP-BO's GP and SAASBO's, 300 for the networks' nodes), so it is neither rebuilt nor refit, and its
decisions cost what they cost at the cap. A run's cost in round 6f is round 6e's estimate (``bench6.timings``: the
engine as measured, the capped GP work in it) plus the uncapped GP work less the capped (``extra``). For GP-BO and
SAASBO, whose round 6e estimate was the SAAS cost model's, the run is its engine (``saas6_cost.engine``) plus the
uncapped GP work.

Rough where it says so: node rows linear in days (round 6c builds the automated lab first, so they overstate its first
year and may understate its last), every decision rebuilding every node with new rows, and the optimizer's
evaluations at their median at every refit. Everything is simulated.
"""
from __future__ import annotations

import json
import lzma
import math
import statistics as st
import time
from pathlib import Path

from twin.opt import think6 as T

VL = Path(__file__).resolve().parents[2]
OUT = VL / "out" / "twin6" / "checks" / "r6f"
OUT6G = VL / "out" / "twin6" / "checks" / "r6g"     # round 6g: every GP bounded (``bound``), cost6g.json and .md
BOUND_SENS = (0.1, 0.25, 1.0)                       # round 6g's thresholds priced beside the grid's (round6c.BOUND_H)
D = {"flaime_al": 23, "onr_cu": 14}            # GP-BO's and SAASBO's inputs (the campaigns' spaces)
YEAR = 365.25
HORIZONS = {"2y": 730, "5y": 1826, "10y": 3652}
LABS = ("vertical", "conventional")
WAVE_H = 5.2                                   # hours of runs a GitHub-hosted job gives a wave (bench6.PLAN_HOURS)
GPBO_REFIT, CAP_GPBO, CAP_NET, GROWTH = 4, 600, 300, 1.4
# each network node: (outputs, inputs, the step whose results it learns from, its rows a step, refit_every), from round
# 6's day-300 checkpoints of the automated lab (out/twin6/checks/late/, both networks: aluminum's print node holds 9
# rows a print, copper's ded node 8-12 a large build, the atomize node 0.6-0.86 a powder lot; the others one a result,
# which their rows approach once the results in flight come back) and policies2's node constructors (refit_every)
NET_NODES = {
    "flaime_al": {"atomize": (1, 20, "powder", 0.84, 8), "print": (2, 24, "print", 9.0, 24),
                  "section": (2, 17, "section", 1.0, 6), "pip": (3, 19, "pip", 1.0, 6), "test": (2, 7, "test", 1.0, 4)},
    "onr_cu": {"atomize": (1, 15, "powder", 0.7, 8), "ded": (3, 17, "blown_large", 10.0, 8),
               "pip": (3, 12, "pip", 1.0, 4), "screen": (2, 12, "screen", 1.0, 4), "tensile": (2, 7, "tensile", 1.0, 3),
               "immersion": (2, 7, "immersion", 1.0, 3), "imm_cond": (1, 9, "imm_interim", 1.0, 4)},
}
# the nodes BOFN builds with its node kind (policies2.BOFN: ``Node(k, ...)``), which BOFN-SAAS makes SAAS nodes
SAAS_NET = {"flaime_al": ("print", "section", "pip"), "onr_cu": ("ded", "pip", "screen")}


# ------------------------------------------------------------------------------------------------- GP-BO and SAASBO
def daily_counts(runs: list, days: int) -> list:
    """Results by each day 1..days, the median over ``runs`` (``saas6_cost.results``), past a run's days at its last
    year's rate."""
    per = []
    for r in runs:
        at, rd = sorted(r["at"]), r["days"]
        last = sum(1 for t in at if t > rd - YEAR) / min(YEAR, rd)
        c, i, row = 0, 0, []
        for day in range(1, days + 1):
            if day <= rd:
                while i < len(at) and at[i] <= day:
                    i += 1
                c = i
            else:
                c = len(at) + last * (day - rd)
            row.append(c)
        per.append(row)
    return [float(st.median(col)) for col in zip(*per)]


def gp_campaign(policy: str, counts: list, d: int, saas_max_h=None, fit_ratio=1.0, cap=None, bound_h=None) -> dict:
    """One campaign of a GP-BO or SAASBO run: the seconds on ``REF`` of its fits, rebuilds, NUTS chains and
    acquisitions as its results grow (``counts``: results by day), uncapped, or capped at ``cap`` (round 6e's rule).
    ``bound_h`` (round 6g, ``bound``): past ``bound_rows`` its default GP fits on that many rows, refit on its own rule
    counted in all its rows and at least ``GROWTH``'s (``gp.Node.fit``, ``gp.BOUND_GROWTH``); SAASBO's GP until its
    own switch is SAAS's, unbounded."""
    s = dict(fit=0.0, rebuild=0.0, nuts=0.0, acq=0.0)
    n_prev, n_fit, switched, nuts_acc = 0, 0, None, 0.0
    saas = policy == "saasbo"
    mb = None if bound_h is None else T.bound_rows(lambda k: T.gp_suggest_s(k, d), bound_h)
    bounded = None
    for day, c in enumerate(counts, start=1):
        n = int(c)
        live = n if cap is None else min(n, cap)
        for m in range(n_prev + 1, n + 1):
            if m < 3:
                continue
            if cap is not None and m > cap:           # frozen past the cap: the acquisition still runs at the cap
                s["acq"] += (T.saas_acq_s if saas and switched is None else T.gpbo_acq_s)(cap, d)
                continue
            if saas and switched is None:
                if saas_max_h is not None and T.saas_suggest_s(m, d) / 3600.0 > saas_max_h:
                    switched = dict(n=m, day=day, predicted_h=round(T.saas_suggest_s(m, d) / 3600.0, 3))
                    s["fit"] += T.map_fit_s(m, d)
                    n_fit = m
                else:
                    nuts_acc += fit_ratio
                    while nuts_acc >= 1.0:
                        s["nuts"] += T.nuts_s(m, d)
                        nuts_acc -= 1.0
                    s["acq"] += T.saas_acq_s(m, d)
                    continue
            k = m
            if mb is not None and m > mb:              # round 6g: on its subset of mb rows
                if bounded is None:
                    bounded = dict(n=m, day=day, m=mb, predicted_h=round(T.gp_suggest_s(m, d) / 3600.0, 3))
                k = mb
            if m >= (n_fit + GPBO_REFIT if bounded is None else max(n_fit + GPBO_REFIT, math.ceil(n_fit * GROWTH))) \
                    or n_fit == 0:                    # past the switch, at least gp.BOUND_GROWTH (= GROWTH)
                s["fit"] += T.map_fit_s(k, d)
                n_fit = m
            else:
                s["rebuild"] += T.rebuild_s(k, d)
            s["acq"] += T.gpbo_acq_s(k, d)
        if live >= 3:                                  # a day's own ask (24 h without a new result)
            k = live if mb is None or bounded is None else min(live, mb)
            s["acq"] += (T.saas_acq_s if saas and switched is None else T.gpbo_acq_s)(k, d)
        n_prev = n
    tot = sum(s.values())
    return dict(seconds=round(tot, 1), by={k: round(v, 1) for k, v in s.items()}, results=int(counts[-1]) if counts else 0,
                switched=switched, bounded=bounded)


# ------------------------------------------------------------------------------------------------- BOFN and pKGFN
def tier1_rates(policy: str, lab: str) -> dict:
    """Tier 1's two-year runs of ``policy`` in ``lab`` (stocked): each step's results a day and the decisions a day
    (``recompute``, ``new_recompute``), the median run's, by campaign."""
    p = VL / "out" / "twin6" / "runs" / "arms_pre.jsonl.xz"
    acc = {}
    for line in lzma.open(p, "rt"):
        r = json.loads(line)
        c = r["cfg"]
        if c["lab"] != lab or c["policy"] != policy or c["stock"] != "reorder":
            continue
        for k, cr in r["campaigns"].items():
            a = acc.setdefault(k, dict(done={}, all=[], new=[]))
            for step, v in (cr.get("done") or {}).items():
                a["done"].setdefault(step, []).append(v / r["days_run"])
            pc = cr.get("policy_counts") or {}
            a["all"].append(pc.get("recompute", 0) / r["days_run"])
            a["new"].append(pc.get("new_recompute", 0) / r["days_run"])
    return {k: dict(done={s: float(st.median(v)) for s, v in a["done"].items()}, all=float(st.median(a["all"])),
                    new=float(st.median(a["new"]))) for k, a in acc.items()}


def net_campaign(policy: str, key: str, rates: dict, days: int, cap=None, saas=(), saas_max_h=None,
                 bound_h=None) -> dict:
    """One campaign of a BOFN or pKGFN run over ``days``: its nodes' refits and rebuilds and its decisions, seconds
    on ``REF``, uncapped or capped at ``cap`` (round 6e's: past it a node is frozen). ``saas``: the nodes that are SAAS
    nodes (BOFN-SAAS), a NUTS chain an output at each decision that brings them rows until the next suggestion would
    take longer than ``saas_max_h`` (``SaasNode._switch``), then BOFN's default GP. ``bound_h`` (round 6g, ``bound``):
    each node's default GP past ``bound_rows`` of its law (``think6.node_suggest_s``) fits on that many rows, refit on
    its own rule counted in all its rows, and the decisions are charged at those sizes."""
    s = dict(fit=0.0, rebuild=0.0, nuts=0.0, acq=0.0)
    nodes = NET_NODES[key]
    per_day = {nd: rates["done"].get(step, 0.0) * ratio for nd, (_, _, step, ratio, _) in nodes.items()}
    fitted = {nd: 0.0 for nd in nodes}
    switched = {}
    bounded = {}
    mb = {nd: (None if bound_h is None else
               T.bound_rows(lambda k, _o=outs, _d=d: T.node_suggest_s(policy, key, k, _d, _o), bound_h))
          for nd, (outs, d, _, _, _) in nodes.items()}
    dec_all, dec_new = rates["all"], rates["new"]
    for day in range(1, days + 1):
        sizes = []
        for nd, (outs, d, _, _, every) in nodes.items():
            n = per_day[nd] * day
            n_prev = per_day[nd] * (day - 1)
            live = n if cap is None else min(n, cap)
            if mb[nd] is not None and live > mb[nd] and not (nd in saas and nd not in switched):
                if nd not in bounded:
                    bounded[nd] = dict(n=round(live), day=day, m=mb[nd],
                                       predicted_h=round(T.node_suggest_s(policy, key, live, d, outs) / 3600.0, 3))
                live = mb[nd]
            sizes += [live] * outs
            if n < 3 or (cap is not None and n_prev >= cap):
                continue                                         # too few rows, or frozen past the cap
            if nd in saas and nd not in switched:
                if saas_max_h is not None and T.saas_suggest_s(live, d) / 3600.0 > saas_max_h:
                    switched[nd] = dict(n=round(live), day=day,
                                        predicted_h=round(T.saas_suggest_s(live, d) / 3600.0, 3))
                    s["fit"] += outs * T.map_fit_s(live, d)
                    fitted[nd] = n
                else:                                            # a chain an output at each decision with new rows
                    s["nuts"] += outs * min(per_day[nd], dec_all) * T.nuts_s(live, d)
                continue
            if n >= max(fitted[nd] + every, fitted[nd] * GROWTH):
                s["fit"] += outs * T.map_fit_s(live, d)
                fitted[nd] = n
            else:                                                # rebuilt at each decision that brings it rows
                s["rebuild"] += outs * min(per_day[nd], dec_all) * T.rebuild_s(live, d)
        s["acq"] += dec_all * T.net_acq_s(policy, key, sizes, "all") + dec_new * T.net_acq_s(policy, key, sizes, "new")
    nmax = {nd: round(per_day[nd] * days) for nd in nodes}
    return dict(seconds=round(sum(s.values()), 1), by={k: round(v, 1) for k, v in s.items()}, rows=nmax,
                switched=switched or None, bounded=bounded or None)


# ------------------------------------------------------------------------------------------------- the arms
def arm(policy: str, lab: str, days: int, saas_max_h=None, bound_h=None) -> dict:
    """One run of a GP arm: each campaign's GP seconds uncapped and capped, their difference (``extra``), in CPU
    seconds on ``REF`` (and so the lab's hours of waiting for suggestions, ``think_h``)."""
    from twin.opt import saas6_cost as SC
    out = dict(policy=policy, lab=lab, days=days, saas_max_h=saas_max_h, bound_h=bound_h, campaigns={})
    if policy in ("gpbo", "saasbo"):
        res, how = SC.results(lab)
        out["rows_from"] = how
        ratio = 1.0
        if policy == "saasbo":
            rows = SC.records()
            laws = {k: SC.fit_law(rows, k) for k in D}
            cal = SC.calibration(rows, laws, lab) if all(laws.values()) else dict(fits=0)
            ratio = cal["fit_ratio"] if cal.get("fits") else 1.0
            out["fits_per_result"] = ratio
        for k, d in D.items():
            cnt = daily_counts(res[k], days)
            u = gp_campaign(policy, cnt, d, saas_max_h=saas_max_h, fit_ratio=ratio, bound_h=bound_h)
            c = gp_campaign(policy, cnt, d, saas_max_h=None, fit_ratio=ratio, cap=CAP_GPBO)
            out["campaigns"][k] = dict(uncapped=u, capped=c, extra_s=round(u["seconds"] - c["seconds"], 1))
    else:
        net = "bofn3" if policy == "bofn3_saas" else policy        # BOFN-SAAS: BOFN's rates, decisions and law
        rates = tier1_rates(net, lab)
        out["rows_from"] = (f"tier 1's two-year runs of {net} (arms_pre, stocked), the median run's step counts, "
                            "linear in days")
        for k in D:
            if k not in rates:
                continue
            sv = dict(saas=SAAS_NET[k], saas_max_h=saas_max_h) if policy == "bofn3_saas" else {}
            u = net_campaign(net, k, rates[k], days, bound_h=bound_h, **sv)
            c = net_campaign(net, k, rates[k], days, cap=CAP_NET, **sv)
            out["campaigns"][k] = dict(uncapped=u, capped=c, extra_s=round(u["seconds"] - c["seconds"], 1),
                                       decisions_a_day=dict(all=round(rates[k]["all"], 2), new=round(rates[k]["new"], 2)))
    out["think_h"] = round(sum(c["uncapped"]["seconds"] for c in out["campaigns"].values()) / 3600.0, 2)
    out["think_h_capped"] = round(sum(c["capped"]["seconds"] for c in out["campaigns"].values()) / 3600.0, 2)
    out["extra_h"] = round(sum(c["extra_s"] for c in out["campaigns"].values()) / 3600.0, 2)
    return out


def _bound_of(o: dict):
    """Round 6g: a run's bound threshold in hours (its ``bound_h``, else ``round6c.BOUND_H``), or None if ``bound``
    is off for it."""
    r6c = o.get("r6c")
    if not r6c or (isinstance(r6c, dict) and r6c.get("bound") is False):
        return None
    from twin.round6c import BOUND_H
    return float(o.get("bound_h", BOUND_H))


def groups(tm=None, bound: bool = True) -> dict:
    """Round 6f's seconds for every group of bench6's experiments whose policy has GPs (``bench6.timings``' form:
    ``seconds_2y``, ``seconds``, ``seconds_high``, ``how``): round 6e's estimate plus ``extra`` (BOFN, pKGFN), or the
    SAAS cost model's engine plus the uncapped GP work (GP-BO, SAASBO)."""
    from twin import bench6 as B6
    from twin.opt import saas6_cost as SC
    if tm is None:                                   # round 6e's estimates (the r6f override left out)
        p = B6.CHECKS / "smoke.json"
        rec = json.loads(p.read_text()) if p.exists() else {}
        tm = B6.timings(rec.get("groups", {}), B6.stream_cost(rec), saas=B6.saas_costs(), r6f={})
    rows = SC.records()
    eng = {lab: SC.engine(lab, rows) for lab in LABS}
    out, cache = {}, {}
    for name, cfgs in B6.EXPERIMENTS.items():
        for c in cfgs:
            if c["seed"] != 0 or c["policy"] not in ("gpbo", "saasbo", "bofn3", "pkgfn3", "bofn3_saas"):
                continue
            o = c.get("opts") or {}
            r6c = o.get("r6c")
            if not r6c or (isinstance(r6c, dict) and r6c.get("uncap") is False and r6c.get("think") is False):
                continue
            g = B6.group_key(c)
            lab, pol, days = c["lab"], c["policy"], int(c["days"])
            h = o.get("saas_max_h", _saas_max_h()) if pol in ("saasbo", "bofn3_saas") else None
            bh = _bound_of(o) if bound else None       # round 6g: the run's bound, if the switch is on
            if (pol, lab, days, h, bh) not in cache:
                cache[(pol, lab, days, h, bh)] = arm(pol, lab, days, h, bh)
                cache[(pol, lab, 730, h, bh)] = cache.get((pol, lab, 730, h, bh)) or arm(pol, lab, 730, h, bh)
            a, a2 = cache[(pol, lab, days, h, bh)], cache[(pol, lab, 730, h, bh)]
            if pol in ("gpbo", "saasbo"):
                e = eng[lab]["cpu_s_per_day"]
                gp = a["think_h"] * 3600.0
                gp2 = a2["think_h"] * 3600.0
                sec, s2 = e * days + gp, e * 730 + gp2
                how = (f"round 6f's cost model (twin/opt/think6_cost.py): the engine ({eng[lab]['how']}), "
                       f"{e:.1f} CPU s a day, plus the GP's work uncapped at think6's laws "
                       f"({a['think_h']:.1f} h; results from {a['rows_from']})")
                if pol == "saasbo":
                    sw = {k: v["uncapped"]["switched"] for k, v in a["campaigns"].items()}
                    how += f"; SAAS until {h:g} h a suggestion: switched {sw}"
                out[g] = dict(seconds_2y=round(s2, 1), seconds=round(sec, 1), seconds_high=round(sec * 1.5, 1),
                              how=how + "; seconds_high: 1.5x (the optimizer's evaluations past their median)")
            elif pol == "bofn3_saas":                     # BOFN's run, its capped GP work swapped for BOFN-SAAS's
                base = tm.get(B6.group_key(dict(c, policy="bofn3")))
                if base is None:
                    continue
                b = cache.setdefault(("bofn3", lab, days, None, None), arm("bofn3", lab, days))
                b2 = cache.setdefault(("bofn3", lab, 730, None, None), arm("bofn3", lab, 730))
                add, add2 = a["think_h"] - b["think_h_capped"], a2["think_h"] - b2["think_h_capped"]
                sec = float(base.get("seconds", base["seconds_2y"])) + add * 3600.0
                hi = float(base.get("seconds_high", base.get("seconds", base["seconds_2y"]))) + add * 5400.0
                s2 = float(base["seconds_2y"]) + add2 * 3600.0
                out[g] = dict(seconds_2y=round(s2, 1), seconds=round(sec, 1), seconds_high=round(hi, 1),
                              how=f"round 6f's cost model (twin/opt/think6_cost.py): BOFN's estimate ({base['how']}) "
                                  f"less its capped GP work ({b['think_h_capped']:.1f} h) plus BOFN-SAAS's uncapped "
                                  f"({a['think_h']:.1f} h, NUTS until {h:g} h a suggestion; seconds_high 1.5x that)")
            else:
                base = tm.get(g)
                if base is None:
                    continue
                sec = float(base.get("seconds", base["seconds_2y"])) + a["extra_h"] * 3600.0
                hi = float(base.get("seconds_high", base.get("seconds", base["seconds_2y"]))) + a["extra_h"] * 5400.0
                s2 = float(base["seconds_2y"]) + a2["extra_h"] * 3600.0
                out[g] = dict(seconds_2y=round(s2, 1), seconds=round(sec, 1), seconds_high=round(hi, 1),
                              how=base["how"] + f"; round 6f: plus {a['extra_h']:.1f} h of GP work the cap left out "
                                                f"(twin/opt/think6_cost.py; seconds_high 1.5x that)")
    return out


def _saas_max_h():
    from twin.round6c import SAAS_MAX_H
    return SAAS_MAX_H


def estimate() -> dict:
    out = dict(made=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), ref=T.REF["machine"], laws=T.LAWS, arms={})
    from twin import bench6 as B6
    for pol in ("gpbo", "saasbo", "bofn3", "pkgfn3", "bofn3_saas"):
        for lab in LABS:
            hs = [None]
            if pol == "bofn3_saas":
                hs = [_saas_max_h()]
            if pol == "saasbo":
                hs = [_saas_max_h()] + [h for h in B6.SAAS_MAX_SENS if lab == "vertical"]
            for h in hs:
                for hz, days in HORIZONS.items():
                    a = arm(pol, lab, days, h)
                    out["arms"][f"{pol}/{lab}/{hz}" + (f"/{h:g}h" if h is not None else "")] = a
    out["groups"] = groups(bound=False)                # round 6f's: no bound
    return out


def markdown(c: dict) -> str:
    L = ["# Round 6f: what each GP arm's suggestions cost, uncapped", "",
         f"Made {c['made']} by `python -m twin.opt.think6_cost` (`twin/opt/think6_cost.py`), from `think6.LAWS` "
         f"(seconds on the reference machine: {c['ref']}). One run of each arm: the hours its suggestions take on that "
         "machine, which the lab waits for (`think`) and the run spends computing, uncapped (round 6f) and capped "
         "(round 6e's rule: a GP stops changing past its cap). Everything is simulated.", "",
         "| arm | lab | horizon | SAAS threshold | think h (uncapped) | of which fits | rebuilds | NUTS | decisions | "
         "think h (capped) | extra h | rows at the end | SAAS switched |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for key, a in c["arms"].items():
        pol, lab, hz = key.split("/")[:3]
        by = {}
        rows, sw = [], []
        for k, v in a["campaigns"].items():
            for w, s in v["uncapped"]["by"].items():
                by[w] = by.get(w, 0.0) + s
            u = v["uncapped"]
            if "results" in u:
                rows.append(f"{'al' if k == 'flaime_al' else 'cu'} {u['results']:,}")
            else:
                big = max(u["rows"].items(), key=lambda kv: kv[1])
                rows.append(f"{'al' if k == 'flaime_al' else 'cu'} {big[0]} {big[1]:,}")
            w = u.get("switched")
            if w and "n" in w:
                sw.append(f"{'al' if k == 'flaime_al' else 'cu'} n = {w['n']:,} (day {w['day']})")
            elif w:                                          # BOFN-SAAS: by node
                sw += [f"{'al' if k == 'flaime_al' else 'cu'} {nd} n = {x['n']:,} (day {x['day']})" for nd, x in w.items()]
        thr = "" if a.get("saas_max_h") is None else f"{a['saas_max_h']:g} h"
        L.append(f"| {pol} | {lab} | {hz} | {thr} | "
                 f"{a['think_h']:,.1f} | {by.get('fit', 0) / 3600:,.1f} | {by.get('rebuild', 0) / 3600:,.1f} | "
                 f"{by.get('nuts', 0) / 3600:,.1f} | {by.get('acq', 0) / 3600:,.1f} | {a['think_h_capped']:,.1f} | "
                 f"{a['extra_h']:,.1f} | {'; '.join(rows)} | {'; '.join(sw) or '-'} |")
    L += ["", "Rows at the end: GP-BO's and SAASBO's GP (results), or a network's largest node. Decisions: "
          "acquisitions (GP-BO, SAASBO) or the network's decisions. BOFN-SAAS: BOFN's rates and decisions with a SAAS "
          "GP on its print, section and pip nodes (aluminum) and ded, pip and screen nodes (copper), its decisions at "
          "BOFN's law (a lower bound); capped, its nodes stop at the networks' cap.", ""]
    return "\n".join(L) + "\n"


def _bound_h():
    from twin.round6c import BOUND_H
    return BOUND_H


def estimate6g() -> dict:
    """Round 6g: every GP arm with the bound (``bound``) at the grid's threshold, and the automated lab's GP-BO, BOFN
    and pKGFN at ``BOUND_SENS`` too, each beside the same arm unbounded (round 6f's); and the groups for the plans."""
    out = dict(made=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), ref=T.REF["machine"], laws=T.LAWS,
               bound_h=_bound_h(), bound_sens=list(BOUND_SENS), arms={})
    from twin import bench6 as B6
    for pol in ("gpbo", "saasbo", "bofn3", "pkgfn3", "bofn3_saas"):
        for lab in LABS:
            hs = [None]
            if pol == "bofn3_saas":
                hs = [_saas_max_h()]
            if pol == "saasbo":
                hs = [_saas_max_h()] + [h for h in B6.SAAS_MAX_SENS if lab == "vertical"]
            bs = [_bound_h()] + ([b for b in BOUND_SENS] if lab == "vertical" and pol in ("gpbo", "bofn3", "pkgfn3")
                                 else [])
            for h in hs:
                for hz, days in HORIZONS.items():
                    free = arm(pol, lab, days, h, None)
                    for b in bs:
                        a = arm(pol, lab, days, h, b)
                        a["think_h_unbounded"] = free["think_h"]
                        out["arms"][f"{pol}/{lab}/{hz}" + (f"/{h:g}h" if h is not None else "") + f"/bound{b:g}h"] = a
    out["groups"] = groups()
    return out


def markdown6g(c: dict) -> str:
    L = ["# Round 6g: what each GP arm's suggestions cost, every GP bounded", "",
         f"Made {c['made']} by `python -m twin.opt.think6_cost 6g` (`twin/opt/think6_cost.py`), from `think6.LAWS` "
         f"(seconds on the reference machine: {c['ref']}). One run of each arm: the hours its suggestions take on that "
         f"machine, which the lab waits for (`think`) and the run spends computing, with round 6g's bound (a default "
         f"GP fits on all its rows until a suggestion that refits it would take longer than the threshold, then on "
         f"that many rows: `think6.bound_rows`) at the grid's {c['bound_h']:g} h and, for the automated lab's GP-BO, "
         f"BOFN and pKGFN, at {', '.join(f'{b:g}' for b in c['bound_sens'])} h; beside each, the same arm unbounded "
         "(round 6f's). Everything is simulated.", "",
         "| arm | lab | horizon | SAAS threshold | bound | think h | of which fits | rebuilds | NUTS | decisions | "
         "unbounded (6f) | rows at the end | bounded (n, day, rows kept) | SAAS switched |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for key, a in c["arms"].items():
        pol, lab, hz = key.split("/")[:3]
        by = {}
        rows, sw, bd = [], [], []
        for k, v in a["campaigns"].items():
            cc = "al" if k == "flaime_al" else "cu"
            for w, s_ in v["uncapped"]["by"].items():
                by[w] = by.get(w, 0.0) + s_
            u = v["uncapped"]
            if "results" in u:
                rows.append(f"{cc} {u['results']:,}")
            else:
                big = max(u["rows"].items(), key=lambda kv: kv[1])
                rows.append(f"{cc} {big[0]} {big[1]:,}")
            w = u.get("switched")
            if w and "n" in w:
                sw.append(f"{cc} n = {w['n']:,} (day {w['day']})")
            elif w:
                sw += [f"{cc} {nd} n = {x['n']:,} (day {x['day']})" for nd, x in w.items()]
            b = u.get("bounded")
            if b and "n" in b:
                bd.append(f"{cc} n = {b['n']:,}, day {b['day']}, {b['m']:,}")
            elif b:
                bd += [f"{cc} {nd} day {x['day']}, {x['m']:,}"
                       for nd, x in sorted(b.items(), key=lambda kv: kv[1]["day"])]
        thr = "" if a.get("saas_max_h") is None else f"{a['saas_max_h']:g} h"
        L.append(f"| {pol} | {lab} | {hz} | {thr} | {a['bound_h']:g} h | "
                 f"{a['think_h']:,.1f} | {by.get('fit', 0) / 3600:,.1f} | {by.get('rebuild', 0) / 3600:,.1f} | "
                 f"{by.get('nuts', 0) / 3600:,.1f} | {by.get('acq', 0) / 3600:,.1f} | {a['think_h_unbounded']:,.1f} | "
                 f"{'; '.join(rows)} | {'; '.join(bd) or '-'} | {'; '.join(sw) or '-'} |")
    L += ["", "Rows at the end: GP-BO's and SAASBO's results, or a network's largest node, all of them (the GP fits "
          "on at most its bound's rows). Bounded: when its GP (GP-BO, SAASBO after its switch) or each network node "
          "passed the threshold, and the rows it keeps from then on; past it, a GP refits once its rows have grown by "
          "gp.BOUND_GROWTH since its last refit. Decisions: acquisitions (GP-BO, SAASBO) or the network's "
          "decisions. BOFN-SAAS: BOFN's rates and decisions with a SAAS GP on its print, section and pip nodes "
          "(aluminum) and ded, pip and screen nodes (copper), its decisions at BOFN's law (a lower bound).", ""]
    return "\n".join(L) + "\n"


def main(argv=None) -> int:
    import sys
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["6g"]:                         # round 6g: out/twin6/checks/r6g/cost6g.json and .md
        c = estimate6g()
        OUT6G.mkdir(parents=True, exist_ok=True)
        (OUT6G / "cost6g.json").write_text(json.dumps(c, indent=1) + "\n")
        (OUT6G / "cost6g.md").write_text(markdown6g(c))
        print(markdown6g(c))
        return 0
    c = estimate()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "cost6f.json").write_text(json.dumps(c, indent=1) + "\n")
    (OUT / "cost6f.md").write_text(markdown(c))
    print(markdown(c))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
