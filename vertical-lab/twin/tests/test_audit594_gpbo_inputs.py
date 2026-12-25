"""Audit of issue 594: what GP-BO (and SAASBO, same code) records as the inputs of a result.

GP-BO's design vector includes the process settings. On copper the part that is tested (the large deposit) is made at
the settings of the best block of the small deposit, which are a perturbation of the design's own; the model is given
the design's own. So the process coordinates of a copper result are wrong by the perturbation whenever the best block
is not the first one.

No twin run is started here.
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from twin import policies as P1, spaces  # noqa: E402
from twin.opt import policies3 as P3  # noqa: E402

CU = spaces.CU
DED = ("P_W", "v_mm_min", "feed_g_min")


def _tested_deposit_settings():
    """One 90-10 Cu-Ni lot through GP-BO's own routine steps: the small deposit's four blocks, the third the
    densest, then the large deposit. Returns (the design's own settings, the settings the large deposit is made at)."""
    p = P3.GPBO3("onr_cu", seed=0)
    d = {e: 0.0 for e in CU.elements}
    d.update({"Ni": 10.0, "Fe": 1.4, "Mn": 0.8})
    d.update(P1.CU_PROC)
    lots = {1: dict(id=1, design=7, remaining_g=3000.0, nsl=dict(ok=True),
                    measured=dict(runs=3, failed_runs=0, cut_g=3000.0))}
    v = dict(key="onr_cu", now_h=100.0, budget_left=1e9, lots=lots, builds={}, tests=[], deposits={}, sims=[],
             designs={7: CU.composition({e: d[e] for e in CU.elements})}, design_inputs={7: dict(d)}, vertical=True,
             large_g=1000.0, crucible_cm3=225, estimate=lambda a: 1000.0, pending=[])
    p.advance2(v)
    small = next(a for a in p.todo if a["kind"] == "small_ded")
    v["deposits"][50] = dict(id=50, lot=1, design=7, mode="blown_small",
                             measured=[dict(rel_density=r, crack_density=0.0, params=b)
                                       for r, b in zip((0.982, 0.985, 0.998, 0.981), small["params"])])
    p.todo.clear()
    p.advance2(v)
    p.advance2(v)
    large = next(a for a in p.todo if a["kind"] == "large_ded")
    return {k: d[k] for k in DED}, {k: large["params"][k] for k in DED}


@pytest.mark.xfail(strict=True, reason="audit 594 G1: the model's x for a copper result is the design's own process "
                   "settings, but the tested deposit is made at the best small-deposit block's settings")
def test_copper_result_is_recorded_at_the_settings_the_part_was_made_with():
    own, made = _tested_deposit_settings()
    assert made == pytest.approx(own), (own, made)


def test_copper_mismatch_is_not_small():
    """The size of it in this case: a quarter of the travel speed's range."""
    own, made = _tested_deposit_settings()
    var = {x.name: x for x in CU.process}
    gap = abs(var["v_mm_min"].to_unit(made["v_mm_min"]) - var["v_mm_min"].to_unit(own["v_mm_min"]))
    assert 0.2 < gap < 0.35, gap
