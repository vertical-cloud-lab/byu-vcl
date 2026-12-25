"""Issue 591: the acquisition search over the full continuous space (twin/opt/acqopt.py) and the planners that use it
(twin/opt/gpbo_ga.py).

* every design the search returns meets every limit exactly (in exact arithmetic), the element count included;
* the order a Space lists its elements in never changes a result;
* the search finds known optima on small problems with an n-choose-k limit (and a cap);
* the domain's limits are the Space's rules plus the element count, its GP inputs are Space.encode's floats, and its
  uniform sampler is uniform (no pile-up at the caps, every k equally likely);
* the posterior is TinyGP's, the cost model is cost_new, and the old planners are untouched.
"""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np
import pytest
import torch

from twin import spaces
from twin.opt import acqopt as AO

torch.set_num_threads(1)


# ------------------------------------------------------------------------------------------------ synthetic problems
class Quad:
    """A known acquisition: minus the squared distance to a target design (element amounts by name, settings in unit
    coordinates), in exact values and in torch (for the polish)."""

    def __init__(self, dom, target_w: dict, target_p=None):
        self.dom = dom
        self.cw = np.array([float(target_w.get(e, 0.0)) for e in dom.elements])
        self.cp = np.full(dom.P, 0.5) if target_p is None else np.asarray(target_p, float)
        self.n_eval = 0

    def __call__(self, Z):
        Z = np.atleast_2d(np.asarray(Z, float))
        self.n_eval += len(Z)
        U = self.dom.to_unit(Z)
        return -(((Z[:, :self.dom.E] - self.cw) ** 2).sum(1) + ((U[:, self.dom.E:] - self.cp) ** 2).sum(1))

    def torch_unit(self, X):
        self.n_eval += len(X)
        W = X[:, :self.dom.E] * torch.as_tensor(self.dom.hi, dtype=X.dtype)
        return -(((W - torch.as_tensor(self.cw, dtype=X.dtype)) ** 2).sum(1)
                 + ((X[:, self.dom.E:] - torch.as_tensor(self.cp, dtype=X.dtype)) ** 2).sum(1))


def small_space(order=("A", "B", "C", "D", "E", "F", "G", "H"), k_range=(1, 2), cap=20.0, bounds=None):
    b = bounds or {e: (0.0, 5.0) for e in "ABCDEFGH"}
    return spaces.Space(key="toy", balance="X", bounds={e: b[e] for e in order}, min_balance=100.0 - cap,
                        process=[spaces.Var("p1", 0.0, 1.0), spaces.Var("p2", 10.0, 1000.0, log=True)],
                        k_range=k_range)


CFG = AO.GAConfig(pop=64, gens=50)


# ------------------------------------------------------------------------------------------------ the limits
def _proposal_check(sp, d, si_al):
    """``Space.check``, with copper's silicon rule as the proposal's table has it (Si only where Al <= si_al)."""
    bad = sp.check(d)
    if sp.key == "onr_cu":
        bad = [b for b in bad if b != "Si only where Al <= 3"]
        if not (d["Al"] <= si_al or d["Si"] == 0):
            bad.append("Si")
    return bad


