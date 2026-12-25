"""Round 7 (issue 591): gpbo7/saasbo7 (twin/opt/bo7.py) and the audit switches of round 7 (``opts['a7']``,
twin/round6c.py). Each test runs in seconds; no twin is run to its end. Everything is simulated."""
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np  # noqa: E402
import pytest  # noqa: E402

from twin import spaces  # noqa: E402
from twin.opt import acqopt as AO  # noqa: E402
from twin.opt import bo7  # noqa: E402

AL, CU = spaces.AL, spaces.CU
HERE = Path(__file__).resolve().parents[1]


def _twin6c(policy="gpbo7", a7=None, lab="vertical"):
    """A round 6c twin as ``bench6.simulate`` builds it (seed 0), not run."""
    from twin import bench2 as B2, bench6 as B6, campaign as C, repro as R, round6 as R6, round6c as R6C
    cfg = B6._cfg(lab, "parallel" if lab == "vertical" else "external", policy, "generous", 0, r6c=True,
                  **({"a7": a7} if a7 else {}))
    R.seed_globals(0)
    specs = {k: C.Spec(k, R6.REFERENCE_USD[k], B2.WIP[k], 0, 1.0, stock="generous") for k in ("flaime_al", "onr_cu")}
    pols = B6.make_policies(policy, 0)
    return R6C.Twin6c(specs, pols, plan=cfg["plan"], seed=0, horizon_days=365, opts=cfg["opts"],
                      pol_names=B6.pol_names(policy))


def _design(seed=11, **proc):
    d = AL.sample(1, seed=seed, kind="sobol")[0]
    d.update(proc)
    return d


# ------------------------------------------------------------------------------------- audit switches (a7)
def test_a7_off_by_default_and_named_in_run_ids():
    from twin import bench6 as B6, round6c as R6C
    c0 = B6._cfg("vertical", "parallel", "gpbo7", "generous", 0, r6c=True)
    c1 = B6._cfg("vertical", "parallel", "gpbo7", "generous", 0, r6c=True, a7="edge,lots")
    assert R6C.a7_of(c0["opts"]) == {} and "a7" not in B6.run_id(c0)
    assert R6C.a7_of(c1["opts"]) == {"edge": True, "lots": True, "targets": False, "ids": False, "keyed": False, "routes": False} and "a7" in B6.run_id(c1)
    with pytest.raises(ValueError):
        R6C.a7_of({"a7": "edges"})


def test_a7_lots_a_repeat_at_new_settings_is_printed_at_them():
    """Audit 594 gpbo-F1 (PR 601, ``test_a_lot_is_printed_at_the_settings_it_was_proposed_with``): with ``a7.lots``
    a composition proposed again at other settings is its own design, printed at its own settings; without it the
    first settings registered win (round 6c as it ran)."""
    d1 = _design(11)
    d2 = dict(d1, P_W=390.0, v_mm_s=250.0, h_um=150.0)
    for a7, want in ((None, d1["P_W"]), ("lots", 390.0)):
        tw = _twin6c("gpbo7", a7)
        camp = tw.campaigns["flaime_al"]
        i1, i2 = camp.design_id(d1), camp.design_id(d2)
        assert (i1 == i2) == (a7 is None)
        v = camp.view(0.0)
        v["lots"] = {"L1": dict(design=i2, remaining_g=50.0, measured={})}
        a = camp.policy.print_action(v, "L1")
        assert a["params"][0]["P_W"] == pytest.approx(want)
        assert camp.designs[i2]["composition"] == camp.designs[i1]["composition"]


def test_a7_edge_scatter_from_the_parts_own_settings():
    """Round 6c's part scatter (``hetero``) grows toward the limits of the settings; with ``a7.edge`` it is the
    part's own (``part['proc']``), not the design's first registered settings (round 6c as it ran)."""
    centre = {v.name: float(v.from_unit(0.5)) for v in AL.process}
    d = dict(_design(13), **centre)
    corner = dict(centre, P_W=AL.process[3].hi)                # one print setting at its bound
    for a7, want in ((None, 0.0), ("edge", 1.0)):
        tw = _twin6c("gpbo7", a7)
        camp = tw.campaigns["flaime_al"]
        did = camp.design_id(d)
        part = dict(porosity=0.01, rel_density=0.99, crack_density=0.0, crack_free=True, grain_um=5.0, cell_um=0.5,
                    composition=camp.designs[did]["composition"], proc=corner, pores={})
        try:
            camp._psample(part, did)
        except Exception:                                     # noqa: BLE001 (the rest of the sample needs a real part)
            pass
        assert part["_edge6c"] == pytest.approx(want)


