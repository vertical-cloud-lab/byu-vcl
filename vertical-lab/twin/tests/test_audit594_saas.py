"""Audit 594, area ``saas``: SAASBO and BOFN with SAAS (twin/opt/saas6.py and what it inherits).

Each ``xfail(strict=True)`` test asserts the CORRECT behavior of something the audit proved wrong, so it fails today
and will start passing (and flag itself) when the code is fixed. The plain tests pin down what the audit verified to
be right. Everything is synthetic and small: no network, nothing written outside pytest's tmp_path, one short NUTS
chain shared by the tests that need a fitted model (and one inside the planner test).

    cd vertical-lab && python -m pytest twin/tests/test_audit594_saas.py -q
"""
import itertools
import sys
import warnings
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np
import pytest

torch = pytest.importorskip("torch")
pytest.importorskip("botorch")
pytest.importorskip("numpyro")

from twin.opt import saas6  # noqa: E402
from twin.opt import think6  # noqa: E402
from twin.opt.gp import Node  # noqa: E402


@pytest.fixture(autouse=True)
def _no_record(monkeypatch, tmp_path):
    """Nothing is written into the repository: the timing record is off and would land in tmp_path anyway."""
    monkeypatch.setenv("TWIN_SAAS_RECORD", "0")
    monkeypatch.setenv("TWIN_SAAS_OUT", str(tmp_path))
    monkeypatch.delenv("TWIN_SAAS_NUTS", raising=False)


def _ei(mu, sd, best):
    from scipy.stats import norm
    z = (mu - best) / np.maximum(sd, 1e-9)
    return (mu - best) * norm.cdf(z) + sd * norm.pdf(z)


def _stub_fit(diag=None):
    """A stand-in for ``saas6.fit_nuts``: loads 16 fixed draws, records its arguments, returns the given diagnostics."""
    calls = []

    def fit(model, seed=0, warmup=None, samples=None, thinning=None, max_tree_depth=None):
        d = model.train_inputs[0].shape[-1]
        S = 16
        model.load_mcmc_samples(dict(mean=torch.zeros(S, dtype=torch.double),
                                     outputscale=torch.ones(S, dtype=torch.double),
                                     noise=torch.full((S, 1), 1e-2, dtype=torch.double),
                                     lengthscale=torch.ones(S, 1, d, dtype=torch.double)))
        model.eval()
        calls.append(dict(seed=seed, n=int(model.train_inputs[0].shape[-2]), warmup=warmup, samples=samples,
                          thinning=thinning, max_tree_depth=max_tree_depth))
        nuts = dict(divergences=0, accept_prob=0.9, r_hat_max=1.01, n_eff_min=120.0, warmup=warmup, samples=samples,
                    thinning=thinning, kept=S)
        nuts.update(diag or {})
        return dict(wall_s=0.0, cpu_s=0.0, nuts=nuts)

    return fit, calls


@pytest.fixture(scope="module")
def fitted():
    """One short NUTS chain (16 kept draws) on 24 rows in 8 inputs, the targets zero-inflated like the twin's utility."""
    import os
    old = {k: os.environ.get(k) for k in ("TWIN_SAAS_RECORD",)}
    os.environ["TWIN_SAAS_RECORD"] = "0"
    try:
        rng = np.random.default_rng(3)
        n, d = 24, 8
        X = rng.random((n, d))
        f = np.sin(5 * X[:, 0]) + 0.6 * X[:, 1] ** 2
        y = np.where(X[:, 2] > 0.55, 0.0, 0.4 + 0.25 * f + 0.02 * rng.standard_normal(n))
        nd = saas6.SaasNode(seed=3)
        nd.ymean, nd.ystd = float(y.mean()), float(y.std() + 1e-6)
        m = saas6.saas_model(X, (y - nd.ymean) / nd.ystd)
        saas6.fit_nuts(m, seed=3 + n, warmup=128, samples=64, thinning=4)
        nd.model, nd.n = m, n
        from scipy.stats import qmc
        return dict(node=nd, X=X, y=y, g=saas6.TinySAAS(nd), U=qmc.Sobol(d, seed=11).random(384),
                    Xp=qmc.Sobol(d, seed=7).random(84))
    finally:
        for k, v in old.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


