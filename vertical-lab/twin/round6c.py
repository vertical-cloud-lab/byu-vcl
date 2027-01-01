"""Round 6c of the twin: round 6b with Sterling's answers to round 6's six decisions (PR 427, 2026-12-05 21:30 UTC).

His comment answered the six decisions the round 6 write-up left open (notes/twin_round6.md, 13.14). Three change the
model and are switches of ``opts['r6c']`` (``R6C``: ``True`` turns all three on, a dict turns single ones off); two
change the grid (twin/bench6.py); one is a sensitivity:

1. **Used equipment by a trade-off** (``used``, ``used_rule6c``, ``build_schedule6c``). A station is bought used when
   what it saves in money and in days the campaigns feel is worth it: at least 20 % cheaper and 15 days sooner, about
   the same price but much sooner (30 days), or much cheaper (40 %) at about the same date (``TRADE``), on the line
   through those three. Days count by how much the station binds (``BIND_U``: its utilization in tier 1, the
   atomizer, the MX-Lab and the operators binding, most instruments idle). Each used unit is discounted by the chance
   it works as the lab needs it, by its source and kind (``P_DUD``, ``KIND``): a dud is found at its checkout, the
   lab gets back part of what it paid (``RECOVERY``) and buys new from that day. Within North America the lab can
   collect it itself (``PICKUP``: a rented truck or a flatbed, two people, riggers at the seller's for heavy
   machines), as an option beside freight. A station bought partly used waits for its new parts *while* its used
   parts are repaired, not after (round 6 added the two). The market is issue 424's survey refreshed on 2026-12-05
   (``MARKET6C``: the earlier listings and the new ones, ``out/twin6/market6c/``).
2. **Noise becomes heteroscedastic** (``hetero``, with round 6b's ``noise`` on): its size depends on where the inputs
   are and on the measurement (``HETERO``): part-to-part scatter grows toward the process window's limits, every
   reading has an absolute floor beside its relative error (so the relative error grows at low signal: a two-component
   error model), the screening instruments (the PIP, the corrosion screen, nanoindentation) scatter more than the full
   tests they stand in for, and an atomizer run's usable powder scatters more toward its settings' limits. Each scale
   says what it rests on.
3. **Metal is never waited for** (``stock``; the grid's stock rule ``generous``): every metal item is stocked on a
   reorder point that covers the 99th percentile of its lead (the purchasing office's delays and a failed first
   channel included) at 1.5 times the most any tier 1 run used in a month, capped at what the atomizer and the DED
   can consume at full rate (``GEN``, ``STOCK_PEAK``); the opening stock is on the shelf at t = 0. The lean rule, which
   orders each charge's metal when the charge needs it, waits by construction and leaves the grid. The atomizer's
   plates and hBN nozzles, the crucibles and argon keep round 5's reorder rule unless ``consum`` is on (below).

**Round 6d** (Sterling's answers to round 6c's three open decisions, PR 427, 2026-12-09) adds a fourth switch:

4. **The consumables never run out either** (``consum``, ``CONSUM``): argon, the atomizer's plates, the coated
   crucibles, the hBN nozzles and the BN spray are stocked the way ``stock`` stocks metal (a reorder point at the 99th
   percentile of the whole lead, 1.5 times tier 1's busiest month capped at the full rate, ``STOCK_PEAK_CONS`` and
   ``full_rate_cons``), with the opening stock on the shelf at t = 0, the crucibles in rotation included
   (``Facility6c._pool_on_shelf``). Every round 6c run records each consumable's use, stock over time, orders, money
   and waits (``Campaign6c.cons_report``, ``report6c``'s ``consumables``, each readout's), beside metal's. The BN spray
   is the pilot's fifth item short (automated copper), so it is in. With the opening plates and nozzles on the shelf at
   t = 0, buying them 60 days earlier (``pre0``) changes nothing: decision 6's sensitivity is moot and leaves the grid.

**Round 6e** (Sterling's answers to round 6d's decisions, PR 427, 2026-12-09) changes what ``consum`` stocks to and
adds a fifth switch:

* **The consumables are sized from the lab's own use** (``CONS_USE``, ``consum``'s rule ``use``): each one's planning
  rate is the most that lab's campaign used of it in any 52 weeks of every run measured with its policy (tier 1's,
  and round 6d's pilot for the heuristic and the funnel), never above the full rate, or 1.5 times the lab's own
  recent rate when that is higher (metal's margin on round 5's ``_rate``: the last 60 days blended with the prior,
  or the last 30 days if higher). The reorder point still covers the lead's 99th percentile and the opening stock is
  still on the shelf at t = 0. Round 6d's rule (1.5 times tier 1's busiest month, capped at 1.5 times the full rate)
  stays as ``opts['cons_rule'] = 'cap'``, so a pilot can price the change on the same draws.
* **The lab learns from cold melts** (``cold``, ``COLD``): a failed atomizer run the lab reads as caused by its inputs
  (round 6b's diagnosis) is checked for a freeze, the cold-melt term's share of its failure chance
  (``physics.atomize``), drawn from a stream of its own. A freeze read as a cold melt is data: the lab melts that alloy,
  and every alloy like it, at least 75 K hotter than the melt that froze, raising the floor again at each freeze it
  reads, never above the induction module's 1,300 degC (``_melt_tl``: only freezes seen before each pour count); the
  lot's next cup is poured hotter (a redo) instead of the lot stopping; the frozen run stays in the atomize node's
  data. Alloys like it carry at least as much of each element that raises the liquidus, less 20 % of its range.

``T3`` stays (decision 4). **No stopping rule** (decision 5): each lab runs to the end of its horizon, five years for
the grid and ten for the decade run (twin/bench6.py ``DAYS6C``, ``DECADE``). So that a run's first two years are the
same whatever its length, every round 6c run draws its market and its breakdowns as if it ran ten years
(``DRAW_DAYS``): a 2-, 3-, 5- or 10-year run of one seed is the same run, stopped at different days, and the grid's
2- and 3-year readouts (``readouts``) are exactly what shorter runs would give. **Buying before day 0** (decision 6,
a sensitivity only): ``opts['pre0'] = dict(days=60)`` orders the atomizer's plates and the hBN nozzles 60 days before
t = 0.

Everything is simulated.
"""
from __future__ import annotations

import bisect
import csv
import dataclasses
import hashlib
import itertools
import math
from pathlib import Path

import numpy as np

from twin import campaign as C
from twin import round4 as R4
from twin import round5 as R5
from twin import round6 as R6
from twin import round6b as R6B
from twin import keyed7 as K7
from twin import spaces, supply, thermo

H, WEEK = 24.0, 168.0
HERE = Path(__file__).resolve().parent
MARKET6C = HERE.parent / "out" / "twin6" / "market6c"
MARKET6C_CSV = MARKET6C / "summary.csv"

NOTES6C = dict(t="2026-12-05", pr=427, by="sgbaird", comment=7445722713,
               text="Round 6: my answers to your six decisions: 1. used equipment by a trade-off (cheaper and sooner, "
                    "the same price and much sooner, or much cheaper at about the same date), sooner judged by what it "
                    "does to the campaign, each item discounted by the chance it works, every kind of seller, picking "
                    "it up ourselves within the US, the partly-used arithmetic fixed; 2. failures, seeding, EBSD and "
                    "the queue on, noise heteroscedastic; 3. never wait for metal, zero metal-wait days, supply off; "
                    "4. keep T3; 5. no stopping rule: five years reported at 2, 3 and 5, and a decade run to 1, 2 and "
                    "5 % of the oracle's best; 6. buying plates and nozzles 60 days before t = 0 as a sensitivity")

NOTES6D = dict(t="2026-12-09", pr=427, by="sgbaird",
               text="Round 6d: the remaining consumables never run out (argon, the atomizer's plates, the crucibles "
                    "and the hBN nozzles), treated as decision 3 treats metal: reordered at the 99th percentile of "
                    "the whole lead, the opening stock on the shelf at t = 0; their use, stock over time, reorders "
                    "and spend tracked in each row and reported beside metal; pre60 stays a sensitivity unless this "
                    "makes it moot; the decade's cheap arms on Actions and the automated networks' on BYU's "
                    "supercomputer; like6/tables6 for round 6c after the grid's waves")

NOTES6E = dict(t="2026-12-09", pr=427, by="sgbaird", comment=7543220913,
               text="Round 6e: the consumables (argon, the atomizer's plates, the crucibles, the hBN nozzles) still "
                    "never run out and are still tracked, but each one's reorder point and order size are planned "
                    "from the lab's own rate of use, not metal's cap; nocons in tier 2 (the grid with consumables "
                    "allowed to run out, paired by seed, 16 seeds); the lab learns from cold melts: a melt that fails "
                    "cold is data, the policy learns that the region fails, and the furnace setpoint may be raised "
                    "for alloys like it, within the furnace's real limit")

R6C = ("used", "hetero", "stock", "consum", "cold", "uncap", "think")
# Round 6f's threshold: SAASBO keeps its SAAS GP while a suggestion takes at most this many hours on the reference
# machine (twin/opt/think6.py ``REF``), and switches to the default GP for good once the next one would take longer
# (notes/twin_round6.md, section 17). Half an hour is about a quarter of the automated atomizer's aluminum run
# (2.2 h, round5.ATOM_RUN_H) and a sixth of its copper run (3.4 h): a suggestion longer than that holds the lab's
# bottleneck idle for a large share of a run whenever the next run waits on it
SAAS_MAX_H = 0.5
DRAW_DAYS = 3652                # every round 6c run draws ten years of market and breakdowns (prefix-identical runs)
READOUT_DAYS = (730, 1096, 1826, 3652)          # two, three, five and ten years
WITHIN = (0.05, 0.02, 0.01)       # the decade run: within 5, 2 and 1 % of the oracle's best


def r6c_of(opts) -> dict:
    """The round 6c switches a run's options ask for: ``{}`` (round 6b) or every switch, on or off."""
    v = (opts or {}).get("r6c")
    if not v:
        return {}
    if v is True:
        return {k: True for k in R6C}
    return {k: bool(v.get(k, True)) for k in R6C}


# ------------------------------------------------------------------------------------------------- 1: used equipment
# The trade-off. s: the expected saving as a share of the new price (the used price delivered or collected, a fault's
# repair, a dud's loss and the new unit bought after it, all in expectation); d: the expected days sooner the station is
# online (negative: later), weighted by how much the station binds (w, below). Buy used when
#     s / s_ref + w d / d_ref >= score       and       d >= -max_late_d
# The line passes through Sterling's three examples: 20 % cheaper and 15 days sooner (1 + 1 = 2), the same price and
# 30 days sooner, 40 % cheaper on the same day. The second condition keeps a cheap used unit of an idle station from
# arriving months late: never more than 30 days later in expectation, however little the station binds.
TRADE = dict(s_ref=0.20, d_ref=15.0, score=2.0, max_late_d=30.0,
             source="Sterling on PR 427 (2026-12-05): 'at least 20 % cheaper and at least 15 days sooner; or about the "
                    "same price but much sooner; or much cheaper with about the same lead time'; 'much' read as twice "
                    "the first example (30 days, 40 %); the 30-day cap on lateness is ours")
# How much a day of each in-house station matters: its utilization in the automated lab in tier 1 (the peak quarter
# from the third on, median over the 96 runs of both stock rules and all three policies; out/twin6/checks/r6c/
# inputs.py at tree e3d828c), mapped to a weight w = clip((u - 0.2) / 0.6, 0.1, 1): idle (u <= 0.2) counts a tenth,
# binding (u >= 0.8) counts in full. The robot cell's items count in full: every automated route waits for the cell.
BIND_U = {"atomizer": 0.928, "byu_icpms@vcl": 0.091, "byu_sem@vcl": 0.378, "density@vcl": 0.014,
          "doser@vcl": 0.324, "edm@vcl": 0.105, "furnace@vcl": 0.028, "hardness@vcl": 0.056, "operator": 0.742,
          "pip@vcl": 0.123, "prep@vcl": 0.385, "psd@vcl": 0.027, "shop@vcl": 0.204, "sieve@vcl": 0.083,
          "tensile@vcl": 0.017, "tensile_hot@vcl": 0.0, "utah_midi@vcl": 0.211, "utah_mxlab@vcl": 0.925,
          "xrd@vcl": 0.0}
BIND = dict(u_lo=0.2, u_hi=0.8, w_min=0.1, cell=1.0,
            source="tier 1's rows (runs/arms_pre.jsonl.xz): r6.shared, busy over available hours by quarter; "
                   "checks/r6c/inputs.json")


def trade_score(s: float, d: float, w: float = 1.0) -> float:
    """The trade-off's score: ``s`` the saving's share of the new price, ``d`` the days sooner, ``w`` their weight."""
    return s / TRADE["s_ref"] + w * d / TRADE["d_ref"]


def trade_ok(s: float, d: float, w: float = 1.0) -> bool:
    return trade_score(s, d, w) >= TRADE["score"] - 1e-9 and d >= -TRADE["max_late_d"]


