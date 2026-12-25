"""Issue 593 audit: GP-BO (opt/policies3.GPBO3 over opt/policies2.GPBO) and SAASBO (opt/saas6).

Each test states what the method or a real lab requires. ``xfail(strict=True)`` marks a finding: the test fails on
today's code, and once the bug is fixed the strict mark fails, so whoever fixes it removes the mark. Tests without the
mark pin behavior the audit checked and found correct."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from twin.opt import policies3 as P3  # noqa: E402
from twin.opt.gp import Node  # noqa: E402


def _al_view(pol, builds=None, tests=None):
    sp = pol.space
    d = pol.reference_seeds()[0]
    L = dict(id=1, design=0, measured=dict(runs=2, failed_runs=0, cut_g=400.0), remaining_g=400.0, proc={}, t=0.0,
             _printed=True)
    return dict(key=pol.key, now_h=100.0, budget_left=1e9, spent=0.0, space=sp, designs={0: sp.composition(d)},
                design_inputs={0: d}, sims=[], lots={1: L}, builds=builds or {}, tests=tests or [], deposits={},
                corr=[], inflight=0, crucible_cm3=225, estimate=lambda a: 500.0, vertical=True, large_g=1000.0,
                pending=[], async_=True), d


# --------------------------------------------------------------------------------------------- GP-1: the frozen GP
@pytest.mark.xfail(strict=True, reason="issue 593 GP-1: past max_n a GP never takes another row (documented in round 6f, notes 17.1; still live whenever uncap is off, e.g. g_arms_cap)")
def test_node_keeps_learning_past_max_n():
    """gp.Node.fit subsamples to max_n rows and then returns early when len(y) == self.n, which always holds once the
    data pass max_n: no later result ever reaches the model (GP-BO, SAASBO, and every BOFN/pKGFN node)."""
    rng = np.random.default_rng(0)
    X, y = rng.random((40, 3)), rng.random(40)
    nd = Node("gp", refit_every=4, max_n=20, seed=0)
    nd.fit(X[:21], y[:21])
    before = nd.model.train_inputs[0].numpy().copy()
    nd.fit(X, y)                                               # 19 new results
    after = nd.model.train_inputs[0].numpy()
    new_rows_in_model = sum(bool(np.isclose(after, r).all(1).any()) for r in X[21:])
    assert not np.array_equal(before, after) and new_rows_in_model > 0


# --------------------------------------------------------------------------------------------- GP-2: Cu inputs
@pytest.mark.xfail(strict=True, reason="issue 593 GP-2 (input noise, low after review): copper GP-BO encodes the design's DED settings, not the nearby block settings its 1 kg deposit was made at")
def test_cu_gpbo_input_is_the_process_the_result_was_made_with():
    """Copper: the 1 kg deposit (and so the tensile and immersion result GP-BO learns from) is made at the best of the
    four small-DED settings (Base2.advance2: L['_best_params']), but GP-BO encodes the design's own DED settings
    (v['design_inputs']), so the model is told the wrong process whenever the best block isn't block 0."""
    pol = P3.GPBO3("onr_cu", 0)
    sp = pol.space
    d = pol.reference_seeds()[0]
    blocks = []
    for i, (P, vv, f) in enumerate(((600.0, 600.0, 6.0), (450.0, 500.0, 5.0), (800.0, 900.0, 8.0), (700.0, 400.0, 4.0))):
        p = {k: d[k] for k in ("superheat_K", "pour_mbar", "amplitude")}
        p.update(P_W=P, v_mm_min=vv, feed_g_min=f)
        blocks.append(dict(rel_density=0.995 if i == 2 else 0.985, crack_density=0.0, beta_prime=0.0, params=p))
    L = dict(id=1, design=0, measured=dict(runs=3, failed_runs=0, cut_g=3000.0), remaining_g=3000.0, proc={},
             t=0.0, _stage="small")
    D = dict(id=2, lot=1, design=0, mode="blown_small", measured=blocks, t=0.0)
    v = dict(key="onr_cu", now_h=100.0, budget_left=1e9, space=sp, designs={0: sp.composition(d)},
             design_inputs={0: d}, sims=[], lots={1: L}, builds={}, tests=[], deposits={2: D}, corr=[], inflight=0,
             crucible_cm3=225, estimate=lambda a: 500.0, vertical=True, large_g=1000.0, pending=[])
    pol.advance2(v)
    acts = pol.advance2(v)
    large = [a for a in acts if a.get("kind") == "large_ded"]
    assert large, "the lot should go on to its 1 kg deposit"
    made = dict(d, **{k: large[0]["params"][k] for k in ("P_W", "v_mm_min", "feed_g_min")})
    assert np.allclose(sp.encode(made), sp.encode(v["design_inputs"][0]))     # what GPBO3.propose encodes


