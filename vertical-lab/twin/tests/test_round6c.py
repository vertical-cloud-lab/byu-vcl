"""Round 6c (twin/round6c.py): Sterling's answers to round 6's six decisions behind ``opts['r6c']``, round 6d's
fourth switch (``consum``: the consumables never run out, and are tracked), and round 6e's (the consumables sized from
the lab's own use; ``cold``: the lab learns from cold melts). Short runs only."""
from __future__ import annotations

import json
import os

import numpy as np
import pytest

os.environ.setdefault("TWIN6_OUT", "/tmp/twin6_test")

from twin import bench6 as B6  # noqa: E402
from twin import round4 as R4  # noqa: E402
from twin import round6 as R6  # noqa: E402
from twin import round6b as R6B  # noqa: E402
from twin import round6c as R6C  # noqa: E402
from twin import spaces  # noqa: E402

H = 24.0


def _short(cfg, days):
    os.environ["TWIN6_DAYS"] = str(days)
    try:
        out, tw = B6.simulate(cfg)
    finally:
        os.environ.pop("TWIN6_DAYS", None)
    return out, tw


# ------------------------------------------------------------------------------------------------- switches and ids
def test_switches_and_ids():
    assert B6.R6C_KEYS == R6C.R6C
    assert R6C.r6c_of(None) == {} and R6C.r6c_of({"r6c": True}) == {k: True for k in R6C.R6C}
    on = dict(used=True, hetero=True, stock=True, consum=True, cold=True, uncap=True, think=True)
    assert R6C.r6c_of({"r6c": {"used": False}}) == dict(on, used=False)
    assert R6C.r6c_of({"r6c": {"consum": False}}) == dict(on, consum=False)
    assert R6C.r6c_of({"r6c": {"cold": False}}) == dict(on, cold=False)
    assert R6C.r6c_of({"r6c": {"uncap": False, "think": False}}) == dict(on, uncap=False, think=False)
    assert B6._r6c("no-consum") == {"consum": False} and B6._r6c("no-cold") == {"cold": False}
    assert B6._r6c("no-uncap,no-think") == {"uncap": False, "think": False}
    assert B6._r6c("no-used,no-hetero") == {"used": False, "hetero": False}
    assert B6._r6c("true") is True and B6._r6c("off") is None and B6._r6c(dict(used=True)) is True
    with pytest.raises(ValueError):
        B6._r6c("no-coffee")
    assert B6._pre0(60) == dict(days=60.0) and B6._pre0("0") is None and B6._pre0(None) is None
    c = B6._cfg("vertical", "parallel", "fast", "generous", 3, r6c=True)
    assert c["days"] == B6.DAYS6C and B6.run_id(c) == "r6c_vertical_parallel_fast_generous_s3"
    c = B6._cfg("vertical", "parallel", "fast", "generous", 3, days=730, r6c="no-used", pre0=60)
    assert B6.run_id(c) == "r6c_vertical_parallel_fast_generous_s3_no6c-used_pre60_d730"
    assert B6.run_id(B6._cfg("conventional", "external", "bofn3", "generous", 0, days=B6.DECADE, r6c=True)) \
        == "r6c_conventional_external_bofn3_generous_s0_d3652"
    # round 6e: round 6d's sizing of the consumables is an option for pilots, named in the id
    assert B6.run_id(B6._cfg("vertical", "parallel", "fast", "generous", 0, r6c="no-cold", cons_rule="cap")) \
        == "r6c_vertical_parallel_fast_generous_s0_no6c-cold_cons_rule-cap"
    # round 6b's and tier 1's ids and configs are untouched
    assert B6._cfg("vertical", "parallel", "fast", "reorder", 0)["days"] == 730
    assert B6.run_id(B6._cfg("vertical", "parallel", "fast", "reorder", 0)) == "r6b_vertical_parallel_fast_reorder_s0"


