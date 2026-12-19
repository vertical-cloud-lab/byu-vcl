"""Round 6g (PR 427, 2026-12-18): the keepsim and atomstd switches and the conventional planner (twin/round6g.py,
opt/net6.py, opt/expert6.py)."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from twin import bench6 as B6  # noqa: E402
from twin import round5 as R5  # noqa: E402
from twin import round6c as R6C  # noqa: E402
from twin import round6g as R6G  # noqa: E402
from twin.opt import expert6 as X  # noqa: E402

H = 24.0


def _short(cfg, days):
    os.environ["TWIN6_DAYS"] = str(days)
    try:
        out, tw = B6.simulate(cfg)
    finally:
        os.environ.pop("TWIN6_DAYS", None)
    return out, tw


def test_switches_and_ids():
    assert B6.R6G_KEYS == R6G.R6G
    assert R6G.r6g_of(None) == {} and R6G.r6g_of({"r6g": True}) == {"keepsim": True, "atomstd": True}
    assert R6G.r6g_of({"r6g": {"keepsim": False}}) == {"keepsim": False, "atomstd": True}
    assert B6._r6g("true") is True and B6._r6g("off") is None and B6._r6g("no-keepsim") == {"keepsim": False}
    assert B6._r6g("no-atomstd") == {"atomstd": False}
    d = B6._cfg("conventional", "external", "pkgfn3", "generous", 3, r6c=True, r6g="no-atomstd")
    assert B6.run_id(d) == "r6g_conventional_external_pkgfn3_generous_s3_no6g-atomstd"
    with pytest.raises(ValueError):
        B6._r6g("no-nothing")
    a = B6._cfg("conventional", "external", "pkgfn3", "generous", 3, r6c=True)
    b = B6._cfg("conventional", "external", "pkgfn3", "generous", 3, r6c=True, r6g=True)
    c = B6._cfg("conventional", "external", "pkgfn3", "generous", 3, r6c=True, r6g="no-keepsim")
    assert B6.run_id(a) == "r6c_conventional_external_pkgfn3_generous_s3"
    assert B6.run_id(b) == "r6g_conventional_external_pkgfn3_generous_s3"
    assert B6.run_id(c) == "r6g_conventional_external_pkgfn3_generous_s3_no6g-keepsim"
    assert "r6g" not in a["opts"] and b["opts"]["r6g"] is True


def test_round6g_experiments():
    """The 2 x 2 has the conventional planner and both networks in both labs; the sensitivities name what they change,
    and the networks' decision-window runs are the conventional lab's only."""
    ids = B6.by_id()                                          # asserts every id is unique
    g = {n: [B6.run_id(c) for c in B6.EXPERIMENTS[n]] for n in ("g_arms", "g_dec_none", "g_dec_slow", "g_decide")}
    assert len(g["g_arms"]) == 6 * B6.N_SEEDS and all(i.startswith("r6g_") for v in g.values() for i in v)
    assert "r6g_conventional_external_bofn3_generous_s15_dec-none_d730" in g["g_dec_none"]
    assert not any(i.startswith("r6g_vertical_parallel_pkgfn3") or i.startswith("r6g_vertical_parallel_bofn3")
                   for n in ("g_dec_none", "g_dec_slow") for i in g[n])
    assert {"r6g_vertical_parallel_expert_generous_s0_xdecide-0_d730",
            "r6g_conventional_external_expert_generous_s15_xdecide-8_d730"} <= set(g["g_decide"])
    assert all(ids[i][0] == n for n, v in g.items() for i in v)
    assert set(B6.G_EXPERIMENTS) == {n for n in B6.EXPERIMENTS if n.startswith("g_")}


def test_working_hours_and_meetings():
    fri = 4 * H                                         # day 0 is a Monday
    assert X.work_after(fri + 13.0, 4.0) == fri + 17.0
    assert X.work_after(fri + 13.0, 8.0) == 7 * H + 13.0        # four hours on Friday, four on Monday
    assert X.work_after(5 * H + 10.0, 1.0) == 7 * H + 10.0       # Saturday: Monday from 9:00
    m = R5.DECISIONS["nominal"]["conventional"]["meeting"]
    assert X.last_meeting(fri + 12.0, m) is None
    assert X.last_meeting(fri + 13.0, m) == fri + 13.0
    assert X.last_meeting(10 * H, m) == fri + 13.0
    slow = R5.DECISIONS["slow"]["conventional"]["meeting"]       # Mondays 9:00, every other week
    assert X.last_meeting(7 * H + 9.0, slow) == 9.0
    assert X.last_meeting(15 * H, slow) == 14 * H + 9.0


def test_expert_needs_round6g():
    p = X.make("expert", "flaime_al", 0)
    with pytest.raises(RuntimeError):
        p.inner.propose(dict(now_h=0.0), 4)


def test_expert_moves_are_one_factor():
    p = X.Expert("flaime_al", 0)
    p.bind(None, None)
    base = p._family_bases()[0]
    p._set_base(base, 0.4)
    u0 = p.space.encode(p.base)
    seen = 0
    for _ in range(6):
        d = p._next()
        assert d is not None
        u = p.space.encode(d)
        ne = len(p.space.elements)
        assert int((abs(u[:ne] - u0[:ne]) > 1e-6).sum()) <= 2       # one factor (the balance's repair may move one more)
        assert all(d[k] == p.base[k] for k in p.proc0)
        seen += 1
    assert seen == 6


@pytest.fixture(scope="module")
def fast_pair():
    days = 90
    a = B6._cfg("conventional", "external", "fast", "generous", 1, hpc=dict(scale=1), r6c=True)
    b = B6._cfg("conventional", "external", "fast", "generous", 1, hpc=dict(scale=1), r6c=True, r6g=True)
    return _short(a, days), _short(b, days)


def test_keepsim_leaves_the_heuristic_alone(fast_pair):
    """The heuristic and the funnel carry no chosen stream id and are not network policies (keepsim), and set the
    atomizer themselves (atomstd): their rows are round 6c's."""
    (oa, ta), (ob, tb) = fast_pair
    assert type(ta) is R6C.Twin6c and type(tb) is R6G.Twin6g
    assert oa["campaigns"] == ob["campaigns"]
    la, lb = ta.event_log(), tb.event_log()
    assert la["events"] == lb["events"] and la["results"] == lb["results"]
    r = ob["r6"]["r6g"]
    assert r["switches"] == {"keepsim": True, "atomstd": True}
    assert all(v == dict(restored=0, restored_admitted=0, opened=0) for v in r["keepsim"].values())


