"""Issue 593: an independent audit of the twin's planners. Each test states one finding.

A test marked ``xfail(strict=True)`` shows a bug that is in the code today: it fails now, and once the bug is fixed it
passes, which makes the strict xfail fail, so whoever fixes it removes the mark. Tests without the mark check something
the audit found correct. Nothing here changes planner code or runs a campaign; every test is a few seconds.

Run from ``vertical-lab/``: ``python -m pytest twin/tests/test_audit593.py -q``.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from twin import campaign as C  # noqa: E402
from twin import oracle as O  # noqa: E402
from twin import policies as P1  # noqa: E402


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


@pytest.mark.xfail(strict=True, reason="issue 593 OBJ-1: copper's planners score alloys with an unsourced reference "
                                       "corrosion rate (9.0) applied to the 30-day rate, while the reported score "
                                       "applies 6.65 to the long-term rate: with noise-free data the two rank "
                                       "feasible alloys with a Spearman correlation of about 0.7-0.8")
def test_cu_planner_objective_ranks_like_the_reported_score():
    """OBJ-1. Every copper planner's utility (policies.cu_obs_utility, policies2.cu_u: ``ref`` 9.0, no source) is
    computed from the 30-day immersion rate, the only rate the lab sees; the score the twin reports
    (``Campaign._cu_check``) uses the CuNi 70/30 long-term rate (6.65) on each alloy's long-term rate. Simply swapping
    in 6.65 makes the ranking worse (second reader: Spearman 0.62); the fix is to calibrate one to the other (or score on
    what the lab measures). Here: 150 Sobol designs at the standard settings, noise-free parts, feasible ones ranked by
    both."""
    from scipy.stats import spearmanr
    from twin.instruments.corrosion import _r30
    camp = O._camp("onr_cu")
    sp, t, ref = camp.space, camp.truth, camp._cu_ref_rate()
    rng = np.random.default_rng(0)
    score, plan = [], []
    for d in sp.sample(150, seed=1, kind="sobol"):
        comp = sp.composition(d)
        p = dict(d, **P1.CU_PROC)
        run = t.atomize(comp, {k: p[k] for k in ("superheat_K", "pour_mbar", "amplitude")},
                        t.thermo(comp)["liquidus_C"], rng)
        lot = dict(composition=run["composition"], oxygen_ppm=run["oxygen_ppm"],
                   satellite_frac=run["satellite_frac"], carbon_ppm=run.get("carbon_ppm", 30.0))
        part = t.deposit(lot, p, "blown_large", rng)
        if not (part["rel_density"] >= 0.99 and part["crack_free"]):
            continue
        st, co = t.strength(part), t.corrosion(part)
        score.append(_cu_score(camp, st["ys_MPa"], st["el_pct"], co["rate_um_yr"], part["composition"].get("Ni", 0.0)))
        r30 = _r30(co["rate_um_yr"], co["early_rate_um_yr"], co["film_days"], 30.0)
        plan.append(P1.cu_obs_utility(st["ys_MPa"], st["el_pct"], r30, comp.get("Ni", 0.0), part["rel_density"], True))
    assert len(score) > 30
    assert ref == pytest.approx(6.653, abs=0.01)
    assert spearmanr(score, plan).statistic > 0.95


# ------------------------------------------------------------------------------------------- the comparisons
@pytest.mark.xfail(strict=True, reason="issue 593 BASE-1: round 6 has no random-search (or Sobol) arm in any "
                                       "experiment, so no round 6 comparison shows whether a planner beats random")
def test_round6_grid_includes_random_search():
    from twin import bench6 as B6
    arms = {cfg["policy"] for cfgs in B6.EXPERIMENTS.values() for cfg in cfgs}
    assert {"fast", "bofn3", "pkgfn3", "gpbo", "saasbo", "expert"} <= arms     # what the grid has
    assert "random" in arms
