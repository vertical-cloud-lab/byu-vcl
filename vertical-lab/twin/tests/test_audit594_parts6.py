"""Audit 594, area parts6, second reader's version: tests for the planners of twin/parts6 (PR 580 and PR 589).

Derived from the first attempt's draft. Tests marked
xfail(strict=True, raises=AssertionError) assert the behavior the named method calls for; they fail on the code as
it is (an AssertionError, nothing else, so a broken setup shows as a failure, not as an expected one) and start to pass,
and so flag themselves, when the finding is fixed. The other tests check things verified to be correct, and pass.
The module skips when ``twin.parts6`` is not importable (the main checkout has no parts6).

Second reader's verdicts (details: vertical-lab/notes/twin_audit594.md):
    parts6-CALPHAD      CONFIRMED  NetModel.calphad reads run.truth.calphad, never booked or charged
    parts6-BOFN-POWDER  CONFIRMED  BOFN's score has no powder-feasibility term (pKGFN's has one)
    parts6-KEEP-ORDER   MINOR      failed lots always count as the newest rows of the standard GP
    parts6-KEEP-BEST    CONFIRMED  node GPs past 160 rows keep the old rows with the largest targets
    parts6-NOISE-FLOOR  MINOR      draft test passed (XPASS); replaced by a check on campaign data
    parts6-SEEDS        MINOR      planner streams repeat across arms at seeds 10 and 20 apart
    parts6-START        MINOR      the BO arms do not share their starting design at a seed
    parts6-OBJECTIVE    CONFIRMED  the incumbent is not the objective at the measured set (test rewritten)
    parts6-ZERO-EI      REFUTED    a flat acquisition still yields a design in BoTorch too (now a passing test)
    parts6-P2-P4        MINOR      P2 and P4 runs are copies through the coupon screen (test rewritten: noise)
    parts6-NO-BASELINE  CONFIRMED  no model-free arm (the BOFN reference always runs Random)
    parts6-FIRST-FIT    new        node hyperparameters fitted on 2 rows are held until the 17th row

Run from the vertical-lab directory of a checkout that has twin/parts6 (PR 580 or PR 589):
    PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 python -m pytest twin/tests/test_audit594_parts6.py -q -p no:cacheprovider
Campaigns here are truncated to at most 420 simulated days (a few CPU-seconds each); nothing is written to the repo.
"""
import sys
from pathlib import Path

_HERE = Path(__file__).resolve()
for _p in reversed([Path.cwd()] + ([_HERE.parents[2]] if len(_HERE.parents) > 2 else [])):
    if (_p / "twin").is_dir() and str(_p) not in sys.path:      # the checkout's vertical-lab (cwd first)
        sys.path.insert(0, str(_p))

import numpy as np  # noqa: E402
import pytest  # noqa: E402

pytest.importorskip("twin.parts6")

from twin.parts6 import engine as E  # noqa: E402
from twin.parts6 import gp as G  # noqa: E402
from twin.parts6 import network as N  # noqa: E402
from twin.parts6 import policies as P  # noqa: E402
from twin.parts6 import sources as S  # noqa: E402
from twin.parts6 import truth as T  # noqa: E402

IS_589 = hasattr(N, "wave_of")
_CACHE = {}


def xfail(reason):
    return pytest.mark.xfail(strict=True, raises=AssertionError, reason=reason)


def _apply(part):
    return S.apply(None, N.wave_of(part)) if IS_589 else S.apply(None)


def _campaign(part, arm, seed, days):
    """One truncated campaign, built as bench.run_one builds it (cached per test session)."""
    key = (part, arm, seed, days)
    if key not in _CACHE:
        _apply(part)
        r = E.Run(part, arm, seed, days)
        pol = P.ARMS[arm](r, seed)
        out = r.run(pol)
        _CACHE[key] = (r, pol, out)
    return _CACHE[key]


def _rows(name="parts6"):
    import json
    import twin.parts6 as pkg
    f = Path(pkg.__file__).resolve().parents[2] / "out" / name / "runs" / "runs.jsonl"
    if not f.exists():
        pytest.skip(f"committed rows not found: {f}")
    return [json.loads(x) for x in f.read_text().splitlines() if x.strip()]