def bind_w(k: str) -> float:
    """The weight of a day for item ``k``: the most any station it gates binds (the cell's items: 1)."""
    if k in R4.CELL:
        return BIND["cell"]
    ws = [BIND["w_min"]]
    for st, its in R4.STATION_ITEMS.items():
        if k in its:
            u = BIND_U.get(st, BIND_U.get(st.split("@")[0], 0.0))
            ws.append(min(max((u - BIND["u_lo"]) / (BIND["u_hi"] - BIND["u_lo"]), BIND["w_min"]), 1.0))
    return max(ws)


# The chance a used unit can't be made to work as the lab needs it (a dud: beyond repair at a sane price, the wrong
# configuration, a licence that won't transfer), by the listing's condition (its source), times its kind's factor.
# A repairable fault is round 6's ``p_fault`` (market6.P_FAULT) and stays. Assumed, ordered by what the seller stands
# behind: a refurbisher's warranty covers a dud (replaced or refunded), a dealer's 'tested' comes with a short return
# window, an auction or surplus sale is as-is, where-is. Sources for the warranties and returns: market6c/params.md.
P_DUD = {"refurbished_warranty": 0.02, "warranty": 0.03, "refurbished": 0.05, "new_surplus": 0.03, "tested": 0.06,
         "used": 0.10, "as_is_tested": 0.12, "as_is": 0.20}
KIND = {"parcel": 0.5, "bench": 0.5, "bench_heavy": 0.5, "bench_sens": 1.5, "floor": 0.8, "floor_sens": 1.5,
        "floor_heavy": 0.8, "machine": 1.0, "machine_light": 1.0, "vlm": 1.0}
KIND_SRC = ("assumed: simple bench tools (furnaces, saws, presses, polishers, shakers) half the rate; vacuum and X-ray "
            "instruments (SEM, XRD, XRF, ICP-MS, EDS, EBSD, particle sizers, nanoindenters) 1.5 times, for their "
            "sources, pumps, detectors and software licences; frames, gloveboxes and hoods 0.8; machines and robots 1")
# what the lab gets back from a dud: the price, less what it can't recover (a warranty refund, a return within the
# window, a resale for parts)
RECOVERY = {"refurbished_warranty": 0.9, "warranty": 0.8, "refurbished": 0.5, "new_surplus": 0.5, "tested": 0.5,
            "used": 0.3, "as_is_tested": 0.2, "as_is": 0.15}
P_DUD_SRC = ("assumed per source (refurbished with a warranty 2 %, tested 6 %, 'used' 10 %, as-is or auction 20 %), "
             "times the kind's factor (KIND), capped at 40 %; a dud is found at the checkout, the lab recovers "
             "RECOVERY of the price and orders the station new that day; no failure-rate data for used lab "
             "equipment was found (market6c/params.md)")
COND_SHARE = {"share_refurb_or_warranty": "refurbished_warranty", "share_tested": "tested", "share_used": "used",
              "share_as_is": "as_is", "share_new_surplus": "new_surplus"}

# Collecting it ourselves (Sterling: 'within the United States, we could go and pick it up ourselves ... even for very
# large pieces of equipment'): two people drive a rented truck (a box truck with a liftgate, or a pickup and a flatbed
# or gooseneck trailer for a frame or a machine) to the seller and back, with riggers hired at the seller's to load a
# heavy one. Days: the drive both ways at 500 miles a day, a day to load (two for a machine). Cost: the rental, its
# miles, fuel, two people's hours and travel, the riggers, the cargo cover. It replaces the freight and its transit
# (market6.FREIGHT, LEAD['transit']): the seller's handling stays. Not offered for the Kardex Shuttles (taken down and
# re-erected by certified fitters) or from overseas. A sensitive instrument moved without an air-ride truck carries a
# higher chance of a repairable fault (``fault_add``).
PICKUP = dict(miles_per_day=500.0, road_factor=1.25, load_d={"machine": 2.0, "floor_heavy": 1.5, "*": 1.0},
              truck_day={"machine": 760.0, "floor_heavy": 260.0, "*": 95.0},
              truck_mile={"machine": 0.20, "floor_heavy": 0.20, "*": 0.14},
              fuel_mile=0.55, people=2, hours_day=10.0, rate_h=40.0, per_diem=181.0,
              riggers={"machine": 4000.0, "floor_heavy": 1800.0, "floor": 800.0, "floor_sens": 800.0, "*": 0.0},
              cover=300.0, fault_add={"bench_sens": 0.05, "floor_sens": 0.05, "*": 0.0}, none=("vlm",),
              default_km=1500.0,
              source="market6c/params.md (2026-12-05): a 26 ft box truck with a liftgate at the GSA schedule's "
                     "$95 a day and $0.14 a mile (Enterprise); for a 1-2 t frame a one-ton pickup ($68 a day, $0.20 "
                     "a mile on a university contract) and a gooseneck trailer (from $185); a 2-5 t machine needs a "
                     "Class A licence when the trailer is rated over 10,000 lb, so a hired CDL driver is added "
                     "($500 a day, assumed); diesel $5.47 a gallon (EIA, week of 2026-11-30) at about 10 mpg loaded; "
                     "500 miles a day; two people at a loaded $40 an hour (assumed) and the GSA per diem ($181, "
                     "FY2027); riggers at the seller's $1,600-1,800 for a 1-1.4 t machine and $2,500-5,000 for one "
                     "under 5,000 lb (crew rates and a cost guide), so $1,800 for a frame and $4,000 for a 2-5 t "
                     "machine; rental cargo cover stops at $12,500-25,000, so an instrument rides on the "
                     "university's own policy ($300, assumed); the median distance of the station's North American "
                     "listings from Provo; auctions give the buyer 3-15 days to remove and load it (GovDeals)")


def load_market6c(path=None) -> dict:
    """The refreshed survey's station rows (round 6's reader), with each station's condition shares and the median
    distance of its North American listings."""
    p = Path(path) if path is not None else MARKET6C_CSV
    m = R6.load_market(p)
    if not p.exists():
        return m
    with p.open(newline="") as fh:
        for row in csv.DictReader(fh):
            k = row.get("station")
            if k not in m or row.get("component", "") not in ("", "(station)"):
                continue
            for f in list(COND_SHARE) + ["share_as_is", "wt", "freight_rigging_usd", "n_north_america"]:
                v = row.get(f, "")
                if f == "wt":
                    m[k]["wt"] = v
                elif v not in ("", None):
                    try:
                        m[k][f] = float(v)
                    except ValueError:
                        pass
    km = _na_km(p.parent / "listings.csv")
    for k, d in km.items():
        if k in m:
            m[k]["na_km"] = d
    return m


def _na_km(p: Path) -> dict:
    if not p.exists():
        return {}
    by = {}
    with p.open(newline="") as fh:
        for r in csv.DictReader(fh):
            if r.get("region") in ("US", "CA") and r.get("keep", "1") not in ("0", "false", "False"):
                try:
                    by.setdefault(r["station"], []).append(float(r["dist_km"]))
                except (TypeError, ValueError, KeyError):
                    pass
    return {k: float(np.median(v)) for k, v in by.items() if v}


def market6c_sha256(path=None):
    p = Path(path) if path is not None else MARKET6C_CSV
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None


def p_dud(p: dict, wt: str) -> float:
    """The chance a used unit of this station is a dud: its listings' mix of sources (the survey's condition shares;
    'used' where it says nothing), times its kind's factor."""
    shares = {COND_SHARE[f]: float(p.get(f) or 0.0) for f in COND_SHARE}
    tot = sum(shares.values())
    if tot <= 1e-9:
        base, rec = P_DUD["used"], RECOVERY["used"]
    else:
        base = sum(P_DUD[c] * v for c, v in shares.items()) / tot
        rec = sum(RECOVERY[c] * v for c, v in shares.items()) / tot
    return min(base * KIND.get(wt or "", 1.0), 0.4), rec


def pickup(p: dict, wt: str) -> dict | None:
    """Collecting a North American unit ourselves: its cost, the weeks it replaces freight's transit with, and the
    added chance of a repairable fault. None where it isn't offered."""
    if not wt or wt in PICKUP["none"] or float(p.get("n_north_america") or 0) < 1:
        return None
    km = float(p.get("na_km") or PICKUP["default_km"])
    miles = km * 0.621371 * PICKUP["road_factor"]
    drive_d = 2.0 * math.ceil(miles / PICKUP["miles_per_day"])
    days = drive_d + PICKUP["load_d"].get(wt, PICKUP["load_d"]["*"])
    g = lambda d: d.get(wt, d["*"])
    usd = (g(PICKUP["truck_day"]) * days + (g(PICKUP["truck_mile"]) + PICKUP["fuel_mile"]) * 2 * miles
           + PICKUP["people"] * (PICKUP["hours_day"] * PICKUP["rate_h"] + PICKUP["per_diem"]) * days
           + g(PICKUP["riggers"]) + PICKUP["cover"])
    return dict(km=round(km), days=days, usd=round(usd, 0), weeks=days / 7.0, fault_add=g(PICKUP["fault_add"]))


def _option(k, p, it_capex, new_on, wt, pick=None) -> dict:
    """One way of buying item ``k`` used (freight, or collected), in expectation: (saving share, days sooner)."""
    lead_w, inst_w, com_w, _ = R4.BUILD[k]
    Rm = R5.USED["room_expected_d"] * H
    pd, rec = p_dud(p, wt)
    pf = min(float(p["p_fault"]) + (pick["fault_add"] if pick else 0.0), 0.95)
    lw_used = float(p.get("lead_w_used_parts", p["lead_w"]))
    lw_new_parts = p.get("new_parts_lead_w")
    fr_usd = float(p.get("freight_rigging_usd") or 0.0)
    qty = max(it_capex / max(float(p.get("new_price_usd") or it_capex), 1.0), 1.0)
    price = float(p["price_frac"]) * it_capex
    if pick:                                     # collected: no freight, no transit; the trip instead
        lw_used = max(lw_used - R6M_TRANSIT_NA + pick["weeks"], 0.0)
        price = max(price - fr_usd * qty, 0.0) + pick["usd"]
    # on site: the used parts (repaired if faulty) and, for a station bought partly used, its new parts at once
    arr_used = (R4.PO_W + lw_used) * WEEK + pf * float(p["refurb_w"]) * WEEK
    arr = max(arr_used, (R4.PO_W + float(lw_new_parts)) * WEEK) if lw_new_parts not in (None, "") else arr_used
    on_ok = max(arr, Rm) + (inst_w + com_w + float(p["extra_com_w"])) * WEEK
    t_dud = max(arr, Rm) + (inst_w + float(p["extra_com_w"])) * WEEK            # found at the checkout
    on_dud = max(t_dud + lead_w * WEEK, Rm) + (inst_w + com_w) * WEEK          # then bought new
    on_used = (1 - pd) * on_ok + pd * on_dud
    cost_ok = price + pf * float(p["refurb_frac"]) * it_capex
    cost_dud = price * (1 - rec) + pf * float(p["refurb_frac"]) * it_capex + it_capex
    cost = (1 - pd) * cost_ok + pd * cost_dud
    s = 1.0 - cost / it_capex
    d = (new_on - on_used) / H
    return dict(s=s, d=d, p_dud=pd, recovery=rec, p_fault=pf, price=price, cost=cost, on_used_h=on_used,
                pickup=pick)


R6M_TRANSIT_NA = 1.0              # market6.LEAD['transit']['NA']: what collecting it replaces


def used_rule6c(k: str, p: dict, it_capex: float) -> dict:
    """The trade-off rule for item ``k`` with the market's numbers ``p`` (``R6.used_params``), in expectation: the
    best of freight and (in North America) collecting it ourselves, scored as ``TRADE`` says."""
    lead_w, inst_w, com_w, _ = R4.BUILD[k]
    Rm = R5.USED["room_expected_d"] * H
    new_on = max(lead_w * WEEK, Rm) + (inst_w + com_w) * WEEK
    wt = p.get("wt") or ""
    w = bind_w(k)
    opts = [("freight", _option(k, p, it_capex, new_on, wt))]
    pk = pickup(p, wt) if p.get("ok") else None
    if pk:
        opts.append(("pickup", _option(k, p, it_capex, new_on, wt, pk)))
    best = None
    for name, o in opts:
        o["score"] = trade_score(o["s"], o["d"], w)
        o["ok"] = bool(p.get("ok")) and trade_ok(o["s"], o["d"], w)
        o["how"] = name
        if best is None or (o["ok"], o["score"]) > (best["ok"], best["score"]):
            best = o
    return dict(ok=best["ok"], how=best["how"], w=round(w, 3), saving=round(best["s"], 4),
                days_sooner=round(best["d"], 1), score=round(best["score"], 3), p_dud=round(best["p_dud"], 4),
                recovery=round(best["recovery"], 3), p_fault=round(best["p_fault"], 4),
                expected_usd=round(best["cost"], 0), pickup=best["pickup"],
                options={n: dict(saving=round(o["s"], 4), days_sooner=round(o["d"], 1), score=round(o["score"], 3))
                         for n, o in opts})


