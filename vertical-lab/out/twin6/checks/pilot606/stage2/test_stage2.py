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


def test_the_job_list_is_the_five_year_campaign():
    full = [j for j in S2.all_jobs("full") if j["group"] != "selftest"]
    cheap = [j for j in S2.all_jobs("cheaper") if j["group"] != "selftest"]
    names = [j["name"] for j in full]
    assert len(names) == len(set(names)) == 1280
    n = {}
    for j in full:
        n[j["group"]] = n.get(j["group"], 0) + 1
    assert n == {"wave1": 80, "conv": 360, "conv_screen": 112, "auto": 120, "auto_screen": 84, "orc": 268,
                 "approx1": 256}
    assert sum(j["group"] == "wave1" for j in cheap) == 2 * (7 * 2 + 4 * 2 * 2)      # labs x (methods + screen cases) x seeds
    # every method, both labs, 32 seeds to day 1,826; the screen cases 16 seeds; approx1's runs are one year
    by = {}
    for j in full:
        if j["group"] == "approx1":
            assert j["days"] == S2.YEAR1 and j["name"].endswith(("_fm100", "_fm0"))
            continue
        assert j["days"] == S2.DAYS == 1826
        by.setdefault((j["lab"], j["policy"], j["screen"]), set()).add(j["seed"])
    for (lab, pol, scr), seeds in by.items():
        assert seeds == set(range(16 if scr else 32)), (lab, pol, scr)
        assert (pol in S2.SCREEN_ARMS) or scr is None
    assert {k[:2] for k in by} == {(lab, pol) for lab in S2.LABS for pol in S2.TWIN12}
    # where: the automated lab's model-based planners from seed 2 on go to ORC, everything else is hosted
    for j in full:
        orc = j["lab"] == "vertical" and j["policy"] not in S2.AUTO_HOSTED and j["seed"] >= 2 and j["group"] != "approx1"
        assert (j["group"] == "orc") == orc == (j["where"] == "orc"), j["name"]
    j = S2.by_name("vertical_bofn7_s0")
    assert j["opts"]["keep"] == S2.KEEP5 == "120,240,365,730,1096" and j["opts"]["models"] == "30"
    assert j["mem_kb"] == S2.FB_KB and j["opts"]["prune"] == "1" and j["opts"]["fit_max"] == "0"   # 0 until approx1
    assert "keep" not in S2.by_name("vertical_bofn7_s2")["opts"]
    # 2027-01-01: no MAP cut. Every run, hosted and ORC, every horizon, has fast_map=0 (the MAP lists on BoTorch's own
    # path); fast606's cut serves only the lists with a fully Bayesian model
    assert all(j["opts"]["fast_map"] == "0" and j["opts"]["fast"] == "1" for j in S2.all_jobs("full"))
    assert all(o["opts"]["fast_map"] == "0" for o in S2.orc_jobs("full"))


