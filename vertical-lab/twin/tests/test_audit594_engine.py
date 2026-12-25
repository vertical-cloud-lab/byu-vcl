"""Audit 594, the engine reader: what a planner sees, what happens to its choices, and how runs become reported
numbers (twin/campaign.py to round6g.py, bench6.py, ckpt6.py, opt/think6.py, oracle.py, the committed rows).

Tests marked ``xfail(strict=True)`` assert the CORRECT behavior and fail today; each names its finding in
/tmp/audit/engine/FINDINGS.md.  The others assert things the audit verified.  Every twin run here is one simulated day
(``TWIN6_DAYS``), nothing is written into the repository, and nothing uses the network.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

import functools  # noqa: E402
import inspect  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402
import re  # noqa: E402
import tempfile  # noqa: E402

import numpy as np  # noqa: E402
import pytest  # noqa: E402

os.environ.setdefault("TWIN_SAAS_OUT", tempfile.mkdtemp(prefix="audit594_saas_"))   # SAAS timing shards: never the repo

import twin  # noqa: E402
from twin import bench2 as B2  # noqa: E402
from twin import bench6 as B6  # noqa: E402
from twin import oracle as O  # noqa: E402
from twin import policies as P1  # noqa: E402
from twin import round6c as R6C  # noqa: E402
from twin import spaces, truth_al, truth_cu  # noqa: E402
from twin.opt import think6  # noqa: E402

VL = Path(twin.__file__).resolve().parents[1]
RUNS = VL / "out" / "twin6" / "runs"
SEED = 3
KEYS = ("flaime_al", "onr_cu")


# ------------------------------------------------------------------------------------------------- helpers
def _cfg(policy, lab="conventional"):
    plan = "external" if lab == "conventional" else "parallel"
    opts = dict(r6c=True)
    if policy == "expert":
        opts["r6g"] = True
    return B6._cfg(lab, plan, policy, "generous", SEED, days=1826, **opts)


@functools.lru_cache(maxsize=None)
def _twin(policy, lab="conventional"):
    """One simulated day of a grid arm: the twin as the grid builds it, its stream running, its planners gated by the
    literature search (so no planner has acted yet)."""
    old = os.environ.get("TWIN6_DAYS")
    os.environ["TWIN6_DAYS"] = "1"
    try:
        out, tw = B6.simulate(_cfg(policy, lab))
    finally:
        if old is None:
            os.environ.pop("TWIN6_DAYS", None)
        else:
            os.environ["TWIN6_DAYS"] = old
    return tw


def _stream(tw, k):
    c = tw.campaigns[k]
    out = []
    for s in c.sims:
        if s.get("stream"):
            d = c.designs[s["design"]]
            out.append((tuple(sorted((e, round(x, 9)) for e, x in d["composition"].items())),
                        tuple(sorted((n, round(float(x), 9)) for n, x in d["design"].items()
                                     if n not in d["composition"]))))
    return out


@functools.lru_cache(maxsize=None)
def _g_arms():
    """The committed rows of round 6g's 2 x 2 (experiment ``g_arms``)."""
    rows = []
    for p in sorted(RUNS.glob("g_arms.slice-r6g_arms-*.jsonl")):
        with open(p) as f:
            rows += [json.loads(line) for line in f if line.strip()]
    if not rows:
        pytest.skip("no committed g_arms rows")
    return rows


def _first_hit(dem, target):
    """The new alloy whose result first took the best-so-far to the target (bench6.simulate's ``curve_new``)."""
    best = 0.0
    for d in sorted((x for x in dem if not x.get("ref")), key=lambda x: x["t_h"]):
        best = max(best, d["u"])
        if best >= target - 1e-12:
            return d
    return None


def _lpbf(space):
    atom = {v.name for v in spaces.ATOMIZER}
    return [v for v in space.process if v.name not in atom]


def _part_at(c, did, settings):
    comp = dict(c.designs[did]["composition"])
    lot = dict(composition=comp, oxygen_ppm=300.0, satellite_frac=0.05)
    return c.truth.build(lot, settings, np.random.default_rng(0))


# ------------------------------------------------------------------------------------------------- verified correct
def test_stream_is_the_same_for_every_arm_of_a_seed():
    """The HPC stream's candidates (composition and process settings, in order) do not depend on the planner or the
    lab: round5.py:1036 seeds it from the run's seed and the campaign's index, and nothing a planner does draws from
    it (round6.py:934-991)."""
    a, b, c = _twin("fast"), _twin("gpbo"), _twin("fast", "vertical")
    for k in KEYS:
        sa = _stream(a, k)
        assert len(sa) > 3000
        assert sa == _stream(b, k) == _stream(c, k)


