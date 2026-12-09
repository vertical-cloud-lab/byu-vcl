"""Round 6's comparisons, from the rows in out/twin6/runs (twin/bench6.py): money tracked by category, not limited.

    python -m twin.like6             # -> out/twin6/like6.json and out/twin6/tables6.md

The video's round switch (``TWIN_VIDEO_ROUND=6``; ``twin/video/data5.py``) imports ``load_all``, ``gk``,
``median_seed``, ``arm_stats``, ``to_target`` and ``HORIZON`` from here, as it does from ``twin/like5.py`` for round 5;
``counters`` is round 5's too. Rows are round 6's (``r6_...``, tier 1, the experiment ``arms_pre``) or round 6b's
(``r6b_...``, the grid with the Dec 4 notes: tier 1b is ``arms``); both carry their round block as ``r6``.

**Which rows the comparisons rest on** (``basis()``): tier 1b's once all twelve of its arms have at least
``MIN_SEEDS`` seeds, else tier 1's, the baseline (twin tree e3d828c, every Dec 4 switch off, the queue without an
end), every number of which is to be replaced by tier 1b's. ``TWIN6_TIER=1`` or ``1b`` forces one. ``gk`` follows the
basis, so the same code reads tier 1b's rows unchanged when they land.

**Money.** Round 6 has no budget: each campaign's own money is tracked by category (stock, consumables, partners and
services, scale-up stages; the lab's capital new and used, facility and labour are the lab's). Tier 1's queues had no
end and each step is paid when it is booked, at its price drifted to its start date, so a campaign's money "to day
730" here is its booked money less the fees of bookings that start after day 730 (``late_fees``; the method and its
check are ``out/twin6/checks/late6.py``). Money to a target is the campaign's own money on the day it first got there.

**Targets** (``targets()``): round 6 keeps round 5's two, from round 2's oracle on the same synthetic truths (T1, the
best existing alloy's true utility; T2, halfway from it to the best alloy the oracle found), and adds T3, three
quarters of the way, because the automated lab's optimizers clear T1 and T2 with their first good alloy, so those two
can't say how far past it a lab gets. T3 was chosen after seeing tier 1 and is for Sterling to confirm before tier 1b
is read.

Everything is simulated.
"""
from __future__ import annotations

import json
import lzma
import math
import os
from pathlib import Path

import numpy as np

from twin import accel as AC
from twin import bench2 as B2
from twin import bench6 as B6
from twin import like3b as L3

HERE = Path(__file__).resolve().parent
VL = HERE.parent
OUT = B6.OUT
MIN_SEEDS = int(os.environ.get("TWIN6_MIN_SEEDS", "12"))
HORIZON = 730.0
H = 24.0
CAMPS = {"flaime_al": "Aluminium", "onr_cu": "Copper"}
TNS = ("T1", "T2", "T3")
TN = {"T1": "the best existing alloy on this synthetic benchmark (T1)", "T2": "halfway to the best alloy (T2)",
      "T3": "three quarters of the way to the best alloy (T3)"}
OWN = ("stock", "consumables", "partners_services", "stages")        # a campaign's own money, by category
DIRECT = ("stock", "consumables", "partners_services")                # what a row's spend_to_target counts
LAB_CATS = ("capital_new", "capital_used", "facility", "labour")
LABS = {"vertical": "parallel", "conventional": "external"}
LNAME = {"vertical": "automated", "conventional": "conventional"}
PAIRS = (("lean", "lean"), ("reorder", "reorder"), ("reorder", "lean"), ("lean", "reorder"))   # (automated, conv)
PAIR_NAMES = {("lean", "lean"): "both ordering as they go", ("reorder", "reorder"): "both stocked",
              ("reorder", "lean"): "automated stocked, conventional lean",
              ("lean", "reorder"): "automated lean, conventional stocked"}
POL = {"fast": {"flaime_al": "heuristic", "onr_cu": "funnel"}, "bofn3": {"flaime_al": "BOFN", "onr_cu": "BOFN"},
       "pkgfn3": {"flaime_al": "pKGFN", "onr_cu": "pKGFN"}}
SNAME = {"reorder": "stocked", "lean": "lean"}
SHARE = {"flaime_al": 2.0 / 3.0, "onr_cu": 1.0 / 3.0}               # the lab's money, split as round 5's budgets were
EXP1, EXP1B = "arms_pre", "arms"
TIER_WORDS = {"1": "tier 1's (the baseline: twin tree e3d828c, every Dec 4 switch off, the queue without an end), to be "
                   "replaced by tier 1b's", "1b": "tier 1b's (the five Dec 4 switches on)"}
ATOM_LIMIT = 8                                                       # round5.ATOM_MANUAL: runs a week, people
_C: dict = {}


# ------------------------------------------------------------------------------------------------- rows and keys
def load_all(experiments=None) -> dict:
    """{group key: {seed: row}} over every experiment's rows (a configuration in two experiments counts once)."""
    A = {}
    for name in (experiments or B6.EXPERIMENTS):
        for r in B6.load(name):
            A.setdefault(B6.group_key(r["cfg"]), {}).setdefault(r["cfg"]["seed"], r)
    if experiments is None:
        _C["A"] = A
    return A


def _main_cfgs(dec4):
    return [B6._cfg(lab, LABS[lab], pol, stock, 0, **({} if dec4 else dict(dec4=False)))
            for lab in LABS for pol in B6.POLICIES for stock in ("reorder", "lean")]


def basis(A=None) -> str:
    """'1b' once all twelve of tier 1b's arms have ``MIN_SEEDS`` seeds, else '1' (``TWIN6_TIER`` forces one)."""
    t = os.environ.get("TWIN6_TIER", "").strip().lower()
    if t in ("1", "1b"):
        return t
    if A is None:
        A = _C.get("A")
    if A is not None:
        ok = all(len(A.get(B6.group_key(c), {})) >= MIN_SEEDS for c in _main_cfgs(True))
    else:                                          # before load_all: count tier 1b's rows on disk
        done = B6._done(EXP1B)
        ok = all(sum(1 for s in range(B6.N_SEEDS) if B6.run_id(dict(c, seed=s)) in done) >= MIN_SEEDS
                 for c in _main_cfgs(True))
    return "1b" if ok else "1"


def gk(lab, plan, policy, stock, **o):
    """An arm's group key on the current basis: tier 1's (``dec4=False``) until tier 1b's rows are in, unless the
    caller names ``dec4`` (or another option only round 6b's grid has)."""
    if "dec4" not in o and basis() == "1":
        o = dict(o, dec4=False)
    return B6.group_key(B6._cfg(lab, plan, policy, stock, 0, **o))


def rx(row) -> dict:
    """The row's round block (``r6`` for round 6 and round 6b)."""
    return row.get("r6") or row.get("r5") or {}


# ------------------------------------------------------------------------------------------------- targets
def targets() -> dict:
    """Round 6's targets: round 5's T1 and T2 (twin/bench2.py ``targets``, from round 2's oracle on the same
    synthetic truths), and T3, three quarters of the way from the state of the art to the oracle's best."""
    T = B2.targets()
    o = json.loads((B2.OUT / "oracle.json").read_text())
    T["T3"] = {k: round(o[k]["sota_utility"] + 0.75 * (o[k]["best_found"]["utility"] - o[k]["sota_utility"]), 4)
               for k in CAMPS}
    return T


