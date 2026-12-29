"""Tier 1's bookings after day 730, what they cost, and tier 1's spending to day 730 without them.

    cd vertical-lab && python out/twin6/checks/late6.py        # -> late6.json and late6.md beside this file

Tier 1 (``runs/arms_pre.jsonl.xz``: twin tree e3d828c, every Dec 4 switch off, the queue without an end) booked steps
that start long after the two years: round 5's admission rule checks the gating station alone, and with money no
longer limiting anything (round 6) the steps after it queued without limit (notes/twin_round6.md, section 12.5).
Each step is paid when it is booked (``Campaign6._route``), at its station's fee and hourly rate drifted 3 % a year to
the date the step starts (``Market.service_price``), so a step booked for day 77,218 is paid in full on the day it
is booked, at about 520 times today's price.

This prices every booking in each run's event log the way ``_route`` did: ``(fee + rate x hours) x (1 + drift) **
(start day / 365)``, with each station's fee and rate read from the engine itself (a twin built for each lab, not
run). Priced over all of a run's bookings, the partners' and core facilities' fees must come to the row's own
``partners_services`` total, which checks the method (``checks`` in late6.json). Then, per run and per arm:

* bookings: jobs at a station, the HPC stream and the scale-up stages left out; the robot cell's transfers and
  operators' hands-on time (booked beside a station's job) are counted apart, as helpers;
* bookings that start after day 730, the latest start, and which stations they queue at;
* the money those late bookings were charged: partners' and core facilities' fees (``partners_services``) and the
  lab's own stations' fees (``consumables``), as charged and at day-0 prices (the drift's share);
* tier 1's spending to day 730: the row's two-year totals less the late bookings' fees. Not taken out, so the figures
  are upper bounds: each late action's own supplies ($25-$120 an action, charged with it, not drifted) and the stock
  bought for it (ordered by day 730; on a cash basis it was spent). The scale-up stages are charged when they start,
  so the row already leaves out those after day 730.

Every figure is tier 1's and is superseded by tier 1b's (the same runs with the Dec 4 notes, among them the queue
rule). Runs no simulation; reads only committed rows and event logs. Everything is simulated.
"""
from __future__ import annotations

import json
import lzma
import os
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
VL = HERE.parents[2]
sys.path.insert(0, str(VL))
os.environ.setdefault("TWIN_PIN", "portable")
os.environ.setdefault("PYTHONHASHSEED", "0")

from twin import bench2 as B2  # noqa: E402
from twin import bench6 as B   # noqa: E402

END_D = 730
END_H = END_D * 24.0
CAMPS = ("flaime_al", "onr_cu")
CNAME = {"flaime_al": "aluminium", "onr_cu": "copper"}
LABS = {"vertical": ("parallel", "automated"), "conventional": ("external", "conventional")}
POLS = ("fast", "bofn3", "pkgfn3")
PNAME = {"fast": "heuristic (Al) / funnel (Cu)", "bofn3": "BOFN", "pkgfn3": "pKGFN"}
STOCKS = ("reorder", "lean")
SNAME = {"reorder": "stocked", "lean": "lean"}
HELPERS = ("robot", "operator")
OWN = ("stock", "consumables", "partners_services", "stages")


def station_tables() -> dict:
    """Each lab's stations as the engine builds them: fee per job, rate per hour, and the service drift."""
    from twin import campaign as C
    from twin import round6 as R6
    out = {}
    for lab, (plan, _) in LABS.items():
        cfg = B._cfg(lab, plan, "fast", "reorder", 0, dec4=False)
        specs = {k: C.Spec(k, R6.REFERENCE_USD[k], B2.WIP[k], 0, 1.0, stock="reorder") for k in CAMPS}
        tw = R6.Twin6(specs, B.make_policies("fast", 0), plan=plan, seed=0, horizon_days=END_D, opts=cfg["opts"],
                      pol_names=B.pol_names("fast"))
        out[lab] = dict(stations={k: (float(r.st.fee_usd), float(r.st.rate_usd_h)) for k, r in tw.fac4.res.items()},
                        drift=float(tw.campaigns["flaime_al"].market.sc.service_drift))
    return out


