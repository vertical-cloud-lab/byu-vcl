"""Audit 594 (baselines: random, Sobol, heuristic, funnel, expert, and the search space).

Tests marked ``xfail(strict=True)`` assert the CORRECT behavior and fail on the code as audited (commit 3e701f36):
each one turns into an unexpected pass, and so into a red test, when its finding is fixed. Unmarked tests are things
the audit checked and found correct. Deterministic, no network, nothing written to disk; no campaign is run (planners
are called on synthetic views, the truth's functions are called directly).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
try:                                       # run from outside the repository (the audit's own directory)
    import twin  # noqa: F401
except ImportError:
    sys.path.insert(0, "/home/runner/work/byu-vcl/byu-vcl/vertical-lab")

import math  # noqa: E402
import types  # noqa: E402

import numpy as np  # noqa: E402
import pytest  # noqa: E402

from twin import campaign as C  # noqa: E402
from twin import physics, seeding, spaces, truth_al, truth_cu, usgs  # noqa: E402
from twin import policies as P1  # noqa: E402
from twin.opt import expert6 as X  # noqa: E402
from twin.opt import policies2 as P2  # noqa: E402
from twin.opt import policies3 as P3  # noqa: E402

KEYS = ("flaime_al", "onr_cu")


def dkey(sp, d):
    """The engine's design key (Campaign.design_id): the composition rounded to 3 decimals."""
    return tuple(round(d.get(e, 0.0), 3) for e in sp.elements)


def n_on(sp, d):
    return sum(1 for e in sp.elements if d.get(e, 0.0) > 0)


def empty_view(**kw):
    v = dict(lots={}, builds={}, deposits={}, tests=[], designs={}, design_inputs={}, sims=[], budget_left=1e9,
             inflight=0, wip=4, now_h=0.0)
    v.update(kw)
    return v


def proc0(key):
    return P1.AL_PROC if key == "flaime_al" else P1.CU_PROC


def ref_design(key, wt):
    sp = spaces.SPACES[key]
    return sp.repair({**{e: 0.0 for e in sp.elements}, **wt, **proc0(key)})


def truth_of(key):
    return truth_al.AlTruth(0) if key == "flaime_al" else truth_cu.CuTruth(0)


def screened_view(pol, key, cands):
    """A view in which every one of the funnel's screened designs has its open-CALPHAD result back."""
    sp, t = spaces.SPACES[key], truth_of(key)
    v = empty_view()
    for i, d in enumerate(cands):
        comp = sp.composition(d)
        v["designs"][i] = comp
        v["design_inputs"][i] = d
        v["sims"].append(dict(kind=pol.sim_kind, design=i, out=t.sim_open(comp)))
    return v


# ============================================================================================ heuristic (B1)
@pytest.mark.xfail(strict=True, reason="audit 594 B1: Heuristic.mutate returns its parent unchanged in 20-41 % of calls "
                                       "(a step down on an element that is off, a step up at the bound), and propose() "
                                       "makes that child: 33-41 % of the heuristic's aluminum lots are repeats")
@pytest.mark.parametrize("key", KEYS)
def test_heuristic_child_differs_from_parent(key):
    sp = spaces.SPACES[key]
    for wt in P2.REF_ALLOYS[key]:
        h = P2.Heuristic(key, seed=0)
        parent = ref_design(key, wt)
        kids = [h.mutate(parent) for _ in range(1000)]
        same = sum(1 for c in kids if c is not None and dkey(sp, c) == dkey(sp, parent))
        assert same == 0, f"{same} of 1000 children of {wt} are the parent itself"


@pytest.mark.xfail(strict=True, reason="audit 594 B1: the heuristic keeps no record of what it has made; on an empty view "
                                       "its first 40 powders already repeat designs")
@pytest.mark.parametrize("key", KEYS)
def test_heuristic_does_not_propose_a_design_twice(key):
    sp = spaces.SPACES[key]
    h = P2.Heuristic(key, seed=0)
    acts = h.propose(empty_view(), 40)
    keys = [dkey(sp, a["design"]) for a in acts if a["kind"] == "powder"]
    assert len(keys) == 40
    assert len(set(keys)) == len(keys), f"{len(keys) - len(set(keys))} of {len(keys)} powders repeat a design"