def build_schedule6c(seed: int, plan: str, opts: dict | None = None, market: dict | None = None) -> dict:
    """Round 6's build-out (``R6.build_schedule6``'s draws, in its order) with the trade-off rule, duds, collection
    and the partly-used fix. Round 6c's own draws come from a stream of their own, one set per item in a fixed order."""
    from twin import econ as E
    opts = opts or {}
    items = {it.key: it for it in E.items("vertical_lab")}
    rng = np.random.default_rng(60_000 + seed)
    out = dict(items={}, payments=[], stations={}, cell_h=None, start_h=0.0, room_h=None, used={}, used_rule={},
               used_source="out/twin6/market6c/summary.csv (round 6c's trade-off)" if market else
               "round 5's stand-ins")
    if plan == "external":
        return out
    t_arr = {}
    for k in sorted(R4.BUILD):
        lead_w, inst_w, com_w, src = R4.BUILD[k]
        t_arr[k] = lead_w * WEEK * math.exp(rng.normal(0, R4.LEAD_SIGMA)) if lead_w > 0 else 0.0
    room_h = float(np.random.default_rng(61_000 + seed).uniform(*R5.ROOM_DAYS)) * H
    out["room_h"] = room_h
    ru = np.random.default_rng(62_000 + seed)
    rc = np.random.default_rng([int(seed), 62, 6])            # round 6c's own: a dud, the new parts, a re-buy
    allow_used = bool(opts.get("used", True))
    for k in sorted(R4.BUILD):
        lead_w, inst_w, com_w, src = R4.BUILD[k]
        p = R6.used_params(k, market)
        lz = ru.normal(0, p["lead_sigma"])
        fault_u = ru.random()
        refurb = p["refurb_w"] * WEEK * math.exp(ru.normal(0, p["refurb_sigma"]))
        dud_u, z_parts, z_rebuy = rc.random(), rc.normal(0, R4.LEAD_SIGMA), rc.normal(0, R4.LEAD_SIGMA)
        if k not in items:
            continue
        it = items[k]
        if k == "cubxl" or it.kind == "owned":
            continue
        if k == "services":
            out["items"][k] = dict(name=it.name, capex=it.capex, order_h=0.0, arrive_h=room_h, install_h=room_h,
                                   commission_h=room_h, online_h=room_h, used=False, source=R5.ROOM_SOURCE)
            dep = R4.DEPOSIT[0] if it.capex >= R4.DEPOSIT[1] else 0.0
            if dep:
                out["payments"].append((0.0, it.capex * dep, k))
            out["payments"].append((room_h, it.capex * (1 - dep), k))
            continue
        inst_n = max(t_arr[k], room_h)
        on_new = inst_n + (inst_w + com_w) * WEEK
        rule = used_rule6c(k, p, it.capex)
        buy = bool(allow_used and rule["ok"])
        out["used_rule"][k] = dict(market=p["market"], used_ok=bool(p["ok"]), lead_w=p["lead_w"], w=rule["w"],
                                   saving=rule["saving"], days_sooner=rule["days_sooner"], score=rule["score"],
                                   p_dud=rule["p_dud"], p_fault=rule["p_fault"], how=rule["how"],
                                   options=rule["options"], bought_used=buy)
        if buy:
            pk = rule["pickup"] if rule["how"] == "pickup" else None
            lw_used = float(p.get("lead_w_used_parts", p["lead_w"]))
            if pk:
                lw_used = max(lw_used - R6M_TRANSIT_NA + pk["weeks"], 0.0)
            lu = (R4.PO_W + lw_used) * WEEK * math.exp(lz)
            fault = bool(fault_u < rule["p_fault"])
            arr = lu + (refurb if fault else 0.0)
            npl = p.get("new_parts_lead_w")
            if npl not in (None, ""):             # partly used: the new parts arrive meanwhile
                arr = max(arr, (R4.PO_W + float(npl)) * WEEK * math.exp(z_parts))
            dud = bool(dud_u < rule["p_dud"])
            price = it.capex * float(p["price_frac"])
            if pk:
                price = max(price - float(p.get("freight_rigging_usd") or 0.0)
                            * max(it.capex / max(float(p.get("new_price_usd") or it.capex), 1.0), 1.0), 0.0)
            ref_usd = it.capex * float(p["refurb_frac"]) if fault else 0.0
            out["payments"].append((0.0, price, k + " (used)"))
            if pk:
                out["payments"].append((lu, float(pk["usd"]), k + " (used) collected"))
            if ref_usd:
                out["payments"].append((lu, ref_usd, k + " (refurbishment)"))
            inst0 = max(arr, room_h)
            rec = dict(name=it.name, fault=fault, dud=dud, how=rule["how"], arrive_h=round(arr, 1),
                       online_new_h=round(on_new, 1), expected_days_sooner=rule["days_sooner"],
                       saving=rule["saving"], w=rule["w"], capex_new=it.capex, price_frac=p["price_frac"],
                       p_fault=rule["p_fault"], p_dud=rule["p_dud"], market=p["market"],
                       pickup=pk, source="out/twin6/market6c/summary.csv")
            if dud:                               # found at the checkout: part of the price back, then new
                t_dud = inst0 + (inst_w + float(p["extra_com_w"])) * WEEK
                arr_n = t_dud + lead_w * WEEK * math.exp(z_rebuy)
                inst_n2 = max(arr_n, room_h)
                online = inst_n2 + (inst_w + com_w) * WEEK
                back = price * rule["recovery"]
                out["payments"].append((t_dud, -back, k + " (used) dud returned or resold"))
                dep = R4.DEPOSIT[0] if it.capex >= R4.DEPOSIT[1] else 0.0
                if dep:
                    out["payments"].append((t_dud, it.capex * dep, k + " (after a dud)"))
                out["payments"].append((arr_n, it.capex * (1 - dep), k + " (after a dud)"))
                paid = price - back + ref_usd + (float(pk["usd"]) if pk else 0.0)
                rec.update(online_h=round(online, 1), dud_found_h=round(t_dud, 1), usd_recovered=round(back, 2),
                           usd_paid=round(paid + it.capex, 2), usd_saved=round(-paid, 2),
                           days_bought=round((on_new - online) / H, 1))
                out["used"][k] = rec
                out["items"][k] = dict(name=it.name, capex=it.capex + paid, order_h=0.0, arrive_h=arr_n,
                                       install_h=inst_n2, commission_h=inst_n2 + inst_w * WEEK, online_h=online,
                                       used=False, dud=True, source=src)
                continue
            online = inst0 + (inst_w + com_w + float(p["extra_com_w"])) * WEEK
            paid = price + ref_usd + (float(pk["usd"]) if pk else 0.0)
            rec.update(online_h=round(online, 1), usd_paid=round(paid, 2), usd_saved=round(it.capex - paid, 2),
                       days_bought=round((on_new - online) / H, 1))
            out["used"][k] = rec
            out["items"][k] = dict(name=it.name, capex=paid, order_h=0.0, arrive_h=arr, install_h=inst0,
                                   commission_h=inst0 + inst_w * WEEK, online_h=online, used=True, source=src)
            continue
        out["items"][k] = dict(name=it.name, capex=it.capex, order_h=0.0, arrive_h=t_arr[k], install_h=inst_n,
                               commission_h=inst_n + inst_w * WEEK, online_h=on_new, used=False, source=src)
        dep = R4.DEPOSIT[0] if it.capex >= R4.DEPOSIT[1] else 0.0
        if dep:
            out["payments"].append((0.0, it.capex * dep, k))
        out["payments"].append((t_arr[k], it.capex * (1 - dep), k))
    for st, its in R4.STATION_ITEMS.items():
        out["stations"][st] = max(out["items"][k]["online_h"] for k in its if k in out["items"])
    cell = max(out["items"][k]["online_h"] for k in R4.CELL) + R4.CELL_INTEGRATION_W * WEEK
    out["cell_h"] = cell
    out["full_h"] = max([cell] + list(out["stations"].values()))
    out["start_h"] = out["full_h"] if plan == "wait" else 0.0
    out["payments"].sort()
    return out


# ------------------------------------------------------------------------------------------------- 2: heteroscedastic
# What round 6b's noise (``R6B.NOISE``) becomes with ``hetero`` on. Every size multiplies round 6b's, so the switch
# changes how the noise is spread, not its typical size at the centre of the process window and at a typical signal.
HETERO = {
    "edge": dict(gain=1.0, power=4,
                 what="part-to-part scatter (round 6b's lognormal factors on porosity, cracks, grain, strength, "
                      "corrosion) times 1 + gain x e^power, e the build's or deposit's distance toward the nearest "
                      "limit of its process window (0 at the centre, 1 at a bound, on the variable's own scale: log "
                      "where the space is log): double the scatter at a limit, 1.4 times at 80 % of the way and 1.7 at "
                      "90 %, about the same inside the middle half",
                 source="direction: porosity and its spread rise toward the window's edges, lack of fusion at low "
                        "energy density and keyholing at high (LPBF process maps; DED likewise); the size (twice at a "
                        "limit) is assumed"),
    "usable_edge": dict(gain=1.0, power=4,
                        what="an atomizer run's usable-fraction scatter (round 6b's SD 0.10) times 1 + gain x e^power, "
                             "e the run's superheat, pour pressure and amplitude toward their limits",
                        source="the lab's own runs (DAL PR 286) only span the middle of the window; the rise at the "
                               "limits is assumed"),
    "floor": dict(ys_MPa=3.0, uts_MPa=3.0, el_pct=0.4, hv=2.0, H_GPa=0.04, E_GPa=2.0, d50_um=0.3, d10_um=0.3,
                  d90_um=0.6, rel_density=0.001, rate30_um_yr=0.3, ocp_mV=3.0, Eb_mV=5.0, Erp_mV=5.0,
                  what="an absolute error beside each reading's relative one (a two-component error model: "
                       "sd^2 = floor^2 + (rel x reading)^2), drawn per reading: the relative error grows as the signal "
                       "falls (a slow corrosion rate on a balance's 0.1 mg, a fine powder's d50, a soft alloy's yield)",
                  source="Rocke and Lorenzato (1995), Technometrics 37, 176: the two-component model; sizes assumed "
                         "near each instrument's resolution: a load cell's and an extensometer's (ASTM E8/E4), a "
                         "Vickers diagonal's 0.5 um, laser diffraction below 10 um (ISO 13320 widens its tolerance "
                         "there), Archimedes on a small part, a coupon's mass loss on a 0.1 mg balance, a "
                         "potentiostat's few mV"),
    "fast": dict(pip=2.0, corrosion_screen=2.0, nanoindent=1.5,
                 what="the screening instruments (the PIP for a tensile test, the CubXL's corrosion screen for 30 days' "
                      "immersion, nanoindentation for bulk hardness and strength) scatter more than the tests they "
                      "stand in for: their weekly offset and their floor are multiplied",
                 source="assumed: a PIP's strength agrees with tensile to about 5-10 % against tensile's 2-3 % "
                        "repeatability; a short polarization screen against a 30-day mass loss; nanoindentation's "
                        "scatter at small depths; none fitted to the lab's own instruments"),
}


# Round 7's audit (issue 591): fixes that would spoil a rerun, each a switch of ``opts['a7']`` (off unless given, so
# old rows reproduce): ``edge`` (round 6c's part scatter from the settings the part was made at, not the design's first
# registered settings) and ``lots`` (designs keyed by composition and settings: a repeat lot at new settings keeps them).
# Round 8 (issue 591, from issue 592): ``ids`` (the HPC stream numbers its designs on a counter of its own) and
# ``keyed`` (every random draw keyed to the object it is about, so two planners at the same seed face the same luck),
# both in twin/keyed7.py; ``routes`` (round 6b's queue rule probes the route an action takes now, by its gating role,
# not every route its kind has taken: ``Campaign6c._queue_key``)
A7_KEYS = ("edge", "lots", "targets", "ids", "keyed", "routes")


def a7_of(opts) -> dict:
    v = (opts or {}).get("a7")
    if v is None or v is False:
        return {}
    if v is True:
        return {k: True for k in A7_KEYS}
    if isinstance(v, str):
        v = {w.strip(): True for w in v.split(",") if w.strip()}
    bad = sorted(set(v) - set(A7_KEYS))
    if bad:
        raise ValueError(f"a7: unknown switches {bad} (give {', '.join(A7_KEYS)})")
    return {k: bool(v.get(k)) for k in A7_KEYS}


def a7_on(camp, key) -> bool:
    a7 = getattr(camp, "_a7", None)
    if a7 is None:
        a7 = camp._a7 = a7_of(getattr(getattr(camp, "fac", None), "opts", None))
    return bool(a7.get(key))


