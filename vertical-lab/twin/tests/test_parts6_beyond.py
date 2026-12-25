"""Checks of the next wave's six parts outside aerospace (twin/parts6/beyond.py, byu-vcl issue 588). A few seconds."""
import math

import numpy as np
import pytest

from twin.parts6 import beyond as B
from twin.parts6 import engine as E
from twin.parts6 import network as N
from twin.parts6 import policies as P
from twin.parts6 import sources as SRC
from twin.parts6 import sources_map as M
from twin.parts6 import truth as T

BASE = {"calphad", "atomize", "sieve", "print", "heat", "tensile", "fatigue", "cryo", "thermal", "accept", "qual"}


def test_the_waves_are_six_and_six_in_order():
    assert tuple(N.wave_parts("aerospace")) == tuple(N.WAVES["aerospace"])
    assert tuple(N.wave_parts("beyond")) == B.ORDER
    assert len(N.PARTS) == 12
    assert all(N.wave_of(p) == "beyond" for p in B.ORDER)


def test_aerospace_networks_are_unchanged():
    """#568's six keep PR 580's nodes and titles: no part-specific nodes, no title overrides."""
    for pid in N.WAVES["aerospace"]:
        part = N.PARTS[pid]
        assert part.wave == "aerospace" and not part.xnodes and not part.xchecks
        assert not (part.extra or {}).get("titles")
        assert {n.key for n in N.build(part)} <= BASE, pid


@pytest.mark.parametrize("pid,arm", [("P6-horn", "conventional"), ("P2-tank", "gp")])
def test_aerospace_campaigns_reproduce_pr580(pid, arm):
    """Two of #568's campaigns (seed 0) give PR 580's gate days exactly, on the wave's code (about 15 s for P2's GP).
    The session's own check also ran P6's pKGFN and P5's BOFN; see out/parts6-beyond/README.md, run history."""
    import json
    from pathlib import Path
    from twin.parts6 import bench
    ref = Path(__file__).resolve().parents[2] / "out" / "parts6" / "runs" / "runs.jsonl"
    if not ref.exists():
        pytest.skip("PR 580's runs.jsonl not present")
    want = next(r for r in map(json.loads, ref.read_text().splitlines())
                if (r["part"], r["arm"], r["seed"]) == (pid, arm, 0))
    got = bench.run_one((pid, arm, 0, 1826, "test", None))
    SRC.apply(None, "aerospace")
    assert got["gates_d"] == want["gates_d"]
    assert got["counts"] == want["counts"] and got["spend_usd"] == want["spend_usd"]


def test_every_new_network_is_a_dag_with_its_own_nodes():
    for pid in B.ORDER:
        part = N.PARTS[pid]
        nodes = N.build(part)
        seen = set()
        for n in nodes:
            assert all(p in seen for p in n.parents), (pid, n.key)
            seen.add(n.key)
        assert nodes[-1].key == "qual"
        assert {x.key for x in part.xnodes} <= seen
        for k in N.checks(part):                    # every check has a requirement and an output to read
            assert k in part.req, (pid, k)


@pytest.mark.parametrize("pid", B.ORDER)
def test_each_part_has_a_small_feasible_region(pid):
    part = N.PARTS[pid]
    tr = T.Truth(part, 0)
    U = np.random.default_rng(3).random((20000, part.d))
    t = tr.chain(U)
    share = float(np.mean(t["margin"] > 0))
    assert 0.0005 < share < 0.4, share
    for k in N.checks(part):                        # the derived checks are filled
        assert N.of_key(part, k) in t


def test_rupture_specimens_are_censored_at_the_cap():
    tr = T.Truth(N.PARTS["E2-cooled-vane"], 2)
    for i in range(20):
        u = np.random.default_rng(i).random((1, 8))
        m = tr.measure_bars(u, lot=i)
        assert m["creep"][0] <= math.log10(B.CREEP_CAP_H) + 1e-9
        assert m["creep_cens"] == any(L > math.log10(B.CREEP_CAP_H) for L in m["creep_L"])
        assert m["creep_h"] <= B.CREEP_CAP_H + 1e-6