# ============================================================================================ expert (B2)
@pytest.mark.xfail(strict=True, reason="audit 594 B2: Expert._next runs out of moves (one factor at 0.2/0.1/0.05, three "
                                       "families, then two-factor draws at the leftover 0.05 step that only revisit what "
                                       "was tried); with no better result it chooses nothing after week 14 (copper) or "
                                       "38 (aluminum), for the rest of a five-year run")
def test_expert_keeps_choosing_compositions():
    key = "onr_cu"
    ex = X.Expert(key, seed=0)
    ex.bind({"meeting": dict(h=13.0, days=(4,), every_w=1)}, truth_of(key).sim_open)
    v = empty_view()
    per = []
    for week in range(40):
        n0 = ex.counts["chosen"]
        ex._choose(v, week * 168.0 + 4 * 24.0 + 13.0)
        per.append(ex.counts["chosen"] - n0)
        ex.queue.clear()
        ex.unstarted.clear()               # every chosen composition is started before the next meeting
    assert sum(per[20:]) > 0, f"nothing chosen in weeks 21-40 (chosen per meeting: {per})"


# ============================================================================================ funnel (B3, B4, B6, B7)
@pytest.mark.xfail(strict=True, reason="audit 594 B3: Tiered._shortlist falls back to `v['sims'][:KEEP]` when no unmade "
                                       "design passes the screen (policies.py:219), so the round-3 funnel makes the "
                                       "designs its own screen rejected (68 % of its aluminum designs in round 3b)")
def test_funnel_makes_only_designs_that_pass_its_screen():
    key = "flaime_al"
    pol = P3.Tiered3(key, 0)
    sims = pol.propose(empty_view(), 24)
    assert len(sims) == pol.N_SCREEN and all(a["kind"] == "sim_open" for a in sims)
    v = screened_view(pol, key, [a["design"] for a in sims])
    made = []
    for _ in range(8):                                     # 8 x 24 = 192 of the 256 screened designs
        for a in pol.propose(v, 24):
            if a["kind"] == "powder":
                made.append(a["design"])
            else:                                          # it asked for more simulations instead: fine, stop here
                break
    sp, t = spaces.SPACES[key], truth_of(key)
    bad = sum(1 for d in made if not pol.passes(t.sim_open(sp.composition(d)), sp.composition(d)))
    assert made and bad == 0, f"{bad} of {len(made)} designs the funnel made fail its own screen"


@pytest.mark.xfail(strict=True, reason="audit 594 B4: the funnel ranks every sim_open record in view, the HPC stream's "
                                       "included (rounds 5-6: 8,192 visible, 4,096 new a day), so it is not 'screen 256, "
                                       "keep 24': 0.1-2 % of the copper designs it made in round 6 came from its own screen")
def test_funnel_shortlist_comes_from_its_own_screen():
    key = "onr_cu"
    sp, t = spaces.SPACES[key], truth_of(key)
    pol = P3.Tiered3(key, 0)
    sims = pol.propose(empty_view(), 24)
    v = screened_view(pol, key, [a["design"] for a in sims])
    own = {dkey(sp, a["design"]) for a in sims}
    for j, d in enumerate(sp.sample(2000, seed=123)):       # the stream's candidates, as round6.py:962-963 adds them
        i = 10_000 + j
        comp = sp.composition(d)
        v["designs"][i], v["design_inputs"][i] = comp, d
        v["sims"].append(dict(kind="sim_open", design=i, out=t.sim_open(comp), stream=True))
    made = [a["design"] for a in pol.propose(v, 24) if a["kind"] == "powder"]
    foreign = sum(1 for d in made if dkey(sp, d) not in own)
    assert made and foreign == 0, f"{foreign} of {len(made)} shortlisted designs were never screened by the funnel"


@pytest.mark.xfail(strict=True, reason="audit 594 B6: rounds 1-2, Tiered.propose rebuilds the same shortlist when it is "
                                       "empty (policies.py:242-243) and makes the same designs again: 23 aluminum designs "
                                       "in 152-325 lots in round 2's logs")
