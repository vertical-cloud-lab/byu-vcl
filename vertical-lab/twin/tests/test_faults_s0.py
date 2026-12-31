"""PR 606 stage 0's hosted runs found four faults (``out/twin6/checks/pilot606/stage0/faults/faults_s0.md``); each fix
has a test here (fault 4's is the tolerance in ``test_noisefix606.py``). Each runs in seconds; no twin is run.
Everything is simulated.

1. ``pkgfn3_ga`` printed nothing after its start: on round 8's engine a lot it made had a lab id with no open CALPHAD
   result filed under it, and the stream's pool had dropped the result it was chosen by (``net6._Six.sim_of``).
2. The random arms drew from a region without aluminum's mineral-burden cap, which every model-based planner's region
   has (``gpbo_ga.RandomUniform.MBS_CAP``).
3. ``bofn7``'s network sampler raised ``NotPSDError`` on a baseline covariance (``bofn7._chol``): a node's parent column
   was the same on every row and its range was clamped to 1e-6 (``bofn7.NodeFit.FLAT_AS_IS``)."""
import sys
import warnings
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np  # noqa: E402
import pytest  # noqa: E402

from twin import spaces  # noqa: E402
from twin.opt import arms_s0  # noqa: E402
from twin.opt import bo7  # noqa: E402
from twin.opt import gpbo_ga  # noqa: E402

warnings.simplefilter("ignore")


# ================================================================================================== fault 1
def _pkgfn():
    p = arms_s0.make("pkgfn3_ga", "flaime_al", 0)
    assert p.sim_kind == "sim_open"
    return p


def _comp(**kw):
    sp = spaces.SPACES["flaime_al"]
    c = {e: 0.0 for e in sp.elements}
    c.update(kw)
    return c


OUT = dict(kou_K=300.0, liquidus_C=650.0, freezing_range_K=80.0)
STREAM, LAB, OTHER = 1_000_000_001, 18, 19      # a stream design, the lab's design made from it, an unrelated one


def _view(sims, designs, rev=0):
    return dict(sims=sims, designs=designs, sims_rev=rev)


def test_fault1_lab_design_finds_the_result_it_was_chosen_by():
    """Round 8's engine: the planner chose stream design ``STREAM`` by its open result and made powder of it; the lab
    files the lot under its own id ``LAB`` (``a7.ids``, ``a7.lots``) with no result, and the stream later drops
    ``STREAM``'s result. ``sim_of`` must still find it for ``LAB``, from the planner's memory (``admitted``)."""
    p = _pkgfn()
    comp = _comp(Mg=1.245, Ni=0.109)
    v0 = _view([dict(kind="sim_open", design=STREAM, out=OUT, stream=True)], {STREAM: comp})
    f0 = p.sim_of(v0, STREAM)
    assert f0 is not None
    design = dict(comp, superheat_K=250.0, pour_mbar=100.0, amplitude=0.3)
    p.admitted(dict(kind="powder", design=design, runs=2, _did=STREAM))
    v1 = _view([], {LAB: comp}, rev=1)                   # the stream's result is gone; the lab's design has none
    f1 = p.sim_of(v1, LAB)
    assert f1 is not None and np.array_equal(f1, f0)


def test_fault1_chosen_from_cached_features_after_the_stream_dropped_the_result():
    """The review's case (2026-12-31): the planner read ``STREAM``'s result (``sim_of`` cached its features), the
    stream then dropped the result, and the planner chose the design from the cached features and made powder of it.
    ``admitted`` finds no result to remember, so it must remember the features, and the lab's design ``LAB`` must find
    them. Before this the automated check run left one lot unprintable from day 123 on."""
    p = _pkgfn()
    comp = _comp(Mg=0.731, Zr=0.402)
    v0 = _view([dict(kind="sim_open", design=STREAM, out=OUT, stream=True)], {STREAM: comp})
    f0 = p.sim_of(v0, STREAM)                                 # read and cached while the result is in the view
    v1 = _view([], {STREAM: comp}, rev=1)                     # the stream drops the result; the design is still held
    assert np.array_equal(p.sim_of(v1, STREAM), f0)           # chosen from the cached features
    design = dict(comp, superheat_K=250.0, pour_mbar=100.0, amplitude=0.3)
    p.admitted(dict(kind="powder", design=design, runs=2, _did=STREAM))
    assert "_sim_mem" not in p.__dict__                       # no result was left to remember
    f1 = p.sim_of(_view([], {LAB: comp}, rev=2), LAB)
    assert f1 is not None and np.array_equal(f1, f0)
    q = _pkgfn()                                              # another composition is not found
    q.sim_of(v0, STREAM)
    q.sim_of(v1, STREAM)
    q.admitted(dict(kind="powder", design=design, runs=2, _did=STREAM))
    assert q.sim_of(_view([], {LAB: _comp(Mg=0.732, Zr=0.402)}, rev=2), LAB) is None


