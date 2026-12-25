"""Issue 593 audit: the baseline planners (random, Sobol, heuristic, funnel, expert) and the search space
(twin/spaces.py). Each test states what the code should do. ``xfail(strict=True)`` marks a finding: the test fails on
today's code, and once the bug is fixed the strict mark fails, so whoever fixes it removes the mark. Count scripts
behind the numbers in the docstrings are in ``out/audit593/``."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from twin import policies as P1  # noqa: E402
from twin import spaces as S  # noqa: E402


def _zeros(sp):
    return {e: 0.0 for e in sp.elements}


def _uniform_given_k(sp, n, seed=0):
    """A reference sampler: k drawn as Space.sample draws it (uniform in k_range), then a uniform draw on the feasible
    part of that k's region (which elements, then amounts uniform between the floor and the bound, rejected if any
    rule is broken). No repair, so no projection onto the region's faces."""
    rng = np.random.default_rng(seed)
    out = []
    while len(out) < n:
        k = int(rng.integers(sp.k_range[0], min(sp.k_range[1], len(sp.elements)) + 1))
        for _ in range(10_000):
            on = set(rng.choice(sp.elements, size=k, replace=False))
            d = {e: (sp.floor + rng.random() * (sp.bounds[e][1] - sp.floor)) if e in on else 0.0 for e in sp.elements}
            if not sp.check(d):
                out.append(d)
                break
    return out



# ---------------------------------------------------------------------------------------------- the funnel's proxy
@pytest.mark.xfail(strict=True, reason="issue 593 BASE-2 (low after review): the funnel's aluminum proxy shares the truth's assumed solid-solution coefficients (truth_al.H_SS)")
def test_funnel_al_proxy_is_not_the_truths_strength_model(monkeypatch):
    """BASE-2: the funnel ranks screened designs by a strength proxy. For aluminum its solid-solution coefficients
    (MPa per wt%^0.75) are the truth's ``truth_al.H_SS``, element for element. A second reader found this a shared
    assumption (the truth labels them 'assumed', from the literature), disclosed in TieredMis's docstring, and worth no
    measurable ranking advantage: round 2's mis-specified proxy did as well, and at round 6's pool size the top 24 by
    the exact and a mis-specified proxy score the same true utility (0.469). Kept as a pin, low severity."""
    from twin import truth_al
    monkeypatch.setattr(P1.usgs, "mineral_burden", lambda comp: {"cmdri_log": 0.0, "mbs_lin": 0.0})
    pol = P1.Tiered("flaime_al", 0)
    base = pol.proxy({"Al": 100.0}, {})
    ppt = {"Sc": 300.0, "Zr": 120.0}
    coef = {e: pol.proxy({"Al": 99.0, e: 1.0}, {}) - base - ppt.get(e, 0.0) for e in S.AL.elements}
    same = [e for e in S.AL.elements if abs(coef[e] - truth_al.H_SS[e]) < 1e-9]
    assert len(same) < len(S.AL.elements), f"proxy coefficients equal the truth's for {same}"


@pytest.mark.xfail(strict=True, reason="issue 593 BASE-2 (low after review): the funnel's copper proxy shares the truth's MPa per wt% of Al, Ni and Mn")
def test_funnel_cu_proxy_is_not_the_truths_strength_model():
    """BASE-2: for copper the proxy's MPa per wt% of Al (14) and Mn (6) are the truth's own (truth_cu.CuTruth.strength;
    the code says so itself in TieredMis's docstring). Round 6's 'fast' arm runs this funnel for copper."""
    from twin import truth_cu
    t = truth_cu.CuTruth(0)
    t.f_ys = lambda u: 0.0                       # the truth's smooth random field off, to read its coefficients
    t.f_el = lambda u: 0.0

    def ys(c):
        part = dict(composition=c, thermo=dict(kappa_700=0.0), temper=0.0, beta_prime=0.0, grain_um=1e12,
                    crack_density=0.0, porosity=0.0)
        return t.strength(part)["ys_MPa"]

    pol = P1.Tiered("onr_cu", 0)
    out = {"beta_900": 0.0}
    truth = {e: ys({"Cu": 99.0, e: 1.0}) - ys({"Cu": 100.0}) for e in ("Al", "Mn")}
    proxy = {e: pol.proxy({"Cu": 99.0, e: 1.0}, out) - pol.proxy({"Cu": 100.0}, out) for e in ("Al", "Mn")}
    assert not all(abs(truth[e] - proxy[e]) < 1e-6 for e in truth), (truth, proxy)


