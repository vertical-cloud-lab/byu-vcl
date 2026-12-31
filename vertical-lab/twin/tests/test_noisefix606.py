"""PR 606, stage 0: part 2's noise fixes inside the planners (``twin/opt/noisefix606.py``) and part 2's recommendation
rule in the lab's protocol (``twin/confirm606.py``, ``RULE = "part2"``). No twin is run; the replay test reads the
pilot's committed traces. Everything is simulated."""
import json
import lzma
import math
import sys
import warnings
from pathlib import Path

VL = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(VL))

import numpy as np  # noqa: E402
import pytest  # noqa: E402
import torch  # noqa: E402

from twin import confirm606 as CF  # noqa: E402
from twin import spaces  # noqa: E402
from twin.opt import acqopt as AO  # noqa: E402
from twin.opt import arms606 as A6  # noqa: E402
from twin.opt import bo7  # noqa: E402
from twin.opt import noisefix606 as NF  # noqa: E402

warnings.simplefilter("ignore")
SMALL_GA = dict(pop=16, gens=3, n_seed=4, polish_top=0, polish_rand=0, polish_iter=5)
PILOT = VL / "out" / "twin6" / "checks" / "pilot606" / "results"


@pytest.fixture
def mode():
    """Set the noise mode for one test and put the library default back after it."""
    old = NF.MODE

    def set_(m):
        NF.set_mode(m)

    yield set_
    NF.set_mode(old)


def _nine_view(seed=0):
    """Round 7's synthetic view with nine measured cubes a build (the bars cube first), the crack readings scattered
    around each build's own level, one build clearly cracked."""
    from twin.tests.test_bofn7 import _al_view
    v = _al_view()
    r = np.random.default_rng(seed)
    for k, (bid, B) in enumerate(v["builds"].items()):
        m0 = B["measured"][0]
        level = 0.2 if k == 1 else 0.01
        cubes = [dict(m0)]
        for _ in range(8):
            p = {x: float(y) * float(r.uniform(0.97, 1.03)) for x, y in m0["params"].items()}
            cubes.append(dict(rel_density=float(m0["rel_density"]) + float(r.normal(0, 0.001)),
                              crack_density=max(0.0, float(r.normal(level, 0.5 * level))), params=p))
        B["measured"] = cubes
    return v


def _small(name, key="flaime_al"):
    pol = A6.make(name, key, 0) if name in A6.POLICIES else bo7.make(name, key, 0)
    pol.GA = dict(SMALL_GA)
    pol.init = []
    return pol


def _capture_acq(monkeypatch):
    built = []
    orig = bo7.Acq

    class Spy(orig):
        def __init__(self, *a, **kw):
            super().__init__(*a, **kw)
            built.append((self, kw))

    monkeypatch.setattr(bo7, "Acq", Spy)
    return built


# ------------------------------------------------------------------------------------------------- V2 and V3
def test_nine_cubes_is_part2s_crack_row():
    """A build's crack row is the log of its nine readings' mean, its known variance the delta method's, floored
    (``replay606``'s ``crack9`` and ``var9``)."""
    B = dict(bars_at=0, measured=[dict(rel_density=0.99, crack_density=c, params={}) for c in
                                  (0.0, 0.02, 0.04, 0.0, 0.1, 0.0, 0.03, 0.0, 0.01)])
    c = NF.nine_cubes(B)
    a = np.array([m["crack_density"] for m in B["measured"]])
    assert c["n"] == 9 and c["mean"] == pytest.approx(a.mean())
    assert c["y"] == pytest.approx(math.log(a.mean() + 0.01))
    assert c["var"] == pytest.approx(max(a.var(ddof=1) / 9 / (a.mean() + 0.01) ** 2, 0.01 / 9))
    one = NF.nine_cubes(dict(bars_at=0, measured=[dict(rel_density=0.99, crack_density=0.3, params={})]))
    assert one["n"] == 1 and one["var"] == NF.YVAR_FLOOR


