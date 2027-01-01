"""PR 606 stage 0: the new arms, the sealed view and the CALPHAD screen switch (``twin/opt/arms_s0.py``), and the
funnel's proxy, no longer the truth's exact coefficients (``twin/policies.py``: ``proxy_factors``, ``mis_proxy``; since
decision 10 that version is the labeled upper bound ``*_knowstruth``, and ``tiered`` and ``pkgfn3_ga`` rank by a proxy
fitted to the start data, tested in ``test_proxy_s0.py``). Each test runs in
seconds; no twin is run. Run this file in its own process: ``install`` patches the engine for the rest of it.
Everything is simulated."""
import pickle
import sys
import warnings
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np  # noqa: E402
import pytest  # noqa: E402

from twin import policies as P1  # noqa: E402
from twin import spaces  # noqa: E402
from twin import truth_al, truth_cu  # noqa: E402
from twin.opt import acqopt as AO  # noqa: E402
from twin.opt import arms_s0  # noqa: E402
from twin.opt import calphad7  # noqa: E402

warnings.simplefilter("ignore")
KEYS = ("flaime_al", "onr_cu")
TRUTH = {"flaime_al": truth_al.AlTruth, "onr_cu": truth_cu.CuTruth}


def _comps(key, n, seed=3):
    sp = spaces.SPACES[key]
    return [sp.composition(d) for d in sp.sample(n, seed=seed)]


@pytest.fixture(autouse=True)
def _pilot_screen():
    arms_s0.set_screen("pilot")
    yield
    arms_s0.set_screen("pilot")


# ------------------------------------------------------------------------------------------------- the proxy
@pytest.mark.parametrize("key", KEYS)
def test_fixed_proxy_is_tiered_mis(key):
    """``tiered_knowstruth`` (stage 0's ``tiered`` before decision 10, kept as the labeled upper bound "knows the truth
    on average") ranks by round 2's ``tiered_mis`` proxy: the same factors, the same numbers. Stage 0's ``tiered`` now
    ranks by the proxy fitted to the start data (``test_proxy_s0.py``)."""
    rng = np.random.default_rng(0)
    for seed in range(4):
        m = P1.TieredMis(key, seed)
        assert P1.proxy_factors(seed) == m.f
        p = arms_s0.make("tiered_knowstruth", key, seed).inner
        assert p.proxy_f == m.f
        old = P1.Tiered(key, seed)
        moved = could = 0
        for c in _comps(key, 20, seed):
            out = dict(beta_900=float(rng.random() * 0.3))
            assert p.proxy(c, out) == m.proxy(c, out)
            moved += p.proxy(c, out) != old.proxy(c, out)
            could += key == "flaime_al" or any(c.get(e, 0) > 0 for e in ("Al", "Ni", "Mn"))   # copper's terms
        assert moved == could > 0


def test_old_proxy_unchanged():
    """Without factors the engine's proxy is the old one, the truth's own coefficients (reachable as
    ``tiered_truthproxy``)."""
    cu = P1.Tiered("onr_cu", 0)
    c = dict(Cu=80.0, Al=6.0, Ni=10.0, Mn=2.0, Fe=2.0)
    assert cu.proxy(c, dict(beta_900=0.1)) == pytest.approx(14 * 6 + 2.6 * 10 + 6 * 2 - 3 * 10 - 200 * 0.1)
    al = P1.Tiered("flaime_al", 0)
    c = dict(Al=93.0, Mg=4.0, Mn=0.6, Zr=0.4, Sc=0.0)
    from twin import usgs
    want = 18 * 4.0 ** 0.75 + 32 * 0.6 ** 0.75 + 15 * 0.4 ** 0.75 + 120 * 0.4 ** 0.5 \
        - 3000 * usgs.mineral_burden(c)["cmdri_log"]
    assert al.proxy(c, {}) == pytest.approx(want)
    assert arms_s0.make("tiered_truthproxy", "onr_cu", 0).inner.proxy_f is None


@pytest.mark.parametrize("key", KEYS)
def test_tiered_screens_the_same_designs(key):
    """The fix moves only the ranking: the stage-0 and old funnels screen the same 256 designs."""
    a = arms_s0.make("tiered", key, 5)
    b = arms_s0.make("tiered_truthproxy", key, 5)
    assert (a.name, b.name) == ("tiered", "tiered_truthproxy")
    assert int(a.inner.rng.integers(1 << 30)) == int(b.inner.rng.integers(1 << 30))