@pytest.mark.parametrize("key,opts", [("flaime_al", {}), ("onr_cu", {}), ("onr_cu", dict(si_al_max=3.0, k_range=(1, 6)))])
def test_limits_are_the_space_rules_plus_the_element_count(key, opts):
    """The limits are the Space's rules plus the element count. Copper by default: no element cap and silicon only
    where Al is below 7 % (the proposal); with ``si_al_max=3.0, k_range=(1, 6)`` exactly the Space's (the old
    planners')."""
    sp = spaces.SPACES[key]
    dom = AO.Domain(sp, **opts)
    if key == "onr_cu":
        assert dom.k_range == (opts.get("k_range") or (1, 8))
    rng = np.random.default_rng(0)
    U = rng.random((3000, dom.d))
    U[:, :dom.E] *= rng.random((3000, dom.E)) < (0.6 if key == "onr_cu" and not opts else 0.4)
    Z = dom.from_unit(U)
    Z[:, :dom.E][(Z[:, :dom.E] > 0) & (Z[:, :dom.E] < dom.floor)] = 0.0
    mine = dom.feasible(Z)
    theirs = np.array([not _proposal_check(sp, dom.to_design(z), dom.si_al) and
                       dom.k_range[0] <= dom.counts(z)[0] <= dom.k_range[1] for z in Z])
    assert (mine == theirs).all()
    if key == "onr_cu" and not opts:                   # designs the proposal allows and the Space doesn't
        assert any(dom.counts(z)[0] > 6 for z in Z[mine])
        assert any(3 < z[dom.ix["Al"]] < 7 and z[dom.ix["Si"]] > 0 for z in Z[mine])
    assert 0.2 < mine.mean() < 0.95
    exact = np.array([not dom.check_exact(z) for z in Z[:400]])
    assert (exact == mine[:400]).all()


@pytest.mark.parametrize("key", ["flaime_al", "onr_cu"])
def test_features_are_space_encode(key):
    sp = spaces.SPACES[key]
    dom = AO.Domain(sp)
    Z = dom.sample_uniform(300, np.random.default_rng(1))
    E = np.array([sp.encode(dom.to_design(z)) for z in Z])
    assert np.array_equal(dom.features(Z), E)
    assert np.array_equal(dom.features_canon(Z), E[:, dom.canon_cols])
    d = dom.to_design(Z[0])
    assert list(d)[:len(sp.elements)] == sp.elements and np.array_equal(dom.from_design(d), Z[0])


@pytest.mark.parametrize("key", ["flaime_al", "onr_cu"])
def test_uniform_sampler_is_uniform_and_exact(key):
    sp = spaces.SPACES[key]
    dom = AO.Domain(sp)
    Z = dom.sample_uniform(6000, np.random.default_rng(2))
    assert all(not dom.check_exact(z) for z in Z[:300])
    k = dom.counts(Z)
    ks = np.arange(dom.k_range[0], dom.k_range[1] + 1)
    frac = np.array([(k == j).mean() for j in ks])
    assert np.all(np.abs(frac - 1 / len(ks)) < 0.03)              # every k equally likely
    # no pile-up at the alloying total's cap: Space.sample's repairs scale designs onto it
    tot = Z[:, :dom.E].sum(1)
    cap = 100.0 - sp.min_balance
    at_cap = (tot > cap - 1e-6).mean()
    old = sp.sample(1500, seed=3)
    old_at_cap = np.mean([sum(d[e] for e in sp.elements) > cap - 1e-6 for d in old])
    assert at_cap < 0.002
    if key == "flaime_al":
        assert old_at_cap > 0.05                                    # the bias issue 591 names (Ax issue 903)


def test_uniform_within_a_polytope():
    """Two elements present, a cap: the amounts are uniform on the triangle-cut box (rejection, never scaled)."""
    sp = small_space(order=("A", "B", "C"), k_range=(2, 2), cap=6.0, bounds={"A": (0, 5.0), "B": (0, 5.0),
                                                                            "C": (0, 5.0)})
    dom = AO.Domain(sp)
    Z = dom.sample_uniform(20000, np.random.default_rng(4), mask=np.array([True, True, False]))
    a, b = Z[:, 0], Z[:, 1]
    assert np.all(a + b <= 6.0) and np.all(Z[:, 2] == 0)
    # uniform on {floor <= a, b <= 5, a + b <= 6}: the box less the corner a + b > 6 (a triangle of area 8), and
    # P(a > 4) = (1.5 - floor) / that area
    f = dom.floor
    area = (5 - f) ** 2 - 8.0
    assert abs((a > 4).mean() - (1.5 - f) / area) < 0.008
    assert abs((b > 4).mean() - (1.5 - f) / area) < 0.008