def test_data_al_nine_rows_and_pass(mode):
    """``data_al(nine=True)``: the same rows, the crack rows the nine-cube means with their variances, and a build's
    pass reads the mean; off (the pilot's), the bars cube alone."""
    v = _nine_view()
    dom = AO.Domain(spaces.AL)
    D0 = bo7.data_al(None, v, dom, nine=False)
    D9 = bo7.data_al(None, v, dom, nine=True)
    assert np.allclose(D0.q["log_crack"][0], D9.q["log_crack"][0])
    assert np.allclose(D0.q["log_por"][1], D9.q["log_por"][1]) and np.allclose(D0.q["log_por"][0], D9.q["log_por"][0])
    ys = [NF.nine_cubes(B)["y"] for B in v["builds"].values()]
    assert np.allclose(D9.q["log_crack"][1], ys) and len(D9.yvar["log_crack"]) == len(ys)
    assert not D0.yvar and D0.q["log_crack"][1] != D9.q["log_crack"][1]
    mode("pilot")
    assert not bo7.data_al(None, v, dom).nine                      # the library default is the pilot's


def test_fixed_noise_fit_is_part2s_and_conditions_with_each_rows_variance():
    """``FixedNoiseFit`` fits as part 2's ``fit_fixed`` (same seed rule, same model) and conditions on a new row
    with that row's own known variance: the conditioned model predicts as a model built on all rows with the same
    hyperparameters."""
    r = np.random.default_rng(0)
    X = r.uniform(size=(24, 3))
    Y = np.sin(3 * X[:, 0]) + 0.3 * X[:, 1] + r.normal(0, 0.1, 24)
    V = r.uniform(0.002, 0.05, 24)
    f = NF.FixedNoiseFit("log_crack", "gp", growth=0.5, n_min=4, seed=3)
    assert f.update(X[:20], Y[:20], V[:20]) == "fit"
    ref = NF.fit_fixed(X[:20], Y[:20], V[:20], 3)
    Xt = torch.as_tensor(r.uniform(size=(5, 3)))
    with torch.no_grad():
        assert torch.allclose(f.model.posterior(Xt).mean, ref.posterior(Xt).mean, atol=1e-8)
    assert f.update(X, Y, V) == "cond"
    full = NF.fixed_noise_gp(torch.as_tensor(X), torch.as_tensor(Y).reshape(-1, 1), torch.as_tensor(V))
    sd = {k: x for k, x in f.model.state_dict().items() if "noise_covar.noise" not in k or "second" in k}
    full.load_state_dict(sd, strict=False)
    full.eval()
    # the same hyperparameters and outcome transform as the conditioned model (Standardize kept from the fit)
    full.outcome_transform.load_state_dict(f.model.outcome_transform.state_dict())
    full.likelihood.noise_covar.noise = torch.as_tensor(V) / f.model.outcome_transform.stdvs.reshape(-1)[0] ** 2
    full.set_train_data(full.train_inputs[0], ((torch.as_tensor(Y) - f.model.outcome_transform.means.reshape(-1)[0])
                                               / f.model.outcome_transform.stdvs.reshape(-1)[0]), strict=False)
    with torch.no_grad():
        assert torch.allclose(f.model.posterior(Xt).mean, full.posterior(Xt).mean, atol=1e-6)
    assert NF.new_build_var(f.model).numel() == 1 and float(NF.new_build_var(f.model)[0]) > 0


