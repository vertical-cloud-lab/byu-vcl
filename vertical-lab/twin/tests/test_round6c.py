"""Round 6c (twin/round6c.py): Sterling's answers to round 6's six decisions behind ``opts['r6c']``, and round 6d's
fourth switch (``consum``: the consumables never run out, and are tracked). Short runs only."""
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
    assert R6C.r6c_of({"r6c": {"used": False}}) == dict(used=False, hetero=True, stock=True, consum=True)
    assert R6C.r6c_of({"r6c": {"consum": False}}) == dict(used=True, hetero=True, stock=True, consum=False)
    assert B6._r6c("no-consum") == {"consum": False}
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
    # every sensitivity runs two years, against the grid's two-year readout of the same seeds
    for n, cs in E.items():
        if n not in ("arms_pre", "arms") and not n.startswith("decade"):
            assert all(c["days"] == B6.SENS_DAYS and c["opts"].get("r6c") for c in cs), n
    # round 6d: with the consumables' opening stock on the shelf at t = 0, pre60 is moot and leaves the grid
    assert "pre60" not in E and "pre60" not in B6.TIERS and set(B6.TIERS) == set(E)
    # decision 3's cost: the grid's arms with the reorder rule for metal, paired by seed with its two-year readout
    ns = E["nostock"]
    assert len(ns) == 2 * 3 * B6.N_SEEDS and all(c["stock"] == "reorder" and c["opts"]["r6c"] == dict(stock=False)
                                                  for c in ns)
    want = {(c["lab"], c["policy"], c["seed"]) for c in arms}
    assert {(c["lab"], c["policy"], c["seed"]) for c in ns} == want
    assert all(B6.run_id(c).endswith("_no6c-stock_d730") for c in ns)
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


def _t0_orders(r6c, pre=None, late=None):
    """Each campaign's orders placed at t = 0 of a two-day run (item, why) -> arrival day, and its crucible pools."""
    from twin import bench2 as B2
    from twin import campaign as C
    kw = dict(hpc=dict(scale=1), r6c=r6c, pre0=pre)
    if late:
        kw["late"] = late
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
    """Each consumable's planning rate is 1.5 times tier 1's busiest month, capped at the full rate; aluminium never
    takes BN spray or nozzles, so it has no rule for them."""
    for lab in ("vertical", "conventional"):
        for key in ("flaime_al", "onr_cu"):
            cap = R6C.full_rate_cons(lab, key)
            assert set(cap) <= set(R6C.CONSUM) and all(v > 0 for v in cap.values())
            assert "bn_spray" not in cap if key == "flaime_al" else {"bn_nozzle", "bn_spray"} <= set(cap)
            camp = R6C.Campaign6c.__new__(R6C.Campaign6c)
            rates = camp._cons_rates(lab, key)
            assert set(rates) == set(cap)
            for it, r in rates.items():
                peak = R6C.STOCK_PEAK_CONS[lab][key].get(it, cap[it] * 30.0 * R6C.GEN["floor_frac"]) / 30.0
                assert r == pytest.approx(R6C.GEN["mult"] * min(peak, cap[it]))
    # the automated lab's copper plates: tier 1's inflated month (19 a day) is capped at the atomizer's cycle
    cu = R6C.full_rate_cons("vertical", "onr_cu")
    assert cu["cc_plate"] == pytest.approx(24.0 / R6C.R5.ATOM_RUN_H["onr_cu"], rel=1e-9)    # a plate a run
    assert R6C.full_rate_cons("vertical", "flaime_al")["argon"] > R6C.GEN["builds_per_d"]   # the builds' argon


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
