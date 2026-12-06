"""Round 6b (twin/round6b.py): Sterling's Dec 4 notes behind ``opts['dec4']``. Short runs only."""
from __future__ import annotations

import json
import os
import pickle

import pytest

os.environ.setdefault("TWIN6_OUT", "/tmp/twin6_test")

from twin import bench6 as B6  # noqa: E402
from twin import round6 as R6  # noqa: E402
from twin import round6b as R6B  # noqa: E402

H = 24.0
NOT_COMPARED = ("seconds", "timing", "env", "code", "cfg")


def _short(cfg, days):
    os.environ["TWIN6_DAYS"] = str(days)
    try:
        out, tw = B6.simulate(cfg)
    finally:
        os.environ.pop("TWIN6_DAYS", None)
    return out, tw


# ------------------------------------------------------------------------------------------------- the switches
def test_switches_and_ids():
    assert B6.D4 == R6B.D4
    assert R6B.d4_of(None) == {} and R6B.d4_of({"dec4": False}) == {}
    assert R6B.d4_of({"dec4": True}) == {k: True for k in R6B.D4}
    assert R6B.d4_of({"dec4": {"ebsd": False}}) == dict(failures=True, seeding=True, ebsd=False, noise=True,
                                                        queue=True)
    assert B6._dec4("no-ebsd,no-noise") == {"ebsd": False, "noise": False}
    assert B6._dec4(dict(ebsd=True)) is True and B6._dec4({k: False for k in B6.D4}) is None
    assert B6._dec4("off") is None and B6._dec4("1") is True
    with pytest.raises(ValueError):
        B6._dec4("no-coffee")
    on = B6._cfg("vertical", "parallel", "fast", "reorder", 0)
    off = B6._cfg("vertical", "parallel", "fast", "reorder", 0, dec4=False)
    assert on["opts"]["dec4"] is True and "dec4" not in off["opts"]
    assert B6.run_id(on) == "r6b_vertical_parallel_fast_reorder_s0"
    assert B6.run_id(off) == "r6_vertical_parallel_fast_reorder_s0"
    assert B6.run_id(B6._cfg("vertical", "parallel", "fast", "reorder", 0, dec4="no-seeding,no-ebsd")) \
        == "r6b_vertical_parallel_fast_reorder_s0_no-seeding-ebsd"


def test_arms_pre_is_tier1():
    """Tier 1's rows (made before the notes) are ``arms_pre``: the same ids and the same configs, switches off. Since
    round 6c (2026-12-05) ``arms`` is its five-year grid (twin/tests/test_round6c.py), with the notes on."""
    pre, arms = B6.EXPERIMENTS["arms_pre"], B6.EXPERIMENTS["arms"]
    assert len(pre) == 4 * 3 * B6.N_SEEDS
    assert all("dec4" not in c["opts"] and "r6c" not in c["opts"] and B6.run_id(c).startswith("r6_") for c in pre)
    assert all(c["opts"]["dec4"] is True and B6.run_id(c).startswith("r6c_") for c in arms)
    assert all(c["opts"].get("dec4") is True for n, cs in B6.EXPERIMENTS.items() if n != "arms_pre" for c in cs)
    rows = B6.load("arms_pre")
    if rows:                                             # the committed rows: every config is arms_pre's own
        want = {B6.run_id(c): json.dumps(c, sort_keys=True) for c in pre}
        assert all(json.dumps(r["cfg"], sort_keys=True) == want[B6.run_id(r["cfg"])] for r in rows)
    assert B6.events_kept("arms_pre", pre[-1]) and B6.events_kept("arms", arms[-1])