# ------------------------------------------------------------------------------------------------- V1
def test_build_scatter_adds_fixed_draws_of_the_noise():
    """``BuildScatter``: latent sample + sd * fixed draws - bar; the same draws for every candidate and every call,
    a candidate's (a call of q points) independent of the baseline's (a call of all its points), one sd per MCMC draw
    for a fully Bayesian model."""
    c = NF.BuildScatter(1, 0.5, 0.04, seed=11)
    Z = torch.zeros(64, 5, 7, 3)                                    # (mc, batch, n, m)
    a, b = c(Z), c(Z)
    assert a.shape == (64, 5, 7) and torch.equal(a, b)
    assert torch.equal(a[:, 0], a[:, 4])                           # shared over the batch of candidates
    e = (a + 0.5) / 0.2
    assert abs(float(e.mean())) < 0.2 and abs(float(e.std()) - 1.0) < 0.2
    base = c(torch.zeros(64, 300, 3))                               # the baseline's 300 points
    cand = c(torch.zeros(64, 5, 1, 3))                              # five candidates, q = 1
    assert torch.equal(cand[:, 0], cand[:, 4])                      # the same draws for every candidate
    assert not torch.equal(cand[:, 0, 0], base[:, 0])               # not the first baseline point's (review)
    assert torch.equal(c(torch.zeros(64, 300, 3)), base)            # fixed: the same again
    ens = NF.BuildScatter(0, 0.0, torch.tensor([0.01, 0.04, 0.09]), seed=1)
    Ze = torch.zeros(32, 2, 3, 4, 2)                                # (mc, batch, mcmc, n, m)
    out = ens(Ze)
    assert out.shape == (32, 2, 3, 4)
    assert torch.allclose(out[:, :, 1] / out[:, :, 0], torch.full_like(out[:, :, 0], 2.0))


def test_new_build_var_reads_each_kind_of_model():
    """The variance a new build adds: a homoskedastic model's noise, a fixed-noise model's learned extra (outcome
    units)."""
    r = np.random.default_rng(1)
    X, Y = r.uniform(size=(15, 2)), r.normal(size=15)
    f = bo7.Fit("log_por", "gp", growth=0.0, n_min=1, seed=0)
    f.update(X, Y)
    m = f.model
    sd2 = float(m.outcome_transform.stdvs.reshape(-1)[0]) ** 2
    assert float(NF.new_build_var(m)[0]) == pytest.approx(float(m.likelihood.noise.reshape(-1)[0]) * sd2)
    g = NF.fit_fixed(X, Y, np.full(15, 0.05), 0)
    sd2 = float(g.outcome_transform.stdvs.reshape(-1)[0]) ** 2
    assert float(NF.new_build_var(g)[0]) == pytest.approx(float(g.likelihood.second_noise_covar.noise.reshape(-1)[0])
                                                         * sd2)


# ------------------------------------------------------------------------------------------------- the planners
def test_pilot_mode_planners_are_the_pilots(mode, monkeypatch):
    """``noise=pilot`` (the ablation, and the library default): gpbo7's crack model is a plain ``Fit`` on the bars
    cube and its constraints the pilot's latent ones."""
    mode("pilot")
    built = _capture_acq(monkeypatch)
    pol = _small("gpbo7")
    pol.propose(_nine_view(), 3)
    acq, kw = built[0]
    assert type(pol.fits["log_crack"]) is bo7.Fit and pol.noise_mode == "pilot"
    assert kw.get("scatter") is False and acq.scatter is None
    assert not any(isinstance(c, NF.BuildScatter) for c in acq.cons)


@pytest.mark.parametrize("name", ["gpbo7", "gpbo7_ei"])
def test_fixed_mode_gpbo7_family(mode, monkeypatch, name):
    """``noise=fixed``: the crack model is V2 + V3 (``FixedNoiseFit`` on the nine-cube means with their variances)
    and the constraints V1's, with the porosity model's noise and the crack model's learned extra; ``gpbo7_ei``'s
    best_f reads the nine-cube pass."""
    mode("fixed")
    built = _capture_acq(monkeypatch)
    pol = _small(name)
    v = _nine_view()
    pol.propose(v, 3)
    acq, kw = built[0]
    f = pol.fits["log_crack"]
    assert isinstance(f, NF.FixedNoiseFit) and pol.noise_mode == "fixed"
    D9 = bo7.data_al(None, v, pol.dom, nine=True)
    assert np.allclose(f.Y.numpy().ravel(), D9.q["log_crack"][1]) and np.allclose(f.V.numpy(), D9.yvar["log_crack"])
    assert all(isinstance(c, NF.BuildScatter) for c in acq.cons) and len(acq.cons) == 2
    sd_por = float(NF.new_build_var(pol.fits["log_por"].model)[0]) ** 0.5
    assert acq.scatter["log_por"] == pytest.approx(sd_por, rel=1e-4)
    assert pol.last_decision["noise"] == "fixed" and pol.last_decision["scatter"]
    if name == "gpbo7_ei":
        assert kw["best_f"] == pytest.approx(max(D9.obs))