def test_grid():
    E = B6.EXPERIMENTS
    arms = E["arms"]
    assert len(arms) == 2 * 3 * B6.N_SEEDS
    assert all(c["opts"]["r6c"] is True and c["opts"]["dec4"] is True and c["stock"] == "generous"
               and c["days"] == B6.DAYS6C for c in arms)
    dec = E["decade"] + E["decade_pkgfn3"] + E["decade_bofn3"]
    assert len(dec) == 2 * 3 * B6.FLOOR and all(c["days"] == B6.DECADE for c in dec)
    assert {c["seed"] for c in dec} == set(range(B6.FLOOR))
    # every sensitivity runs two years, against the grid's two-year readout of the same seeds; round 6g's 2 x 2 runs
    # five years, like the grid
    five = ("arms_pre", "arms", "g_arms", "g_arms_cap")
    for n, cs in E.items():
        if n not in five and not n.startswith("decade") and n not in B6.SAAS_EXPERIMENTS and \
                n not in B6.RAND_EXPERIMENTS:                       # (random search, five years: test_random6.py)
            assert all(c["days"] == B6.SENS_DAYS and c["opts"].get("r6c") for c in cs), n
    assert all(c["days"] == B6.DAYS6C and c["opts"].get("r6c") for n in five[2:] for c in E[n])
    # round 6d: with the consumables' opening stock on the shelf at t = 0, pre60 is moot and leaves the grid
    assert "pre60" not in E and "pre60" not in B6.TIERS and set(B6.TIERS) == set(E)
    # decision 3's cost: the grid's arms with the reorder rule for metal, paired by seed with its two-year readout
    ns = E["nostock"]
    assert len(ns) == 2 * 3 * B6.N_SEEDS and all(c["stock"] == "reorder" and c["opts"]["r6c"] == dict(stock=False)
                                                  for c in ns)
    want = {(c["lab"], c["policy"], c["seed"]) for c in arms}
    assert {(c["lab"], c["policy"], c["seed"]) for c in ns} == want
    assert all(B6.run_id(c).endswith("_no6c-stock_d730") for c in ns)
    # round 6e: the consumables' cost, the grid's arms with the consumables allowed to run out (round 5's rule)
    nc = E["nocons"]
    assert len(nc) == 2 * 3 * B6.N_SEEDS and B6.TIERS["nocons"] == 2
    assert all(c["stock"] == "generous" and c["opts"]["r6c"] == dict(consum=False) for c in nc)
    assert {(c["lab"], c["policy"], c["seed"]) for c in nc} == want
    assert all(B6.run_id(c).endswith("_no6c-consum_d730") for c in nc)
    assert len(B6.by_id()) == sum(len(v) for v in E.values())
    # every group has a time, and the five-year arms are priced past two years
    tm = B6.timings()
    for n, cs in E.items():
        for c in cs:
            assert B6.est_seconds(c, tm) is not None, B6.run_id(c)
    g = B6.group_key(arms[0])
    assert tm[g]["seconds"] == pytest.approx(tm[g]["seconds_2y"] * B6.DAYS6C / 730, abs=0.1)


def test_timings_past_two_years(monkeypatch):
    monkeypatch.setattr(B6, "late_rates", lambda: {("bofn3", "vertical"): (100.0, 150.0)})
    tm = B6.timings(groups={"r6_vertical_parallel_bofn3_reorder": dict(full=dict(seconds=1000.0, scale=64)),
                            "r6_vertical_parallel_fast_reorder": dict(full=dict(seconds=100.0, scale=64))},
                    k={"fast": {"vertical": 0.0}, "gp": {"vertical": 0.0}}, dec4f={})
    e = tm["r6c_vertical_parallel_bofn3_generous"]
    assert e["seconds_2y"] == 1000.0 and e["seconds"] == 1000.0 + 100.0 * (1826 - 730)
    assert e["seconds_high"] == 1000.0 + 150.0 * (1826 - 730)
    assert tm["r6c_vertical_parallel_fast_generous"]["seconds"] == pytest.approx(100.0 * 1826 / 730, abs=0.1)
    assert tm["r6c_vertical_parallel_bofn3_generous_d3652"]["seconds"] == 1000.0 + 100.0 * (3652 - 730)
    assert "seconds" not in tm["r6c_vertical_parallel_fast_reorder_no6c-stock_d730"]