def _per_draw(g, U):
    mus, vs = [], []
    for s in range(len(g.os)):
        Ks = g._k(U, g.X, s)
        mus.append(g.c[s] + Ks @ g.alpha[s])
        V = np.linalg.solve(g.L[s], Ks.T)
        vs.append(np.maximum(g.os[s] - (V * V).sum(0), 0.0))
    return np.array(mus), np.array(vs)


def _hand_model(v, n=60, d=23, col=20, S=16):
    """A real BoTorch SAAS model whose draws are set by hand: two active inputs, the rest switched off, and one draw's
    lengthscale on a column that is constant in the data set to ``v``."""
    rng = np.random.default_rng(5)
    X = rng.random((n, d))
    X[:, col] = 0.5
    y = np.where(X[:, 2] > 0.6, 0.0, 0.4 + 0.3 * np.sin(4 * X[:, 0]) + 0.02 * rng.standard_normal(n))
    nd = saas6.SaasNode(seed=5)
    nd.ymean, nd.ystd = float(y.mean()), float(y.std() + 1e-6)
    m = saas6.saas_model(X, (y - nd.ymean) / nd.ystd)
    ls = torch.full((S, 1, d), 30.0, dtype=torch.double)
    ls[:, 0, :2] = 0.3
    ls[0, 0, col] = v
    m.load_mcmc_samples(dict(mean=torch.zeros(S, dtype=torch.double), outputscale=torch.ones(S, dtype=torch.double),
                             noise=torch.full((S, 1), 1e-4, dtype=torch.double), lengthscale=ls))
    m.eval()
    nd.model, nd.n = m, n
    U = rng.random((40, d))
    U[:, col] = 0.5
    return nd, U


def _al_view(pol, extra=None):
    """A synthetic aluminum view: 11 Sobol designs and Al-2Li (Li at its bound), each tested once."""
    sp = pol.space
    first = sp.repair({**{e: 0.0 for e in sp.elements}, "Li": 2.0, **pol.proc0})
    designs, inputs, tests = {}, {}, []
    rng = np.random.default_rng(1)
    for j, d in enumerate(sp.sample(11, seed=77, kind="sobol") + [first]):
        did = j + 1
        inputs[did], designs[did] = d, sp.composition(d)
        li2 = d is first
        tests.append(dict(design=did, build=None,
                          measured=dict(ys_MPa=220.0 if li2 else float(rng.uniform(220, 420)),
                                        el_pct=18.0 if li2 else float(rng.uniform(4, 14)),
                                        rel_density=0.9946 if li2 else 0.997)))
    v = dict(now_h=24.0 * 400, lots={}, builds={}, tests=tests, designs=designs, design_inputs=inputs, budget_left=1e9,
             estimate=lambda a: 1500.0, crucible_cm3=225, sims=[], vertical=True)
    v.update(extra or {})
    return v, first


def _key(sp, d):
    return tuple(round(d.get(e, 0.0), 3) for e in sp.elements)


# ===================================================================================== verified correct (these pass)
def test_nuts_settings_are_botorch_defaults(monkeypatch):
    """saas6.py:432-440 and 88-94: the chain's settings are read from BoTorch's own signature (512 warm-up, 256
    samples, thinning 16, tree depth 6); ``TWIN_SAAS_NUTS`` moves the first three only (no workflow sets it)."""
    import inspect
    from botorch.fit import fit_fully_bayesian_model_nuts as f
    p = inspect.signature(f).parameters
    assert saas6.nuts_setting() == dict(warmup=p["warmup_steps"].default, samples=p["num_samples"].default,
                                        thinning=p["thinning"].default, max_tree_depth=p["max_tree_depth"].default)
    assert saas6.nuts_setting() == dict(warmup=512, samples=256, thinning=16, max_tree_depth=6)
    monkeypatch.setenv("TWIN_SAAS_NUTS", "40,24,3")
    assert saas6.nuts_setting() == dict(warmup=40, samples=24, thinning=3, max_tree_depth=6)