def test_fixed_mode_score_arm_reads_the_nine_cube_pass(mode, monkeypatch):
    """``gpbo7_score``: no constraints and no crack model (V1 and V3 don't apply); its rows' pass reads the nine-cube
    mean (V2)."""
    mode("fixed")
    built = _capture_acq(monkeypatch)
    pol = _small("gpbo7_score")
    v = _nine_view()
    pol.propose(v, 3)
    acq, _ = built[0]
    assert acq.cons == [] and acq.scatter is None and list(pol.fits) == [bo7.SCORE]
    D9 = bo7.data_al(None, v, pol.dom, nine=True)
    X, Y, _ = A6.score_rows(D9, v, True)
    assert np.allclose(pol.fits[bo7.SCORE].Y.numpy().ravel(), Y)


def test_fixed_mode_random_filtered_uses_the_predictive_probability(mode):
    """``random_filtered``: V2 + V3 crack model, and P(pass) of a new build (the noise added to the posterior
    variance), which is never more confident than the latent probability."""
    mode("fixed")
    pol = bo7.make("random_filtered", "flaime_al", 0)
    pol.init = []
    pol._setup_opt()
    v = _nine_view()
    Z = [pol.dom.from_design(d) for d in pol._uniform(32, 5)]
    P = pol.p_pass(v, Z)
    assert isinstance(pol.fits["log_crack"], NF.FixedNoiseFit)
    m = pol.fits["log_crack"].model
    X = torch.as_tensor(pol.dom.to_unit(np.asarray(Z, float)))
    with torch.no_grad():
        post = m.posterior(X)
    lc = math.log(bo7.CRACK_FREE + bo7.CRACK_OFF)
    lat = torch.distributions.Normal(0.0, 1.0).cdf((lc - post.mean.reshape(-1)) /
                                                   post.variance.clamp_min(1e-12).sqrt().reshape(-1)).numpy()
    assert np.all(np.abs(P[:, 2] - 0.5) <= np.abs(lat - 0.5) + 1e-9)


def test_fixed_mode_bofn7_crack_node_and_constraints(mode):
    """``bofn7``: the crack node is V2 + V3 (its rows the nine-cube means with their variances, the explicit GP's
    noise one value a row) and the constraints V1's."""
    from twin.opt import bofn7 as BF
    from twin.tests.test_bofn7 import _gp
    mode("fixed")
    pol = BF.make("bofn7", "flaime_al", 0)
    pol.GA = dict(pop=16, gens=3, n_seed=4, polish_top=0, polish_rand=0, polish_iter=5)
    pol.init = []
    pol.REUSE_SCREEN, pol.REUSE_ITER = 4, 3
    v = _nine_view()
    pol.propose(v, 3)
    f = pol.nfits["log_crack"]
    assert isinstance(f, BF.NodeFitFixed) and f.V is not None and len(f.V) == len(f.Y)
    assert pol.last_decision["noise"] == "fixed" and set(pol.last_decision["scatter"]) == {"log_por", "log_crack"}
    part = BF._GPPart(f.model)                                      # the explicit GP with each row's own noise
    Xt = f.model.train_inputs[0][:3] * 0.9
    with torch.no_grad():
        p = f.model.posterior(Xt)
    mu, cov = part.mean_cov(part.scaled(Xt))
    assert torch.allclose(part.raw(mu), p.mean.reshape(-1), atol=1e-6)
    _gp                                                             # the plain-noise path is test_bofn7's


def test_mode_is_read_once_and_kept(mode):
    """A planner keeps the mode it read at its first decision; one saved before stage 0 (no ``noise_mode``) is the
    pilot's."""
    mode("fixed")
    pol = _small("gpbo7")
    pol._setup_opt()
    mode("pilot")
    assert NF.fixed(pol)
    del pol.noise_mode
    assert not NF.fixed(pol)


