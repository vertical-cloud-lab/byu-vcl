"""Issue 593 audit: the function-network planners (BOFN, pKGFN, BOFN with SAAS) and twin/opt/gp.py.

Each test states what a correct planner must do. ``xfail(strict=True)`` marks a finding: the test fails on today's code
(claude/twin-round6, 3e701f3), and once the bug is fixed the strict mark fails, so whoever fixes it removes the mark.
No campaign is run: the tests build GP nodes and planner objects directly. The node freeze past ``max_n`` is
test_audit593_gpbo.py's GP-1 test (the same ``gp.Node``); here only its scope is pinned.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import numpy as np  # noqa: E402
import pytest  # noqa: E402
import torch  # noqa: E402

torch.set_num_threads(1)

from twin.opt import net6 as N6  # noqa: E402
from twin.opt.gp import Node  # noqa: E402


# ---------------------------------------------------------------------------------------------- NET-1 (scope)

def test_net3_caps_every_node_at_300_rows():
    """NET-1 (scope): the cap that triggers the freeze is set on every node of the round 3/6 network planners."""
    for key in ("flaime_al", "onr_cu"):
        p = N6.make6("bofn3", key, 0)
        assert {nd.max_n for nodes in p.nodes.values() for nd in nodes} == {300}


# ------------------------------------------------------------------------------------------------- NET-2
def _al_view(pol, lot_proc, stored_proc):
    sp = pol.space
    comp = {e: 0.0 for e in sp.elements}
    comp.update(Si=7.0, Mg=0.4)
    design = dict(comp, **stored_proc, **{v.name: pol.proc0[v.name] for v in sp.process[3:]})
    did = 7
    lot = dict(id=11, design=did, measured={"runs": 2, "failed_runs": 0, "cut_g": 60.0, "yield": dict(cut_yield_frac=0.12)},
               remaining_g=60.0, proc=dict(lot_proc), t=100.0, gas=False)
    full = dict(comp)
    full["Al"] = 100.0 - sum(comp.values())
    sims = [dict(kind="sim_open", design=did, proc={}, out=dict(kou_K=400.0, liquidus_C=610.0), t=1.0)]
    return dict(key="flaime_al", designs={did: full}, design_inputs={did: design}, lots={11: lot}, builds={},
                tests=[], deposits={}, sims=sims, sims_rev=0, pending=[])


@pytest.mark.xfail(strict=True, reason="issue 593 NET-2/ENG-1: the atomize node is fed the registered settings, not L['proc']")
def test_atomize_node_is_fed_the_settings_the_lot_was_atomized_at():
    """NET-2: ``BOFN.datasets`` builds each lot's atomize-node row from ``v['design_inputs'][design]``, the settings
    stored when the design was first registered (a stream candidate's random draw), not from ``L['proc']``, the
    settings the lot was atomized at. ``Campaign.design_id`` keys designs by composition only and never updates the
    stored settings, so whenever the planner picks other atomizer settings (``atomizer_settings``: best of 64, or the
    standard settings under round 6g's ``atomstd``) the node learns yield against settings that were never run."""
    pol = N6.make6("bofn3", "flaime_al", 0)
    stored = dict(superheat_K=60.0, pour_mbar=390.0, amplitude=0.35)      # what the stream drew
    ran = dict(superheat_K=150.0, pour_mbar=200.0, amplitude=0.8)         # what the lot was atomized at
    v = _al_view(pol, ran, stored)
    X, _ = pol.datasets(v)["atomize"]
    assert len(X) == 1
    sp = pol.space
    ne = len(sp.elements)
    want = sp.encode(dict(v["design_inputs"][7], **ran))[ne:ne + 3]
    assert np.allclose(np.asarray(X[0])[-3:], want), \
        f"atomize row settings {np.round(np.asarray(X[0])[-3:], 3)} != the lot's {np.round(want, 3)}"


# ------------------------------------------------------------------------------------------------- NET-5
@pytest.mark.xfail(strict=True, reason="issue 593 NET-5: pKGFN's KG is biased upward by fresh Monte Carlo draws per fantasy")
def test_pkgfn_kg_is_zero_for_a_fantasy_that_carries_no_information():
    """NET-5: pKGFN's knowledge gradient is E[max(mu_f, c)] - max(mu_0, c), where each fantasy's posterior mean mu_f
    is a fresh 24-draw Monte Carlo estimate through the rest of the network (``utility_samples_al`` draws new normal
    deviates for every fantasy and every node; there are no common random numbers, despite net3's docstring). With
    every fantasy equal to today's prediction (no information), KG must be 0; the estimator returns a positive value
    from Monte Carlo noise alone, larger for candidates whose utility draws spread more."""
    rng = np.random.default_rng(1)
    pol = N6.make6("pkgfn3", "flaime_al", 0)
    sp = pol.space
    ne = len(sp.elements)
    # small synthetic nodes, fitted directly: section and pip from composition and print outputs
    Xs = np.hstack([rng.random((30, ne)) * 0.3, rng.uniform(4, 8, (30, 1)), rng.uniform(-2, -1, (30, 1))])
    for nd in pol.nodes["section"]:
        nd.fit(Xs, rng.normal(0, 1, 30))
    gs = rng.normal(0, 1, (30, 2))
    Xp = np.hstack([Xs, gs])
    for i, nd in enumerate(pol.nodes["pip"]):
        nd.fit(Xp, rng.normal(0.8, 0.3, 30) if i == 0 else rng.normal(0.4, 0.2, 30))
    comp = {e: 0.0 for e in sp.elements}
    comp.update(Si=7.0, Mg=0.4)
    comp["Al"] = 100.0 - 7.4
    fp = np.array([[6.0, -2.0]])
    u = pol.utility_samples_al([comp], None, pol.S, fixed_print=fp)
    assert u is not None
    mu0 = float(u.mean())
    vals = []
    for _ in range(20):
        same = np.repeat(fp, pol.F, 0)                       # every fantasy equals what is known: no information
        uf = pol.utility_samples_al([comp] * pol.F, None, pol.S, fixed_print=same)
        vals.append(pol._kg_from(uf.mean(axis=0), mu0, mu0))
    assert max(vals) < 1e-6, f"KG of an uninformative fantasy: mean {np.mean(vals):.4f}, max {max(vals):.4f}"


# ------------------------------------------------------------------------------------------------- NET-4
@pytest.mark.xfail(strict=True, reason="issue 593 NET-4: stopped (censored) immersion coupons are dropped from the corrosion nodes")
def test_a_stopped_immersion_coupon_still_informs_the_corrosion_nodes():
    """NET-4: copper's networks stop a coupon after an interim reading when finishing can't pay (``_cands_large``),
    and then drop it: ``BOFN.datasets`` adds immersion rows only for a dict result and ``Net3.datasets`` adds
    ``imm_cond`` rows only for finished coupons. A stopped coupon (``D['immersion'] == 'stopped'``) is censored, not
    missing: its interim readings bound its 30-day rate. In round 6's committed rows, 66-75 % of the network arms'
    coupons were stopped (tier 1 vertical: 6,948 stopped, 2,288 finished for BOFN), so the corrosion nodes learn only
    from coupons whose interim readings looked good."""
    pol = N6.make6("bofn3", "onr_cu", 0)
    sp = pol.space
    comp = {e: 0.0 for e in sp.elements}
    comp.update(Ni=10.0, Fe=1.4, Mn=0.8)
    full = dict(comp, Cu=100.0 - 12.2)
    proc = {v.name: pol.proc0[v.name] for v in sp.process}
    did = 7
    blk = dict(rel_density=0.995, crack_density=0.0, beta_prime=0.05, params=dict(proc))
    deps = {1: dict(id=1, lot=None, design=did, mode="blend", measured=[dict(blk)],
                    pip=dict(ys_MPa=280.0, uts_MPa=420.0, ue_pct=22.0), screen=dict(early_rate_um_yr=30.0, Eb_mV=80.0)),
            2: dict(id=2, lot=11, design=did, mode="blown_large", measured=[dict(blk)],
                    tensile=dict(ys_MPa=290.0, el_pct=24.0), immersion="stopped",
                    imm_interim={1: dict(rate_um_yr=45.0, day=1), 3: dict(rate_um_yr=41.0, day=3)})}
    lots = {11: dict(id=11, design=did, measured={"runs": 3, "failed_runs": 0, "cut_g": 1200.0, "oxygen_ppm": 600.0},
                     remaining_g=0.0, proc={k: proc[k] for k in ("superheat_K", "pour_mbar", "amplitude")}, t=1.0,
                     gas=False)}
    sims = [dict(kind="sim_open", design=did, proc={},
                 out=dict(freezing_range_K=40.0, beta_900=0.0, kappa_700=0.02, liquidus_C=1150.0), t=1.0)]
    v = dict(key="onr_cu", designs={did: full}, design_inputs={did: dict(comp, **proc)}, lots=lots, builds={},
             tests=[], deposits=deps, sims=sims, sims_rev=0, pending=[], corr=[])
    D = pol.datasets(v)
    n_imm = len(D["immersion"][0]) + len(D["imm_cond"][0])
    assert n_imm > 0, "the stopped coupon's interim readings reach neither the immersion nor the imm_cond node"
