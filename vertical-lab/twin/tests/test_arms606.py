"""PR 606: round 8's two ablation variants as planners (``twin/opt/arms606.py``) and the confirmation step every arm
shares (``twin/confirm606.py``). Each test runs in seconds; no twin is run. Everything is simulated."""
import math
import sys
import warnings
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np  # noqa: E402
import pytest  # noqa: E402

from twin import confirm606 as CF  # noqa: E402
from twin import spaces  # noqa: E402
from twin.opt import acqopt as AO  # noqa: E402
from twin.opt import arms606 as A6  # noqa: E402
from twin.opt import bo7  # noqa: E402
from twin.opt import policies3 as P3  # noqa: E402
from twin.tests.test_round7 import _al_view  # noqa: E402
from twin.tests.test_round8 import _cu_view  # noqa: E402

warnings.simplefilter("ignore")
SMALL_GA = dict(pop=16, gens=3, n_seed=4, polish_top=0, polish_rand=0, polish_iter=5)


def _small(name, key="flaime_al"):
    pol = A6.make(name, key, 0) if name in A6.POLICIES else bo7.make(name, key, 0)
    pol.GA = dict(SMALL_GA)
    pol.init = []
    return pol


def _score_view():
    """Round 7's view with a fourth build: sound, below the density bar, its test not back (a zero row), and a fifth
    that met the bar with its test still to come (left out)."""
    v = _al_view()
    params = dict(v["builds"][201]["measured"][0]["params"])
    v["builds"][301] = dict(design=1, lot=101, bars_at=0, _asked=True,
                            measured=[dict(rel_density=0.990, crack_density=0.0, params=params)])
    v["builds"][302] = dict(design=2, lot=102, bars_at=0, _asked=True,
                            measured=[dict(rel_density=0.998, crack_density=0.0, params=params)])
    return v


def test_score_rows_are_round8s_score_rows():
    """Variant (c)'s rows, as round 8's ablation built them: a tested build at its measured utility, an untested one
    past the density bar or the crack rule at 0, an untested one that met both (its test to come) left out; one row
    a build, in ``data_al``'s order."""
    v = _score_view()
    dom = AO.Domain(spaces.AL)
    D = bo7.data_al(None, v, dom)
    X, Y, n = A6.score_rows(D, v, True)
    assert n["tested"] == 3 and n["zero_untested"] == 2 and n["left_out"] == 1
    assert len(Y) == 5 and sorted(Y[:3].tolist()) == sorted(D.obs)
    assert Y[3] == 0.0 and Y[4] == 0.0                    # the gate miss (0.95) and the build below the bar (0.990)
    assert np.allclose(X, np.array(D.q["log_por"][0])[[0, 1, 2, 3, 4]])


def test_score_rows_copper():
    """Copper: one row a measured deposit block (``data_cu``'s porosity rows); a tested large deposit's block at its
    measured utility, in order, an untested block past the bar at 0, the rest left out."""
    v = _cu_view()
    D = bo7.data_cu(None, v, AO.Domain(spaces.CU))
    X, Y, n = A6.score_rows(D, v, False)
    assert n["tested"] == len(D.obs) > 0
    assert n["tested"] + n["zero_untested"] + n["left_out"] == len(D.q["log_por"][0])
    tested = [y for y, x in zip(Y, X) if any(np.allclose(x, b) for b in D.base)]
    assert sorted(tested) == sorted(D.obs)
    assert all(y == 0.0 for y in Y if y not in D.obs)


def _capture_acq(monkeypatch):
    built = []
    orig = bo7.Acq

    class Spy(orig):
        def __init__(self, *a, **kw):
            super().__init__(*a, **kw)
            built.append((self, kw))

    monkeypatch.setattr(bo7, "Acq", Spy)
    return built