TARGETS_WHY = (
    "Round 6 changed what limits the labs (money is tracked, not limited) but not the synthetic truths, the search "
    "spaces or round 2's oracle, so round 5's two targets keep their meaning and keep round 6 comparable with rounds "
    "3-5: T1, a new alloy that matches the best existing one (the best reference alloy's true utility), and T2, one "
    "halfway from there to the best alloy the oracle found. With no budget, a target is reached when the work gets "
    "there, and its cost is reported beside it (the campaign's own money on that day, and with the lab's money). T3, "
    "three quarters of the way, is new: in tier 1 the automated lab's BOFN and pKGFN reach T2 at most 24 days after "
    "T1 (Kaplan-Meier medians), because their first good alloy clears both, and they end at 0.81-0.82 (aluminium) and "
    "0.73-0.74 (copper) against the oracle's 0.855 and 0.757. T1 and T2 can't say how far past that first good alloy a "
    "lab gets; T3 can. It was chosen after seeing tier 1, so it is for Sterling to confirm or replace before tier 1b "
    "is read.")


# ------------------------------------------------------------------------------------------------- money
def _station_tables() -> dict:
    """Each lab's stations as the engine builds them (fee per job, rate per hour) and the service drift."""
    if "tabs" in _C:
        return _C["tabs"]
    from twin import campaign as C
    from twin import round6 as R6
    out = {}
    for lab, plan in LABS.items():
        cfg = B6._cfg(lab, plan, "fast", "reorder", 0, dec4=False)
        specs = {k: C.Spec(k, R6.REFERENCE_USD[k], B2.WIP[k], 0, 1.0, stock="reorder") for k in CAMPS}
        tw = R6.Twin6(specs, B6.make_policies("fast", 0), plan=plan, seed=0, horizon_days=int(HORIZON),
                      opts=cfg["opts"], pol_names=B6.pol_names("fast"))
        out[lab] = dict(st={k: (float(r.st.fee_usd), float(r.st.rate_usd_h)) for k, r in tw.fac4.res.items()},
                        drift=float(tw.campaigns["flaime_al"].market.sc.service_drift),
                        per_period={k: tuple(r.st.per_period) for k, r in tw.fac4.res.items() if r.st.per_period})
    _C["tabs"] = out
    return out


def late_fees(row) -> dict | None:
    """The fees a run was charged for bookings that start after day 730, by campaign and category, priced as
    ``Campaign6._route`` priced them: (fee + rate x hours) x (1 + drift) ** (start day / 365). None without its event
    log. The helpers (robot cell, operators), the HPC stream and the scale-up stages (paid when they start) cost
    nothing here."""
    rid = B6.run_id(row["cfg"])
    key = ("late", rid)
    if key in _C:
        return _C[key]
    p = VL / (row.get("events_file") or f"out/twin6/events/{rid}.json.xz")
    if not p.exists():
        _C[key] = None
        return None
    tab = _station_tables()[row["cfg"]["lab"]]
    st, g = tab["st"], 1.0 + tab["drift"]
    out = {k: dict(partners_services=0.0, consumables=0.0, n=0, latest_d=None) for k in CAMPS}
    ev = json.loads(lzma.decompress(p.read_bytes()))
    stk = (ev.get("round6") or {}).get("stock") or {}
    _C[("stockmax", rid)] = {k: (None if (stk.get(k) or {}).get("stockouts") is None else
                                 max((w for _, _, w in stk[k]["stockouts"]), default=0.0)) for k in CAMPS}
    for e in ev["events"]:
        if e["t0_h"] <= HORIZON * H or e["station"] in ("hpc", "robot", "operator") or \
                str(e.get("what") or "").startswith("stage"):
            continue
        o = out[e["campaign"]]
        fee, rate = st.get(e["station"], (0.0, 0.0))
        u = (fee + rate * (e["t1_h"] - e["t0_h"])) * g ** (e["t0_h"] / H / 365.0)
        o["consumables" if e["station"].endswith("@vcl") else "partners_services"] += u
        o["n"] += 1
        o["latest_d"] = max(o["latest_d"] or 0.0, e["t0_h"] / H)
    _C[key] = out
    return out


def own(row, camp, to730=True) -> dict:
    """A campaign's own money by category: booked (the row's totals, ``to730=False``) or to day 730 (less the fees of
    bookings that start after day 730; where the event log is missing, booked, and ``late_known`` says so)."""
    T = {c: float(rx(row)["spend"]["totals"]["campaigns"][camp].get(c, 0.0)) for c in OWN}
    if to730:
        lf = late_fees(row)
        if lf is not None:
            T["consumables"] -= lf[camp]["consumables"]
            T["partners_services"] -= lf[camp]["partners_services"]
        T["late_known"] = lf is not None
    T["total"] = sum(T[c] for c in OWN)
    return T


# ------------------------------------------------------------------------------------------------- days and dollars
def to_target(row, camp, tv):
    """(days to first reach the target, reached?), censored at the horizon."""
    return L3.to_target(row, camp, tv)


def usd_to_target(row, camp, tv):
    """(the campaign's own money on the day it first reached the target, reached?), censored at its own money as booked
    by the end of the run: the basis of a seed that got there, whose figure is as booked by that day (fees prepaid for
    later bookings in), so a censored seed is never below what it would have shown on any day it could have got
    there. Own money as the row's ``spend_to_target`` counts it: stock, consumables, partners and services. A target
    the engine didn't price (T3) is read off the weekly spend curve, linear between weeks."""
    c = row["campaigns"][camp]
    h = B2.hit(c["curve_new"], tv, 2)
    if h:
        for s in (c.get("spend_to_target") or {}).values():
            if s and abs(s["day"] - h[0]) < 1e-6:
                return float(s["direct_usd"]), True
        # a target the row didn't price (T3): the weekly spend curve at that day
        return float(_own_at(row, camp, h[0])), True
    o = own(row, camp, to730=False)
    return float(sum(o[k] for k in DIRECT)), False


def _own_at(row, camp, day):
    sp = rx(row)["spend"]
    d = np.array(sp["days"], float)
    v = np.sum([np.array(sp["campaigns"][camp][k], float) for k in DIRECT], axis=0)
    return float(np.interp(day, d, v))


def _lab_at(row, day):
    """The lab's money paid by ``day`` (capital new and used, facility, labour), from the weekly curve."""
    sp = rx(row)["spend"]
    d = np.array(sp["days"], float)
    return float(sum(np.interp(day, d, np.array(sp["lab"][k], float)) for k in LAB_CATS))


def arm_stats(arm, camp, tv, seeds=None) -> dict:
    """One arm, one campaign, one target: seeds that got there, the Kaplan-Meier median day, the best new alloy, own
    money to day 730 and to the target (median over the seeds that got there)."""
    seeds = sorted(arm) if seeds is None else seeds
    t = [to_target(arm[s], camp, tv) for s in seeds]
    xs, ok = [a for a, _ in t], [b for _, b in t]
    best = [arm[s]["campaigns"][camp]["best_new"] for s in seeds]
    spent = [own(arm[s], camp)["total"] for s in seeds]
    u = [usd_to_target(arm[s], camp, tv) for s in seeds]
    got = [a for a, b in u if b]
    return dict(n=len(seeds), hit=int(sum(ok)), median=L3.km(xs, ok), best_mean=float(np.mean(best)),
                best_se=float(np.std(best, ddof=1) / math.sqrt(len(best))) if len(best) > 1 else 0.0,
                spent_mean=float(np.mean(spent)), usd_median=float(np.median(got)) if got else None,
                days=[(float(a) if b else None) for a, b in zip(xs, ok)])


