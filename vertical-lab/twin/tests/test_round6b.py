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
    assert R6B.d4_of({"dec4": {"ebsd": False}}) == dict(failures=True, seeding=True, ebsd=False, noise=True)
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
    """Tier 1's rows (made before the notes) are ``arms_pre``: the same ids and the same configs, switches off."""
    pre, arms = B6.EXPERIMENTS["arms_pre"], B6.EXPERIMENTS["arms"]
    assert len(pre) == len(arms) == 4 * 3 * B6.N_SEEDS
    assert all("dec4" not in c["opts"] and B6.run_id(c).startswith("r6_") for c in pre)
    assert all(c["opts"]["dec4"] is True and B6.run_id(c).startswith("r6b_") for c in arms)
    assert {B6.run_id(c).split("_", 1)[1] for c in pre} == {B6.run_id(c).split("_", 1)[1] for c in arms}
    assert all(c["opts"].get("dec4") is True for n, cs in B6.EXPERIMENTS.items() if n != "arms_pre" for c in cs)
    rows = B6.load("arms_pre")
    if rows:                                             # the committed rows: every config is arms_pre's own
        want = {B6.run_id(c): json.dumps(c, sort_keys=True) for c in pre}
        assert all(json.dumps(r["cfg"], sort_keys=True) == want[B6.run_id(r["cfg"])] for r in rows)
    assert B6.events_kept("arms_pre", pre[-1]) and B6.events_kept("arms", arms[-1])


def test_timings_cover_dec4_groups():
    tm = B6.timings(groups={"r6_vertical_parallel_fast_reorder": dict(full=dict(seconds=100.0, scale=64))},
                    k={"fast": {"vertical": 0.0}}, dec4f={"fast": {"vertical": 1.5}})
    assert tm["r6_vertical_parallel_fast_reorder"]["seconds_2y"] == 100.0
    assert tm["r6b_vertical_parallel_fast_reorder"]["seconds_2y"] == 150.0
    tm = B6.timings(groups={"r6_vertical_parallel_fast_reorder": dict(full=dict(seconds=100.0, scale=64))},
                    k={"fast": {"vertical": 0.0}}, dec4f={})
    assert tm["r6b_vertical_parallel_fast_reorder"]["seconds_2y"] == 100.0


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