def test_model_is_botorch_saas_without_transforms():
    """saas6.py:443-448: the model is BoTorch's ``SaasFullyBayesianSingleTaskGP`` with its ``SaasPyroModel`` (half-Cauchy
    global shrinkage 0.1, half-Cauchy(1) inverse squared lengthscales, Matern-5/2), with no input or outcome transform:
    scaling is the caller's job."""
    from botorch.models.fully_bayesian import SaasFullyBayesianSingleTaskGP, SaasPyroModel
    X = np.random.default_rng(0).random((6, 4))
    m = saas6.saas_model(X, np.arange(6.0))
    assert type(m) is SaasFullyBayesianSingleTaskGP and isinstance(m.pyro_model, SaasPyroModel)
    assert getattr(m, "input_transform", None) is None and getattr(m, "outcome_transform", None) is None
    assert m.train_inputs[0].dtype == torch.double


def test_saasbo_inputs_are_in_the_unit_cube():
    """spaces.py:76-79: SAASBO's GP inputs (``Space.encode``) are clipped to [0, 1], as the SAAS prior assumes."""
    for key in ("flaime_al", "onr_cu"):
        pol = saas6.make("saasbo", key, 0)
        X = np.array([pol.space.encode(d) for d in pol.space.sample(64, seed=1, kind="sobol")])
        assert X.shape[1] == pol.space.dim and X.min() >= 0.0 and X.max() <= 1.0


def test_refit_at_every_new_result_with_its_own_seed(monkeypatch):
    """saas6.py:485-528: a fresh chain whenever the rows changed in number, none when they did not, seeded
    ``seed + rows`` (deterministic), and the targets standardized before the fit."""
    fit, calls = _stub_fit()
    monkeypatch.setattr(saas6, "fit_nuts", fit)
    rng = np.random.default_rng(0)
    X, y = rng.random((12, 5)), rng.random(12)
    nd = saas6.SaasNode(seed=7)
    nd.fit(X[:10], y[:10])
    nd.fit(X[:10], y[:10])
    nd.fit(X[:11], y[:11])
    nd.fit(X, y)
    assert [c["n"] for c in calls] == [10, 11, 12] and [c["seed"] for c in calls] == [17, 18, 19]
    assert all((c["warmup"], c["samples"], c["thinning"], c["max_tree_depth"]) == (512, 256, 16, 6) for c in calls)
    assert nd.fits == 3 and abs(nd.ymean - y.mean()) < 1e-12 and abs(nd.ystd - (y.std() + 1e-6)) < 1e-12


def test_tinysaas_gives_botorch_mixture_moments(fitted):
    """saas6.py:601-614: on ordinary draws the numpy stand-in's mean and standard deviation are the BoTorch
    posterior's mixture moments (law of total variance over the 16 draws)."""
    nd, g, U = fitted["node"], fitted["g"], fitted["U"]
    mu, sd = g.predict(U)
    mu_b, sd_b = nd._predict(U)
    assert np.abs(mu - mu_b).max() < 1e-5 and np.abs(sd - sd_b).max() < 1e-5
    assert len(g.os) == 16


def test_botorch_ei_is_the_average_over_draws(fitted):
    """The reference the next test compares with: BoTorch's ``ExpectedImprovement`` on a fully Bayesian model is the
    mean over the draws of each draw's analytic EI (``average_over_ensemble_models``)."""
    from botorch.acquisition.analytic import ExpectedImprovement
    nd, g, U, y = fitted["node"], fitted["g"], fitted["U"], fitted["y"]
    mus, vs = _per_draw(g, U)
    best_t = (y.max() - nd.ymean) / nd.ystd
    mine = _ei(mus, np.sqrt(np.maximum(vs, 1e-12)), best_t).mean(0)
    with torch.no_grad():
        bt = ExpectedImprovement(nd.model, best_f=best_t)(torch.as_tensor(U, dtype=torch.double).unsqueeze(1)).numpy()
    big = mine > 1e-3 * mine.max()
    assert np.abs(bt[big] / mine[big] - 1).max() < 1e-3