def test_the_gate_and_the_approximations_check(monkeypatch):
    # until approx1 has been read, every five-year run is exact (fit_max=0) and stops and saves at 900 rows in a model
    # or in the lab's own rows (the review of 2027-01-01, finding 1: the protocol's fits are capped too)
    for name in ("vertical_gpbo7_s0", "vertical_random_filtered_s5", "vertical_gpbo7_right_s3", "vertical_tiered_s0",
                 "vertical_random_uniform_s9", "conventional_saasbo7_s0", "vertical_pkgfn3_ga_s1"):
        o = S2.by_name(name)["opts"]
        assert o.get("gate_rows") == str(S2.GATE_ROWS) and o["fit_max"] == "0", name
    assert S2.GATE_ROWS == 900 and "stop_h" not in S2.by_name("vertical_gpbo7_s0")["opts"]
    monkeypatch.setattr(S2, "FIT_MODE", "1000")
    assert "gate_rows" not in S2.by_name("vertical_gpbo7_s0")["opts"]
    monkeypatch.setattr(S2, "FIT_MODE", "gate")
    # approx1: one automated year, the cap scaled down to 150 against none, paired by seed
    a = [j for j in S2.all_jobs("full") if j["group"] == "approx1"]
    pairs = {}
    for j in a:
        pairs.setdefault((j["policy"], j["seed"]), set()).add(j["opts"]["fit_max"])
        assert j["lab"] == "vertical" and "gate_rows" not in j["opts"] and j["opts"]["prune"] == "1"
    assert len(pairs) == 128 and all(v == {"100", "0"} for v in pairs.values())
    assert {p for p, _ in pairs} == {"gpbo7", "gpbo7_cal", "bofn7", "saasbo7"}
    # saasbo7's approx1 runs have a job and 14 GiB each (saasbo7_day0 needed 8.0 GB at 481 rows)
    assert all(j["solo"] and j["mem_kb"] == S2.SOLO_KB for j in a if j["policy"] == "saasbo7")
    # exact=saasbo7 (S2_FIT_EXACT): a method kept exact beside fit_max=1000, hosted and ORC, priced exact
    monkeypatch.setattr(S2, "FIT_MODE", "1000")
    monkeypatch.setattr(S2, "FIT_EXACT", ("saasbo7",))
    assert S2.by_name("vertical_saasbo7_s0")["opts"]["fit_max"] == "0"
    assert S2.by_name("conventional_saasbo7_s3")["opts"]["fit_max"] == "0"
    assert S2.by_name("vertical_gpbo7_s0")["opts"]["fit_max"] == "1000"
    O = {o["name"]: o for o in S2.orc_jobs("full")}
    assert O["vertical_saasbo7_s2"]["opts"]["fit_max"] == "0" and O["vertical_gpbo7_s2"]["opts"]["fit_max"] == "1000"
    p5 = S2.PRICE5[("vertical", "saasbo7")]
    assert S2.price("vertical", "saasbo7")[1] == (p5.get("cpu_h_hi_exact") or p5["cpu_h_hi"])["1826"]
    assert S2.price_hi_at("vertical", "saasbo7", 1826) == pytest.approx((p5.get("cpu_h_hi_exact")
                                                                         or p5["cpu_h_hi"])["1826"])
    monkeypatch.setattr(S2, "FIT_EXACT", ())
    monkeypatch.setattr(S2, "FIT_MODE", "gate")
    # rule 9: capped fits in a campaign run before the check passed stop the chain; approx1's own don't
    ok = dict(lab="vertical", policy="gpbo7", state="stopped", day=420.0, cpu_h=0.1, peak_mb=10.0, cap_mb=3417.0,
              restarts=0, decisions={"flaime_al": {"decisions": 280, "day": 420.0}}, warnings={},
              fitcap={"capped": 2, "max_rows": 1012})
    L = {"runs": {"vertical_gpbo7_s0": {"state": "stopped", "checks": ok},
                  "vertical_gpbo7_s0_d365_fm100": {"state": "done", "checks": dict(ok, state="done", day=365.0,
                                                                                    horizon=365, new_al=3)}}}
    assert [(r[0], r[1]) for r in S2.verdict(L)] == [("9 approximation", "vertical_gpbo7_s0")]
    assert S2._seed("vertical_gpbo7_s0_d365_fm100") == 0 and S2._seed("vertical_gpbo7_right_s12") == 12
    # a run stopped at the gate waits there: not planned again while the dispatch says gate, and counted as held. The
    # first wave's automated model-based runs carry on at ORC from the gate, and a run stopped for memory (pilot606
    # mem_stop, 2027-01-01) at ORC's larger cap, so neither is planned here again whatever the dispatch says
    ms = {"vmpeak_mb": 6700.0, "cap_mb": 7812.5}
    Lg = {"version": "full", "runs": {"vertical_gpbo7_s0": {"state": "stopped", "day": 471.0,
                                                            "checks": {"state": "stopped", "gate": 471.0}},
                                      "vertical_random_filtered_s0": {"state": "stopped", "day": 585.0,
                                                                      "checks": {"state": "stopped", "gate": 585.0}},
                                      "conventional_saasbo7_s0": {"state": "stopped", "day": 700.0,
                                                                  "checks": {"state": "stopped", "gate": 700.0,
                                                                             "gate_why": "memory", "mem_stop": ms}},
                                      "vertical_gpbo7_s1": {"state": "stopped", "day": 480.0},
                                      "vertical_tiered_s0": {"state": "stopped", "day": 480.0}}}
    held = {"vertical_gpbo7_s0", "vertical_random_filtered_s0", "conventional_saasbo7_s0"}
    nxt = {j["name"] for j in S2.select("full", groups=("wave1",), ledger=Lg)}
    assert not held & nxt and {"vertical_gpbo7_s1", "vertical_tiered_s0"} <= nxt
    text, _ = S2.summary(Lg, "full", ("wave1",))
    assert "held at the gate (dispatch fit_max=gate) | 3 |" in text
    assert "automated model-based runs, which carry on at ORC | 1 |" in text
    assert "stopped for memory, which carry on at ORC's larger cap | 1 |" in text
    assert "`conventional_saasbo7_s0` stopped and saved, to carry on at day 700 (for memory: needed 6700.0 MB" in text
    # after approx1: 1000 releases the hosted ones with the cap, 0 releases them exact; ORC's tails and the memory stop
    # stay held
    for mode, fm in (("1000", "1000"), ("0", "0")):
        monkeypatch.setattr(S2, "FIT_MODE", mode)
        j = S2.by_name("vertical_gpbo7_s0")
        assert "gate_rows" not in j["opts"] and j["opts"]["fit_max"] == fm
        nxt = {j["name"] for j in S2.select("full", groups=("wave1",), ledger=Lg)}
        assert "vertical_random_filtered_s0" in nxt
        assert "vertical_gpbo7_s0" not in nxt and "conventional_saasbo7_s0" not in nxt
    monkeypatch.setattr(S2, "FIT_MODE", "gate")
    # the orc group is never planned here, and its runs carry the same arguments and gate as a hosted run
    with pytest.raises(SystemExit):
        S2.select("full", groups=("orc",))
    O = S2.orc_jobs("full")
    assert len(O) == 268 and all(o["opts"].get("gate_rows") == str(S2.GATE_ROWS) for o in O)
    assert all(o["opts"]["fit_max"] == "0" and o["opts"]["prune"] == "1" for o in O)