def factor(conv, vert, camp, tv, x="days", n_boot=2000, seed=0):
    """The conventional arm's Kaplan-Meier median (days, or own dollars to the target) over the automated arm's, on
    the seeds both have, with a paired bootstrap interval: like3b.factor with round 6's money. Also the paired
    difference (conventional minus automated) over the seeds where both got there, and in how many seeds each got
    there first (a seed where only one did counts for that one)."""
    seeds = sorted(set(conv) & set(vert))
    if len(seeds) < MIN_SEEDS:
        return None
    fn = to_target if x == "days" else usd_to_target
    tc = [fn(conv[s], camp, tv) for s in seeds]
    tv_ = [fn(vert[s], camp, tv) for s in seeds]
    xc, ec = np.array([a for a, _ in tc]), np.array([b for _, b in tc])
    xv, ev = np.array([a for a, _ in tv_]), np.array([b for _, b in tv_])
    mc, mv = L3.km(xc, ec), L3.km(xv, ev)
    f = L3._ratio(mc, mv)
    bound = None
    if not math.isfinite(mc) and math.isfinite(mv):
        bound = ("lower", float(np.max(xc)) / mv)
    elif math.isfinite(mc) and not math.isfinite(mv):
        bound = ("upper", mc / float(np.max(xv)))
    rng = np.random.default_rng(seed)
    n = len(seeds)
    boots = []
    for _ in range(n_boot):
        i = rng.integers(n, size=n)
        boots.append(L3._ratio(L3.km(xc[i], ec[i]), L3.km(xv[i], ev[i])))
    b = np.array([v for v in boots if not math.isnan(v)])
    lo, hi = AC._q(b, [0.025, 0.975]) if len(b) else (float("nan"),) * 2      # nearest rank: an infinite draw stays one
    both = ec & ev
    d = (xc - xv)[both]
    inf_c, inf_v = np.where(ec, xc, np.inf), np.where(ev, xv, np.inf)
    return dict(n=n, median_conv=mc, median_vert=mv, factor=f, bound=bound, lo=lo, hi=hi, hit_conv=int(ec.sum()),
                hit_vert=int(ev.sum()), n_both=int(both.sum()), diff_mean=float(d.mean()) if len(d) else None,
                diff_se=float(d.std(ddof=1) / math.sqrt(len(d))) if len(d) > 1 else None,
                v_first=int(np.sum(inf_v < inf_c)), c_first=int(np.sum(inf_c < inf_v)))


def _f(r, money=False):
    return "not enough seeds" if r is None else L3.fmt_factor(r, money=money)


def _cnt(r):
    return f"{r['hit_vert']}/{r['n']} vs {r['hit_conv']}/{r['n']}" if r else ""


def _d(v):
    return ">730" if v is None or not math.isfinite(v) else f"{v:.0f}"


def _usd(x):
    if x is None:
        return "-"
    a = abs(x)
    return (f"${x / 1e6:.2f}M" if a >= 1e6 else f"${x / 1e3:.0f}k" if a >= 1e4 else f"${x / 1e3:.1f}k" if a >= 1e3
            else f"${x:.0f}")


# ------------------------------------------------------------------------------------------------- comparisons
def four_way(A, T, n_boot=2000) -> list:
    """Each campaign, target and policy pairing: the four stockings, both labs nominal (round 6's decision windows,
    the derived atomizer cycle, used equipment from the market), days and own money to the target."""
    rows = []
    combos = [("fast", "fast"), ("bofn3", "bofn3"), ("pkgfn3", "pkgfn3")]
    for camp in CAMPS:
        for tn in TNS:
            tv = T[tn][camp]
            for pv, pc in combos:
                cells, money = {}, {}
                for sv, sc in PAIRS:
                    V = A.get(gk("vertical", "parallel", pv, sv), {})
                    Cv = A.get(gk("conventional", "external", pc, sc), {})
                    cells[f"{sv}|{sc}"] = factor(Cv, V, camp, tv, n_boot=n_boot)
                    if sv == sc:
                        money[f"{sv}|{sc}"] = factor(Cv, V, camp, tv, x="usd", n_boot=n_boot)
                if all(v is None for v in cells.values()):
                    continue
                rows.append(dict(camp=camp, target=tn, vert=pv, conv=pc, vert_name=POL[pv][camp],
                                 conv_name=POL[pc][camp], like=pv == pc, cells=cells, money=money))
    return rows


def policy_effect(A, T, n_boot=2000) -> list:
    """Within one lab and stock rule: the heuristic (aluminium) or the funnel (copper) against BOFN or pKGFN on the
    same seeds (the cheap policy's median over the optimizer's)."""
    out = []
    for lab, plan in LABS.items():
        for st in ("reorder", "lean"):
            F = A.get(gk(lab, plan, "fast", st), {})
            for pol in ("bofn3", "pkgfn3"):
                N = A.get(gk(lab, plan, pol, st), {})
                for camp in CAMPS:
                    for tn in TNS:
                        r = factor(F, N, camp, T[tn][camp], n_boot=n_boot)
                        if r:
                            out.append(dict(lab=lab, stock=st, policy=pol, camp=camp, target=tn, r=r))
    return out


def stock_effect(A, T, n_boot=2000) -> list:
    """Within one lab and policy: lean against stocked."""
    out = []
    for lab, plan in LABS.items():
        for pol in B6.POLICIES:
            S, Lr = A.get(gk(lab, plan, pol, "reorder"), {}), A.get(gk(lab, plan, pol, "lean"), {})
            for camp in CAMPS:
                for tn in TNS:
                    r = factor(Lr, S, camp, T[tn][camp], n_boot=n_boot)
                    if r:
                        out.append(dict(lab=lab, policy=pol, camp=camp, target=tn, r=r))
    return out


# ------------------------------------------------------------------------------------------------- the main arms
def main_keys(A=None) -> list:
    """The twelve arms on the current basis, as (key, lab, policy, stock)."""
    return [(gk(lab, LABS[lab], pol, st), lab, pol, st) for lab in LABS for pol in B6.POLICIES
            for st in ("reorder", "lean")]


def counters(A, key) -> dict:
    """Round 5's counters (``round5.counters``), mean over seeds."""
    arm = A.get(key, {})
    out = {}
    for camp in CAMPS:
        C = [rx(r)["counters"][camp] for r in arm.values()]
        out[camp] = {k: float(np.mean([c[k] for c in C])) for k in C[0]} if C else {}
    return out


QDAYS = (91, 182, 273, 364, 455, 546, 637, 728)                      # quarter ends on the weekly grid (day 0, 7 ...)