def test_which_bofn_nodes_carry_the_saas_gp():
    """saas6.py:684-735 with policies2.py:462-475: 'BOFN with SAAS' puts the SAAS GP on print, section and PIP
    (aluminum) and on DED, PIP and screen (copper); the atomize, test, tensile and immersion nodes keep the default
    GP. Its acquisition is BOFN's own (EI per time)."""
    want = {"flaime_al": {"print", "section", "pip"}, "onr_cu": {"ded", "pip", "screen"}}
    for key, saas_nodes in want.items():
        pol = saas6.make("bofn3_saas", key, 0)
        got = {k for k, nodes in pol.nodes.items() if all(isinstance(nd, saas6.SaasNode) for nd in nodes)}
        assert got == saas_nodes
        assert all(nd.kind == "gp" for k, nodes in pol.nodes.items() if k not in saas_nodes for nd in nodes)
        assert (pol.name, pol.acq, pol.denom) == ("bofn3_saas", "ei", "time")


def test_factor_is_fine_on_ordinary_lengthscales():
    """The harness of the crash test below, with nothing extreme in it: the stand-in factors and matches BoTorch."""
    nd, U = _hand_model(1.0)
    g = saas6.TinySAAS(nd)
    assert np.abs(g.predict(U)[0] - nd._predict(U)[0]).max() < 1e-6


# ============================================================================= proven wrong (these fail until fixed)
@pytest.mark.xfail(strict=True, reason="audit 594 saas-chol: TinySAAS._factor (saas6.py:577-592) takes distances from "
                   "|a|^2+|b|^2-2ab on uncentered X/lengthscale and calls np.linalg.cholesky bare; it raises LinAlgError "
                   "(and before that returns wrong numbers) on a draw BoTorch's own posterior handles. Nine grid runs "
                   "died here")
def test_stand_in_survives_a_draw_botorch_handles():
    nd, U = _hand_model(1e-8)
    mu_b, sd_b = nd._predict(U)                      # BoTorch: finite, and blind to a lengthscale on a constant column
    assert np.isfinite(mu_b).all() and np.isfinite(sd_b).all()
    g = saas6.TinySAAS(nd)                           # today: numpy.linalg.LinAlgError, Matrix is not positive definite
    assert np.abs(g.predict(U)[0] - mu_b).max() < 1e-4


@pytest.mark.xfail(strict=True, reason="audit 594 saas-chol: before it raises, the stand-in is silently wrong: with one "
                   "draw's lengthscale at 1e-7 on a constant column its mean is off BoTorch's by more than 1e-4")
def test_stand_in_matches_botorch_on_a_short_lengthscale():
    nd, U = _hand_model(1e-7)
    g = saas6.TinySAAS(nd)
    assert np.abs(g.predict(U)[0] - nd._predict(U)[0]).max() < 1e-4


@pytest.mark.xfail(strict=True, reason="audit 594 saas-ei: SAASBO's EI is analytic EI of ONE Gaussian with the mixture's "
                   "mean and variance (policies3.py:194-196 on TinySAAS.predict), not the average of each draw's EI as "
                   "in Eriksson & Jankowiak 2021 and BoTorch")
def test_ei_is_averaged_over_the_draws(fitted):
    nd, g, U, y = fitted["node"], fitted["g"], fitted["U"], fitted["y"]
    best = y.max()
    mu, sd = g.predict(U)
    twin = np.maximum(_ei(mu, sd, best), 1e-12)                       # what GPBO3.propose scores
    mus, vs = _per_draw(g, U)
    avg = _ei(mus * nd.ystd + nd.ymean, np.sqrt(np.maximum(vs, 1e-12)) * nd.ystd, best).mean(0)
    big = avg > 1e-2 * avg.max()
    assert np.abs(twin[big] / avg[big] - 1).max() < 0.05