def test_fault1_without_the_fix_nothing_is_found():
    """The same view to a planner that never chose the design (the fault as it was): no result, so no print."""
    p = _pkgfn()
    comp = _comp(Mg=1.245, Ni=0.109)
    p.sim_of(_view([dict(kind="sim_open", design=STREAM, out=OUT, stream=True)], {STREAM: comp}), STREAM)
    assert p.sim_of(_view([], {LAB: comp}, rev=1), LAB) is None


def test_fault1_same_composition_in_the_view_and_other_compositions_not():
    """A result in the view for the same composition (another id, e.g. other settings) is found; a different
    composition, even one step of the 0.001 wt% grid away, is not."""
    p = _pkgfn()
    comp = _comp(Ni=0.438, Sn=0.09)
    v = _view([dict(kind="sim_open", design=OTHER, out=OUT)], {OTHER: comp, LAB: dict(comp)})
    assert p.sim_of(v, LAB) is not None
    q = _pkgfn()
    v2 = _view([dict(kind="sim_open", design=OTHER, out=OUT)], {OTHER: comp, LAB: _comp(Ni=0.439, Sn=0.09)})
    assert q.sim_of(v2, LAB) is None


def test_fault1_round6_ids_unchanged():
    """With round 6's ids (a design keyed by composition, so the lot has the pool design's id) the id lookup finds it
    and the fallbacks are never reached: the same features as before the fix."""
    p = _pkgfn()
    comp = _comp(Zr=0.81, Li=1.085)
    v = _view([dict(kind="sim_open", design=STREAM, out=OUT, stream=True)], {STREAM: comp})
    f = p.sim_of(v, STREAM)
    assert np.allclose(f, [min(1.3 * OUT["kou_K"] / 500, 2), (OUT["liquidus_C"] - 600) / 300])
    assert "_six_comp" not in p.__dict__ and "_sim_mem" not in p.__dict__ and "_sf_mem" not in p.__dict__


# ================================================================================================== fault 2
def _planner(name, key):
    p = gpbo_ga.make(name, key, 0) if name == "random_uniform" else bo7.make(name, key, 0)
    p._setup_opt()
    return p


@pytest.mark.parametrize("name", ["random_uniform", "random_filtered"])
def test_fault2_random_arms_search_the_planners_region(name):
    """Aluminum: the random arms' region is the model-based planners' (``arms_s0.planner_domain``: the same caps,
    the mineral-burden one included), and every draw is under the cap."""
    p = _planner(name, "flaime_al")
    ref = arms_s0.planner_domain("flaime_al")
    assert list(p.dom.cap_labels) == list(ref.cap_labels)
    assert np.array_equal(p.dom.A, ref.A) and np.array_equal(p.dom.b, ref.b)
    row = bo7.mbs_row(p.dom)
    Z = np.array([p.dom.from_design(d) for d in p._uniform(512, 11)])
    assert ((Z[:, :p.dom.E] * row).sum(1) <= bo7.AL_MBS_MAX + bo7.AL_MBS_TOL).all()


@pytest.mark.parametrize("name", ["random_uniform", "random_filtered"])
def test_fault2_copper_and_the_switch(name, monkeypatch):
    """Copper's region is unchanged (its liquidus cap, as before), and ``MBS_CAP = False`` gives the region the stage-0
    and pilot rows were drawn from (no mineral-burden cap), where about 4 in 10 uniform draws are over it."""
    cu = _planner(name, "onr_cu")
    assert not any(lab.startswith("MBS") for lab in cu.dom.cap_labels)
    monkeypatch.setattr(gpbo_ga.RandomUniform, "MBS_CAP", False)
    old = _planner(name, "flaime_al")
    assert not any(lab.startswith("MBS") for lab in old.dom.cap_labels)
    row = bo7.mbs_row(old.dom)
    Z = np.array([old.dom.from_design(d) for d in old._uniform(512, 11)])
    share = float(((Z[:, :old.dom.E] * row).sum(1) > bo7.AL_MBS_MAX).mean())
    assert 0.2 < share < 0.6


