"""Checks of the part campaigns (twin/parts6). One fast conventional-lab run per check; a few seconds in all."""
import numpy as np
import pytest

from twin.parts6 import engine as E
from twin.parts6 import network as N
from twin.parts6 import policies as P
from twin.parts6 import sources as SRC
from twin.parts6 import truth as T


def test_topo_puts_every_row_after_its_dependencies():
    rows = [dict(id="c", deps=["b"]), dict(id="a", deps=[]), dict(id="b", deps=["a", "x"])]   # x: unknown, ignored
    order = [r["id"] for r in E._topo(rows)]
    assert order.index("a") < order.index("b") < order.index("c")


def test_interp_hits_low_and_high_and_is_geometric_for_days():
    assert E._interp(10, 40, 0.0) == pytest.approx(10)
    assert E._interp(10, 40, 1.0) == pytest.approx(40)
    assert E._interp(10, 40, 0.5) == pytest.approx(20)            # geometric mean
    assert E._interp(100, 300, 0.5, log=False) == pytest.approx(200)


def test_every_part_network_is_a_dag_ending_in_qualification():
    for part in N.PARTS.values():
        nodes = N.build(part)
        seen = set()
        for n in nodes:
            assert all(p in seen for p in n.parents), (part.id, n.key)
            seen.add(n.key)
        assert nodes[-1].key == "qual"


def test_design_values_are_the_screen_rule_on_many_specimens():
    part = N.PARTS["P6-horn"]
    tr = T.Truth(part, 0)
    u = np.full((1, 8), 0.5)
    meas, true = tr.design_values(u, n=400)
    assert abs(meas - true) < 0.05


@pytest.mark.parametrize("pid", ["P2-tank", "P6-horn"])
def test_a_conventional_run_reports_an_ordered_ladder(pid):
    SRC.apply()
    r = E.Run(pid, "conventional", 1, days=1826)
    out = r.run(P.ARMS["conventional"](r, 1))
    g = out["gates_d"]
    assert list(g) == out["gate_keys"]
    late = [g[k] for k in out["gate_keys"][2:] if g[k] is not None]      # first article onward: one process
    assert late == sorted(late)
    for k, v in out["gates_first_d"].items():                           # first reached is never later
        if v is not None and g[k] is not None:
            assert v <= g[k] + 1e-9


def test_checks_follow_thread_3s_matrix():
    """DAL PR 629's C5 and C6: the screen and the design values check what thread 3's G3 rows test."""
    SRC.apply()
    P_ = N.PARTS
    assert N.checks(P_["P6-horn"]) == []                                   # P6-M02: tensile against F3318 only
    assert N.checks(P_["P3-fuelnozzle"]) == ["fatigue", "thermal", "thermal2"]   # P3-M03 at two temperatures, M05
    assert "538 C" in P_["P1-injector"].req["thermal"][2]                   # P1-M04
    assert P_["P3-fuelnozzle"].extra["q_lots"] == 10                        # P3-M01: 10 powder lots
    assert N.checks(P_["P2-tank"]) == N.checks(P_["P4-pylonbracket"]) == ["fatigue"]   # unchanged
    assert P_["P5-kickbracket"].req["tensile_ys"][0] < P_["P2-tank"].req["tensile_ys"][0]   # the aluminum baseline


def test_p5_fatigue_equivalence_needs_the_mean_and_r90():
    part = N.PARTS["P5-kickbracket"]
    lo, unit, src, rule = part.req["fatigue"]
    r90 = rule["r90"]
    assert r90 < lo
    # a mean just above the minimum with a wide scatter fails on R90; the same mean with a tight scatter passes
    assert N.allow(part, "fatigue", lo * 1.01, 0.10 * lo) < 0
    assert N.allow(part, "fatigue", lo * 1.01, 0.01 * lo) > 0
    # the other checks keep the twin's rule, mean less one standard deviation
    assert N.allow(part, "ys", 500.0, 10.0) == pytest.approx((500.0 - 10.0 - part.req["tensile_ys"][0]) /
                                                             part.req["tensile_ys"][0])


def test_p3_program_follows_thread_3s_final_matrix():
    """DAL PR 629's C10: thread 3 at 0270678 leaves P3's engine tests (P3-T09) to the engine program."""
    from twin.parts6 import compare as C
    SRC.apply()
    rows = N.PARTS["P3-fuelnozzle"].extra["qual_rows"]
    ids = {r["id"] for r in rows}
    assert "P3-T09" not in ids and len(rows) == 24
    t10 = next(r for r in rows if r["id"] == "P3-T10")
    assert {"P3-T06", "P3-T07", "P3-T08", "P3-T11", "P3-M02", "P3-M09"} <= set(t10["deps"])
    lo, _ = C.gate_ends(rows, 0.0)
    hi, _ = C.gate_ends(rows, 1.0)
    assert (round(lo["G5"]), round(hi["G5"])) == (275, 775)                  # 9.0-25.5 months, as C10 says


@pytest.mark.parametrize("th", [0.0, 0.3, 0.7, 1.0])
def test_the_engine_row_delays_g4_and_g5_by_its_own_duration(th):
    """At any pace, the old matrix's G4 and G5 come exactly P3-T09's days after the new one's."""
    from twin.parts6 import compare as C
    old = C.matrix_rows(C.B394 / "sources" / "test_matrix.csv", "P3-fuelnozzle")
    new = C.matrix_rows(C.OUT / "sources" / "test_matrix.csv", "P3-fuelnozzle")
    eo, _ = C.gate_ends(old, th)
    en, _ = C.gate_ends(new, th)
    dur = E._interp(120.0, 365.0, th)
    for g in ("G1", "G2", "G3"):
        assert eo[g] == pytest.approx(en[g])
    for g in ("G4", "G5"):
        assert eo[g] - en[g] == pytest.approx(dur)


def test_sources_apply_reads_the_copies_it_is_given():
    """The run at 394e5fa valued P2 with thread 1 at 8d87766; the current copies are at 1fa0c42 (C11)."""
    from twin.parts6 import compare as C
    SRC.apply(C.B394 / "sources")
    assert N.PARTS["P2-tank"].extra["value_month_usd"] == pytest.approx(162506)
    SRC.apply()
    assert N.PARTS["P2-tank"].extra["value_month_usd"] == pytest.approx(148339)


def test_compare_reads_each_seeds_pace_as_the_engine_draws_it():
    """compare.md checks the engine row's days to 0.02 day, so it needs the pace at full precision (the record
    keeps four decimals, which can move a 317-day row by 0.018 day)."""
    from twin.parts6 import compare as K
    from twin.parts6 import engine as E
    for seed in (0, 3, 8, 23):
        r = E.Run("P3-fuelnozzle", "conventional", seed, 10)
        assert K.pace({"seed": seed, "q_theta": round(r.q_theta, 4)}) == r.q_theta