@pytest.mark.xfail(strict=True, reason="issue 593 BASE-3 (low after review): the funnel's 'screen complete' test counts the HPC stream's sims")
def test_funnel_shortlists_only_after_its_own_screen():
    """BASE-3: the funnel screens its own 256 designs, then makes its shortlist ``when the screen is complete``
    (policies3._Tiered3). Its completeness test counts every visible open-CALPHAD result, the HPC stream's too, so
    with the stream on the gate does nothing. Ranking the stream is round 6's documented design (notes, round 6,
    section 4), and in the seed-0 logs nothing was made before the funnel's own screen came back, so a fix changes at
    most the first shortlist of 24 (second reader). In round 6, 2-11 of each run's copper designs came from its own
    screen and 37 to 1,931 from the stream, about its 3 % share of the visible pool (base_count_funnel_stream.py)."""
    from twin.opt import policies3 as P3
    pol = P3.Tiered3("onr_cu", 0)
    first = pol.propose(dict(sims=[]), 4)
    assert len(first) == len(pol.cands) == pol.N_SCREEN
    stream = S.CU.sample(300, seed=5)
    ok = dict(liquidus_C=1100.0, solidus_C=1050.0, freezing_range_K=50.0, beta_900=0.0, kappa_700=0.0)
    designs, inputs = {}, {}
    sims = []
    for i, d in enumerate(stream):
        did = 10_000 + i
        designs[did], inputs[did] = S.CU.composition(d), d
        sims.append(dict(kind="sim_open", design=did, proc={}, out=ok, t=1.0, stream=True))
    v = dict(sims=sims, designs=designs, design_inputs=inputs, lots={}, builds={}, deposits={}, inflight=0,
             wip=10 ** 6, vertical=True, large_g=1000.0)
    acts = pol.propose(v, 4)
    made = [a for a in acts if a.get("kind") == "powder"]
    assert not any(a["design"] is inputs[did] for a in made for did in inputs), \
        "the funnel made stream designs before its own screen came back"


# ---------------------------------------------------------------------------------------------- sampling
@pytest.mark.xfail(strict=True, reason="issue 593 SPACE-1: Space.sample repairs instead of rejecting, piling mass on the caps")
def test_space_sample_puts_no_mass_on_the_repairs_faces():
    """SPACE-1: Space.sample repairs instead of rejecting, so it piles probability on faces a uniform sampler of the
    constrained region gives zero mass: about 10 % of aluminum designs sit exactly on the 15 wt% solute cap, and for
    copper 13 % have Si exactly 0.1, 13 % Fe exactly 2.3, and 28 % of those over 7 % Al have Ni exactly equal to Fe."""
    al = S.AL.sample(2000, seed=3)
    at_cap = np.mean([abs(sum(d[e] for e in S.AL.elements) - (100.0 - S.AL.min_balance)) < 1e-6 for d in al])
    cu = S.CU.sample(2000, seed=3)
    si01 = np.mean([abs(d["Si"] - 0.1) < 1e-12 for d in cu])
    fe23 = np.mean([abs(d["Fe"] - 2.3) < 1e-12 for d in cu])
    assert at_cap < 0.01 and si01 < 0.01 and fe23 < 0.01, (at_cap, si01, fe23)


@pytest.mark.xfail(strict=True, reason="issue 593 SPACE-1: copper samples are not uniform on the constrained region")
def test_space_sample_cu_matches_a_uniform_sampler():
    """SPACE-1: the repair keeps high-Al copper draws (dropping their Cr, Nb and Si) that a uniform sampler of the
    region would reject: Space.sample's mean Al is about 2.4 times the uniform reference's (2.0 vs 0.8 wt%), and Nb is
    on in 30 % of designs instead of 58 %. Every planner's candidates come from this sampler (random, Sobol, the GP
    pool's global half, the funnel's screen and the HPC stream that BOFN, pKGFN and the funnel pick from)."""
    a = S.CU.sample(2000, seed=3)
    b = _uniform_given_k(S.CU, 2000, seed=3)
    ma, mb = np.mean([d["Al"] for d in a]), np.mean([d["Al"] for d in b])
    na, nb = np.mean([d["Nb"] > 0 for d in a]), np.mean([d["Nb"] > 0 for d in b])
    assert abs(ma / mb - 1) < 0.25 and abs(na / nb - 1) < 0.25, (ma, mb, na, nb)


@pytest.mark.xfail(strict=True, reason="issue 593 BASE-4: kind='sobol' is Sobol only in its process settings")
def test_sobol_kind_is_space_filling_in_composition():
    """BASE-4: kind='sobol' takes only the amounts and process settings from the Sobol point; which elements are on
    (and how many) comes from a pseudo-random stream, and rejected draws use up Sobol points. In the composition
    coordinates its discrepancy is the same as kind='random' (ratio 0.92-1.0); only the process coordinates keep
    Sobol's advantage (ratio about 0.25)."""
    from scipy.stats import qmc
    for sp in (S.AL, S.CU):
        ne = len(sp.elements)
        X = {kind: np.array([sp.encode(d) for d in sp.sample(256, seed=1000, kind=kind)])[:, :ne]
             for kind in ("random", "sobol")}
        r = qmc.discrepancy(X["sobol"]) / qmc.discrepancy(X["random"])
        assert r < 0.8, (sp.key, r)