def test_gpbo7_score_decides_on_one_model_of_the_score(monkeypatch):
    """``gpbo7_score``: one SingleTaskGP of the score (no quantity model is fitted), the acquisition qLogNEI on that
    output with no outcome constraints, the same baseline, made classifier and cost line."""
    built = _capture_acq(monkeypatch)
    pol = _small("gpbo7_score")
    v = _score_view()
    acts = pol.propose(v, 3)
    assert [a for a in acts if a.get("kind") == "powder"]
    assert list(pol.fits) == [bo7.SCORE] and pol.fits[bo7.SCORE].model is not None
    assert pol.counts["score_rows"] == 5
    acq, kw = built[0]
    from botorch.acquisition.logei import qLogNoisyExpectedImprovement
    assert isinstance(acq.acqf, qLogNoisyExpectedImprovement) and acq.cons == [] and acq.use_made
    assert acq.n_base == 3 and len(pol.last_decision["picks"][0]["mu"]) == 1
    assert not kw.get("incumbent")


def test_gpbo7_ei_is_qlogei_at_the_best_observed(monkeypatch):
    """``gpbo7_ei``: BoTorch's qLogExpectedImprovement at the best measured utility, with gpbo7's quantity models,
    constraints, designs in flight and made classifier."""
    built = _capture_acq(monkeypatch)
    pol = _small("gpbo7_ei")
    v = _al_view()
    pol.propose(v, 3)
    D = bo7.data_al(None, v, pol.dom)
    acq, kw = built[0]
    from botorch.acquisition.logei import qLogExpectedImprovement
    assert isinstance(acq.acqf, qLogExpectedImprovement)
    assert kw["incumbent"] == "best_f" and kw["best_f"] == pytest.approx(max(D.obs))
    assert float(acq.acqf.best_f) == pytest.approx(max(D.obs)) and len(acq.cons) == 2
    assert set(pol.fits) == set(bo7.AL_OUT)


def test_gpbo7_is_unchanged_by_the_hook(monkeypatch):
    """The hook the EI arm uses (``_BO7.acq_kw``) passes nothing for gpbo7: its acquisition is qLogNEI with its
    constraints, exactly as before."""
    built = _capture_acq(monkeypatch)
    pol = _small("gpbo7")
    pol.propose(_al_view(), 3)
    acq, kw = built[0]
    from botorch.acquisition.logei import qLogNoisyExpectedImprovement
    assert pol.acq_kw(None) == {} and "incumbent" not in kw and "best_f" not in kw
    assert isinstance(acq.acqf, qLogNoisyExpectedImprovement) and len(acq.cons) == 2


def test_confirmation_repeats_the_best_test_exactly():
    """The lab's confirmation: the top new alloys by the common models' posterior mean; each repeat is a print on the
    lot of its best test, at all nine of that build's cube settings, or a new lot when no lot of it has the powder."""
    v = _al_view()
    sc, info = CF.rank("flaime_al", v, seed=0)
    assert sc and set(sc) <= {1, 2, 3} and all(0.0 <= s["q"] <= s["mean"] + 1e-12 for s in sc.values())
    pol = _small("gpbo7")
    pol._setup_opt()
    did = max(sc, key=lambda d: sc[d]["mean"])
    a, how = CF.confirm_action(v, did, pol)
    B = v["builds"][200 + did]
    assert how == "same lot" and a["kind"] == "print" and a["lot"] == B["lot"] and a["_confirm"] == did
    assert a["params"] == [m["params"] for m in B["measured"]] and a["bars_at"] == B["bars_at"]
    v["lots"][B["lot"]]["remaining_g"] = 10.0
    a2, how2 = CF.confirm_action(v, did, pol)
    assert how2 == "new lot" and a2["kind"] == "powder" and a2["_confirm"] == did


def test_confirmation_waits_for_the_printer():
    """A confirmation turned away for capacity goes back to the front of the planner's list; for any other reason it
    is counted and dropped. Other actions keep GPBO3's handling."""
    CF.install()
    pol = _small("random_filtered")
    a = dict(kind="print", lot=101, params=[{}], bars_at=0, _confirm=1, _confirm_of=201)
    pol.todo = []
    P3.GPBO3.rejected(pol, a, "capacity")
    assert pol.todo == [a]
    pol.todo = []
    pol.rejected(dict(a), "powder")
    assert pol.todo == [] and sum(pol.confirm_rejected.values()) == 2
    b = dict(kind="test", build=5)
    pol.rejected(b, "capacity")
    assert pol.todo == [b]