def _edge(design: dict, vars_) -> float:
    """How close a design's process inputs are to their limits: max over the variables of |2z - 1|, z its position in
    [lo, hi] (log scale where the variable is), 0 when none is given."""
    e = 0.0
    for v in vars_:
        x = design.get(v.name)
        if not isinstance(x, (int, float)) or v.hi <= v.lo:
            continue
        if getattr(v, "log", False) and v.lo > 0 and x > 0:
            z = (math.log(x) - math.log(v.lo)) / (math.log(v.hi) - math.log(v.lo))
        else:
            z = (x - v.lo) / (v.hi - v.lo)
        e = max(e, min(abs(2.0 * z - 1.0), 1.0))
    return e


# ------------------------------------------------------------------------------------------------- 3: metal stock
# Every item that brings metal to a charge or a deposit: the elements' sources (supply.CHARGE_SOURCE), the DED's
# blend powders (Campaign.BLEND_ITEMS), the purchased baseline powders, the substrates and build plates.
METAL = tuple(sorted({v for d in supply.CHARGE_SOURCE.values() for v in d.values()}
                     | set(C.Campaign.BLEND_ITEMS.values() if hasattr(C.Campaign, "BLEND_ITEMS") else ())
                     | {"cu_shot", "al_ni20", "al_shot", "fe_powder", "mn_flake", "cr_powder", "si_lump_cu",
                        "nb_powder", "ti_sponge", "alsi10mg_powder", "cuni_powder", "nab_powder", "build_plate",
                        "ded_substrate"}))
# The most each campaign used in any 30 days in tier 1 (kg or each), the 95th percentile over each lab's 96 runs
# (out/twin6/checks/r6c/inputs.json, ``stock_peak_30d``). Tier 1's copper in the automated lab booked work years past
# its end (no queue rule), so its peaks overstate a month's real use; the full-rate cap (``GEN``) bounds them.
STOCK_PEAK = {
    "vertical": {
        "flaime_al": {"al_bar_hp": 56.4842, "al_ce20": 1.2745, "al_cr20": 0.2036, "al_er10": 0.1, "al_fe10": 0.1003,
                      "al_mn20": 1.5361, "al_ni20": 0.0664, "al_sc2": 0.1091, "al_ti10": 0.0735, "al_zr10": 0.3956,
                      "build_plate": 130.9821, "cu_shot": 0.2889, "li_metal": 9.1963, "mg_turnings": 0.272,
                      "si_lump": 4.8585, "sn_shot": 0.0209, "zn_shot": 0.2001},
        "onr_cu": {"al_ni20": 33.1625, "al_shot": 60.8003, "cr_powder": 0.3001, "cu_ofe_bar": 620.9346,
                   "cu_shot": 633.5759, "ded_substrate": 752.0759, "fe_powder": 19.3779, "mn_flake": 11.9914,
                   "nb_powder": 0.1717, "ni_pellet": 52.4465, "si_lump_cu": 0.0866, "ti_sponge": 1.5971}},
    "conventional": {
        "flaime_al": {"al_bar_hp": 5.0268, "al_ce20": 0.16, "al_cr20": 0.0586, "al_er10": 0.0126, "al_fe10": 0.0129,
                      "al_mn20": 0.1865, "al_ni20": 0.0096, "al_sc2": 0.0227, "al_ti10": 0.0103, "al_zr10": 0.0395,
                      "build_plate": 15.0, "cu_shot": 0.0381, "li_metal": 0.914, "mg_turnings": 0.0514,
                      "si_lump": 0.4528, "sn_shot": 0.003, "zn_shot": 0.0563},
        "onr_cu": {"al_ni20": 0.3326, "al_shot": 2.2032, "cr_powder": 0.0162, "cu_ofe_bar": 27.5914,
                   "cu_shot": 13.6471, "ded_substrate": 10.1116, "fe_powder": 0.665, "mn_flake": 0.4248,
                   "nb_powder": 0.0275, "ni_pellet": 1.7733, "si_lump_cu": 0.0068, "ti_sponge": 0.0651}},
}
GEN = dict(mult=1.5, q=0.99, cover_d=30.0, kg_run_max=1.8, blend_per_d=8.0, blend_kg=0.3, substrate_per_blend=0.25,
           builds_per_d=4.0, floor_frac=0.1,
           runs_per_d={"vertical": {"flaime_al": 24.0 / R5.ATOM_RUN_H["flaime_al"],
                                    "onr_cu": 24.0 / R5.ATOM_RUN_H["onr_cu"]},
                       "conventional": {"flaime_al": 8.0 / 7.0, "onr_cu": 8.0 / 7.0}},
           source="the reorder point covers the lead's 99th percentile (the market's lead, a backorder, hazmat "
                  "ground shipping, the office's delay, a lapsed order and a failed first channel, drawn together: "
                  "``lead99_d``) at 1.5 times the most any tier 1 run used in 30 days, capped at the full rate: the "
                  "atomizer every cycle (24/7 in the automated lab, 8 runs a week in the conventional), the largest "
                  "crucible's charge (1.8 times the 225 cm3 one), every element at its space's upper bound, 8 blend "
                  "screens and 4 builds a day; the order brings the position up to 30 more days of that rate; the "
                  "opening stock is on the shelf at t = 0 (ordered ahead, charged at t = 0)")


def full_rate(lab: str, key: str) -> dict:
    """The most metal a day each item could go at: the atomizer at its full cycle with every element at its bound
    (and the base metal at a whole charge), copper's blend screens and substrates, aluminium's build plates."""
    sp = spaces.SPACES[key]
    runs = GEN["runs_per_d"][lab][key]
    kg = (C.AL_CHARGE_KG if key == "flaime_al" else C.CU_CHARGE_KG) * GEN["kg_run_max"] * runs
    src = supply.CHARGE_SOURCE[key]
    out = {}
    for el, (lo, hi) in sp.bounds.items():
        it = supply.ITEMS[src[el]]
        out[it.key] = out.get(it.key, 0.0) + kg * hi / 100.0 / it.frac
    out[src[sp.balance]] = out.get(src[sp.balance], 0.0) + kg
    if key == "onr_cu":
        bl = getattr(C.Campaign, "BLEND_ITEMS", {})
        for el, it in bl.items():
            hi = sp.bounds.get(el, (0, 100.0 if el == sp.balance else 0))[1]
            out[it] = out.get(it, 0.0) + GEN["blend_per_d"] * GEN["blend_kg"] * hi / 100.0
        out["ded_substrate"] = out.get("ded_substrate", 0.0) + GEN["blend_per_d"] * GEN["substrate_per_blend"]
    else:
        out["build_plate"] = out.get("build_plate", 0.0) + GEN["builds_per_d"]
    return out


_LEAD_N = 4000
_LEAD_CRN: dict = {}


def _lead_crn(key: str) -> dict:
    """Common random numbers for an item's lead (its own stream, never the run's: computing a reorder point draws
    nothing a run would otherwise draw)."""
    if key not in _LEAD_CRN:
        rs = np.random.default_rng([6203, int(hashlib.sha256(key.encode()).hexdigest()[:8], 16)])
        n = _LEAD_N
        _LEAD_CRN[key] = dict(z=rs.normal(0.0, 1.0, n), zo=rs.normal(0.0, 1.0, n), lapse=rs.random(n),
                              haz=rs.uniform(2.0, 5.0, n), ub=rs.random(n), zb=rs.normal(0.0, 0.5, n),
                              uf=rs.random(n))
    return _LEAD_CRN[key]


def lead99_d(key: str, market, day: float = 0.0) -> float:
    """An order's lead on ``day`` at its 99th percentile (``GEN['q']``), everything that can hold it up drawn together
    as round 5's ``_place`` draws them: the market's lead (that day's multiplier, its spread, a backorder at that day's
    chance), hazmat ground shipping, the purchasing office's delay and a lapsed order, and a failed first channel."""
    it = supply.ITEMS[key]
    c = _lead_crn(key)
    d = int(min(max(day, 0.0), market.days))
    m = market.lead_mult[it.commodity][d] if it.commodity in market.lead_mult else 1.0
    if market.sc.import_tariff and it.import_share > 0.5:
        m *= 1.3
    p = market.stockout[it.commodity][d] if it.commodity in market.stockout else 0.0
    L = it.lead_days * m * np.exp(c["z"] * math.log(it.lead_gsd))
    if it.hazmat:
        L = L + c["haz"]
    L = L + np.where(c["ub"] < p, 30.0 * np.exp(c["zb"]), 0.0)
    L = L + market.OFFICE_MEDIAN_DAYS * np.exp(c["zo"] * math.log(market.OFFICE_GSD))
    L = L + np.where(c["lapse"] < market.OFFICE_LAPSE_P, market.OFFICE_LAPSE_DAYS, 0.0)
    L = L + np.where(c["uf"] < it.p_fail, it.fail_days, 0.0)
    return float(np.quantile(L, GEN["q"]))


# ------------------------------------------------------------------------------------------------- 4: consumables
# Round 6d (Sterling, PR 427, 2026-12-09): what ``stock`` does for metal, for the rest of what a charge, a run or a
# build takes from the stores, the items still short in round 6c's pilot once metal never waited: argon (each
# atomizer run, and each LPBF build on the lab's own machine), the atomizer's plates (Mo for aluminium, W-coated C/C for
# copper), the coated crucibles (each melt wears 1/life of one: round 6's ``crucible_coated``), the hBN nozzles and
# sealing rods (copper), and the BN spray (copper; aluminium's charges take none since round 6b).
CONSUM = ("argon", "bn_nozzle", "bn_spray", "cc_plate", "crucible_coated")
# The most each campaign used of each in any 30 days in tier 1, the 95th percentile over each lab's 96 rows
# (out/twin6/checks/r6c/inputs.json, ``stock_peak_30d``, made with STOCK_PEAK). The automated lab's copper peaks are
# inflated by tier 1's queues without an end (575 plates in 30 days is 19 copper runs a day on one atomizer); the
# full-rate cap bounds them, as it does copper's metal.
STOCK_PEAK_CONS = {
    "vertical": {"flaime_al": {"argon": 131.3686, "cc_plate": 81.4286, "crucible_coated": 33.9286},
                 "onr_cu": {"argon": 102.9523, "bn_nozzle": 575.0893, "bn_spray": 1.917, "cc_plate": 575.0893,
                            "crucible_coated": 95.8482}},
    "conventional": {"flaime_al": {"argon": 2.1207, "cc_plate": 6.8571, "crucible_coated": 2.8571},
                     "onr_cu": {"argon": 4.4116, "bn_nozzle": 24.6429, "bn_spray": 0.0821, "cc_plate": 24.6429,
                                "crucible_coated": 4.1071}}}
CONS = dict(build_argon=1.0, crucibles_cm3=(225, 400),
            source="as GEN for metal: the reorder point covers the lead's 99th percentile drawn whole (lead99_d) at "
                   "1.5 times the most any tier 1 run used in 30 days, capped at the full rate: the atomizer every "
                   "cycle (GEN['runs_per_d']), each run taking the larger crucible's consumables "
                   "(instruments/atomize_yield.charge_plan at 225 and 400 cm3: argon by the run's minutes, the "
                   "400's crucible wear by its price), and for aluminium an argon cylinder for each of 4 LPBF builds a "
                   "day (Campaign5's build bill); an order brings the position up to 30 more days of that rate; the "
                   "opening stock, the crucibles in rotation with it, is on the shelf at t = 0 (ordered ahead, "
                   "charged at t = 0)")


