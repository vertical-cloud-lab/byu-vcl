"""PR 606 stage 2's machinery, without running the twin: the job list, the packs, the ledger a dispatch carries to the
next (finished, stopped, failed, refused, missing and not-started runs), the summary, the stop rules, and the
planners' model snapshots (``models606.py``). Everything is simulated.

    cd vertical-lab
    python -m pytest out/twin6/checks/pilot606/stage2/test_stage2.py -q
"""
import json
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
import jobs_s2 as S2                                  # noqa: E402


def test_the_job_list_is_the_plans_stage_2():
    full = [j for j in S2.all_jobs("full") if j["group"] != "selftest"]
    cheap = [j for j in S2.all_jobs("cheaper") if j["group"] != "selftest"]
    assert len(full) == 640 and len(cheap) == 400                      # plan/totals606.stages
    assert len({j["name"] for j in full}) == 640
    assert sum(j["group"] == "wave1" for j in full) == 48
    assert sum(j["group"] == "wave1" for j in cheap) == 28
    by = {}
    for j in full:
        by.setdefault((j["lab"], j["policy"]), set()).add(j["seed"])
    for (lab, pol), seeds in by.items():
        want = 32 if (lab == "conventional" or pol in S2.MAIN4) else 16
        assert seeds == set(range(want)), (lab, pol)
        assert (lab, pol) in S2.PRICE
    j = S2.by_name("vertical_bofn7_s0")
    assert j["opts"]["keep"] == "120,240,365" and j["opts"]["models"] == "30" and j["mem_kb"] == S2.FB_KB
    assert "keep" not in S2.by_name("vertical_bofn7_s2")["opts"]


def test_packs_two_a_job_most_cpu_first_and_at_most_256():
    P = S2.packs(S2.select("full"))
    assert len(P) == S2.MAX_PACKS
    names = [m for p in P for m in p["members"].split()]
    assert len(names) == len(set(names)) == 2 * S2.MAX_PACKS
    assert P[0]["cpu_h"] >= P[-1]["cpu_h"]
    assert P[0]["m1"].startswith("vertical_") and all(p["sources"] == "" for p in P)


def _records(tmp, pack, status=None, exits=None, checks=None):
    d = tmp / "rec"
    d.mkdir(exist_ok=True)
    (d / f"status_{pack}.json").write_text(json.dumps(status or {}))
    (d / f"checks_{pack}.json").write_text(json.dumps(checks or {}))
    (d / f"exit_{pack}.txt").write_text("".join(f"{n} {rc}\n" for n, rc in (exits or {}).items()))
    return d