# ------------------------------------------------------------------------------------------------- the rule
def _trace_view(name, day):
    """A pilot run's aluminum view at ``day`` from its committed trace, with every build's measured cubes (part 2's
    ``replay606.view_at``, the nine cubes in ``measured`` with the bars cube at ``bars_at``)."""
    sys.path.insert(0, str(PILOT / "noise"))
    import replay606 as RP
    space = spaces.SPACES["flaime_al"]
    t = json.load(lzma.open(PILOT / "runs" / name / f"{name}.trace_tested.json.xz", "rt"))
    camp = t["campaigns"]["flaime_al"]
    v, dem, nine = RP.view_at(camp, day * 24.0, space)
    for D in camp["designs"]:
        for B in D.get("builds", []):
            bid = int(B["id"])
            if bid not in v["builds"] or not B.get("all_meas"):
                continue
            i = int(B.get("bars_at", 0))
            cubes = [dict(params=(dict(B.get("params") or {}) if k == i else {}),
                          rel_density=None if m[0] is None else float(m[0]),
                          crack_density=None if m[1] is None else float(m[1])) for k, m in enumerate(B["all_meas"])]
            cubes[i].update(rel_density=float(B["meas_density"]), crack_density=float(B["meas_crack"]))
            v["builds"][bid].update(measured=cubes, bars_at=i)
    return v


@pytest.mark.parametrize("name,day", [("conventional_gpbo7_s0", 365), ("conventional_bofn7_s2", 240),
                                      ("vertical_gpbo7_score_s1", 300), ("vertical_random_filtered_s3", 180),
                                      ("vertical_bofn7_s5", 365)])
def test_part2_rule_reproduces_the_replays_picks(name, day):
    """``confirm606.rank(rule="part2")`` on a pilot run's view gives part 2's replay's pick (``V23|obs``) and its
    stated posterior mean, from the same rows: the rule in every arm is the one part 2 chose and checked."""
    f = PILOT / "noise" / "replay" / f"{name}.jsonl"
    rec = {int(round(json.loads(x)["day"])): json.loads(x) for x in f.read_text().splitlines() if x.strip()}[day]
    want = rec["recs"]["V23|obs"]
    v = _trace_view(name, day)
    seed = int(name.rsplit("_s", 1)[1])
    sc, info = CF.rank("flaime_al", v, seed=seed, rule="part2")
    best = max(sc, key=lambda d: (sc[d]["mean"], -d))
    assert best == want["design"]                       # the pick: exact, on every CPU
    # The stated numbers to the spread of the GP fits across CPUs (stage 0, 2026-12-31; stage0/faults/faults_s0.md,
    # fault 4). The fits' L-BFGS-B steps sum in the BLAS kernel the CPU gets (OpenBLAS picks it at load), so its
    # round-off can move the fitted hyperparameters and the stated mean: stage 0's hosted test job differed from the
    # replay by 6.5e-4 (``random_filtered_s3``) and 1.4e-3 (``bofn7_s5``), with the same picks. Forcing OpenBLAS's
    # Prescott kernel on another CPU reproduced the first, not the second. 2e-3 covers both. It is the nearest check
    # below, not this tolerance, that tells part 2's configuration from the others: the nearest other one with the same
    # pick is 2.9e-3 away, so a shift of 1.47e-3 or more toward it would fail that check falsely (the independent
    # review, 2026-12-31). ``p_feas`` is a share of 512 Monte Carlo draws, so one draw is 1/512: 3 draws
    assert sc[best]["mean"] == pytest.approx(want["mean"], abs=2e-3)
    assert sc[best]["p_feas"] == pytest.approx(want["p_feas"], abs=3 / 512)
    # and the rule is part 2's: of every configuration the replay recorded with this pick, V23|obs's mean is the nearest
    same = {k: r["mean"] for k, r in rec["recs"].items()
            if isinstance(r, dict) and r.get("mean") is not None and r.get("design") == want["design"]}
    assert min(same, key=lambda k: abs(same[k] - sc[best]["mean"])) == "V23|obs"
    assert info["rule"] == "part2"
