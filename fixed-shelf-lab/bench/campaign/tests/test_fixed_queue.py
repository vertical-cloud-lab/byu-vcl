"""Tests for the fixed-shelf queue model. Run from fixed-shelf-lab/bench/campaign after fetch.sh:

    python3 -m pytest tests -q        (or: python3 -m unittest discover -s tests)

They need the pinned extract (WORTH_IT_MODEL, default /tmp/fsb/model/vertical-lab) and round 5's logs (FSB_EVENTS5).
Short horizons keep them to a few seconds each.
"""
import json
import os
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import fixed_queue as F  # noqa: E402

W = F.W
LOG = F.EVENTS5 / "r5_vertical_parallel_fast_reorder_s3.json.xz"
LOG2 = F.EVENTS5 / "r5_vertical_parallel_fast_reorder_s11.json.xz"
DAYS = 160          # round 5's stations open about day 87, so this is about ten weeks of work


def labs(*paths):
    out = []
    for i, p in enumerate(paths):
        log, jobs, first = F.prepare(p, True)
        out.append((log, jobs, first, 3 + 8 * i))
    return out


def sim(kind, n_mm=2, ext=0.3, attend="none", fp=None, paths=(LOG,), days=DAYS, **prm):
    lb = labs(*paths)
    p = W.Params(attend=attend, ext_start_h=lb[0][2], **prm)
    return F.FSim(lb, kind, n_mm, ext, p, F.FixedParams(**(fp or {})), horizon_h=24.0 * days)


def ext_jobs(s):
    return [x for (_, _, kind, x) in s.heap if kind == "release" and x["ext"]]