# ------------------------------------------------------------------------------------------------- the pieces
def test_trade_off_examples():
    """Sterling's three examples are on the line; just short of them is not."""
    assert R6C.trade_ok(0.20, 15.0) and R6C.trade_ok(0.0, 30.0) and R6C.trade_ok(0.40, 0.0)
    assert not R6C.trade_ok(0.19, 14.0) and not R6C.trade_ok(0.0, 29.0) and not R6C.trade_ok(0.39, 0.0)
    assert not R6C.trade_ok(0.90, -31.0)                 # never a month late, however cheap
    # an idle station's days count a tenth: the saving has to carry it
    assert not R6C.trade_ok(0.20, 15.0, w=0.1) and R6C.trade_ok(0.38, 15.0, w=0.1)


def test_binding_weights():
    assert R6C.bind_w(sorted(R4.CELL)[0]) == 1.0
    ws = {k: R6C.bind_w(k) for k in R4.BUILD}
    assert all(0.1 - 1e-12 <= w <= 1.0 for w in ws.values())
    assert any(w == pytest.approx(0.1) for w in ws.values())


def test_used_rule_on_the_market():
    m = R6C.load_market6c()
    from twin import econ as E
    items = {it.key: it for it in E.items("vertical_lab")}
    n_ok = 0
    for k in sorted(R4.BUILD):
        if k not in items or items[k].kind == "owned" or k in ("cubxl", "services"):
            continue
        p = R6.used_params(k, m)
        r = R6C.used_rule6c(k, p, items[k].capex)
        assert r["ok"] == (bool(p["ok"]) and R6C.trade_ok(r["saving"], r["days_sooner"], r["w"]))
        assert 0.0 <= r["p_dud"] <= 0.4 and 0.0 <= r["recovery"] <= 1.0
        if r["how"] == "pickup":
            assert r["pickup"]["usd"] > 0 and r["pickup"]["days"] >= 3
        n_ok += r["ok"]
    assert n_ok >= 1


def test_partly_used_waits_once():
    """A station bought partly used waits for its new parts while its used ones are repaired, not after."""
    k = next(k for k in sorted(R4.BUILD) if R4.BUILD[k][0] > 0)
    p = dict(p_fault=0.0, lead_w=4.0, lead_w_used_parts=4.0, refurb_w=0.0, refurb_frac=0.0, price_frac=0.5,
             extra_com_w=0.0, new_parts_lead_w=None)
    a = R6C._option(k, p, 1e5, 1e9, "bench")
    b = R6C._option(k, dict(p, new_parts_lead_w=3.0), 1e5, 1e9, "bench")
    c = R6C._option(k, dict(p, new_parts_lead_w=10.0), 1e5, 1e9, "bench")
    assert b["on_used_h"] == pytest.approx(a["on_used_h"])            # the new parts came first: no wait
    assert c["on_used_h"] - a["on_used_h"] == pytest.approx((1 - a["p_dud"]) * 6.0 * 168.0, rel=1e-9) or \
        c["on_used_h"] > a["on_used_h"]


def test_edge():
    v = spaces.SPACES["flaime_al"].process
    lo = {x.name: x.lo for x in v}
    mid = {x.name: (x.lo * x.hi) ** 0.5 if getattr(x, "log", False) and x.lo > 0 else (x.lo + x.hi) / 2 for x in v}
    assert R6C._edge(mid, v) == pytest.approx(0.0, abs=1e-9)
    assert R6C._edge(lo, v) == pytest.approx(1.0)
    assert R6C._edge({}, v) == 0.0


def test_lead99_draws_nothing():
    from twin import supply
    mk = supply.Market("historical", 3, 800)
    st = json.dumps(mk.rng.bit_generator.state, default=str)
    a = R6C.lead99_d("cu_shot", mk, 10.0)
    assert json.dumps(mk.rng.bit_generator.state, default=str) == st
    assert a == R6C.lead99_d("cu_shot", mk, 10.0) and a > supply.ITEMS["cu_shot"].lead_days


