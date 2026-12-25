"""Audit 594, area ``network``: the function-network planners (BOFN, pKGFN) of twin/opt/policies2.py, net3.py, net6.py
and the GP node they share (twin/opt/gp.py).

Tests marked ``xfail(strict=True)`` assert the CORRECT behavior of something the audit proved wrong, so they fail
today and must be un-marked when the defect is fixed. The others are checks of things the audit verified.
Everything is synthetic and deterministic: no campaign is run, nothing is read from or written to the repo's
``out/``. See FINDINGS.md of the audit for the evidence behind each id (N1 ...).
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np
import pytest

from twin import campaign as C
from twin import policies as P1
from twin import truth_al, truth_cu, usgs
from twin.opt import net3, net6
from twin.opt import policies2 as P2
from twin.opt.gp import Node

ALSI10MG = {"Mg": 0.35, "Si": 10.0, "Al": 89.65}


# ------------------------------------------------------------------------------------------------ helpers
def _al_policy(name="bofn3", seed=0):
    return net6.make6(name, "flaime_al", seed)


def _design(pol, comp=None, seed=1):
    """A full design dict (every element and process setting); with ``comp``, that composition."""
    d = dict(pol.space.sample(1, seed=seed)[0])
    if comp is not None:
        for e in pol.space.elements:
            d[e] = float(comp.get(e, 0.0))
    return d


def _fit_synthetic_al(pol, n=40, seed=0):
    """Fit every aluminum node on synthetic rows of the right width, so the network can be sampled."""
    rng = np.random.default_rng(seed)
    ne = len(pol.space.elements)
    npv = len(pol.proc_vec(_design(pol)))
    dims = {"atomize": ne + 2 + 3, "print": ne + 2 + npv + 2, "section": ne + 2, "pip": ne + 2 + 2, "test": 7}
    base = {"atomize": [0.15], "print": [5.5, -1.6], "section": [1.5, 0.5], "pip": [0.75, 0.75, 0.5],
            "test": [0.8, 2.3]}
    spread = {"atomize": [0.05], "print": [1.0, 0.3], "section": [0.5, 0.2], "pip": [0.15, 0.15, 0.1],
              "test": [0.15, 0.3]}
    for k, d in dims.items():
        X = rng.random((n, d))
        if k in ("section", "pip"):                       # the parents' outputs are not in the unit cube
            X[:, ne] = 3.0 + 6.0 * X[:, ne]
            X[:, ne + 1] = -2.0 + 1.5 * X[:, ne + 1]
        if k == "test":
            X[:, 3] = 3.0 + 6.0 * X[:, 3]
            X[:, 4] = -2.0 + 1.5 * X[:, 4]
        w = rng.normal(0, 1, d) / math.sqrt(d)
        for j, nd in enumerate(pol.nodes[k]):
            y = base[k][j] + spread[k][j] * ((X - X.mean(0)) @ w + 0.5 * rng.standard_normal(n))
            nd.fit(X, y)
        pol._fitted_at[k] = n
    return dims


def _candidate(pol, dims, comp=ALSI10MG, seed=3):
    d = _design(pol, comp, seed)
    c = pol.space.composition({e: round(d.get(e, 0.0), 3) for e in pol.space.elements})
    x = np.concatenate([P2._feat_comp(pol.space, c), [0.3, 0.1], pol.proc_vec(d), [0.4, 0.1]])
    assert len(x) == dims["print"]
    assert P2.al_cfactor(c) > 0                           # else every utility is 0 and nothing below is tested
    return c, x


# ------------------------------------------------------------------------------------------------ N1
@pytest.mark.xfail(strict=True, reason="audit 594 N1: gp.Node never changes again once its rows pass max_n "
                                       "(the early return at gp.py:59 comes after the cap at gp.py:53-58)")
def test_node_keeps_learning_past_max_n():
    rng = np.random.default_rng(0)
    X = rng.random((600, 2))
    y = np.zeros(600)
    probe = np.array([[0.5, 0.5]])
    X[310:] = 0.5 + 0.02 * rng.standard_normal((290, 2))  # 290 newer rows, all next to the probe, all reading 5
    y[310:] = 5.0
    nd = Node("gp", 8, max_n=300)
    nd.fit(X[:310], y[:310] + 0.01 * rng.standard_normal(310))
    before = float(nd.predict(probe)[0][0])
    nd.fit(X, y + 0.01 * rng.standard_normal(600))
    after = float(nd.predict(probe)[0][0])
    assert abs(before) < 0.5
    assert after > 2.5, f"the node still predicts {after:.3f} at a point where its 290 newest rows read 5"


def test_network_nodes_are_capped_at_300_unless_uncapped():
    """Scope of N1: every node of a round-3 or round-6 network policy holds at most 300 rows (net3.py:95-98) unless
    round 6f's ``uncap`` sets ``max_n = None`` (round6c.py:1238-1240); bench6's ``g_arms_cap`` runs without it."""
    for name in ("bofn3", "pkgfn3"):
        for key in ("flaime_al", "onr_cu"):
            pol = net6.make6(name, key, 0)
            assert {nd.max_n for nodes in pol.nodes.values() for nd in nodes} == {300}


# ------------------------------------------------------------------------------------------------ N2
@pytest.mark.xfail(strict=True, reason="audit 594 N2: the atomize node's training row carries the design's "
                                       "first-registered atomizer settings (policies2.py:549), not the settings "
                                       "the lot was atomized at (the lot's 'proc')")
def test_atomize_row_has_the_settings_the_lot_was_run_at():
    pol = _al_policy()
    pv = pol.space.process[:3]
    registered = _design(pol, ALSI10MG)                   # as the stream (or the pool) registered the composition
    for var, u in zip(pv, (0.1, 0.9, 0.2)):
        registered[var.name] = float(var.from_unit(u))
    ran_at = {var.name: float(var.from_unit(u)) for var, u in zip(pv, (0.5, 1 / 3, 5 / 7))}   # what the planner chose
    comp = pol.space.composition({e: round(registered.get(e, 0.0), 3) for e in pol.space.elements})
    v = dict(designs={7: comp}, design_inputs={7: registered},
             sims=[dict(kind="sim_open", design=7, out=dict(kou_K=60.0, liquidus_C=640.0))],
             lots={1: dict(design=7, proc=ran_at, remaining_g=80.0,
                           measured=dict({"yield": dict(cut_yield_frac=0.25)}, runs=2, failed_runs=0))},
             builds={}, tests=[], deposits={}, pending=[])
    X, _ = pol.datasets(v)["atomize"]
    assert len(X) == 1
    want = [(ran_at[var.name] - var.lo) / (var.hi - var.lo) for var in pv]
    assert np.allclose(X[0][-3:], want, atol=1e-9), f"row says {np.round(X[0][-3:], 3)}, the lot ran at {np.round(want, 3)}"


# ------------------------------------------------------------------------------------------------ N3
@pytest.mark.xfail(strict=True, reason="audit 594 N3: pKGFN's knowledge gradient is estimated with fresh pseudo-"
                                       "random draws at every call (net3.py:290-297, gp.py:158-163), not with the "
                                       "common random numbers its docstring states")
def test_kg_of_the_same_candidate_is_the_same_twice():
    pol = _al_policy("pkgfn3")
    dims = _fit_synthetic_al(pol)
    comp, x = _candidate(pol, dims)
    u = pol.utility_samples_al([comp], x[None, :], pol.S)
    k1, k2 = pol._kg_print(comp, x, u), pol._kg_print(comp, x, u)
    assert k1(0.3) == pytest.approx(k2(0.3), abs=1e-9)


@pytest.mark.xfail(strict=True, reason="audit 594 N3: with nothing to beat (c below every fantasy) the knowledge "
                                       "gradient is 0 by definition; the twin's is mean(mu_f) - mu_0 from two "
                                       "unrelated sets of draws, negative about half the time (net3.py:287-288, 541-548)")
def test_kg_is_never_negative():
    pol = _al_policy("pkgfn3")
    dims = _fit_synthetic_al(pol)
    comp, x = _candidate(pol, dims)
    vals = []
    for _ in range(20):
        u = pol.utility_samples_al([comp], x[None, :], pol.S)
        vals.append(pol._kg_print(comp, x, u)(-1.0))
    assert min(vals) >= -1e-9, f"knowledge gradients below zero: {np.round(sorted(vals)[:5], 4)}"


# ------------------------------------------------------------------------------------------------ N5
@pytest.mark.xfail(strict=True, reason="audit 594 N5: the network's EI of a candidate comes from S = 24 fresh pseudo-"
                                       "random draws per valuation (no fixed base samples), so the same posterior "
                                       "gives a different value, and a different ranking, each time")
def test_network_ei_of_the_same_candidates_is_the_same_twice():
    pol = _al_policy("bofn3")
    dims = _fit_synthetic_al(pol)
    rng = np.random.default_rng(5)
    comp, x = _candidate(pol, dims)
    X = np.tile(x, (12, 1))
    X[:, len(pol.space.elements) + 2:] = rng.random((12, X.shape[1] - len(pol.space.elements) - 2))
    comps = [comp] * 12
    e1 = [pol._ei(pol.utility_samples_al(comps, X, pol.S)[:, j], 0.5) for j in range(12)]
    e2 = [pol._ei(pol.utility_samples_al(comps, X, pol.S)[:, j], 0.5) for j in range(12)]
    assert np.allclose(e1, e2, rtol=1e-6, atol=1e-12)


# ------------------------------------------------------------------------------------------------ N4
@pytest.mark.xfail(strict=True, reason="audit 594 N4: policies.Tiered.proxy, the networks' prior (policies2.py:864, "
                                       "net3.py:853) and round 6's prescreen (net6.py:238), is the hidden truth's "
                                       "own solid-solution table (truth_al.H_SS, exponent 0.75)")
def test_the_networks_proxy_is_not_the_hidden_truths_table():
    pol = _al_policy()
    els = [e for e in pol.space.elements if e != "Al"]
    same = 0
    for e in els:
        comp = {e: 1.0, "Al": 99.0}
        got = P1.Tiered.proxy(pol, comp, {}) + 3000 * usgs.mineral_burden(comp)["cmdri_log"]
        got -= 300.0 if e == "Sc" else 120.0 if e == "Zr" else 0.0
        same += abs(got - truth_al.H_SS.get(e, float("nan"))) < 1e-9
    assert same < len(els), f"{same} of {len(els)} coefficients are the truth's"


# ------------------------------------------------------------------------------------------------ N9
@pytest.mark.xfail(strict=True, reason="audit 594 N9: the planners' copper utility uses a reference rate of 9.0 um/yr "
                                       "with no source (policies2.py:93, policies.py:56); the reference alloy reads "
                                       "about 7.5 in the 30-day test and the engine scores against 6.65 (campaign.py:1046-1052)")
def test_copper_reference_rate_is_the_reference_alloys():
    t = truth_cu.CuTruth(0)
    comp = {"Ni": 30.0, "Fe": 0.6, "Mn": 0.6, "Cu": 68.8}
    c = t.corrosion(dict(composition=comp, thermo=t.thermo(comp), porosity=0.003, beta_prime=0.0, temper=0.5))
    read30 = c["rate_um_yr"] * (1 + 1.5 * math.exp(-30 / c["film_days"]))      # instruments/__init__.py:153
    import inspect
    ref = inspect.signature(P2.cu_u).parameters["ref"].default
    assert ref == inspect.signature(P1.cu_obs_utility).parameters["ref_rate"].default
    assert abs(ref - read30) / read30 < 0.05, f"planners' reference {ref}, the reference alloy's 30-day reading {read30:.2f}"


# ------------------------------------------------------------------------------------------------ verified correct
def test_samples_go_through_the_network():
    """Each downstream node is sampled at the sampled outputs of its parents (S draws x M candidates), not at their
    means (policies2.py:657-690)."""
    pol = _al_policy()
    dims = _fit_synthetic_al(pol)
    comp, x = _candidate(pol, dims)
    seen = {}
    orig = pol._samp

    def spy(k, X, S):
        out = orig(k, X, S)
        seen[k] = (np.array(X), [np.array(o) for o in out])
        return out

    pol._samp = spy
    S = 16
    u = pol.utility_samples_al([comp, comp], np.stack([x, x]), S)
    ne = len(pol.space.elements)
    assert u.shape == (S, 2)
    y1, y2 = seen["print"][1]
    Xs = seen["section"][0]
    assert Xs.shape == (S, 2, ne + 2)
    assert np.array_equal(Xs[..., ne], y1) and np.array_equal(Xs[..., ne + 1], y2)
    g1, g2 = seen["section"][1]
    Xp = seen["pip"][0]
    assert np.array_equal(Xp[..., ne + 2], g1) and np.array_equal(Xp[..., ne + 3], g2)
    Xt = seen["test"][0]
    assert Xt.shape == (S, 2, 7)
    assert np.array_equal(Xt[..., 0], seen["pip"][1][0]) and np.array_equal(Xt[..., 3], y1)
    assert float(np.std(y1[:, 0])) > 0                    # draws, not the mean repeated


def test_rebuild_keeps_the_fitted_hyperparameters():
    """Between refits a node is rebuilt on the new rows with the last fit's hyperparameters (gp.py:116-120)."""
    rng = np.random.default_rng(0)
    X = rng.random((40, 3))
    y = np.sin(6 * X[:, 0]) + 0.1 * rng.standard_normal(40)
    nd = Node("gp", 8)
    nd.fit(X[:30], y[:30])
    ls = nd.model.covar_module.lengthscale.detach().numpy().copy()
    noise = float(nd.model.likelihood.noise.detach())
    nd.fit(X[:31], y[:31])
    assert (nd.n_fit, nd.n) == (30, 31)
    assert np.allclose(ls, nd.model.covar_module.lengthscale.detach().numpy())
    assert abs(noise - float(nd.model.likelihood.noise.detach())) < 1e-12