@pytest.mark.xfail(strict=True, reason="audit 594 saas-believer: the kriging believer conditions every draw on the "
                   "MIXTURE's mean at the pending designs (policies3.py:186, saas6.py:627-637), so it moves the posterior "
                   "mean and removes between-draw variance with no new data; a believer must leave the mean where it was")
def test_believer_leaves_the_posterior_mean_alone(fitted):
    g, U, Xp = fitted["g"], fitted["U"], fitted["Xp"]
    mu0, _ = g.predict(U)
    gb = g.with_rows(Xp, g.predict(Xp)[0])           # 84 pending designs on 24 results: the record's median ratio
    mu1, _ = gb.predict(U)
    assert np.abs(mu1 - mu0).max() < 1e-3 * fitted["node"].ystd


@pytest.mark.xfail(strict=True, reason="audit 594 saas-believer: per draw, a believer step keeps the draws' means and "
                   "so their spread; the twin's cuts the between-draw variance over the pool to about a quarter")
def test_believer_keeps_the_spread_between_draws(fitted):
    g, U, Xp = fitted["g"], fitted["U"], fitted["Xp"]
    b0 = _per_draw(g, U)[0].var(0)
    gb = g.with_rows(Xp, g.predict(Xp)[0])
    b1 = _per_draw(gb, U)[0].var(0)
    assert np.median(b1 / b0) > 0.9


@pytest.mark.xfail(strict=True, reason="audit 594 saas-repeat: perturb_design (policies2.py:225-235) clips at the bound, "
                   "so about 42 % of the local moves around a one-element design at its bound (Al-2Li, the reference seed "
                   "Al-1Zr) ARE that design again; SAASBO's pool is half local moves")
def test_local_moves_leave_the_parent():
    pol = saas6.make("saasbo", "flaime_al", 0)
    sp = pol.space
    base = sp.repair({**{e: 0.0 for e in sp.elements}, "Li": 2.0, **pol.proc0})
    out = [d for d in (pol.perturb_design(base) for _ in range(400)) if d is not None]
    same = sum(_key(sp, d) == _key(sp, base) for d in out)
    assert same / len(out) < 0.05


@pytest.mark.xfail(strict=True, reason="audit 594 saas-repeat: the engine files a design under its composition "
                   "(round5.Campaign5.design_id) and keeps the FIRST process settings; a composition proposed again with "
                   "other settings is printed (policies.py:159-163) and modeled (policies3.py:180) at the first ones")
def test_process_settings_of_a_second_proposal_reach_the_print_and_the_model():
    from twin import round5
    pol = saas6.make("saasbo", "flaime_al", 0)
    sp = pol.space

    class Stub:
        design_id = round5.Campaign5.design_id
    st = Stub()
    st.space, st._dindex, st.ids, st.designs, st._vd, st._vi = sp, {}, itertools.count(1), {}, {}, {}
    first = sp.repair({**{e: 0.0 for e in sp.elements}, "Li": 2.0, **pol.proc0})
    again = dict(first, P_W=first["P_W"] * 1.3, v_mm_s=first["v_mm_s"] * 0.8)
    st.design_id(first)
    did = st.design_id(again)
    printed = pol.print_action(dict(lots={"L": dict(design=did)}, design_inputs=st._vi), "L")["params"][0]
    assert abs(printed["P_W"] - again["P_W"]) < 1e-9                      # what the lab prints
    assert np.allclose(sp.encode(st._vi[did]), sp.encode(again))         # what the planner's GP row says


@pytest.mark.xfail(strict=True, reason="audit 594 saas-repeat: a pick whose composition already has a result is deleted "
                   "from the pending set at the next call (policies3.py:162-165), the cache key is unchanged "
                   "(policies3.py:177-179), and the same pick is returned again at every call until a result arrives; a "
                   "committed five-year SAASBO row has 1,747 of 2,217 tests on one design")