def test_packs_two_a_job_most_cpu_first_and_at_most_256():
    J = S2.select("full")
    assert len(J) == 1012 and not any(j["where"] == "orc" for j in J)
    P = S2.packs(J)
    assert len(P) == S2.MAX_PACKS
    names = [m for p in P for m in p["members"].split()]
    solo = {j["name"] for j in J if j["solo"]}
    # 2027-01-01 (y5/mem/mem_y5.md): a job and 14 GiB each for the first wave's automated gpbo7_cal, gpbo7 (its screen
    # cases too) and gpbo7_score (900 rows on BoTorch's own path needs 4.3 GB of the 5.7 GiB a packed run has), and for
    # every hosted saasbo7 run of a year or more (saasbo7_day0 needed 8.0 GB at 481 rows)
    first = {f"vertical_{p}_s{s}" for p in ("gpbo7_cal", "saasbo7", "gpbo7", "gpbo7_score") for s in (0, 1)}
    first |= {f"vertical_gpbo7_{c}_s{s}" for c in ("right", "wrong") for s in (0, 1)}
    saas = {j["name"] for j in J if j["policy"] == "saasbo7"}
    assert len(saas) == 32 + 2 + 2 * 32 and solo == first | saas
    assert all(S2.by_name(n)["mem_kb"] == S2.SOLO_KB == 14 * 1048576 for n in solo if "_fm" not in n)
    assert S2.by_name("conventional_saasbo7_s0")["mem_kb"] == S2.SOLO_KB
    assert S2.by_name("conventional_gpbo7_s0")["mem_kb"] == S2.MAP_KB and not S2.by_name("conventional_gpbo7_s0")["solo"]
    alone = {p["m1"] for p in P if not p["m2"]}
    assert alone <= solo and all(p["members"] == p["m1"] for p in P if p["m1"] in solo)
    # at most 256 jobs a dispatch: the SOLO runs past the cap wait for the next one, like the others
    assert len(names) == len(set(names)) == 2 * (S2.MAX_PACKS - len(alone)) + len(alone)
    assert P[0]["cpu_h"] >= P[-1]["cpu_h"] and all(p["sources"] == "" for p in P)


def _records(tmp, pack, status=None, exits=None, checks=None):
    d = tmp / "rec"
    d.mkdir(exist_ok=True)
    (d / f"status_{pack}.json").write_text(json.dumps(status or {}))
    (d / f"checks_{pack}.json").write_text(json.dumps(checks or {}))
    (d / f"exit_{pack}.txt").write_text("".join(f"{n} {rc}\n" for n, rc in (exits or {}).items()))
    return d


