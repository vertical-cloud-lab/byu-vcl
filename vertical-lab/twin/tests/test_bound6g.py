"""Round 6g (Sterling, issue 557, 2026-12-09): a suggestion-time switch for every GP, like SAASBO's (``bound``). Past
a threshold a default GP fits on a fixed number of its rows, chosen afresh at every fit (twin/opt/think6.py
``attach_bound``, twin/opt/gp.py ``subset_rows``)."""
from __future__ import annotations

import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from twin import bench6 as B6  # noqa: E402
from twin import round6c as R6C  # noqa: E402
from twin.opt import think6 as T  # noqa: E402
from twin.opt.gp import Node, subset_rows  # noqa: E402


def _rows(n, d=3, seed=0):
    r = np.random.default_rng(seed)
    X = r.random((n, d))
    return X, np.sin(X.sum(1)) + 0.01 * r.standard_normal(n)


def _bound(h, law="gp", **kw):
    return dict(dict(h=h, law=law, node="utility", tail="top", m=None), **kw)


def test_bound_rows_is_the_most_a_suggestion_affords():
    for b in (_bound(R6C.BOUND_H), _bound(R6C.BOUND_H, "net", fam="bofn3", key="onr_cu", outs=3, tail="both"),
              _bound(R6C.BOUND_H, "net", fam="pkgfn3", key="flaime_al", outs=2, tail="both")):
        m = T.bound_rows(lambda n: T.suggest_s(b, n, 17), b["h"])
        assert T.suggest_s(b, m, 17) <= 3600 * b["h"] < T.suggest_s(b, m + 1, 17)
    # the grid's threshold: GP-BO's GP keeps every row past five years (about 1,950 aluminum results); the automated
    # networks' large nodes (thousands of rows by year five) are bounded at about 1,650-1,900
    assert T.bound_rows(lambda n: T.gp_suggest_s(n, 23), R6C.BOUND_H) > 2000
    for fam in ("bofn3", "pkgfn3"):
        assert 1500 < T.bound_rows(lambda n: T.node_suggest_s(fam, "onr_cu", n, 17, 3), R6C.BOUND_H) < 2000
        assert 1500 < T.bound_rows(lambda n: T.node_suggest_s(fam, "flaime_al", n, 24, 2), R6C.BOUND_H) < 2100
    lo, hi = (T.bound_rows(lambda n: T.gp_suggest_s(n, 23), h) for h in B6.BOUND_SENS)
    assert lo < T.bound_rows(lambda n: T.gp_suggest_s(n, 23), R6C.BOUND_H) < hi


def test_subset_rows_keeps_the_newest_the_best_and_a_spread():
    X, y = _rows(400, d=4)
    m = 100
    idx = subset_rows(X, y, m)
    assert len(idx) == m and len(set(idx.tolist())) == m and np.all(np.diff(idx) > 0)
    assert set(range(400 - 25, 400)) <= set(idx.tolist())                   # the newest quarter
    rest = np.arange(375)
    best = rest[np.argsort(-y[rest], kind="stable")][:25]
    assert set(best.tolist()) <= set(idx.tolist())                          # the best quarter of the rest
    both = subset_rows(X, y, m, tail="both")
    assert int(np.argmin(y[:375])) in both and int(np.argmax(y[:375])) in both
    assert np.array_equal(idx, subset_rows(X, y, m))                         # deterministic
    assert np.array_equal(subset_rows(X[:80], y[:80], m), np.arange(80))     # at most m rows: all of them
    # the spread is farthest-point: on a line with the newest and best at one end, it reaches the far end first
    x = np.linspace(0, 1, 101).reshape(-1, 1)
    yy = -x[:, 0]                                                            # the best rows are at x = 0
    keep = subset_rows(x[::-1].copy(), yy[::-1].copy(), 8)                   # the newest rows are at x = 0 too
    assert 0 in keep                                                         # x = 1, the farthest from the rest