# ------------------------------------------------------------------------------------- the sealed truth
def test_new_planners_never_reach_the_truth():
    """Audit 594 engine (PR 601, ``test_view_keys_and_no_truth_object_in_it``) and 593 ENG-5 (PR 595): the view reaches
    the campaign only through the bound methods ``estimate`` and ``load``; no planner file may dereference them or
    the truth's stores. bo7.py, gpbo_ga.py and acqopt.py included."""
    opt = HERE / "opt"
    for name in ("bo7.py", "gpbo_ga.py", "acqopt.py"):
        txt = (opt / name).read_text()
        assert not re.search(r"__self__|_lot_truth|_part_truth|\.truth\b|demonstrated", txt), name


def test_gpbo7_runs_on_a_view_with_no_campaign_behind_it():
    """A sealed run: gpbo7 decides from a synthetic view whose ``estimate`` is a plain function (no campaign, so no
    truth to reach), with failures, an untested build and three tests."""
    pol = bo7.make("gpbo7", "flaime_al", 0)
    pol.GA = dict(pop=16, gens=3, n_seed=4, polish_top=1, polish_rand=0, polish_iter=5)
    pol.init = []                                              # the initial designs are made (the view has them)
    v = _al_view()
    acts = pol.propose(v, 3)
    new = [a for a in acts if a.get("kind") == "powder"]
    assert new and all(not pol.dom.check_exact(pol.dom.from_design(a["design"])) for a in new)
    assert pol.last_decision["n_q"]["log_por"] == 4 and pol.last_decision["n_q"]["ys"] == 3
    assert pol.last_decision["n_fail_lots"] == 2


def _al_view():
    """Six designs: three tested, one build that missed the density gate, two lots that gave no powder."""
    ds = AL.sample(8, seed=3, kind="sobol")
    v = dict(key="flaime_al", now_h=4000.0, lots={}, builds={}, tests=[], deposits={}, sims=[], designs={},
             design_inputs={}, budget_left=1e9, crucible_cm3=225, vertical=True, large_g=1000.0, pending=[],
             estimate=lambda a: 1000.0 + 10.0 * sum(a["design"].get(e, 0.0) for e in AL.elements), spent=0.0)
    r = np.random.default_rng(0)
    for i, d in enumerate(ds[:6]):
        did = i + 1
        v["design_inputs"][did] = dict(d)
        v["designs"][did] = AL.composition({e: d.get(e, 0.0) for e in AL.elements})
        proc = {x.name: d[x.name] for x in spaces.ATOMIZER}
        made = i < 4
        v["lots"][100 + did] = dict(design=did, measured=dict(cut_g=120.0 if made else 4.0, runs=2,
                                                              failed_runs=0 if made else 2),
                                    remaining_g=90.0 if made else 4.0, proc=proc, _printed=1 if made else None)
        if made:
            dens = 0.997 if i < 3 else 0.95
            params = {x.name: d[x.name] for x in AL.process}
            v["builds"][200 + did] = dict(design=did, lot=100 + did, bars_at=0, _asked=True, skip=i >= 3,
                                          measured=[dict(rel_density=dens, crack_density=0.0, params=params)])
            if i < 3:
                v["tests"].append(dict(design=did, build=200 + did, measured=dict(ys_MPa=float(r.uniform(180, 320)),
                                                                                el_pct=float(r.uniform(3, 12)))))
    return v


# ------------------------------------------------------------------------------------- gpbo7's data and models
def test_failures_go_where_they_have_measurements():
    """A lot that gave no powder is a row of the made-model only; a build that missed the density gate is a row of
    the density and crack models (it has those readings) but not of strength and elongation; a test is in all."""
    v = _al_view()
    dom = AO.Domain(AL)
    D = bo7.data_al(None, v, dom)
    assert len(D.made[1]) == 6 and sum(1 for y in D.made[1] if y < 0.5) == 2
    assert len(D.q["log_por"][0]) == len(D.q["log_crack"][0]) == 4
    assert len(D.q["ys"][0]) == len(D.q["log_el"][0]) == len(D.base) == 3
    assert max(D.q["log_por"][1]) == pytest.approx(math.log(0.05))      # the gate miss is a row, not a zero
    assert all(u == 0.0 for u in D.obs) or max(D.obs) > 0