def test_a_link_refused_by_its_pin_holds_the_run_where_it_was(tmp_path):
    """pilot606.py exits 4 when a link's options or commit are not the run's own (NAME.pin.json; the review of
    2027-01-01, finding 8): the run is refused (stop rule 1), its last save stays its source, and the next dispatch
    tries again from that save (the second review: a corrected dispatch must be able to resume it)."""
    name = "conventional_gpbo7_s3"                       # a hosted run (the automated model-based seeds 2-31 are ORC's)
    L = S2.ledger(None, _records(tmp_path, "p001", status={name: {"status": "stopped", "day": 120.0}},
                                 exits={name: "3"}, checks={name: {"state": "stopped", "day": 120.0, "cpu_h": 2.0}}),
                  "111", [name], "full")
    assert L["runs"][name]["state"] == "stopped" and L["runs"][name]["where"] == "111"
    d2 = tmp_path / "second"
    d2.mkdir()
    L2 = S2.ledger(L, _records(d2, "p002", exits={name: "4"}), "222", [name], "full")
    r = L2["runs"][name]
    assert r["state"] == "refused" and r["where"] == "111" and r["day"] == 120.0
    assert "pin" in r["why"]
    assert "1 refused" in {b[0] for b in S2.verdict(L2)}
    assert name in {j["name"] for j in S2.select("full", ledger=L2)}
    J = S2.select("full", only=[name], ledger=L2)
    assert f"{name}=111" in " ".join(p["sources"] for p in S2.packs(J, L2))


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
    assert n["refused"] == 1 and n["restore-error"] == 1 and n["none"] == 1012 - 6
    assert "Missing (planned, nothing came back) | 1" in text and "Not started | 1006" in text
    # the next dispatch: the stopped, missing and unrestored runs carry on (from their last good save), and so does the
    # refused one (a pin refused it; its save is untouched: a corrected dispatch resumes it, a wrong one is refused
    # again); the done and failed ones wait (done for good, the failed for a person)
    nxt = {j["name"] for j in S2.select("full", ledger=L)}
    assert {"vertical_bofn7_s0", "conventional_gpbo7_s1", "vertical_gpbo7_cal_s0", "vertical_gpbo7_cal_s1"} <= nxt
    assert not {"conventional_gpbo7_s0", "conventional_bofn7_s0"} & nxt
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
    # a person reads them and acknowledges all three in the next dispatch: the findings they saw are recorded
    d3 = tmp_path / "third"
    d3.mkdir()
    L3 = S2.ledger(L2, _records(d3, "p003"), "333", [], "full",
                   ack=("conventional_gpbo7_s1", "conventional_bofn7_s0", "vertical_gpbo7_cal_s1"))
    assert S2.verdict(L3) == []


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
        "5 memory": dict(ok, peak_mb=3300.0),
        "6 errors in the log": dict(ok, warnings={"notpsd": 1}),
        "7 cost": dict(ok, cpu_h=5.0),                                  # over twice a run's high end (2.0)
    }
    for rule, c in cases.items():
        got = {r[0] for r in S2.verdict(L("vertical_gpbo7_s0", **c))}
        assert got == {rule}, (rule, got)
    # memory restarts: stage 0's automated gpbo7 needed up to 30 in a year, which is no fault (five years: 500)
    assert S2.verdict(L("vertical_gpbo7_s0", **dict(ok, restarts=30))) == []
    assert {r[0] for r in S2.verdict(L("vertical_gpbo7_s0", **dict(ok, restarts=501)))} == {"5 memory"}
    # a speed-cut mismatch sends that acquisition back to BoTorch's own path, so no pick changes: noted, not a stop
    mm = L("vertical_gpbo7_s0", **dict(ok, fast={"fallback": 0, "mismatch": 15}))
    assert S2.verdict(mm) == [] and "BoTorch's own path" in " ".join(S2.notes(mm))
    # rule 4 (fault 2's sign) for an arm with no old start: any tested alloy over the cap
    rf = dict(ok, policy="random_filtered", cpu_h=0.5, decisions={}, over_cap=2, over_cap_ids=[3, 9])
    assert {r[0] for r in S2.verdict(L("vertical_random_filtered_s0", **rf))} == {"4 over the cap"}
    # a stopped slow run is projected over its year from the full-year check's curve: bofn7 at day 300 with 4 CPU-h
    # is on course for about 20 (its high end is 37); with 16 it is on course for about 79, over twice that
    slow = dict(ok, policy="bofn7", state="stopped", day=300.0, new_al=None)
    assert S2.verdict(L("vertical_bofn7_s0", **dict(slow, cpu_h=4.0))) == []
    assert {r[0] for r in S2.verdict(L("vertical_bofn7_s0", **dict(slow, cpu_h=16.0)))} == {"7 cost"}
    assert {r[0] for r in S2.verdict({"runs": {}}, tests="failed")} == {"8 tests"}