def test_round2_funnel_does_not_remake_its_shortlist():
    key = "flaime_al"
    sp = spaces.SPACES[key]
    pol = P1.Tiered(key, 0)
    pol.propose(empty_view(), 4)                           # starts the screen
    v = screened_view(pol, key, pol.cands)
    first = [dkey(sp, a["design"]) for a in pol.propose(v, 24) if a["kind"] == "powder"]
    second = [dkey(sp, a["design"]) for a in pol.propose(v, 24) if a["kind"] == "powder"]
    assert len(first) == 24
    again = len(set(first) & set(second))
    assert again == 0, f"{again} of the first 24 designs are proposed again"


@pytest.mark.xfail(strict=True, reason="audit 594 B6: rounds 1-2, Tiered.propose slices its pending simulations by the "
                                       "number of results back, not the number requested (policies.py:239), so "
                                       "simulations in flight are requested again (279 run for 256 designs)")
def test_round2_funnel_requests_each_simulation_once():
    key = "flaime_al"
    pol = P1.Tiered(key, 0)
    a1 = pol.propose(empty_view(), 4)                      # requests cands[0:4]
    v = screened_view(pol, key, pol.cands[:2])             # two results back, two still running
    v["inflight"] = 2
    a2 = pol.propose(v, 2)
    asked = [id(a["design"]) for a in a1 + a2 if a["kind"].startswith("sim")]
    assert len(asked) == len(set(asked)), "a simulation in flight was requested again"


@pytest.mark.xfail(strict=True, reason="audit 594 B7: the funnel's aluminum proxy is the truth's own solid-solution "
                                       "table (truth_al.H_SS, 15 of 15 coefficients and the 0.75 exponent), and the "
                                       "copper proxy's 14/2.6/6 are truth_cu.CuTruth.strength's (truth_cu.py:224)")
def test_funnel_proxy_is_not_the_truths_coefficients():
    pol = P1.Tiered("flaime_al", 0)
    base = pol.proxy({"Al": 100.0}, {})
    got = {}
    for e in spaces.AL.elements:
        b = usgs.mineral_burden({"Al": 99.0, e: 1.0})["cmdri_log"]
        got[e] = pol.proxy({"Al": 99.0, e: 1.0}, {}) + 3000 * b - (300 if e == "Sc" else 120 if e == "Zr" else 0)
    b0 = usgs.mineral_burden({"Al": 100.0})["cmdri_log"]
    assert abs(base + 3000 * b0) < 1e-9
    same = sum(1 for e in spaces.AL.elements if abs(got[e] - truth_al.H_SS[e]) < 1e-6)
    assert same < len(spaces.AL.elements), f"{same} of {len(spaces.AL.elements)} proxy coefficients equal truth_al.H_SS"


# ============================================================================================ fairness (B5, B10)
@pytest.mark.xfail(strict=True, reason="audit 594 B5: random, Sobol and the funnel draw all process settings at random; "
                                       "the heuristic, the expert and the BO seeds use policies.AL_PROC / CU_PROC, which "
                                       "are the truth's own calibration point (truth_al.py:253, truth_cu.py:280). On "
                                       "aluminum that is 6.0 % against 0.5 % of parts with utility above 0")
@pytest.mark.parametrize("name", ["random", "sobol"])
def test_baselines_start_from_the_same_process_settings(name):
    key = "flaime_al"
    pol = P2.make(name, key, 0)
    acts = [a for a in pol.propose(empty_view(), 4) if a["kind"] == "powder"]
    heur = [a for a in P2.make("heuristic", key, 0).propose(empty_view(), 4) if a["kind"] == "powder"]
    p_h = {k: heur[0]["design"][k] for k in proc0(key)}
    assert all(abs(acts[0]["design"][k] - p_h[k]) < 1e-9 for k in p_h), "the first design's process settings differ"


@pytest.mark.xfail(strict=True, reason="audit 594 B10: Sobol and Heuristic never read `common_seeds`, and make3 drops "
                                       "`seeding` for the funnel, so 'every policy starts from the same seed set' holds "
                                       "only for random, GP-BO and BOFN")
