"""Round 6f (Sterling, PR 427, 2026-12-09): every GP keeps all its rows (``uncap``), a suggestion's computing time is
simulated time (``think``, twin/opt/think6.py), and SAASBO's GP becomes the default GP once a suggestion would take
too long (``SaasNode._switch``)."""
from __future__ import annotations

import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from twin import bench6 as B6  # noqa: E402
from twin import round6c as R6C  # noqa: E402
from twin.opt import think6 as T  # noqa: E402
from twin.opt.gp import Node  # noqa: E402


def _rows(n, d=3, seed=0):
    r = np.random.default_rng(seed)
    X = r.random((n, d))
    return X, np.sin(X.sum(1)) + 0.01 * r.standard_normal(n)


def test_laws_grow_with_n():
    for f in (T.map_fit_s, T.rebuild_s, T.nuts_s, T.nuts_grad_s):
        assert 0 < f(600, 14) < f(1000, 14) < f(2000, 14)
        assert f(1000, 14) <= f(1000, 23) * 1.0001
    assert 0 < T.gpbo_acq_s(600) < T.gpbo_acq_s(2000)
    assert T.saas_suggest_s(1000, 23) > T.saas_suggest_s(600, 23) > T.nuts_s(600, 23)
    for pol in ("bofn3", "pkgfn3"):
        for key in ("flaime_al", "onr_cu"):
            assert 0 < T.net_acq_s(pol, key, [600] * 5) < T.net_acq_s(pol, key, [2000] * 5)
    assert T.REF["machine"] and set(T.LAWS) >= {"map_fit", "rebuild", "gpbo_acq", "saas_acq", "nuts_grad", "nuts",
                                                 "net_acq"}


def test_ledger():
    led = T.ledger()
    T.charge(led, "fit", 2.0)
    T.charge(led, "acq", 1.0)
    assert led["s"] == 3.0 and led["n_fit"] == 1 and led["n_acq"] == 1 and led["max_s"] == 2.0


def test_the_cap_froze_the_gp_and_uncap_keeps_every_row():
    X, y = _rows(40)
    a = Node("gp", refit_every=4, max_n=30)
    a.fit(X[:35], y[:35])
    m = a.model
    a.fit(X, y)                       # round 6e's rule: past the cap the kept rows number 30 at every call, so the
    assert a.n == 30 and a.model is m  # GP never changes again (the bug round 6f removes)
    b = Node("gp", refit_every=4, max_n=None)
    b.fit(X[:35], y[:35])
    b.fit(X, y)
    assert b.n == 40 and b.model is not None


def test_think_charges_fits_and_rebuilds():
    X, y = _rows(20)
    nd = Node("gp", refit_every=4, max_n=None)
    led = T.ledger()
    nd.think = led
    nd.fit(X[:10], y[:10])
    nd.fit(X[:11], y[:11])
    assert led["n_fit"] == 1 and led["n_rebuild"] == 1
    assert led["fit_s"] == pytest.approx(T.map_fit_s(10, 3)) and led["rebuild_s"] == pytest.approx(T.rebuild_s(11, 3))
    nd.fit(X[:11], y[:11])            # nothing new: nothing charged
    assert led["n_fit"] + led["n_rebuild"] == 2


def test_saas_switch_records_when_and_why():
    from twin.opt.saas6 import SaasNode
    X, y = _rows(12, d=4)
    s = SaasNode(max_n=None, seed=0)
    s.fallback_h = 0.0                # any suggestion is too slow: the node switches before its first chain
    s.sim_h = 48.0
    s.fit(X, y)
    sw = s.switched
    assert sw["n"] == 12 and sw["d"] == 4 and sw["threshold_h"] == 0.0 and sw["sim_day"] == 2.0 and sw["nuts_fits"] == 0
    assert "more than 0 h" in sw["reason"] and sw["predicted_h"] == pytest.approx(T.saas_suggest_s(12, 4) / 3600, abs=1e-4)
    assert s.kind == "gp" and s.ready() and s.refit_every == 4 and s.growth == 1.0
    mu, sd = s.predict(X[:3])
    assert mu.shape == (3,) and np.all(sd > 0)
    s.fit(np.vstack([X, X[:1] + 0.01]), np.append(y, y[0]))
    assert s.n == 13 and s.kind == "gp" and s.switched is sw
    net = SaasNode(max_n=None, seed=0)
    net.fallback_h, net.fallback_cfg = 0.0, dict(refit_every=6, growth=1.4)   # a network node's own rule
    net.fit(X, y)
    assert net.refit_every == 6 and net.growth == 1.4