def test_the_ledger_counts_every_outcome_and_a_lost_run_as_missing(tmp_path):
    planned = ["conventional_gpbo7_s0", "vertical_bofn7_s0", "conventional_bofn7_s0", "conventional_gpbo7_s1",
               "vertical_gpbo7_cal_s0", "vertical_gpbo7_cal_s1"]
    rec = _records(tmp_path, "p001",
                   status={"conventional_gpbo7_s0": {"status": "done"},
                           "vertical_bofn7_s0": {"status": "stopped", "day": 301.5},
                           "conventional_bofn7_s0": {"status": "none"}},
                   exits={"conventional_gpbo7_s0": "0", "vertical_bofn7_s0": "3", "conventional_bofn7_s0": "1",
                          "vertical_gpbo7_cal_s0": "restore-error", "vertical_gpbo7_cal_s1": "pin-mismatch"},
                   checks={"vertical_bofn7_s0": {"state": "stopped", "day": 301.5, "cpu_h": 4.4}})
    L = S2.ledger(None, rec, "111", planned, "full")                  # conventional_gpbo7_s1: nothing came back
    R = L["runs"]
    assert R["conventional_gpbo7_s0"]["state"] == "done" and R["conventional_gpbo7_s0"]["where"] == "111"
    assert R["vertical_bofn7_s0"]["state"] == "stopped" and R["vertical_bofn7_s0"]["day"] == 301.5
    assert R["vertical_bofn7_s0"]["cpu_h"] == 4.4
    assert R["conventional_bofn7_s0"]["state"] == "failed"
    assert R["conventional_gpbo7_s1"]["state"] == "missing" and R["conventional_gpbo7_s1"]["where"] is None
    assert R["vertical_gpbo7_cal_s0"]["state"] == "restore-error"
    assert R["vertical_gpbo7_cal_s1"]["state"] == "refused"
    text, n = S2.summary(L, "full")
    assert n["done"] == 1 and n["stopped"] == 1 and n["failed"] == 1 and n["missing"] == 1
    assert n["refused"] == 1 and n["restore-error"] == 1 and n["none"] == 640 - 6
    assert "Missing (planned, nothing came back) | 1" in text and "Not started | 634" in text
    # the next dispatch: the stopped, missing and unrestored runs carry on (from their last good save); the done,
    # failed and refused ones wait (done for good, the other two for a person)
    nxt = {j["name"] for j in S2.select("full", ledger=L)}
    assert {"vertical_bofn7_s0", "conventional_gpbo7_s1", "vertical_gpbo7_cal_s0"} <= nxt
    assert not {"conventional_gpbo7_s0", "conventional_bofn7_s0", "vertical_gpbo7_cal_s1"} & nxt
    P = S2.packs(S2.select("full", ledger=L), L)
    src = " ".join(p["sources"] for p in P)
    assert "vertical_bofn7_s0=111" in src and "conventional_gpbo7_s1=" not in src
    # a second dispatch loses conventional_gpbo7_s1 again: still missing, twice, which is a stop rule
    d2 = tmp_path / "second"
    d2.mkdir()
    L2 = S2.ledger(L, _records(d2, "p002"), "222", ["conventional_gpbo7_s1"], "full")
    assert L2["runs"]["conventional_gpbo7_s1"]["missing"] == 2
    rules = {r[0] for r in S2.verdict(L2)}
    assert "1 missing twice" in rules and "1 raised" in rules and "1 refused" in rules
    assert S2.verdict(L2, ack=("conventional_gpbo7_s1", "conventional_bofn7_s0", "vertical_gpbo7_cal_s1")) == []


def test_fresh_restarts_a_failed_run_from_day_0(tmp_path):
    rec = _records(tmp_path, "p001", status={}, exits={"conventional_bofn7_s0": "1"})
    L = S2.ledger(None, rec, "111", ["conventional_bofn7_s0"], "full")
    assert L["runs"]["conventional_bofn7_s0"]["where"] == "111"
    fresh = S2.fresh_names(("failed",), L)
    assert fresh == {"conventional_bofn7_s0"}
    P = S2.packs(S2.select("full", only=("conventional_bofn7_s0",), ledger=L, fresh=fresh), L, fresh)
    assert P[0]["members"] == "conventional_bofn7_s0" and P[0]["sources"] == ""
    d2 = tmp_path / "second"
    d2.mkdir()
    rec2 = _records(d2, "p001", status={"conventional_bofn7_s0": {"status": "done"}}, exits={"conventional_bofn7_s0": "0"})
    L2 = S2.ledger(L, rec2, "222", ["conventional_bofn7_s0"], "full", fresh)
    assert L2["runs"]["conventional_bofn7_s0"]["state"] == "done"
    assert [h[1] for h in L2["runs"]["conventional_bofn7_s0"]["history"]] == ["failed", "fresh", "done"]


def test_one_version_a_campaign(tmp_path):
    L = S2.ledger(None, _records(tmp_path, "p001"), "1", [], "cheaper")
    with pytest.raises(SystemExit):
        S2.select("full", ledger=L)