@pytest.mark.parametrize("name", ["sobol", "heuristic"])
def test_common_seed_set_reaches_every_baseline(name):
    key = "onr_cu"
    sp = spaces.SPACES[key]
    common = {dkey(sp, ref_design(key, c)) for _, c in seeding.seeds("dal275", key)}
    pol = P2.make(name, key, 0, None, "dal275")
    first = [dkey(sp, a["design"]) for a in pol.propose(empty_view(), len(common)) if a["kind"] == "powder"]
    assert set(first) == common


@pytest.mark.parametrize("key", KEYS)
def test_common_seeds_are_feasible_as_given_to_the_policies(key):
    """Two DAL275 seeds are stored outside the bounds (Al S2: Fe 1.87, Zr 1.03; Cu S2: Al 10) and say so in their
    labels ("projected onto the box"); `make` repairs every seed before a policy sees it, and what it hands over is
    feasible."""
    sp = spaces.SPACES[key]
    for name, c in seeding.seeds("dal275", key):
        raw = {**{e: 0.0 for e in sp.elements}, **c}
        assert not sp.check(sp.repair({**raw, **proc0(key)})), name
        if sp.check(raw):
            assert "project" in name


# ============================================================================================ the space (B8, B9, B12)
@pytest.mark.xfail(strict=True, reason="audit 594 B8: CuSpace._fix clamps instead of redrawing, so Space.sample has lumps "
                                       "of probability at exact values (Si = 0.1 in 13.8 % of copper designs, Fe = 2.3 in "
                                       "12.9 %) and 5.7 % of 20,000 samples are a design already drawn (Cu-0.1Si 403 times)")
def test_copper_sample_has_no_lumps_or_repeats():
    sp = spaces.CU
    ds = sp.sample(4000, seed=5)
    si = np.array([d["Si"] for d in ds])
    fe = np.array([d["Fe"] for d in ds])
    assert np.mean(si == 0.1) < 0.005 and np.mean(fe == 2.3) < 0.005
    assert len({dkey(sp, d) for d in ds}) == len(ds)


@pytest.mark.xfail(strict=True, reason="audit 594 B9: the reference alloy Al-1Zr has one alloying element; AL.k_range is "
                                       "(2, 8), so the heuristic, the expert and every BO seed start outside the space "
                                       "the sampler draws from")
def test_aluminum_reference_alloys_are_inside_k_range():
    sp = spaces.AL
    ks = [n_on(sp, ref_design("flaime_al", wt)) for wt in P2.REF_ALLOYS["flaime_al"]]
    assert all(sp.k_range[0] <= k <= sp.k_range[1] for k in ks), ks


def test_copper_reference_alloys_are_inside_k_range():
    sp = spaces.CU
    ks = [n_on(sp, ref_design("onr_cu", wt)) for wt in P2.REF_ALLOYS["onr_cu"]]
    assert all(sp.k_range[0] <= k <= sp.k_range[1] for k in ks), ks


@pytest.mark.xfail(strict=True, reason="audit 594 B12: the copper liquidus cap of 1250 degC (spaces.py:13-14: 'the "
                                       "CALPHAD node predicts it and the atomizer enforces it (twin/truth.py)', a file "
                                       "that does not exist) is applied only by the funnel's screen and, through it, the "
                                       "expert; Space.check and the engine have no such rule, so random, Sobol, the "
                                       "heuristic and the BO pools make designs above it (16 % of the sample)")
def test_liquidus_cap_applies_to_every_arm():
    sp, t = spaces.CU, truth_cu.CuTruth(0)
    pol = P2.make("sobol", "onr_cu", 0)
    pol.propose(empty_view(), 1)
    designs = pol.design_list[:300]
    over = sum(1 for d in designs if t.sim_open(sp.composition(d))["liquidus_C"] > 1250.0)
    assert over == 0, f"{over} of {len(designs)} designs on the Sobol arm's list have a calculated liquidus above 1250 degC"


# ============================================================================================ utility (B13, B14)
@pytest.mark.xfail(strict=True, reason="audit 594 B13: planners gate the mineral burden at a rounded 0.174; the engine "
                                       "at 0.10 x Scalmalloy's = 0.174303, so a planner scores 0 for alloys the engine "
                                       "counts (0.065 % of sampled designs)")