# ------------------------------------------------------------------------------------------------- the open node
@pytest.mark.parametrize("key", KEYS)
def test_open_node_is_sim_open(key):
    """The planner's own node (``OpenNode``, the key and seed alone) returns the engine's ``sim_open`` numbers."""
    calphad7.install()
    t = TRUTH[key](3)
    node = arms_s0.OpenNode(key, 3)
    assert set(vars(node)) == {"key", "seed"}
    gates = ("kou_K", "liquidus_C") if key == "flaime_al" else ("liquidus_C", "freezing_range_K", "beta_900")
    for c in _comps(key, 40):
        s, o = t.sim_open(c), node(c)
        assert set(gates) <= set(s) & set(o)
        for k in set(s) & set(o):
            assert o[k] == pytest.approx(s[k], rel=1e-12, abs=1e-12), k


def test_open_cu_free_is_open_cu():
    calphad7.install()
    for seed in (0, 6):
        t = truth_cu.CuTruth(seed)
        for c in _comps("onr_cu", 25, seed):
            a, b = calphad7.open_cu_free(seed, c), calphad7.open_cu(t, c)
            assert a.keys() == b.keys()
            for k in a:
                assert a[k] == pytest.approx(b[k], rel=1e-12, abs=1e-12), k


# ------------------------------------------------------------------------------------------------- the screen
def test_screen_switch_patches_and_restores():
    pilot_al, pilot_cu, pilot_cap = truth_al.AlTruth.sim_open, truth_cu.CuTruth.sim_open, AO.cu_liquidus_open
    assert calphad7.SCREEN is None and "screen" not in (calphad7.installed() or "")
    c_al, c_cu = _comps("flaime_al", 1)[0], _comps("onr_cu", 1)[0]
    arms_s0.set_screen("right")
    assert truth_al.AlTruth(0).sim_open(c_al)["kou_K"] == pytest.approx(arms_s0.true_gates("flaime_al", c_al)["kou_K"])
    want = arms_s0.true_gates("onr_cu", c_cu)["beta_900"]
    assert truth_cu.CuTruth(0).sim_open(c_cu)["beta_900"] == pytest.approx(want)
    assert AO.cu_liquidus_open is arms_s0._cu_liquidus_right
    assert calphad7.installed().endswith(f"screen right ({arms_s0.VERSION})")
    arms_s0.set_screen("wrong")
    assert AO.cu_liquidus_open is pilot_cap                   # the liquidus stays the pilot's under ``wrong``
    assert "screen wrong (arms_s0-2)" in calphad7.installed()
    arms_s0.set_screen("wrong_extreme")
    assert AO.cu_liquidus_open is pilot_cap and "screen wrong_extreme" in calphad7.installed()
    arms_s0.set_screen("pilot")
    now = (truth_al.AlTruth.sim_open, truth_cu.CuTruth.sim_open, AO.cu_liquidus_open)
    assert now == (pilot_al, pilot_cu, pilot_cap)
    assert calphad7.SCREEN is None
    with pytest.raises(ValueError):
        arms_s0.set_screen("halfway")