# ------------------------------------------------------------------------------------------------ known optima
def test_known_optimum_with_an_element_limit():
    """Targets on four elements, at most two present: the best two at their targets, the rest exactly zero."""
    dom = AO.Domain(small_space(k_range=(1, 2)))
    acq = Quad(dom, {"A": 3.0, "C": 2.0, "E": 1.5, "G": 0.5}, target_p=[0.3, 0.7])
    for seed in range(3):
        r = AO.optimize(acq, dom, None, seed=seed, cfg=CFG)
        z = r["z"]
        assert not dom.check_exact(z)
        d = dom.to_design(z)
        assert {e for e in dom.elements if d[e] > 0} == {"A", "C"}
        assert abs(d["A"] - 3.0) < 1e-4 and abs(d["C"] - 2.0) < 1e-4
        assert abs(r["value"] - (-(1.5 ** 2 + 0.5 ** 2))) < 1e-6


@pytest.mark.parametrize("kmax,expect", [(2, -18.0), (3, -12.0)])
def test_known_optimum_with_an_element_limit_and_a_cap(kmax, expect):
    """Three targets of 4 under a total of 6: two elements at 3 each (k <= 2), or three at 2 each (k <= 3)."""
    sp = small_space(order=("A", "B", "C", "D"), k_range=(1, kmax), cap=6.0,
                     bounds={e: (0, 5.0) for e in "ABCD"})
    dom = AO.Domain(sp)
    acq = Quad(dom, {"A": 4.0, "B": 4.0, "C": 4.0})
    r = AO.optimize(acq, dom, None, seed=0, cfg=CFG)
    assert not dom.check_exact(r["z"])
    assert abs(r["value"] - expect) < 1e-5
    assert dom.counts(r["z"])[0] == kmax


def test_gradient_polish_beats_the_ga_on_a_cap():
    sp = small_space(order=("A", "B", "C", "D"), k_range=(1, 3), cap=6.0, bounds={e: (0, 5.0) for e in "ABCD"})
    dom = AO.Domain(sp)
    acq = Quad(dom, {"A": 4.0, "B": 4.0, "C": 4.0})
    r0 = AO.optimize(acq, dom, None, seed=1, cfg=AO.GAConfig(pop=32, gens=10), polish_on=False)
    r1 = AO.optimize(acq, dom, None, seed=1, cfg=AO.GAConfig(pop=32, gens=10), polish_on=True)
    assert r1["value"] >= r0["value"] and r1["source"] == "ga+polish"
    assert abs(r1["value"] - (-12.0)) < 1e-5


def test_taboo_keeps_away_from_designs_made_and_picked():
    """A design the lab has made sits at the optimum. The search returns a valid design at least the taboo distance
    (composition features, amount over bound) from it, near the edge of that ball, whatever the element order; a
    second pick keeps the batch distance from the first."""
    target = {"A": 3.0, "C": 2.0}
    out = []
    for order in (tuple("ABCDEFGH"), tuple("HGFEDCBA")):
        dom = AO.Domain(small_space(order=order, k_range=(1, 2)))
        acq = Quad(dom, target, target_p=[0.3, 0.7])
        made = dom.comp_u(np.array([[target.get(e, 0.0) for e in dom.elements]]))
        assert np.allclose(made, dom.comp_u_from_features(dom.space.encode({**target, "p1": 0.5, "p2": 100.0})))
        taboo = [(made, 0.03)]
        z_made = dom.from_design({**target, "p1": 0.3, "p2": 100.0})
        moved = dom.move_out(z_made[None], taboo, np.random.default_rng(0))   # a seed at the made design, moved out
        assert len(moved) == 1 and not dom.check_exact(moved[0]) and np.all(dom.taboo_g(moved, taboo) <= 0)
        assert np.linalg.norm(dom.comp_u(moved) - made) < 2 * 0.03 + 1e-12
        r = AO.optimize(acq, dom, None, seed=2, cfg=CFG, taboo=taboo)
        assert not dom.check_exact(r["z"]) and np.all(dom.taboo_g(r["z"][None], taboo) <= 0)
        assert -0.0225 - 0.01 < r["value"] < -0.0225 + 1e-9       # the ball's edge: 0.03 x 5 wt% away, squared
        taboo2 = taboo + [(dom.comp_u(r["z"][None]), 0.08)]
        r2 = AO.optimize(acq, dom, None, seed=3, cfg=CFG, taboo=taboo2)
        assert not dom.check_exact(r2["z"]) and np.all(dom.taboo_g(r2["z"][None], taboo2) <= 0)
        out.append((dom.to_design(r["z"]), r["value"]))
    d0, d1 = out[0][0], out[1][0]
    assert out[0][1] == out[1][1] and all(d0[k] == d1[k] for k in d0)