def spend(A, key) -> dict:
    """Money over time, cumulative at each quarter's end and at day 730, medians over seeds: each campaign's own by
    category (as booked: the late fees are in by day 730, ``late`` says how much) and the lab's by category."""
    arm = A.get(key, {})
    if not arm:
        return {}
    days = rx(next(iter(arm.values())))["spend"]["days"]
    idx = [days.index(d) for d in QDAYS] + [len(days) - 1]
    out = dict(days=list(QDAYS) + [730], campaigns={}, lab={},
               note="cumulative at each quarter's end on the weekly grid; the last point is the end of the run "
                    "(the weekly grid's day 735, after which nothing is charged), as booked")
    for camp in CAMPS:
        out["campaigns"][camp] = {cat: [float(np.median([rx(r)["spend"]["campaigns"][camp][cat][i] for r in
                                                         arm.values()])) for i in idx] for cat in OWN}
        out["campaigns"][camp]["total"] = [float(np.median([sum(rx(r)["spend"]["campaigns"][camp][cat][i] for cat in OWN)
                                                           for r in arm.values()])) for i in idx]
        lf = [late_fees(r) for r in arm.values()]
        out["campaigns"][camp]["late_fees_median"] = float(np.median(
            [x[camp]["consumables"] + x[camp]["partners_services"] for x in lf if x])) if any(lf) else None
        to = [own(r, camp) for r in arm.values()]
        out["campaigns"][camp]["to730_median"] = {cat: float(np.median([o[cat] for o in to])) for cat in OWN + ("total",)}
        out["campaigns"][camp]["booked_median"] = {cat: float(np.median([own(r, camp, False)[cat] for r in arm.values()]))
                                                   for cat in OWN + ("total",)}
    out["lab"] = {cat: [float(np.median([rx(r)["spend"]["lab"][cat][i] for r in arm.values()])) for i in idx]
                  for cat in LAB_CATS}
    out["lab"]["total"] = [float(np.median([sum(rx(r)["spend"]["lab"][cat][i] for cat in LAB_CATS)
                                            for r in arm.values()])) for i in idx]
    return out


def to_target_money(A, key, T) -> dict:
    """Own money to each target (the row's ``spend_to_target``: the campaign's stock, consumables, partners and
    services by that day; and with its 2 : 1 share of the lab's money paid by then, capital included), medians over
    the seeds that got there."""
    arm = A.get(key, {})
    out = {}
    for camp in CAMPS:
        for tn in TNS:
            d, w, n = [], [], 0
            for r in arm.values():
                s = (r["campaigns"][camp].get("spend_to_target") or {}).get(tn)
                if s:
                    d.append(s["direct_usd"])
                    w.append(s["with_fixed_usd"])
                    n += 1
                elif tn == "T3":
                    h = B2.hit(r["campaigns"][camp]["curve_new"], T[tn][camp], 2)
                    if h:
                        d.append(_own_at(r, camp, h[0]))
                        w.append(d[-1] + SHARE[camp] * _lab_at(r, h[0]))
                        n += 1
            out[f"{camp}|{tn}"] = dict(n=n, of=len(arm), direct_median=float(np.median(d)) if d else None,
                                       with_paid_lab_median=float(np.median(w)) if w else None)
    return out


def _online_d(row) -> dict:
    """Each build item's online day in this run (0 for a lab that builds nothing, or an item it owns)."""
    b = (row.get("r4") or {}).get("build") or {}
    return {k: float(v["online_h"]) / H for k, v in b.items() if v.get("online_h") is not None}


def _people_share(row) -> dict:
    """Each campaign's share of the hours booked on people (the operator role), the hands-on labour's split."""
    b = {k: 0.0 for k in CAMPS}
    for d in rx(row)["shared"].values():
        if d["role"] == "operator":
            for k, v in d["busy"].items():
                if k in b:
                    b[k] += float(sum(v))
    t = sum(b.values())
    return {k: b[k] / t for k in CAMPS} if t > 0 else dict(SHARE)


def fixed_costs(row, upto_d=HORIZON, from_online=True, camp=None) -> float:
    """The lab's fixed costs to day ``upto_d``, round 3's basis (twin/econ.py: each item's depreciation, service,
    electricity and floor space, the building's share for its floor, the open floor, the fixed staff), each item's
    from the day it is online (``from_online``; round 5 charged every item from day 0), plus the hands-on hours booked
    on people (the row's labour less the fixed staff). An item bought used is depreciated at what was paid for it
    (its service contract, utilities and floor are a new one's). With ``camp``, that campaign's part: its share of
    the fixed costs (2 : 1) and of the hands-on hours by the people's hours it booked."""
    from twin import econ as E
    built = row["cfg"]["lab"] == "vertical"
    fkey = "vertical_lab" if built else "proposed"
    on = _online_d(row) if (built and from_online) else {}
    used = ((rx(row).get("used") or {}).get("items") or {}) if built else {}
    tot = 0.0
    for it in E.items(fkey):
        a = E.item_annual(it)
        u = used.get(it.key)
        dep = a["capex"] * (float(u["usd_paid"]) / float(u["capex_new"]) if u and u.get("capex_new") else 1.0)
        yr = dep + a["service"] + a["utilities"] + a["space"] + a["space_capex"]
        t0 = on.get(it.key, 0.0) if from_online else 0.0
        tot += yr * max(0.0, upto_d - t0) / 365.0
    f = E.facility_key(fkey)
    open_yr = E.OPEN_FLOOR_M2[f][0] * (E.RATES["space_om_usd_m2_yr"][0] + E.RATES["space_capex_usd_m2_yr"][0])
    room_d = ((rx(row).get("room_h") or 0.0) / H) if (built and from_online) else 0.0
    tot += open_yr * max(0.0, upto_d - room_d) / 365.0
    staff = E.fixed_labour(fkey)
    sp = rx(row)["spend"]
    lab = np.interp(upto_d, np.array(sp["days"], float), np.array(sp["lab"]["labour"], float)) \
        if upto_d < HORIZON else float(sp["totals"]["lab"]["labour"])
    hands_on = max(0.0, lab - staff * upto_d / 365.0)
    fixed = tot + staff * upto_d / 365.0
    if camp is None:
        return fixed + hands_on
    return SHARE[camp] * fixed + _people_share(row)[camp] * hands_on