# ------------------------------------------------------------------------------------------------- runs
def test_switches_off_is_round6b(monkeypatch):
    """Twin6c with every round 6c switch off, drawn over the run's own days, runs as round 6b does."""
    days = 30
    monkeypatch.setattr(R6C, "DRAW_DAYS", days)
    a = B6._cfg("conventional", "external", "fast", "reorder", 2, days=days, hpc=dict(scale=1))
    b = json.loads(json.dumps(a))
    b["opts"]["r6c"] = {k: False for k in R6C.R6C}
    oa, ta = _short(a, days)
    ob, tb = _short(b, days)
    assert type(ta) is R6B.Twin6b and type(tb) is R6C.Twin6c
    assert oa["campaigns"] == ob["campaigns"]
    la, lb = ta.event_log(), tb.event_log()
    assert la["events"] == lb["events"] and la["results"] == lb["results"]


def test_generous_needs_its_switch():
    c = B6._cfg("conventional", "external", "fast", "generous", 0, days=5, hpc=dict(scale=1), r6c="no-stock")
    with pytest.raises(ValueError):
        _short(c, 5)


@pytest.fixture(scope="module")
def prefix_runs():
    cfg = B6._cfg("conventional", "external", "fast", "generous", 1, hpc=dict(scale=1), r6c=True)
    return _short(cfg, 40), _short(cfg, 70)


def test_prefix_identity(prefix_runs):
    """A seed's shorter run is its longer run stopped earlier: the same events, results and money up to its end."""
    (o1, t1), (o2, t2) = prefix_runs
    D = 40.0
    l1, l2 = t1.event_log(), t2.event_log()
    ev1 = [e for e in l1["events"] if e["t0_h"] < D * H]
    ev2 = [e for e in l2["events"] if e["t0_h"] < D * H]
    assert ev1 and ev1 == ev2
    r1 = [r for r in l1["results"] if r["t_h"] <= D * H]
    r2 = [r for r in l2["results"] if r["t_h"] <= D * H]
    assert r1 == r2
    for k in o1["campaigns"]:                           # what a run that ended on day D knew
        assert R6C.at_day(o2, D)[k] == dict(best_new=round(o1["campaigns"][k]["best_new"], 4),
                                            n_new_alloys=o1["campaigns"][k]["n_new_alloys"])
        assert R6C.at_day(o1, D)[k]["n_new_alloys"] == o1["campaigns"][k]["n_new_alloys"]
    assert t1.spend_at(D * H) == R6C.spend_as_of(t2, D)       # the longer run's money as of the shorter's end
    assert R6C.spend_as_of(t1, D) == t1.spend_at(D * H)
    s1, s2 = t1.fac4.sched, t2.fac4.sched
    assert s1["payments"] == s2["payments"] and s1["used_rule"] == s2["used_rule"]


def test_r6c_run_reports(prefix_runs):
    (o1, t1), _ = prefix_runs
    r = o1["r6"]["r6c"]
    assert r["switches"] == {k: True for k in R6C.R6C} and r["draw_days"] == R6C.DRAW_DAYS
    for k, st in r["stock"].items():
        assert st["rule"] == "generous" and st["metal_wait_days"] == 0.0
    assert "readouts" in o1 and o1["readouts"]["days"] == []
    assert t1.h == 40 * H and all(c.horizon_h == R6C.DRAW_DAYS * H for c in t1.campaigns.values())