def one(row, tabs) -> dict:
    cfg = row["cfg"]
    tab = tabs[cfg["lab"]]
    st, g = tab["stations"], 1.0 + tab["drift"]
    p = VL / row["events_file"]
    js = json.loads(lzma.decompress(p.read_bytes()))
    res = {}
    for k in CAMPS:
        res[k] = dict(n=0, n_late=0, helpers=0, helpers_late=0, stages_late=0, latest_d=None,
                      ps_all=0.0, ps_late=0.0, cons_late=0.0, ps_late_d0=0.0, cons_late_d0=0.0,
                      late_by_station=defaultdict(int), latest_by_station={}, draws={})
    for e in js["events"]:
        s = e["station"]
        if s == "hpc":
            continue
        k = e["campaign"]
        r = res[k]
        late = e["t0_h"] > END_H
        what = str(e.get("what") or "")
        if what.startswith("stage"):
            r["stages_late"] += late
            continue
        if what in ("charge", "blend_ded") and s not in HELPERS:
            key = (what, e.get("sample"))                    # a lot's charge cups, or one blend screen's deposit
            t = r["draws"].get(key)
            r["draws"][key] = e["t0_h"] if t is None else min(t, e["t0_h"])
        if s in HELPERS:
            r["helpers"] += 1
            r["helpers_late"] += late
            if late:
                r["late_by_station"][s] += 1
            continue
        r["n"] += 1
        fee, rate = st.get(s, (0.0, 0.0))
        base = fee + rate * (e["t1_h"] - e["t0_h"])
        u = base * g ** (e["t0_h"] / 24.0 / 365.0)
        inhouse = s.endswith("@vcl")
        if not inhouse:
            r["ps_all"] += u
        if late:
            r["n_late"] += 1
            r["late_by_station"][s] += 1
            d = e["t0_h"] / 24.0
            r["latest_d"] = d if r["latest_d"] is None else max(r["latest_d"], d)
            r["latest_by_station"][s] = max(r["latest_by_station"].get(s, 0.0), d)
            if inhouse:
                r["cons_late"] += u
                r["cons_late_d0"] += base
            else:
                r["ps_late"] += u
                r["ps_late_d0"] += base
    out = dict(run_id=B.run_id(cfg), lab=cfg["lab"], policy=cfg["policy"], stock=cfg["stock"], seed=cfg["seed"],
               camps={})
    tot = row["r6"]["spend"]["totals"]["campaigns"]
    for k in CAMPS:
        r = res[k]
        T = {c: float(tot[k][c]) for c in OWN}
        to730 = dict(T)
        to730["partners_services"] = T["partners_services"] - r["ps_late"]
        to730["consumables"] = T["consumables"] - r["cons_late"]
        dr = r.pop("draws")
        r["draws"] = {w: dict(n=sum(1 for (ww, _), t in dr.items() if ww == w),
                              late=sum(1 for (ww, _), t in dr.items() if ww == w and t > END_H))
                      for w in ("charge", "blend_ded")}
        nd = sum(v["n"] for v in r["draws"].values())
        r["draws_late_frac"] = (sum(v["late"] for v in r["draws"].values()) / nd) if nd else 0.0
        # the stock bought for late work, roughly: the stock money in proportion to the material draws (lot charges
        # and blend screens, counted alike) whose first booking starts after day 730; the metal is drawn, and the
        # reorder heuristic reorders, when the action is admitted
        r["stock_late_est"] = T["stock"] * r["draws_late_frac"]
        to730_est = dict(to730)
        to730_est["stock"] = T["stock"] - r["stock_late_est"]
        r["late_by_station"] = dict(sorted(r["late_by_station"].items(), key=lambda kv: -kv[1]))
        out["camps"][k] = dict(r, booked=T, booked_total=sum(T.values()), to730=to730, to730_total=sum(to730.values()),
                               to730_est=to730_est, to730_est_total=sum(to730_est.values()),
                               late_usd=r["ps_late"] + r["cons_late"], late_usd_d0=r["ps_late_d0"] + r["cons_late_d0"],
                               ps_row=T["partners_services"])
    return out