def economics(A, T) -> dict:
    """Round 3's economics on round 6's money, each arm and campaign: own money to day 730 (late fees out) and per new
    alloy tested, with the campaign's share of the lab's fixed costs (2 : 1) booked from the day each item is online
    and, for comparison, from day 0 as round 5 did; and to each target, own money plus that share accrued by then."""
    from twin import econ as E
    out = dict(fixed_per_year={lab: {k: round(v) for k, v in E.annual_cost(f).items()}
                               for lab, f in (("vertical", "vertical_lab"), ("conventional", "proposed"))}, arms={},
               basis="fixed costs: twin/econ.py's items (depreciation straight line over each item's life, service, "
                     "electricity, floor space and the building's share), the open floor and the fixed staff, from "
                     "the day each item is online (the space's open floor from the day the space is ready), an item "
                     "bought used depreciated at what was paid for it; shared between the campaigns 2 : 1. Plus the "
                     "hands-on hours booked on people, each campaign's own (by the operators' hours it booked).")
    for key, lab, pol, st in main_keys(A):
        arm = A.get(key, {})
        if len(arm) < MIN_SEEDS:
            continue
        d = dict(n=len(arm))
        fx_on = {s: fixed_costs(r) for s, r in arm.items()}
        fx_0 = {s: fixed_costs(r, from_online=False) for s, r in arm.items()}
        d["fixed_2y_median"] = dict(from_online=float(np.median(list(fx_on.values()))),
                                    from_day0=float(np.median(list(fx_0.values()))))
        for camp in CAMPS:
            per_on, per_0, per_c, n_al, o730 = [], [], [], [], []
            for s, r in arm.items():
                o = own(r, camp)["total"]
                n = r["campaigns"][camp].get("n_new_alloys", 0)
                o730.append(o)
                n_al.append(n)
                if n:
                    per_on.append((o + fixed_costs(r, camp=camp)) / n)
                    per_0.append((o + fixed_costs(r, from_online=False, camp=camp)) / n)
                    per_c.append(o / n)
            c = dict(own_730_median=float(np.median(o730)), new_alloys_mean=float(np.mean(n_al)),
                     per_alloy_median=float(np.median(per_on)) if per_on else None,
                     per_alloy_day0_median=float(np.median(per_0)) if per_0 else None,
                     per_alloy_campaign_only_median=float(np.median(per_c)) if per_c else None)
            for tn in TNS:
                vals = []
                for s, r in arm.items():
                    u, ok = usd_to_target(r, camp, T[tn][camp])
                    if not ok:
                        continue
                    day = to_target(r, camp, T[tn][camp])[0]
                    vals.append(u + fixed_costs(r, upto_d=day, camp=camp))
                c[tn] = dict(n=len(vals), of=len(arm), median=float(np.median(vals)) if vals else None)
            d[camp] = c
        out["arms"][key] = d
    return out


QUARTER_D = HORIZON / 8.0                 # the row's ``shared`` quarters


def _session_hours(row, st, d, cap) -> list:
    """What a partner capped at ``n`` sessions in every ``days`` (its ``per_period``) offered each quarter, in
    hours: the sessions its cap allows while it is online (n x days online / days) at its hours a session in this run
    (the row's monthly busy hours over its jobs). The row's own ``avail`` is calendar hours, as if the partner were
    the lab's around the clock, which makes a partner whose every session is taken look idle."""
    n, days = cap
    m = ((row.get("r4") or {}).get("monthly") or {}).get(st) or {}
    jobs, busy = float(sum(m.get("jobs") or [])), float(sum(m.get("busy") or []))
    per_job = busy / jobs if jobs > 0 else 1.0
    on = float(d.get("online_h") or 0.0) / H
    return [n * max(0.0, min((q + 1) * QUARTER_D, HORIZON) - max(q * QUARTER_D, on)) / days * per_job
            for q in range(len(d["avail"]))]


def shared(A, key) -> dict:
    """Each station role's use by campaign (unit-hours) against what it offered, by quarter, mean over seeds: the role
    as a whole (the lab's own stations and the outside routes of a role together) and each of its stations. A role
    binds when the role, or any one of its stations, is over 70 % used in some quarter: pooling an in-house station
    with an idle outside route can hide a station that is full. A partner capped at so many sessions in so many days
    offers those sessions, not its calendar (``_session_hours``); one whose cap spans more than a quarter (Ames: one
    in 300 days) is taken over the whole run, since a single session in a quarter is over that quarter's share. The
    robot cell (the automated lab's only role the conventional lab hasn't) is reported with the rest."""
    arm = A.get(key, {})
    if not arm:
        return {}
    tabs = _station_tables()
    agg, per = {}, {}
    for r in arm.values():
        caps = tabs[r["cfg"]["lab"]].get("per_period", {})
        for st, d in rx(r)["shared"].items():
            g = agg.setdefault(d["role"], dict(busy={}, avail=None, stations=set()))
            g["stations"].add(st)
            tot = None
            for camp, arr in d["busy"].items():
                b = g["busy"].setdefault(camp, np.zeros(len(arr)))
                b[:len(arr)] += np.array(arr) / len(arm)
                tot = np.array(arr, float) if tot is None else tot + np.array(arr, float)
            cap = caps.get(st)
            av = np.array(_session_hours(r, st, d, cap) if cap else d["avail"], float) / len(arm)
            g["avail"] = av if g["avail"] is None else g["avail"] + av
            q = per.setdefault(st, dict(busy=np.zeros(len(av)), avail=np.zeros(len(av)), external=d.get("external"),
                                        whole_run=bool(cap and cap[1] > QUARTER_D), cap=list(cap) if cap else None))
            if tot is not None:
                q["busy"][:len(tot)] += tot / len(arm)
            q["avail"] += av
    out = {}
    for role, g in sorted(agg.items()):
        tot = sum(g["busy"].values()) if g["busy"] else np.zeros_like(g["avail"])
        if all(per[st]["whole_run"] for st in g["stations"]):
            a_all = float(np.sum(g["avail"]))
            util = [float(np.sum(tot)) / a_all if a_all > 0 else None] * len(g["avail"])
        else:
            util = [float(b / a) if a > 0 else None for b, a in zip(tot, g["avail"])]
        sp = {}
        for st in sorted(g["stations"]):
            q = per[st]
            if q["whole_run"]:
                u = [float(np.sum(q["busy"]) / np.sum(q["avail"]))] if np.sum(q["avail"]) > 0 else []
            else:
                u = [float(b / a) for b, a in zip(q["busy"], q["avail"]) if a > 0]
            sp[st] = round(max(u), 3) if u else None
        top = max(((st, v) for st, v in sp.items() if v is not None), key=lambda kv: kv[1], default=(None, None))
        peak = max((u for u in util if u is not None), default=None)
        out[role] = dict(stations=sorted(g["stations"]), util=[None if u is None else round(u, 3) for u in util],
                         busy={c: [round(float(x), 1) for x in v] for c, v in g["busy"].items()},
                         avail=[round(float(x), 1) for x in g["avail"]],
                         share={c: round(float(np.sum(v) / max(np.sum(tot), 1e-9)), 3) for c, v in g["busy"].items()},
                         peak=peak, station_peaks=sp, busiest_station=top[0], busiest_station_peak=top[1],
                         session_caps={st: per[st]["cap"] for st in sorted(g["stations"]) if per[st]["cap"]},
                         binds=bool((peak is not None and peak > 0.7) or (top[1] is not None and top[1] > 0.7)))
    return out


CAUSE_NAMES = {"capacity": "capacity (a busy station, person or crucible)",
               "WIP limit": "WIP limit (lots already waiting for the first fabrication step)",
               "sign-off": "sign-off (a person's sign-off on a costly action)",
               "decision time": "decision time (results waiting for a person)",
               "policy waiting (results in flight)": "the policy waiting for results in flight",
               "seeding (literature search)": "seeding (the literature search)"}