def test_timings_cover_dec4_groups():
    """A group with the Dec 4 notes is priced as the same group without them, times the notes' measured factor, on
    the work and not the HPC stream. Since round 6c (2026-12-05) every such group is round 6c's (``r6c_``, generous
    stock), priced from its tier 1 group (``r6_``, reorder)."""
    g, g0 = "r6c_vertical_parallel_fast_generous", "r6_vertical_parallel_fast_reorder"
    tm = B6.timings(groups={g0: dict(full=dict(seconds=100.0, scale=64))},
                    k={"fast": {"vertical": 0.0}}, dec4f={"fast": {"vertical": 1.5}})
    assert tm[g0]["seconds_2y"] == 100.0
    assert tm[g]["seconds_2y"] == 150.0
    # the factor applies to the work, not to the HPC stream (here 64 x 730 x 0.001 = 46.72 s of the 100)
    tm = B6.timings(groups={g0: dict(full=dict(seconds=100.0, scale=64))},
                    k={"fast": {"vertical": 0.001}}, dec4f={"fast": {"vertical": 1.5}})
    assert tm[g]["seconds_2y"] == pytest.approx((100.0 - 46.72) * 1.5 + 46.72, abs=0.06)
    tm = B6.timings(groups={g0: dict(full=dict(seconds=100.0, scale=64))},
                    k={"fast": {"vertical": 0.0}}, dec4f={})
    assert tm[g]["seconds_2y"] == 100.0
    assert tm[g]["seconds"] == pytest.approx(100.0 * B6.DAYS6C / B6.DAYS, abs=0.1)     # five years: by days


# ------------------------------------------------------------------------------------------------- the pieces
def test_floor():
    assert R6B.floor_p("atomizer@vcl") == 0.0 and R6B.floor_p("immersion@vcl") == 0.0
    assert R6B.floor_p("utah_midi@utah") == pytest.approx(0.10)
    assert R6B.floor_p("shop@vcl") == pytest.approx(0.10)
    assert R6B.floor_p("psd@vcl") == pytest.approx(0.03)
    assert R6B.floor_p("byu_sem@byu") == pytest.approx(0.03)
    assert R6B.floor_p("shop@vcl", "stage 3") == 0.0


class _Inner:
    x = 5

    def __init__(self):
        self.calls = 0

    def propose(self, v, n_free):
        self.calls += 1
        return ["a"]