def _nll_per_row(theta, g):
    X, y = g._train()
    yz = (y - y.mean()) / (y.std() + 1e-9)
    return G.GP._nll(theta, X, yz)[0] / len(y)


# ====================================================================================== findings (xfail)
@xfail("audit 594 parts6-CALPHAD: NetModel.calphad calls run.truth.calphad for every candidate, so BOFN and pKGFN get "
       "the truth's own crack index for free (second reader: CONFIRMED)")
def test_network_model_does_not_read_the_truth():
    _apply("P1-injector")
    r = E.Run("P1-injector", "bofn", 0, 30)
    net = P.NetModel(r)

    class Guard:
        touched = []

        def __getattr__(self, k):
            Guard.touched.append(k)
            raise AssertionError("planner code read run.truth." + k)

    r.truth = Guard()
    U = np.random.default_rng(0).random((16, len(r.part.x_bounds)))
    try:
        net.calphad(U)
    except AssertionError:
        pass
    assert Guard.touched == []


@xfail("audit 594 parts6-BOFN-POWDER: BOFN's score has no term for a lot that cannot make a bars plate, so it ranks "
       "such a design like a feasible one (second reader: CONFIRMED)")
def test_bofn_scores_a_lot_that_cannot_make_bars_below_one_that_can(monkeypatch):
    r, pol, out = _campaign("P2-tank", "bofn", 0, 300)
    if len(r.bars) < 3:
        pytest.skip("BOFN has not started modeling in this truncated campaign")
    seen = {}

    def sample(self, U, S=12, rng=None, powder=None, crack=None, **kw):
        M = len(U)
        usable = np.full((S, M), 0.9)
        usable[:, : M // 2] = 1e-4                      # the first half cannot make a bars plate
        z = np.full((S, M), 1.0)
        return dict(usable=usable, margin=0.5 * z, dens=100 * z, defects=0 * z, d50=60 * z, oxy=0.1 * z, hv=300 * z)

    def greedy(U, score, q, **kw):
        seen["score"] = np.asarray(score, float).copy()
        return []

    monkeypatch.setattr(P.NetModel, "sample", sample)
    monkeypatch.setattr(P.NetModel, "update", lambda self, *a, **k: None)
    monkeypatch.setattr(P, "greedy_batch", greedy)
    pol.decide(r, r.t, 1)
    sc = seen["score"]
    half = len(sc) // 2
    assert sc[:half].max() < sc[half:].min()


@xfail("audit 594 parts6-KEEP-ORDER: StdGP._data lists failed lots after all bars sets, so above 160 rows the GP's "
       "'newest half' is failed lots and recent results are dropped (second reader: MINOR)")
def test_stdgp_keeps_its_most_recent_results_under_the_cap():
    r, pol, out = _campaign("P6-horn", "gp", 0, 420)
    X, y = pol._data(r)
    if len(y) <= G.KEEP or len(r.failed) <= 40:
        pytest.skip("the truncated campaign must pass the cap with more than 40 failed lots for this test to mean anything")
    g = G.GP(X.shape[1], "margin")
    g.add(X, y)
    Xk, _ = g._train()
    kept = {tuple(np.round(x, 12)) for x in Xk}
    done = sorted((b for b in r.bars if b.get("full") and b.get("margin") is not None), key=lambda b: b["t_full"])
    recent = done[-40:]
    missing = [b for b in recent if tuple(np.round(b["u"], 12)) not in kept]
    assert not missing, f"{len(missing)} of the 40 most recently finished bars sets are not in the GP's training set"


@xfail("audit 594 parts6-KEEP-BEST: above 160 rows gp._train keeps the 80 largest-target old rows, so every node model "
       "is trained on a sample selected on its own output (second reader: CONFIRMED)")
def test_gp_cap_does_not_select_old_rows_by_their_target():
    rng = np.random.default_rng(0)
    X = rng.random((480, 5))
    y = np.sin(3 * X[:, 0]) + 0.5 * rng.normal(size=480)
    g = G.GP(5, "node")
    g.add(X, y)
    Xk, yk = g._train()
    assert len(yk) <= G.KEEP
    old = y[: len(y) - G.KEEP // 2]
    kept_old = yk[: len(yk) - G.KEEP // 2]
    # an unbiased subset of 80 of 400 rows has a mean within about 0.11 sd of the full mean (2 standard errors)
    assert abs(kept_old.mean() - old.mean()) < 0.25 * old.std()


@xfail("audit 594 parts6-NOISE-FLOOR: a node GP sits at the noise bound 1e-4 and warm-started refits do not leave it, "
       "with a far worse likelihood than a fresh fit of the same class on the same rows (second reader: MINOR; the "
       "draft's synthetic version passed)")
def test_node_gps_are_not_stuck_at_the_noise_floor():
    r, pol, out = _campaign("P2-tank", "bofn", 0, 420)
    stuck = []
    for k, g in pol.net.g.items():
        if not g.ready or len(g.y) < 2 * G.REFIT:
            continue
        fresh = G.GP(g.dim, k)
        fresh.add(g.X, g.y)
        fresh.fit(force=True)
        gap = _nll_per_row(g.theta, g) - _nll_per_row(fresh.theta, g)
        if g.theta[-1] <= np.log(1e-4) + 1e-3 and gap > 0.5:
            stuck.append((k, round(float(gap), 2)))
    assert not stuck, f"node GPs at the noise floor, NLL per row worse than a fresh fit by: {stuck}"


@xfail("audit 594 parts6-SEEDS: planner streams are 800+s, 810+s, 820+s (Sobol 900+s, 910+s, 920+s), so gp at seed "
       "s+10 repeats bofn's start and stream at seed s (second reader: MINOR)")
def test_arms_do_not_share_streams_across_seeds():
    _apply("P2-tank")
    a = P.StdGP(E.Run("P2-tank", "gp", 10, 30), 10)
    b = P.BOFN(E.Run("P2-tank", "bofn", 0, 30), 0)
    assert not np.array_equal(a.sob, b.sob)
    assert not np.array_equal(a.rng.random(8), b.rng.random(8))


@xfail("audit 594 parts6-START: at one seed the three BO arms start from three different Sobol designs, so a "
       "seed-by-seed comparison is not paired on the start (second reader: MINOR)")
def test_bo_arms_share_their_starting_design_at_a_seed():
    _apply("P2-tank")
    a = P.StdGP(E.Run("P2-tank", "gp", 0, 30), 0)
    b = P.BOFN(E.Run("P2-tank", "bofn", 0, 30), 0)
    c = P.PKGFN(E.Run("P2-tank", "pkgfn", 0, 30), 0)
    assert np.array_equal(a.sob[:6], b.sob[:6]) and np.array_equal(b.sob[:6], c.sob[:6])


@xfail("audit 594 parts6-OBJECTIVE: the network planners' objective (margin_of, property means) is not the rule their "
       "incumbent is measured by (coupon_margin, mean less 1 sd) (second reader: CONFIRMED; test rewritten so that "
       "either fix passes: the incumbent BOFN and pKGFN improve on must be their objective at the measured set)")
def test_the_incumbent_is_the_objective_at_the_measured_set():
    _apply("P2-tank")
    r = E.Run("P2-tank", "bofn", 0, 30)
    U = np.random.default_rng(5).random((200, len(r.part.x_bounds)))
    m = r.truth.measure_bars(U)
    measured = np.asarray(r.truth.coupon_margin(m), float)          # what engine 'bars_full' stores as b['margin']
    model = np.asarray(P.margin_of(r.part, {k: np.asarray(v, float) for k, v in m.items()}), float)
    i = int(np.argmax(model - measured))
    rec = dict(t=0.0, t_full=0.0, lot=0, u=U[i], full=True, margin=float(measured[i]),
               meas={k: float(np.asarray(v, float).reshape(-1)[i]) for k, v in m.items()})
    r.bars = [rec]
    objective = float(np.asarray(P.margin_of(r.part, {k: np.array([v]) for k, v in rec["meas"].items()})).reshape(-1)[0])
    assert abs(P.best_measured(r) - objective) < 1e-9, \
        f"incumbent {P.best_measured(r):+.3f}, objective at the same measured set {objective:+.3f}"


@xfail("audit 594 parts6-P2-P4: P2-tank and P4-pylonbracket are one search problem, counted as two parts; their "
       "campaigns are copies through the coupon screen because the truth's measurement noise ignores the part "
       "(second reader: MINOR; test rewritten from 'six distinct definitions', which the parts list does not call for)")
def test_two_parts_draw_their_own_measurement_noise():
    _apply("P2-tank")
    U = np.random.default_rng(2).random((5, 8))
    m2 = T.Truth(N.PARTS["P2-tank"], 0).measure_bars(U)
    m4 = T.Truth(N.PARTS["P4-pylonbracket"], 0).measure_bars(U)
    assert not np.array_equal(m2["ys"], m4["ys"])


@xfail("audit 594 parts6-NO-BASELINE: the vertical lab has no arm without a model (random or Sobol), so the reports "
       "cannot show that any BO arm beats blind sampling (second reader: CONFIRMED)")
def test_the_benchmark_has_a_no_model_arm():
    assert {"random", "sobol"} & set(P.ARMS)


@xfail("audit 594 parts6-FIRST-FIT (second reader): gp.GP.fit fits a node's hyperparameters at its 2nd row and then only "
       "every REFIT=15 rows, so as NetModel.update feeds a property node one bars set at a time it predicts from a "
       "2-row fit (noise variance near 1e-4 or near 1) until its 17th row")
def test_a_node_gp_fed_row_by_row_is_not_held_on_a_two_row_fit():
    gaps = []
    for seed in range(6):
        rng = np.random.default_rng(seed)
        X = rng.random((16, 5))
        y = np.sin(4 * X[:, 0]) + X[:, 1] + 0.3 * rng.normal(size=16)
        g = G.GP(5, "node")
        for i in range(16):                             # NetModel.update: add, then fit(), as rows arrive
            g.add(X[i:i + 1], y[i:i + 1])
            g.fit()
        fresh = G.GP(5, "node")
        fresh.add(X, y)
        fresh.fit(force=True)
        gaps.append(_nll_per_row(g.theta, g) - _nll_per_row(fresh.theta, g))
    assert np.mean(gaps) < 0.1, f"NLL per row worse than a fresh fit by {np.round(gaps, 2).tolist()}"


# ====================================================================================== verified correct (pass)
def test_a_flat_score_still_yields_a_design_as_botorch_would():
    """ZERO-EI, refuted: with an all-zero acquisition BoTorch's initialize_q_batch picks initial conditions at random
    (botorch/optim/initializers.py) and a batch method always returns a candidate; greedy_batch does the same (the
    first row argsort gives for the ties: row 0 of the pool, a uniform design, on this runner; argsort's order of ties
    is not guaranteed across machines). The real cause of the all-zero pools is FIRST-FIT (and the 12-draw estimate)."""
    U = np.random.default_rng(1).random((300, 8))
    out = P.greedy_batch(U, np.zeros(300), 3)
    assert len(out) >= 1 and any(np.array_equal(out[0], u) for u in U)


def test_gp_gradient_matches_finite_differences():
    rng = np.random.default_rng(0)
    X = rng.random((25, 4))
    y = np.sin(3 * X[:, 0]) + 0.3 * rng.normal(size=25)
    yz = (y - y.mean()) / y.std()
    th = np.r_[np.log([0.4, 0.8, 1.5, 0.2]), np.log(1.3), np.log(0.07)]
    f, g = G.GP._nll(th, X, yz)
    for j in range(len(th)):
        e = np.zeros_like(th)
        e[j] = 1e-5
        fd = (G.GP._nll(th + e, X, yz)[0] - G.GP._nll(th - e, X, yz)[0]) / 2e-5
        assert abs(fd - g[j]) < 1e-5 * max(1.0, abs(fd))


def test_gp_posterior_matches_the_direct_formulas():
    rng = np.random.default_rng(1)
    X = rng.random((30, 3))
    y = 5.0 + 2.0 * np.cos(4 * X[:, 1]) + 0.2 * rng.normal(size=30)
    g = G.GP(3, "t")
    g.add(X, y)
    g.fit(force=True)
    Xs = rng.random((7, 3))
    mu, var = g.predict(Xs)
    k = lambda A, B: g.sf2 * np.exp(-0.5 * (((A[:, None, :] - B[None, :, :]) / g.ls) ** 2).sum(-1))  # noqa: E731
    K = k(X, X) + (g.sn2 + 1e-8) * np.eye(30)
    yz = (y - y.mean()) / (y.std() + 1e-9)
    Ks = k(Xs, X)
    mu0 = y.mean() + (y.std() + 1e-9) * Ks @ np.linalg.solve(K, yz)
    var0 = (g.sf2 - np.einsum("ij,ji->i", Ks, np.linalg.solve(K, Ks.T))) * (y.std() + 1e-9) ** 2
    assert np.allclose(mu, mu0, atol=1e-8) and np.allclose(var, np.maximum(var0, 1e-10 * y.var()), rtol=1e-6, atol=1e-10)


def test_ei_is_the_closed_form_of_the_expected_improvement():
    rng = np.random.default_rng(2)
    z = rng.normal(size=400_000)
    for mu, sd, best in ((0.1, 0.3, 0.2), (-1.0, 0.5, 0.0), (0.4, 0.05, 0.3)):
        mc = np.maximum(mu + sd * z - best, 0.0).mean()
        assert abs(float(G.ei(np.array([mu]), np.array([sd]), best)[0]) - mc) < 4e-3 * max(sd, 0.05)


def test_every_arm_meets_the_same_truth_and_pace_at_a_seed():
    _apply("P2-tank")
    runs = [E.Run("P2-tank", a, 3, 30) for a in ("gp", "bofn", "pkgfn", "conventional")]
    assert len({r.truth.delta for r in runs}) == 1 and len({r.q_theta for r in runs}) == 1
    assert all(np.array_equal(runs[0].truth.shift, r.truth.shift) for r in runs)


def test_greedy_batch_keeps_picks_apart_and_away_from_work_in_flight():
    rng = np.random.default_rng(4)
    U = rng.random((400, 8))
    score = rng.random(400)
    taken = [U[int(np.argmax(score))].copy()]
    out = P.greedy_batch(U, score, 5, min_dist=0.5, taken=taken)
    pts = taken + out
    assert len(out) == 5
    assert all(np.linalg.norm(pts[i] - pts[j]) >= 0.5 for i in range(len(pts)) for j in range(i))


def test_a_truncated_campaign_is_the_start_of_the_committed_one():
    rows = _rows("parts6")
    com = next(r for r in rows if r["part"] == "P2-tank" and r["arm"] == "gp" and r["seed"] == 0)
    r, pol, out = _campaign("P2-tank", "gp", 0, 300)
    mine = {k: v for k, v in out["gates_first_d"].items() if v is not None}
    theirs = {k: v for k, v in com["gates_first_d"].items() if v is not None and v <= 300}
    assert mine == theirs and mine


def test_planners_do_not_read_results_of_tests_not_yet_run():
    """The engine draws every test of a bars set when it books the set and hands the record over at the tensile
    event (engine.start, handle 'tensile'); a set's fatigue, cryo and thermal values and its true margin are in
    run.bars before those tests are back. The network planners must not touch them until the set is full."""
    r, pol, out = _campaign("P2-tank", "pkgfn", 0, 300)
    late = {"fatigue", "cryo", "thermal", "thermal2", "true_margin", "fatigue_sd", "cryo_sd", "thermal_sd", "thermal2_sd"}
    touched = []

    class Spy(dict):
        def __getitem__(self, k):
            if k in late:
                touched.append(k)
            return dict.__getitem__(self, k)

        def get(self, k, d=None):
            if k in late:
                touched.append(k)
            return dict.get(self, k, d)

    waiting = [b for b in r.bars if not b.get("full")]
    if not waiting:
        pytest.skip("no bars set between its tensile and its later tests at the truncation")
    net = P.NetModel(r)                                 # a fresh model reads every record again
    for b in waiting:
        b["meas"] = Spy(b["meas"])
    net.update()
    pol.net = net
    pol.decide(r, r.t, 2)
    pol.go_on(r, waiting[0])
    assert touched == []


def test_committed_headline_counts_follow_from_the_rows():
    rows = _rows("parts6")
    n = {a: sum(1 for r in rows if r["arm"] == a and r["gates_d"].get("G4") is not None) for a in ("pkgfn", "bofn", "gp", "conventional")}
    assert n == {"pkgfn": 139, "bofn": 133, "gp": 134, "conventional": 86}