# --------------------------------------------------------------------------------------------- GP-3: failures
@pytest.mark.xfail(strict=True, reason="issue 593 GP-4: unsound builds are skipped and never reach the model")
def test_gpbo_learns_from_an_unsound_build():
    """A design whose build comes out unsound (density < 0.98 or cracks >= 0.3) is skipped (Base2.advance2) and never
    reaches observed(): the GP learns nothing from the failure, while a milder failure that is tested scores 0."""
    pol = P3.GPBO3("flaime_al", 0)
    B = dict(id=2, lot=1, design=0, bars_at=0, t=0.0, measured=[dict(rel_density=0.95, crack_density=0.5, params={})])
    v, _ = _al_view(pol, builds={2: B})
    pol.advance2(v)
    assert B.get("skip")                                       # the engine's records: a failed design, no test asked
    assert any(did == 0 for did, _ in pol.observed(v))


@pytest.mark.xfail(strict=True, reason="issue 591 (known): a failed design stays in GPBO3.inflight_x for good")
def test_gpbo_clears_pending_when_its_design_fails():
    """Known (issue 591): a design whose only build is unsound stays in GPBO3.inflight_x (the kriging believer's
    pending set) for good."""
    pol = P3.GPBO3("flaime_al", 0)
    B = dict(id=2, lot=1, design=0, bars_at=0, t=0.0, measured=[dict(rel_density=0.95, crack_density=0.5, params={})])
    v, d = _al_view(pol, builds={2: B})
    pol.admitted(dict(kind="powder", design=d))
    pol.propose(v, 1)
    assert pol._dkey(d) not in pol.inflight_x


# --------------------------------------------------------------------------------------------- GP-4: SAAS acquisition
@pytest.fixture
def short_nuts(monkeypatch):
    monkeypatch.setenv("TWIN_SAAS_NUTS", "64,32,4")            # 8 draws: enough to show the formula, quick


@pytest.mark.xfail(strict=True, reason="issue 593 GP-5: SAASBO's EI is computed from a moment-matched Gaussian, not averaged over the draws")
def test_saasbo_averages_ei_over_the_hyperparameter_draws(short_nuts):
    """SAASBO (Eriksson & Jankowiak 2021) and BoTorch average the acquisition over the posterior's hyperparameter
    draws. GPBO3.propose computes one EI from the mixture's mean and variance (TinySAAS.predict), a moment-matched
    Gaussian, which is a different function of x."""
    pytest.importorskip("numpyro")
    import torch
    from scipy.stats import norm
    from twin.opt import saas6 as S
    X, y, _ = S.bench_data("onr_cu", 30, 0)
    nd = S.SaasNode(seed=0)
    nd.fit(X, y)
    g = S.TinySAAS(nd)
    top = X[np.argsort(-y)[:10]].repeat(20, 0)               # GP-BO's local moves: near the best results
    Xc = np.clip(top + np.random.default_rng(2).normal(0, 0.05, top.shape), 0, 1)
    best = y.max()

    def ei(mu, sd):
        z = (mu - best) / np.maximum(sd, 1e-9)
        return np.maximum((mu - best) * norm.cdf(z) + sd * norm.pdf(z), 1e-12)

    mu, sd = g.predict(Xc)
    code = ei(mu, sd)                                          # GPBO3.propose's formula on TinySAAS
    with torch.no_grad():
        post = nd.model.posterior(torch.as_tensor(Xc, dtype=torch.double))
        mus = post.mean.squeeze(-1).numpy() * nd.ystd + nd.ymean
        sds = np.sqrt(np.clip(post.variance.squeeze(-1).numpy(), 1e-12, None)) * nd.ystd
    ref = np.mean([ei(mus[s], sds[s]) for s in range(mus.shape[0])], axis=0)
    assert np.allclose(code, ref, rtol=0.05, atol=1e-6)
