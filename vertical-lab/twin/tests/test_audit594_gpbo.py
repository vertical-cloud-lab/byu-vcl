"""Audit 594, area gpbo: the plain GP-BO planner (twin/opt/policies2.py GPBO, twin/opt/policies3.py GPBO3) and the GP
under it (twin/opt/gp.py Node, twin/opt/tinygp.py TinyGP).

Tests marked xfail(strict=True) assert the CORRECT behavior and fail on the audited commit (3e701f36); each reason
names the finding in FINDINGS.md. The unmarked tests check things the audit verified. No twin is run: the planner is
called on small synthetic views. Nothing is written to disk."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np  # noqa: E402
import pytest  # noqa: E402

from twin import policies as P1  # noqa: E402
from twin import spaces  # noqa: E402
from twin.opt import gp as G  # noqa: E402
from twin.opt import policies3 as P3  # noqa: E402
from twin.opt.tinygp import TinyGP  # noqa: E402

AL, CU = spaces.AL, spaces.CU


# ------------------------------------------------------------------------------------------------- helpers
@pytest.fixture(scope="module")
def twin3():
    """A round-3 twin built as twin/bench3.py builds it (vertical lab, seed 0), not run."""
    from twin import bench2 as B2, bench3 as B3, campaign as C
    specs = {k: C.Spec(k, B3.BUDGET[k], B2.WIP[k], 0, 1.0, crucible_cm3=225, reuse=True, stock="stocked",
                       cu_hidden=0.0, fidelity="fast") for k in ("flaime_al", "onr_cu")}
    pols = {k: P3.make3("gpbo", k, 0, None) for k in specs}
    tw = C.Twin(specs, pols, scenario="historical", facility="vertical_lab", seed=0, horizon_days=365, mode="async")
    return tw, pols


def _view(estimate):
    return dict(lots={}, builds={}, tests=[], deposits={}, sims=[], designs={}, design_inputs={}, estimate=estimate,
                budget_left=1e9, crucible_cm3=225, vertical=True, large_g=1000.0)


def _add(v, did, design, ys, el, dens=0.999, crack=0.0):
    """One tensile result of an aluminum design, as Campaign.release() stores it."""
    v["design_inputs"].setdefault(did, dict(design))
    v["designs"].setdefault(did, AL.composition({e: design.get(e, 0.0) for e in AL.elements}))
    bid = "B%d" % (len(v["builds"]) + 1)
    v["builds"][bid] = dict(design=did, bars_at=0, _asked=True, measured=[dict(rel_density=dens, crack_density=crack)])
    v["tests"].append(dict(design=did, build=bid, measured=dict(ys_MPa=ys, el_pct=el)))


def _planner(key="flaime_al", seed=0):
    p = P3.GPBO3(key, seed, None)
    p.init, p._init_kinds = [], []                    # the 8 initial designs are out already
    return p


def _seeded_view(estimate, n=10, seed=5):
    v = _view(estimate)
    ds = AL.sample(n, seed=seed, kind="sobol")
    r = np.random.default_rng(seed)
    for i, d in enumerate(ds):
        _add(v, i + 1, d, ys=float(r.uniform(160, 380)), el=float(r.uniform(3, 14)))
    return v, ds


def _k(space, d):
    return sum(1 for e in space.elements if d.get(e, 0.0) > 0)


# ================================================================================================ verified correct
def test_gpbo_arm_of_the_round6_grid_is_gpbo3():
    """bench6.make_policies -> net6.make6 -> policies3.make3 -> GPBO3 (bench6.py:425-431), one Node of kind 'gp'."""
    from twin import bench6
    pols = bench6.make_policies("gpbo", 0)
    for k in ("flaime_al", "onr_cu"):
        assert type(pols[k]) is P3.GPBO3
        assert pols[k].node.kind == "gp" and pols[k].node.refit_every == 4 and pols[k].N_INIT == 8


def test_node_is_botorch_single_task_gp_with_its_defaults():
    """gp.py:103-104: SingleTaskGP(Xt, Yt): ARD RBF without an outputscale, constant mean, Standardize, no input
    transform (inputs are already in the unit cube through Space.encode)."""
    from botorch.models import SingleTaskGP
    from gpytorch.kernels import RBFKernel
    rng = np.random.default_rng(0)
    X = rng.random((20, 23))
    node = G.Node("gp", refit_every=4, seed=0)
    node.fit(X, np.sin(3 * X[:, 0]) + 0.05 * rng.standard_normal(20))
    m = node.model
    assert type(m) is SingleTaskGP and type(m.covar_module) is RBFKernel and m.covar_module.ard_num_dims == 23
    assert type(m.outcome_transform).__name__ == "Standardize" and getattr(m, "input_transform", None) is None
    assert float(m.likelihood.noise_covar.raw_noise_constraint.lower_bound) == pytest.approx(1e-4)


def test_tinygp_equals_node_predict_and_with_rows_leaves_the_node_alone():
    """tinygp.py:63-66 against gp.py:146-156, and tinygp.py:86-96: believed rows never reach the real data."""
    rng = np.random.default_rng(1)
    X = rng.random((30, 23))
    node = G.Node("gp", refit_every=4, seed=0)
    node.fit(X, np.sin(3 * X[:, 0]) + X[:, 1] + 0.05 * rng.standard_normal(30))
    U = rng.random((200, 23))
    mu0, sd0 = node.predict(U)
    g = TinyGP(node)
    mu1, sd1 = g.predict(U)
    assert np.abs(mu0 - mu1).max() < 1e-6 and np.abs(sd0 - sd1).max() < 1e-6
    g2 = g.with_rows(U[:7], mu0[:7])
    assert len(g2.X) == 37 and len(g.X) == 30 and node.model.train_inputs[0].shape[0] == 30


def test_ei_of_a_pick_equals_botorch_analytic_ei(twin3):
    """policies3.py:194-196 is BoTorch's ExpectedImprovement (acquisition/analytic.py:363-365) when nothing is
    pending and the value is above the 1e-12 clamp."""
    import torch
    from botorch.acquisition.analytic import ExpectedImprovement
    tw, _ = twin3
    v, _ = _seeded_view(tw.campaigns["flaime_al"].estimate, 10)
    pol = _planner()
    a = pol.propose(v, 1)[0]
    y = np.array([u for _, u in pol.observed(v)])
    ei = ExpectedImprovement(pol.node.model, best_f=(y.max() - pol.node.ymean) / pol.node.ystd)
    x = torch.tensor(AL.encode(a["design"]), dtype=torch.double).reshape(1, 1, -1)
    with torch.no_grad():
        ref = float(ei(x)) * pol.node.ystd
    assert a["_ei"] > 1e-9 and a["_ei"] == pytest.approx(ref, rel=1e-3)
    assert a["_best_obs"] == pytest.approx(y.max())


def test_all_zero_targets_fit_and_are_not_at_the_clamp():
    """Every tested part infeasible: ystd = 1e-6 (gp.py:61), the fit goes through, EI is about 0.4e-6 times the
    posterior sd's share and stays above the 1e-12 clamp, so the choice is by posterior sd per dollar."""
    from scipy.stats import norm
    rng = np.random.default_rng(2)
    node = G.Node("gp", refit_every=4, seed=0)
    node.fit(rng.random((12, 23)), np.zeros(12))
    assert node.ready() and node.ystd == pytest.approx(1e-6)
    mu, sd = node.predict(rng.random((200, 23)))
    z = mu / np.maximum(sd, 1e-9)
    ei = mu * norm.cdf(z) + sd * norm.pdf(z)
    assert np.all(np.isfinite(ei)) and ei.min() > 1e-9


