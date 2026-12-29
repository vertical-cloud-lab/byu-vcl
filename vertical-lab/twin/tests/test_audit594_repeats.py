"""Audit of issue 594: planners that make and test an alloy they have already tested.

Two planners do it, for different reasons, and neither was in a report:

* GP-BO (and SAASBO, which runs the same ``GPBO3.propose``): once it picks a composition that already has a result,
  the proposal cache offers the same powder again at every decision until a new result arrives, and the result of
  the repeat is filed under the first lot's process settings, so the model never sees it where it asked.
* The heuristic baseline: a third of its mutations leave the composition unchanged.

Tests marked ``xfail(strict=True)`` fail on today's planner code and are expected to: each shows a bug. They start
no twin run; the counts read committed result rows.
"""
import collections
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from audit594_lib import EARLY_ROWS, RUNS, SAAS_RUNS, SP, design, dkey, full_key, make_view, read_rows, \
    repeat_stats  # noqa: E402
from twin import oracle  # noqa: E402
from twin.opt import policies2 as P2, policies3 as P3  # noqa: E402


def _decisions(n=12):
    """GP-BO on a fixed view (no new result arrives): at each decision the atomizer admits the first offer."""
    v = make_view(EARLY_ROWS)
    p = P3.GPBO3("flaime_al", seed=0)
    p.init, p._init_kinds = [], []                    # its starting designs are already made (the rows above)
    tested = {dkey(v["design_inputs"][d]) for d, _ in p.observed(v)}
    admitted, tracked = [], []
    for _ in range(n):
        acts = [a for a in p.propose(v, 24) if a["kind"] == "powder" and not a.get("into")]
        p.admitted(acts[0])
        admitted.append(acts[0]["design"])
        tracked.append(len(p.inflight_x))
    return admitted, tracked, tested


# ------------------------------------------------------------------------------------------------ GP-BO, SAASBO
@pytest.mark.xfail(strict=True, reason="audit 594 R1: GPBO3's proposal cache re-offers a powder that was already "
                   "admitted when its composition already has a result (the pending key is deleted as 'done', so "
                   "the cache state never changes)")
def test_gpbo_never_offers_the_same_powder_twice():
    admitted, _, _ = _decisions()
    c = collections.Counter(full_key(d) for d in admitted)
    assert max(c.values()) == 1, f"one powder admitted {max(c.values())} times in {len(admitted)} decisions"


@pytest.mark.xfail(strict=True, reason="audit 594 R1: a repeat of a tested composition is dropped from GPBO3's "
                   "pending set at the next decision, so the model does not know it is in flight")
def test_gpbo_tracks_every_powder_it_has_in_flight():
    admitted, tracked, _ = _decisions()
    assert tracked[-1] == len(admitted), f"{len(admitted)} powders in flight, {tracked[-1]} known to the planner"


@pytest.mark.xfail(strict=True, reason="audit 594 R1: GP-BO's candidate list contains compositions that already "
                   "have a result (a local move clipped at a bound, or one that only changed process settings)")
def test_gpbo_candidates_are_new_compositions():
    v = make_view(EARLY_ROWS)
    p = P3.GPBO3("flaime_al", seed=0)
    tested = {dkey(d) for d in v["design_inputs"].values()}
    pool = p.pool(v)
    again = [d for d in pool if dkey(d) in tested]
    assert not again, f"{len(again)} of {len(pool)} candidates repeat a tested composition"


@pytest.mark.xfail(strict=True, reason="audit 594 R2: the engine keys a design on composition alone and keeps the "
                   "first design's process settings, so a second lot of the same alloy at other settings is recorded "
                   "(and read back by GP-BO) at the first lot's settings")
def test_a_second_lot_at_other_settings_is_not_recorded_at_the_first_lots_settings():
    camp = oracle._camp("flaime_al")
    first = design({"Zr": 1.0})
    second = design({"Zr": 1.0}, P_W=257.0, v_mm_s=1372.0)
    i, j = camp.design_id(first), camp.design_id(second)
    assert i == j                                     # one alloy: correct
    assert camp.designs[j]["design"]["P_W"] == 257.0  # ... but what GP-BO encodes as x is the first lot's 300 W


@pytest.mark.xfail(strict=True, reason="audit 594 R2: print_action reads the design's first-seen settings, so a powder "
                   "GP-BO proposed for an existing alloy at new print settings is printed at the old ones")
def test_a_repeat_lot_is_printed_at_the_settings_gpbo_asked_for():
    v = make_view(EARLY_ROWS)
    p = P3.GPBO3("flaime_al", seed=0)
    asked = design({"Zr": 1.0}, P_W=257.0, v_mm_s=1372.0)
    did = next(i for i, d in v["design_inputs"].items() if dkey(d) == dkey(asked))
    v["lots"][9999] = dict(id=9999, design=did, remaining_g=500.0, measured=dict(runs=2, failed_runs=0, cut_g=60.0))
    a = p.print_action(v, 9999)
    bars = a["params"][a["bars_at"]]                  # the cube the tensile bars are printed with
    assert (bars["P_W"], bars["v_mm_s"]) == (257.0, 1372.0), (bars["P_W"], bars["v_mm_s"])


@pytest.mark.xfail(strict=True, reason="audit 594 R3: perturb_design can switch off the only alloying element, and "
                   "Space.check accepts the bare base metal, so pure aluminum is a legal GP-BO candidate")