@unittest.skipUnless(LOG.exists(), "run fetch.sh first")
class TestFixedQueue(unittest.TestCase):
    def test_reproduces_worth_it_without_visits(self):
        """With no upkeep visits, the VLM and flat layouts are worth_it's Sim, number for number."""
        lb = labs(LOG)
        for kind, n, att in (("vlm", 1, "none"), ("flat", 2, "cells")):
            p = dict(attend=att, ext_start_h=lb[0][2])
            a = W.Sim(lb[0][0], kind, n, 0.3, W.Params(**p), seed=3, jobs=lb[0][1], horizon_h=24.0 * DAYS).run()
            b = F.FSim(lb, kind, n, 0.3, W.Params(**p), F.FixedParams(visits=False), horizon_h=24.0 * DAYS).run()
            b["external"].pop("done_per_day_per_lab")
            for k in ("tasks", "resp", "stations", "external", "internal", "mm", "mm_busy", "openings", "tray_locked"):
                self.assertEqual(json.dumps(a.get(k), sort_keys=True), json.dumps(b.get(k), sort_keys=True), (kind, k))

    def test_conservation(self):
        """Every outside job is served or turned away, every internal step is done, every visit starts."""
        for kind in ("A", "B", "A3", "vlm", "flat"):
            s = sim(kind, ext=0.6)
            offered = len(ext_jobs(s))
            n_int = sum(1 for j in s.jobs if j["t0"] < s.H)
            r = s.run(drain_h=60 * 24.0)
            e = r["external"]
            self.assertEqual(e["offered"], offered, kind)
            self.assertEqual(e["done"] + e["turned_away"], e["offered"], kind)
            self.assertEqual(r["internal"]["done"], n_int, kind)
            self.assertEqual(r["visits"]["not_started"], 0, kind)
            self.assertFalse(any(u["state"] != "idle" for us in s.units.values() for u in us), kind)

    def test_conservation_two_labs(self):
        s = sim("B3", ext=0.3, paths=(LOG, LOG2), days=120)
        offered = len(ext_jobs(s))
        r = s.run(drain_h=60 * 24.0)
        self.assertEqual(r["external"]["done"] + r["external"]["turned_away"], offered)
        self.assertEqual(r["internal"]["done"], sum(1 for j in s.jobs if j["t0"] < s.H))
        self.assertEqual(r["labs"], 2)

    def test_lockout_blocks_the_gantry(self):
        """No gantry task runs while a zone lockout holds its gantry; a 'bays' lockout bars the locked x range."""
        s = sim("B", ext=0.3, days=200)
        seen = dict(locked_tasks=0, locks=0)
        orig_assign, orig_lock = s._assign_g, s._lock

        def assign(g, kind, u, j):
            if g["locks"]:
                seen["locked_tasks"] += 1
            return orig_assign(g, kind, u, j)

        def lock(g, lk):
            seen["locks"] += 1
            return orig_lock(g, lk)

        s._assign_g, s._lock = assign, lock
        r = s.run()
        self.assertGreater(seen["locks"], 10)
        self.assertEqual(seen["locked_tasks"], 0)
        self.assertGreater(r["gantries"][0]["lockout_h_per_year"], 0.0)
        # a travelling frame may work outside the locked bays, never inside them
        s = sim("A3", ext=0.3, days=200)
        bad = dict(n=0, ok=0)
        orig = s._gmove

        def gmove(g, dock):
            x = s.pos_of[dock][0]
            for a, b in g["locks"]:
                if a <= x <= b or min(g["x"], x) <= a <= max(g["x"], x):
                    bad["n"] += 1
            if g["locks"]:
                bad["ok"] += 1
            return orig(g, dock)

        s._gmove = gmove
        s.run()
        self.assertEqual(bad["n"], 0)
        self.assertGreater(bad["ok"], 0)

    def test_zero_handling_keeps_the_twins_pace(self):
        """With instant handling everywhere and no visits, a fixed layout ends every internal step at the twin's time."""
        fast = dict(t_dock=0.0, t_arm=0.0, t_rack=0.0, v_mm=1e6, a_mm=1e15, credit_h=0.0, charge_every_h=1e9)
        fp = dict(visits=False, t_cam=0.0, vx=1e6, ax=1e15, vz=1e6, az=1e15, vy=1e6, ay=1e15, vx_frame=1e6,
                  ax_frame=1e15)
        for kind in ("A", "B3"):
            paths = (LOG, LOG2) if kind == "B3" else (LOG,)
            r = sim(kind, ext=0.0, fp=fp, paths=paths, **fast).run()
            self.assertLess(abs(r["internal"]["end_delay_h"]), 1e-6, kind)
            self.assertLess(r["internal"]["end_delay_p95_h"], 1e-6, kind)
            self.assertEqual(r["atomizer_late"], 0, kind)

    def test_deterministic(self):
        """The same log, seed and parameters give the same run, to the last digit; another seed differs."""
        a = sim("A", ext=0.6, days=120).run()
        b = sim("A", ext=0.6, days=120).run()
        self.assertEqual(json.dumps(a, sort_keys=True, default=str), json.dumps(b, sort_keys=True, default=str))
        lb = labs(LOG)
        lb = [(lb[0][0], lb[0][1], lb[0][2], 4)]
        c = F.FSim(lb, "A", 2, 0.6, W.Params(ext_start_h=lb[0][2]), F.FixedParams(), horizon_h=24.0 * 120).run()
        self.assertNotEqual(a["external"]["offered"], c["external"]["offered"])

    def test_visits_same_in_every_layout(self):
        """The shared upkeep visits are the same list in every layout (like for like)."""
        keys = {}
        for kind in ("vlm", "flat", "A", "B"):
            s = sim(kind, days=400)
            keys[kind] = sorted((round(v["t"], 6), v["key"], v["tray"]) for v in s.visits if v["kind"] == "tray")
        self.assertEqual(keys["vlm"], keys["A"])
        self.assertEqual(keys["flat"], keys["B"])
        self.assertEqual(keys["vlm"], keys["flat"])

    def test_upkeep_table_matches_pr318(self):
        """VISITS and FAILS copy PR 318's upkeep_model.json (fetch.sh puts it in /tmp/fsb)."""
        path = Path(os.environ.get("FSB_UPKEEP", "/tmp/fsb/upkeep_model.json"))
        if not path.exists():
            self.skipTest("no upkeep_model.json")
        d = json.loads(path.read_text())
        tasks = {t["key"]: t for t in d["tasks"]}
        counts = d["realism"]["task_counts"]
        for key, tray, sts, (kind, n), down, who in F.VISITS:
            t = tasks[key]
            self.assertEqual(t["down"], down, key)
            self.assertEqual(t["who"], who, key)
            if kind == "days":
                self.assertEqual(t["every"], ["days", n], key)
            else:
                self.assertEqual(counts.get(key, 0), n, key)
        fails = {(f["asset"], f["mtbf_h"]): f for f in d["failures"]}
        for asset, tray, sts, mtbf, basis, mttr, wait, who in F.FAILS:
            f = fails[("tray:*" if asset.startswith("tray:") else asset, mtbf)]
            self.assertEqual((f["mttr_h"], f["wait_h"], f["who"], f["basis"]), (mttr, wait, who, basis), asset)
        for asset, h in F.STATION_HOURS_318.items():
            self.assertEqual(d["realism"]["station_hours"][asset], h)

    def test_plan_puts_each_tray_on_one_level(self):
        for kind in F.FIXED:
            plan = F.plan_trays(kind)
            self.assertEqual(len(set(plan.values())), len(plan))
            self.assertEqual(set(plan), set(F.SHUTTLE_OF))
            self.assertTrue(all(lv < F.LEVELS and b < F.NBAY for _, b, lv in plan.values()))
        self.assertAlmostEqual(2 * F.PALLET, 2.4384, places=4)   # two pallets side by side: 2438 mm, a tray is 2450
        self.assertLess(2 * F.PALLET + 6 * F.IN + 2 * F.SIDE_CLR, F.BEAM_L + 1e-9)   # both fit the 120 in beam


if __name__ == "__main__":
    unittest.main()
