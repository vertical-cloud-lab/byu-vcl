"""Issue 593 audit: the engine (what a planner sees, what happens to its choices).

Each test states what the method or a real lab requires. ``xfail(strict=True)`` marks a finding: the test fails on
today's code, and once the bug is fixed the strict mark fails, so whoever fixes it removes the mark. Tests without the
mark pin behavior the audit checked and found correct."""
from __future__ import annotations

import os
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from twin import bench6 as B6  # noqa: E402
from twin import campaign as C  # noqa: E402
from twin import round6 as R6  # noqa: E402
from twin import round6g as R6G  # noqa: E402
from twin import spaces  # noqa: E402

H = 24.0
ATOM = [v.name for v in spaces.ATOMIZER]


def _twin(policy="bofn3", lab="vertical", days=60, **opts):
    plan = "parallel" if lab == "vertical" else "external"
    cfg = B6._cfg(lab, plan, policy, "generous", 0, r6c=True, r6g=True, hpc=1, **opts)
    specs = {k: C.Spec(k, R6.REFERENCE_USD[k], B6.B2.WIP[k], 0, 1.0, stock="generous")
             for k in ("flaime_al", "onr_cu")}
    pols = B6.make_policies(policy, 0)
    tw = R6G.Twin6g(specs, pols, plan=plan, seed=0, horizon_days=days, opts=cfg["opts"],
                    pol_names=B6.pol_names(policy))
    return tw, pols


def _made_lot(c, d_registered, d_made, now):
    """Register a design with one set of atomizer settings (as the HPC stream or a planner's candidate list does),
    then make a lot of the same composition at other settings, and release it."""
    did = c.design_id(d_registered)
    assert c._do_powder(dict(kind="powder", design=d_made, runs=1), now)
    for tr, p in c.events_out:
        c.release3(tr, p)
    c.events_out = []
    lid = max(c.lots)
    return did, lid


@pytest.mark.xfail(strict=True, reason="issue 593 ENG-1: design_inputs keep the settings a composition was first registered with, not the ones its lot was made at")
def test_design_inputs_report_the_settings_a_lot_was_made_with():
    tw, _ = _twin()
    c = tw.campaigns["flaime_al"]
    dA = c.space.sample(1, seed=1)[0]
    dB = dict(dA, superheat_K=150.0, pour_mbar=200.0, amplitude=0.8)       # proc0, what atomstd makes
    did, lid = _made_lot(c, dA, dB, tw.fac4.start_h + 30 * H)
    v = c.view(tw.fac4.start_h + 60 * H)
    assert c.lots[lid]["design"] == did
    made = {k: c.lots[lid]["proc"][k] for k in ATOM}
    seen = {k: v["design_inputs"][did][k] for k in ATOM}
    assert seen == pytest.approx(made), f"lot made at {made}, the view reports {seen}"


@pytest.mark.xfail(strict=True, reason="issue 593 ENG-1: BOFN/pKGFN's atomize node trains on the registered settings")
def test_atomize_node_trains_on_the_settings_the_lot_was_made_with():
    tw, pols = _twin()
    c = tw.campaigns["flaime_al"]
    pol = pols["flaime_al"]
    dA = c.space.sample(1, seed=1)[0]
    dB = dict(dA, superheat_K=150.0, pour_mbar=200.0, amplitude=0.8)
    now = tw.fac4.start_h + 30 * H
    did, lid = _made_lot(c, dA, dB, now)
    c.sims.append(dict(kind="sim_open", design=did, proc={}, out=c.truth.sim_open(c.designs[did]["composition"]),
                       t=now))
    v = c.view(now + 30 * H)
    X = pol.datasets(v)["atomize"][0]
    assert len(X) == 1
    ne = len(c.space.elements)
    want = c.space.encode(dB)[ne:ne + 3]
    assert np.asarray(X[0])[-3:] == pytest.approx(want), "the atomize node's row carries the registered settings"


# a guard: no planner uses this path today (grep for __self__/.truth in twin/opt, policies.py)
@pytest.mark.xfail(strict=True, reason="issue 593 ENG-5: view['estimate'] and view['load'] are bound methods, so .__self__ reaches the truth (no planner uses it today)")
def test_view_gives_no_path_to_the_hidden_truth():
    tw, _ = _twin()
    c = tw.campaigns["flaime_al"]
    v = c.view(tw.fac4.start_h)
    for k, x in v.items():
        owner = getattr(x, "__self__", None)
        assert not hasattr(owner, "truth") and not hasattr(owner, "_lot_truth"), \
            f"view[{k!r}] is a bound method of the campaign: .__self__.truth / ._lot_truth / .demonstrated"


def test_pending_is_exactly_the_work_queued_or_held():
    """Checked and correct: every action the engine lists as pending has a result still queued or held for a
    decision, and nothing queued is missing from pending (failures and redo-or-stop on: dec4=True)."""
    os.environ["TWIN6_DAYS"] = "150"
    try:
        cfg = B6._cfg("conventional", "external", "bofn3", "generous", 0, r6c=True, r6g=True, hpc=1)
        specs = {k: C.Spec(k, R6.REFERENCE_USD[k], B6.B2.WIP[k], 0, 1.0, stock="generous")
                 for k in ("flaime_al", "onr_cu")}
        tw = R6G.Twin6g(specs, B6.make_policies("bofn3", 0), plan="external", seed=0, horizon_days=150,
                        opts=cfg["opts"], pol_names=B6.pol_names("bofn3"))
        tw._stop = lambda g: g >= 140 * H
        assert tw.run() is None
    finally:
        os.environ.pop("TWIN6_DAYS", None)
    L = tw._loop
    for k, c in tw.campaigns.items():
        queued = {p.get("aid") for _, _, kk, p in L["q"] if kk == k and p.get("aid") not in c.cancelled}
        held = {p.get("aid") for cls in ("review", "meeting") for _, _, p in L["held"][k][cls]}
        live = queued | held
        assert set(c.pending) <= live, f"{k}: pending with nothing queued or held: {sorted(set(c.pending) - live)}"
        assert {a for a in live if a is not None} <= set(c.pending), f"{k}: queued work not pending"
        assert c.inflight == len(c.pending)