def test_truth_and_literature_search_are_paired_across_arms():
    a, b = _twin("fast"), _twin("gpbo")
    for k in KEYS:
        ta, tb = a.campaigns[k].truth, b.campaigns[k].truth
        assert ta.seed == tb.seed == SEED and np.array_equal(ta.f_ys.W, tb.f_ys.W) and np.array_equal(ta.f_el.a, tb.f_el.a)
        assert a.campaigns[k].policy.until_h == b.campaigns[k].policy.until_h      # round6b.SeedGate, same draw
        assert ta.kappa == 1.0 if k == "flaime_al" else (ta.kappa_beta == 1.0 and ta.gamma2 == 0.0)


def test_view_keys_and_no_truth_object_in_it():
    """The view's own values hold no truth object; the campaign is reachable only through the bound methods
    ``estimate`` and ``load`` (campaign.py:1227-1240), which no planner file dereferences."""
    c = _twin("fast").campaigns["flaime_al"]
    v = c.view(24.0)
    assert sorted(v) == ['async_', 'budget_left', 'builds', 'corr', 'crucible_cm3', 'deposits', 'design_inputs',
                         'designs', 'estimate', 'horizon_h', 'imm', 'inflight', 'key', 'large_g', 'load', 'lots',
                         'now_h', 'pending', 'plan_left', 'sims', 'sims_rev', 'space', 'spent', 'tests', 'vertical',
                         'wip']
    assert v["estimate"].__self__ is c and v["load"].__self__ is c
    assert not any(x is c.truth for x in v.values())
    opt = Path(twin.__file__).resolve().parent / "opt"
    files = list(opt.glob("*.py")) + [Path(twin.__file__).resolve().parent / "policies.py"]
    bad = [p.name for p in files if re.search(r"__self__|_lot_truth|_part_truth", p.read_text())]
    assert bad == []


def test_score_does_not_see_the_measurement_noise():
    """The scored utility is of the true part; round 6b's part scatter goes only into what the instruments read
    (round6b.py:434-472 works on a copy; round4.py:981-988 scores ``part``)."""
    c = _twin("fast").campaigns["flaime_al"]
    centre = {v.name: float(v.from_unit(0.5)) for v in c.space.process}
    did = c.design_id(dict({e: 0.0 for e in c.space.elements}, Si=7.301, Mg=0.33, **centre))
    part = _part_at(c, did, centre)
    before = (part["porosity"], part["crack_density"], c._al_score(part, c.truth.strength(part), None)[0])
    smp = c._psample(part, did)
    after = (part["porosity"], part["crack_density"], c._al_score(part, c.truth.strength(part), None)[0])
    assert before == after
    assert smp["strength"]["ys_MPa"] != c.truth.strength(part)["ys_MPa"]          # the sample is what carries the scatter


def test_callbacks_reach_every_planner_through_the_wrappers():
    """``admitted`` and ``rejected`` (round6.py:907-909) resolve on every grid planner through SeedGate and Async."""
    for pol in ("fast", "bofn3", "pkgfn3", "gpbo", "expert"):
        tw = _twin(pol)
        for k in KEYS:
            p = tw.campaigns[k].policy
            assert callable(getattr(p, "admitted", None)) and callable(getattr(p, "rejected", None)), (pol, k)


def test_thinking_laws_are_the_committed_fit():
    p = VL / "out" / "twin6" / "checks" / "r6f" / "laws.json"
    if not p.exists():
        pytest.skip("no committed laws.json")
    assert think6.LAWS == json.loads(p.read_text())["laws"]


def test_thinking_time_is_charged_only_to_planners_with_a_gp():
    for pol, has in (("fast", False), ("expert", False), ("gpbo", True), ("bofn3", True)):
        tw = _twin(pol)
        for k in KEYS:
            inner = tw.campaigns[k].policy
            assert bool(think6.nodes_of(inner.inner)) is has, (pol, k)


def test_true_utility_is_repeatable_at_fixed_settings():
    """The score cannot be raised by testing the same alloy again at the same settings: the truth's own draw of a lot
    and a part changes the true utility by less than 0.001 (so the maximum over tests is not a maximum over noise)."""
    key = "flaime_al"
    orc = json.loads((O.OUT / "oracle.json").read_text())[key]["best_found"]
    camp = O._camp(key, 0)
    d = {e: orc["composition"].get(e, 0.0) for e in camp.space.elements}
    u0, det = O.true_utility(camp, d, O.proc_grid(key, 24, np.random.default_rng(1)), np.random.default_rng(4))
    us = [O.true_utility(camp, d, [det["proc"]], np.random.default_rng(100 + i))[0] for i in range(10)]
    assert u0 > 0.8 and max(us) - min(us) < 1e-3, (u0, us)