def med(v):
    v = [x for x in v if x is not None]
    return float(np.median(v)) if v else None


def fusd(x):
    if x is None:
        return "-"
    a = abs(x)
    if a >= 1e6:
        return f"${x / 1e6:.2f}M"
    if a >= 1e4:
        return f"${x / 1e3:.0f}k"
    if a >= 1e3:
        return f"${x / 1e3:.1f}k"
    return f"${x:.0f}"


def fint(x):
    return "-" if x is None else f"{x:,.0f}"


def main():
    rows = B.load("arms_pre")
    assert len(rows) == 192 and len({B.run_id(r["cfg"]) for r in rows}) == 192, len(rows)
    assert all(not (r["cfg"]["opts"] or {}).get("dec4") for r in rows)
    trees = sorted({r["code"]["twin_tree"] for r in rows})
    tabs = station_tables()
    runs = [one(r, tabs) for r in sorted(rows, key=lambda r: B.run_id(r["cfg"]))]
    # ---- the check: priced fees at partners and core facilities over every booking = the row's partners_services
    dev = []
    for x in runs:
        for k in CAMPS:
            c = x["camps"][k]
            if c["ps_row"] > 0:
                dev.append((abs(c["ps_all"] - c["ps_row"]) / c["ps_row"], x["run_id"], k, c["ps_all"], c["ps_row"]))
    dev.sort(reverse=True)
    checks = dict(campaign_runs=len(dev), exact_to_1usd=sum(1 for d in dev if abs(d[3] - d[4]) < 1.0),
                  within_0p1pct=sum(1 for d in dev if d[0] < 1e-3), within_2pct=sum(1 for d in dev if d[0] < 0.02),
                  worst=[dict(run_id=r, camp=k, priced=round(a, 2), row=round(b, 2), rel=round(d, 5))
                         for d, r, k, a, b in dev[:5]])
    # ---- per arm
    arms = {}
    for lab in LABS:
        for pol in POLS:
            for stk in STOCKS:
                xs = [x for x in runs if x["lab"] == lab and x["policy"] == pol and x["stock"] == stk]
                a = dict(n=len(xs), camps={})
                for k in CAMPS:
                    cs = [x["camps"][k] for x in xs]
                    a["camps"][k] = dict(
                        bookings_total=sum(c["n"] for c in cs), late_total=sum(c["n_late"] for c in cs),
                        late_median=med([c["n_late"] for c in cs]), late_max=max(c["n_late"] for c in cs),
                        runs_with_late=sum(1 for c in cs if c["n_late"]),
                        late_share=sum(c["n_late"] for c in cs) / max(sum(c["n"] for c in cs), 1),
                        helpers_late_total=sum(c["helpers_late"] for c in cs),
                        latest_d_median=med([c["latest_d"] for c in cs]),
                        latest_d_max=max((c["latest_d"] or 0.0) for c in cs) or None,
                        late_usd_median=med([c["late_usd"] for c in cs]), late_usd_max=max(c["late_usd"] for c in cs),
                        late_usd_d0_median=med([c["late_usd_d0"] for c in cs]),
                        booked_total_median=med([c["booked_total"] for c in cs]),
                        to730_total_median=med([c["to730_total"] for c in cs]),
                        to730_est_total_median=med([c["to730_est_total"] for c in cs]),
                        stock_late_est_median=med([c["stock_late_est"] for c in cs]),
                        draws_total={w: sum(c["draws"][w]["n"] for c in cs) for w in ("charge", "blend_ded")},
                        draws_late={w: sum(c["draws"][w]["late"] for c in cs) for w in ("charge", "blend_ded")},
                        draws_late_frac_median=med([c["draws_late_frac"] for c in cs]),
                        late_frac_median=med([c["late_usd"] / c["booked_total"] if c["booked_total"] else 0.0
                                              for c in cs]),
                        booked_median={cat: med([c["booked"][cat] for c in cs]) for cat in OWN},
                        to730_median={cat: med([c["to730"][cat] for c in cs]) for cat in OWN},
                        late_by_station=_sum_dicts([c["late_by_station"] for c in cs]))
                arms[f"{lab}|{pol}|{stk}"] = a
    worst = max(((x, k) for x in runs for k in CAMPS), key=lambda xk: xk[0]["camps"][xk[1]]["booked_total"])
    wx, wk = worst
    out = dict(what=__doc__.split("\n\n")[0], baseline=dict(experiment="arms_pre", twin_trees=trees, n_rows=len(rows),
                                                         dec4="off (every switch)", queue="without an end"),
               superseded_by="tier 1b (experiment arms: the same 192 runs with the five Dec 4 switches on)",
               end_day=END_D, drift={lab: t["drift"] for lab, t in tabs.items()}, checks=checks, arms=arms,
               worst=dict(run_id=wx["run_id"], camp=wk, **{kk: wx["camps"][wk][kk] for kk in
                                                          ("booked", "booked_total", "to730", "to730_total", "late_usd",
                                                           "late_usd_d0", "n", "n_late", "latest_d", "draws",
                                                           "stock_late_est", "to730_est_total")}),
               runs=[dict(run_id=x["run_id"], **{k: {kk: x["camps"][k][kk] for kk in
                                                     ("n", "n_late", "helpers_late", "stages_late", "latest_d",
                                                      "late_usd", "late_usd_d0", "booked_total", "to730_total",
                                                      "draws", "stock_late_est", "to730_est_total")}
                                                 for k in CAMPS}) for x in runs])
    (HERE / "late6.json").write_text(json.dumps(B2._jsonable(out), indent=1) + "\n")
    (HERE / "late6.md").write_text(md(out))
    print((HERE / "late6.md").read_text()[:3000])