def test_node_switches_once_then_fits_a_refreshed_subset():
    X, y = _rows(60)
    nd = Node("gp", refit_every=4, max_n=None)
    led = T.ledger()
    nd.think = led
    b = _bound(T.gp_suggest_s(30, 3) / 3600.0)                              # a threshold the law reaches at n = 30
    nd.bound = b
    nd.sim_h = 72.0
    nd.fit(X[:30], y[:30])
    assert nd.n == 30 and getattr(nd, "bounded", None) is None and b["m"] == 30
    nd.fit(X[:33], y[:33])                                                   # past the threshold: the switch
    sw = nd.bounded
    assert sw["n"] == 33 and sw["m"] == 30 and sw["sim_day"] == 3.0 and sw["threshold_h"] == b["h"]
    assert sw["predicted_h"] == pytest.approx(T.gp_suggest_s(33, 3) / 3600.0, abs=1e-4)
    assert "more than" in sw["reason"] and nd.n == 30 and nd.rows == 33
    assert led["rebuild_s"] == pytest.approx(T.rebuild_s(30, 3))           # a rebuild on 30 of the 33 rows
    n0 = led["n_fit"] + led["n_rebuild"]
    nd.fit(X[:33], y[:33])                                                   # nothing new: nothing charged
    assert led["n_fit"] + led["n_rebuild"] == n0
    nd.fit(X[:34], y[:34])                                                   # a new row: a rebuild on a refreshed
    assert nd.n == 30 and nd.rows == 34 and nd.rows_fit == 30 and sw["rebuilds"] == 2      # subset (refit at 42)
    Xt = nd.model.train_inputs[0].numpy()
    assert np.any(np.all(np.isclose(Xt, X[33]), axis=1))                    # the newest row is in the subset
    nd.fit(X[:41], y[:41])
    assert sw["fits"] == 0 and nd.rows_fit == 30
    nd.fit(X[:42], y[:42])                                                   # 42 >= 30 x gp.BOUND_GROWTH: a refit
    assert sw["fits"] == 1 and nd.rows_fit == 42 and nd.n == 30 and nd.bounded is sw
    assert led["fit_s"] == pytest.approx(T.map_fit_s(30, 3) * 2)            # 30 rows, then 30 again


def test_a_fixed_bound_for_the_gp_check():
    # the GP check's run (twin/gpcheck6.py R6G_M): every node's bound fixed, whatever the threshold
    from twin.opt import policies3 as P3
    g = P3.make3("gpbo", "flaime_al", 0)
    (nd,) = T.attach_bound(g, 0.5, m=20)
    assert nd.bound["m"] == 20 and nd.bound["fixed"] and T.attach_bound(g, 0.5)[0].bound["m"] is None
    X, y = _rows(30)
    nd = Node("gp", refit_every=4, max_n=None)
    nd.bound = _bound(0.5, m=20, fixed=True)
    nd.fit(X[:20], y[:20])
    assert getattr(nd, "bounded", None) is None
    nd.fit(X[:21], y[:21])
    assert nd.bounded["m"] == 20 and nd.n == 20 and nd.rows == 21 and "fixed bound of 20" in nd.bounded["reason"]


def test_a_network_node_keeps_round_6e_s_cap_at_its_bound():
    from twin.opt.gp import recent_rows
    X, y = _rows(50)
    idx = recent_rows(50, 20)
    assert len(idx) == 20 and list(idx[-10:]) == list(range(40, 50)) and np.all(np.diff(idx) > 0)
    capped = Node("gp", refit_every=4, max_n=20)                          # round 6e's cap at 20 rows
    capped.fit(X, y)
    nd = Node("gp", refit_every=4, max_n=None)
    nd.bound = _bound(0.5, "net", fam="bofn3", key="onr_cu", outs=1, rule="recent", m=20, fixed=True)
    nd.fit(X[:21], y[:21])
    nd.fit(X, y)
    assert nd.n == 20 and nd.rows == 50 and "newest half and a random half" in nd.bounded["reason"]
    assert np.array_equal(np.sort(nd.model.train_inputs[0].numpy(), 0),
                          np.sort(capped.model.train_inputs[0].numpy(), 0))