def test_the_stop_rules():
    def L(name, **c):
        return {"version": "full", "runs": {name: {"state": c.get("state", "done"), "day": 365.0, "checks": c}}}
    ok = dict(lab="vertical", policy="gpbo7", state="done", day=365.0, cpu_h=1.5, peak_mb=2000.0, cap_mb=3417.0,
              restarts=0, decisions={"flaime_al": {"decisions": 280, "day": 365.0}}, warnings={}, new_al=400,
              over_cap=0, fast={"fallback": 0, "mismatch": 0})
    assert S2.verdict(L("vertical_gpbo7_s0", **ok)) == []
    cases = {
        "2 no decisions": dict(ok, decisions={"flaime_al": {"decisions": 0, "day": 365.0}}),
        "3 no new alloys": dict(ok, new_al=0),
        "4 over the cap": dict(ok, over_cap=2),
        "5 memory": dict(ok, peak_mb=3300.0),
        "6 errors in the log": dict(ok, warnings={"notpsd": 1}),
        "6 speed cut mismatch": dict(ok, fast={"fallback": 0, "mismatch": 1}),
        "7 cost": dict(ok, cpu_h=5.0),                                  # over twice a run's high end (2.0)
    }
    for rule, c in cases.items():
        got = {r[0] for r in S2.verdict(L("vertical_gpbo7_s0", **c))}
        assert got == {rule}, (rule, got)
    # a stopped slow run is projected over its year from the full-year check's curve: bofn7 at day 300 with 4 CPU-h
    # is on course for about 20 (its high end is 37); with 16 it is on course for about 79, over twice that
    slow = dict(ok, policy="bofn7", state="stopped", day=300.0, new_al=None)
    assert S2.verdict(L("vertical_bofn7_s0", **dict(slow, cpu_h=4.0))) == []
    assert {r[0] for r in S2.verdict(L("vertical_bofn7_s0", **dict(slow, cpu_h=16.0)))} == {"7 cost"}
    assert {r[0] for r in S2.verdict({"runs": {}}, tests="failed")} == {"8 tests"}


def test_progress_needs_a_run_moved_on():
    old = {"runs": {"a": {"state": "stopped", "day": 200.0}, "b": {"state": "none"}}}
    assert not S2.progress(old, {"runs": {"a": {"state": "stopped", "day": 200.0}, "b": {"state": "missing"}}})
    assert S2.progress(old, {"runs": {"a": {"state": "stopped", "day": 260.0}}})
    assert S2.progress(old, {"runs": {"b": {"state": "done"}}})


def test_the_model_snapshot_keeps_the_planners_models_and_not_the_labs(tmp_path):
    import io
    import lzma
    import torch
    from botorch.models import SingleTaskGP
    import models606 as M

    X = torch.rand(9, 3, dtype=torch.double)
    gp = SingleTaskGP(X, X.sum(-1, keepdim=True))

    Fit = type("Fit", (), {"__module__": "twin.opt.fake"})
    Lab = type("Lab", (), {"__module__": "twin.fake_lab"})
    Policy = type("Policy", (), {"__module__": "twin.opt.fake"})
    fit, lab, pol = Fit(), Lab(), Policy()
    fit.model = gp
    lab.truth_model = SingleTaskGP(X, X[:, :1])                       # the lab's: must not be walked into
    pol.fits = {"ys": fit}
    pol.lab = lab
    pol.cache = [1.0] * 5000
    Camp = type("Camp", (), {})
    c = Camp()
    c.policy = pol
    found = M.module_paths(pol, "policy", {})
    assert list(found) == ["policy.fits['ys'].model"]
    n = M.save_models({"flaime_al": c}, tmp_path / "x.models.d030.pt.xz", "x", 30)
    assert n and n < 50_000
    snap = torch.load(io.BytesIO(lzma.open(tmp_path / "x.models.d030.pt.xz").read()), weights_only=False)
    rec = snap["models"]["flaime_al"]["policy.fits['ys'].model"]
    assert rec["cls"].endswith("SingleTaskGP") and snap["day"] == 30.0
    assert torch.equal(rec["train"]["."]["inputs"][0], gp.train_inputs[0])
    for k, v in gp.state_dict().items():
        assert torch.equal(rec["state"][k], v)
    none = Camp()
    none.policy = Policy()
    assert M.save_models({"flaime_al": none}, tmp_path / "y.pt.xz", "y", 30) is None