def test_planner_and_engine_use_the_same_mineral_gate():
    ref_m = usgs.mineral_burden({"Al": 94.4, "Mg": 4.6, "Sc": 0.7, "Zr": 0.3})["mbs_lin"]
    lo, hi = 0.0, 0.8
    for _ in range(60):                                    # an Al-Sc binary whose burden sits between the two gates
        x = 0.5 * (lo + hi)
        m = usgs.mineral_burden({"Al": 100.0 - x, "Sc": x})["mbs_lin"]
        lo, hi = (x, hi) if m < 0.17415 else (lo, x)
    comp = {"Al": 100.0 - lo, "Sc": lo}
    m = usgs.mineral_burden(comp)["mbs_lin"]
    assert 0.174 < m <= 0.10 * ref_m                       # the engine's gate passes it (campaign.py:876)
    assert P1.al_obs_utility(300.0, 10.0, comp, 0.999, True) > 0
    assert P2.al_cfactor(comp) > 0


@pytest.mark.xfail(strict=True, reason="audit 594 B14: planners score copper corrosion against ref_rate = 9.0 um/yr on "
                                       "the measured 30-day rate; the reference alloy's own 30-day rate in the truth is "
                                       "10.05, and the engine scores the long-term rate against 6.65 (CuTruth(0) for "
                                       "every seed)")
def test_copper_planner_reference_is_the_reference_alloys_rate():
    from twin.instruments.corrosion import _r30
    t = truth_cu.CuTruth(0)
    comp = {"Ni": 30.0, "Fe": 0.6, "Mn": 0.6, "Cu": 68.8}
    c = t.corrosion(dict(composition=comp, thermo=t.thermo(comp), porosity=0.003, beta_prime=0.0, temper=0.5))
    r30 = _r30(c["rate_um_yr"], c["early_rate_um_yr"], c["film_days"], 30.0)
    import inspect
    planner_ref = inspect.signature(P1.cu_obs_utility).parameters["ref_rate"].default
    assert abs(planner_ref - r30) / r30 < 0.02, (planner_ref, r30)


# ============================================================================================ verified correct
@pytest.mark.parametrize("key", KEYS)
def test_sample_is_feasible_and_inside_k_range(key):
    sp = spaces.SPACES[key]
    for kind in ("random", "sobol"):
        ds = sp.sample(1500, seed=3, kind=kind)
        assert len(ds) == 1500
        assert all(not sp.check(d) for d in ds)
        assert all(1 <= n_on(sp, d) <= sp.k_range[1] for d in ds)
        assert all(v.lo - 1e-9 <= d[v.name] <= v.hi + 1e-9 for d in ds for v in sp.process)


@pytest.mark.parametrize("key", KEYS)
def test_sobol_process_settings_are_a_real_sobol_set(key):
    """kind='sobol': the process settings are the scrambled Sobol points themselves (no draw is rejected), so their
    discrepancy is the plain Sobol set's and well under a random sample's."""
    from scipy.stats import qmc
    sp = spaces.SPACES[key]
    ne = len(sp.elements)
    enc = lambda ds: np.array([sp.encode(d) for d in ds])[:, ne:]              # noqa: E731
    s = qmc.discrepancy(np.clip(enc(sp.sample(512, seed=1000, kind="sobol")), 0, 1))
    r = qmc.discrepancy(np.clip(enc(sp.sample(512, seed=1000, kind="random")), 0, 1))
    plain = qmc.discrepancy(qmc.Sobol(sp.dim, scramble=True, seed=1000).random(512)[:, ne:])
    assert abs(s - plain) < 1e-6 * max(plain, 1e-12) + 1e-9
    assert s < 0.5 * r


@pytest.mark.parametrize("key", KEYS)
def test_encode_decode_round_trip_on_sampled_designs(key):
    sp = spaces.SPACES[key]
    for d in sp.sample(500, seed=9):
        back = sp.decode(sp.encode(d))
        assert dkey(sp, back) == dkey(sp, d)
        assert all(abs(back[v.name] - d[v.name]) <= 1e-6 * max(1.0, abs(d[v.name])) for v in sp.process)