def test_lot_effects_are_fixed_per_seed_and_lot():
    tr = T.Truth(N.PARTS["E2-cooled-vane"], 5)
    assert tr.lot_effect("creep", 3, 0.1) == tr.lot_effect("creep", 3, 0.1)
    assert tr.lot_effect("creep", 3, 0.1) != tr.lot_effect("creep", 4, 0.1)


def test_reused_powder_picks_up_oxygen():
    tr = T.Truth(N.PARTS["I1-interbody-cage"], 1)
    u = np.full((1, 9), 0.5)
    o0, o10 = tr.chain(u, reuse=0)["oxy"][0], tr.chain(u, reuse=10)["oxy"][0]
    assert o10 - o0 == pytest.approx(10 * tr.pick)
    assert tr.chain(u)["o_R"][0] == pytest.approx(o10)


def test_struts_below_ft1s_limit_break():
    tr = T.Truth(N.PARTS["I1-interbody-cage"], 0)
    lo, hi = N.PARTS["I1-interbody-cage"].x_bounds[8]
    u = np.full((2, 9), 0.5)
    u[0, 8] = (0.18 - lo) / (hi - lo)               # well below the ~0.4 mm limit
    u[1, 8] = (0.55 - lo) / (hi - lo)
    t = tr.chain(u)
    assert t["p_break"][0] > 0.9 > 0.1 > t["p_break"][1]


def test_the_placeholder_matrix_gives_every_gate():
    rows = B.placeholder_matrix_rows()
    parts = {pid: N.Part(**{f: getattr(N.PARTS[pid], f) for f in N.Part.__dataclass_fields__}) for pid in B.ORDER}
    for p in parts.values():
        p.extra = dict(p.extra)
    M.apply_gates(parts, rows)
    for pid, p in parts.items():
        gates = {r["gate"] for r in p.extra["qual_rows"]}
        assert gates == {"G1", "G2", "G3", "G4", "G5"}, pid
        assert all(r["source"].startswith("placeholder") for r in rows if r["part_id"] == pid)


def test_sources_for_the_wave_are_its_own():
    used = SRC.apply(None, "beyond")
    assert used["gates"]["source"] != "placeholder"
    assert "cross-field" in used["gates"].get("path", "")
    assert all((N.PARTS[p].extra or {}).get("qual_rows") for p in B.ORDER)


@pytest.mark.parametrize("pid", ["N2-irradiation-capsule", "I3-patient-specific"])
def test_a_conventional_run_of_the_wave_reports_an_ordered_ladder(pid):
    SRC.apply(None, "beyond")
    r = E.Run(pid, "conventional", 1, days=1826)
    out = r.run(P.ARMS["conventional"](r, 1))
    g = out["gates_d"]
    assert out["wave"] == "beyond"
    late = [g[k] for k in out["gate_keys"][2:] if g[k] is not None]
    assert late == sorted(late)


def test_the_conventional_lab_thins_struts_for_pressure_drop():
    """A failing pressure drop thins the CAD struts whatever the measured size ratio; an oversize strut lowers the
    power to a floor, then scales the CAD (a rule that cut power to zero and never touched the struts stalled N1)."""
    c = P.Conventional.__new__(P.Conventional)
    c.u = np.full(9, 0.5)
    c._rule_x("dp", {"r_strut": 1.05})
    assert c.u[8] < 0.5 and c.u[4] == 0.5
    c.u = np.full(9, 0.5)
    c._rule_x("strut_err", {"r_strut": 1.05})
    assert c.u[4] < 0.5 and c.u[8] == 0.5
    c.u = np.full(9, 0.5)
    c.u[4] = 0.2
    c._rule_x("strut_err", {"r_strut": 1.05})
    assert c.u[4] == 0.2 and c.u[8] < 0.5
    c.u = np.full(9, 0.5)
    c._rule_x("wall_dev", {"r_wall": 0.95})
    assert c.u[8] > 0.5