def test_the_conventional_planner_no_longer_sees_only_zeros():
    """Issue 591: the planner's score is 0 below the 0.995 bar, so a GP of the score saw only zeros; gpbo7's models
    see the readings behind it, which differ even when every score is 0."""
    v = _al_view()
    for t in v["tests"]:
        v["builds"][t["build"]]["measured"][0]["rel_density"] = 0.990           # every score 0
    D = bo7.data_al(None, v, AO.Domain(AL))
    assert all(u == 0.0 for u in D.obs)
    for k in ("ys", "log_el", "log_por"):
        assert np.ptp(D.q[k][1]) > 0, k


def test_refit_at_growing_intervals_and_condition_in_between():
    rng = np.random.default_rng(1)
    X = rng.random((40, 5))
    Y = X.sum(1) + 0.05 * rng.normal(size=40)
    f = bo7.Fit("y", "gp", growth=0.10, n_min=8)
    assert f.update(X[:20], Y[:20]) == "fit"
    assert f.update(X[:21], Y[:21]) == "cond"                  # 21 < 22 = 20 x 1.1: conditioned
    assert f.update(X[:21], Y[:21]) == "same"
    assert f.update(X[:22], Y[:22]) == "fit"                   # 10 % more rows: refit
    # conditioning equals a rebuild with the same hyperparameters (BoTorch's update is exact)
    import torch
    f.update(X[:24], Y[:24])
    assert f.log[-1][1] == "cond"
    g = f._rebuild(torch.as_tensor(X[:24]), torch.as_tensor(Y[:24]).reshape(-1, 1))
    Xt = torch.as_tensor(rng.random((6, 5)))
    with torch.no_grad():
        a, b = f.model.posterior(Xt), g.posterior(Xt)
    assert torch.allclose(a.mean, b.mean, atol=1e-5) and torch.allclose(a.variance, b.variance, atol=1e-5)
    assert f.update(X[:10], Y[:10]) == "fit"                   # rows that are not an extension: refit


def test_models_keep_every_row():
    """No silent cap (issue 591's audit): every row given is in the model."""
    rng = np.random.default_rng(2)
    X = rng.random((700, 3))
    f = bo7.Fit("y", "gp", growth=10.0, n_min=2)
    f.update(X[:650], X[:650].sum(1))
    f.update(X, X.sum(1))
    assert f.model.train_inputs[0].shape[-2] == 700


def test_the_density_bar_is_a_constraint_of_the_acquisition():
    """Two designs alike in every model but porosity: the one predicted below the bar is worth more, by about the log
    of its chance of meeting it."""
    import torch
    dom = AO.Domain(AL)
    rng = np.random.default_rng(4)
    Z = dom.sample_uniform(60, rng)
    U = dom.to_unit(Z)
    fits = {}
    for k in bo7.AL_OUT:
        y = {"ys": 300 + 5 * rng.normal(size=60), "log_el": np.log(8) + 0.05 * rng.normal(size=60),
             "log_crack": np.log(0.01) + 0.01 * rng.normal(size=60),
             "log_por": np.where(U[:, -3] > 0.5, np.log(0.002), np.log(0.03)) + 0.05 * rng.normal(size=60)}[k]
        f = bo7.Fit(k, "gp", n_min=2)
        f.update(U, y)
        fits[k] = f
    made = bo7.MadeModel(list(range(dom.E + 3)))
    acq = bo7.Acq("flaime_al", {k: f.model for k, f in fits.items()}, U[:20], np.zeros((0, dom.d)), made,
                  AO.CostModel(1000.0, np.zeros(dom.E)), dom, seed=0)
    lo, hi = Z[U[:, -3] > 0.8][:3], Z[U[:, -3] < 0.2][:3]
    assert acq(lo).min() > acq(hi).max() + 2.0