def _t0_orders(r6c, pre=None, late=None, cons_rule=None):
    """Each campaign's orders placed at t = 0 of a two-day run (item, why) -> arrival day, and its crucible pools."""
    from twin import bench2 as B2
    from twin import campaign as C
    kw = dict(hpc=dict(scale=1), r6c=r6c, pre0=pre)
    if late:
        kw["late"] = late
    if cons_rule:
        kw["cons_rule"] = cons_rule
    stock = "reorder" if (isinstance(r6c, str) and "no-stock" in r6c) else "generous"
    cfg = B6._cfg("conventional", "external", "fast", stock, 0, **kw)
    specs = {k: C.Spec(k, R6.REFERENCE_USD[k], B2.WIP[k], 0, 1.0, stock=stock) for k in ("flaime_al", "onr_cu")}
    tw = R6C.Twin6c(specs, B6.make_policies("fast", 0), plan="external", seed=0, horizon_days=2,
                    opts=cfg["opts"], pol_names=B6.pol_names("fast"))
    return {k: {(key, w): a for d, key, q, u, w, a in c.stock_orders if d == 0.0}
            for k, c in tw.campaigns.items()}, tw


def test_pre0_moves_the_plates_and_nozzles():
    """With the consumables on round 5's reorder rule (``no-consum``), pre0 brings the plates' and nozzles' opening
    orders 60 days sooner; with ``consum`` on they are on the shelf at t = 0 with or without it (pre60 is moot)."""
    for r6c, moot in (("no-consum", False), (True, True)):
        a0, _ = _t0_orders(r6c)
        a60, _ = _t0_orders(r6c, pre=60)
        n = 0
        for k in a0:
            for (key, w), a in a0[k].items():
                b = a60[k][(key, w)]
                if key in R6C.PRE0["items"] and w == "initial":
                    if moot:
                        assert a == b == 0.0
                    else:
                        assert a > 0.0 and b == pytest.approx(max(a - 60.0, 0.0), abs=0.011)
                    n += 1
                else:
                    assert b == a
        assert n >= 1 and np.isfinite(n)


# ------------------------------------------------------------------------------------------------- round 6d: consum
def test_consum_rates():
    """Round 6e (the grid's rule, ``use``): each consumable's planning rate is the lab's own use with the campaign's
    policy, in its busiest year, never above the full rate (``CONS_USE``); a policy nothing measured takes the most of
    those measured; a tenth of the full rate for one it could use but didn't. Round 6d's (``cap``): 1.5 times tier 1's
    busiest month, capped at the full rate. Aluminum never takes BN spray or nozzles, so it has no rule for them."""
    fast = {"flaime_al": "heuristic", "onr_cu": "tiered"}
    for lab in ("vertical", "conventional"):
        for key in ("flaime_al", "onr_cu"):
            cap = R6C.full_rate_cons(lab, key)
            assert set(cap) <= set(R6C.CONSUM) and all(v > 0 for v in cap.values())
            assert "bn_spray" not in cap if key == "flaime_al" else {"bn_nozzle", "bn_spray"} <= set(cap)
            by = R6C.CONS_USE[lab][key]
            assert set(by) == {fast[key], "bofn3", "pkgfn3", "*"}
            for it in by["*"]:                                      # '*' is the most of the three measured
                assert by["*"][it] == max(by[p][it] for p in by if p != "*")
            camp = R6C.Campaign6c.__new__(R6C.Campaign6c)
            for pol in (fast[key], "bofn3", "pkgfn3", "saasbo", None):
                camp._pol_name = pol
                rates = camp._cons_rates(lab, key)                  # no rule given: round 6e's
                use = by.get(pol) or by["*"]
                assert set(rates) == set(cap) and set(use) <= set(rates)
                for it, r in rates.items():
                    assert r == pytest.approx(min(use.get(it, cap[it] * R6C.GEN["floor_frac"]), cap[it]))
                    assert r <= cap[it]                             # never above the atomizer's full rate
            camp._cons_rule = "cap"
            rates6d = camp._cons_rates(lab, key)
            assert set(rates6d) == set(cap)
            for it, r in rates6d.items():
                peak = R6C.STOCK_PEAK_CONS[lab][key].get(it, cap[it] * 30.0 * R6C.GEN["floor_frac"]) / 30.0
                assert r == pytest.approx(R6C.GEN["mult"] * min(peak, cap[it]))
    # the automated lab's copper plates: tier 1's inflated month (19 a day) was capped at the atomizer's cycle; the
    # funnel's own busiest year is under half of round 6d's planning rate, BOFN's and pKGFN's reach the full rate
    cu = R6C.full_rate_cons("vertical", "onr_cu")
    assert cu["cc_plate"] == pytest.approx(24.0 / R6C.R5.ATOM_RUN_H["onr_cu"], rel=1e-9)    # a plate a run
    by = R6C.CONS_USE["vertical"]["onr_cu"]
    assert by["tiered"]["cc_plate"] < 0.5 * R6C.GEN["mult"] * cu["cc_plate"]
    assert by["bofn3"]["cc_plate"] == by["pkgfn3"]["cc_plate"] == pytest.approx(cu["cc_plate"], abs=1e-4)
    assert R6C.full_rate_cons("vertical", "flaime_al")["argon"] > R6C.GEN["builds_per_d"]   # the builds' argon