def test_grid_names_map_to_the_classes_and_options():
    """bench6.make_policies -> net6.make6: the class, acquisition and denominator each grid name really gets."""
    from twin import bench6
    want = {"bofn3": (net6.Net6, "ei", "time"), "pkgfn3": (net6.PKGFN6, "kg", "time"),
            "bofn3_usd": (net6.Net6, "ei", "usd"), "pkgfn3_usd": (net6.PKGFN6, "kg", "usd")}
    for name, (cls, acq, den) in want.items():
        for key, p in bench6.make_policies(name, 0).items():
            assert type(p) is cls and (p.acq, p.denom, p.name) == (acq, den, name)
            assert (p.S, p.F, p.K_KG, p.N_NET, p.N_RAND) == (24, 6, 4, 384, 96)
            assert p.can_start_new({}) is True and p.atom_std is False
    fast = bench6.make_policies("fast", 0)
    assert fast["flaime_al"].name == "heuristic" and fast["onr_cu"].name == "tiered"
    assert issubclass(net6.Net6, net3.Net3) and issubclass(net3.Net3, P2.BOFNBlend)


def test_aluminum_utility_is_the_engines_score_on_the_same_part():
    """policies2.al_u with al_cfactor equals campaign.Campaign._al_score when the part has the designed composition
    (the planner's mineral gate is 0.174, the engine's 0.10 x 1.743030 = 0.174303)."""
    rows = [(ALSI10MG, 260.0, 6.0, 0.997, 0.0), ({"Mn": 3.6, "Cr": 0.5, "Zr": 0.9, "Al": 95.0}, 310.0, 11.0, 0.996, 0.01),
            ({"Zr": 1.0, "Al": 99.0}, 180.0, 14.0, 0.999, 0.0), (ALSI10MG, 260.0, 6.0, 0.990, 0.0),
            (ALSI10MG, 260.0, 6.0, 0.997, 0.2)]
    for comp, ys, el, dens, crack in rows:
        part = dict(composition=comp, rel_density=dens, crack_free=crack < 0.05)
        want = C.Campaign._al_score(None, part, dict(ys_MPa=ys, el_pct=el))[0]
        got = float(P2.al_u(ys, el, P2.al_cfactor(comp), dens, crack))
        assert got == pytest.approx(want, abs=1e-9)
    assert 0.10 * usgs.mineral_burden({"Al": 94.4, "Mg": 4.6, "Sc": 0.7, "Zr": 0.3})["mbs_lin"] == pytest.approx(0.174, abs=5e-4)