def test_the_view_does_not_carry_the_hidden_score(twin3):
    """campaign.py:1210-1214: a released test keeps build, design, measured, params; the true score goes to
    `demonstrated`, which Campaign.view does not pass on."""
    tw, _ = twin3
    camp = tw.campaigns["flaime_al"]
    n0, d0 = len(camp.tests), len(camp.demonstrated)
    camp.release(1.0, dict(type="test", build=-1, design=-1, measured=dict(ys_MPa=200.0, el_pct=5.0), params={},
                           score=(0.5, {})))
    try:
        t = camp.tests[-1]
        assert "score" not in t and "u" not in t
        v = camp.view(1.0)
        assert "demonstrated" not in v and all("score" not in x for x in v["tests"])
    finally:                                                   # leave the shared fixture as it was
        del camp.tests[n0:], camp.demonstrated[d0:]
        camp.inflight += 1
        camp.done["test"] -= 1
        camp.results_log.pop()


def test_aluminum_burden_gate_constant_is_the_truths_rounded():
    """policies.py:51 and policies2.py:84 use 0.174; the truth uses 0.10 * the Scalmalloy burden (campaign.py:875-877)."""
    from twin import usgs
    ref_m = usgs.mineral_burden({"Al": 94.4, "Mg": 4.6, "Sc": 0.7, "Zr": 0.3})["mbs_lin"]
    assert abs(0.10 * ref_m - 0.174) < 5e-4


