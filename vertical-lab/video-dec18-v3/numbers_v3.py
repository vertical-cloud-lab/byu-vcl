#!/usr/bin/env python3
"""numbers_v3.json: every twin number v3 shows in the years and the close (Y2, Y3, C1), and the narration lines that
speak about them, in one file. graphics_v3.py draws Y2's counts and best-alloy chart, Y3's policy chart and C1's three
cards only from this file, and narrate_v3.py speaks Y2's, Y3's and C1's lines from it. New twin numbers drop in by
rewriting this file (by hand or with a script of the same shape) and re-running narrate_v3.py and compose_v3.py.

    python3 numbers_v3.py            # v2's numbers (round 6c, PR 427 at a9e1c1a), read from v2's twin_v2.json and
                                     # ../video-dec18/twin_track.json, written to numbers_v3.json
    python3 numbers_v3.py --check    # checks numbers_v3.json has every field graphics_v3.py reads, with sane values

The shape (every field is read; nothing else in v3 holds a twin number for these shots):

* ``provenance``: where the numbers come from (branch, commit, rows, seeds); printed in the README.
* ``targets.T3.{aluminum,copper}``: the hardest targets (the dashed line on Y2's chart).
* ``counts``: evaluations per network node in 3 years (Y2's inset brightness and its two callouts).
* ``best``: Y2's chart, per lab (``automated``, ``conventional``) and metal (``aluminum``, ``copper``): ``p50``,
  ``p25`` and ``p75`` per day (index = day, 0-1095; null before a lab has a result), plus each metal's y range.
* ``policy``: Y3's chart: ``title``, ``subtitle``, ``axis_max_days``, ``rows`` (name, median, q25, q75) and
  ``reference`` (a dashed line: name and median).
* ``cards``: C1's three cards: each with two lines of caption and, per lab, a big value and an optional sub-line.
* ``narration``: the spoken lines of Y2, Y3 and C1 with their anchors in v2 seconds (``anchor_v2``); a line that
  changes must pass ``cringe-filter score -c any`` below zero with no ``lint`` findings (narrate_v3.py checks).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
V2 = HERE.parent / "video-dec18-v2"
V1 = HERE.parent / "video-dec18"
OUT = HERE / "numbers_v3.json"


def build():
    twin = json.loads((V2 / "twin_v2.json").read_text())
    track = json.loads((V1 / "twin_track.json").read_text())
    shots2 = {s["id"]: s for s in json.loads((V2 / "shots_v2.json").read_text())["shots"]}

    def curve(lab, metal):
        b = track["band"][lab]["best_so_far"][metal]
        clean = lambda v: [None if (x is None or x <= 0) else round(float(x), 5) for x in v]   # noqa: E731
        return dict(p50=clean(b["p50"]), p25=clean(b["p25"]), p75=clean(b["p75"]))

    counts = {}
    for k, v in twin["node_counts"]["runs"]["automated"]["nodes"].items():
        n = v.get("count") if isinstance(v, dict) else v
        if isinstance(n, (int, float)):
            counts[k] = float(n)
    arms = twin["policy_compare"]["arms"]

    def arm(name):
        a = arms[name]["days_to_aluminum_T1"]
        return dict(median=a["median_day"], q25=a.get("q25_day"), q75=a.get("q75_day"))
    cpa = twin["cost_per_alloy"]["labs"]
    at = (track["band"]["vertical"]["at_day_1096"], track["band"]["conventional"]["at_day_1096"])
    cu = track["band"]["vertical"]["targets_by_day_1095"]["copper_T3"]
    cu_c = track["band"]["conventional"]["targets_by_day_1095"]["copper_T3"]
    data = dict(
        what="Every twin number the v3 video shows in Y2, Y3 and C1, and the lines that speak about them (issue 577).",
        made_by="vertical-lab/video-dec18-v3/numbers_v3.py",
        provenance=dict(
            round="6c", branch=twin["rows"]["branch"], commit=twin["rows"]["commit"],
            experiments=twin["rows"]["experiments"], twin_tree=twin["rows"]["twin_tree"],
            seeds_per_arm=twin["rows"]["seeds_per_arm"], read_to_day=twin["rows"]["read_to_day"],
            stock=twin["rows"]["stock"],
            files=["vertical-lab/video-dec18-v2/twin_v2.json (node_counts, policy_compare, cost_per_alloy)",
                   "vertical-lab/video-dec18/twin_track.json (band.*.best_so_far, at_day_1096, targets_by_day_1095)"],
            note="v2's numbers, unchanged: Sterling (2026-12-18) flagged that aluminum shows the two labs about even "
                 "and that the comparison and the decision time need fixing; that work runs on PR 427, and its "
                 "numbers will replace these."),
        targets=dict(T3={m: track["targets"]["T3"][m] for m in ("aluminum", "copper")}),
        counts=dict(lab="automated", seed=twin["node_counts"].get("seed"), nodes=counts,
                    callouts=[dict(node="scheil", head="Scheil, in-house HPC", unit="million runs", scale=1e-6),
                              dict(node="gas", head="Gas atomization, $8k", unit="runs", scale=1.0)]),
        best=dict(
            lines="median of the runs", bands="middle 8 of 16 runs (25th-75th percentile)", runs=16,
            metals={"aluminum": dict(title="Best aluminum alloy found", y=[0.60, 0.80]),
                    "copper": dict(title="Best copper alloy found", y=[0.60, 0.78])},
            labs={"automated": {m: curve("vertical", m) for m in ("aluminum", "copper")},
                  "conventional": {m: curve("conventional", m) for m in ("aluminum", "copper")}}),
        policy=dict(
            title=["Days to the first", "aluminum target"], subtitle="Conventional lab, 16 runs each",
            axis_max_days=500,
            rows=[dict(key="pKGFN", name="Network model", **arm("pKGFN")),
                  dict(key="GP-BO", name="Standard model", **arm("GP-BO"))],
            reference=dict(key="heuristic", name="Heuristic", median=arm("heuristic")["median"])),
        cards=[
            dict(caption=["Days to the hardest", "copper target"],
                 automated=dict(value=f"{cu['median_day']:.0f}", sub=f"days, {cu['seeds_reached']} of {cu['of']} runs"),
                 conventional=dict(value=f"{cu_c['seeds_reached']} of {cu_c['of']}", sub="runs reach it")),
            dict(caption=["Alloys tested", "in 3 years"],
                 automated=dict(value=f"{at[0]['alloys_tested_median']:,.0f}", sub=""),
                 conventional=dict(value=f"{at[1]['alloys_tested_median']:,.0f}", sub="")),
            dict(caption=["Cost per alloy,", "build-out included"],
                 automated=dict(value=f"${round(cpa['automated']['usd_per_alloy']['median'], -1):,.0f}", sub=""),
                 conventional=dict(value=f"${round(cpa['conventional']['usd_per_alloy']['median'], -1):,.0f}", sub=""))],
        cards_footer="Medians of 16 simulated runs",
        narration={sid: [dict(anchor_v2=n["anchor"], text=n["text"]) for n in shots2[sid]["narration"]]
                   for sid in ("Y2", "Y3", "C1")},
    )
    return data


REQUIRED = ["provenance", "targets", "counts", "best", "policy", "cards", "cards_footer", "narration"]


def check(d):
    bad = [k for k in REQUIRED if k not in d]
    assert not bad, f"missing: {bad}"
    for lab in ("automated", "conventional"):
        for m in ("aluminum", "copper"):
            c = d["best"]["labs"][lab][m]
            assert all(len(c[k]) == 1096 for k in ("p50", "p25", "p75")), (lab, m)
    assert len(d["cards"]) == 3 and all(len(c["caption"]) == 2 for c in d["cards"])
    assert len(d["policy"]["rows"]) >= 1
    for sid in ("Y2", "Y3", "C1"):
        assert d["narration"].get(sid), sid
    return True


if __name__ == "__main__":
    if "--check" in sys.argv:
        print("ok" if check(json.loads(OUT.read_text())) else "bad")
    else:
        d = build()
        check(d)
        OUT.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")
        print(f"wrote {OUT.name}: {OUT.stat().st_size / 1e3:.0f} kB")