@pytest.mark.parametrize("key", KEYS)
def test_default_settings_are_inside_the_process_box(key):
    sp = spaces.SPACES[key]
    assert all(v.lo <= proc0(key)[v.name] <= v.hi for v in sp.process)
    assert {v.name for v in sp.process} == set(proc0(key))


def test_aluminum_planner_utility_equals_engine_score_away_from_the_gate():
    """Same thresholds (150-400 MPa, 2-15 %, the CMDRI reference) in policies.al_obs_utility, policies2.al_u and
    Campaign._al_score, for a sound part with a low mineral burden."""
    comp = {"Al": 89.65, "Si": 10.0, "Mg": 0.35}
    part = dict(composition=comp, rel_density=0.998, crack_free=True)
    for ys, el in ((180.0, 4.0), (286.0, 6.9), (420.0, 16.0)):
        u_eng, det = C.Campaign._al_score(None, part, dict(ys_MPa=ys, el_pct=el))
        assert det["feasible"]
        assert abs(P1.al_obs_utility(ys, el, comp, 0.998, True) - u_eng) < 1e-12
        assert abs(float(P2.al_u(ys, el, P2.al_cfactor(comp), 0.998, 0.0)) - u_eng) < 1e-12


def test_copper_planner_formulas_agree_with_each_other():
    for ys, el, r30, ni in ((150.0, 30.0, 8.0, 10.0), (350.0, 12.0, 15.0, 4.5), (90.0, 40.0, 30.0, 30.0)):
        a = P1.cu_obs_utility(ys, el, r30, ni, 0.995, True)
        b = float(P2.cu_u(ys, el, r30, ni, 0.995, 0.0))
        assert abs(a - b) < 1e-12


@pytest.mark.parametrize("key", KEYS)
def test_heuristic_starts_from_the_reference_alloys_at_the_defaults(key):
    sp = spaces.SPACES[key]
    acts = P2.make("heuristic", key, 0).propose(empty_view(), 3)
    assert [dkey(sp, a["design"]) for a in acts] == [dkey(sp, ref_design(key, wt)) for wt in P2.REF_ALLOYS[key]]
    assert all(abs(a["design"][k] - x) < 1e-12 for a in acts for k, x in proc0(key).items())


@pytest.mark.parametrize("key", KEYS)
def test_funnel_variants_screen_the_same_designs(key):
    """TieredMis and the two ablations draw the plain funnel's 256 designs for the same seed (their extra random
    streams are separate), so only the ranking differs."""
    sp = spaces.SPACES[key]
    base = [dkey(sp, a["design"]) for a in P3.make3("tiered", key, 3).propose(empty_view(), 24)]
    assert len(base) == 256
    for name in ("tiered_mis", "tiered_screen", "tiered_proxy"):
        assert [dkey(sp, a["design"]) for a in P3.make3(name, key, 3).propose(empty_view(), 24)] == base


@pytest.mark.parametrize("key", KEYS)
def test_open_calphad_given_to_the_expert_is_the_open_database(key):
    """round6g binds `c.truth.sim_open` to the expert: that is the open-database model, not the truth's (it differs
    from the truth's thermodynamics, and is the same for every truth seed)."""
    sp = spaces.SPACES[key]
    d = sp.sample(50, seed=4)
    t0 = truth_al.AlTruth(0) if key == "flaime_al" else truth_cu.CuTruth(0)
    t5 = truth_al.AlTruth(5) if key == "flaime_al" else truth_cu.CuTruth(5)
    lk = "T_liquidus_C" if key == "flaime_al" else "liquidus_C"
    assert all(t0.sim_open(sp.composition(x)) == t5.sim_open(sp.composition(x)) for x in d)
    assert any(abs(t0.sim_open(sp.composition(x))["liquidus_C"] - t0.thermo(sp.composition(x))[lk]) > 1.0 for x in d)


def test_engine_copper_reference_rate_value():
    """The engine's copper reference (the long-term rate of C71500 in CuTruth(0)) is 6.65 um/yr."""
    ref = C.Campaign._cu_ref_rate(types.SimpleNamespace())
    assert math.isclose(ref, 6.653, abs_tol=0.01)