# ------------------------------------------------------------------------------------------------- findings
@pytest.mark.xfail(strict=True, reason="audit 594 SOTA: aluminum's T1 (0.4232, AlSi10Mg) is not the state of the art: "
                                       "the reference alloy Al-Mn-Cr-Zr is unsound at all 24 of oracle.py's process "
                                       "settings and scores 0.77 at the best of 400 from the same sampler")
def test_t1_is_the_best_reference_at_tuned_process_settings():
    key = "flaime_al"
    camp = O._camp(key, 0)
    procs = O.proc_grid(key, 400, np.random.default_rng(1))                  # oracle.main's 24 first, then 376 more
    best = max(O.true_utility(camp, {e: wt.get(e, 0.0) for e in camp.space.elements}, procs,
                              np.random.default_rng(2))[0] for wt in spaces.REFERENCE[key].values())
    assert best <= B2.targets()["T1"][key] + 0.02, (round(best, 4), B2.targets()["T1"][key])


@pytest.mark.xfail(strict=True, reason="audit 594 ORACLE: the oracle's own best composition scores higher at more "
                                       "process settings (0.8714 at 400 against 0.8554 at the 8 its hill climb used)")
def test_oracle_best_is_at_tuned_process_settings():
    key = "flaime_al"
    orc = json.loads((O.OUT / "oracle.json").read_text())[key]["best_found"]
    camp = O._camp(key, 0)
    d = {e: orc["composition"].get(e, 0.0) for e in camp.space.elements}
    u = O.true_utility(camp, d, O.proc_grid(key, 400, np.random.default_rng(1)), np.random.default_rng(4))[0]
    assert u <= orc["utility"] + 0.005, (round(u, 4), orc["utility"])


@pytest.mark.xfail(strict=True, reason="audit 594 NEARREF: a reference alloy with one element changed counts as a new "
                                       "alloy (bench6.py:524 flags only compositions within 0.06 wt% of a reference in "
                                       "every element); 10 of the 16 heuristic aluminum runs reach T1 with one")
def test_t1_alloy_is_more_than_one_element_from_a_reference():
    import lzma
    key = "flaime_al"
    T1 = B2.targets()["T1"][key]
    refs = spaces.REFERENCE[key]
    one = n = 0
    for p in sorted(RUNS.glob("arms.slice-*.jsonl")):
        with open(p) as f:
            rows = [json.loads(line) for line in f if line.strip()]
        for r in rows:
            if (r["cfg"]["lab"], r["cfg"]["policy"]) != ("conventional", "fast"):
                continue
            ef = VL / (r.get("events_file") or "missing")
            h = _first_hit(r["campaigns"][key]["demonstrated"], T1)
            if h is None or not ef.is_file():
                continue
            with lzma.open(ef, "rt") as f:
                comp = json.load(f)["designs"][key].get(str(h["design"]))
            if comp is None:
                continue
            n += 1
            one += min(sum(1 for e in (set(comp) | set(ref)) - {"Al"} if abs(comp.get(e, 0.0) - ref.get(e, 0.0)) >= 0.06)
                       for ref in refs.values()) == 1
    if n == 0:
        pytest.skip("no committed event logs for the arms experiment")
    assert one == 0, (one, n)


@pytest.mark.xfail(strict=True, reason="audit 594 T1SEED: T1 and T2 are the truth of seed 0's numbers (out/twin2/"
                                       "oracle.json), used for every seed; on seed 3 the best reference alloy scores "
                                       "0.59 on aluminum, not 0.4232")
def test_t1_is_each_seeds_own_state_of_the_art():
    T = B2.targets()
    for key in KEYS:
        for seed in (0, 3, 7):
            camp = O._camp(key, seed)
            procs = O.proc_grid(key, 24, np.random.default_rng(1))                 # oracle.main's own grid
            sota = max(O.true_utility(camp, {e: wt.get(e, 0.0) for e in camp.space.elements}, procs,
                                      np.random.default_rng(2))[0] for wt in spaces.REFERENCE[key].values())
            assert abs(sota - T["T1"][key]) < 0.02, (key, seed, round(sota, 4), T["T1"][key])


@pytest.mark.xfail(strict=True, reason="audit 594 T1SEED: in the committed g_arms rows the 'new alloy that matches or "
                                       "beats the state of the art' is below the reference alloy the same run tested "
                                       "(expert, aluminum: 15 of 16 and 14 of 16 runs)")
def test_t1_alloy_is_not_below_the_runs_own_reference():
    T1 = B2.targets()["T1"]
    below = 0
    for r in _g_arms():
        for key in KEYS:
            dem = r["campaigns"][key]["demonstrated"]
            refs = [d["u"] for d in dem if d.get("ref")]
            h = _first_hit(dem, T1[key])
            if refs and h is not None and h["u"] < max(refs) - 1e-9:
                below += 1
    assert below == 0, below