def test_fault2_a_resumed_planner_keeps_its_region():
    """The cap is added at a planner's first setup only: a planner whose region exists (one carried on from an older
    checkpoint) keeps it."""
    p = gpbo_ga.make("random_uniform", "flaime_al", 0)
    gpbo_ga.RandomUniform.MBS_CAP, keep = False, gpbo_ga.RandomUniform.MBS_CAP
    try:
        p._setup_opt()
    finally:
        gpbo_ga.RandomUniform.MBS_CAP = keep
    n = len(p.dom.cap_labels)
    p._setup_opt()
    assert len(p.dom.cap_labels) == n


# ================================================================================================== fault 3
def _flat_node(seed=0, n=40, nu=4, Q=18, S=64):
    """A node like ``ys`` at day 322 of ``conventional_bofn7_pn_s2``: its ``log_crack`` parent is the gauge's floor,
    log(0.01), on every row, and the baseline's sampled crack values lie well away from it. Each design appears twice,
    as a design can in a baseline. Returns the fit and the baseline's posterior covariance, as ``_build_cache`` takes
    it."""
    import torch
    from twin.opt import bofn7 as BF
    g = np.random.default_rng(seed)
    U, por, crack = g.random((n, nu)), g.normal(-3.0, 1.5, n), np.full(n, np.log(0.01))
    X = torch.tensor(np.column_stack([U, por, crack]))
    Y = torch.tensor((U @ g.random(nu) + 0.2 * por + 0.05 * g.normal(size=n))[:, None])
    f = BF.NodeFit("ys", nu, seed=seed)
    f.update(X, Y)
    part = BF._GPPart(f.model)
    Zu = torch.tensor(g.random((Q // 2, nu))).repeat(2, 1).expand(S, Q, nu)
    Zp = torch.tensor(g.normal(-3.0, 1.5, (Q // 2, 1))).repeat(2, 1).expand(S, Q, 1)
    Zc = torch.tensor(g.uniform(-7.6, 2.27, (S, Q // 2, 1))).repeat(1, 2, 1)
    _, cov = part.mean_cov(part.scaled(torch.cat([Zu, Zp, Zc], -1)))
    return f, cov


def test_fault3_a_constant_parent_column_is_left_unnormalized():
    import torch
    from twin.opt import bofn7 as BF
    f = BF.NodeFit("ys", 2)
    X = torch.tensor([[0.1, 0.9, -3.0, np.log(0.01)], [0.5, 0.2, -1.0, np.log(0.01)], [0.7, 0.4, -2.0, np.log(0.01)]],
                     dtype=torch.double)
    b = f._bounds(X)
    assert b[:, :2].tolist() == [[0.0, 0.0], [1.0, 1.0]]                  # the unit columns, as before
    assert b[:, 2].tolist() == pytest.approx([-3.2, -0.8])               # a parent with a range: widened by a tenth
    assert b[:, 3].tolist() == [0.0, 1.0]                                # the constant one: BoTorch's [0, 1]


def test_fault3_the_baseline_covariance_factors(monkeypatch):
    import torch
    from linear_operator.utils.errors import NotPSDError
    from twin.opt import bofn7 as BF
    for seed in range(2):
        f, cov = _flat_node(seed)
        assert float(f.bounds[1, -1] - f.bounds[0, -1]) == 1.0
        assert torch.linalg.eigvalsh(cov).min().item() > -1e-10
        BF._chol(cov)                                                     # no NotPSDError
    # the old rule (range clamped to 1e-6) on the same node, with stage 0's uncentered distances: the constant column
    # is stretched by more than 1e6, so the baseline's crack values land millions of lengthscales from the rows and
    # from each other, where |a|^2 + |b|^2 - 2 a.b keeps none of a near pair's digits. That is the cause, and it is
    # checked on any CPU. Whether the lost digits made this covariance indefinite depended on the CPU's kernels
    # (2026-12-31): on stage 0's hosted runners its smallest eigenvalue was below -0.01 and ``_chol`` raised; on an
    # Intel Xeon Platinum 8573C, with the same libraries, round-off happened to cancel (-7e-16). So the failure is
    # checked where it occurs, and the stretch everywhere.
    monkeypatch.setattr(BF.NodeFit, "FLAT_AS_IS", False)
    monkeypatch.setattr(BF, "CENTERED", False)
    f, cov = _flat_node(0)
    assert float(f.bounds[1, -1] - f.bounds[0, -1]) < 1e-6
    part = BF._GPPart(f.model)
    zc = torch.tensor([[0.5] * 5 + [-7.6]], dtype=torch.double)
    assert part.scaled(zc)[0, -1].abs().item() > 1e5                     # millions of lengthscales away
    if torch.linalg.eigvalsh(cov).min().item() < -1e-2:                  # the fault as stage 0's runner showed it
        with pytest.raises(NotPSDError):
            BF._chol(cov)