def test_consum_sizing_levels():
    """The opening order of each consumable brings it to the order-up-to level of its rule at t = 0 (the planning
    rate, or 1.5 times round 5's estimate if higher, times the lead's 99th percentile plus 30 days); round 6d's rule
    orders at least as much of every one and more of the plates and nozzles; an unknown rule is refused."""
    on, tw = _t0_orders(True)
    cap, tw6d = _t0_orders(True, cons_rule="cap")
    for k, c in tw.campaigns.items():
        c6 = tw6d.campaigns[k]
        assert c._cons_rule == "use" and c6._cons_rule == "cap"
        for it, (d, s, S) in c._lev0.items():
            assert s == pytest.approx(d * R6C.lead99_d(it, c.market, 0.0)) and S == pytest.approx(s + 30.0 * d)
            assert d == pytest.approx(max(c._genc[it], R6C.GEN["mult"] * c._rate(it, 0.0)))
            assert c6._lev0[it][0] == pytest.approx(max(c6._genc[it], R6C.GEN["mult"] * c6._rate(it, 0.0)))
            q = sum(o.qty for o in c.stores.orders if o.item == it and o.placed_day == 0.0)
            q6 = sum(o.qty for o in c6.stores.orders if o.item == it and o.placed_day == 0.0)
            assert q == pytest.approx(max(S, 0.0), rel=1e-6) or q >= supply_moq(it)
            assert q6 >= q - 1e-9 and (q6 > q or it not in ("cc_plate", "bn_nozzle"))
    with pytest.raises(ValueError):
        _t0_orders(True, cons_rule="plenty")


def supply_moq(it):
    from twin import supply
    return supply.ITEMS[it].moq


def test_consum_opening_stock_and_pools():
    """``consum``: every consumable's opening order is on the shelf at t = 0, and so are the crucibles in rotation
    (``late_d`` after it in the late-crucible sensitivity); off, the pools arrive after their order's lead."""
    on, tw = _t0_orders(True)
    for k, d in on.items():
        assert any(key in R6C.CONSUM for key, w in d)
        for (key, w), a in d.items():
            if w in ("initial", "crucible pool") and key in R6C.CONSUM:
                assert a == 0.0, (k, key, w)
    for fam, rec in tw.fac4.crucibles.items():
        assert rec["arrive_h"] == 0.0 and rec["on_shelf_t0"] and rec["lead_h"] > 0.0
        assert tw.fac4.pools[fam].arrive_h == 0.0 and tw.fac4.res["atomizer"].pools[fam] is tw.fac4.pools[fam]
    off, tw0 = _t0_orders("no-consum")
    for fam, rec in tw0.fac4.crucibles.items():
        assert rec["arrive_h"] == pytest.approx(tw.fac4.crucibles[fam]["lead_h"]) and "on_shelf_t0" not in rec
    assert any(a > 0.0 for d in off.values() for (key, w), a in d.items() if key in R6C.CONSUM and w == "initial")
    _, twl = _t0_orders(True, late=240)
    assert all(r["arrive_h"] == 240.0 * H for r in twl.fac4.crucibles.values())
    with pytest.raises(ValueError):                 # the consumables' rule needs a reorder rule, not lean
        _short(B6._cfg("conventional", "external", "fast", "lean", 0, days=3, hpc=dict(scale=1), r6c="no-stock"), 3)