# ------------------------------------------------------------------------------------------------ element order
def test_element_order_never_changes_a_result():
    target = {"A": 3.0, "C": 2.0, "E": 1.5, "G": 0.5}
    out = []
    for order in (tuple("ABCDEFGH"), tuple("HGFEDCBA"), tuple("DAFCHBEG")):
        dom = AO.Domain(small_space(order=order, k_range=(1, 3)))
        r = AO.optimize(Quad(dom, target), dom, None, seed=7, cfg=CFG)
        out.append((dom.to_design(r["z"]), r["value"]))
    for d, val in out[1:]:
        assert val == out[0][1]
        assert {k: d[k] for k in sorted(d)} == {k: out[0][0][k] for k in sorted(out[0][0])}


def test_gp_acquisition_is_order_free():
    """The same GP (hyperparameters and data permuted with the Space) gives the same value to the same design, bit
    for bit, and the search the same pick."""
    rng = np.random.default_rng(5)
    base = small_space(k_range=(1, 3))
    dom0 = AO.Domain(base)
    Z = dom0.sample_uniform(40, rng)
    y = np.sin(Z[:, :dom0.E].sum(1)) + 0.1 * rng.standard_normal(40)
    ls = rng.uniform(0.3, 2.0, dom0.d)
    res = []
    for order in (tuple("ABCDEFGH"), tuple("FBHADCGE")):
        sp = small_space(order=order, k_range=(1, 3))
        dom = AO.Domain(sp)
        F = dom.features(Z)                                     # the GP's inputs in this Space's order
        ls_sp = np.concatenate([ls[:dom.E][dom.perm], ls[dom.E:]])  # each element keeps its own lengthscale
        post = AO.Post(F, (y - y.mean()) / y.std(), ls_sp[None], 1.0, 1e-3, 0.0, 0.0, 1.0, 0.0, 1.0, "rbf")
        acq = AO.LogEIPerCost(post, float(y.max()), AO.CostModel(100.0, np.ones(dom.E)), dom)
        v = acq(Z)
        r = AO.optimize(acq, dom, Z[:4], seed=3, cfg=AO.GAConfig(pop=48, gens=25))
        res.append((v, dom.to_design(r["z"]), r["value"]))
    assert np.array_equal(res[0][0], res[1][0])
    assert res[0][2] == res[1][2]
    assert {k: res[0][1][k] for k in sorted(res[0][1])} == {k: res[1][1][k] for k in sorted(res[1][1])}