def test_the_reviews_fixes(tmp_path):
    """Stage 2's review (2026-12-31): a run its job ended from outside, an artifact that can't be restored, the
    campaign's commit, acknowledgments by rule, the old start's over-cap designs, the cost curve, fresh runs first, and
    a record file that can't be read."""
    # a run ended by the step limit after a save: exit 3 (run_pack_s2.sh, with its checkpoint) and no status file of
    # this link: stopped here, carried on from this dispatch, not missing or restarted from day 0
    rec = _records(tmp_path, "p001", status={}, exits={"conventional_bofn7_s5": "3"},
                   checks={"conventional_bofn7_s5": {"state": "none", "day": 0.0}})
    L = S2.ledger(None, rec, "111", ["conventional_bofn7_s5"], "full", commit="a" * 40)
    r = L["runs"]["conventional_bofn7_s5"]
    assert r["state"] == "stopped" and r["where"] == "111" and L["commit"] == "a" * 40
    # a passing download failure in the next dispatch: tried again from the same save, not rewound
    d2 = tmp_path / "d2"
    d2.mkdir()
    L2 = S2.ledger(L, _records(d2, "p001", exits={"conventional_bofn7_s5": "restore-error"}), "222",
                   ["conventional_bofn7_s5"], "full", commit="a" * 40)
    r = L2["runs"]["conventional_bofn7_s5"]
    assert r["state"] == "restore-error" and r["where"] == "111" and r["restore_errors"] == 1 and not r.get("lost")
    assert S2.verdict(L2) == [] and "conventional_bofn7_s5" in {j["name"] for j in S2.select("full", ledger=L2)}
    d3 = tmp_path / "d3"
    d3.mkdir()
    L3 = S2.ledger(L2, _records(d3, "p001", status={"conventional_bofn7_s5": {"status": "stopped", "day": 90.0}},
                                exits={"conventional_bofn7_s5": "3"}), "333", ["conventional_bofn7_s5"], "full",
                   commit="b" * 40)
    assert L3["runs"]["conventional_bofn7_s5"]["where"] == "333" and L3["commits"] == [["333", "b" * 40]]
    # its artifact at 333 is gone: the next dispatch tries the save before it (111)
    d4 = tmp_path / "d4"
    d4.mkdir()
    L4 = S2.ledger(L3, _records(d4, "p001", exits={"conventional_bofn7_s5": "restore-missing"}), "444",
                   ["conventional_bofn7_s5"], "full")
    r = L4["runs"]["conventional_bofn7_s5"]
    assert r["where"] == "111" and r["gone"] == ["333"] and not r["lost"]
    # and 111's is gone too: no save is left, so the run is held for a person, not restarted from day 0 unseen
    d5 = tmp_path / "d5"
    d5.mkdir()
    L5 = S2.ledger(L4, _records(d5, "p001", exits={"conventional_bofn7_s5": "restore-missing"}), "555",
                   ["conventional_bofn7_s5"], "full")
    r = L5["runs"]["conventional_bofn7_s5"]
    assert r["where"] is None and r["lost"] and r["gone"] == ["111", "333"]
    assert "1 saves lost" in {x[0] for x in S2.verdict(L5)}
    assert "conventional_bofn7_s5" not in {j["name"] for j in S2.select("full", ledger=L5)}
    assert "conventional_bofn7_s5" in {j["name"] for j in S2.select("full", ledger=L5, fresh={"conventional_bofn7_s5"})}
    # never back past a fresh restart: the saves before it belong to the discarded run
    h = {"history": [["1", "stopped", 100.0], ["2", "failed", 120.0], ["3", "fresh", 0.0], ["3", "stopped", 40.0]]}
    assert S2._older_source(h, "3") is None
    assert S2._older_source({"history": [["1", "stopped", 5.0], ["2", "stopped", 9.0], ["3", "restore-error", 9.0]],
                             "gone": ["2"]}, "1") is None

    # acknowledgments are kept in the ledger by rule, from the verdict the person read: a new rule for the same run,
    # even one that appears in the dispatch that carries the ack, still stops the chain
    ok = dict(lab="vertical", policy="gpbo7", state="done", day=365.0, cpu_h=1.5, peak_mb=3300.0, cap_mb=3417.0,
              restarts=0, decisions={"flaime_al": {"decisions": 280, "day": 365.0}}, warnings={}, new_al=400,
              over_cap=0)
    d6 = tmp_path / "d6"
    d6.mkdir()
    E1 = S2.ledger(None, _records(d6, "p001", status={"vertical_gpbo7_s3": {"status": "stopped", "day": 200.0}},
                                  exits={"vertical_gpbo7_s3": "3"},
                                  checks={"vertical_gpbo7_s3": dict(ok, state="stopped", day=200.0)}),
                   "666", ["vertical_gpbo7_s3"], "full")
    assert {x[0] for x in S2.verdict(E1)} == {"5 memory"}
    d6b = tmp_path / "d6b"
    d6b.mkdir()
    E2 = S2.ledger(E1, _records(d6b, "p001", exits={"vertical_gpbo7_s3": "1"},
                                checks={"vertical_gpbo7_s3": dict(ok, state="stopped", day=230.0)}),
                   "667", ["vertical_gpbo7_s3"], "full", ack=("vertical_gpbo7_s3",))
    assert E2["acks"] == {"vertical_gpbo7_s3": ["5 memory"]}
    assert {x[0] for x in S2.verdict(E2)} == {"1 raised"}

    # the old start's over-cap designs are shared within a lab and seed: flagged only if no other such run tested them
    def run(pol, ids, seed=1):
        return {"state": "done", "checks": dict(ok, policy=pol, peak_mb=2000.0, over_cap=len(ids), over_cap_ids=ids)}
    Lo = {"version": "full", "runs": {"conventional_gpbo7_s1": run("gpbo7", [49, 54, 60, 66]),
                                      "conventional_bofn7_s1": run("bofn7", [49, 54, 60, 66]),
                                      "conventional_saasbo7_s1": run("saasbo7", [49, 54, 60, 66, 71])}}
    for r_ in Lo["runs"].values():
        r_["checks"].update(lab="conventional", cpu_h=0.3)
    got = S2.verdict(Lo)
    assert [(x[0], x[1]) for x in got] == [("4 over the cap", "conventional_saasbo7_s1")] and "71" in got[0][2]
    assert len(S2.notes(Lo)) == 3
    del Lo["runs"]["conventional_bofn7_s1"]                              # one peer is enough (stage 2c has one)
    assert [(x[0], x[1]) for x in S2.verdict(Lo)] == [("4 over the cap", "conventional_saasbo7_s1")]
    del Lo["runs"]["conventional_gpbo7_s1"]                              # no peer: can't tell, so not a stop
    assert S2.verdict(Lo) == []

    # the cost curve is interpolated: a bofn7 run on course to 0.9 of its high end doesn't trip just before day 300
    hi = S2.PRICE[("vertical", "bofn7")][1]
    for day in (299.0, 300.0, 301.0):
        c = dict(ok, policy="bofn7", state="stopped", day=day, peak_mb=2000.0, new_al=None,
                 cpu_h=0.9 * hi * S2.curve_at(S2.CURVE["bofn7"], day))
        assert S2.verdict({"runs": {"vertical_bofn7_s0": {"state": "stopped", "checks": c}}}) == [], day
    assert abs(S2.curve_at(S2.CURVE["bofn7"], 285.0) - (0.0858 + 0.2035) / 2) < 1e-12

    # fresh runs come first, so the cut at 256 packs can't drop them
    fresh = {"conventional_expert_s0"}
    P = S2.packs(S2.select("full", fresh=fresh), None, fresh)
    assert P[0]["m1"] == "conventional_expert_s0"

    # an empty record file is skipped: its pack's runs count from their exits
    d7 = tmp_path / "d7"
    d7.mkdir()
    rec7 = _records(d7, "p001", exits={"conventional_gpbo7_s0": "0"})
    (rec7 / "status_p002.json").write_text("")
    st, ex, ck = S2._merge_dir(rec7)
    assert ex == {"conventional_gpbo7_s0": "0"}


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


