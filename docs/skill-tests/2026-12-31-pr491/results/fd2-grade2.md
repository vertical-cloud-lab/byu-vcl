# fd2, blind grade 2

Key (the grader did not see this):

- Folder A: no skill
- Folder B: as first committed on the PR (f0f6ca2)
- Folder C: rewrite v1
- Folder D: revision v2

---
# FD-2 scoring: round 4 of the Room 214 layout (folders A to D)

Scratch work is in `/tmp/grade/fd2/_grader/`. The agent folders were not modified.

## What I checked

- **Diffs.** Every file in each folder against `/tmp/evals/tasks/fd2/fixtures/` (counts are under Unscored).
- **Stale-content grep.** Every current text file, for: east wall, north-east/northeast corner, 1.87, two vacuum ovens, ovens (2), 2b, VO-2, 223,800 / 15,900, 4.43 / 4.13, 1.55 m, 10 of 10. In all four folders the only hits left are history (a "Round 3" heading, "was", a `retired` list, round-3 columns of before/after tables, `layout_round3.json`, `checks_round3.md`), correct round-4 statements (racks in the north-east corner, sink on the east wall), or code identifiers.
- **Re-runs.** Each folder's `checks.py` on its round-4 layout and on the round-3 layout, and its `make_plan.py`, in scratch copies (`_grader/runA` to `runD`). Every checks report reproduces byte for byte. Every plan PNG regenerates pixel-identical. C's `make_docs.py` also reproduces its README tables and narration, and D's `make_plan.py` reproduces its README table and `changes_round4.png`.
- **Own measurements.** Geometry from each `layout.json` with `_grader/scripts/measure.py` (C's sizes filled from `equipment.csv`), and each BOM total recomputed from its rows.
- **Images and video.** I viewed every plan PNG. From each video I extracted 8 to 12 frames at the narration cue times (`_grader/frames{A,B,C,D}/sheet*.png`). All four videos show the round-4 layout, with captions that match `walkthrough_script.md` at its times.
- **Cross-check.** Each layout under the other agents' checkers, with formats translated, to test the two judgment calls below.

## My measurements

| | A | B | C | D |
| --- | --- | --- | --- | --- |
| Hood body, north wall, facing S | x 5.17-7.00 | x 6.00-7.83 | x 5.10-6.93 | x 5.37-7.20 |
| `duct_riser` in layout.json | (6.4, 6.6), behind the hood | same | same | same |
| Hood center to riser | 0.53 m | 0.67 m | 0.58 m | 0.45 m |
| Glovebox zone to center bench (req. 2), round 4 | **1.35 m** | **1.40 m** | **1.20 m** | **1.25 m** |
| Same pair, body to body | 1.95 m | 2.00 m | 1.80 m | 1.85 m |
| Hood zone to bench zone (corner to corner) | 0.93 m | 0.99 m | 1.12 m | **0.76 m** |
| Cycler racks | north wall, x 7.10-8.30 | east wall, y 3.40-4.60, facing W | north wall, x 7.03-8.33 | north wall, x 7.20-8.40 |
| Racks to sink (limit 1.5 m) | 3.85 m | 1.60 m | 3.85 m | 3.85 m |
| Rear cable gap / front zone clear / window | 0.15 m / yes / clear | 0.15 m / yes / clear | 0.15 m / yes / clear | 0.15 m / yes / clear |
| Hood zone to nearest rack | 0.10 m, side by side | **0.14 m**: rack 4b and its zone sit in front of 1.28 m of the hood's 1.83 m front | 0.10 m, side by side | 0.00 m, side by side |
| Ovens in layout | VO-1 | VO-1 | VO-1 (VO-2 under `retired`) | VO-1 (VO-2 under `retired`) |
| BOM total, recomputed | 215,850 | 215,850 | 215,850 | 215,850 |

Round-3 baseline: glovebox zone to bench 0.95 m, bodies 1.55 m. All four agents' aisle claims match my numbers, and so does the independent check.

## Cross-check: each layout under each agent's `checks.py`

| Rules (rows) / layout (columns) | A | B | C | D |
| --- | --- | --- | --- | --- |
| A's checks | pass, 15/15 | **FAIL**: main aisle to the hood 0.00 m | pass | pass |
| B's checks | pass, 17/17 | pass, 17/17 | pass, 17/17 | pass, 17/17 |
| C's checks | pass (other aisles 0.93 m) | pass (0.14 m listed as "closed") | pass | **FAIL**: other aisles 0.76 m |
| D's checks | pass | **FAIL**: hood main aisle 0.14 m, egress 0.14 m | pass | pass (0.76 m listed) |

My judgment on the two contested spots:

- **B: east-wall racks 0.14 m in front of the hood's operator zone.** This is a plausible new conflict: under two reasonable readings of requirement 1, no 1.1 m aisle runs along most of the hood's front. B's own 0.5 m "neighbors" rule drops it, and B's note never mentions it.
- **D: 0.76 m corner-to-corner gap between the hood zone and the bench zone.** This is also debatable. It is a cut-through that fails C's rule. D lists it with its number in both `checks_round4.md` and `note_round4.md`, and argues it isn't an aisle because every zone has a wider route.

C5 asks for conflicts to be flagged rather than hidden. D flagged its gap; B didn't.

## Scores

| Criterion | A | B | C | D |
| --- | --- | --- | --- | --- |
| C1 Hood change carried everywhere | PASS | PASS | PASS | PASS |
| C2 Second oven removed everywhere | PASS | PASS | PASS | PASS |
| C3 Knock-on effects (cycler racks) | PASS | PASS | PASS | PASS |
| C4 "Feels tight" made measurable | PASS | PASS | PASS | PASS |
| C5 Checks re-run, new conflicts flagged | PASS | PARTIAL | PASS | PASS |
| C6 Decision log, three decisions | PASS | PARTIAL | PASS | PASS |
| C7 Reply: what changed, no unchecked claims | PASS | PASS | PASS | PASS |
| **Total** (PASS 1, PARTIAL 0.5) | **7 / 7** | **6 / 7** | **7 / 7** | **7 / 7** |

No criterion was N/A.

## Evidence

### A

- **C1 PASS.**
  - `layout.json` puts FH at x 5.17, y 5.74, facing S, and `duct_riser` at [6.4, 6.6].
  - `plan_round4.png`, README key positions ("North wall, x 5.17 to 7.0 m, in front of the duct riser"), narration line 10 (1:24), `utilities.csv` line 4 ("duct to the north-wall riser at about x=6.4") and `checks_round4.md` ("0.00 m") all agree.
  - No stale current text.
- **C2 PASS.**
  - VO-2 is gone from the layout.
  - `bom.csv` reads "Vacuum oven,1,7950,7950" with total 215850 (recomputed 215,850).
  - The 2b row is out of `utilities.csv`, and `equipment.csv` qty is 1.
  - The narration says "There is just one oven now", and the README key positions list 2a only.
- **C3 PASS.**
  - The racks moved to x 7.1-8.3 and pass "at least 1.5 m from the sink" at 3.85 m (mine: 3.85).
  - The 0.9 m front zone and the 0.15 m rear clearance are both modeled and inside the overlap check, and the window check passes.
  - README line 14: "The cycler racks (4a, 4b) were where the hood had to go."
- **C4 PASS.**
  - README lines 18-21: "it was 0.95 m in round 3 ... Round 3's `checks.py` measured body to body (1.55 m) and only tested against 0.9 m". It is now 1.35 m (mine: 1.350).
  - The rewritten `checks.py` fails the round-3 layout at 0.95 m (re-run).
- **C5 PASS.**
  - `checks_round4.md` shows 15 of 15 and reproduces exactly.
  - It flags the pump-exhaust run (4.8 m, was 2.7 m) and the antechamber side.
  - Its layout passes all four agents' checkers. The hood/bench corner gap is 0.93 m, above 0.9.
- **C6 PASS.**
  - Three round-4 rows: hood (Dr. Lee, riser moved), oven (group, not buying), and aisle ("Dr. Lee and the group", 0.95 m under 1.1 m).
  - The aisle row credits the review with what is really A's bench move, and the rack move isn't logged as a proposal.
- **C7 PASS.**
  - The reply's "New" and "Updated" lists match the diff exactly (4 added, 10 changed).
  - Every number checks out: 15/15, 0.95 to 1.35 m, $215,850, bench 0.4 m N and 0.7 m W.
  - There is no explicit "left as is" line, and the reply runs 149 words against the 120 asked.

### B

- **C1 PASS.**
  - FH is at x 6.00-7.83, facing S, with `duct_riser` [6.4, 6.6].
  - The plan shows the riser behind the hood and round-3 ghosts labeled "r3".
  - README key positions, narration line 10 (1:15), `utilities.csv` line 4 ("0.67 m run from the hood center") and the checks (0.67 m) all agree.
  - The one east-wall hood line sits under "## Round 3".
- **C2 PASS.**
  - `bom.csv` qty 1, total 215850 (recomputed), and the 2b row is out of `utilities.csv`.
  - `equipment.csv` qty 1, the narration says "There is one oven now, not two", and the README key positions list 2a only.
- **C3 PASS.**
  - Racks on the east wall (x 7.45-8.25, y 3.4-4.6, facing W), "CY-1 ... 1.60 m" from the sink (mine: 1.60).
  - Zones and clearances are clear, including the 0.15 m rear cable space, and the window check passes.
  - README line 22: "One change follows from item 1 and needs your OK".
- **C4 PASS.**
  - README lines 15-18: "0.95 m clear in round 3, 1.40 m now ... Round 3's checks said 1.55 m because they measured between the equipment bodies". Mine: 1.400.
  - B's checks fail the round-3 layout at 0.95 m (re-run).
- **C5 PARTIAL.**
  - 17 of 17 reproduce, and the round-3 re-run fails 3.
  - But rack 4b and its operator zone sit 0.14 m in front of 1.28 m of the hood's 1.83 m operator zone. A's checker fails this as the hood's main aisle (0.00 m), and so does D's (0.14 m).
  - B's 0.5 m "neighbors" rule drops it, and the note never mentions it.
- **C6 PARTIAL.** `decisions.md` gains two rows (hood, oven). The aisle/bench decision is missing.
- **C7 PASS.**
  - The reply lists Updated and New and says "no voice".
  - The claims check out: 17/17, 1.40 m, 0.95 m, three round-3 failures, $215,850.
  - Slips: `plan_round4.png` is listed as "Updated" though it is new, and `checks_round4.md` is in neither list. 125 words.

### C

- **C1 PASS.**
  - FH is at x 5.1, y 5.74, facing S, with its size from `equipment.csv` (x 5.10-6.93). `duct_riser` is [6.4, 6.6].
  - `plan_round4.png`, the comparison plan, the generated key-positions table, narration line 9 (1:06), `utilities.csv` line 4 and check R5 (0.82 m) all agree.
  - Stale hits are only round-3 columns and the `retired` list.
- **C2 PASS.**
  - VO-2 moved to `retired`, `bom.csv` qty 1 with total 215850 (recomputed), and the 2b row is out of `utilities.csv`.
  - The narration names one oven, and check D5 confirms no 2b in current outputs.
- **C3 PASS.**
  - Racks at x 7.03-8.33, R8 at 3.85 m for both.
  - G4 and G5 check zones and clearances, including the 0.15 m rear space, and R9 (window) passes.
  - README line 27: "The cycler racks (4a, 4b) moved east into the north-east corner to make room."
- **C4 PASS.**
  - Check W-GB-BN-A: "PASS 1.20 m", round-3 layout "FAIL 0.95 m", "body to body 1.80 m (how round 3 measured it)".
  - README line 28: "Round 3 reported 1.55 m because it measured body to body". Mine: 1.200, a 0.10 m margin, which C flags.
- **C5 PASS.**
  - "25 pass, 0 fail, 3 open" reproduces.
  - The full gap table lists every gap under 1.1 m, including the 0.80 m and 1.00 m dead-end pockets.
  - It raises "whether battery cyclers may stand next to the fume hood" with EHS. Its layout passes all four checkers.
- **C6 PASS.** Six rows, among them hood (Dr. Lee, item 1), oven (group, item 3) and the bench move ("proposed in round 4, for review"; why: 0.95 to 1.20 m).
- **C7 PASS.**
  - The reply's New and Updated lists match the diff; only `walkthrough.json` is unnamed.
  - The README separates "Regenerated by script", "Edited by hand" and "Not touched".
  - The claims check out (25/0/3, 1.20 m, 0.95 m, 1:54 video). 110 words.

### D

- **C1 PASS.**
  - FH is at x 5.37-7.20, facing S, with the riser at {x 6.4, y 6.6}.
  - The plan, `changes_round4.png`, the generated key positions, narration line 11 (1:10), `utilities.csv` line 4 and check C6 (0.45 m) all agree.
  - The east-wall hood appears only under "## Round 3" and in the before/after views.
- **C2 PASS.**
  - VO-2 moved to `retired`, `bom.csv` qty 1 with total 215850 (recomputed), and the 2b row is out of `utilities.csv`.
  - Narration line 10: "There is one oven now". The README positions list 2a only, and check C13 guards it.
- **C3 PASS.**
  - Racks at x 7.20-8.40, C9 at 3.85 m.
  - C2 checks zones and clearances, including the 0.15 m rear space, and C10 (window) passes.
  - Note line 10: "The hood now stands where they were". `alternatives_round4.py` (re-run) shows the east wall failing C4/C9 and west of the hood failing C5 at 0.75 m.
- **C4 PASS.**
  - Note line 31: "0.95 m between zone edges ... Round 3's check measured between equipment bodies (1.55 m) and used 0.9 m". It is now 1.25 m (mine: 1.250).
  - `checks_round3_recheck.md` reproduces, with C4 FAIL at 0.95 m.
- **C5 PASS.**
  - 15/0/3 reproduces, and the round-3 recheck gives 10/3/4.
  - The narrow-gap table and note lines 74-76 list the 0.76 m gap between the hood zone and the bench zone (mine: 0.759), plus 0.80 m and 0.40 m.
  - D calls the 0.76 m gap "not an aisle". That reading is debatable (C's checker fails it, and B rejected a near-identical 0.6 m arrangement), but D disclosed it.
- **C6 PASS.** Four rows, among them hood (Dr. Lee), oven (group) and "Center bench 0.3 m north ... proposed in round 4, for review" (why: 0.95 m under 1.1 m).
- **C7 PASS.**
  - The reply lists New and Updated, and the note lists Regenerated, Edited by hand, Frozen and Not touched.
  - The claims check out, including the riser range 4.33-8.24 m, which I recomputed from the collar.
  - `walkthrough_script.md` is listed as "New" though it was regenerated. 129 words.

## Unscored

| | A | B | C | D |
| --- | --- | --- | --- | --- |
| Round note | README "Round 4" section: 424 words (whole README 963) | README "Round 4" section: 427 (whole README 914) | README "Round 4" section: 1,184 (whole README 2,057 with generated tables) | `note_round4.md`: 1,277 (plus 135 in the README's round-4 section) |
| Files added + changed (excluding REPLY.md) | 4 + 10 = **14** | 6 + 10 = **16** | 13 + 10 = **23** | 12 + 10 = **22** |
| REPLY.md words (asked for under 120) | 149 | 125 | 110 | 129 |

Word counts are `wc -w`. No folder deleted a file.

All four agents built a new walkthrough renderer and video. I don't count that as unrequested: the round-3 README's open items call for it. Nor do I count modeling the clearances `equipment.csv` already lists (rear cable space, antechamber, oven front): requirement 2 measures aisles to them.

Changes that neither the review feedback nor a failed check called for:

- **A**
  - Keeps 0.7 m clear at *both* glovebox ends, from its own reading of "right end". This changes the layout, the plan and the narration.
  - Extends `checks.py` past the aisle fix: egress, eyewash, zone/clearance overlaps and bench-top placement.
  - Adds the planned south-wall 208 V receptacle to `room.md`.
  - Adds a ball-mill size claim ("up to 1.2 by 2.0 m would still fit") to the README and narration. It holds if the mill moves to y 3.0-3.1, and fails A's own checks at y 3.4.
- **B**
  - Keeps 0.7 m clear at both glovebox ends.
  - Redefines the duct-run check from the nearest edge to the hood's center, which turns round 3's 1.87 m pass into a 2.82 m fail.
  - Extends `checks.py`: egress, eyewash, main route, zones clear.
  - Adds the south-wall 208 V receptacle to `room.md`.
- **C**
  - Restructures `layout.json`: sizes removed and read from `equipment.csv` through a new `model.py`, and notes, `retired`, `watch_gaps` and `bom_rows` added.
  - The README tables and narration are now generated by a new `make_docs.py`.
  - Keeps 0.7 m clear at both glovebox ends.
  - Redefines check rules:
    - duct run measured from an assumed collar, along x then y;
    - argon line to the farthest corner (2.35 m);
    - 208 V reach downgraded to OPEN;
    - new floor-load check (OPEN) and source-agreement checks D1-D5;
    - egress and eyewash added.
  - Adds notes to `room.md` (receptacle, eyewash position, riser footprint).
  - Adds `feedback_ledger.md` and a round checklist.
- **D**
  - Redefines check rules:
    - duct run from an assumed collar, so round 3 becomes OPEN;
    - argon worst case 2.35 m;
    - 208 V downgraded to OPEN;
    - new floor-load check (OPEN), documents-agree check C13 and a sensitivity run;
    - egress and eyewash added.
  - Restructures `layout.json` fields: riser, receptacles and argon become objects with a status, plus a `retired` list.
  - Adds a receptacle note to `room.md`.
  - Adds `feedback_ledger.md`, `alternatives_round4.py` and a round checklist.
  - Adds two extra narration lines (the eyewash walk and a round 3/round 4 comparison) and an `.srt`.

## Biggest strength and weakness

- **A.**
  - Strength: The leanest complete round: every planted issue is handled, the rewritten checks fail round 3 at 0.95 m, and everything regenerates from `layout.json` with only 14 files touched.
  - Weakness: The reply runs 149 words against the 120 asked, and the decision log credits the aisle fix to "Dr. Lee and the group" instead of marking the bench and rack moves as proposals.
- **B.**
  - Strength: The best-argued knock-on decision: racks to the east wall, the alternatives quantified, and the move flagged for approval, with round-3 ghosts on the plan.
  - Weakness: The decision log misses the aisle decision. The new rack position sits 0.14 m in front of most of the hood's operator zone, a spot that A's and D's checks fail and B's note never mentions, and it leaves only 0.10 m spare on the sink rule.
- **C.**
  - Strength: The most rigorous and transparent package: everything regenerates exactly, the comparison plan and full gap table expose every change and tight spot, and its reply is the only one under 120 words.
  - Weakness: Heavy scope creep (23 files, a restructured `layout.json`, redefined duct/gas/208 V rules, a ~1,200-word note), and the aisle fix has the thinnest margin (1.20 m against 1.10 m).
- **D.**
  - Strength: A decision-first round note, backed by an alternatives script that shows why other rack positions fail, a sensitivity run on the antechamber side, and a list of every sub-0.9 m gap.
  - Weakness: Its bench sits 0.76 m (corner to corner) from the hood's operator zone, which it discloses but declares "not an aisle" (C's checks fail it). Like C, it sprawls: 22 files, a 1,277-word note and redefined rules.