# ------------------------------------------------------------------------------------------------ real spaces
@pytest.mark.parametrize("key", ["flaime_al", "onr_cu"])
def test_returned_designs_meet_every_limit_exactly(key):
    """On a fitted GP over the real space: the GA's and the polished picks, and the relaxed search's, meet their
    limits in exact arithmetic, and the twin's own Space.check agrees."""
    from twin.opt.gp import Node
    sp = spaces.SPACES[key]
    dom = AO.Domain(sp)
    rng = np.random.default_rng(6)
    Z = dom.sample_uniform(60, rng)
    W = Z[:, :dom.E]
    y = np.exp(-((W[:, 0] - 1.0) ** 2)) + 0.05 * rng.standard_normal(60)
    nd = Node("gp", seed=0)
    nd.fit(dom.features(Z), y)
    post = AO.Post.from_node(nd)
    acq = AO.LogEIPerCost(post, float(y.max()), AO.CostModel(900.0, rng.uniform(1, 30, dom.E)), dom)
    for seed in range(2):
        r = AO.optimize(acq, dom, Z[np.argsort(-y)[:6]], seed=seed, cfg=AO.GAConfig(pop=48, gens=20, polish_top=2))
        for z in [r["z"], r["ga_z"]]:
            assert dom.check_exact(z) == [] and _proposal_check(sp, dom.to_design(z), dom.si_al) == []
            assert dom.k_range[0] <= dom.counts(z)[0] <= dom.k_range[1]
            assert np.all((z[:dom.E] == 0) | (z[:dom.E] >= dom.floor))
        assert r["value"] == float(acq(r["z"][None])[0])          # the value is the returned design's own
    zr, vr, info = AO.relaxed(acq, dom, seed=0, num_restarts=4, raw_samples=256, maxiter=60)
    assert dom.check_exact(zr, relax=True) == []


def test_make_exact_only_fixes_rounding():
    dom = AO.Domain(spaces.AL)
    z = dom.from_design({**{e: 0.0 for e in spaces.AL.elements}, "Mg": 5.0, "Si": 10.0, **{v.name: v.lo
                                                                                       for v in spaces.AL.process}})
    z[dom.ix["Si"]] = np.nextafter(10.0, 11.0)                      # total over 15 by one ulp
    assert dom.check_exact(z)
    ze = dom.make_exact(z)
    assert ze is not None and not dom.check_exact(ze) and abs(ze[dom.ix["Si"]] - 10.0) < 1e-12
    z[dom.ix["Si"]] = 10.5                                          # over by 0.5: not a rounding error
    assert dom.make_exact(z) is None


def test_copper_polytope_keeps_the_rules():
    dom = AO.Domain(spaces.CU)
    rng = np.random.default_rng(8)
    Z = dom.sample_uniform(400, rng)
    for z in Z[:60]:
        lo, hi, fixed, ineq, sides = dom.polytope(z)
        u = dom.to_unit(z)[0]
        assert AO._in_poly(u, lo, hi, ineq)
        R = dom.sample_uniform(30, rng, mask=z[:dom.E] > 0)
        for r in R:                                                 # every point of the piece meets every rule
            if AO._in_poly(dom.to_unit(r)[0], lo, hi, ineq):
                assert dom.feasible(r[None])[0]


# ------------------------------------------------------------------------------------------------ the GP and the cost
def test_post_is_tinygp():
    from twin.opt.gp import Node
    from twin.opt.tinygp import TinyGP
    dom = AO.Domain(spaces.CU)
    rng = np.random.default_rng(9)
    Z = dom.sample_uniform(50, rng)
    F = dom.features(Z)
    nd = Node("gp", seed=0)
    nd.fit(F, rng.random(50))
    g = TinyGP(nd)
    p = AO.Post.from_node(nd)
    U = dom.features(dom.sample_uniform(30, rng))
    (m1, s1), (m2, s2) = g.predict(U), p.predict(U)
    assert np.max(np.abs(m1 - m2)) < 1e-10 and np.max(np.abs(s1 - s2)) < 1e-10
    Xp = U[:3]
    g2, p2 = g.with_rows(Xp, g.predict(Xp)[0]), p.with_rows(Xp, p.predict(Xp)[0])
    assert np.max(np.abs(g2.predict(U)[1] - p2.predict(U)[1])) < 1e-10
    mt, st = p.predict_torch(torch.as_tensor(U))
    assert np.max(np.abs(mt.numpy() - m2)) < 1e-10 and np.max(np.abs(st.numpy() - s2)) < 1e-10