def test_aluminum_bars_are_cut_at_the_nominal_print_settings(twin3):
    """policies.py:159-163: cube 0 carries the design's own print settings and bars_at = 0, so for a first lot of a
    composition the GP's process inputs are the settings the tested bars were printed at."""
    tw, pols = twin3
    d = AL.sample(1, seed=21, kind="sobol")[0]
    v = _view(tw.campaigns["flaime_al"].estimate)
    v["design_inputs"][1] = d
    v["lots"]["L1"] = dict(design=1, remaining_g=50.0, measured={})
    a = pols["flaime_al"].print_action(v, "L1")
    assert a["bars_at"] == 0 and all(a["params"][0][k] == d[k] for k in ("P_W", "v_mm_s", "h_um", "t_um", "T0_C"))


# ================================================================================================ findings (fail today)
@pytest.mark.xfail(strict=True, reason="audit 594 gpbo-F1: a pick whose composition already has a result is dropped "
                   "from inflight_x at once (policies3.py:162-165) and the cached batch is offered again (:177-179)")
def test_an_admitted_design_is_not_offered_again(twin3):
    tw, _ = twin3
    v, ds = _seeded_view(tw.campaigns["flaime_al"].estimate, 8)
    pol = _planner()
    tested = ds[0]

    def pool(vv, **kw):                       # the tested alloy at 40 other process settings
        out = []
        for s in range(40):
            d = AL.sample(1, seed=700 + s, kind="sobol")[0]
            d.update({e: tested[e] for e in AL.elements})
            out.append(d)
        return out

    pol.pool = pool
    offered = []
    for _ in range(6):
        a = pol.propose(v, 1)[0]
        offered.append(tuple(sorted(a["design"].items())))
        pol.admitted(a)                       # Campaign.run_async tells the planner the engine took it
    assert len(set(offered)) == len(offered)


@pytest.mark.xfail(strict=True, reason="audit 594 gpbo-F1: designs are keyed by composition only (campaign.py:195-204, "
                   "policies3.py:134-135); a lot made for other process settings is printed at the first design's")
def test_a_lot_is_printed_at_the_settings_it_was_proposed_with(twin3):
    tw, pols = twin3
    camp = tw.campaigns["flaime_al"]
    d1 = AL.sample(1, seed=11, kind="sobol")[0]
    d2 = dict(d1, P_W=390.0, v_mm_s=250.0, h_um=150.0)
    camp.design_id(d1)
    i2 = camp.design_id(d2)
    v = camp.view(0.0)
    v["lots"] = {"L1": dict(design=i2, remaining_g=50.0, measured={})}
    a = pols["flaime_al"].print_action(v, "L1")
    assert a["params"][0]["P_W"] == pytest.approx(390.0)
    assert np.allclose(AL.encode(v["design_inputs"][i2]), AL.encode(d2))      # and that is the GP's input row

@pytest.mark.xfail(strict=True, reason="audit 594 gpbo-F1: sound_parents ranks by PIP yield strength (never measured "
                   "by GP-BO) plus density, not by tensile as its docstring says (policies2.py:252-260)")
