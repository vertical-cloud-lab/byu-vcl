"""Issue 591, round 8, item 2: copper's large deposits held up by round 6b's queue rule (gpbo7, automated lab, seed 0).

The queue rule (``Campaign6b.gate_ok``, Dec 4 switch ``queue``) probes every role that an action kind's earlier routes
used (``_kind_st[kind]``). Copper's ``large_ded`` has two routes: Mines' X2 (``CU_STEPS['large_mines']``, one session
in 52 days, ``round4.STANDING``) until the lab's own MX-Lab is online, then ``utah_mxlab@vcl`` (``large_vcl``). After a
Mines deposit, role ``mines_x2`` stays in the kind's record, so once Mines is booked out (gpbo7 seed 0: its fourth
Mines session, about day 300, failed by the floor rule and was booked again 52 days later) every large deposit is
turned away ("capacity") although the in-house route never touches Mines and the in-house MX-Lab is idle.

Each test builds the round 6c twin ``bench6.simulate`` builds (vertical lab, seed 0), not run (about 1.5 s), and
drives the engine's own ``gate_ok``, ``_route`` and ``_side`` as ``submit3`` and round 5's ``_ded`` call them. Before
the fix (``a7.routes``) three of the four failed. Everything is simulated.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

H = 24.0
LARGE = dict(kind="large_ded", lot=1, params={})       # the gate reads only the kind (round 4's ``gate``)
TAG = dict(design=1, node="ded_large", lot=1, sample="D1")


def _twin(routes=False):
    """The round 6c twin of the paired check (vertical, parallel, generous stock, r6c), seed 0, not run. With
    ``routes`` the copper campaign's ``a7.routes`` is on (set on the campaign, as ``a7_on`` caches it, so that the
    test also runs on the code before the fix, which ignores it)."""
    from twin import bench2 as B2, bench6 as B6, campaign as C, repro as R, round6 as R6, round6c as R6C
    cfg = B6._cfg("vertical", "parallel", "random_uniform", "generous", 0, r6c=True)
    R.seed_globals(0)
    specs = {k: C.Spec(k, R6.REFERENCE_USD[k], B2.WIP[k], 0, 1.0, stock="generous") for k in ("flaime_al", "onr_cu")}
    tw = R6C.Twin6c(specs, B6.make_policies("random_uniform", 0), plan=cfg["plan"], seed=0, horizon_days=365,
                    opts=cfg["opts"], pol_names=B6.pol_names("random_uniform"))
    c = tw.campaigns["onr_cu"]
    if routes:
        c._a7 = dict(getattr(c, "_a7", None) or {}, routes=True)
    return c


def _mines_deposit_and_redo(c):
    """A large deposit admitted at Mines 20 days before the in-house MX-Lab is online, routed as round 5's ``_ded``
    routes it (main steps, then side steps), and its Mines session booked again a period later (the floor rule's redo,
    as gpbo7 seed 0's fourth Mines deposit). Returns the in-house MX-Lab's online hour."""
    from twin import round5 as R5
    F = c.fac
    t_on = F.res["utah_mxlab@vcl"].online_h
    t_m = t_on - 20 * H
    c.gate_ok(dict(LARGE), t_m)                           # submit3 asks the gate first: it files the kind's routes
    t_r, _ = c._route(R5.CU_STEPS["large_mines"][0], t_m, "blown_large", tag=dict(TAG))
    c._side(list(R5.CU_STEPS["large_mines"][1]), t_r, "blown_large", dict(TAG))
    M = F.res["mines_x2"]
    s0 = M.period_starts[-1]
    s, d, i = M.find(s0 + 1.0, 5.0, "onr_cu")             # the redo: Mines' next session, a period later
    M.commit(s, d, i, "onr_cu", "blown_large", dict(TAG, attempt=1))
    assert s - s0 >= 52 * H
    return t_on


def _days_after(t_on):
    return [t_on + dd * H for dd in (1, 5, 10, 20, 30, 40, 50)]


def test_routes_switch_is_named_and_off_by_default():
    from twin import round6c as R6C
    assert "routes" in R6C.A7_KEYS
    assert R6C.a7_of({"a7": "routes"})["routes"] is True
    assert not R6C.a7_of({}).get("routes")
    c = _twin()
    assert not R6C.a7_on(c, "routes")


def test_without_switch_the_old_rule_turns_large_deposits_away_at_an_idle_in_house_mxlab():
    """Old rows reproduce: with ``a7.routes`` off, the queue rule refuses every large deposit to the year's end because
    of Mines' queue, while the gate before it (round 5's: the in-house MX-Lab within two hours) admits it."""
    from twin import round5 as R5, round6b as R6B
    c = _twin(routes=False)
    t_on = _mines_deposit_and_redo(c)
    F = c.fac
    assert "mines_x2" in c._kind_st["large_ded"]
    for now in _days_after(t_on):
        c.now_h = now
        assert c.gate(dict(LARGE))[1] == "utah_mxlab@vcl"         # the route it would take: in house
        assert R5.Campaign5.gate_ok(c, dict(LARGE), now), "round 5's gate: the in-house MX-Lab can take it"
        assert R6B._joint_wait(F, "utah_mxlab@vcl", now, 8.0, "onr_cu") == 0.0
        assert R6B._joint_wait(F, "mines_x2", now, 5.0, "onr_cu") > R6B.QUEUE["max_d"] * H
        n0 = c.queue_refused.get("large_ded", 0)
        assert not c.gate_ok(dict(LARGE), now)
        assert c.queue_refused["large_ded"] == n0 + 1


def test_with_switch_large_deposits_go_in_house_while_mines_is_booked_out():
    """The fix: with ``a7.routes`` the rule probes the route the deposit takes now (in house), so Mines' queue no
    longer turns it away."""
    c = _twin(routes=True)
    t_on = _mines_deposit_and_redo(c)
    refused = [round(now / H, 1) for now in _days_after(t_on) if not c.gate_ok(dict(LARGE), now)]
    assert not refused, f"large deposits turned away at an idle in-house MX-Lab on days {refused}"
    assert not c.queue_refused.get("large_ded")


def test_with_switch_the_rule_still_guards_the_route_taken():
    """With ``a7.routes`` the queue rule still applies to the in-house route: after an in-house large deposit, a role
    of its route (its side step's PIP) booked out for 60 days turns the next one away while the MX-Lab is free."""
    from twin import round5 as R5
    c = _twin(routes=True)
    t_on = _mines_deposit_and_redo(c)
    F = c.fac
    t1 = t_on + 1 * H
    assert c.gate_ok(dict(LARGE), t1)
    t_r, _ = c._route(R5.CU_STEPS["large_vcl"][0], t1, "blown_large", tag=dict(TAG, sample="D2"))
    c._side(list(R5.CU_STEPS["large_vcl"][1]), t_r, "blown_large", dict(TAG, sample="D2"))
    now = next(t for t in (t_r + j for j in range(0, 240)) if R5.Campaign5.gate_ok(c, dict(LARGE), t))
    assert c.gate_ok(dict(LARGE), now)                    # the in-house MX-Lab free again: admitted
    for k in F.cands("pip", now):                         # every station of the role, booked out for 60 days
        R = F.res[k]
        for i in range(len(R.lines)):
            R.commit(now, 60 * H, i, "flaime_al", "pip", dict(sample="X"))
    c._qcache = (None, None, None)
    assert R5.Campaign5.gate_ok(c, dict(LARGE), now + 1.0)
    assert not c.gate_ok(dict(LARGE), now + 1.0)
    assert c.queue_refused.get("large_ded", 0) == 1