def test_switches_and_grid():
    assert R6C.R6C[5:7] == ("uncap", "think") and B6.R6C_KEYS == R6C.R6C   # round 6g's "bound" follows them
    assert 0 < R6C.SAAS_MAX_H < 24
    saas = B6.EXPERIMENTS["saas"]
    assert len(saas) == 64 and {c["seed"] for c in saas} == set(range(16))
    assert {(c["lab"], c["policy"]) for c in saas} == {(lab, p) for lab in ("vertical", "conventional")
                                                         for p in ("gpbo", "saasbo")}
    assert all(c["days"] == B6.DAYS6C and c["opts"]["r6c"] is True for c in saas)
    sens = B6.EXPERIMENTS["saas_max"]
    assert {c["opts"]["saas_max_h"] for c in sens} == set(B6.SAAS_MAX_SENS) and R6C.SAAS_MAX_H not in B6.SAAS_MAX_SENS
    assert all(c["lab"] == "vertical" and c["policy"] == "saasbo" for c in sens)
    assert min(sum(1 for c in sens if c["opts"]["saas_max_h"] == h) for h in B6.SAAS_MAX_SENS) >= B6.FLOOR
    assert all("saas_max_h" in B6.run_id(c) for c in sens)
    # where each runs: every GP arm of the automated lab, and every SAAS arm (JAX's draws, one CPU family), on ORC
    E = B6.EXPERIMENTS
    assert {c["lab"] for c in E["saas_bofn"]} == {"conventional"} and all(B6.heavy(c) for c in E["saas_bofn"])
    assert all(B6.heavy(c) == (c["lab"] == "vertical" and c["policy"] in ("bofn3", "pkgfn3"))
               for c in E["arms"] + E["decade"] + E["nostock"])
    assert all(B6.heavy(c) == (c["lab"] == "vertical" or c["policy"] == "saasbo") for c in saas)
    assert not any(B6.heavy(c) for c in E["arms_pre"])               # tier 1's GPs kept their cap


def test_cost_model_runs():
    from twin.opt import think6_cost as C
    a = C.arm("saasbo", "vertical", 730, R6C.SAAS_MAX_H)
    assert a["think_h"] >= 0 and set(a["campaigns"]) == {"flaime_al", "onr_cu"}
    b = C.arm("bofn3", "vertical", 730)
    assert b["extra_h"] >= 0 and b["think_h"] >= b["think_h_capped"] - 1e-9
    s = C.arm("bofn3_saas", "conventional", 730, R6C.SAAS_MAX_H)  # BOFN's network and more: its nodes' NUTS chains
    assert s["think_h"] > C.arm("bofn3", "conventional", 730)["think_h"]
    assert any(v["uncapped"]["by"]["nuts"] > 0 for v in s["campaigns"].values())


def test_nuts_fit_clears_jax_caches(monkeypatch):
    """Each NUTS fit clears JAX's compile caches: each chain compiles anew, and JAX kept every program, about 220 MB
    a chain, so a five-year SAASBO run would have outgrown any machine (round 6f). The draws are the same either way
    (compiling is deterministic; checked on the runner, checks/r6f/README.md)."""
    jax = pytest.importorskip("jax")
    from twin.opt import saas6 as S
    calls, real = [], jax.clear_caches
    monkeypatch.setattr(jax, "clear_caches", lambda: (calls.append(1), real())[1])
    X, y = _rows(12, d=4)
    m = S.saas_model(X, (y - y.mean()) / y.std())
    S.fit_nuts(m, seed=0, warmup=8, samples=8, thinning=4)
    assert calls == [1]