# Round 6e (Sterling, PR 427, 2026-12-09: 'plan each one's reorder point and order size from the lab's own rate of
# use, not from metal's cap'): each consumable's planning rate a day, by lab, campaign and policy (the policy's
# ``name``: the heuristic and the funnel, ``tiered``, are bench6's 'fast'): the most the campaign used of it in any
# 52 weeks of every run measured with that policy, never above the full rate (``full_rate_cons``). The runs are
# tier 1's 32 two-year runs a lab and policy (the consumables on round 5's reorder rule) and, for the heuristic and
# the funnel, round 6d's pilot (five years, the consumables never waiting); tier 1 took the consumables when it
# booked, without an end to its queue, so the automated lab's copper with BOFN and pKGFN reaches the full rate. A
# policy nothing measured ('*') takes the most of the three. out/twin6/checks/r6e/cons_use.py makes this table.
CONS_USE = {
    "vertical": {
        "flaime_al": {
            "heuristic": {"argon": 3.0108, "cc_plate": 1.3857, "crucible_coated": 0.5774},
            "bofn3": {"argon": 1.1088, "cc_plate": 1.4615, "crucible_coated": 0.609},
            "pkgfn3": {"argon": 1.1764, "cc_plate": 1.2308, "crucible_coated": 0.5128},
            "*": {"argon": 3.0108, "cc_plate": 1.4615, "crucible_coated": 0.609}},
        "onr_cu": {
            "tiered": {"argon": 0.8144, "bn_nozzle": 4.5495, "bn_spray": 0.0152,
                       "cc_plate": 4.5495, "crucible_coated": 0.7582},
            "bofn3": {"argon": 1.475, "bn_nozzle": 7.1492, "bn_spray": 0.0238,
                      "cc_plate": 7.1492, "crucible_coated": 1.6511},
            "pkgfn3": {"argon": 1.4031, "bn_nozzle": 7.1492, "bn_spray": 0.0238,
                       "cc_plate": 7.1492, "crucible_coated": 1.3063},
            "*": {"argon": 1.475, "bn_nozzle": 7.1492, "bn_spray": 0.0238,
                  "cc_plate": 7.1492, "crucible_coated": 1.6511}}},
    "conventional": {
        "flaime_al": {
            "heuristic": {"argon": 0.0464, "cc_plate": 0.15, "crucible_coated": 0.0625},
            "bofn3": {"argon": 0.0489, "cc_plate": 0.1582, "crucible_coated": 0.0659},
            "pkgfn3": {"argon": 0.0489, "cc_plate": 0.1582, "crucible_coated": 0.0659},
            "*": {"argon": 0.0489, "cc_plate": 0.1582, "crucible_coated": 0.0659}},
        "onr_cu": {
            "tiered": {"argon": 0.0502, "bn_nozzle": 0.2802, "bn_spray": 0.0009,
                       "cc_plate": 0.2802, "crucible_coated": 0.0467},
            "bofn3": {"argon": 0.0359, "bn_nozzle": 0.2005, "bn_spray": 0.0007,
                      "cc_plate": 0.2005, "crucible_coated": 0.0334},
            "pkgfn3": {"argon": 0.0334, "bn_nozzle": 0.1868, "bn_spray": 0.0006,
                       "cc_plate": 0.1868, "crucible_coated": 0.0311},
            "*": {"argon": 0.0502, "bn_nozzle": 0.2802, "bn_spray": 0.0009,
                  "cc_plate": 0.2802, "crucible_coated": 0.0467}}}}
CONS_RULES = ("use", "cap")       # round 6e's (the grid's) and round 6d's; opts['cons_rule'], 'use' unless given
CONS_USE_SRC = ("round 6e: each consumable's planning rate is the lab's own rate of use: the most its campaign "
                "used in any 52 weeks of every run measured with its policy (tier 1's, and round 6d's pilot for the "
                "heuristic and the funnel), never above the full rate, or 1.5 times its own recent rate when higher "
                "(metal's margin on round 5's estimate: the last 60 days blended with round 2's standing stock, or "
                "the last 30 days if higher); the reorder point covers the lead's 99th percentile drawn whole "
                "(lead99_d), an order brings the position up to 30 more days of that rate, and the opening stock, "
                "the crucibles in rotation with it, is on the shelf at t = 0. An item a campaign could use but "
                "didn't plans at a tenth of its full rate (GEN['floor_frac'])")


def full_rate_cons(lab: str, key: str) -> dict:
    """The most of each consumable (``CONSUM``) a campaign could use a day: the atomizer at its full cycle, a run taking
    the larger crucible's consumables, and (aluminium) an argon cylinder a build at 4 builds a day."""
    from twin.instruments import atomize_yield as AY
    per = {}
    for cm3 in CONS["crucibles_cm3"]:
        for it, q in AY.charge_plan(key, cm3)["consumables"].items():
            it = R6.ITEM.key if it == "graphite_crucible" else it
            per[it] = max(per.get(it, 0.0), float(q))
    if key == "flaime_al":
        per.pop("bn_spray", None)                   # round 6b's aluminium charge takes no BN spray
    runs = GEN["runs_per_d"][lab][key]
    out = {it: runs * q for it, q in per.items() if it in CONSUM}
    if key == "flaime_al":
        out["argon"] = out.get("argon", 0.0) + GEN["builds_per_d"] * CONS["build_argon"]
    return out


def _cum_at(days: list, qty: list, x: float) -> float:
    """The sum of ``qty`` over the entries with day <= x (``days`` sorted)."""
    import bisect
    i = bisect.bisect_right(days, x + 1e-9)
    return qty[i - 1] if i else 0.0


# ------------------------------------------------------------------------------------------------- 6: before day 0
PRE0 = dict(days=60.0, items=("cc_plate", "bn_nozzle"),
            source="Sterling on PR 427 (2026-12-05): 'what allowing the long-lead items (plates, hBN nozzles) 60 days "
                   "before t = 0 would change, as a sensitivity'; their opening orders are placed 60 days early "
                   "(paid at t = 0) and arrive 60 days sooner, on the shelf at t = 0 if that is earlier")


# ------------------------------------------------------------------------------------------------- 7: cold melts
# Round 6e (Sterling, PR 427, 2026-12-09: 'a melt that fails cold is data, the way a real lab would treat it. The
# policy learns that the region fails, and the furnace setpoint may be raised for alloys like it, within the furnace's
# real limit'). The lab sets a melt at the liquidus it believes (its best simulation: Thermo-Calc's if run, else the
# open database's) plus the design's superheat. A run that freezes on the plate says that alloy melted too cold; from
# then on the lab melts it, and every alloy like it, at least a step hotter than the melt that froze. Each freeze it
# reads raises that floor again; the induction module's real limit caps it.
COLD = dict(t_max_C=1300.0, like_frac=0.2, step_K=75.0,
            raisers={"flaime_al": tuple(sorted(thermo.AL_PRIMARY)), "onr_cu": ("Cr", "Fe", "Nb", "Ni", "Ti")},
            src_limit="the AMAZEMET rePOWDER induction module melts to about 1,300 degC under argon (DAL's Edison "
                      "assessment, edison-trajectories/ultrasonic-atomization-temperature-assessment.md at 535d3dd: "
                      "Ukabhai et al. 2025); physics.atomize already wears copper's crucible and plate above it",
            src_read="a failed run the lab reads as caused by its inputs (round 6b's 80 %-accurate diagnosis) froze "
                     "with the chance the cold-melt term (physics.atomize: 0.55 / (1 + exp((superheat - 70) / 14)))"
                     " makes of its failure chance less round 6b's chance failure (P_CHANCE), drawn from its own "
                     "stream; a run read as transient is redone as before, at the same temperature",
            src_like="alloys like it: at least as much of every element that raises the liquidus as the alloy that "
                     "froze, less like_frac of that element's range: aluminum's primary-phase formers "
                     "(thermo.AL_PRIMARY: Al3Zr, Al3Sc, Al3Ti, Al13Cr2, Al6Mn, Al13Fe4, Al3Er), copper's Ni (one "
                     "solid solution to Ni's 1,455 degC) and its peritectic or high-melting additions Fe, Cr, Nb and "
                     "Ti (Al, Mn and Si lower copper's liquidus); the liquidus rises with each, so an alloy with more "
                     "of all of them melts no lower; like_frac (20 %) is assumed",
            src_floor="the floor is the melt that froze plus step_K (75 K, assumed: about half the 150 K superheat "
                      "the lab designs to; a freeze is likely below about 70 K of true superheat, physics.atomize), "
                      "and it only rises, so a second freeze raises it another step; a redo after a freeze pours the "
                      "lot's next cup at it")


def p_cold(superheat_K: float) -> float:
    """The cold-melt term of ``physics.atomize``'s failure chance (the superheat it was given)."""
    return 0.55 / (1 + math.exp((superheat_K - 70.0) / 14.0))


def raisers_u(key: str, comp: dict) -> tuple:
    """A composition's contents of the elements that raise its liquidus (``COLD['raisers']``), each as a share of
    its range in the campaign's space."""
    sp = spaces.SPACES[key]
    return tuple(float(comp.get(e, 0.0)) / sp.bounds[e][1] for e in COLD["raisers"][key] if e in sp.bounds)


def like(u_y: tuple, u_x: tuple) -> bool:
    """Whether an alloy (``u_y``) is like one that froze (``u_x``): at least as much of every liquidus raiser, less
    ``COLD['like_frac']`` of its range."""
    return all(a >= b - COLD["like_frac"] - 1e-12 for a, b in zip(u_y, u_x))


# ------------------------------------------------------------------------------------------------- facility
class Facility6c(R6B.Facility6b):
    """Round 6b's facility with the trade-off rule's build-out and the refreshed market."""

    def __init__(self, plan: str, seed: int, horizon_h: float, opts: dict | None = None):
        o = dict(opts or {})
        self.r6c = r6c_of(o)
        self._m6c = load_market6c() if (self.r6c.get("used") and o.get("market", True)) else None
        super().__init__(plan, seed, horizon_h, opts)
        self.kind = f"r6c_{self.lab}_{plan}"
        if self._m6c is not None:
            self.market_used = self._m6c
            self.market_sha = market6c_sha256()
        if self.r6c.get("consum"):
            self._pool_on_shelf()

    def _pool_on_shelf(self):
        """``consum``: the crucibles in rotation are part of the crucibles' opening stock, so they are on the shelf at
        t = 0 (``late_d`` days after it in the late-crucible sensitivity) instead of after their order's lead. Each
        family's pool is remade with that date; its draw (round 6's own generator) is kept as ``lead_h``."""
        for fam, p in list(self.pools.items()):
            rec = self.crucibles[fam]
            late_h = float(rec.get("late_d", 0.0)) * H
            rec["lead_h"] = rec["arrive_h"] - late_h
            rec["arrive_h"] = late_h
            rec["on_shelf_t0"] = True
            self.pools[fam] = R6.CruciblePool(fam, p.n0, p.n, late_h, p.turnaround_h)
        if getattr(self.res.get("atomizer"), "pools", None) is not self.pools:
            raise RuntimeError("the atomizer's crucible pools are not the facility's")

    def schedule(self, seed, plan) -> dict:
        if getattr(self, "_m6c", None) is not None:
            return build_schedule6c(seed, plan, self.opts, self._m6c)
        return super().schedule(seed, plan)