@pytest.mark.parametrize("key", ["flaime_al", "onr_cu"])
def test_saasbo7_acquisition_runs_on_fully_bayesian_models(key):
    """saasbo7's acquisition on SAAS GPs: the objective's terms computed from the inputs (aluminum's mineral burden,
    copper's Ni) broadcast over the models' MCMC draws, with designs in flight pruned over the draws as BoTorch does
    (``marginalize_dim``). Before the fix this raised a shape error at saasbo7's first search (found at a frozen
    decision point, round 7). A short chain here (BoTorch's defaults in the planner)."""
    import torch
    from botorch.fit import fit_fully_bayesian_model_nuts
    from botorch.models.fully_bayesian import SaasFullyBayesianSingleTaskGP
    from botorch.models.transforms import Normalize, Standardize
    from twin import spaces as SP
    dom = AO.Domain(SP.SPACES[key])
    rng = np.random.default_rng(7)
    Z = dom.sample_uniform(24, rng)
    U = dom.to_unit(Z)
    names = bo7.AL_OUT if key == "flaime_al" else bo7.CU_OUT
    lev = dict(ys=300.0, log_el=math.log(8.0), log_por=math.log(0.003), log_crack=math.log(0.01), log_rate=math.log(8.0))
    models = {}
    for k in names:
        y = lev[k] + (5.0 if k == "ys" else 0.1) * rng.normal(size=len(U))
        X, Y = torch.as_tensor(U), torch.as_tensor(y).reshape(-1, 1)
        b = torch.stack([torch.zeros(dom.d, dtype=torch.double), torch.ones(dom.d, dtype=torch.double)])
        m = SaasFullyBayesianSingleTaskGP(X, Y, input_transform=Normalize(dom.d, bounds=b),
                                          outcome_transform=Standardize(1))
        fit_fully_bayesian_model_nuts(m, warmup_steps=16, num_samples=16, thinning=4, disable_progbar=True)
        models[k] = m
    made = bo7.MadeModel(list(range(dom.E + 3)))
    acq = bo7.Acq(key, models, U[:12], U[12:16], made, AO.CostModel(1000.0, np.zeros(dom.E)), dom, seed=0, mc=16)
    v = acq(Z[16:])
    assert v.shape == (8,) and np.all(np.isfinite(v))


def test_powder_made_lowers_the_acquisition_where_lots_failed():
    import torch
    dom = AO.Domain(AL)
    rng = np.random.default_rng(5)
    Z = dom.sample_uniform(120, rng)
    U = dom.to_unit(Z)
    y = (U[:, dom.E + 1] < 0.6).astype(float)                  # high pour pressure: no powder
    m = bo7.MadeModel(list(range(dom.E + 3)))
    assert m.update(U, y) == "fit"
    lp = m.log_p(torch.as_tensor(U)).detach().numpy()
    assert lp[y > 0.5].mean() > lp[y < 0.5].mean() + 0.5


def test_mbs_cap_is_exact_and_matches_the_planners_rule():
    from twin import policies as P1, usgs
    dom = AO.Domain(AL)
    bo7.add_cap(dom, bo7.mbs_row(dom), bo7.AL_MBS_MAX, "MBS")
    Z = dom.sample_uniform(200, np.random.default_rng(6))
    for z in Z[:50]:
        d = dom.to_design(z)
        comp = AL.composition({e: d[e] for e in AL.elements})
        assert usgs.mineral_burden(comp)["mbs_lin"] <= bo7.AL_MBS_MAX + 1e-12
        assert not dom.check_exact(z)
    sc = dom.from_design(dict(AL.sample(1, seed=1)[0], Sc=0.8, Zr=0.0))
    if usgs.mineral_burden(AL.composition({e: dom.to_design(sc)[e] for e in AL.elements}))["mbs_lin"] > 0.174:
        assert any("MBS" in b for b in dom.check_exact(sc))


# ------------------------------------------------------------------------------------- copper's objective (step 6)
def test_copper_long_term_rate_from_the_coupons_own_readings():
    """Noise-free readings on the film-growth law give back the long-term rate; the stated reference is the score's."""
    from twin import oracle
    from twin.instruments.corrosion import _r30
    r_inf, r0 = 8.0, 21.0
    imm = dict(rate30_um_yr=_r30(r_inf, r0, bo7.CU_TAU_D, 30.0))
    interim = {d: dict(rate_um_yr=bo7.CU_UNCLEANED * _r30(r_inf, r0, bo7.CU_TAU_D, float(d)), mass_change_mg=1.0)
               for d in (1, 3, 7, 14)}
    assert bo7.cu_rate_inf(imm, interim) == pytest.approx(r_inf, rel=1e-6)
    assert bo7.cu_rate_inf(imm, None) is None
    assert bo7.CU_REF_STATED == pytest.approx(oracle._camp("onr_cu", 0)._cu_ref_rate(), abs=0.01)
    v = dict(deposits={1: dict(mode="blown_large", design=1, immersion=imm, imm_interim=interim)}, designs={1: {}})
    scale, ref, k = bo7.cu_reference(v)
    assert (scale, ref) == ("rinf", bo7.CU_REF_STATED) and k == pytest.approx(r_inf / imm["rate30_um_yr"])
    assert bo7.cu_rate(dict(immersion=imm), (scale, ref, k)) == pytest.approx(r_inf)   # no interim: day 30 x k


