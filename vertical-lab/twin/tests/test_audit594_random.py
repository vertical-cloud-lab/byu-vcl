"""Audit of issue 594: the random arm's downstream routine is not the other arms'.

``policies.Random`` sets ``full_chain = True`` (policies.py:181), so ``Base.advance`` sends every build to the tensile
test and every copper deposit to the large deposit and its tests, whatever the part's density and cracks
(policies.py:107, 131-133, 147). Every other arm (Sobol, the heuristic, the funnel, GP-BO, the networks) skips an
unsound part (``Base2.advance2``, policies2.py:120-124; ``Base.advance`` with ``full_chain = False``). So the random
baseline is handicapped by testing parts no lab would test, not only by choosing designs at random; any "acceleration
over random" (rounds 1-3) counts that handicap as the other arm's gain. In the committed round-2 main rows (12 seeds,
aluminum), random tested all of its builds (median 44 of 44) while Sobol tested 9.5 of 40.5 and the funnel 14.5 of 37.

No twin run is started here.
"""
import json
import statistics
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from twin import policies as P1  # noqa: E402
from twin.opt import policies2 as P2  # noqa: E402

ROWS2 = Path(__file__).resolve().parents[2] / "out" / "twin2" / "runs" / "main.jsonl"


def _view_with_an_unsound_build():
    """One aluminum build at 95 % density with heavy cracking: unsound by every arm's own rule (>= 0.98, < 0.3)."""
    return dict(key="flaime_al", lots={}, deposits={}, tests=[], vertical=True,
                builds={7: dict(id=7, lot=1, design=1, bars_at=0,
                                measured=[dict(rel_density=0.95, crack_density=0.6, params={})])})


@pytest.mark.xfail(strict=True, reason="audit 594 RND1: the random arm tests every build, sound or not (full_chain=True, "
                   "policies.py:181 and 107), while every other arm skips unsound parts; the baseline's handicap is "
                   "its downstream routine as well as its designs")
def test_random_arm_skips_an_unsound_build_like_the_other_arms():
    acts = P1.Random("flaime_al", 0).advance(_view_with_an_unsound_build(), 4)
    assert not any(a["kind"] == "test" for a in acts), acts


def test_sobol_skips_an_unsound_build():
    """Control: the Sobol arm (``Base2.advance2``) does not test the same build."""
    acts = P2.Sobol("flaime_al", 0).advance2(_view_with_an_unsound_build())
    assert not any(a["kind"] == "test" for a in acts), acts


def test_committed_round2_rows_show_random_testing_every_build():
    """The count quoted above, from the committed round-2 main rows (aluminum, medians over 12 seeds)."""
    rows = [json.loads(line) for line in open(ROWS2)]
    med = {}
    for p in ("random", "sobol", "tiered"):
        cs = [r["campaigns"]["flaime_al"] for r in rows if r["cfg"]["policy"] == p]
        med[p] = (statistics.median(c["n_builds"] for c in cs), statistics.median(c["n_demonstrated"] for c in cs))
    assert med["random"] == (44.0, 44.0)
    assert med["sobol"] == (40.5, 9.5)
    assert med["tiered"] == (37.0, 14.5)