def idle(A, key) -> dict:
    """Stretches of a week or more with no start at the pacing stations (the atomizer; the first fabrication step),
    days by cause, per seed."""
    arm = A.get(key, {})
    out = {}
    for camp in CAMPS:
        for grp in ("atomizer", "fab"):
            days, n = {}, 0
            for r in arm.values():
                for x in rx(r)["idle"]["stretches"][camp][grp]:
                    for cz, dd in (x.get("causes") or {x["cause"]: x["days"]}).items():
                        nm = CAUSE_NAMES.get(cz, cz)
                        days[nm] = days.get(nm, 0) + dd
                    n += 1
            tot = sum(days.values())
            out[f"{camp}|{grp}"] = dict(stretches_per_seed=n / max(len(arm), 1), idle_days_per_seed=tot / max(len(arm), 1),
                                        by_cause={k: round(v / max(len(arm), 1), 1)
                                                  for k, v in sorted(days.items(), key=lambda kv: -kv[1])})
    return out


def decisions(A, key) -> dict:
    """People's decisions (round 5's windows): who decides each campaign, and how many decisions were held for a
    review or a meeting and for how long, medians over seeds."""
    arm = A.get(key, {})
    if not arm:
        return {}
    out = dict(level=rx(next(iter(arm.values())))["decisions"]["level"], camps={})
    for camp in CAMPS:
        modes = sorted({rx(r)["decisions"]["modes"].get(camp) for r in arm.values()})
        cls = {}
        for r in arm.values():
            for c, v in ((rx(r)["decisions"].get("held") or {}).get(camp) or {}).items():
                cls.setdefault(c, []).append(v)
        out["camps"][camp] = dict(modes=modes, held={c: dict(n_median=float(np.median([x["n"] for x in v])),
                                                            median_days=float(np.median([x["median_days"] for x in v])),
                                                            max_days=float(np.max([x["max_days"] for x in v])),
                                                            seeds=len(v)) for c, v in cls.items()})
    return out


def crucibles(A, key) -> dict:
    """The pre-coated crucible pools: when each family's pool arrives, when the derived cycle can start (the cell
    integrated and the pool in), melts, and the runs that waited for a crucible; medians over seeds."""
    arm = A.get(key, {})
    out = {}
    for camp in CAMPS:
        F = [rx(r)["crucibles"]["families"][camp] for r in arm.values()]
        if not F:
            continue
        g = lambda k: [f[k] for f in F if f.get(k) is not None]
        out[camp] = dict(n_pool=float(np.median(g("n"))), arrive_d=float(np.median(g("arrive_d"))),
                         derived_cycle_start_d=float(np.median(g("derived_cycle_start_d")))
                         if g("derived_cycle_start_d") else None, melts=float(np.median(g("melts"))),
                         runs_waited=float(np.median(g("runs_waited"))), wait_h_total=float(np.median(g("wait_h_total"))),
                         wait_h_max=float(np.max(g("wait_h_max"))), late_d=float(np.median(g("late_d"))))
    cd = [rx(r)["crucibles"].get("cell_d") for r in arm.values()]
    out["cell_d"] = float(np.median([x for x in cd if x is not None])) if any(x is not None for x in cd) else None
    return out


def hpc(A, key) -> dict:
    """The HPC stream: its scale, cores and throughput, and each campaign's candidates evaluated and seen, its own
    simulations; means over seeds."""
    arm = A.get(key, {})
    hp = [rx(r).get("hpc") for r in arm.values() if rx(r).get("hpc")]
    if not hp:
        return {}
    out = {k: hp[0].get(k) for k in ("scale", "cores", "core_h", "keep", "add_per_day", "capacity_per_day")}
    out["utilization"] = float(np.mean([h.get("utilization", 0.0) for h in hp]))
    for camp in CAMPS:
        out[camp] = {f: float(np.mean([h["campaigns"][camp][f] for h in hp]))
                     for f in ("evaluated", "materialized", "own_sims", "designs_in_memory")}
    return out


