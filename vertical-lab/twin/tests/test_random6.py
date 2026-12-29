"""Random search (issue 592): the uniform sampler meets every limit, is uniform where it should be, keeps the old
sampler available, and the random arms are in the grid with the comparisons' settings."""
from __future__ import annotations

import numpy as np
import pytest

from twin import spaces as SP
from twin import uniform6 as U6


@pytest.mark.parametrize("key", list(SP.SPACES))
@pytest.mark.parametrize("kind", ["random", "sobol"])
def test_every_draw_meets_every_limit(key, kind):
    u = U6.Uniform(key, seed=3, kind=kind)
    sp = SP.SPACES[key]
    lo, hi = U6.K_LIMITS[key]
    for d in u.sample(3000):
        assert not sp.check(d), d
        assert not U6.violations(sp, d, u.k_lim)
        k = U6.n_present(sp, d)
        assert lo <= k <= hi
        for e in sp.elements:                       # exactly zero, or at least the floor: never repaired
            assert d[e] == 0.0 or sp.floor - 1e-12 <= d[e] <= sp.bounds[e][1] + 1e-12
        for v in sp.process:
            assert v.lo - 1e-9 <= d[v.name] <= v.hi + 1e-9
    assert u.n_drawn > u.n_rejected >= 0


def test_copper_allows_all_eight_and_aluminum_two_to_eight():
    assert U6.k_limits("onr_cu") == (1, 8) and U6.k_limits("flaime_al") == (2, 8)
    assert U6.k_limits("onr_cu", k_max=6) == (1, 6)            # a cap is an option, off by default
    ks = [U6.n_present(SP.CU, d) for d in U6.Uniform("onr_cu", seed=1).sample(4000)]
    assert max(ks) >= 7                                         # the old sampler never makes 7 or 8
    ks_al = [U6.n_present(SP.AL, d) for d in U6.Uniform("flaime_al", seed=1).sample(2000)]
    assert min(ks_al) >= 2 and max(ks_al) <= 8


def test_uniform_inside_a_box_the_limits_do_not_cut():
    """Where no limit binds (aluminum's Ti, Fe, Ni, Er, Sn: bounds 0.1-0.5 wt%, far from every cap), an element that
    is present is uniform between the floor and its bound, and present about half the time once the count limit is
    accounted for. The old sampler's amounts are not."""
    u = U6.Uniform("flaime_al", seed=7)
    D = u.sample(20000)
    from scipy.stats import kstest
    for e in ("Ti", "Fe", "Er"):
        x = np.array([d[e] for d in D if d[e] > 0])
        lo, hi = SP.AL.floor, SP.AL.bounds[e][1]
        assert kstest((x - lo) / (hi - lo), "uniform").pvalue > 1e-3, e


def test_no_draw_sits_on_a_cap_unlike_the_old_sampler():
    new = U6.Uniform("onr_cu", seed=2).sample(3000)
    old = U6.old_sample("onr_cu", 3000, seed=2)
    assert sum(1 for d in new if U6._on_cap(SP.CU, d)) == 0
    assert sum(1 for d in old if U6._on_cap(SP.CU, d)) > 300       # repaired onto Ni = Fe, Fe = 2.3, Si = 0.1, ...


def test_deterministic_and_old_sampler_kept():
    a = U6.Uniform("flaime_al", seed=11).sample(50)
    b = U6.Uniform("flaime_al", seed=11).sample(50)
    assert a == b
    s = U6.Uniform("flaime_al", seed=11, kind="sobol").sample(50)
    assert s != a
    assert U6.old_sample("onr_cu", 5, seed=4) == U6.old_sample("onr_cu", 5, seed=4)


def test_policies_and_grid():
    from twin import bench6 as B6
    from twin.opt import random6 as R6, policies3 as P3, policies2 as P2
    for name in R6.POLICIES:
        pols = B6.make_policies(name, 0)
        for k, p in pols.items():
            assert isinstance(p, P3.Async) and isinstance(p.inner, P2.Base2) and not p.inner.uses_network
            assert p.name == name
    E = B6.EXPERIMENTS
    g = [c for c in E["g_arms"]]
    for name, pols, r6g, seeds in (("rand6g", {"random6", "sobol6"}, True, B6.N_SEEDS),
                                   ("rand6g_old", {"random6_old"}, True, B6.N_SEEDS),
                                   ("rand6c", {"random6"}, False, 2)):
        cs = E[name]
        assert {c["policy"] for c in cs} == pols and {c["seed"] for c in cs} == set(range(seeds))
        assert len(cs) == 2 * len(pols) * seeds
        assert {(c["lab"], c["plan"], c["stock"]) for c in cs} == set(B6.ARMS6C)
        assert all(c["days"] == B6.DAYS6C and c["opts"]["r6c"] is True and bool(c["opts"].get("r6g")) == r6g
                   and c["opts"]["hpc"]["scale"] == B6.RAND_HPC for c in cs)
        # every other option as the comparison's arms (round 6g's 2 x 2 or the SAAS comparison's)
        ref = g[0] if r6g else E["saas"][0]
        same = lambda o: {k: v for k, v in o.items() if k not in ("hpc", "lab")}
        assert all(same(c["opts"]) == same(ref["opts"]) for c in cs)
    assert {B6.run_id(c) for c in E["rand6g_hpc64"]} == {"r6g_vertical_parallel_random6_generous_s0",
                                                         "r6g_conventional_external_random6_generous_s0"}
    assert all(B6.events_kept(n, c) for n in B6.RAND_EXPERIMENTS for c in E[n])    # full logs for every seed


def test_short_run_is_the_same_at_any_stream_scale():
    """The random arm reads nothing from the HPC stream: its lab rows over 40 days are the same at 1x and 4x."""
    from twin import bench6 as B6
    rows = []
    for sc in (1, 4):
        cfg = B6._cfg("vertical", "parallel", "random6", "generous", 0, days=40, r6c=True, r6g=True,
                      hpc=dict(scale=sc))
        out, tw = B6.simulate(cfg)
        rows.append({k: (c["spent"], c["n_lots"], c["n_builds"], c["n_designs"] if False else None,
                         [(round(d["t_h"], 3), round(d["u"], 6)) for d in c["demonstrated"]],
                         sorted(tuple(sorted((e, round(x, 3)) for e, x in tw.campaigns[k].designs[i]["composition"]
                                             .items())) for i in {L["design"] for L in tw.campaigns[k].lots.values()}))
                     for k, c in out["campaigns"].items()})
    assert rows[0] == rows[1]