# ---------------------------------------------------------------------------------------- the synthesis's requests
def test_the_labels_follow_the_synthesis():
    """DAL PR 645, C2 and C8: E2's stand-in is PSM's rebuilt 501F-class vane and its first article a trailing-edge
    coupon, the alloy unnamed; I3's anchor is K163579's printed Ti-6Al-4V plate. HIP still follows the material."""
    e2, i3 = N.PARTS["E2-cooled-vane"], N.PARTS["I3-patient-specific"]
    assert "501F-class row-1 vane" in e2.name and "SGT-800 vane 1" in e2.name
    assert e2.ft1_piece.startswith("a trailing-edge coupon with the in-wall cooling (0.6-1 mm channels) and crack "
                                   "coupons")
    assert "ABD-900" not in e2.name + e2.material + e2.facts and e2.facts.startswith("alloy not stated")
    assert i3.facts.startswith("Ti-6Al-4V plate (K163579's printed version)") and "CP Ti plate" not in i3.facts
    assert i3.material.startswith("Ti") and not e2.material.startswith(("Ti", "Inconel"))


def test_a_ten_year_run_is_the_five_year_one_until_day_1826():
    """Breakdowns up to day 1,826 + 500 are drawn as a five-year run draws them; later ones on each station's own
    stream. So the ten-year campaign's report at day 1,826 is the five-year campaign's, field for field."""
    import json
    SRC.apply(None, "beyond")
    r5 = E.Run("E2-cooled-vane", "conventional", 0, days=1826)
    r10 = E.Run("E2-cooled-vane", "conventional", 0, days=3652)
    assert set(r5.F.res) == set(r10.F.res)
    more = 0
    for k in r5.F.res:
        a, b = r5.F.res[k].down, r10.F.res[k].down
        assert b[:len(a)] == a, k
        assert all(t0 >= r5.h_draw for t0, _ in b[len(a):]), k
        more += len(b) - len(a)
    assert more > 0
    o5 = json.loads(json.dumps(r5.run(P.ARMS["conventional"](r5, 0)), default=float))
    o10 = r10.run(P.ARMS["conventional"](r10, 0))
    assert o10["days"] == 3652 and o10["at_draw_d"]["days"] == 1826
    assert {k: v for k, v in o10["at_draw_d"].items()} == {k: v for k, v in o5.items()}


def test_runs_of_five_years_or_less_have_no_snapshot():
    SRC.apply(None, "beyond")
    r = E.Run("N2-irradiation-capsule", "conventional", 1, days=1826)
    assert r.h_draw == (1826 + 500) * E.H and "at_draw_d" not in r.run(P.ARMS["conventional"](r, 1))


def test_the_variant_scores_no_improvement_where_the_tensile_screen_fails():
    """PKGFN_TG: a sample whose tensile-level margin is below go_on's -0.10 counts no improvement; pKGFN as run in
    the grid counts it. Same streams, so the two differ only through the score."""
    SRC.apply(None, "beyond")
    r = E.Run("I1-interbody-cage", "pkgfn_tg", 0, days=60)
    base, var = P.PKGFN(r, 0), P.PKGFN_TG(r, 0)
    part = r.part
    ys, el = part.req["tensile_ys"][0], part.req["tensile_el"][0]
    o = dict(dens=np.full((2, 3), 99.9), defects=np.full((2, 3), 0.01), ys=np.full((2, 3), 1.2 * ys),
             el=np.array([[1.2, 0.85, 0.95], [1.2, 1.2, 0.85]]) * el, margin=np.array([[0.1, -0.15, -0.05],
                                                                                      [0.2, 0.0, -0.15]]))
    best = -0.5
    eb, ev = base._score(o, best), var._score(o, best)
    assert np.allclose(eb, np.mean(np.maximum(o["margin"] - best + base.XI, 0.0), axis=0))
    assert np.allclose(ev, [eb[0], (0.0 + 0.52) / 2, (0.47 + 0.0) / 2])
    assert var.stats["gated"] == 2 and var.stats["scored"] == 6 and base.stats["gated"] == 0
    assert np.array_equal(base.sob, var.sob) and P.ARMS["pkgfn_tg"] is P.PKGFN_TG