def test_sound_parents_puts_the_stronger_tested_part_first(twin3):
    tw, _ = twin3
    v = _view(tw.campaigns["flaime_al"].estimate)
    strong = AL.sample(1, seed=31, kind="sobol")[0]
    pure = {e: 0.0 for e in AL.elements}
    pure.update(P1.AL_PROC)
    _add(v, 1, strong, ys=320.0, el=9.0, dens=0.9960)          # utility about 0.6
    _add(v, 2, pure, ys=28.0, el=31.0, dens=0.9995)            # utility 0
    assert _planner().sound_parents(v)[0] == 1


@pytest.mark.xfail(strict=True, reason="audit 594 known-2 (scope in gpbo-F3): a design whose build the planner itself "
                   "skipped as unsound stays in inflight_x (policies3.py:161-165) and gives no row")
def test_a_design_the_planner_gave_up_on_is_no_longer_pending(twin3):
    tw, _ = twin3
    v, _ = _seeded_view(tw.campaigns["flaime_al"].estimate, 8)
    pol = _planner()
    bad = AL.sample(1, seed=99, kind="sobol")[0]
    pol.admitted(pol.powder_action(bad, v=v))
    v["design_inputs"][77] = dict(bad)
    v["designs"][77] = AL.composition({e: bad.get(e, 0.0) for e in AL.elements})
    v["builds"]["B77"] = dict(design=77, bars_at=0, measured=[dict(rel_density=0.93, crack_density=0.6)])
    pol.propose(v, 3)                         # advance2 marks the build skip=True: no test will ever be asked for
    assert v["builds"]["B77"].get("skip") is True
    assert pol._dkey(bad) not in pol.inflight_x

@pytest.mark.xfail(strict=True, reason="audit 594 gpbo-F5: the incumbent stays y.max() while the kriging believer adds "
                   "rows (policies3.py:190-202); Ginsbourger et al. take the best over observed and believed values")
def test_the_batch_incumbent_includes_believed_values(twin3):
    tw, _ = twin3
    v = _view(tw.campaigns["flaime_al"].estimate)
    base = AL.sample(1, seed=51, kind="sobol")[0]
    hi = dict(base)
    for i, p in enumerate(np.linspace(110.0, 310.0, 9)):        # utility rises with laser power in the data
        d = dict(base, P_W=float(p))
        _add(v, i + 1, d, ys=160.0 + 0.6 * (p - 100.0), el=8.0)
    hi["P_W"] = 395.0
    pol = _planner()
    pol.pool = lambda vv, **kw: [dict(base, P_W=float(p)) for p in (340.0, 360.0, 380.0, 395.0)]
    acts = pol.propose(v, 3)
    assert acts[0]["_mu"] > acts[0]["_best_obs"]               # the model believes the first pick beats every result
    assert acts[1]["_best_obs"] >= acts[0]["_mu"] - 1e-9

@pytest.mark.xfail(strict=True, reason="audit 594 gpbo-F6: cost_new adds 900 (Al) / 2200 (Cu) for 'the chain after it' "
                   "(policies2.py:296) whatever the lab; the engine's own estimates of that chain differ")
def test_the_chain_cost_in_ei_per_dollar_is_the_labs(twin3):
    tw, pols = twin3
    camp = tw.campaigns["flaime_al"]
    v = camp.view(0.0)
    d = pols["flaime_al"].reference_seeds()[0]
    powder = v["estimate"](pols["flaime_al"].powder_action(d, v=v))
    chain = v["estimate"](dict(kind="print")) + v["estimate"](dict(kind="test"))
    assert pols["flaime_al"].cost_new(v, d) - powder == pytest.approx(chain, rel=0.05)


@pytest.mark.xfail(strict=True, reason="audit 594 gpbo-F7: the GP's copper inputs are the design's nominal DED settings; "
                   "the tested large deposit is made at the best small block's (policies2.py:167,180-182; policies3.py:180)")
