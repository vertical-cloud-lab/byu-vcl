"""Issue 593 audit: the parts6 planners (``twin/parts6/policies.py``) on PR 580 (branch
claude/issue-579-20261217-2131) and PR 589 (claude/issue-588-parts6-beyond, stacked on 580).

Every test here asserts what a correct planner would do and FAILS on the PR code because of the finding named in it
(marked ``xfail(strict=True)``). The parts6 package is not on claude/twin-round6, so point ``PARTS6_TREE`` at a
checkout of the PR's ``vertical-lab`` directory:

    git worktree add --detach /tmp/wt580 origin/claude/issue-579-20261217-2131
    PARTS6_TREE=/tmp/wt580/vertical-lab python -m pytest -q twin/tests/test_audit593_parts6.py

Without it the module is skipped. Each test runs in well under 30 s on one core.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
import pytest

HERE_VL = Path(__file__).resolve().parents[2]
TREE = Path(os.environ.get("PARTS6_TREE", str(HERE_VL))).resolve()
if not (TREE / "twin" / "parts6" / "policies.py").exists():
    pytest.skip("no parts6 here: set PARTS6_TREE to a PR 580 or 589 checkout's vertical-lab", allow_module_level=True)
sys.path.insert(0, str(HERE_VL))
import twin  # noqa: E402  (this tree's package; outside parts6 the PR trees differ from it only by comments)

if str(TREE / "twin") not in [str(Path(p).resolve()) for p in twin.__path__]:
    twin.__path__.append(str(TREE / "twin"))            # twin.parts6 then comes from the PR's tree
from twin.parts6 import engine as E  # noqa: E402
from twin.parts6 import gp as G  # noqa: E402
from twin.parts6 import policies as P  # noqa: E402

H = 24.0


def _run(part="P1-injector", arm="bofn", seed=0, days=60):
    return E.Run(part, arm, seed, days=days)


def _measured_lot(run, u, mass=None):
    """A lot started and measured by hand (as the engine's 'lot' event would), with ``mass`` grams on hand."""
    lid = run.start(dict(kind="lot", u4=np.asarray(u[:4], float)), 0.0)
    L = run.lots[lid]
    L["meas"] = dict(yield_=0.5, d50=38.0, usable=0.3)
    L["oxy"] = 0.03
    if mass is not None:
        L["mass"] = float(mass)
    run.inflight -= 1
    run.heap = [e for e in run.heap if not (e[2] in ("lot", "oxy") and e[3].get("lot") == lid)]
    return lid


# ----------------------------------------------------------------------------------------------- 1. leaks
@pytest.mark.xfail(strict=True, reason="issue 593 P6-2 (structural guard, low after review): the network planners call run.truth.calphad, which is the twin's public CALPHAD model, not hidden state (PRs 580 and 589)")
def test_network_arms_do_not_read_the_truth():
    """P6-2. BOFN's and pKGFN's CALPHAD node is ``run.truth.calphad`` (the truth's own hot-cracking index) plus 0.01
    of white noise (``NetModel.calphad``). A planner must compute it without the hidden truth."""
    run = _run()

    class Sealed:
        def __getattr__(self, k):
            raise AssertionError(f"the planner read the hidden truth (truth.{k})")

    nm = P.NetModel(run)
    run.truth = Sealed()
    nm.calphad(np.full((3, 8), 0.5))


@pytest.mark.xfail(strict=True, reason="issue 593 P6-2: CALPHAD has no model error: the network input is the exact index the simulated world uses, plus about 0.4 K of fresh white noise instead of the promised fixed 2 K error (PRs 580 and 589)")
def test_calphad_model_error_is_a_fixed_error():
    """P6-2. The docstring promises 'the truth's node with a 2 K model error'. A model's error is a fixed function of
    the composition; the code redraws 0.01 of noise on the cracking index at every call, so it averages away and the
    planner effectively holds the truth's node."""
    run = _run("P6-horn")
    nm = P.NetModel(run)
    U = np.random.default_rng(0).random((500, 8))
    a, b = nm.calphad(U), nm.calphad(U)
    assert np.allclose(a, b), "the 'model error' is redrawn at every call"


# ----------------------------------------------------------------------------------------------- 2. the incumbent
@pytest.mark.xfail(strict=True, reason="issue 593 P6-3: the network models the mean margin; the incumbent is the mean less one sd (PRs 580 and 589)")
@pytest.mark.parametrize("part", ["P1-injector", "P2-tank", "P3-fuelnozzle", "P6-horn"])
def test_network_output_and_incumbent_on_one_scale(part):
    """P6-3. BOFN and pKGFN model the network output ``margin_of`` (each check's MEAN against its minimum) but take
    the incumbent ``best_measured`` from ``truth.coupon_margin`` (G2's rule: the mean LESS ONE SD; P5's fatigue adds
    an R90 check). On the same measured bars set the two differ, so EI compares numbers on two scales."""
    run = _run(part)
    u = np.full((1, 8), 0.5)
    meas = run.truth.measure_bars(u)
    meas["dens"], meas["defects"] = np.array([100.0]), np.array([0.0])    # so a property check binds
    model_scale = float(P.margin_of(run.part, {k: np.asarray(v, float) for k, v in meas.items()})[0])
    incumbent_scale = float(run.truth.coupon_margin(meas)[0])
    assert abs(model_scale - incumbent_scale) < 1e-9, (model_scale, incumbent_scale)


# ----------------------------------------------------------------------------------------------- 3. pending
@pytest.mark.xfail(strict=True, reason="issue 593 P6-7: bars count as pending only from their tensile result (PRs 580 and 589)")
def test_bars_in_progress_are_pending():
    """P6-4. ``in_flight_designs`` counts a bars set only once it is in ``run.bars``, which happens at its tensile
    result. From the bars' start to the tensile (print, EDM, heat treatment or a HIP service, hardness, machining;
    weeks with HIP) the design is in progress but not pending."""
    run = _run()
    u = np.full(8, 0.4)
    lid = _measured_lot(run, u, mass=10_000.0)
    run.start(dict(kind="bars", lot=lid, u=u, full=True), 0.0)
    assert any(np.allclose(u, v) for v in P.in_flight_designs(run)), "bars started but not counted as pending"


@pytest.mark.xfail(strict=True, reason="issue 593 P6-7: pKGFN's new lots are never pending (PRs 580 and 589)")
def test_pkgfn_new_lots_are_pending():
    """P6-4. pKGFN's new designs are lots with ``plan=u`` and no ``then``; ``in_flight_designs`` reads only ``then``,
    so pKGFN's own lots in progress are never pending (its greedy batch can repeat them)."""
    run = _run(arm="pkgfn")
    u = np.full(8, 0.3)
    run.start(dict(kind="lot", u4=u[:4], plan=u, target_g=500.0), 0.0)
    assert any(np.allclose(u, v) for v in P.in_flight_designs(run)), "a pKGFN lot in progress is not pending"


@pytest.mark.xfail(strict=True, reason="issue 593 P6-7: sets pKGFN stops stay pending for good (PRs 580 and 589)")
def test_stopped_sets_leave_pending():
    """P6-4. A set pKGFN stops after its tensile (``go_on`` False) keeps ``full=False`` forever, and
    ``in_flight_designs`` lists every bars record with ``full`` False: the stopped design stays pending for the rest
    of the campaign (36-89 stopped sets per committed five-year pKGFN run)."""
    run = _run(arm="pkgfn")

    class Stop:
        def go_on(self, run, rec):
            return False

    run.policy = Stop()
    u = np.full(8, 0.6)
    run.inflight += 1
    meas = run.truth.measure_bars(u[None, :])
    lid = _measured_lot(run, u, mass=0.0)
    run.handle(10 * H, "tensile", dict(lot=lid, u=u, meas=meas, full=True, aid=99))
    assert run.counts["stopped"] == 1
    assert not any(np.allclose(u, v) for v in P.in_flight_designs(run)), "a stopped set is still pending"


# ----------------------------------------------------------------------------------------------- 4. data caps
@pytest.mark.xfail(strict=True, reason="issue 593 P6-6: every parts6 GP drops its older low results (PRs 580 and 589)")
def test_gp_keeps_the_poor_results():
    """P6-5. ``GP._train`` keeps at most KEEP = 160 points: the newest 80 and the 80 HIGHEST older values. Everything
    low and older is dropped, so StdGP (a single GP on the margin; 350-2,100 full results per committed run) forgets
    where its poor designs were, and every node GP is biased toward high outputs."""
    rng = np.random.default_rng(0)
    X = rng.random((400, 2))
    y = np.sin(6 * X[:, 0]) + X[:, 1]
    g = G.GP(2, "t")
    g.add(X, y)
    Xt, yt = g._train()
    older = yt[: G.KEEP - G.KEEP // 2]                  # _train returns the kept older points first, then the newest
    assert older.min() < np.median(y[: len(y) - G.KEEP // 2]), \
        f"no older result below the median is kept (lowest kept older value {older.min():.3f})"


# ----------------------------------------------------------------------------------------------- 5. fairness
@pytest.mark.xfail(strict=True, reason="issue 593 P6-5 (variance, not bias, after review): arms start from different Sobol seeds (PRs 580 and 589)")
def test_arms_start_from_the_same_designs():
    """P6-6. StdGP, BOFN and pKGFN draw their starting designs from three different scrambled Sobol sequences
    (seeds 900, 910 and 920 + seed), so seed s of one arm does not share its start with seed s of another."""
    run = _run()
    a = P.StdGP(run, 0).sob[:6]
    b = P.BOFN(run, 0).sob[:6]
    c = P.PKGFN(run, 0).sob[:6]
    assert np.allclose(a, b) and np.allclose(a, c)


@pytest.mark.xfail(strict=True, reason="issue 593 P6-5: arms start different amounts of work before a model (PRs 580 and 589)")
def test_arms_start_the_same_amount_of_work_before_a_model():
    """P6-6. With no results yet and eight free slots: StdGP starts its six starting designs and then waits for three
    FULL results; BOFN and pKGFN fill every free slot with more Sobol designs (up to 32) until three TENSILE results
    are back. The arms put different amounts of work in flight before any model is fitted."""
    run = _run()
    n_gp = len(P.StdGP(run, 0).decide(run, 8.0, 8))
    n_bofn = len(P.BOFN(run, 0).decide(run, 8.0, 8))
    assert n_gp == n_bofn, (n_gp, n_bofn)


@pytest.mark.xfail(strict=True, reason="issue 593 P6-5: only pKGFN has the EI offset XI (PRs 580 and 589)")
def test_network_arms_share_the_exploration_offset():
    """P6-6. pKGFN counts improvement from 2 % below the best (``XI = 0.02``, 'keeps the ranking alive when EI is 0');
    BOFN has no such offset, so on a flat posterior BOFN's 12-sample EI is exactly 0 everywhere and its greedy batch
    takes the pool's first, uniformly random, candidate (7 % of BOFN's picks on P6 in a 1,095-day run, seed 0)."""
    assert getattr(P.BOFN, "XI", 0.0) == P.PKGFN.XI


# ----------------------------------------------------------------------------------------------- 6. Monte Carlo noise
@pytest.mark.xfail(strict=True, reason="issue 593 P6-4: BOFN's pick from 12 fresh Monte Carlo draws rarely matches a 2,048-draw reference (it keeps 71-90 % of the best EI) (PRs 580 and 589)")
def test_bofn_pick_is_not_monte_carlo_noise():
    """P6-7. BOFN scores each candidate with S = 12 Monte Carlo samples drawn afresh for every candidate (no common
    base samples, as BoTorch's MC acquisitions use). On a fitted model, two scorings of the same pool should agree on
    the best candidate; with S = 12 they mostly don't (10-30 % agreement with a 2,048-sample reference on P1)."""
    run = _run("P1-injector", "bofn", 0, days=400)
    pol = P.BOFN(run, 0)
    run.run(pol)
    U = P.pool(np.random.default_rng(1), 256, run, around=P.top_designs(run), n_local=96)
    best = P.best_measured(run)
    picks = set()
    for k in range(5):
        o = pol.net.sample(U, S=pol.S, rng=np.random.default_rng(100 + k))
        picks.add(int(np.argmax(np.mean(np.maximum(o["margin"] - best, 0.0), axis=0))))
    assert len(picks) == 1, f"five scorings of one pool picked {len(picks)} different designs"


# ----------------------------------------------------------------------------------------------- 7. committed runs
@pytest.mark.xfail(strict=True, reason="issue 593 P6-1: BOFN's acquisition ignores whether a lot will have enough powder; it loses 62-75 % of its lots by lot id against 21-44 % for pKGFN and 11 % for StdGP (PRs 580 and 589)")
def test_bofn_lots_reach_a_bars_set():
    """P6-1. Counted from the committed rows (out/parts6/runs/runs.jsonl): BOFN's lots that never became a bars set
    (the lot came up short: ``Run.handle`` puts them in ``run.failed``) are 36-68 % of its lots per part, against 4-12 %
    for StdGP (which learns them as -1) and 0-2 % for pKGFN (whose score is multiplied by the chance the powder is
    enough). BOFN's acquisition has no such term and ``run.failed`` never reaches its network."""
    f = Path(TREE) / "out" / "parts6" / "runs" / "runs.jsonl"
    if not f.exists():
        pytest.skip("no committed rows in this tree")
    rows = [json.loads(line) for line in open(f)]
    share = {}
    for r in rows:
        if r["arm"] != "bofn":
            continue
        c = r["counts"]
        share.setdefault(r["part"], []).append(max(c["lots"] - c["bars"], 0) / max(c["lots"], 1))
    worst = max(float(np.mean(v)) for v in share.values())
    assert worst < 0.20, {k: round(float(np.mean(v)), 3) for k, v in share.items()}