class _TW:
    def __init__(self):
        self.days = {}

    def _day(self, k, t):
        return self.days.setdefault((k, int(t // H)), {})


def test_seed_gate():
    tw = _TW()
    g = R6B.SeedGate(_Inner(), 100.0, tw, "flaime_al")
    assert g.propose({"now_h": 50.0}, 3) == [] and g.inner.calls == 0
    assert tw.days[("flaime_al", 2)]["seeding"] == 1
    assert g.propose({"now_h": 100.0}, 3) == ["a"] and g.inner.calls == 1
    assert g.x == 5                                      # everything else is the policy's
    g2 = pickle.loads(pickle.dumps(g))                   # checkpoints pickle the twin, policies and all
    assert g2.until_h == 100.0 and g2.x == 5


# ------------------------------------------------------------------------------------------------- runs
def test_switches_all_off_is_round6():
    """Twin6b with every switch off (a dict of False, which the grid never writes) runs as round 6 does."""
    days = 30
    a = B6._cfg("conventional", "external", "fast", "lean", 2, days=days, hpc=dict(scale=1), dec4=False)
    b = json.loads(json.dumps(a))
    b["opts"]["dec4"] = {k: False for k in R6B.D4}
    oa, ta = _short(a, days)
    ob, tb = _short(b, days)
    assert type(ta) is R6.Twin6 and type(tb) is R6B.Twin6b
    assert oa["campaigns"] == ob["campaigns"]
    la, lb = ta.event_log(), tb.event_log()
    assert la["events"] == lb["events"] and la["results"] == lb["results"]


@pytest.fixture(scope="module")
def run_on():
    days = 330
    cfg = B6._cfg("vertical", "parallel", "fast", "reorder", 0, days=days, hpc=dict(scale=1))
    return _short(cfg, days)


def test_dec4_run_reports(run_on):
    out, tw = run_on
    assert type(tw) is R6B.Twin6b
    d = out["r6"]["dec4"]
    assert d["switches"] == {k: True for k in R6B.D4}
    # seeding: no proposal before the search ends; its cost is labour
    for k, s in d["seeding"].items():
        assert 1.0 < s["weeks"] < 20.0 and s["usd"] > 0
        first = min((e["t0_h"] for e in tw.event_log()["events"]
                     if e.get("campaign") == k and e.get("what") in ("charge", "atomize", "build", "deposit",
                                                                       "print", "test", "section")),
                    default=None)
        assert first is None or first >= s["until_h"] - 1e-6
    assert out["r6"]["spend"]["basis"]["seeding_usd"] == pytest.approx(sum(s["usd"] for s in d["seeding"].values()))
    # failures: every failed atomizer run was redone or stopped its lot; the counts add up
    f = d["failures"]
    for k, c in tw.campaigns.items():
        fl = [x for x in c.atom_ledger if not x["ok"]]
        assert all(x["then"] in ("redo", "stop") for x in fl)
        assert all(x["cause"] in ("transient", "intrinsic") and x["diag"] in ("transient", "intrinsic") for x in fl)
        assert f["atomizer"][k]["failed"] == f["atomizer"][k]["transient"] + f["atomizer"][k]["intrinsic"]
        assert all(x["attempt"] <= R6B.FAIL["redo"] for x in c.atom_ledger)
    # EBSD: in house only once the detector is online
    on = tw.fac4.ebsd_online_h
    for k, c in tw.campaigns.items():
        for t, st in c.ebsd_log:
            if st.endswith("@vcl"):
                assert on is not None and t >= on


def test_atomize_node_skips_transient(run_on):
    """The atomize node's data leaves out the runs the lab read as transient (Ax's FAILED); the rest count."""
    out, tw = run_on
    seen = 0
    for k, c in tw.campaigns.items():
        for lid, L in c.lots.items():
            m = L["measured"]
            if "ledger" not in m or L.get("topped_up"):
                continue
            led = m["ledger"]
            assert m["runs"] == len(led) and m["redos"] == sum(1 for x in led if x["then"] == "redo")
            n_tr = sum(1 for x in led if not x["ok"] and x["diag"] == "transient")
            if m["yield_node"] is None:
                assert n_tr == m["runs"] or (m.get("yield") or {}).get("cut_yield_frac") is None
                continue
            assert m["yield_node"]["runs_counted"] == pytest.approx(m["runs"] - n_tr)
            if n_tr:
                seen += 1
                assert m["yield_node"]["cut_yield_frac"] >= m["yield"]["cut_yield_frac"] - 1e-12
            if m["abandoned"]:
                assert led[-1]["then"] == "stop"
    assert seen > 0                                      # the run had transient failures to leave out


def test_noise_parts_and_drift(run_on):
    """Two parts get their own scatter, drawn once (repeat readings of one part see the same part); an instrument's
    weekly offset is one draw per instrument and week."""
    out, tw = run_on
    c = tw.campaigns["flaime_al"]
    parts = [(bid, pt["parts"][0]) for bid, pt in c._part_truth.items() if pt.get("parts")]
    assert len(parts) >= 2
    (b1, p1), (b2, p2) = parts[:2]
    did = c.builds[b1]["design"]
    s1, s1b = c._psample(p1, did), c._psample(p1, did)
    assert s1["strength"] == s1b["strength"] and "_n6b" in p1
    assert p1["_n6b"] != c._psample(p2, c.builds[b2]["design"]) and p1["_n6b"] != p2["_n6b"]
    assert out["r6"]["dec4"]["noise"]["counts"]["flaime_al"]["parts"] > 0
    assert out["r6"]["dec4"]["noise"]["counts"]["flaime_al"]["runs"] > 0
    keys = list(c._drift)
    assert keys and all(isinstance(v, float) for v in c._drift.values())
    name, wk = keys[0]
    import numpy as np
    names = sorted(set(R6B.NOISE["drift"]["rel"]) | set(R6B.NOISE["drift"]["add"]))
    want = float(np.random.default_rng([int(c.spec.seed), 277, 1, names.index(name), wk]).normal())
    assert c._drift[(name, wk)] == want                  # stateless: the same offset whatever ran before


def test_noise_alone_runs():
    days = 40
    cfg = B6._cfg("conventional", "external", "fast", "reorder", 1, days=days, hpc=dict(scale=1),
                  dec4="no-failures,no-seeding,no-ebsd,no-queue")
    assert B6.run_id(cfg).endswith("_no-failures-seeding-ebsd-queue_hpc1_d40")
    out, tw = _short(cfg, days)
    d = out["r6"]["dec4"]
    assert d["switches"] == dict(failures=False, seeding=False, ebsd=False, noise=True, queue=False)
    assert "failures" not in d and "seeding" not in d and "noise" in d


def test_queue_rule(run_on):
    """The queue rule turns actions away while a role's stations are all booked weeks ahead, so the latest booking
    stays within months of the run's end (a partner's own lead time can still push one out), not decades."""
    out, tw = run_on
    q = out["r6"]["dec4"]["queue"]
    assert q["on"] and q["max_d"] == R6B.QUEUE["max_d"]
    assert sum(sum(v.values()) for v in q["refused"].values()) > 0
    days = tw.h / H
    assert all(v <= days + 200 for v in q["latest_start_d"].values()), q["latest_start_d"]
    c = tw.campaigns["onr_cu"]
    assert all(isinstance(sts, set) and h >= 0 for d in c._kind_st.values() for sts, h in d.values())


def test_queue_probe_fits_a_working_day(run_on):
    """The rule's probe is the first booking ``_route`` would make: on a day-calendar station with no attended limit
    it is at most 8 h, so a long step (a lot's charge cups at the Prototyping Lab, about 40 min a cup) doesn't send
    the search past its 20,000 tries ("could not book shop"); elsewhere it is the step's own hours times the
    station's speed."""
    _, tw = run_on
    F = tw.campaigns["onr_cu"].fac
    day = [k for k, r in F.res.items() if r.st.hours != "24/7" and r.st.attended_h is None]
    full = [k for k, r in F.res.items() if r.st.hours == "24/7"]
    assert day and full
    for k in day:
        assert R6B._probe_h(F.res[k], 40.0) == 8.0
        assert R6B._joint_wait(F, k, tw.h, R6B._probe_h(F.res[k], 40.0), "onr_cu") >= 0
    for k in full:
        assert R6B._probe_h(F.res[k], 40.0) == pytest.approx(40.0 * R6B._speed(F.res[k]))
    assert R6B._probe_h(F.res[day[0]], 0.0) == 0.25


def test_queue_probe_books_and_draws_nothing(run_on):
    """The probe searches the station's and its helpers' calendars (the robot cell's transfer, an operator) as
    ``run_step_joint`` books them, without booking anything or drawing a random number: the rule changes only which
    actions are admitted, never another switch's draws."""
    import copy
    _, tw = run_on
    c = tw.campaigns["onr_cu"]
    F = c.fac
    gens = [g for g in (getattr(F, "rng", None), getattr(c, "rng", None)) if g is not None]
    assert gens
    st0 = [copy.deepcopy(g.bit_generator.state) for g in gens]
    jobs0 = {k: len(r.jobs) for k, r in F.res.items()}
    robot = [k for k in F.res if k.endswith("@vcl") and F.helpers(k, 1.0, tw.h)]
    assert robot and all(F.helpers(k, 1.0, tw.h)[0][0] == "robot" for k in robot)
    for k in sorted(F.res):
        assert R6B._joint_wait(F, k, tw.h, 1.0, "onr_cu") >= -1e-9
        assert R6B._joint_start(F, k, tw.h, 1.0, "onr_cu") >= F.res[k].find(tw.h, 1.0, "onr_cu")[0] - 1e-9
    assert [g.bit_generator.state for g in gens] == st0
    assert {k: len(r.jobs) for k, r in F.res.items()} == jobs0


def test_late_runs_are_tier1s():
    """The GP check's two late runs carry on tier 1's day-300 checkpoints, whose run ids (``r6_...``) are the
    experiment ``arms_pre`` since round 6b; looking them up in ``arms`` (now ``r6b_...``) failed the check."""
    from twin import ckpt6
    from twin import gpcheck6 as G
    for _, fname, day in G.LATE:
        st = ckpt6.load(G.LATE_DIR / fname)
        rid = st["run_id"]
        assert fname.startswith(rid) and rid.startswith("r6_")
        cfg = G.late_cfg(B6, rid)
        assert B6.run_id(cfg) == rid and not R6B.d4_of(cfg.get("opts"))
        assert cfg in B6.EXPERIMENTS["arms_pre"]
    with pytest.raises(KeyError):
        G.late_cfg(B6, "r6_no_such_run")


# ------------------------------------------------------------------------------------------------- the supply limit
def test_supply_is_its_own_option():
    """The supply limit is not a Dec 4 switch: off unless given (no ``supply`` key, so every grid id and config is
    as before), never turned on by ``dec4=True``; ``supply=28`` gives ``dict(max_d=28.0)`` and ids ``..._supply28``."""
    assert B6.D4 == R6B.D4 and "supply" not in R6B.D4
    for kw in (dict(), dict(dec4=True), dict(dec4=False), dict(supply=0), dict(supply="off"), dict(supply=None)):
        c = B6._cfg("vertical", "parallel", "fast", "lean", 0, **kw)
        assert "supply" not in c["opts"], kw
    assert all("supply" not in c["opts"] for cs in B6.EXPERIMENTS.values() for c in cs)
    on = B6._cfg("vertical", "parallel", "fast", "lean", 0, supply=28)
    assert on["opts"]["supply"] == {"max_d": 28.0} and on["opts"]["dec4"] is True
    assert B6.run_id(on) == "r6b_vertical_parallel_fast_lean_s0_supply28"
    assert B6.run_id(B6._cfg("vertical", "parallel", "fast", "lean", 0)) == "r6b_vertical_parallel_fast_lean_s0"
    assert B6._cfg("conventional", "external", "fast", "lean", 3, supply="14")["opts"]["supply"] == {"max_d": 14.0}
    assert B6.run_id(B6._cfg("conventional", "external", "fast", "lean", 3, dec4=False, supply=28)) \
        == "r6_conventional_external_fast_lean_s3_supply28"


def test_supply_off_leaves_rows_alone(run_on):
    """Without the limit nothing of it runs or reports: the row's round 6b block has no ``supply`` key (the GP check
    hashes it) and no campaign carries the option."""
    out, tw = run_on
    assert "supply" not in out["r6"]["dec4"]
    assert all(c.supply_opt is None and c.supply_refused == {} for c in tw.campaigns.values())


@pytest.fixture(scope="module")
def run_supply():
    days = 150
    cfg = B6._cfg("conventional", "external", "fast", "lean", 0, days=days, hpc=dict(scale=1), supply=28)
    return _short(cfg, days)


def _powder_action(c):
    """A powder action for a design the campaign already knows (as a policy would propose it)."""
    i = sorted(c.designs)[0]
    return dict(kind="powder", design=dict(c.designs[i]["design"]), runs=2)


def test_supply_run_reports(run_supply):
    out, tw = run_supply
    assert type(tw) is R6B.Twin6b
    s = out["r6"]["dec4"]["supply"]
    assert s["on"] and s["max_d"] == 28.0 and set(s["refused"]) == set(tw.campaigns)
    assert all(c.supply_opt == {"max_d": 28.0} for c in tw.campaigns.values())


def test_supply_probe_books_and_draws_nothing(run_supply):
    """The probe reads the stores only: no order placed, nothing consumed, no design registered (``design_id`` would
    take a new id), no random number drawn."""
    import copy
    _, tw = run_supply
    for k in ("flaime_al", "onr_cu"):
        c = tw.campaigns[k]
        F = c.fac
        gens = [g for g in (getattr(F, "rng", None), getattr(c, "rng", None), getattr(c.market, "rng", None),
                            getattr(c, "_frng", None), getattr(c, "_nrng", None), getattr(F, "frng", None))
                if g is not None]
        st0 = [copy.deepcopy(g.bit_generator.state) for g in gens]
        n_orders, stock0, n_designs = len(c.stores.orders), dict(c.stores.stock), len(c.designs)
        a = _powder_action(c)
        bill = c._supply_bill(a)
        assert bill and all(q > 0 for q in bill.values())
        assert "graphite_crucible" not in bill                       # round 6: the coated crucible
        new = dict(a, design={e: 0.0 for e in c.space.elements})     # a design it has never seen
        c._supply_bill(new)
        c._supply_ok(a, tw.h)
        c._supply_ok(new, tw.h)
        if k == "onr_cu":
            b = c._supply_bill(dict(kind="blend_ded", design=a["design"]))
            assert b["ded_substrate"] == 0.25
        assert [g.bit_generator.state for g in gens] == st0
        assert len(c.stores.orders) == n_orders and dict(c.stores.stock) == stock0 and len(c.designs) == n_designs


def test_supply_limit_refuses_metal_on_a_late_order(run_supply, monkeypatch):
    """Metal short on hand that is to come from an open order more than ``max_d`` days out (or the item's quoted lead,
    if longer) holds the action back, and it is counted; an item that needs a new order is never refused (lean stock
    orders only for a charge, so refusing it would leave it never ordered)."""
    from twin import supply as SU
    _, tw = run_supply
    c = tw.campaigns["flaime_al"]
    S = c.stores
    a = _powder_action(c)
    bill = c._supply_bill(a)
    day = tw.h / H
    short = max(bill, key=lambda k: SU.ITEMS[k].lead_days)               # the longest-quoted item (the plates)
    quick = min(bill, key=lambda k: SU.ITEMS[k].lead_days)
    monkeypatch.setattr(R6B.R6.Campaign6, "gate_ok", lambda self, a, now_h: True, raising=False)
    monkeypatch.setattr(c, "d4", dict(c.d4, queue=False))
    monkeypatch.setattr(S, "orders", [SU.Order(key, q + 10.0, 0.0, day - 1.0, day - 1.0, False, c.key)
                                      for key, q in bill.items()])         # stores of its own: all on hand
    monkeypatch.setattr(S, "stock", {})
    assert c.gate_ok(a, tw.h)
    S.stock[("used", quick)] = bill[quick] + 11.0                          # more used than ordered: short
    late = SU.Order(quick, bill[quick] + 5.0, 0.0, day, day + 100.0, False, c.key)
    S.orders.append(late)
    n0 = c.supply_refused.get("powder", 0)
    assert not c.gate_ok(a, tw.h) and c.supply_refused["powder"] == n0 + 1
    late.arrival_day = day + 20.0                                          # within four weeks: admitted
    assert c.gate_ok(a, tw.h)
    late.arrival_day = day + 100.0
    late.qty = 0.5                                                         # the open order doesn't cover it: a new
    assert c.gate_ok(a, tw.h)                                              # order, at the quoted lead, is never refused
    late.qty = bill[quick] + 5.0
    S.stock.pop(("used", quick))                                           # the quick item back on hand
    lead = SU.ITEMS[short].lead_days
    assert lead > R6B.SUPPLY["max_d"]
    S.stock[("used", short)] = bill[short] + 11.0
    late2 = SU.Order(short, bill[short] + 5.0, 0.0, day, day + lead - 1.0, False, c.key)
    S.orders.append(late2)
    assert c.gate_ok(a, tw.h)                                              # within its quoted lead: admitted
    late2.arrival_day = day + lead + 1.0
    assert not c.gate_ok(a, tw.h) and c.supply_refused["powder"] == n0 + 2
    assert c.gate_ok(dict(kind="print"), tw.h)                             # other kinds: not probed