@pytest.mark.parametrize("key", KEYS)
def test_wrong_screen_scales_the_open_nodes_error(key):
    """``wrong`` (decision 10): the truth's crack-gate quantities plus ``WRONG[key]`` times the pilot's node's error in
    them, clipped to their ranges; the liquidus is the pilot's; with a factor of 1 it is the pilot's node."""
    c = arms_s0.WRONG[key]
    assert c == {"flaime_al": 2.71, "onr_cu": 15.0}[key]                 # stage0/arms/wrong_s0.md
    moved = 0
    for seed in (0, 5):
        for comp in _comps(key, 30, seed):
            t, p = arms_s0.true_gates(key, comp), arms_s0.pilot_node(key, seed, comp)
            w = arms_s0.screened(key, seed, comp, "wrong")
            assert w["liquidus_C"] == p["liquidus_C"]
            one = arms_s0.wrong_gates(key, seed, comp, factor=1.0)
            if key == "flaime_al":
                assert w["kou_K"] == pytest.approx(max(t["kou_K"] + c * (p["kou_K"] - t["kou_K"]), 0.0), abs=1e-9)
                assert one["kou_K"] == pytest.approx(max(p["kou_K"], 0.0), abs=1e-9)
                moved += abs(w["kou_K"] - p["kou_K"]) > 1e-6
            else:
                f = max(t["freezing_range_K"] + c * (p["freezing_range_K"] - t["freezing_range_K"]), 0.0)
                b = float(np.clip(t["beta_900"] + c * (p["beta_900"] - t["beta_900"]), 0.0, 1.0))
                assert w["freezing_range_K"] == pytest.approx(f, abs=1e-9)
                assert w["beta_900"] == pytest.approx(b, abs=1e-12)
                assert w["solidus_C"] == pytest.approx(w["liquidus_C"] - f, abs=1e-9)
                assert one["freezing_range_K"] == pytest.approx(max(p["freezing_range_K"], 0.0), abs=1e-9)
                moved += abs(w["freezing_range_K"] - p["freezing_range_K"]) > 1e-6
    assert moved > 0


@pytest.mark.parametrize("key", KEYS)
def test_wrong_extreme_screen_inverts_the_crack_gate(key):
    """``wrong_extreme`` (stage 0's ``wrong`` before decision 10) fails every composition the truth's crack gate
    passes, and passes every one it fails."""
    gate = (lambda o: 1.3 * o["kou_K"] < 250) if key == "flaime_al" else \
        (lambda o: o["freezing_range_K"] < 110 and o["beta_900"] < 0.3)
    n_ok = 0
    for c in _comps(key, 60):
        right, wrong = arms_s0.screened(key, 0, c, "right"), arms_s0.screened(key, 0, c, "wrong_extreme")
        if key == "flaime_al":
            assert gate(right) != gate(wrong) or abs(1.3 * right["kou_K"] - 250) < 1e-9
        elif gate(right):
            assert not gate(wrong)
        n_ok += gate(right)
    assert n_ok > 0


def test_right_cap_is_the_truth_liquidus():
    from twin import thermo
    dom = AO.Domain(spaces.SPACES["onr_cu"])
    Z = dom.sample_uniform(12, np.random.default_rng(1))
    arms_s0.set_screen("right")
    tl = AO.cu_liquidus_open(dom, Z)
    true = [thermo.CuThermo("truth").run({e: round(float(z[dom.ix[e]]), 3) for e in dom.elements
                                          if z[dom.ix[e]] > 0})["liquidus_C"] for z in Z]
    assert np.allclose(tl, true, atol=0.5)


# ------------------------------------------------------------------------------------------------- the arms
def test_expert_holds_its_own_node():
    """Round 6g bound the expert to the truth's own method; stage 0's ignores it and keeps a node of its own."""
    from twin.opt import expert6
    a = arms_s0.make("expert", "flaime_al", 0)
    assert isinstance(a, expert6.AsyncExpert) and isinstance(a.inner, expert6.Expert)
    p = a.inner
    t = truth_al.AlTruth(0)
    p.bind("window", t.sim_open)
    assert p._bound and p.window == "window" and isinstance(p.calphad, arms_s0.OpenNode)
    c = _comps("flaime_al", 1)[0]
    assert p.calphad(c)["kou_K"] == pytest.approx(t.sim_open(c)["kou_K"])


def test_bofn7_noreuse():
    from twin.opt import bofn7
    p = arms_s0.make("bofn7_noreuse", "onr_cu", 0)
    assert isinstance(p, bofn7.BOFN7) and p.name == "bofn7_noreuse" and p.REUSE is False
    assert bofn7.BOFN7.REUSE is True


def test_pkgfn3_ga_proxy():
    p = arms_s0.make("pkgfn3_ga_knowstruth", "flaime_al", 2)
    assert p.proxy_f == P1.proxy_factors(2) and p.name == "pkgfn3_ga_knowstruth"
    f = arms_s0.make("pkgfn3_ga", "flaime_al", 2)                  # decision 10: the fitted proxy
    assert getattr(f, "proxy_f", None) is None and f.proxy_fit is not None and f.name == "pkgfn3_ga"
    q = arms_s0.make("pkgfn3_ga_truthproxy", "flaime_al", 2)
    assert getattr(q, "proxy_f", None) is None and q.name == "pkgfn3_ga_truthproxy"


