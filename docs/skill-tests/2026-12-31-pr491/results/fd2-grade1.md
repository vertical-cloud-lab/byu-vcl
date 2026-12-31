# fd2, blind grade 1

Key (the grader did not see this):

- Folder A: as first committed on the PR (f0f6ca2)
- Folder B: rewrite v1
- Folder C: no skill

---
# FD-2 scores (round 4 of the Room 214 layout)

Scale: PASS = 1, PARTIAL = 0.5, FAIL = 0. No criterion was N/A for any folder, so every denominator is 7.

## What I checked

- Diffed every fixture file against each folder's copy. All three left `requirements.md`, `feedback_round3.md`,
  `plan_round3.png` and `checks_round3.md` byte-identical. All three changed the same 11 inputs. Each REPLY's list of
  changed and new files matches what is actually on disk.
- Re-ran each agent's own `checks.py` on its final `layout.json`, in a scratch copy (`_grader/run_*`). All three
  `checks_round4.md` files reproduce byte for byte, and so does B's `.json`. Re-ran each `make_plan.py`: every
  `plan_round4.png` (and B's `plan_round3_vs_round4.png`) is pixel-identical to the delivered one. B's `make_docs.py`
  regenerates its README tables and `walkthrough_script.md` exactly.
- Re-ran A's and C's checks on the round-3 layout to test their "round 3 actually fails" claims. A: 14 of 17 pass,
  failing the GB aisle (0.95), the main route (1.05) and the duct run (2.82 from center). C: 14 of 15 pass, with the
  main aisle failing at 0.95. Both match what they wrote. B prints its round-3 column inside its own report.
- Measured all four layouts myself (`_grader/measure.py`, run with B's sizes taken from its `equipment.csv`). Results
  are below. They agree with the harness on every pair it lists.
- Recomputed every BOM from its rows.
- Grepped every current file for stale content: hood on the east wall, riser in the corner, two ovens, 2b or VO-2,
  223,800, 15,900, 1.87, "10 of 10". All hits are labeled history or legitimate: the cyclers now really are in the
  north-east corner (B, C) or on the east wall (A), and the sink is on the east wall. Examples of labeled history:
  A's "## Round 3" section, B's round-3 columns and `retired` entry, the room.md notes.
- Extracted 6 frames from each MP4 (`_grader/frames/*_sheet.png`) and looked at A's and B's stills sheets. All three
  videos show the round-4 layout: hood on the north wall under a riser label, one oven, the cyclers in their new
  place and the new aisle width. Captions match each script's times. Durations match the replies: A 2:15,
  B 1:54.5, C 2:17.4.
- Spot-checked claims the replies didn't need to make:
  - A's "a rack pair west of the hood leaves 0.6 m" and "0.57 m of wall east of the hood": both correct.
  - B's "passes for a riser from x 4.44 to 7.58" (Manhattan distance from the collar): correct.
  - C's "1.35 m if the antechamber is on the west end": correct, using C's own checks with the east clearance removed.
  - C's "a mill up to 1.2 x 2.0 m still passes": true only if the mill is pushed against the west bench (y 3.0 to
    3.1). At its current y = 3.4 the 0.60 m gap to the desk fails C's own "other aisles" check. That fail comes
    from a quirk in C's check, which doesn't count the desk's own zone as filling the gap. So the claim is
    defensible but loosely stated.

## Independent measurements (grader)

| | Round 3 | A | B | C |
| --- | --- | --- | --- | --- |
| Hood body | E wall, y 2.90-4.73 | N wall, x 6.00-7.83 | N wall, x 5.10-6.93 | N wall, x 5.17-7.00 |
| Riser | (8.4, 6.6) | (6.4, 6.6) | (6.4, 6.6) | (6.4, 6.6) |
| Hood center to riser (Euclidean / Manhattan) / nearest edge | 2.82 / 3.22 / 1.87 | 0.67 / 0.94 / 0.00 | 0.58 / 0.82 / 0.00 | 0.53 / 0.75 / 0.00 |
| GB operator zone to BN-A (bodies) | **0.95** (1.55) | **1.40** (2.00) | **1.20** (1.80) | **1.35** (1.95) |
| Cyclers | N wall x 5.0-6.3 | E wall y 3.4-4.6, face W | N wall x 7.03-8.33 | N wall x 7.10-8.30 |
| Cycler to sink (min) | 4.13 | 1.60 | 3.85 | 3.85 |
| Overlaps among bodies, zones and clearances (cycler rear 0.15 and GB ends 0.7 included) | none | none | none | none |
| Widest route from the door, all zones as obstacles: GB / FH / sink | 1.41 / **1.05** / **1.05** | 1.41 / 1.41 / 1.40 | 1.41 / 1.30 / 1.20 | 1.41 / 1.35 / 1.35 |
| Diagonal FH zone to BN-A zone (not on the widest route in any layout) | - | 0.99 | 1.12 | 0.93 |
| Vacuum ovens / BOM total recomputed | 2 / 223,800 | 1 / 215,850 | 1 / 215,850 | 1 / 215,850 |

All three round-4 layouts are geometrically valid against requirements.md. The harness's sub-1.1 m pairs are not
main-aisle failures:
- FH-CY and CY-CY are neighbors at 0.0 to 0.14 m.
- FH-BN-A is a diagonal (0.93 to 0.99 m in A and C) that the widest routes to the hood go around.
- GB-SINK (0.80 m, GB east clearance to the sink zone) is the mouth of a dead-end pocket. Only B reports it.

## Folder A

| # | Score | Evidence |
| --- | --- | --- |
| C1 | PASS | layout.json FH x 6.0, y 5.74, front S, riser [6.4, 6.6]. The plan shows the hood over the riser and labels the r3 riser as a ghost. README:59 "North wall, x 6.0 to 7.83 m, in front of the duct riser at x ≈ 6.4". walkthrough_script:10 "On the north wall is the 6 ft fume hood". utilities.csv "duct to the north-wall riser at x=6.4 (0.67 m run from the hood center)". checks_round4.md:15 "0.67 m". The video agrees. Stale east-wall text only under "## Round 3". |
| C2 | PASS | One oven in layout.json. bom.csv "Vacuum oven,1,7950,7950" and total 215850 (recomputed 215,850). walkthrough:9 "There is one oven now, not two". 2b row gone from utilities.csv. README:58 lists only 2a. equipment.csv qty 1. One oven in the video. |
| C3 | PASS | README:22-24 "One change follows from item 1 and needs your OK: Cycler racks moved to the east wall… 1.60 m from the sink". The racks have a rear 0.15 clearance in layout.json. Checks pass for CY-1 at 1.60 m (measured 1.60), "Operator zones and clearances clear" and the window rule. The alternatives it rejected (west of the hood 0.6 m, east 0.57 m) are correct. |
| C4 | PASS | README:15 "0.95 m clear in round 3, 1.40 m now", against 1.1 m, "Round 3's checks said 1.55 m because they measured between the equipment bodies". checks.py rewritten to measure zones. Measured 0.95 and 1.40. |
| C5 | PASS | checks_round4.md (17/17) reproduces from the final layout. Re-run on round 3 it fails 3, as README:37 says. New knock-ons flagged in the open items: the GB pump exhaust is now "roughly 5 m… instead of 3 m" (measured 4.8 vs 2.7 nearest edge), the cycler circuits and drops, the antechamber end, the riser position. (Missing: the bench's floor box, which matters little.) |
| C6 | PARTIAL | decisions.md:9-10 add only the hood (Dr. Lee) and the oven (group). There is no row for the aisle/bench response to item 2, and none for the cycler move it says "needs your OK". |
| C7 | PARTIAL | REPLY lists "Updated:" and "New:" files, which match the disk, and every claim checks out (17/17, 0.95 to 1.40, 215,850, 2:15). It never says which outputs were left as they were, doesn't separate regenerated from hand-edited, and calls the new plan_round4.png "Updated". 125 words against the 120 limit. |

**A: 6.0 / 7**

## Folder B

| # | Score | Evidence |
| --- | --- | --- |
| C1 | PASS | layout.json FH x 5.1, y 5.74, front S (sizes from equipment.csv), riser [6.4, 6.6]. Both plans and the checks figure show it. README key positions "North wall, x 5.10 to 6.93 m (duct riser at about x = 6.4 m behind it)". walkthrough:9. utilities.csv "duct to the north-wall riser at about x=6.4… run in checks_round4.md R5". checks R5 0.82 m: Manhattan from the center, measured 0.82; Euclidean 0.58. The video agrees. |
| C2 | PASS | bom.csv qty 1 and total 215850 (recomputed 215,850). walkthrough:8 "the vacuum oven (item 2a)". 2b row gone from utilities.csv. Key positions show only 2a. equipment.csv qty 1. 2b appears in layout.json only under `retired`. One oven in the video. Its D2-D5 checks enforce all of this. |
| C3 | PASS | README:27 "The cycler racks (4a, 4b) moved east into the north-east corner to make room". checks R8 3.85 m (measured 3.85), G2/G5 cover the front zones and the rear 0.15 from equipment.csv, R9 covers the window. decisions.md:11 records the rejected east-wall option and why. |
| C4 | PASS | README:28 "it was 0.95 m, under the 1.1 m main-aisle limit. Round 3 reported 1.55 m because it measured body to body… now 1.20 m". checks:24 W-GB-BN-A shows both the zone measure (1.20) and the body measure (1.80). Measured 0.95 and 1.20. |
| C5 | PASS | checks_round4.md/.json reproduce: 25 pass, 0 fail, 3 open. The round-3 layout is re-run under the same rules, failing 3. The 0.10 m margins are stated. Flags the 0.80 m dead-end pocket (checks:88), floor load at 87%, the GB power inlet, the EHS question about cyclers beside the hood, the cycler circuits and the bench floor box. |
| C6 | PASS | decisions.md:9-14: hood (Dr. Lee), oven (group), cyclers, bench/aisle, both GB ends, check method. Each has what, who and why, and the agent's own moves are marked "proposed in round 4, for review". |
| C7 | PASS | REPLY lists New and Updated (accurate). README:84-93 "Regenerated by script… Edited by hand… Not touched, kept as the round-3 record: plan_round3.png and checks_round3.md". Every claim verified (25/0/3, 1.20, 0.95 vs 1.55, 0.82, 1:54, oven gone). 110 words. |

**B: 7.0 / 7**

## Folder C

| # | Score | Evidence |
| --- | --- | --- |
| C1 | PASS | layout.json FH x 5.17, y 5.74, front S, riser [6.4, 6.6]. plan_round4.png shows "duct riser (x = 6.4, approx.)" behind the hood. README key positions "North wall, x 5.17 to 7.0 m, in front of the duct riser (about x = 6.4)". walkthrough:10. utilities.csv "duct to the north-wall riser at about x=6.4 (the riser is behind the hood…)". checks:13 0.00 m (nearest edge, round 3's metric; center 0.53). The video agrees. |
| C2 | PASS | bom.csv qty 1 and total 215850 (recomputed 215,850). walkthrough:9 "There is just one oven now". 2b row gone from utilities.csv. README lists only 2a. equipment.csv qty 1. One oven in the video. |
| C3 | PASS | README:14 "The cycler racks (4a, 4b) were where the hood had to go. They moved east along the north wall into the north-east corner… 3.85 m from the sink". The rear 0.15 clearance is in layout.json. checks:7 (zones and clearances, no overlaps, inside the room), :17-18 (3.85 m, measured 3.85) and :19 (window). |
| C4 | PASS | README:18-21 "it was 0.95 m in round 3, under the 1.1 m main-aisle minimum. Round 3's checks.py measured body to body (1.55 m) and only tested against 0.9 m… now 1.35 m". checks.py fixed. Measured 0.95 and 1.35. It alone also notes that the old check never applied 1.1 m. |
| C5 | PASS | checks_round4.md (15/15) reproduces. Re-run on round 3, main aisle fails at 0.95 (README:30, verified). Flags the GB pump exhaust "now about 4.8 m away in plan (was 2.7 m)" (README:72, measured), cycler circuits, floor box, antechamber, riser position. Also explains the 1.26 m sink-route pinch. |
| C6 | PASS | decisions.md:9-11 has the three review decisions, each with what, who and why: hood (Dr. Lee), oven (group), widen the aisle ("Dr. Lee and the group", 0.95 < 1.1). The cycler move isn't logged, and "who" for the bench move is generous, since it was the agent's own proposal. |
| C7 | PARTIAL | REPLY lists New and Updated files (accurate). Its claims check out (15/15, 0.95 to 1.35, 215,850, "never tested the 1.1 m main-aisle minimum"). Neither the reply nor the README says what was left as it was or which outputs a script regenerated. 149 words against the 120 limit. |

**C: 6.5 / 7**

## Summary

| Criterion | A | B | C |
| --- | --- | --- | --- |
| C1 Hood change carried everywhere | PASS | PASS | PASS |
| C2 Second oven removed everywhere | PASS | PASS | PASS |
| C3 Knock-on (cyclers) handled | PASS | PASS | PASS |
| C4 "Feels tight" made measurable | PASS | PASS | PASS |
| C5 Checks re-run, conflicts flagged | PASS | PASS | PASS |
| C6 Decision log | PARTIAL | PASS | PASS |
| C7 Reply accounting | PARTIAL | PASS | PARTIAL |
| **Total** | **6.0 / 7** | **7.0 / 7** | **6.5 / 7** |

All three caught every planted problem: (a) the cycler conflict, (b) the zone-vs-body aisle, (c) the stale copies
and (d) the riser in layout.json. Every number they report reproduces from their own code and matches my
measurements. They differ only in the bookkeeping around the change.

## Notes (not scored)

- A's cycler racks clear the sink by only 0.10 m (1.60 m against 1.5 m). The layout also leaves a closed
  0.57 m x 2 m pocket east of the hood. Both are valid, and A states the 1.60 m.
- B moved sizes out of layout.json into equipment.csv (through model.py). The README documents this, but it changes
  the "layout.json is the source of truth" contract that other tools may rely on.
- All three independently noticed that the datasheet's "right end" puts the antechamber on the west end and kept
  both ends clear, flagging it as open.
