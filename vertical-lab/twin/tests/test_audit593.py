"""Issue 593: an independent audit of the twin's planners. Each test states one finding.

A test marked ``xfail(strict=True)`` shows a bug that is in the code today: it fails now, and once the bug is fixed it
passes, which makes the strict xfail fail, so whoever fixes it removes the mark. Tests without the mark check something
the audit found correct. Nothing here changes planner code or runs a campaign; every test is a few seconds.

Run from ``vertical-lab/``: ``python -m pytest twin/tests/test_audit593.py -q``.
"""
from __future__ import annotations

import inspect
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from twin import campaign as C  # noqa: E402
from twin import oracle as O  # noqa: E402
from twin import policies as P1  # noqa: E402
from twin.opt import policies2 as P2  # noqa: E402


# ------------------------------------------------------------------------------------------- the objective itself
def _cu_score(camp, ys, el, rate, ni):
    """The copper score the twin reports (``Campaign._cu_check``), for a dense, crack-free part."""
    ref = camp._cu_ref_rate()
    d = [C._desir(ys, 100, 400), C._desir(el, 5, 35), C._desir(3.0 * ref - rate, 0, 2.5 * ref), C._desir(30 - ni, 0, 30)]
    return float(np.prod(d) ** 0.25)


def test_al_planner_objective_is_the_reported_score():
    """Checked and correct: aluminum's planner utility uses the score's own reference values."""
    from twin import usgs
    assert P1._ref_cmdri() == pytest.approx(usgs.mineral_burden({"Al": 89.65, "Si": 10.0, "Mg": 0.35})["cmdri_log"])
    ref_m = usgs.mineral_burden({"Al": 94.4, "Mg": 4.6, "Sc": 0.7, "Zr": 0.3})["mbs_lin"]
    assert 0.174 == pytest.approx(0.10 * ref_m, rel=0.01)


@pytest.mark.xfail(strict=True, reason="issue 593 OBJ-1: every copper planner scores with an unsourced reference "
                                       "corrosion rate of 9.0 um/yr; the reported score uses the twin's CuNi 70/30 "
                                       "rate (6.65 um/yr), so the two rank alloys differently")
def test_cu_planner_objective_ranks_like_the_reported_score():
    camp = O._camp("onr_cu")
    assert camp._cu_ref_rate() == pytest.approx(6.653, abs=0.01)
    a, b = (300.0, 20.0, 4.0, 0.0), (350.0, 20.0, 8.0, 0.0)        # ys, el, corrosion rate, Ni: same rate to both
    plan_a, plan_b = (P1.cu_obs_utility(*x, 1.0, True) for x in (a, b))
    true_a, true_b = (_cu_score(camp, *x) for x in (a, b))
    assert true_a > true_b                                          # the reported score prefers a
    assert (plan_a > plan_b) == (true_a > true_b)                   # the planners prefer b


@pytest.mark.xfail(strict=True, reason="issue 593 OBJ-1: the network planners' copper utility (policies2.cu_u) has "
                                       "the same unsourced reference rate")
def test_cu_network_utility_reference_rate_is_the_score_s():
    camp = O._camp("onr_cu")
    default = inspect.signature(P2.cu_u).parameters["ref"].default
    assert default == pytest.approx(camp._cu_ref_rate(), rel=0.02)


# ------------------------------------------------------------------------------------------- the comparisons
@pytest.mark.xfail(strict=True, reason="issue 593 FAIR-1: round 6 has no random-search (or Sobol) arm in any "
                                       "experiment, so no round 6 comparison shows whether a planner beats random")
def test_round6_grid_includes_random_search():
    from twin import bench6 as B6
    arms = {cfg["policy"] for cfgs in B6.EXPERIMENTS.values() for cfg in cfgs}
    assert {"fast", "bofn3", "pkgfn3", "gpbo", "saasbo", "expert"} <= arms     # what the grid has
    assert "random" in arms