def test_consum_tracked_and_never_waited(prefix_runs):
    """A run's rows record each consumable (use, stock at every week's end, orders, money, waits) beside metal's money;
    with ``consum`` on nothing waits for one; and a readout of a longer run is the shorter run's report."""
    (o1, t1), (o2, t2) = prefix_runs
    r = o1["r6"]["r6c"]
    cons = r["consumables"]["campaigns"]
    assert set(cons) == {"flaime_al", "onr_cu"} and r["consumables"]["items"] == list(R6C.CONSUM)
    for k, cr in cons.items():
        st = r["stock"][k]
        assert st["cons_rule"] == "generous" and st["cons_wait_days"] == 0.0 and st["n_cons_waits"] == 0
        assert st["cons_sizing"] == "use"
        assert {"argon", "cc_plate", "crucible_coated"} <= set(cr["items"])
        for it, x in cr["items"].items():
            assert len(x["on_hand_weekly"]) == cr["weeks"] == 6 and x["wait_days"] == 0.0
            if x["rule"] == "generous":
                assert min(x["on_hand_weekly"]) > 0.0 and x["orders"] and x["orders"][0][3] == 0.0
                assert x["reorder_point"] == pytest.approx(x["rate_d"] * x["lead99_d"], rel=1e-3)
        assert cr["cons"]["bought_usd"] > 0.0 and cr["metal"]["bought_usd"] > 0.0
        assert o1["r6"]["stock"][k]["cons_wait_days"] == 0.0
    D = 40.0
    for k in t1.campaigns:
        a = t1.campaigns[k].cons_report(D)
        b = t2.campaigns[k].cons_report(D)
        assert a == b
        assert t2.campaigns[k].cons_waits(D * H) == t1.campaigns[k].cons_waits(D * H)


# ------------------------------------------------------------------------------------------------- round 6e: cold
def test_cold_like_and_floor():
    """Alloys like one that froze carry at least as much of every liquidus raiser, less 20 % of its range; the lab
    then melts them a step above the melt that froze, raising it again at each freeze, never above the induction
    module's limit; with ``cold`` off the liquidus is round 6d's."""
    assert R6C.COLD["raisers"]["flaime_al"] == tuple(sorted(R6C.thermo.AL_PRIMARY))
    for key, rs in R6C.COLD["raisers"].items():
        assert set(rs) <= set(spaces.SPACES[key].bounds)
    al = spaces.SPACES["flaime_al"]
    ux = R6C.raisers_u("flaime_al", {"Zr": 0.8, "Sc": 0.12, "Mg": 4.0})
    assert len(ux) == len(R6C.COLD["raisers"]["flaime_al"])
    assert R6C.like(R6C.raisers_u("flaime_al", {"Zr": 0.9, "Sc": 0.2}), ux)              # more of each
    assert R6C.like(R6C.raisers_u("flaime_al", {"Zr": 0.61, "Sc": 0.0}), ux)             # within 20 % of the range
    assert not R6C.like(R6C.raisers_u("flaime_al", {"Zr": 0.55, "Sc": 0.12}), ux)        # Zr: 0.25 of its range less
    assert R6C.like(R6C.raisers_u("flaime_al", {"Zr": 0.8, "Sc": 0.12, "Mg": 0.0}), ux)   # Mg lowers the liquidus
    assert al.bounds["Zr"] == (0, 1.0)
    assert R6C.p_cold(-50.0) == pytest.approx(0.55, abs=1e-3) and R6C.p_cold(70.0) == pytest.approx(0.275)

    class _C(R6C.Campaign6c):
        def __init__(self, on):
            self.key, self._cold_on, self._cold = "flaime_al", on, []
            self._cold_n = dict(reads=0, melts_raised=0, capped=0)
            self.designs = {1: dict(composition={"Zr": 0.8, "Al": 99.2}, design={"superheat_K": 150.0}),
                            2: dict(composition={"Zr": 0.7, "Al": 99.3}, design={"superheat_K": 150.0}),
                            3: dict(composition={"Mg": 4.0, "Al": 96.0}, design={"superheat_K": 150.0})}

    u = lambda c, d: R6C.raisers_u("flaime_al", c.designs[d]["composition"])
    c = _C(True)
    TL = 659.0                                                  # the open database's liquidus for Al-0.8Zr
    assert c._melt_tl(1, TL, 100.0 * H) == TL                   # nothing learned yet
    c._cold.append((10.0 * H, 1, 809.0, u(c, 1)))
    step = R6C.COLD["step_K"]
    assert c._melt_tl(1, TL, 9.0 * H) == TL                     # a pour before the freeze knows nothing of it
    assert c._melt_tl(1, TL, 11.0 * H) == pytest.approx(809.0 + step - 150.0)      # the melt: 809 + step
    assert c._melt_tl(2, TL, 11.0 * H) == pytest.approx(809.0 + step - 150.0)      # an alloy like it
    assert c._melt_tl(3, TL, 11.0 * H) == TL                                       # not like it: no zirconium
    assert c._melt_tl(1, 900.0, 11.0 * H) == 900.0               # already hotter than the floor: unchanged
    c._cold.append((12.0 * H, 2, 809.0 + step, u(c, 2)))
    assert c._melt_tl(1, TL, 13.0 * H) == pytest.approx(809.0 + 2 * step - 150.0)  # a second freeze, a second step
    c._cold.append((13.0 * H, 1, 1290.0, u(c, 1)))
    assert c._melt_tl(1, TL, 14.0 * H) == pytest.approx(R6C.COLD["t_max_C"] - 150.0)   # never above the limit
    assert c._cold_n["capped"] >= 1 and c._cold_n["melts_raised"] >= 4
    off = _C(False)
    off._cold = list(c._cold)
    assert off._melt_tl(1, TL, 14.0 * H) == TL