def test_keepsim_restores_a_dropped_candidate():
    """A stream candidate dropped from memory while its powder waited is admitted under the id the policy chose it by,
    with its open-CALPHAD result."""
    cfg = B6._cfg("conventional", "external", "pkgfn3", "generous", 0, hpc=dict(scale=1), r6c=True, r6g=True)
    os.environ["TWIN6_DAYS"] = "3"
    try:
        _, tw = B6.simulate(cfg)
    finally:
        os.environ.pop("TWIN6_DAYS", None)
    k = "flaime_al"
    c = tw.campaigns[k]
    assert getattr(c.policy, "inner", c.policy).atom_std is True             # atomstd is bound to the network too
    S = tw.stream[k]
    did = next(d for d in S["pool"] if d not in c._refs)
    design = dict(c.designs[did]["design"])
    c.sims = [x for x in c.sims if x["design"] != did]   # the stream drops it, as it would after the grace day
    S["live"].pop(did, None)
    c._forget(did)
    assert did not in c.designs
    a = dict(kind="powder", design=design, runs=2, _did=did)
    back = tw._restore_chosen(k, c, a)
    assert back == did and c.design_id(design) == did
    tw._keep_visible(k, c, a, 3 * H)
    assert did in S["live"] and any(s["design"] == did for s in c.sims)


def test_atomstd_keeps_the_standard_settings():
    """atomstd: an aluminum network keeps the atomizer's standard settings unless another trial's pessimistic yield beats
    their expected one, and counts powder as usable at what a print needs (30 g of a two-run lot); copper is unchanged."""
    from twin.opt import net6 as N6
    pick = N6._Six._std_pick
    assert pick([0.10, 0.12, 0.30], [0.01, 0.05, 0.25]) == 0       # 0.30 - 0.25 = 0.05 is below 0.10: keep them
    assert pick([0.10, 0.18, 0.30], [0.01, 0.05, 0.25]) == 1       # 0.18 - 0.05 = 0.13 beats 0.10
    assert pick([0.10, 0.05], [0.0, 0.0]) == 0
    p = N6.make6("pkgfn3", "flaime_al", 0)
    assert p.atom_std is False and p._powder_need({}) == 0.03       # off: round 6c's 3 %
    p.atom_std = True
    assert 0.09 < p._powder_need({"crucible_cm3": 225}) < 0.10      # 30 g of 2 x 158 g
    d = dict(p.space.sample(1, seed=1)[0])
    s = p.atomizer_settings({}, None, d)                              # no atomize data yet: the standard settings
    assert all(s[var.name] == p.proc0[var.name] for var in p.space.process[:3])
    assert all(s[e] == d[e] for e in p.space.elements)
    q = N6.make6("pkgfn3", "onr_cu", 0)
    q.atom_std = True
    assert q._powder_need({}) == 0.03 and q.atomizer_settings({}, None, dict(d)) == d


def test_expert_runs_in_both_labs():
    """The conventional planner in round 6g's twin: a person's choice in either lab, batches chosen at the meetings
    and released after the deciding hours, the CALPHAD screen bound."""
    for lab, plan in (("conventional", "external"), ("vertical", "parallel")):
        cfg = B6._cfg(lab, plan, "expert", "generous", 0, hpc=dict(scale=1), r6c=True, r6g=True)
        out, tw = _short(cfg, 70)
        assert B6.run_id(cfg).startswith(f"r6g_{lab}_{plan}_expert_")
        ex = out["r6"]["r6g"]["expert"]
        for k in ("flaime_al", "onr_cu"):
            assert tw.dec.modes[k] == "human"
            e = ex[k]
            assert e["chosen"] > 0 and e["batches"] > 0 and e["decide_h"] == 4.0 * e["chosen"]
            assert e["mode"] == "human" and e["params"]["batch"] == 4
        inner = tw.campaigns["flaime_al"].policy.inner
        assert inner.calphad is not None and inner.window is not None
        assert len(inner.unstarted) + len(inner.queue) <= inner.E["batch"] + 3   # the first batch: the known systems