def atom_weeks(A, key) -> dict:
    """Atomizer runs a week (the event logs' atomize bookings): each seed's busiest week, the weeks at or over the
    people's limit of 8 (``round5.ATOM_MANUAL``: the conventional lab always, the automated lab until its cell is
    integrated), and the busiest week while people run it."""
    arm = A.get(key, {})
    per = []
    for s, r in sorted(arm.items()):
        p = VL / (r.get("events_file") or "")
        if not p.is_file():
            continue
        cell = (r.get("r4") or {}).get("cell_h")
        wk = {}
        for e in json.loads(lzma.decompress(p.read_bytes()))["events"]:
            if e["station"] == "atomizer" and e.get("what") == "atomize" and e["t0_h"] < HORIZON * H:
                w = int(e["t0_h"] // (7 * H))
                wk[w] = wk.get(w, 0) + 1
        manual = {w: n for w, n in wk.items() if cell is None or (w + 1) * 7 * H <= cell}
        per.append(dict(seed=s, busiest=max(wk.values(), default=0), busiest_week=max(wk, key=wk.get) if wk else None,
                        manual_busiest=max(manual.values(), default=0),
                        weeks_at_limit=sum(1 for n in manual.values() if n >= ATOM_LIMIT),
                        weeks_over_limit=sum(1 for n in manual.values() if n > ATOM_LIMIT),
                        runs=sum(wk.values())))
    if not per:
        return {}
    return dict(limit=ATOM_LIMIT, seeds=len(per), busiest_max=max(p["busiest"] for p in per),
                manual_busiest_max=max(p["manual_busiest"] for p in per),
                manual_busiest_median=float(np.median([p["manual_busiest"] for p in per])),
                weeks_at_limit_median=float(np.median([p["weeks_at_limit"] for p in per])),
                weeks_over_limit_total=sum(p["weeks_over_limit"] for p in per),
                runs_median=float(np.median([p["runs"] for p in per])), per_seed=per)


# ------------------------------------------------------------------------------------------------- stock, look-back
def stock_wait_max(row, camp) -> float:
    """The longest a charge waited for stock in this run: from the event log's full list where it is kept (a row
    keeps its first 400 stockouts only), else from the row's."""
    late_fees(row)
    v = (_C.get(("stockmax", B6.run_id(row["cfg"]))) or {}).get(camp)
    if v is None:
        v = max((w for _, _, w in rx(row)["stock"][camp].get("stockouts", [])), default=0.0)
    return float(v)


def stock_summary(A, key) -> dict:
    arm = A.get(key, {})
    out = {}
    for camp in CAMPS:
        S = [rx(r)["stock"][camp] for r in arm.values()]
        if not S:
            continue
        out[camp] = dict(mode=S[0]["mode"], charges=float(np.mean([s["n_charges"] for s in S])),
                         short_frac=float(np.mean([s.get("charges_short_frac", 0) for s in S])),
                         wait_mean_d=float(np.mean([s.get("wait_mean_d", 0) for s in S])),
                         wait_p90_d=float(np.mean([s.get("wait_p90_d", 0) for s in S])),
                         wait_max_d=float(max((stock_wait_max(r, camp) for r in arm.values()), default=0.0)),
                         bought_usd=float(np.mean([s["bought_usd"] for s in S])),
                         left_usd=float(np.mean([s["left_usd"] for s in S])),
                         items_short={k: sum(1 for s in S if k in s["items_short"]) for k in
                                      sorted({k for s in S for k in s["items_short"]})})
    return out


def lookback(A, key, qs=(1.0, 0.9), period_w=8) -> dict:
    """The purchasing look-back for one arm: what should have been bought, and when, to avoid its stockouts.

    From what the campaigns actually used (every seed's weekly use of each item, ``r6.stock.<k>.use_weekly``), a
    schedule for each item that ran short: an order every ``period_w`` weeks, each placed one 90 % lead time (the
    engine's own lead, the ordering office's delay and a failed channel included: ``lead90``) before the week it
    should arrive, never before day 0,
    for the use until the next order arrives, net of what is on hand (the day-0 prestock and earlier orders) and at
    least the minimum order. The use is taken at the ``q`` quantile over seeds: 1.0 is the schedule that avoids every
    stockout that can be avoided in every seed (the heaviest seed's use, so the most left over); 0.9 leaves about one
    seed in ten short in a given week. A week is short when, by its end, a seed has used more than has arrived. Short
    weeks before the first order can arrive are **unavoidable** from day 0: only stock bought before the money arrives
    (or a faster channel) avoids them. The arm's own stockouts are the row's (``r6.stock``): charges that waited for
    stock, and the days they waited."""
    from twin import campaign as C
    from twin import supply
    arm = A.get(key, {})
    if len(arm) < MIN_SEEDS:
        return {}
    nw = int(math.ceil(HORIZON / 7.0))
    seeds = sorted(arm)
    z = 1.2816                                          # the 90 % point of a normal: lognormal lead times
    out = {}
    for camp in CAMPS:
        S = [rx(arm[s])["stock"][camp] for s in seeds]
        short_seeds = {}
        for st in S:
            for it in st.get("items_short", []):
                short_seeds[it] = short_seeds.get(it, 0) + 1
        U = {}
        for i, s in enumerate(seeds):
            for it, w in S[i]["use_weekly"].items():
                U.setdefault(it, np.zeros((len(seeds), nw)))[i, :] = (list(w[:nw]) + [0.0] * max(0, nw - len(w)))
        pre = dict(C.PRESTOCK[camp])
        if "graphite_crucible" in pre:              # round 6: the day-0 crucibles are coated-crucible stock
            from twin import round6 as R6
            pre[R6.ITEM.key] = pre.get(R6.ITEM.key, 0.0) + pre.pop("graphite_crucible")
        scheds = {}
        for q in qs:
            items, tot_usd, tot_left, tot_short, tot_unav = {}, 0.0, 0.0, 0.0, 0.0
            for it in sorted(short_seeds, key=lambda k: -short_seeds[k]):
                if it not in supply.ITEMS or it not in U:
                    continue
                v = _schedule(supply.ITEMS[it], np.cumsum(U[it], axis=1), float(pre.get(it, 0.0)), q, period_w, nw)
                v["seeds_short"] = short_seeds[it]
                items[it] = v
                tot_usd += v["usd_day0"]
                tot_left += v["left_usd_day0"]
                tot_short += v["weeks_short_mean"]
                tot_unav += v["weeks_short_unavoidable_mean"]
            scheds[f"{q:g}"] = dict(usd_day0=round(tot_usd, 2), left_usd_day0=round(tot_left, 2),
                                    item_weeks_short=round(tot_short, 2), item_weeks_unavoidable=round(tot_unav, 2),
                                    items=items)
        out[camp] = dict(mode=S[0]["mode"], qs=list(qs), period_w=period_w,
                         as_run=dict(charges=float(np.median([s["n_charges"] for s in S])),
                                     charges_short_frac=float(np.median([s.get("charges_short_frac", 0) for s in S])),
                                     stockouts=float(np.median([s["n_stockouts"] for s in S])),
                                     stockouts_first90=float(np.median([s.get("n_stockouts_first90", 0) for s in S])),
                                     days_waited=float(np.median([s["days_waited"] for s in S])),
                                     wait_mean_d=float(np.median([s.get("wait_mean_d", 0) for s in S])),
                                     bought_usd=float(np.median([s["bought_usd"] for s in S])),
                                     left_usd=float(np.median([s["left_usd"] for s in S]))),
                         schedules=scheds)
    return out


def lead90(I, n=40000) -> float:
    """The 90th percentile of an order's days to arrive as the engine draws them (``supply.Market.lead_time``, round
    5's ``_place``): the item's lognormal lead, ground shipping for hazmat, the ordering office's delay (its median
    and spread, and the chance of a lapsed order) and a failed first channel (``p_fail``, ``fail_days``). A commodity
    shock's longer leads and backorders depend on the run, and are left out: this is a floor."""
    key = ("lead90", I.key)
    if key not in _C:
        from twin import supply
        M = supply.Market
        rng = np.random.default_rng(20261205)
        lt = I.lead_days * np.exp(rng.normal(0.0, math.log(I.lead_gsd), n))
        if I.hazmat:
            lt = lt + rng.uniform(2.0, 5.0, n)
        lt = lt + M.OFFICE_MEDIAN_DAYS * np.exp(rng.normal(0.0, math.log(M.OFFICE_GSD), n))
        lt = lt + M.OFFICE_LAPSE_DAYS * (rng.random(n) < M.OFFICE_LAPSE_P)
        lt = lt + I.fail_days * (rng.random(n) < I.p_fail)
        _C[key] = float(np.quantile(lt, 0.9))
    return _C[key]


def _schedule(I, cum, p0, q, period_w, nw) -> dict:
    """One item's buying schedule against every seed's cumulative weekly use ``cum`` (seeds x weeks)."""
    l90 = lead90(I)
    lead_w = int(math.ceil(l90 / 7.0))
    arr = np.zeros(nw + lead_w + period_w + 2)
    arr[0] = p0
    orders, have, k = [], p0, 0
    while k * period_w < nw:
        a_k = k * period_w
        o_k = max(0, a_k - lead_w)
        g_k = o_k + lead_w
        g_next = max(lead_w, (k + 1) * period_w)
        need = float(np.quantile(cum[:, min(g_next, nw) - 1], q)) - have
        if need > 1e-9 and g_k < nw:
            qty = max(need, I.moq)
            arr[g_k] += qty
            have += qty
            orders.append((o_k * 7, qty))
        k += 1
    ca = np.cumsum(arr[:nw])
    n = cum.shape[0]
    short_w = [(cum[i] > ca + 1e-9) for i in range(n)]
    unav = [int(np.sum(sw[:min(lead_w, nw)])) for sw in short_w]
    n_short = [int(np.sum(sw)) for sw in short_w]
    fu = [float(np.argmax(cum[i] > p0 + 1e-9)) * 7 for i in range(n) if cum[i, -1] > p0 + 1e-9]
    usd = sum(qq for _, qq in orders) * I.price
    left = float(np.mean([max(0.0, have - cum[i, -1]) for i in range(n)])) * I.price
    merged = {}
    for d_, qq in orders:
        merged[d_] = merged.get(d_, 0.0) + qq
    return dict(name=I.name, unit=I.unit, lead_median_d=I.lead_days, lead90_d=round(l90, 1), prestock=p0,
                first_use_after_prestock_d=float(np.median(fu)) if fu else None,
                orders=[(int(d_), round(qq, 4)) for d_, qq in sorted(merged.items())], total_qty=round(have - p0, 4),
                usd_day0=round(usd, 2), weeks_short_mean=round(float(np.mean(n_short)), 2),
                weeks_short_unavoidable_mean=round(float(np.mean(unav)), 2), left_usd_day0=round(left, 2),
                use_median=round(float(np.median(cum[:, -1])), 4))


# ------------------------------------------------------------------------------------------------- used equipment
def used(A) -> dict:
    """What the automated lab bought used, from the market survey (issue 424): each item's price, days saved and
    faults over the seeds of each of its arms, and the survey's verdict on every station (``r6.used.stations``)."""
    out = dict(arms={}, stations={})
    for key, lab, pol, st in main_keys(A):
        if lab != "vertical":
            continue
        arm = A.get(key, {})
        per = {}
        for r in arm.values():
            for k, u in (rx(r).get("used") or {}).get("items", {}).items():
                per.setdefault(k, []).append(u)
        out["arms"][key] = {k: dict(name=us[0]["name"], n=len(us), faulty=sum(1 for u in us if u["fault"]),
                                    usd_paid=float(np.median([u["usd_paid"] for u in us])),
                                    usd_saved=float(np.median([u["usd_saved"] for u in us])),
                                    days_bought_median=float(np.median([u["days_bought"] for u in us])),
                                    days_bought_min=float(np.min([u["days_bought"] for u in us])),
                                    later_than_new=sum(1 for u in us if u["online_h"] > u["online_new_h"]),
                                    expected_days_saved=us[0]["expected_days_saved"], market=us[0]["market"])
                            for k, us in per.items()}
        if not out["stations"] and arm:
            out["stations"] = (rx(next(iter(arm.values()))).get("used") or {}).get("stations", {})
            out["source"] = (rx(next(iter(arm.values()))).get("used") or {}).get("source")
    return out


# ------------------------------------------------------------------------------------------------- the replay seed
def _pair_of(arm) -> dict | None:
    """The conventional arm with the same policy, stock rule and options as this automated arm."""
    A = _C.get("A")
    if A is None or not arm:
        return None
    c = next(iter(arm.values()))["cfg"]
    o = {k: v for k, v in (c.get("opts") or {}).items() if k != "lab"}
    other = "conventional" if c["lab"] == "vertical" else "vertical"
    key = B6.group_key(B6._cfg(other, LABS[other], c["policy"], c["stock"], 0, **dict(o, dec4=o.get("dec4", False))))
    return A.get(key)


def median_seed(arm, T, conv=None) -> dict | None:
    """The replay seed: the one seed near the median for both labs and both campaigns together. For each lab (the
    replayed arm, and the conventional lab's arm with the same policy and stock rule), each campaign and targets T1
    and T2, a seed's distance is how far its day to the target (730 if never) is from that arm's median, in
    interquartile ranges over seeds (at least 7 days). The seed whose largest distance of the eight is smallest is
    picked; ties go to the lower seed. Round 5 used the automated arm alone. A replay never changes seed: both labs
    and both campaigns are replayed on this one.

    ``arm`` is {seed: row}; ``conv`` is found from the loaded rows (``load_all``) unless given."""
    if conv is None:
        conv = _pair_of(arm)
    arms = {"auto": arm} if not conv else {"auto": arm, "conv": conv}
    seeds = sorted(set.intersection(*[set(a) for a in arms.values()]))
    if len(seeds) < MIN_SEEDS:
        return None
    D, med, iqr = {}, {}, {}
    for lab, a in arms.items():
        for camp in CAMPS:
            for tn in ("T1", "T2"):
                v = np.array([to_target(a[s], camp, T[tn][camp])[0] for s in seeds])
                k = (lab, camp, tn)
                D[k], med[k] = v, float(np.median(v))
                q1, q3 = np.percentile(v, [25, 75])
                iqr[k] = max(float(q3 - q1), 7.0)
    dist = {s: {f"{l}|{c}|{t}": round(abs(D[(l, c, t)][i] - med[(l, c, t)]) / iqr[(l, c, t)], 3)
                for (l, c, t) in D} for i, s in enumerate(seeds)}
    score = {s: max(v.values()) for s, v in dist.items()}
    best = min(seeds, key=lambda s: (score[s], s))
    i = seeds.index(best)
    rid = B6.run_id(arm[best]["cfg"])
    return dict(seed=best, score=score[best], labs=sorted(arms), events=f"out/twin6/events/{rid}.json.xz",
                days={f"{l}|{c}|{t}": float(D[(l, c, t)][i]) for (l, c, t) in D},
                medians={f"{l}|{c}|{t}": med[(l, c, t)] for (l, c, t) in D},
                iqr={f"{l}|{c}|{t}": iqr[(l, c, t)] for (l, c, t) in D},
                table=[dict(seed=s, score=score[s], dist=dist[s]) for s in sorted(seeds, key=lambda s: (score[s], s))])


# ------------------------------------------------------------------------------------------------- run
def run(n_boot=2000) -> dict:
    A = load_all()
    T = targets()
    tier = basis(A)
    S = dict(round=6, basis=dict(tier=tier, words=TIER_WORDS[tier],
                                 experiment=EXP1B if tier == "1b" else EXP1,
                                 twin_trees=sorted({(r.get("code") or {}).get("twin_tree", "?")[:7]
                                                    for k, _, _, _ in main_keys(A) for r in A.get(k, {}).values()})),
             targets=T, targets_why=TARGETS_WHY,
             targets_source="twin/bench2.py targets() (round 2's oracle, out/twin2/oracle.json); T3 = T1 + 0.75 x "
                            "(the oracle's best - T1)",
             min_seeds=MIN_SEEDS, horizon_days=HORIZON, n_seeds={k: len(v) for k, v in A.items()},
             four_way=four_way(A, T, n_boot), policy_effect=policy_effect(A, T, n_boot),
             stock_effect=stock_effect(A, T, n_boot))
    S["arms"] = {}
    for key, lab, pol, st in main_keys(A):
        arm = A.get(key, {})
        if len(arm) < MIN_SEEDS:
            continue
        ms = median_seed(arm, T) if lab == "vertical" else None
        S["arms"][key] = dict(n=len(arm), lab=lab, policy=pol, stock=st,
                              stats={f"{c}|{t}": arm_stats(arm, c, T[t][c]) for c in CAMPS for t in TNS},
                              counters=counters(A, key), spend=spend(A, key), to_target=to_target_money(A, key, T),
                              idle=idle(A, key), decisions=decisions(A, key), crucibles=crucibles(A, key),
                              hpc=hpc(A, key), stock_use=stock_summary(A, key), shared=shared(A, key),
                              atom_weeks=atom_weeks(A, key), median_seed=ms)
    S["economics"] = economics(A, T)
    S["used"] = used(A)
    S["lookback"] = {key: lookback(A, key) for key, lab, pol, st in main_keys(A)}
    rep = gk("vertical", "parallel", "bofn3", "reorder")
    S["replay"] = dict(arm=rep, conv_arm=gk("conventional", "external", "bofn3", "reorder"),
                       rule=" ".join(median_seed.__doc__.split("\n\n")[0].split()),
                       pick=(S["arms"].get(rep) or {}).get("median_seed"))
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "like6.json").write_text(json.dumps(B2._jsonable(S), default=lambda o: sorted(o) if isinstance(o, set)
                                               else str(o)))
    from twin import tables6
    (OUT / "tables6.md").write_text(tables6.tables(S))
    return S


if __name__ == "__main__":
    s = run()
    print(f"like6.json: basis tier {s['basis']['tier']}, {len(s['arms'])} arms; tables6.md written")