def test_log_ei_matches_ei():
    from scipy.stats import norm
    mu, sd = np.array([0.1, 0.5, 0.9]), np.array([0.2, 0.1, 0.05])
    z = (mu - 0.6) / sd
    ei = (mu - 0.6) * norm.cdf(z) + sd * norm.pdf(z)
    assert np.allclose(np.exp(AO.log_ei(mu, sd, 0.6)), ei, rtol=1e-10)


def test_cost_model_is_cost_new():
    """The line through cost_new's probes is cost_new on uniform designs of both campaigns (a twin's estimate)."""
    from twin import campaign as C
    from twin import supply
    from twin.facility import Facility
    from twin.opt import policies3 as P3
    for key in ("flaime_al", "onr_cu"):
        camp = C.Campaign(C.Spec(key, 1e9, 1, 0), None, supply.Market("calm", 0, 400), Facility("vertical_lab", 0,
                                                                                                24 * 400), 24 * 400)
        pol = P3.GPBO3(key, 0)
        v = dict(estimate=camp.estimate, crucible_cm3=225)
        dom = AO.Domain(pol.space)
        cm = AO.CostModel.from_view(pol, v, dom, np.random.default_rng(0), n_check=40)
        assert cm.err < 1e-12


def test_old_planners_untouched():
    from twin import bench6 as B6
    from twin.opt import gpbo_ga
    from twin.opt import policies3 as P3
    pols = B6.make_policies("gpbo", 0)
    assert type(pols["flaime_al"]) is P3.GPBO3
    new = B6.make_policies("gpbo_ga", 0)
    assert isinstance(new["onr_cu"], gpbo_ga.GPBOGA) and new["onr_cu"].name == "gpbo_ga"
    assert "gpbo_ga" not in {c["policy"] for cfgs in B6.EXPERIMENTS.values() for c in cfgs}
    from twin.opt import net6
    from twin.opt import net_ga
    assert type(B6.make_policies("bofn3", 0)["flaime_al"]) is net6.Net6
    assert type(B6.make_policies("pkgfn3", 0)["onr_cu"]) is net6.PKGFN6
    ga = B6.make_policies("pkgfn3_ga", 0)
    assert isinstance(ga["onr_cu"], net_ga.PKGFN6GA) and ga["onr_cu"].acq == "kg"
    assert isinstance(B6.make_policies("bofn3_ga", 0)["flaime_al"], net_ga.Net6GA)
    assert not {"bofn3_ga", "pkgfn3_ga"} & {c["policy"] for cfgs in B6.EXPERIMENTS.values() for c in cfgs}


def _at_caps(dom, z):
    """z with every cap it can reach filled exactly (members scaled up to the cap), in thirds and sevenths, so that
    the amounts are not on any decimal grid; None if it no longer meets the limits."""
    z = z.copy()
    for row, cap in zip(dom.A, dom.b):
        idx = [i for i in np.where(row != 0)[0] if z[i] > 0]
        s = z[idx].sum()
        if not idx or s <= 0:
            continue
        f = min(cap / s, *(dom.hi[i] / z[i] for i in idx))
        z[idx] = z[idx] * f
    return dom.make_exact(z)