@pytest.fixture(scope="module")
def cold_runs():
    """Seed 1's automated lab, 45 days at HPC scale 1, ``cold`` on and off: its aluminum's first freeze is on day 37."""
    out = {}
    for r6c in (True, "no-cold"):
        cfg = B6._cfg("vertical", "parallel", "fast", "generous", 1, hpc=dict(scale=1), r6c=r6c)
        out[r6c] = _short(cfg, 45)
    return out


def test_cold_learns_and_pours_hotter(cold_runs):
    """With ``cold`` on, the lab reads a freeze and pours the lot's next cup at least a step hotter (a redo, where
    round 6d stopped the lot); with it off nothing is read as a cold melt and the cold stream is never drawn."""
    (o1, t1), (o0, t0) = cold_runs[True], cold_runs["no-cold"]
    c1, c0 = t1.campaigns["flaime_al"], t0.campaigns["flaime_al"]
    rep = o1["r6"]["r6c"]["cold"]["flaime_al"]
    assert rep["on"] and rep["reads"] >= 1 and rep["redos"] >= 1 and rep["melts_raised"] >= 1
    assert o1["r6"]["r6c"]["switches"]["cold"] and not o0["r6"]["r6c"]["switches"]["cold"]
    assert "cold" not in o0["r6"]["r6c"] and not any(x.get("diag") == "cold" for x in c0.atom_ledger)
    st0 = np.random.default_rng([1, 280, 6, 1]).bit_generator.state
    assert c0._crng.bit_generator.state == st0 and c0._cold == []
    red = [x for x in c1.atom_ledger if x.get("diag") == "cold" and x.get("then") == "redo"]
    x = red[0]
    runs = c1._lot_truth[x["lot"]]["runs"]
    i = next(j for j, r in enumerate(runs) if r["failed"] and abs(r["T_melt_C"] - x["T_melt_C"]) < 0.06)
    assert runs[i]["true_superheat_K"] < 70.0
    assert runs[i + 1]["T_melt_C"] >= x["T_melt_C"] + R6C.COLD["step_K"] - 0.06