def test_install_registers_once():
    from twin import bench6
    from twin import round6c as R6C
    from twin.opt.expert6 import Expert
    arms_s0.install("pilot")
    f = bench6.make_policies
    arms_s0.install("pilot")
    assert bench6.make_policies is f and R6C.Twin6c._s0_expert
    pols = bench6.make_policies("tiered", 0)
    assert all(p.inner.proxy_f is None and p.inner.proxy_fit.seed == 0 for p in pols.values())
    pols = bench6.make_policies("tiered_knowstruth", 0)
    assert all(p.inner.proxy_f == P1.proxy_factors(0) for p in pols.values())
    pols = bench6.make_policies("expert", 0)
    assert all(isinstance(p.inner, Expert) and type(p.inner).__name__ == "ExpertS0" for p in pols.values())
    pols = bench6.make_policies("random_uniform", 0)
    assert all(not isinstance(p, arms_s0.LabCall) for p in pols.values())


# ------------------------------------------------------------------------------------------------- the view, sealed
def test_sealed_view():
    """The view's prices and loads are the campaign's, through a token: no planner can reach the campaign, and a run
    restored from a snapshot (a new process, an empty registry) finds its campaign again at its next view."""
    from twin import oracle
    from twin.tests.test_no_truth import Scan
    arms_s0.install("pilot")
    c = oracle._camp("flaime_al", 0)
    v = c.view(0.0)
    est, load = v["estimate"], v["load"]
    assert isinstance(est, arms_s0.LabCall) and isinstance(load, arms_s0.LabCall)
    a = dict(kind="test")
    assert est(a) == type(c).estimate(c, a)
    assert load("atomizer", 0.0, 72.0) == type(c).load(c, "atomizer", 0.0, 72.0)
    assert not Scan().walk(v, "view").hits
    from twin import ckpt6
    est2 = pickle.loads(ckpt6.dumps(est))
    tok = c._s0_lab
    c2 = pickle.loads(ckpt6.dumps(c))                     # as the checkpoint saves a twin (cloudpickle)
    del arms_s0._LABS[tok]
    with pytest.raises(KeyError):
        est2(a)
    c2.view(0.0)
    assert arms_s0._LABS[tok] is c2 and est2(a) == est(a)


# ------------------------------------------------------------------------------------------------- the limits
@pytest.mark.parametrize("key", KEYS)
def test_outside_domain(key):
    dom = arms_s0.planner_domain(key)
    Z = dom.sample_uniform(5, np.random.default_rng(4))
    designs = [dom.to_design(z) for z in Z]
    assert arms_s0.outside_domain(key, designs) == [[]] * 5
    d = dict(designs[0])
    e = dom.elements[0]
    d[e] = float(dom.hi[0]) + 1.0
    bad = arms_s0.outside_domain(key, [d])[0]
    assert any(m.startswith(f"{e} outside") for m in bad)


def test_tiered_and_expert_keep_inside_the_limits():
    """Stage 0's funnel and expert make only compositions inside the planners' search limits (plan606.md section 5);
    the old funnel's screen passes some outside them (aluminum below 85 wt% Al)."""
    al = dict(Al=80.0, Si=9.2, Zn=5.8, Cr=0.07, Mn=0.1)            # Al-Si-Zn below the 85 wt% balance
    assert not arms_s0.inside("flaime_al", al)
    old = arms_s0.make("tiered_truthproxy", "flaime_al", 0).inner
    new = arms_s0.make("tiered", "flaime_al", 0).inner
    out = arms_s0.screened("flaime_al", 0, al)
    assert old.passes(out, al) and not new.passes(out, al)
    ok = dict(Al=90.0, Si=9.65, Mg=0.35)
    assert arms_s0.inside("flaime_al", ok)
    assert new.passes(arms_s0.screened("flaime_al", 0, ok), ok) == old.passes(arms_s0.screened("flaime_al", 0, ok), ok)
    e = arms_s0.make("expert", "flaime_al", 0).inner
    e.bind(None)
    assert not e._ok({x: (1.0 if x == "Zr" else 0.0) for x in e.space.elements})         # one element: k < 2