def test_gpbo_local_moves_never_propose_the_bare_base_metal():
    p = P2.GPBO("flaime_al", seed=0)
    parent = design({"Zr": 1.0})
    kids = [p.perturb_design(parent) for _ in range(2000)]
    bare = [k for k in kids if k is not None and not any(k[e] > 0 for e in SP.elements)]
    assert not bare, f"{len(bare)} of 2000 local moves around Al-Zr are pure aluminum"


def test_bare_aluminum_scores_zero():
    """Why R3 matters: pure aluminum is a wasted powder (its true utility is 0), not a candidate alloy."""
    camp = oracle._camp("flaime_al")
    u, _ = oracle.true_utility(camp, design({}), [dict(P2.P1.AL_PROC)], np.random.default_rng(0))
    assert u == 0.0


def _gpbo_rows():
    rows = []
    for p in sorted(RUNS.glob("saas.slice-saas-*.jsonl")):
        rows += [r for r in read_rows(p) if r["cfg"].get("policy") == "gpbo"]
    return rows


@pytest.mark.xfail(strict=True, reason="audit 594 R1: in the committed five-year conventional GP-BO rows, seed 1 "
                   "tested pure aluminum 159 times and seed 14 tested one design 58 times")
def test_committed_gpbo_rows_have_no_design_tested_ten_times():
    rows = _gpbo_rows()
    if not rows:
        pytest.skip("the saas slices are not in this checkout")
    worst = {r["cfg"]["seed"]: repeat_stats(r)["top_n"] for r in rows}
    assert max(worst.values()) < 10, {s: n for s, n in sorted(worst.items()) if n >= 10}


def test_committed_gpbo_rows_counts():
    """The counts quoted in the audit, so that they are checked rather than copied."""
    rows = _gpbo_rows()
    if not rows:
        pytest.skip("the saas slices are not in this checkout")
    st = {r["cfg"]["seed"]: repeat_stats(r) for r in rows}
    assert len(st) == 16
    assert (st[1]["lots"], st[1]["alloys"], st[1]["top_n"]) == (595, 384, 159)
    assert set(st[1]["top_u"]) == {0.0}               # all 159 tests of that design scored 0 (it is pure aluminum)
    assert (st[14]["lots"], st[14]["alloys"], st[14]["top_n"]) == (588, 531, 58)
    lows = sorted(st, key=lambda s: st[s]["best"])[:4]
    assert {1, 14} <= set(lows)                       # the two stuck seeds are among the four lowest of 16


def test_committed_automated_lab_gpbo_row_counts():
    p = SAAS_RUNS / "r6c_vertical_parallel_gpbo_generous_s0.json.xz"
    if not p.exists():
        pytest.skip("the SAAS pilot rows are not in this checkout")
    s = repeat_stats(read_rows(p)[0])
    assert (s["lots"], s["alloys"]) == (4930, 2746)   # 2,184 of 4,930 powders repeated an alloy
    assert (s["tests"], s["tested"], s["top_n"]) == (1950, 618, 424)
    assert set(s["top_u"]) == {0.0}                   # the design tested 424 times never scored above 0


# ------------------------------------------------------------------------------------------------- the heuristic
@pytest.mark.xfail(strict=True, reason="audit 594 R4: Heuristic.mutate steps an absent element down or an element "
                   "at its bound up, the clip undoes the step, and the 'child' is its parent again")
def test_heuristic_mutation_changes_the_composition():
    h = P2.Heuristic("flaime_al", seed=0)
    parent = design({"Mn": 1.3, "Zr": 0.9})
    kids = [h.mutate(parent) for _ in range(2000)]
    same = sum(1 for k in kids if k is not None and dkey(k) == dkey(parent))
    assert same == 0, f"{same} of 2000 mutations returned the parent's composition"


def test_heuristic_noop_share_matches_the_logs():
    """About a third of mutations of a two-element parent are no-ops, the share of repeat lots in the logs."""
    h = P2.Heuristic("flaime_al", seed=0)
    parent = design({"Mn": 1.3, "Zr": 0.9})
    kids = [h.mutate(parent) for _ in range(4000)]
    share = sum(1 for k in kids if k is not None and dkey(k) == dkey(parent)) / 4000
    assert 0.25 < share < 0.45, share


@pytest.mark.xfail(strict=True, reason="audit 594 R4: in the committed five-year rows the heuristic makes a third of "
                   "its aluminum powders for alloys it has already made")
def test_committed_heuristic_rows_make_each_alloy_once():
    p = RUNS / "arms.slice-tier1b-1.jsonl"
    if not p.exists():
        pytest.skip("the arms slices are not in this checkout")
    rows = [r for r in read_rows(p) if r["cfg"].get("policy") == "fast"]
    assert rows
    for r in rows:
        s = repeat_stats(r)
        assert s["lots"] - s["alloys"] <= 0.02 * s["lots"], (r["cfg"]["lab"], s["lots"], s["alloys"], s["top_n"])


def test_committed_network_rows_make_each_alloy_once():
    """The control for the test above: BOFN and pKGFN, on the same engine, do not repeat aluminum alloys."""
    p = RUNS / "arms.slice-tier1b-1.jsonl"
    if not p.exists():
        pytest.skip("the arms slices are not in this checkout")
    rows = [r for r in read_rows(p) if r["cfg"].get("policy") in ("bofn3", "pkgfn3")]
    assert rows
    for r in rows:
        s = repeat_stats(r)
        assert s["lots"] == s["alloys"] and s["top_n"] <= 1