def test_rule_7_prices_the_lab_protocol_and_the_dispatch_branch(monkeypatch):
    """The review of 2027-01-01, finding 4: the projection holds the lab's own protocol fits (a method without a model
    costs several CPU-h by day 1,826, not about one), and stop rule 7 prices a run by the dispatch's branch: capped
    fits (gate and 1000) or exact (0)."""
    p5 = S2.PRICE5[("vertical", "random_uniform")]
    assert p5["proto_h"]["1826"] > 3 and p5["cpu_h_hi"]["1826"] > 5
    capped = S2.price_hi_at("vertical", "random_uniform", 1826)
    assert capped == p5["cpu_h_hi"]["1826"]
    monkeypatch.setattr(S2, "FIT_MODE", "0")
    exact = S2.price_hi_at("vertical", "random_uniform", 1826)
    assert exact == p5["cpu_h_hi_exact"]["1826"] and exact > 5 * capped
    assert S2.price("vertical", "gpbo7")[1] == S2.PRICE5[("vertical", "gpbo7")]["cpu_h_hi_exact"]["1826"]


def test_blank_groups_fall_back_to_the_last_dispatch_or_are_refused(tmp_path):
    """2027-01-01: the self-test resumed with groups blank planned the whole campaign (runs 53117259754 to 53129453063,
    532 runs in tiny slices). Blank now means the groups the last dispatch named, kept in its ledger; a first dispatch
    or a ledger without them is refused. ``all`` names every hosted group."""
    assert S2.parse_groups("all") == S2.DEFAULT and S2.parse_groups("wave1, approx1") == ("wave1", "approx1")
    assert S2.parse_groups("selftest,all")[0] == "selftest" and "orc" not in S2.parse_groups("all")
    with pytest.raises(SystemExit):
        S2.parse_groups("wave2")
    with pytest.raises(SystemExit):
        S2.groups_for((), None)                              # a first dispatch must name its groups
    assert S2.groups_for((), None, planning=False) == ()     # the table of everything, for reading
    L = S2.ledger(None, _records(tmp_path, "p001"), "1", [], "full", groups=("selftest",))
    assert L["groups"] == ["selftest"] and S2.groups_for((), L) == ("selftest",)
    lp = tmp_path / "L.json"
    lp.write_text(json.dumps(L))
    assert S2.groups_for(("wave1",), L) == ("wave1",)        # named groups are used as named
    with pytest.raises(SystemExit):
        S2.groups_for((), {"version": "full", "runs": {}})   # a ledger written before the rule keeps none
    # a later dispatch with other groups: kept, and the change recorded; a blank one keeps the last
    d2 = tmp_path / "second"
    d2.mkdir()
    L2 = S2.ledger(L, _records(d2, "p001"), "2", [], "full", groups=("wave1", "approx1"))
    assert L2["groups"] == ["wave1", "approx1"] and L2["groups_history"] == [["2", ["wave1", "approx1"]]]
    d3 = tmp_path / "third"
    d3.mkdir()
    L3 = S2.ledger(L2, _records(d3, "p001"), "3", [], "full")
    assert S2.groups_for((), L3) == ("wave1", "approx1")
    # through the command line, as the workflow calls it: names with a blank --groups on a self-test's ledger
    import subprocess
    out = subprocess.run([sys.executable, str(HERE / "jobs_s2.py"), "names", "--ledger", str(lp)],
                         capture_output=True, text=True, check=True).stdout
    assert all(n.startswith(("vertical_", "conventional_")) for n in json.loads(out))
    assert {S2.by_name(n)["group"] for n in json.loads(out)} == {"selftest"}
    r = subprocess.run([sys.executable, str(HERE / "jobs_s2.py"), "names"], capture_output=True, text=True)
    assert r.returncode != 0 and "groups is blank" in r.stderr