@pytest.mark.parametrize("key", ["flaime_al", "onr_cu"])
def test_to_grid_keeps_every_limit(key):
    """The lab keeps a composition to 0.001 wt% (Campaign.design_id). to_grid puts a design there, and the rounded
    design still meets every limit exactly, at the caps too (where plain rounding would break a sum), and the lab's
    own rounding then leaves it alone."""
    sp = spaces.SPACES[key]
    dom = AO.Domain(sp)
    rng = np.random.default_rng(591)
    Z = dom.sample_uniform(300, rng)
    capped = [c for c in (_at_caps(dom, z) for z in Z) if c is not None]
    assert len(capped) > 100
    broke = 0
    for z in list(Z) + capped:
        assert dom.check_exact(z) == []
        plain = z.copy()
        plain[:dom.E] = [round(float(w), 3) for w in z[:dom.E]]
        broke += bool(dom.check_exact(plain))
        g = dom.to_grid(z)
        assert g is not None and dom.check_exact(g) == [] and _proposal_check(sp, dom.to_design(g), dom.si_al) == []
        assert all(round(float(w), 3) == w for w in g[:dom.E])
        k = int(dom.counts(z)[0])                     # a cap's sum grows by at most half a thousandth a member
        assert np.max(np.abs(g[:dom.E] - z[:dom.E])) <= 0.0005 + 0.001 * math.ceil(0.5 * k) + 1e-12
        assert np.array_equal(g[dom.E:], z[dom.E:])
        assert dom.counts(g)[0] == dom.counts(z)[0]
    assert broke > 0                                  # plain rounding does break limits at the caps


def test_net_ga_pieces():
    """The networks' settings polish finds a box optimum from its trials, and a money-linear function of the
    composition (``_denom`` for a new design) is recovered exactly from its probes."""
    from twin.opt import net_ga
    u = net_ga._box_max(lambda U: -((U - torch.tensor([0.3, 0.8], dtype=U.dtype)) ** 2).sum(-1),
                        np.random.default_rng(0).random((3, 2)))
    assert np.allclose(u, [0.3, 0.8], atol=1e-4)
    dom = AO.Domain(spaces.CU)
    rng = np.random.default_rng(3)
    w = rng.uniform(1, 9, dom.E)
    f = lambda d: 41.0 + sum(w[i] * d[e] for i, e in enumerate(dom.elements))
    lin = net_ga._Linear(f, dom, {v.name: v.lo for v in spaces.CU.process})
    Z = dom.sample_uniform(20, rng)
    assert np.allclose(lin(Z), [f(dom.to_design(z)) for z in Z], rtol=1e-12)


def test_no_design_without_work_stays_pending():
    """gpbo_ga's designs in flight come from the engine's pending work and the planner's queued steps, by design id:
    a design whose powder came out short or whose part was unsound, with nothing left to do and no result, is failed,
    never pending (GP-BO's own inflight_x keeps such a design forever: issue 591)."""
    from twin.opt import gpbo_ga
    pol = gpbo_ga.make("gpbo_ga", "flaime_al", 0)
    pol.todo = [dict(kind="print", lot="L5")]                                   # queued by advance2
    v = dict(pending=[dict(kind="powder", key=("design", "d2"), t=0.0),          # powder running
                      dict(kind="test", key=("build", "B3"), t=0.0)],            # its part in test
             lots={"L1": dict(design="d1", remaining_g=10.0), "L3": dict(design="d3", remaining_g=0.0),
                   "L4": dict(design="d4", remaining_g=0.0), "L5": dict(design="d5", remaining_g=50.0),
                   "L6": dict(design="d6", remaining_g=0.0)},
             builds={"B3": dict(design="d3", lot="L3"), "B4": dict(design="d4", lot="L4"),
                     "B6": dict(design="d6", lot="L6", skip=True)},
             deposits={})
    obs = [("d4", 0.5)]
    inflight, failed = pol.work_state(v, obs)
    assert inflight == ["d2", "d3", "d5"]
    assert failed == ["d1", "d6"]                                               # no work left, no result
    assert not set(failed) & set(inflight) and "d4" not in inflight + failed
    pol.todo = []
    v["pending"] = []                                                           # everything has ended
    inflight, failed = pol.work_state(v, obs)
    assert inflight == [] and failed == ["d1", "d2", "d3", "d5", "d6"]         # d2's powder ended without a lot