def _sum_dicts(ds):
    o = defaultdict(int)
    for d in ds:
        for k, v in d.items():
            o[k] += v
    return dict(sorted(o.items(), key=lambda kv: -kv[1]))


def md(S) -> str:
    A, C = S["arms"], S["checks"]
    L = ["# Tier 1's bookings after day 730, and its spending to day 730", "",
         "Made by `out/twin6/checks/late6.py` from tier 1's committed rows and event logs (`runs/arms_pre.jsonl.xz`, "
         f"twin tree `{S['baseline']['twin_trees'][0][:7]}`, every Dec 4 switch off, the queue without an end). "
         "**Every number here is tier 1's and is superseded by tier 1b's** (the same runs with the five Dec 4 "
         "switches, among them the queue rule). Everything is simulated. Medians over 16 seeds.", "",
         "Each step is paid when it is booked, at its station's fee and hourly rate drifted "
         f"{S['drift']['vertical'] * 100:.0f} % a year to the day the step starts, so a booking far past the two years "
         "is paid in full by day 730 at a price many times today's. Bookings are jobs at a station (the HPC stream, the "
         "scale-up stages and the helpers beside a job, the robot cell and operators, left out); the late money is "
         "their fees as charged. Tier 1's spending to day 730 is the row's two-year spending less that money: an upper "
         "bound, since each late action's own supplies ($25-$120 an action) and the stock bought for it stay in.", "",
         f"**The method checks out:** priced over every booking, the partners' and core facilities' fees equal the "
         f"row's own `partners_services` total to the dollar in {C['exact_to_1usd']} of {C['campaign_runs']} campaign "
         f"runs, within 2 % in {C['within_2pct']} (the worst: {C['worst'][0]['rel'] * 100:.1f} %).", "",
         "## 1. Bookings after day 730, per arm", "",
         "| Lab | Policy | Stock | Campaign | Bookings in all (16 seeds) | Starting after day 730 | Share | Runs with any | "
         "Median a run | Latest start, median (max) | Helpers' jobs after day 730 |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for key, a in A.items():
        lab, pol, stk = key.split("|")
        for k in CAMPS:
            c = a["camps"][k]
            L.append(f"| {LABS[lab][1]} | {PNAME[pol]} | {SNAME[stk]} | {CNAME[k]} | {fint(c['bookings_total'])} | "
                     f"{fint(c['late_total'])} | {c['late_share'] * 100:.1f} % | {c['runs_with_late']}/16 | "
                     f"{fint(c['late_median'])} | {fint(c['latest_d_median'])} ({fint(c['latest_d_max'])}) | "
                     f"{fint(c['helpers_late_total'])} |")
    L += ["", "## 2. The money: charged by day 730 for work after it, and tier 1's spending to day 730", "",
          "A campaign's own money: stock, consumables, partners and services, and scale-up stages. *Booked* is the "
          "row's two-year total; *late* is what the bookings after day 730 were charged (at day-0 prices in brackets); "
          "*to day 730, fees out* is booked less the late fees. The stock is harder: an action's metal is drawn, and the "
          "reorder heuristic reorders, when the action is admitted, so the stock money also paid for late work. The "
          "last column takes out the stock money in proportion to the material draws (a lot's charge cups, a blend "
          "screen's blend) whose first booking starts after day 730, counted alike: a rough estimate.", "",
          "| Lab | Policy | Stock | Campaign | Booked (row) | Late fees, as charged (day-0 prices) | Late share | "
          "To day 730, fees out | Material draws for late work (lots + blend screens, 16 seeds) | **To day 730, "
          "fees and that stock out (estimate)** | Worst run's late fees |",
          "|---|---|---|---|---|---|---|---|---|---|---|"]
    for key, a in A.items():
        lab, pol, stk = key.split("|")
        for k in CAMPS:
            c = a["camps"][k]
            L.append(f"| {LABS[lab][1]} | {PNAME[pol]} | {SNAME[stk]} | {CNAME[k]} | {fusd(c['booked_total_median'])} | "
                     f"{fusd(c['late_usd_median'])} ({fusd(c['late_usd_d0_median'])}) | "
                     f"{c['late_frac_median'] * 100:.0f} % | {fusd(c['to730_total_median'])} | "
                     f"{sum(c['draws_late'].values()):,} of {sum(c['draws_total'].values()):,} "
                     f"({c['draws_late_frac_median'] * 100:.0f} % a run) | **{fusd(c['to730_est_total_median'])}** | "
                     f"{fusd(c['late_usd_max'])} |")
    w = S["worst"]
    L += ["", f"**The most expensive campaign run** is `{w['run_id']}`, {CNAME[w['camp']]}: {fusd(w['booked_total'])} "
          f"booked, of which {fusd(w['late_usd'])} was charged for {w['n_late']:,} bookings that start after day 730 "
          f"(the latest on day {w['latest_d']:,.0f}); at day-0 prices those bookings would have cost "
          f"{fusd(w['late_usd_d0'])}. {w['draws']['blend_ded']['late']:,} of its {w['draws']['blend_ded']['n']:,} blend "
          f"screens start after day 730. Its spending to day 730 is {fusd(w['to730_total'])} with the late fees out, "
          f"and about {fusd(w['to730_est_total'])} with their stock out too.", "",
          "## 3. Where the late bookings queue (all 16 seeds, the five stations with most)", "",
          "| Lab | Policy | Stock | Campaign | Stations (bookings after day 730) |", "|---|---|---|---|---|"]
    for key, a in A.items():
        lab, pol, stk = key.split("|")
        for k in CAMPS:
            c = a["camps"][k]
            top = list(c["late_by_station"].items())[:5]
            if top:
                L.append(f"| {LABS[lab][1]} | {PNAME[pol]} | {SNAME[stk]} | {CNAME[k]} | "
                         + ", ".join(f"`{s}` {n:,}" for s, n in top) + " |")
    L += ["", "## 4. Tier 1's spending to day 730 by category (medians)", "",
          "| Lab | Policy | Stock | Campaign | Stock | Consumables | Partners and services | Stages | All |",
          "|---|---|---|---|---|---|---|---|---|"]
    for key, a in A.items():
        lab, pol, stk = key.split("|")
        for k in CAMPS:
            c = a["camps"][k]["to730_median"]
            L.append(f"| {LABS[lab][1]} | {PNAME[pol]} | {SNAME[stk]} | {CNAME[k]} | {fusd(c['stock'])} | "
                     f"{fusd(c['consumables'])} | {fusd(c['partners_services'])} | {fusd(c['stages'])} | "
                     f"{fusd(a['camps'][k]['to730_total_median'])} |")
    return "\n".join(L) + "\n"


if __name__ == "__main__":
    main()