# ------------------------------------------------------------------------------------- PR 595 / 601's planner tests, for gpbo7
def _small(pol):
    pol.GA = dict(pop=16, gens=3, n_seed=4, polish_top=1, polish_rand=0, polish_iter=5)
    pol.init = []
    return pol


def test_gpbo7_resumes_from_a_pickle_to_the_same_picks():
    """A checkpoint pickles the twin with its planners (twin/ckpt6.py): a gpbo7 restored from a pickle taken after a
    decision makes the next decision exactly as the one that carried on."""
    import pickle
    from twin import ckpt6
    pol = _small(bo7.make("gpbo7", "flaime_al", 0))
    v = _al_view()
    pol.propose(v, 3)
    blob, g = ckpt6.dumps(pol), ckpt6.globals_state()         # what ckpt6.save keeps: the objects and the global RNGs
    v2 = _al_view()
    v2["now_h"] += 48.0
    b4 = v2["builds"][204]["measured"][0]
    b4["rel_density"] = 0.996                                 # a new reading: the state changes, the models update
    first = [a["design"] for a in pol.propose(v2, 3) if a.get("kind") == "powder"]
    ckpt6.set_globals_state(g)
    again = [a["design"] for a in pickle.loads(blob).propose(v2, 3) if a.get("kind") == "powder"]
    assert first and first == again


def test_a_design_the_planner_gave_up_on_is_no_longer_pending():
    """Audit 594 (PR 601): a build that missed the gate is never tested; its design is a failure, not work in flight,
    and a lot that gave no powder is a failure too."""
    pol = _small(bo7.make("gpbo7", "flaime_al", 0))
    v = _al_view()
    pol.propose(v, 3)
    inflight, failed = pol.work_state(v, pol.observed(v))
    assert 4 not in inflight and 4 in failed                  # the gate miss
    assert {5, 6} <= set(failed)                              # the lots with no powder


def test_an_admitted_design_is_kept_away_from_in_the_next_view():
    """Audit 594 (PR 601, ``test_an_admitted_design_is_not_offered_again``): the engine shows an admitted pick as
    pending work in the next view; gpbo7 keeps its next picks 0.03 away from it (net3's distance)."""
    pol = _small(bo7.make("gpbo7", "flaime_al", 0))
    v = _al_view()
    p1 = [a for a in pol.propose(v, 3) if a.get("kind") == "powder"][0]
    pol.admitted(p1)
    v2 = _al_view()
    v2["design_inputs"][99] = dict(p1["design"])
    v2["designs"][99] = AL.composition({e: p1["design"].get(e, 0.0) for e in AL.elements})
    v2["pending"] = [dict(key=("design", 99))]
    nxt = [a for a in pol.propose(v2, 3) if a.get("kind") == "powder"]
    dom = pol.dom
    u1 = dom.comp_u(dom.from_design(p1["design"])[None])
    for a in nxt:
        u = dom.comp_u(dom.from_design(a["design"])[None])
        assert np.abs(u - u1).max() > 0 and float(np.linalg.norm(u - u1)) >= pol.D_TAKEN - 1e-9