def test_confirmation_outcome_reads_each_tests_own_truth():
    """What became of a repeat: the builds of the design after the one repeated, each with its measured utility and
    the true utility of its own test (the k-th test of a design is its k-th demonstration)."""
    import copy

    v = copy.deepcopy(_al_view())
    did = 1
    B0 = v["builds"][200 + did]
    t0 = next(t for t in v["tests"] if t["build"] == 200 + did)
    v["builds"][400] = dict(copy.deepcopy(B0), id=400, t=B0.get("t", 0.0) + 500.0)
    v["tests"].append(dict(copy.deepcopy(t0), build=400, t=t0.get("t", 0.0) + 600.0))
    v["builds"][401] = dict(copy.deepcopy(B0), id=401, t=B0.get("t", 0.0) + 700.0)   # built, not tested yet

    class _C:
        demonstrated = []

        def view(self, g):
            return v

    c = _C()
    for t in v["tests"]:     # one demonstration per test, in the same order; design 1's repeat is the second
        n = sum(1 for d in c.demonstrated if d["design"] == t["design"])
        c.demonstrated.append(dict(t_h=t.get("t", 0.0), design=t["design"], u=0.11 * (t["design"] + 1) + 0.5 * n))
    rec = dict(day=10.0, sent=[dict(design=did, how="same lot", of_build=200 + did)])
    out = CF.outcome(c, [rec], 24.0 * 400)
    assert len(out) == 1 and out[0]["design"] == did
    rows = {r["build"]: r for r in out[0]["builds"]}
    assert set(rows) == {400, 401}
    assert rows[400]["tested"] and rows[400]["true_u"] == round(0.11 * 2 + 0.5, 4)
    assert rows[400]["measured_u"] is not None
    assert not rows[401]["tested"] and rows[401]["true_u"] is None


def test_gpbo7_cal_fits_porosity_fully_bayesian_and_is_charged_for_it(monkeypatch):
    """``gpbo7_cal`` with step 3's verdict (``calib606.use_in_arms606``): the porosity model is BoTorch's
    ``FullyBayesianSingleTaskGP`` fitted by NUTS, every other quantity model is gpbo7's, and the lab's thinking time
    charges the porosity fit as a NUTS run and the acquisition as an ensemble of 16 draws, as saasbo7's are."""
    from twin.opt import calib606, think6
    saved = (dict(A6.CAL_FITS), A6.CAL_NOTE)
    charged = []
    monkeypatch.setattr(think6, "charge", lambda led, kind, s: charged.append((kind, float(s))))
    try:
        calib606.use_in_arms606()
        pol = _small("gpbo7_cal")
        pol.think = object()
        pol.propose(_al_view(), 3)
        from botorch.models.fully_bayesian import FullyBayesianSingleTaskGP
        assert isinstance(pol.fits["log_por"], calib606.FitFB)
        assert isinstance(pol.fits["log_por"].model, FullyBayesianSingleTaskGP)
        assert all(type(f) is bo7.Fit for k, f in pol.fits.items() if k != "log_por")
        assert pol.acq_draws() == 16 and bo7.make("gpbo7", "flaime_al", 0).acq_draws() == 1
        n_por = len(bo7.data_al(None, _al_view(), pol.dom).q["log_por"][0])
        fits = [s for k, s in charged if k == "fit"]
        assert pytest.approx(think6.nuts_s(n_por, pol.dom.d)) in fits
        assert len([s for s in fits if s == pytest.approx(think6.nuts_s(n_por, pol.dom.d))]) == 1
        assert any(k == "acq" for k, _ in charged)
    finally:
        A6.CAL_FITS.clear()
        A6.CAL_FITS.update(saved[0])
        A6.CAL_NOTE = saved[1]