@pytest.mark.xfail(strict=True, reason="audit 594 ORACLE: the 'oracle best' (one hill climb on seed 0's truth) is not "
                                       "an upper bound: committed runs' best new alloys are above it (0.9175 against "
                                       "0.8554)")
def test_no_committed_run_is_above_the_oracle_best():
    over = []
    for r in _g_arms():
        for key in KEYS:
            ob = r["readouts"]["within"][key]["oracle_best"]
            bn = r["campaigns"][key]["best_new"] or 0.0
            if bn > ob + 1e-9:
                over.append((r["cfg"]["policy"], r["cfg"]["seed"], key, round(bn, 4), ob))
    assert over == [], over


@pytest.mark.xfail(strict=True, reason="audit 594 HITTIME: a target's day is the hour the test result existed (t_h), "
                                       "not the hour the review or meeting released it (t_seen_h): 2 to 4 days early "
                                       "on average for every campaign people decide")
def test_target_day_is_when_people_saw_the_result():
    T1 = B2.targets()["T1"]
    early = n = 0
    for r in _g_arms():
        modes = r["r6"]["decisions"]["modes"]
        for key in KEYS:
            if modes[key] != "human":
                continue
            c = r["campaigns"][key]
            h = _first_hit(c["demonstrated"], T1[key])
            st = (c.get("spend_to_target") or {}).get("T1")
            if h is None or not st:
                continue
            n += 1
            early += st["day"] * 24.0 < h.get("t_seen_h", h["t_h"]) - 1e-6
    assert n > 0 and early == 0, (early, n)


@pytest.mark.xfail(strict=True, reason="audit 594 HETERO: round 6c's scatter multiplier is taken from the process "
                                       "settings registered with the composition (the stream's random ones for a "
                                       "network's designs), not from the settings the part was made at")
def test_hetero_edge_follows_the_settings_the_part_was_made_at():
    c = _twin("fast").campaigns["flaime_al"]
    lp = _lpbf(c.space)
    centre = {v.name: float(v.from_unit(0.5)) for v in c.space.process}
    limit = dict(centre, **{v.name: float(v.hi) for v in lp})
    did = c.design_id(dict({e: 0.0 for e in c.space.elements}, Si=7.123, Mg=0.321, **limit))   # registered at the limit
    part = _part_at(c, did, centre)                                                           # printed at the centre
    c._psample(part, did)
    made_at = R6C._edge(part["proc"], lp)
    assert made_at < 1e-9                                      # the part really was printed at the centre
    assert part["_edge6c"] == pytest.approx(made_at, abs=1e-9)
    assert part["_n6b"]["edge_mult"] == pytest.approx(1.0)


@pytest.mark.xfail(strict=True, reason="audit 594 CONSUSE: the consumables' stock levels are keyed by the planner's "
                                       "name (round6c.CONS_USE), so two planners in the same lab and campaign are "
                                       "stocked differently")
def test_consumable_stock_does_not_depend_on_the_planners_name():
    a, b = _twin("fast").campaigns["flaime_al"], _twin("bofn3").campaigns["flaime_al"]
    assert a._cons_rates("conventional", "flaime_al") == b._cons_rates("conventional", "flaime_al")


@pytest.mark.xfail(strict=True, reason="audit 594 PROXY: the funnel's proxy, which the networks' prescreen ranks the "
                                       "stream with (net6.py:230-245), is built from the truth's own solid-solution "
                                       "coefficients (truth_al.H_SS; copper's 14 Al, 2.6 Ni, 6 Mn)")
def test_prescreen_proxy_does_not_hold_the_truths_coefficients():
    src = inspect.getsource(P1.Tiered.proxy)
    m = re.search(r"dict\(([^)]*)\)\.get\(e, 0\) \* w \*\* ([0-9.]+)", src, re.S)
    d = {kv.split("=")[0].strip(): float(kv.split("=")[1]) for kv in m.group(1).replace("\n", " ").split(",")}
    assert d != {k: float(v) for k, v in truth_al.H_SS.items()}


@pytest.mark.xfail(strict=True, reason="audit 594 CUOPEN: copper's free open-CALPHAD node returns the truth's own "
                                       "beta_900 and kappa_700 exactly, while the paid Thermo-Calc node adds noise to "
                                       "them: the cheap node is the more accurate one")
def test_copper_open_node_is_not_more_exact_than_the_paid_node():
    t = truth_cu.CuTruth(SEED)
    rng = np.random.default_rng(0)
    e_open = e_tc = 0.0
    for d in truth_cu.CU.sample(200, seed=11):
        comp = truth_cu.CU.composition(d)
        tr = t.thermo(comp)
        e_open += abs(t.sim_open(comp)["beta_900"] - tr["beta_900"])
        e_tc += abs(t.sim_tc(comp, rng)["beta_900"] - tr["beta_900"])
    assert e_open >= e_tc, (e_open, e_tc)