def test_a_design_in_flight_is_not_proposed_again(monkeypatch):
    monkeypatch.setenv("TWIN_SAAS_NUTS", "48,32,2")
    pol = saas6.make("saasbo", "flaime_al", 0)
    sp = pol.space
    v, first = _al_view(pol)
    pol.init, pol._init_kinds = [], []                     # the initial designs are done
    moves = []
    while len(moves) < 6:                                  # local moves that keep the tested design's composition
        d = pol.perturb_design(first)
        if d is not None and _key(sp, d) == _key(sp, first):
            moves.append(d)
    pol.pool = lambda view: [dict(d) for d in moves]
    a1 = pol.propose(v, 1)[0]
    pol.admitted(a1)                                       # the lab starts it
    a2 = pol.propose(v, 1)[0]                              # nothing has come back
    assert any(abs(a1["design"][k] - a2["design"][k]) > 1e-12 for k in a1["design"])


@pytest.mark.xfail(strict=True, reason="audit 594 saas-diag: fit_nuts collects divergences, acceptance, split R-hat and "
                   "effective size (saas6.py:398-429) and SaasNode.fit uses the draws whatever they say "
                   "(saas6.py:510-528): no retry, no flag, no warning. 60 of 187 recorded default chains fail a check")
def test_a_chain_that_failed_its_diagnostics_is_not_used_silently(monkeypatch):
    fit, calls = _stub_fit(dict(divergences=85, accept_prob=0.51, r_hat_max=1.59, n_eff_min=5.7))   # a recorded chain
    monkeypatch.setattr(saas6, "fit_nuts", fit)
    rng = np.random.default_rng(0)
    nd = saas6.SaasNode(seed=1)
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        nd.fit(rng.random((20, 5)), rng.random(20))
    flagged = any(bool(getattr(nd, a, False)) for a in ("bad_fit", "fit_failed", "diverged", "suspect"))
    assert len(calls) > 1 or not nd.ready() or flagged or any("diverg" in str(x.message).lower() or
                                                              "r-hat" in str(x.message).lower() for x in w)


@pytest.mark.xfail(strict=True, reason="audit 594 saas-bofn-inputs: the SAAS nodes of BOFN get upstream outputs in their "
                   "own units (logit density about 3-5, log10 crack density about -2-0, log grain size) while BoTorch's "
                   "SAAS prior assumes inputs in [0, 1]; BoTorch's warning is silenced by gp.py:21")
def test_bofn_saas_node_inputs_are_in_the_unit_cube():
    pol = saas6.make("bofn3_saas", "flaime_al", 0)
    sp = pol.space
    rng = np.random.default_rng(0)
    designs, inputs, builds, lots, sims = {}, {}, {}, {}, []
    for j, d in enumerate(sp.sample(8, seed=5, kind="sobol")):
        did = j + 1
        inputs[did], designs[did] = d, sp.composition(d)
        sims.append(dict(design=did, kind="sim_open", out=dict(kou_K=float(rng.uniform(20, 300)),
                                                                liquidus_C=float(rng.uniform(620, 900)))))
        lots[f"L{did}"] = dict(design=did, remaining_g=0.0, gas=False,
                               measured=dict(oxygen_ppm=float(rng.uniform(300, 1500)),
                                             sem=dict(satellite_frac=float(rng.uniform(0.02, 0.3)))))
        meas = [dict(rel_density=float(rng.uniform(0.95, 0.999)), crack_density=float(rng.uniform(0.0, 0.6)),
                     params={x.name: float(x.from_unit(rng.random())) for x in sp.process[3:]}) for _ in range(9)]
        builds[f"B{did}"] = dict(design=did, lot=f"L{did}", measured=meas, bars_at=0,
                                 pip=dict(ys_MPa=float(rng.uniform(180, 520)), uts_MPa=float(rng.uniform(220, 600)),
                                          ue_pct=float(rng.uniform(1, 18))),
                                 section=dict(ebsd=dict(grain_um=float(rng.uniform(0.8, 60)),
                                                        equiaxed_frac=float(rng.uniform(0, 1)))))
    D = pol.datasets(dict(now_h=7200.0, lots=lots, builds=builds, tests=[], designs=designs, design_inputs=inputs,
                          sims=sims, deposits={}))
    for k in ("print", "section", "pip"):
        assert isinstance(pol.nodes[k][0], saas6.SaasNode)
        X = np.array(D[k][0])
        assert X.min() >= -1e-9 and X.max() <= 1 + 1e-9, k