def test_new_planners_never_cap_their_gp():
    """Past ``max_n`` rows ``Node.fit`` returns early on every later call; gpbo_ga's GP has no cap, so a new row
    always reaches it."""
    from twin.opt import gpbo_ga
    pol = gpbo_ga.make("gpbo_ga", "flaime_al", 0)
    pol._setup_opt()
    assert pol.node.max_n is None
    rng = np.random.default_rng(0)
    X = rng.random((602, pol.space.dim))
    y = rng.random(602)
    pol.node.fit(X[:601], y[:601])
    n0 = pol.node.n
    pol.node.fit(X, y)
    assert n0 == 601 and pol.node.n == 602


def test_a_decisions_picks_are_not_copies():
    """At a saved decision point of seed 0's automated run (day 247: 46 results, 163 designs in flight, the GP's mean
    above the best result at designs in flight), the old incumbent (the best result alone) lets an exact search pick
    three designs the GP can't tell apart; with the believed means in the incumbent (``KB_BEST``) the picks spread out.
    Alikeness is the GP's own kernel correlation (RBF, its fitted lengthscales) between two picks."""
    import lzma
    import pickle
    from pathlib import Path
    from twin.opt import gpbo_ga
    path = Path(__file__).resolve().parents[2] / "out/twin6/checks/acqopt591/snaps/flaime_al_vertical_gpbo_s0_d0108.pkl.xz"
    if not path.exists():
        pytest.skip("saved decision point not present")
    with lzma.open(path, "rb") as fh:
        snap = pickle.load(fh)
    ls = np.asarray(snap["post"]["ls"], float).reshape(-1)
    assert gpbo_ga.kb_incumbent(0.5, np.array([0.3, 0.7])) == 0.7 and gpbo_ga.kb_incumbent(0.5, np.zeros(0)) == 0.5
    out = {}
    for kb in (False, True):
        pol = gpbo_ga.make("gpbo_ga", "flaime_al", 0)
        pol.GA = dict(pop=48, gens=20, n_seed=12, polish_top=1, polish_rand=1, polish_iter=60)
        pol.KB_BEST = kb
        pol._setup_opt()
        dom = pol.dom
        post = AO.Post.from_state(snap["post"])
        mu_p = post.predict(snap["Xp"])[0]
        post = post.with_rows(snap["Xp"], mu_p)
        cost = AO.CostModel(snap["cost"]["c0"], np.array(snap["cost"]["s"]))
        best_obs = float(np.max(snap["y"]))
        best = gpbo_ga.kb_incumbent(best_obs, mu_p) if kb else best_obs
        U = dom.comp_u_from_features(np.vstack([snap["X"], snap["Xp"]]))
        picks = pol._batch(post, best, cost, snap["seedZ"], U)[0]
        assert len(picks) == 3 and all(dom.check_exact(b["z"]) == [] for b in picks)
        A = np.array([pol.space.encode(dom.to_design(b["z"])) for b in picks])
        out[kb] = max(float(np.exp(-0.5 * np.sum(((A[i] - A[j]) / ls) ** 2))) for i in range(3) for j in range(i + 1, 3))
    assert out[False] > 0.95, out          # copies, to the GP
    assert out[True] < 0.8, out            # spread out


def test_the_decision_log_stacks_generations_of_different_sizes():
    """pymoo can return a smaller population in a generation; the logger pads it rather than stopping the run (a
    logged paired run stopped at day 362 on a plain np.stack)."""
    from twin.opt.gpbo_ga import stack_ragged
    a = stack_ragged([np.ones(4), np.ones(3) * 2, np.ones(4) * 3])
    assert a.shape == (3, 4)
    assert np.isnan(a[1, 3]) and a[1, :3].tolist() == [2, 2, 2] and a[2].tolist() == [3, 3, 3, 3]
    b = stack_ragged([np.zeros((8, 5)), np.zeros((6, 5))])
    assert b.shape == (2, 8, 5) and np.isnan(b[1, 6:]).all() and (b[1, :6] == 0).all()