# ---------------------------------------------------------------------------------------------- the space's rules
@pytest.mark.xfail(strict=True, reason="issue 593 SPACE-2: Space.check does not enforce k_range")
def test_check_enforces_aluminum_k_range():
    """SPACE-2: k_range (2-8 alloying elements for aluminum, from FLAIME's ternary-to-9-component plan) is only how
    Space.sample draws; Space.check accepts a binary alloy. The heuristic and the expert make 1-element aluminum
    designs (16 of 4,041 and 14 of 473 made in round 6's seed-0 logs; count_k_range.py), and policies2.REF_ALLOYS
    itself starts every model-based arm from Al-1Zr, outside the space."""
    d = {**_zeros(S.AL), "Zr": 1.0}
    assert S.AL.check(d), "a 1-element aluminum design passes Space.check"


@pytest.mark.xfail(strict=True, reason="issue 593 SPACE-3: repair() can return designs check() rejects")
def test_repair_returns_a_feasible_design():
    """SPACE-3: repair() can return a design check() rejects: the aluminum group caps scale an element below the
    0.05 wt% floor without zeroing it, and copper's total-solute scaling can take Al below 1.5 % with Fe still over
    2.3. Space.sample and decode() then reject the draw (a further bias); callers that trust repair() would get an
    infeasible design."""
    a = S.AL.repair({**_zeros(S.AL), "Mg": 5.0, "Zn": 8.0, "Li": 0.06, "Si": 1.0})
    c = S.CU.repair({**_zeros(S.CU), "Ni": 30.0, "Al": 1.6, "Fe": 4.5, "Mn": 4.0})
    assert not S.AL.check(a) and not S.CU.check(c), (S.AL.check(a), S.CU.check(c))


@pytest.mark.xfail(strict=True, reason="issue 593 SPACE-4: check() ignores process settings")
def test_check_validates_process_settings():
    """SPACE-4 (low): check() looks at the composition only; a process setting outside its range passes."""
    d = {**_zeros(S.AL), "Si": 10.0, "Mg": 0.35, **P1.AL_PROC, "superheat_K": 1000.0}
    assert S.AL.check(d), "superheat 1000 K passes Space.check"


# ---------------------------------------------------------------------------------------------- process settings
@pytest.mark.xfail(strict=True, reason="issue 593 BASE-5: the heuristic never moves its process settings")
def test_heuristic_keeps_the_process_settings_that_worked():
    """BASE-5: the heuristic is documented as "keeping the process settings that worked". Its prints test only the
    bars at the design's own settings (``bars_at=0``; the eight perturbed cubes are measured and never used) and a
    child copies its parent's design settings, so every heuristic design carries proc0 (policies.AL_PROC /
    CU_PROC, the same dicts as truth_al/truth_cu.reference_table's calibration point) for the whole campaign. Here the
    best measured alloy's densest cube used other LPBF settings; the child still gets proc0's."""
    from twin.opt import policies2 as P2
    pol = P2.Heuristic("flaime_al", 0)
    comp_in = {**_zeros(S.AL), "Si": 10.0, "Mg": 0.35, **P1.AL_PROC}
    better = dict(P1.AL_PROC, P_W=380.0, v_mm_s=1400.0)
    cubes = [dict(params=dict(P1.AL_PROC), rel_density=0.996, crack_density=0.01)] + \
            [dict(params=dict(P1.AL_PROC, P_W=150.0 + 10 * i), rel_density=0.95, crack_density=0.2) for i in range(7)] + \
            [dict(params=better, rel_density=0.999, crack_density=0.0)]
    v = dict(key="flaime_al", now_h=100.0, budget_left=1e12, designs={0: S.AL.composition(comp_in)},
             design_inputs={0: comp_in}, lots={}, deposits={}, sims=[], inflight=0, wip=10 ** 6, vertical=True,
             builds={0: dict(id=0, lot=0, design=0, measured=cubes, bars_at=0, _asked=True)},
             tests=[dict(build=0, design=0, measured=dict(ys_MPa=320.0, el_pct=9.0), params=cubes[0]["params"])])
    acts = pol.propose(v, 4)                       # three reference alloys first, then a child of the best alloy
    child = acts[-1]["design"]
    assert abs(child["P_W"] - better["P_W"]) < 1e-9 and abs(child["v_mm_s"] - better["v_mm_s"]) < 1e-9, \
        {k: child[k] for k in ("P_W", "v_mm_s")}