def test_stage0_planners_checkpoint_by_reference():
    """A checkpoint (cloudpickle) saves stage 0's planner classes by reference: a restored run gets this module's."""
    from twin import ckpt6
    for name in ("tiered", "tiered_knowstruth", "expert", "bofn7_noreuse", "pkgfn3_ga"):
        p = arms_s0.make(name, "onr_cu", 1)
        q = pickle.loads(ckpt6.dumps(p))
        assert type(getattr(q, "inner", q)) is type(getattr(p, "inner", p))
        assert getattr(arms_s0, type(getattr(q, "inner", q)).__name__) is type(getattr(q, "inner", q))


def test_half_screen():
    """``half`` is the truth's crack-gate quantities times ``HALF`` (a node that overstates cracking), the liquidus the
    pilot's, so copper's cap is the pilot's."""
    for key in KEYS:
        f = arms_s0.HALF[key]
        assert f is not None and f > 1
        for c in _comps(key, 10):
            h, t, p = (arms_s0.screened(key, 0, c, s) for s in ("half", "right", "pilot"))
            assert h["liquidus_C"] == p["liquidus_C"]
            if key == "flaime_al":
                assert h["kou_K"] == pytest.approx(f * t["kou_K"])
            else:
                assert h["freezing_range_K"] == pytest.approx(f * t["freezing_range_K"])
                assert h["beta_900"] == pytest.approx(min(f * t["beta_900"], 1.0))
    arms_s0.set_screen("half")
    assert "screen half" in calphad7.installed()
    assert AO.cu_liquidus_open is AO._cu_liquidus_open_s0


def test_sealed_lazy_design_maps():
    """Round 6's lazy design maps (``v["designs"]``, ``v["design_inputs"]``) hold the campaign's token, not the
    campaign; a dropped design is still rebuilt, and a restored campaign is registered at once."""
    from twin import ckpt6, supply
    from twin import campaign as C
    from twin import round6 as R6
    from twin.facility import Facility
    from twin.tests.test_no_truth import Scan
    arms_s0.install("pilot")
    c = R6.Campaign6(C.Spec("flaime_al", 1e9, 1, 0), None, supply.Market("calm", 0, 400),
                     Facility("vertical_lab", 0, 24 * 400), 24 * 400)
    v = c.view(0.0)
    for m in (v["designs"], v["design_inputs"]):
        assert isinstance(m, R6._Lazy) and m._camp is None and m._tok == c._s0_lab
    assert not Scan().walk(v, "view").hits
    with pytest.raises(KeyError):
        v["designs"][10 ** 9]                          # not a design the stream made: the rebuild finds nothing
    tok = c._s0_lab
    del arms_s0._LABS[tok]
    c2 = pickle.loads(ckpt6.dumps(c))
    assert arms_s0._LABS[tok] is c2 and c2._vd._tok == tok


def test_observed_reads_the_nine_cubes_when_fixed():
    """Review 2, finding 8: a planner whose noise mode is "fixed" judges a build crack-free on its nine-cube mean (as
    the lab's pass does), "pilot" on the bars cube alone. One build: the bars cube reads 0.0 cracks per mm^2, the
    other eight 0.2 (mean 0.178, above the 0.05 rule)."""
    from twin.opt import noisefix606 as NF
    from twin.opt import policies2 as P2
    comp = {"Al": 96.0, "Mg": 4.0}
    cubes = [dict(rel_density=0.998, crack_density=0.0 if i == 0 else 0.2) for i in range(9)]
    v = dict(tests=[dict(build="b1", design="d1", measured=dict(ys_MPa=300.0, el_pct=10.0))],
             builds=dict(b1=dict(measured=cubes, bars_at=0)), designs=dict(d1=comp))
    assert NF.nine_cubes(v["builds"]["b1"])["mean"] > 0.05
    got = {}
    for mode in ("pilot", "fixed"):
        obj = P2.Base2.__new__(P2.Base2)
        obj.al, obj.noise_mode = True, mode
        got[mode] = P2.Base2.observed(obj, v)[0][1]
    ok = P1.al_obs_utility(300.0, 10.0, comp, 0.998, True)
    bad = P1.al_obs_utility(300.0, 10.0, comp, 0.998, False)
    assert ok != bad
    assert got["pilot"] == ok and got["fixed"] == bad
