"""Random search on the six-part engine (byu-vcl issue 592): uniform on the arms' space, in the right lab."""
import numpy as np
import pytest
from scipy import stats

from twin.parts6 import engine as E
from twin.parts6 import policies as P
from twin.parts6 import report as R
from twin.parts6 import sources as SRC


def test_random_arms_are_in_the_grid_the_report_and_the_right_lab():
    from twin.parts6 import bench as B
    for a in R.RANDOM_ARMS:
        assert a in P.ARMS and a in B.ARMS and a in R.ARMS and a in R.ARM_COL and a in R.ARM_MK and a in P.ARM_LABEL
    assert E.Run("P2-tank", "random", 0, days=30).lab == "vertical"
    assert E.Run("P2-tank", "sobol", 0, days=30).lab == "vertical"
    r = E.Run("P2-tank", "random_conv", 0, days=30)
    assert (r.lab, r.plan) == ("conventional", "external")
    assert R.PLANNER_ARMS == ("pkgfn", "bofn", "gp", "conventional")


@pytest.mark.parametrize("arm", ["random", "sobol", "random_conv"])
def test_every_slot_gets_a_full_evaluation_of_a_design_in_the_cube(arm):
    r = E.Run("P5-kickbracket", arm, 3, days=30)
    pol = P.ARMS[arm](r, 3)
    U = []
    for free in (8, 3, 0, 5):
        acts = pol.decide(r, 0.0, free)
        assert len(acts) == free
        for a in acts:
            assert a["kind"] == "lot" and len(a["then"]) == r.part.d
            assert np.array_equal(a["u4"], a["then"][:4])
            U.append(a["then"])
    U = np.array(U)
    assert U.min() >= 0.0 and U.max() <= 1.0


def test_random_draws_are_uniform_and_seeded():
    r = E.Run("P1-injector", "random", 0, days=30)
    a, b, c = P.ARMS["random"](r, 4), P.ARMS["random"](r, 4), P.ARMS["random"](r, 5)
    ua = np.array([x["then"] for x in a.decide(r, 0.0, 2000)])
    ub = np.array([x["then"] for x in b.decide(r, 0.0, 2000)])
    uc = np.array([x["then"] for x in c.decide(r, 0.0, 2000)])
    assert np.array_equal(ua, ub) and not np.array_equal(ua, uc)
    for j in range(ua.shape[1]):
        assert stats.kstest(ua[:, j], "uniform").pvalue > 1e-3
    s = P.ARMS["sobol"](r, 4)
    us = np.array([x["then"] for x in s.decide(r, 0.0, 256)])
    for j in range(us.shape[1]):                  # a scrambled Sobol sequence: each half of each axis holds half
        assert (us[:, j] < 0.5).sum() == 128


def test_random_conv_draws_what_random_does():
    rv = E.Run("P4-pylonbracket", "random", 2, days=30)
    rc = E.Run("P4-pylonbracket", "random_conv", 2, days=30)
    a = np.array([x["then"] for x in P.ARMS["random"](rv, 2).decide(rv, 0.0, 50)])
    b = np.array([x["then"] for x in P.ARMS["random_conv"](rc, 2).decide(rc, 0.0, 50)])
    assert np.array_equal(a, b)


def test_a_random_run_reports_an_ordered_ladder():
    SRC.apply()
    r = E.Run("P5-kickbracket", "random", 1, days=1826)
    out = r.run(P.ARMS["random"](r, 1))
    g = out["gates_d"]
    assert list(g) == out["gate_keys"]
    late = [g[k] for k in out["gate_keys"][2:] if g[k] is not None]
    assert late == sorted(late)