def test_copper_model_inputs_are_the_settings_of_the_tested_deposit():
    """Audit 594 gpbo (PR 601): a tested large deposit's rows are at its lot's atomizer settings and its own deposit
    settings, not the design's first registered ones."""
    dom = AO.Domain(CU)
    d = CU.sample(1, seed=3, kind="sobol")[0]
    atom = {"superheat_K": 180.0, "pour_mbar": 150.0, "amplitude": 0.5}
    dep = {"P_W": 820.0, "v_mm_min": 400.0, "feed_g_min": 9.0}
    dep = {k: v for k, v in dep.items() if k in {x.name for x in CU.process}}
    v = dict(lots={"L1": dict(design=1, measured=dict(cut_g=1500.0), proc=atom, _stage="large")},
             deposits={"D2": dict(lot="L1", design=1, mode="blown_large", tensile=dict(ys_MPa=250.0, el_pct=25.0),
                                  immersion=dict(rate30_um_yr=8.0),
                                  measured=[dict(rel_density=0.998, crack_density=0.0, params=dep)])},
             design_inputs={1: dict(d)}, designs={1: CU.composition({e: d.get(e, 0.0) for e in CU.elements})})
    D = bo7.data_cu(None, v, dom)
    want = dom.to_unit(bo7._z(dom, d, dict(atom, **dep)))[0]
    assert np.allclose(D.q["ys"][0][0], want) and np.allclose(D.q["log_por"][0][0], want)
    assert not np.allclose(want, dom.to_unit(dom.from_design(d)[None])[0])


# ------------------------------------------------------------------------------------- per-seed targets, crashed seeds
def test_a7_targets_are_each_seeds_own(tmp_path, monkeypatch):
    """``a7.targets``: bench6 reads each seed's own T1/T2 (twin/targets7.py, cached per seed) in bench2's shape;
    off, round 6's (seed 0's) targets."""
    import json
    from twin import bench2 as B2, round6c as R6C, targets7
    assert R6C.a7_of({"a7": "targets"}) == {"edge": False, "lots": False, "targets": True, "ids": False, "keyed": False, "routes": False}
    monkeypatch.setattr(targets7, "CACHE", tmp_path)
    o = dict(campaigns={k: dict(T1=0.5 + i, T2=0.6 + i, oracle=0.7 + i) for i, k in enumerate(("flaime_al", "onr_cu"))})
    (tmp_path / "seed3.json").write_text(json.dumps(o))
    T = targets7.targets(3)
    assert T == {"T1": {"flaime_al": 0.5, "onr_cu": 1.5}, "T2": {"flaime_al": 0.6, "onr_cu": 1.6}}
    assert set(B2.targets()) == set(T)


def test_a_crashed_seed_counts_as_a_failure(tmp_path):
    """The paired summary counts a run that crashed as best utility 0, not a dropped row."""
    import importlib.util
    p = HERE.parent / "out" / "twin6" / "checks" / "acqopt591" / "round7" / "paired7.py"
    spec = importlib.util.spec_from_file_location("paired7", p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    from twin import bench2 as B2
    r = m.run_stats(tmp_path, "vertical", "gpbo7", 5, {"vertical_gpbo7_s5": dict(status="crashed", rc=1)}, None,
                    B2.targets())
    assert r["status"] == "crashed" and all(c["best_true"] == 0.0 and c["crashed"] for c in r["campaigns"].values())
    agg, _ = m.aggregate([r])
    assert agg["vertical|flaime_al|gpbo7"]["n_crashed"] == 1
    assert agg["vertical|flaime_al|gpbo7"]["best_true"]["per_seed"] == [0.0]


def test_gpbo7_plans_daily_and_never_reoffers_a_started_pick():
    """``REPLAN_H``: within a day of its last search gpbo7 offers what is left of the search's picks, less any started
    since; it searches again when none is left or the day is over."""
    pol = _small(bo7.make("gpbo7", "flaime_al", 0))
    v = _al_view()
    first = [a for a in pol.propose(v, 3) if a.get("kind") == "powder"]
    n_dec = pol.counts["decisions"]
    v2 = _al_view()
    v2["now_h"] += 6.0
    v2["design_inputs"][99] = dict(first[0]["design"])
    v2["designs"][99] = AL.composition({e: first[0]["design"].get(e, 0.0) for e in AL.elements})
    v2["pending"] = [dict(key=("design", 99))]                # the first pick was started
    held = [a for a in pol.propose(v2, 3) if a.get("kind") == "powder"]
    assert pol.counts["decisions"] == n_dec and held == first[1:]
    v2["now_h"] += 24.0
    v2["design_inputs"][98] = dict(first[1]["design"])
    v2["designs"][98] = AL.composition({e: first[1]["design"].get(e, 0.0) for e in AL.elements})
    v2["pending"].append(dict(key=("design", 98)))            # the second pick started too, a day later
    pol.propose(v2, 3)
    assert pol.counts["decisions"] == n_dec + 1               # a new search, not the last pick held