# ------------------------------------------------------------------------------------------------- campaign
class Campaign6c(R6B.Campaign6b):
    """Round 6b's campaign with heteroscedastic noise, the generous metal stock, and the atomizer's plates and hBN
    nozzles bought early."""

    def __init__(self, spec, policy, market, facility, horizon_h, lab="vertical"):
        self.r6c = getattr(facility, "r6c", {})
        self.generous = bool(self.r6c.get("stock")) and spec.stock == "generous"
        self.pre0 = (getattr(facility, "opts", None) or {}).get("pre0") or None
        self._hrng_n = 0
        self._edge_part = {}
        self._atom_edge = 0.0
        self._genc, self._lev0 = {}, {}             # round 6d: the consumables' planning rates, their t = 0 levels
        self._cons_rule = str((getattr(facility, "opts", None) or {}).get("cons_rule", "use"))
        self._pol_name = getattr(policy, "name", None)  # round 6e: whose use plans the consumables (CONS_USE)
        if self._cons_rule not in CONS_RULES:
            raise ValueError(f"cons_rule: {self._cons_rule!r} (give one of {CONS_RULES})")
        # round 6e: what the lab has learned from cold melts (``cold``): each freeze read as one, and its own stream
        self._cold_on = bool(self.r6c.get("cold"))
        self._cold = []                             # (day, design id, melt degC, the raisers' contents)
        self._cold_n = dict(reads=0, melts_raised=0, capped=0)
        self._crng = np.random.default_rng([int(spec.seed), 280, 6, 1 if spec.key == "flaime_al" else 2])
        if self.r6c.get("consum"):
            if spec.stock not in ("generous", "reorder"):
                raise ValueError("the consumables' stock rule ('consum') needs a reorder rule ('generous' or "
                                 f"'reorder'), not {spec.stock!r}")
            self._genc = self._cons_rates(lab, spec.key)
        if spec.stock == "generous" and not self.generous:
            raise ValueError("the generous stock rule is round 6c's 'stock' switch: turn it on, or give 'reorder'")
        if self.generous:
            self._gen_lab = lab
            self._gen = self._gen_rates(lab, spec.key)
            spec = dataclasses.replace(spec, stock="reorder")
        super().__init__(spec, policy, market, facility, horizon_h, lab=lab)
        if self.generous:
            self.stock_rule = "generous"
            for o in self.stores.orders:              # the opening stock: on the shelf at t = 0
                if o.item in self._gen and o.placed_day == 0.0 and o.arrival_day > 0.0:
                    o.arrival_day = 0.0
            self.stock_orders = [(d, k, q, u, w, 0.0 if (k in self._gen and d == 0.0 and w == "initial") else a)
                                 for d, k, q, u, w, a in self.stock_orders]
        if self.pre0:
            days = float(self.pre0.get("days", PRE0["days"]))
            items = tuple(self.pre0.get("items", PRE0["items"]))
            for o in self.stores.orders:
                if o.item in items and o.placed_day == 0.0 and o.arrival_day > 0.0:
                    o.arrival_day = max(o.arrival_day - days, 0.0)
            self.stock_orders = [(d, k, q, u, w, max(a - days, 0.0) if (k in items and d == 0.0 and w == "initial")
                                  else a) for d, k, q, u, w, a in self.stock_orders]
        # round 8 (``a7.ids``, ``a7.keyed``; twin/keyed7.py)
        self._sids = itertools.count(K7.STREAM_ID0) if a7_on(self, "ids") else None
        self._sindex, self._in_stream = {}, False
        if a7_on(self, "keyed"):
            K7.install(self)

    # ---------------------------------------------------------------------------------------- round 8: queue routes
    def _queue_key(self, a, now_h):
        """With ``a7.routes``: round 6b's queue rule files the roles a route used under the action's kind and its
        gating role (``gate``), so it probes only the route the action takes now. Without it every route the kind has
        taken counts: copper's large deposits went to Mines' X2 (one session in 52 days) until the lab's own MX-Lab
        came online, and from then on a Mines session booked weeks ahead turned away every large deposit the idle
        in-house MX-Lab could have made (gpbo7, automated lab, seed 0: none in the 52 days it was online; issue 591)."""
        if a.get("kind") == "stop" or not a7_on(self, "routes"):
            return super()._queue_key(a, now_h)
        self.now_h = now_h                         # round 4's gate reads the hour (the in-house MX-Lab's online date)
        g = self.gate(a)
        return a.get("kind") if g is None else (a.get("kind"), g[1])

    # ---------------------------------------------------------------------------------------- round 8: keyed draws
    def _keyed(self):
        return getattr(self, "_k7", None) is not None

    def submit3(self, a: dict, now_h: float) -> str:
        """With ``a7.keyed``: the action inside its own context (``keyed7.submit``)."""
        if not self._keyed() or a.get("kind") == "stop":
            return super().submit3(a, now_h)
        return K7.submit(self, a, now_h, super().submit3)

    def release3(self, t_h, p) -> bool:
        """With ``a7.keyed``: a result coming back inside its own context (``keyed7.release``)."""
        if not self._keyed():
            return super().release3(t_h, p)
        return K7.release(self, t_h, p, super().release3)

    def _visit(self, station, t_h):
        if not self._keyed():
            return super()._visit(station, t_h)
        f = super()._visit
        return K7.visit(self, station, lambda: f(station, t_h))

    # ---------------------------------------------------------------------------------------- 3: generous stock
    def _gen_rates(self, lab, key) -> dict:
        """Each metal item's planning rate a day: 1.5 times tier 1's month, capped at the full rate (``GEN``)."""
        cap = full_rate(lab, key)
        peak = STOCK_PEAK.get(lab, {}).get(key, {})
        out = {}
        for it in sorted(set(cap) | set(peak)):
            if it not in METAL or it not in supply.ITEMS:
                continue
            c = cap.get(it)
            p = peak.get(it, (c or 0.0) * 30.0 * GEN["floor_frac"]) / 30.0
            out[it] = GEN["mult"] * (min(p, c) if c is not None else p)
        return out

    def _cons_rates(self, lab, key) -> dict:
        """Each consumable's planning rate a day; none for what the campaign never uses (aluminum's BN spray). Round
        6e (``cons_rule`` 'use', the grid's): the lab's own rate of use with the campaign's policy, the most it used in
        a year (``CONS_USE``; a policy nothing measured takes the most of those measured).
        Round 6d ('cap'): as ``_gen_rates`` for metal, 1.5 times tier 1's busiest month, capped at the full rate
        (``CONS``)."""
        cap = full_rate_cons(lab, key)
        if getattr(self, "_cons_rule", "use") == "use":
            by = CONS_USE.get(lab, {}).get(key, {})
            use = by.get(getattr(self, "_pol_name", None)) or by.get("*", {})
            return {it: float(min(use.get(it, c * GEN["floor_frac"]), c)) for it, c in sorted(cap.items())
                    if it in supply.ITEMS and c}
        peak = STOCK_PEAK_CONS.get(lab, {}).get(key, {})
        out = {}
        for it in sorted(set(cap) | set(peak)):
            c = cap.get(it)
            if it not in supply.ITEMS or not c:
                continue
            p = peak.get(it, c * 30.0 * GEN["floor_frac"]) / 30.0
            out[it] = GEN["mult"] * min(p, c)
        return out

    def _levels(self, key, day):
        genc = getattr(self, "_genc", None)
        if genc and key in genc:                    # round 6d: a consumable, stocked as metal is
            # the planning rate (round 6e's: the lab's own busiest year; round 6d's: 1.5 times tier 1's busiest
            # month, capped), or 1.5 times the lab's recent rate when higher, as metal's (``GEN``): the margin covers
            # a lead past its 99th percentile while use runs at the recent rate (round 6e's pilot without it: copper's
            # argon waited 0.9 charge-days in year four, an order 47 days out against a 43-day 99th percentile)
            d = max(genc[key], GEN["mult"] * self._rate(key, day))
            s = d * lead99_d(key, self.market, day)
            S = s + d * GEN["cover_d"]
            if day == 0.0 and key not in self._lev0:
                self._lev0[key] = (d, s, S)
            return d, s, S
        if not getattr(self, "generous", False) or key not in self._gen:
            return super()._levels(key, day)
        d = max(self._gen[key], GEN["mult"] * self._rate(key, day))
        s = d * lead99_d(key, self.market, day)
        return d, s, s + d * GEN["cover_d"]

    def _reorder(self, day, keys=None, initial=False):
        gen, genc = getattr(self, "generous", False), getattr(self, "_genc", None)
        if gen or genc:
            ks = set(keys) if keys is not None else (set(self.prior_d) | set(self.use_log))
            if initial:
                if gen:
                    ks |= set(self._gen)
                if genc:
                    ks |= set(genc)
            return super()._reorder(day, keys=sorted(ks), initial=initial)
        return super()._reorder(day, keys=keys, initial=initial)

    def _place(self, key, q, day, why):
        """Round 6d: a consumable's opening order is on the shelf at t = 0 (ordered ahead, charged at t = 0). With
        ``a7.keyed`` the order draws its lead's luck in its own context (its item and how many of it were ordered)."""
        if getattr(self, "_k7", None) is None and getattr(self, "fac", None) is not None and a7_on(self, "keyed") \
                and getattr(self, "market", None) is not None:
            K7.install(self)                         # the opening orders come before __init__ ends
        if self._keyed():
            f = super()._place
            o = K7.order(self, key, lambda: f(key, q, day, why))
        else:
            o = super()._place(key, q, day, why)
        genc = getattr(self, "_genc", None)
        if genc and key in genc and why == "initial" and day == 0.0 and o.arrival_day > 0.0:
            o.arrival_day = 0.0
            d, k, qq, u, w, _ = self.stock_orders[-1]
            self.stock_orders[-1] = (d, k, qq, u, w, 0.0)
        return o

    # ---------------------------------------------------------------------------------------- 4: tracking
    def cons_waits(self, t_end_h: float) -> dict:
        """Charges and screens that waited for a consumable (any of ``CONSUM`` short), as ``metal_waits`` counts
        metal's; a wait for both is in both."""
        day = t_end_h / H
        cw = [(d, ks, w) for d, ks, w in self.stockouts if d < day and any(k in CONSUM for k in ks) and w > 1e-9]
        return dict(cons_wait_days=round(sum(w for _, _, w in cw), 2), n_cons_waits=len(cw),
                    cons_items_short=sorted({k for _, ks, _ in cw for k in ks if k in CONSUM}))

    def _item_track(self, k: str, day: float, weeks=None) -> dict | None:
        """One item as a run that ended on ``day`` saw it: its use, the orders placed by then and what they cost,
        the stock on hand (arrived less used: negative while a charge took what hadn't come yet) and its value at
        that day's price, and the charge-days waited with it short; with ``weeks``, the stock at each of those days
        and every order. Only what happened by ``day`` counts, so a readout of a longer run is exactly the shorter
        run's report (the loop steps by the hour, and every entry a later step makes is dated after it)."""
        it = supply.ITEMS.get(k)
        if it is None:
            return None
        orders = [o for o in self.stores.orders if o.item == k]
        uses = self.use_log.get(k, [])
        if not orders and not uses:
            return None
        arr = sorted((o.arrival_day, o.qty) for o in orders)
        a_d, a_q = [a for a, _ in arr], list(np.cumsum([q for _, q in arr])) if arr else []
        us = sorted(uses)
        u_d, u_q = [d for d, _ in us], list(np.cumsum([q for _, q in us])) if us else []
        placed = [o for o in orders if 0.0 <= o.placed_day <= day + 1e-9]
        on = _cum_at(a_d, a_q, day) - _cum_at(u_d, u_q, day)
        rec = dict(used=round(float(_cum_at(u_d, u_q, day)), 4), n_orders=len(placed),
                   bought=round(float(sum(o.qty for o in placed)), 4),
                   bought_usd=round(float(sum(o.cost for o in placed)), 2), on_hand=round(float(on), 4),
                   left_usd=round(max(float(on), 0.0) * self.market.price(it, day), 2),
                   wait_days=round(sum(w for d, ks, w in self.stockouts if d < day and k in ks and w > 1e-9), 2))
        if weeks is not None:
            rec["on_hand_weekly"] = [round(float(_cum_at(a_d, a_q, x) - _cum_at(u_d, u_q, x)), 3) for x in weeks]
            rec["orders"] = [[round(o.placed_day, 3), round(o.qty, 4), round(o.cost, 2), round(o.arrival_day, 3)]
                             for o in sorted(placed, key=lambda o: (o.placed_day, o.arrival_day))]
        return rec

    def cons_report(self, day: float, full: bool = False) -> dict:
        """Round 6d's tracking: each consumable (``CONSUM``) as a run that ended on ``day`` saw it (``_item_track``),
        and metal's money beside it (``METAL``: bought, and on the shelf). With ``full``, each consumable's stock at
        every week's end and its orders, and its rule (``generous``: the planning rate, the reorder point and the
        order-up-to level at t = 0, in units and days of the planning rate)."""
        weeks = [min(7.0 * i, day) for i in range(1, int(math.ceil(day / 7.0 - 1e-9)) + 1)] if full else None
        items = {}
        for k in CONSUM:
            r = self._item_track(k, day, weeks)
            if r is None:
                continue
            if full:
                lv = self._lev0.get(k)
                r["rule"] = "generous" if k in self._genc else "reorder"
                if k in self._genc:
                    r["sizing"] = self._cons_rule
                if lv is not None:
                    d, s, S = lv
                    r.update(rate_d=round(d, 5), reorder_point=round(s, 3), order_up_to=round(S, 3),
                             lead99_d=round(s / d, 2) if d > 0 else None)
            items[k] = r
        metal = [self._item_track(k, day) for k in METAL]
        metal = [m for m in metal if m is not None]
        out = dict(day=round(day, 3), items=items,
                   cons=dict(bought_usd=round(sum(r["bought_usd"] for r in items.values()), 2),
                             left_usd=round(sum(r["left_usd"] for r in items.values()), 2)),
                   metal=dict(bought_usd=round(sum(m["bought_usd"] for m in metal), 2),
                              left_usd=round(sum(m["left_usd"] for m in metal), 2)))
        if full:
            out["weeks"] = len(weeks)
        return out

    def metal_waits(self, t_end_h: float) -> dict:
        """Charges and screens that waited for metal (any metal item short), and for anything else."""
        day = t_end_h / H
        mw = [(d, ks, w) for d, ks, w in self.stockouts if d < day and any(k in METAL for k in ks) and w > 1e-9]
        ow = [(d, ks, w) for d, ks, w in self.stockouts if d < day and not any(k in METAL for k in ks) and w > 1e-9]
        return dict(metal_wait_days=round(sum(w for _, _, w in mw), 2), n_metal_waits=len(mw),
                    metal_items_short=sorted({k for _, ks, _ in mw for k in ks if k in METAL}),
                    other_wait_days=round(sum(w for _, _, w in ow), 2), n_other_waits=len(ow),
                    other_items_short=sorted({k for _, ks, _ in ow for k in ks}))

    # ---------------------------------------------------------------------------------------- 5: cold melts
    def _cold_floor(self, did, t_h):
        """The lowest melt the lab allows for design ``did`` at ``t_h``: a step (``COLD['step_K']``) above the hottest
        melt of an alloy like it (``like``) that it had seen freeze by then, or None."""
        u = raisers_u(self.key, self.designs[did]["composition"])
        fl = [T for th, _, T, ux in self._cold if th <= t_h + 1e-9 and like(u, ux)]
        return max(fl) + COLD["step_K"] if fl else None

    def _melt_tl(self, did, TL, t_pour) -> float:
        """Round 6e (``cold``): the liquidus a run poured at ``t_pour`` is melted by, raised so that the melt (this plus
        the design's superheat) is at least what the lab had learned from cold melts by then (``_cold_floor``), never
        above the induction module's limit (``COLD['t_max_C']``)."""
        if not getattr(self, "_cold_on", False) or not self._cold:
            return TL
        f = self._cold_floor(did, t_pour)
        if f is None:
            return TL
        sh = float((self.designs[did].get("design") or {}).get("superheat_K", 0.0))
        if f > COLD["t_max_C"]:
            self._cold_n["capped"] += 1
        T = min(f, COLD["t_max_C"])
        if T - sh > TL:
            self._cold_n["melts_raised"] += 1
            return T - sh
        return TL

    def _cold_read(self, r, did, cause, diag, t) -> bool:
        """Round 6e (``cold``): whether a failed run the lab read as caused by its inputs froze, and if so, what it
        learns (``COLD``). Draws only from its own stream, and only for such runs."""
        if not getattr(self, "_cold_on", False) or not r.get("failed") or cause != "intrinsic" or diag != "intrinsic":
            return False
        sh = float(r.get("true_superheat_K", 1e9))
        if self.key == "flaime_al":                 # truth_al gives physics.atomize the superheat floored at -50 K
            sh = max(sh, -50.0)
        p_in = max(float(r.get("p_fail", R6B.P_CHANCE)) - R6B.P_CHANCE, 1e-12)
        if not self._crng.random() < min(p_cold(sh) / p_in, 1.0):
            return False                            # caused by its inputs, but not a freeze: flooding or wear
        T = float(r["T_melt_C"])
        self._cold.append((float(t), did, T, raisers_u(self.key, self.designs[did]["composition"])))
        self._cold_n["reads"] += 1
        return True

    def cold_report(self) -> dict:
        """What the lab learned from cold melts: each freeze it read (day, design, the temperature that froze), the
        melts it raised and those the furnace's limit capped, and the lots poured hotter after a freeze."""
        led = getattr(self, "atom_ledger", [])
        return dict(on=bool(getattr(self, "_cold_on", False)), reads=self._cold_n["reads"],
                    melts_raised=self._cold_n["melts_raised"], capped=self._cold_n["capped"],
                    redos=sum(1 for x in led if x.get("diag") == "cold" and x.get("then") == "redo"),
                    stops=sum(1 for x in led if x.get("diag") == "cold" and x.get("then") == "stop"),
                    t_max_C=COLD["t_max_C"], like_frac=COLD["like_frac"], raisers=list(COLD["raisers"][self.key]),
                    freezes=[[round(th / H, 3), i, round(T, 1)] for th, i, T, _ in self._cold[:400]])

    # ---------------------------------------------------------------------------------------- 2: heteroscedastic
    def _hetero(self) -> bool:
        return bool(self.r6c.get("hetero")) and bool(self.d4.get("noise"))

    def _psample(self, part, did, hot=False):
        if self._hetero() and "_n6b" not in part:
            d = self.designs.get(did, {}).get("design") or {}
            if a7_on(self, "edge") and isinstance(part.get("proc"), dict):
                d = part["proc"]                  # round 7's audit: the settings this part was made at
            atom = {v.name for v in spaces.ATOMIZER}
            part["_edge6c"] = _edge(d, [v for v in self.space.process if v.name not in atom])
        return super()._psample(part, did, hot=hot)

    def design_id(self, design: dict) -> int:
        """Round 5's design id (keyed by the composition to 0.001 wt%), or with round 7's ``a7.lots`` keyed by the
        composition and the process settings (each to six significant figures), so a repeat of a composition at new
        settings is its own design and is printed at its own settings, not at the first ones registered.

        Round 8's ``a7.ids``: the stream's designs and the lab's are indexed apart. The stream (``_in_stream``) numbers
        its own from ``keyed7.STREAM_ID0`` and treats a composition the lab already has as a repeat, as before; the
        lab looks only at its own designs, so a design the lab makes always takes the lab's next id, whether or not
        the stream had drawn the same composition (copper's sparse compositions often had: at 64x the lab's first
        copper design was a stream design, and every later id moved by one)."""
        lots = a7_on(self, "lots")
        if getattr(self, "_sids", None) is None:
            if not lots:
                return super().design_id(design)
        comp = {e: round(design.get(e, 0.0), 3) for e in self.space.elements}
        ck = tuple(sorted(comp.items()))
        if lots:
            proc = tuple((v.name, float(f"{float(design[v.name]):.6g}")) for v in self.space.process if v.name in design)
            key = (ck, proc)
        else:
            key = ck
        stream = getattr(self, "_sids", None) is not None and getattr(self, "_in_stream", False)
        i = self._dindex.get(key)
        if i is None and stream:
            i = self._sindex.get(key)
        if i is not None:
            return i
        i = next(self._sids if stream else self.ids)
        c = self.space.composition(comp)
        self.designs[i] = dict(key=key, composition=c, design=dict(design))
        (self._sindex if stream else self._dindex)[key] = i
        self._vd[i] = c
        self._vi[i] = self.designs[i]["design"]
        return i

    def _forget(self, did):
        if getattr(self, "_sids", None) is None or did < K7.STREAM_ID0:
            return super()._forget(did)
        d = self.designs.pop(did, None)               # a stream design: out of the stream's own index
        if d is None:
            return
        if self._sindex.get(d["key"]) == did:
            self._sindex.pop(d["key"], None)
        dict.pop(self._vd, did, None)
        dict.pop(self._vi, did, None)
        self._gone += 1

    def _restore(self, did):
        """Round 6's rebuild of a dropped stream design; with ``a7.ids`` into the stream's own index (never over a lab
        design's entry), keyed as ``design_id`` keys it."""
        if getattr(self, "_sids", None) is None or did < K7.STREAM_ID0:
            return super()._restore(did)
        starts, metas = self._batches
        j = bisect.bisect_right(starts, did) - 1
        if j < 0:
            return None
        seed, n, ids = metas[j]
        if ids is None:
            if not (starts[j] <= did < starts[j] + n):
                return None
            pos = did - starts[j]
        else:
            if did not in ids:
                return None
            pos = ids.index(did)
        ds = self.space.sample(n, seed=seed)
        if pos >= len(ds):
            return None
        design = ds[pos]
        comp = {e: round(design.get(e, 0.0), 3) for e in self.space.elements}
        key = tuple(sorted(comp.items()))
        if a7_on(self, "lots"):
            key = (key, tuple((v.name, float(f"{float(design[v.name]):.6g}")) for v in self.space.process
                              if v.name in design))
        rec = dict(key=key, composition=self.space.composition(comp), design=dict(design))
        self.designs[did] = rec
        self._sindex[key] = did
        dict.__setitem__(self._vd, did, rec["composition"])
        dict.__setitem__(self._vi, did, rec["design"])
        self._gone -= 1
        return rec

    def _part_noise(self, part) -> dict:
        if not self._hetero() or part.get("_n6b") is not None:
            return super()._part_noise(part)
        E = HETERO["edge"]
        m = 1.0 + E["gain"] * float(part.get("_edge6c", 0.0)) ** E["power"]
        P, R = R6B.NOISE["part"], self._nrng
        nz = dict(por=math.exp(m * R.normal(0.0, P["porosity"])), crack=math.exp(m * R.normal(0.0, P["crack"])),
                  grain=math.exp(m * R.normal(0.0, P["grain"])), ys=math.exp(m * R.normal(0.0, P["strength"])),
                  el=math.exp(m * R.normal(0.0, P["elongation"])),
                  rate=math.exp(m * R.normal(0.0, P["corrosion_rate"])),
                  attack=math.exp(m * R.normal(0.0, P["attack"])), eb=float(m * R.normal(0.0, P["eb_mV"])),
                  edge_mult=m)
        part["_n6b"] = nz
        self.noise_n["parts"] += 1
        return nz

    def _do_powder(self, a, now_h):
        if self._hetero():
            self._atom_edge = _edge(a.get("design") or {}, spaces.ATOMIZER)
        return super()._do_powder(a, now_h)

    def _usable(self, r):
        if not self._hetero():
            return super()._usable(r)
        m = float(r.get("usable_frac", 0.0))
        U = HETERO["usable_edge"]
        sd = R6B.NOISE["usable"]["sd"] * (1.0 + U["gain"] * self._atom_edge ** U["power"])
        if r.get("failed") or not (0.0 < m < 1.0) or m * (1.0 - m) <= sd * sd * 1.05:
            return r
        k = m * (1.0 - m) / (sd * sd) - 1.0
        self.noise_n["runs"] += 1
        return dict(r, usable_frac=float(self._nrng.beta(m * k, (1.0 - m) * k)), usable_frac_mean=m)

    def _m(self, name, sample, **kw):
        if not self._hetero():
            return super()._m(name, sample, **kw)
        out = R6.Campaign6._m(self, name, sample, **kw)       # the reading, before round 6b's offsets
        if not isinstance(out, dict):
            return out
        D = R6B.NOISE["drift"]
        fm = HETERO["fast"].get(name, 1.0)
        if name in D["rel"] or name in D["add"]:
            wk = int(max(self._t_route, 0.0) // WEEK)
            off = self._drift.get((name, wk))
            if off is None:
                names = sorted(set(D["rel"]) | set(D["add"]))
                rs = np.random.default_rng([int(self.spec.seed), 277, 1 if self.key == "flaime_al" else 2,
                                            names.index(name), wk])
                off = float(rs.normal())
                self._drift[(name, wk)] = off
                self.noise_n["sessions"] += 1
            out = dict(out)
            if name in D["rel"]:
                a, b, sd = D["rel"][name]
                f = math.exp(fm * sd * off)
                for k in [a] + ([b] if b else []) + (["d90_um"] if name == "psd" else []):
                    if isinstance(out.get(k), (int, float)):
                        out[k] = float(out[k]) * f
            else:
                k, sd = D["add"][name]
                for kk in [k] + (["Eb_mV", "Erp_mV"] if name == "corrosion_screen" else []):
                    if isinstance(out.get(kk), (int, float)):
                        out[kk] = float(out[kk]) + fm * sd * off
        F = HETERO["floor"]
        ks = [k for k in out if k in F and isinstance(out.get(k), (int, float)) and not isinstance(out.get(k), bool)]
        if ks:
            self._hrng_n += 1
            if self._keyed() and self._k7.depth > 0:
                rs = self.rng                       # round 8 (``a7.keyed``): the object's own generator
            else:
                if self._keyed():
                    self._k7.loose["c._hrng"] = self._k7.loose.get("c._hrng", 0) + 1
                rs = np.random.default_rng([int(self.spec.seed), 278, 1 if self.key == "flaime_al" else 2,
                                            self._hrng_n])
            out = dict(out)
            for k in sorted(ks):
                out[k] = float(out[k]) + fm * F[k] * float(rs.normal())
            if isinstance(out.get("rel_density"), float):
                out["rel_density"] = min(out["rel_density"], 1.0)
            for k in ("d50_um", "d10_um", "d90_um", "hv", "H_GPa", "E_GPa", "ys_MPa", "uts_MPa", "rate30_um_yr"):
                if isinstance(out.get(k), float) and out[k] < 0:
                    out[k] = 0.0
        return out

    def stock_report(self, t_end_h):
        r = super().stock_report(t_end_h)
        if getattr(self, "generous", False):
            r["mode"] = "generous"
            r["generous_rate_d"] = {k: round(v, 5) for k, v in sorted(self._gen.items())}
        r.update(self.metal_waits(t_end_h))
        genc = getattr(self, "_genc", None)
        r["cons_rule"] = "generous" if genc else "reorder"
        if genc:
            r["cons_sizing"] = self._cons_rule     # round 6e: 'use' (the lab's own use) or round 6d's 'cap'
            r["cons_rate_d"] = {k: round(v, 5) for k, v in sorted(genc.items())}
        r.update(self.cons_waits(t_end_h))
        return r


# ------------------------------------------------------------------------------------------------- the twin
class Twin6c(R6B.Twin6b):
    """Round 6b with Sterling's answers (``R6C``), drawn over ten years whatever its horizon (``DRAW_DAYS``)."""
    FAC = Facility6c
    CAMP = Campaign6c

    def __init__(self, specs: dict, policies: dict, plan="parallel", seed=0, horizon_days=1826,
                 scenario="historical", opts=None, pol_names=None):
        if horizon_days > DRAW_DAYS:
            raise ValueError(f"a round 6c run is drawn over {DRAW_DAYS} days; {horizon_days} is longer")
        super().__init__(specs, policies, plan=plan, seed=seed, horizon_days=DRAW_DAYS, scenario=scenario,
                         opts=opts, pol_names=pol_names)
        # the run's own end: only the loop and the reports read it. The campaigns keep the ten years they were made
        # with (``horizon_h``), since round 5's reorder rule trims an order to the days left before it and a lab with
        # no stopping rule doesn't know when it will be read
        self.h = horizon_days * H
        self.horizon_days = horizon_days
        self.r6c = r6c_of(opts)
        # round 6f (Sterling, PR 427, 2026-12-09): every GP keeps all its rows (``uncap``), and a suggestion's computing
        # time on the reference machine holds back the actions it proposes (``think``); SAASBO's GP becomes the default
        # GP once a suggestion would take longer than ``saas_max_h`` hours (``SAAS_MAX_H``)
        from twin.opt import think6
        from twin.opt.saas6 import SaasNode
        self.think_on = bool(self.r6c.get("think"))
        self._think_marks = tuple(d * H for d in READOUT_DAYS)
        self.saas_max_h = float((opts or {}).get("saas_max_h", SAAS_MAX_H))
        for pol in policies.values():
            nds = think6.nodes_of(pol)
            if self.r6c.get("uncap"):
                for nd in nds:
                    nd.max_n = None
            if self.think_on:
                think6.attach(pol)
                for nd in nds:
                    if isinstance(nd, SaasNode):
                        nd.fallback_h = self.saas_max_h

    def _stream_tick(self, g):
        """With ``a7.ids`` the stream numbers its designs on each campaign's own stream counter (``Campaign6c._sids``),
        so the lab's ids are the same whatever the stream's size."""
        sw = [c for c in self.campaigns.values() if getattr(c, "_sids", None) is not None]
        for c in sw:
            c._in_stream = True
        try:
            return super()._stream_tick(g)
        finally:
            for c in sw:
                c._in_stream = False

    def _stage_tick(self, g):
        """With ``a7.keyed`` each campaign's stage work of the day draws in its own context (``keyed7.stage``)."""
        if not any(getattr(c, "_k7", None) is not None for c in self.campaigns.values()):
            return super()._stage_tick(g)
        f = super()._stage_tick
        allc = self.campaigns
        try:
            for k, c in list(allc.items()):
                self.campaigns = {k: c}
                if getattr(c, "_k7", None) is not None:
                    K7.stage(c, int(g // H), lambda: f(g))
                else:
                    f(g)
        finally:
            self.campaigns = allc

    def keyed_report(self) -> dict:
        """Round 8: each campaign's keyed contexts by kind and the draws made outside every context (0 when all
        are keyed)."""
        out = {}
        for k, c in self.campaigns.items():
            st = getattr(c, "_k7", None)
            out[k] = dict(on=st is not None, ids=getattr(c, "_sids", None) is not None,
                          n=dict(st.n) if st is not None else None,
                          loose=K7.loose_counts(c) if st is not None else None)
        return out

    def report6(self) -> dict:
        r = super().report6()
        r["r6c"] = report6c(self)
        if any(getattr(c, "_k7", None) is not None or getattr(c, "_sids", None) is not None
               for c in self.campaigns.values()):
            r["keyed7"] = self.keyed_report()
        return r


def report6c(tw) -> dict:
    """What round 6c's switches did in one run: the used purchases (how, duds), the metal waits and the stock's
    money, the noise's spread, and the plates bought early; and round 6d's tracking of the consumables (each one's
    use, stock at every week's end, orders, money and waits, with metal's money beside them: ``consumables``) and the
    crucible pools' dates."""
    F = tw.fac4
    sch = F.sched
    used = sch.get("used", {})
    out = dict(switches=tw.r6c, note=NOTES6C["t"], draw_days=DRAW_DAYS,
               cons_rule=(getattr(tw, "opts", None) or {}).get("cons_rule", "use"),
               used=dict(rule=dict(TRADE, p_dud=P_DUD, kind=KIND, recovery=RECOVERY, bind=BIND),
                         bought=sorted(used), collected=sorted(k for k, v in used.items() if v.get("how") == "pickup"),
                         duds=sorted(k for k, v in used.items() if v.get("dud")),
                         usd_saved=round(sum(v.get("usd_saved", 0.0) for v in used.values()), 2),
                         days_bought={k: v.get("days_bought") for k, v in sorted(used.items())}))
    st, cons = {}, {}
    for k, c in tw.campaigns.items():
        w = c.metal_waits(tw.h) if hasattr(c, "metal_waits") else {}
        stock_usd = sum(u for t, u, cat, _ in c.cash if cat == "stock" and t <= tw.h)
        st[k] = dict(w, rule=getattr(c, "stock_rule", c.stock_mode), stock_usd=round(stock_usd, 2),
                     left_usd=c.stock_report(tw.h)["left_usd"])
        if hasattr(c, "cons_report"):               # round 6d: each consumable tracked, metal's money beside it
            cr = c.cons_report(tw.h / H, full=True)
            st[k].update(c.cons_waits(tw.h), cons_rule="generous" if c._genc else "reorder",
                         cons_sizing=c._cons_rule if c._genc else None,
                         cons_usd=cr["cons"]["bought_usd"], cons_left_usd=cr["cons"]["left_usd"],
                         metal_usd=cr["metal"]["bought_usd"], metal_left_usd=cr["metal"]["left_usd"])
            cons[k] = cr
    out["stock"] = st
    if cons:
        out["consumables"] = dict(items=list(CONSUM), rule=dict(GEN=dict((kk, v) for kk, v in GEN.items()
                                                                          if kk != "source"),
                                                                CONS=CONS, peak=STOCK_PEAK_CONS, use=CONS_USE),
                                  campaigns=cons)
    if tw.r6c.get("cold"):                          # round 6e: what each campaign learned from cold melts
        out["cold"] = {k: c.cold_report() for k, c in tw.campaigns.items() if hasattr(c, "cold_report")}
    pools = {fam: dict(on_shelf_t0=bool(r.get("on_shelf_t0")), arrive_d=round(r["arrive_h"] / H, 2),
                       lead_d=None if r.get("lead_h") is None else round(r["lead_h"] / H, 2))
             for fam, r in getattr(F, "crucibles", {}).items()}
    if pools:
        out["crucible_pools"] = pools
    if tw.d4.get("noise"):
        out["hetero"] = dict(on=bool(tw.r6c.get("hetero")), scales={k: v.get("what") for k, v in HETERO.items()},
                             readings_with_floor={k: getattr(c, "_hrng_n", 0) for k, c in tw.campaigns.items()})
    pre = (getattr(tw, "opts", None) or {}).get("pre0")
    if pre:
        out["pre0"] = dict(days=float(pre.get("days", PRE0["days"])), items=list(pre.get("items", PRE0["items"])))
    if tw.r6c.get("uncap") or tw.r6c.get("think"):
        out["r6f"] = report6f(tw)
    return out


def report6f(tw) -> dict:
    """Round 6f in one run: each campaign's GP rows (``uncap``: every row kept), the hours its policy's suggestions
    were charged on the reference machine and the delays they caused (``think``), by kind of work and by week, and,
    for SAASBO, when its GP became the default GP, at what n and why."""
    from twin.opt import think6
    from twin.opt.saas6 import SaasNode
    out = dict(note="2026-12-09", uncap=bool(tw.r6c.get("uncap")), think=bool(tw.r6c.get("think")),
               ref=think6.REF["machine"], saas_max_h=getattr(tw, "saas_max_h", None), campaigns={})
    T = getattr(tw, "_think", {}) or {}
    for k, c in tw.campaigns.items():
        pol = c.policy
        led = getattr(pol, "think", None)
        nds = think6.nodes_of(pol)
        rows = [int(nd.n) for nd in nds if nd.ready()]
        r = dict(gp_outputs=len(nds), gp_rows_max=max(rows) if rows else 0, gp_rows_total=int(sum(rows)),
                 capped=sorted({nd.max_n for nd in nds if nd.max_n is not None}))
        if led is not None:
            t = T.get(k, {})
            r.update(charged_h=round(led["s"] / 3600.0, 4), max_call_h=round(t.get("max_h", 0.0), 4),
                     delay_h=round(t.get("hours", 0.0), 4), calls_charged=t.get("calls", 0),
                     calls_held=t.get("held", 0), calls_over_h=dict(t.get("over", {})),
                     acts_delayed=t.get("acts", 0),
                     by={w: dict(h=round(led.get(f"{w}_s", 0.0) / 3600.0, 4), n=led.get(f"n_{w}", 0))
                         for w in ("fit", "rebuild", "nuts", "acq")},
                     weeks_h={w: round(h, 4) for w, h in sorted(t.get("weeks", {}).items(), key=lambda x: int(x[0]))})
        sw = [nd.switched for nd in nds if isinstance(nd, SaasNode)]
        if sw or any(isinstance(nd, SaasNode) for nd in nds):
            r["saas"] = dict(nodes=sum(1 for nd in nds if isinstance(nd, SaasNode)),
                             nuts_fits=sum(getattr(nd, "fits", 0) for nd in nds if isinstance(nd, SaasNode)),
                             switched=[x for x in sw if x is not None])
        out["campaigns"][k] = r
    return out


# ------------------------------------------------------------------------------------------------- readouts
def spend_as_of(tw, day: float) -> dict:
    """The money at ``day`` as a run that ended that day reports it (``spend_at``): the lab's weekly costs are booked at
    each week's end and the last part-week at the run's end, so a longer run's ``spend_at(day)`` would leave out the
    part-week a shorter run books. With this, a readout is exactly the shorter run's figure."""
    h0, ev0 = tw.h, getattr(tw, "_spend_ev", None)
    try:
        tw.h, tw._spend_ev = day * H, None
        return tw.spend_at(day * H)
    finally:
        tw.h, tw._spend_ev = h0, ev0


def known_h(x: dict) -> float:
    """When the lab knew a result: its release from a person's review or meeting window (``t_seen_h``, round 5's
    decision windows), else its own time. A demonstration keeps its measurement time (``t_h``) when it was held, so
    a run that ends while a result is held never counts it, and a readout of a longer run mustn't either."""
    return float(x.get("t_seen_h", x["t_h"]))


def at_day(out: dict, day: float) -> dict:
    """Each campaign's best new alloy and new alloys tested as a run that ended on ``day`` reports them (what was
    known by then: ``known_h``)."""
    res = {}
    for k, cr in out["campaigns"].items():
        new = [x for x in cr.get("demonstrated", []) if not x.get("ref") and known_h(x) <= day * H + 1e-6]
        res[k] = dict(best_new=round(max([x["u"] for x in new] or [0.0]), 4), n_new_alloys=len({x["design"]
                                                                                                for x in new}))
    return res


def readouts(tw, out: dict, oracle: dict | None = None) -> dict:
    """The run read at two, three, five and ten years (those within its horizon), each exactly as a run that ended
    that day reports it: each campaign's best new alloy and new alloys tested (what was known by then, ``at_day``),
    its money and the lab's by category (``spend_as_of``), its metal waits, and (round 6d) its consumables' waits, use,
    orders and stock beside metal's money (``Campaign6c.cons_report``); and, for the decade question, the first
    day its best new alloy was within 5, 2 and 1 % of the oracle's best (on the curve's days, the measurement times,
    as round 6's targets are)."""
    if oracle is None:
        import json
        from twin import bench2 as B2
        o = json.loads((B2.OUT / "oracle.json").read_text())
        oracle = {k: o[k]["best_found"]["utility"] for k in ("flaime_al", "onr_cu")}
    res = dict(days=[d for d in READOUT_DAYS if d <= tw.horizon_days + 1e-9], at={}, within={})
    for k, cr in out["campaigns"].items():
        curve = cr.get("curve_new") or []
        res["within"][k] = {f"{p:g}": next((d for d, _, b in curve if b >= (1.0 - p) * oracle[k] - 1e-12), None)
                            for p in WITHIN}
        res["within"][k]["oracle_best"] = oracle[k]
    c_by = tw.campaigns
    for D in res["days"]:
        at = spend_as_of(tw, D)
        row = dict(lab={kk: round(v, 2) for kk, v in at["lab"].items()}, campaigns={})
        known = at_day(out, D)
        for k, cr in out["campaigns"].items():
            c = c_by[k]
            w = c.metal_waits(D * H) if hasattr(c, "metal_waits") else {}
            row["campaigns"][k] = dict(best_new=known[k]["best_new"], n_new_alloys=known[k]["n_new_alloys"],
                                       spend={kk: round(v, 2) for kk, v in at["campaigns"][k].items()},
                                       metal_wait_days=w.get("metal_wait_days"), other_wait_days=w.get("other_wait_days"))
            if getattr(c, "_cold_on", False):        # round 6e: the freezes read by then
                row["campaigns"][k]["cold_reads"] = sum(1 for th, _, _, _ in c._cold if th < D * H)
            if getattr(tw, "think_on", False):        # round 6f: the suggestions' delay by then (exact, as a run
                # that ended that day would count it: every charged call at or before the day's last step)
                to = ((getattr(tw, "_think", None) or {}).get(k) or {}).get("to", {})
                row["campaigns"][k]["think_h"] = round(to.get(str(int(D)), 0.0), 4)
            if hasattr(c, "cons_report"):           # round 6d: the consumables beside metal, as of that day
                tr = c.cons_report(D)
                row["campaigns"][k].update(
                    cons_wait_days=c.cons_waits(D * H)["cons_wait_days"],
                    metal_usd=tr["metal"]["bought_usd"], metal_left_usd=tr["metal"]["left_usd"],
                    cons_usd=tr["cons"]["bought_usd"], cons_left_usd=tr["cons"]["left_usd"],
                    consumables={it: {kk: v for kk, v in r.items() if kk in ("used", "bought_usd", "on_hand",
                                                                            "left_usd", "wait_days")}
                                 for it, r in tr["items"].items()})
        res["at"][str(D)] = row
    return res