def test_off_and_below_the_threshold_are_round_6f():
    X, y = _rows(50)
    a, b = Node("gp", refit_every=4, max_n=None), Node("gp", refit_every=4, max_n=None)
    b.bound = _bound(10.0)                                                   # never reached
    for n in (10, 11, 15, 20, 21, 50):
        a.fit(X[:n], y[:n])
        b.fit(X[:n], y[:n])
        assert (a.n, a.n_fit) == (b.n, b.n_fit) and getattr(b, "bounded", None) is None
    for k, v in a.state.items():
        assert np.array_equal(v.numpy(), b.state[k].numpy())


def test_saas_fallback_then_bound():
    from twin.opt.saas6 import SaasNode
    X, y = _rows(40, d=4)
    s = SaasNode(max_n=None, seed=0)
    s.fallback_h = 0.0                       # SAAS too slow at once: the default GP (SAASBO's own switch)
    s.bound = _bound(T.gp_suggest_s(30, 4) / 3600.0)
    s.fit(X[:30], y[:30])
    assert s.kind == "gp" and s.switched is not None and getattr(s, "bounded", None) is None and s.bound["m"] == 30
    s.fit(X[:36], y[:36])                    # then the default GP's bound
    assert s.bounded["n"] == 36 and s.n == 30 and s.switched is not None


def test_switch_grid_and_attach():
    assert R6C.R6C[-3:] == ("uncap", "think", "bound") and B6.R6C_KEYS == R6C.R6C
    assert R6C.BOUND_H == R6C.SAAS_MAX_H == 0.5
    E = B6.EXPERIMENTS
    sens = E["bound_max"]
    assert B6.BOUND_EXPERIMENTS == ("bound_max",) and B6.TIERS["bound_max"] == B6.TIERS["saas_max"]
    assert {c["seed"] for c in sens} == set(range(B6.FLOOR)) and len(sens) == len(B6.BOUND_SENS) * B6.FLOOR
    assert {c["opts"]["bound_h"] for c in sens} == set(B6.BOUND_SENS) and R6C.BOUND_H not in B6.BOUND_SENS
    assert all(c["lab"] == "vertical" and c["policy"] == "bofn3" and c["days"] == B6.DAYS6C for c in sens)
    assert min(sum(1 for c in sens if c["opts"]["bound_h"] == h) for h in B6.BOUND_SENS) >= B6.FLOOR
    assert all("bound_h" in B6.run_id(c) and B6.heavy(c) for c in sens)
    # the grid's run ids are round 6f's: the switch is on in r6c=True and named only when off
    assert "r6c_vertical_parallel_bofn3_generous_s0" in {B6.run_id(c) for c in E["arms"]}
    off = B6._cfg("vertical", "parallel", "bofn3", "generous", 0, days=730, r6c="no-bound")
    assert B6.run_id(off).endswith("no6c-bound_d730")
    from twin.opt import net6
    pol = net6.make6("pkgfn3", "onr_cu", 0)
    nds = T.attach_bound(pol, 0.5)
    assert nds and all(nd.bound["law"] == "net" and nd.bound["fam"] == "pkgfn3" and nd.bound["key"] == "onr_cu"
                       and nd.bound["rule"] == "recent" for nd in nds)
    assert {nd.bound["outs"] for nd in pol.nodes["ded"]} == {3}
    from twin.opt import policies3 as P3
    g = P3.make3("gpbo", "flaime_al", 0)
    (nd,) = T.attach_bound(g, 0.5)
    assert nd is g.node and nd.bound["law"] == "gp" and nd.bound["tail"] == "top"


def test_cost_model_bounds_the_networks():
    from twin.opt import gp, think6_cost as C
    assert gp.BOUND_GROWTH == C.GROWTH
    for pol in ("bofn3", "pkgfn3"):
        free, b = C.arm(pol, "vertical", 1826), C.arm(pol, "vertical", 1826, bound_h=R6C.BOUND_H)
        assert b["think_h"] < 0.5 * free["think_h"]
        assert all(v["uncapped"]["bounded"] for v in b["campaigns"].values())
    c = C.arm("bofn3", "conventional", 1826, bound_h=R6C.BOUND_H)        # the conventional lab never gets there
    assert c["think_h"] == C.arm("bofn3", "conventional", 1826)["think_h"]
    assert not any(v["uncapped"]["bounded"] for v in c["campaigns"].values())
