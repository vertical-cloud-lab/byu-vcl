"""PR 606 stage 0's hosted runs found four faults (``out/twin6/checks/pilot606/stage0/faults/faults_s0.md``); each fix
has a test here (fault 4's is the tolerance in ``test_noisefix606.py``). Each runs in seconds; no twin is run.
Everything is simulated.

1. ``pkgfn3_ga`` printed nothing after its start: on round 8's engine a lot it made had a lab id with no open CALPHAD
   result filed under it, and the stream's pool had dropped the result it was chosen by (``net6._Six.sim_of``).
2. The random arms drew from a region without aluminum's mineral-burden cap, which every model-based planner's region
   has (``gpbo_ga.RandomUniform.MBS_CAP``).
3. ``bofn7``'s network sampler raised ``NotPSDError`` on a baseline covariance (``bofn7._chol``)."""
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
    assert "_six_comp" not in p.__dict__ and "_sim_mem" not in p.__dict__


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