@pytest.mark.xfail(strict=True, reason="audit 594 saas-switch: the 0.5 h rule ('a suggestion takes at most this long', "
                   "round6c.py:118-123) is tested per node output with SAASBO's own cost law (saas6.py:504-509); one "
                   "BOFN-SAAS decision fits several outputs, and the committed rows charge up to 0.99 h for one call")
def test_one_bofn_saas_suggestion_stays_under_the_switch_threshold(monkeypatch):
    fit, calls = _stub_fit()
    monkeypatch.setattr(saas6, "fit_nuts", fit)
    pol = saas6.make("bofn3_saas", "flaime_al", 0)
    led = think6.attach(pol)
    rng = np.random.default_rng(0)
    X = rng.random((891, 24))                               # 99 builds x 9 cubes: the print node's rows
    for nd in pol.nodes["print"]:                           # one decision fits both of the node's outputs
        nd.max_n, nd.fallback_h = None, 0.5                 # as round6c.Twin6c sets them (uncap, think)
        nd.fit(X, rng.random(891))
    assert led["s"] / 3600.0 <= 0.5


@pytest.mark.xfail(strict=True, reason="audit 594 saas-cap: past max_n the kept rows number max_n at every call, the "
                   "'nothing new' test compares only the count (gp.py:53-60, saas6.py:496-503), and the model is never "
                   "rebuilt. Round 2's BOFN-with-SAAS print node (max_n=400, 9 rows a build) froze in 12 of 12 runs; "
                   "round 6's grid runs are uncapped")
def test_a_capped_node_keeps_learning(monkeypatch):
    fit, calls = _stub_fit()
    monkeypatch.setattr(saas6, "fit_nuts", fit)
    rng = np.random.default_rng(0)
    X, y = rng.random((14, 4)), rng.random(14)
    nd = saas6.SaasNode(max_n=8, seed=0)
    nd.fit(X[:8], y[:8])
    nd.fit(X, y)                                            # six new results
    assert len(calls) == 2
    nd2 = Node("gp", refit_every=1, max_n=8)                # round 2's node, the same rule
    nd2.fit(X[:8], y[:8])
    m0 = nd2.model
    nd2.fit(X, y)
    assert nd2.model is not m0


@pytest.mark.xfail(strict=True, reason="audit 594 saas-think: an acquisition is charged saas_acq_s(finished results) "
                   "(policies3.py:204-208); the believer factors 16 matrices on results + pending rows, the law was timed "
                   "with 8 pending designs, and the recorded runs carried 49-313 (median 3.5 times the results)")
def test_acquisition_charge_grows_with_pending_rows(monkeypatch):
    fit, calls = _stub_fit()
    monkeypatch.setattr(saas6, "fit_nuts", fit)
    charges = []
    for n_pending in (0, 200):
        pol = saas6.make("saasbo", "flaime_al", 0)
        led = think6.attach(pol)
        v, _ = _al_view(pol)
        pol.init, pol._init_kinds = [], []
        for d in pol.space.sample(n_pending, seed=5, kind="sobol") if n_pending else []:
            pol.inflight_x[pol._dkey(d)] = pol.space.encode(d)
        pol.propose(v, 1)
        charges.append(led["acq_s"])
    assert charges[1] > charges[0]