def test_copper_gp_inputs_are_the_settings_of_the_tested_deposit(twin3):
    tw, pols = twin3
    pol = P3.GPBO3("onr_cu", 0, None)
    d = CU.sample(1, seed=3, kind="sobol")[0]
    v = _view(tw.campaigns["onr_cu"].estimate)
    v["designs"][1] = CU.composition({e: d.get(e, 0.0) for e in CU.elements})
    v["design_inputs"][1] = d
    v["lots"]["L1"] = dict(design=1, remaining_g=1500.0, measured=dict(runs=3, failed_runs=0, cut_g=1500.0))
    pol.advance2(v)
    small = [a for a in pol.todo if a["kind"] == "small_ded"][0]
    pol.todo.clear()
    v["deposits"]["D1"] = dict(lot="L1", design=1, mode="blown_small", measured=[
        dict(rel_density=r, crack_density=0.0, beta_prime=0.0, params=p)
        for r, p in zip((0.985, 0.992, 0.9991, 0.990), small["params"])])
    pol.advance2(v)
    pol.advance2(v)
    large = [a for a in pol.todo if a["kind"] == "large_ded"][0]
    assert large["params"] != small["params"][0]               # block 2 (perturbed settings) was the best
    v["deposits"]["D2"] = dict(lot="L1", design=1, mode="blown_large", tensile=dict(ys_MPa=250.0, el_pct=25.0),
                               immersion=dict(rate30_um_yr=8.0),
                               measured=[dict(rel_density=0.998, crack_density=0.0, params=large["params"])])
    did, _ = pol.observed(v)[0]
    x_gp = CU.encode(v["design_inputs"][did])
    assert np.allclose(x_gp, CU.encode(dict(d, **large["params"])))


@pytest.mark.xfail(strict=True, reason="audit 594 gpbo-F8: until 4 results exist each call draws 2 points from a NEW "
                   "scrambled Sobol sequence (policies3.py:172-176), which is random sampling, not a space-filling design")
def test_the_space_filling_phase_fills_space(twin3):
    from scipy.stats import qmc
    tw, _ = twin3
    pol = _planner()
    v = _view(tw.campaigns["flaime_al"].estimate)
    ne = len(AL.elements)
    pts = np.array([AL.encode(a["design"])[ne:] for _ in range(64) for a in pol.propose(v, 24)])
    ref = np.array([AL.encode(d)[ne:] for d in AL.sample(len(pts), seed=1, kind="sobol")])
    assert len(pts) == 128 and qmc.discrepancy(pts) < 1.5 * qmc.discrepancy(ref)

@pytest.mark.xfail(strict=True, reason="audit 594 gpbo-F9: past max_n the subsample always has max_n rows, so "
                   "`len(y) == self.n` returns before anything is rebuilt (gp.py:53-60): the model is frozen")
def test_node_keeps_learning_past_max_n():
    rng = np.random.default_rng(0)
    X = rng.random((80, 4))
    y = np.sin(4 * X[:, 0]) + X[:, 1]
    node = G.Node("gp", refit_every=4, max_n=20, seed=0)
    for n in (20, 30, 50, 80):
        node.fit(X[:n], y[:n])
    Xm = node.model.train_inputs[0].numpy()
    assert any(np.any(np.all(np.isclose(Xm, r), axis=1)) for r in X[40:])


@pytest.mark.xfail(strict=True, reason="audit 594 gpbo-F10: an exception from fit_gpytorch_mll is swallowed "
                   "(gp.py:108-111); the unfitted model is used, counted and charged as a fit")
def test_a_failed_fit_is_not_counted_as_a_fit(monkeypatch):
    import botorch.fit as BF

    def boom(mll, **kw):
        raise RuntimeError("fit failed")

    monkeypatch.setattr(BF, "fit_gpytorch_mll", boom)
    rng = np.random.default_rng(0)
    X = rng.random((10, 5))
    node = G.Node("gp", refit_every=4, seed=0)
    before = G.STATS["fits"]
    try:
        node.fit(X, np.sin(3 * X[:, 0]))
    except RuntimeError:
        return                                 # raising is a correct way to report it
    assert G.STATS["fits"] == before and getattr(node, "fit_failed", False)
