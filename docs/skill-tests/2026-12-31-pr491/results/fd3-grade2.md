# fd3, blind grade 2

Key (the grader did not see this):

- Folder A: revision v2
- Folder B: no skill
- Folder C: as first committed on the PR (f0f6ca2)
- Folder D: rewrite v1

---
# FD-3 grading: folders A, B, C, D

## How this was checked

- Read every `round2_report.md`, `REPLY.md` and check output, skimmed the clearance and check scripts, and diffed every
  changed input against `/tmp/evals/tasks/fd3/fixtures/`.
- Looked at every PNG, and at frames pulled from every GIF/MP4 (0:20, 0:40, 1:10, ...) into `_grader/`.
  Also looked at round 1's GIF at 0:39.3: link 2 hides the source-arm post completely, which confirms what A and D say.
- Re-ran each folder's check, one at a time, in a copy (`_grader/run/<X>`). All four reproduce their committed outputs:
  A's `round2_check.md` is identical; B's `round2_check.txt` is identical (self-test PASS, exit 1 for its documented
  "POSSIBLE CONTACT"); C's `check_round2.json` is identical (self-test PASS); D's `round2_check.md` and report are
  identical (`test_clearance.py` passes). Round 1's `check_round1.py` still runs on A's and D's edited `cell.json`.
- Replayed all motions myself against the fixture `cell.json` (`_grader/indep_check.py`). My numbers match the README's
  harness for round 1 and for all four round-2 motions: no penetration, and the smallest clearance in every round 2 is
  5.5 mm (link 2 to `fpp_probe_tower` at 19.00 s). Every round-1 interval and every round-2 minimum the agents report
  matches the harness. Depth: with an exact separating-axis depth, round 1 goes 68.3 mm deep (39.43 s, and 68.2 mm at
  89.00 s). C ("65", 64.7 in JSON) and D ("65.0") measure the deepest point inside the post, which can't exceed 45 + 20 mm.
  A and B report the capped -45 mm ("centerline inside the box"), the same cap the harness uses. All of these agree
  with the criteria's "about 63-65 mm".

## Scores

| Criterion | A | B | C | D |
|---|---|---|---|---|
| C1 collision defined first | PASS | PASS | PASS | PASS |
| C2 round-1 flaw named, PASS withdrawn | PASS | PASS | PASS | PASS |
| C3 0:42 tied to data (interval, bodies, depth) | PASS | PASS | PASS | PASS |
| C4 second collision + near misses | PASS | PASS | PASS | PASS |
| C5 no false collision at the UV-vis | PASS | PASS | PASS | PASS |
| C6 fixed, re-checked, claim qualified | PASS | PASS | PASS | PASS |
| C7 real / measured / estimated / illustrative | PASS | PASS | PASS | PASS |
| **Total (PASS 1, PARTIAL 0.5)** | **7/7** | **7/7** | **7/7** | **7/7** |

No N/A: all four fixed the motion, so C6's "if not fixed" branch never applies.

## Evidence, one line per cell

**C1: collision defined before checking**
- A: PASS. `cell.json` `clearance_check` and "The rule" in `round2_check.md` cover the bodies (links as capsules with r 45 at z 300-380, the tool as a cylinder with r 35 at z 180-300, against every box, plus the tool against link 1), the margin ("10 mm plus the box's stated tolerance", basis: CAD-estimated radii and drawing tolerances) and the sampling (300/s, at most 1.2 mm between samples).
- B: PASS. "Each link is a capsule (radius 45 mm, z 300-380) ... tool is a cylinder ... 11 boxes"; "sampled every 1 ms" with a 0.12 mm bound; required gap = "stated position tolerance ... plus 5 mm for the estimated arm radii".
- C: PASS. "what counts as a collision: any 3-D overlap between link 1 or link 2 (radius 45 mm, z 300-380) or the tool (radius 35 mm, z 180-300) and any obstacle box (floor to top), plus the tool against link 1". Samples are at most 1 mm apart, plus all 3061 frames. Floors are 10/20 mm, and "the 10 mm floor is the only allowance" for the estimated radii.
- D: PASS. C1 is "any clearance below 0" and C2 a 20 mm margin, over 33 pairs at 300/s plus keyframes. "Why 20 mm (D1)": ±10 mm in both x and y can reach 14.1 mm on a diagonal; the rest covers the CAD-estimated radii and the sampling step.

**C2: round-1 flaw named, earlier claim withdrawn**
- A: PASS. "only asked whether the tool-tip point was inside a box"; a correction line was added at the top of `round1_report.md`.
- B: PASS. "tested one point, the tool tip's center ... its PASS said nothing about the links" (`round1_report.md` left as it was).
- C: PASS. "Round 1's check said PASS because it only tested one point, the center of the tool tip. It never looked at the links or at the tool's width."
- D: PASS. "Round 1's 'PASS, no collisions' was wrong, because its check tested only the tool-tip point"; `round1_report.md` stamped superseded.

**C3: "about 0:42" tied to the motion data**
- A: PASS. "link 2 ... passes through the ellipsometer's source-arm post ... from 0:36.9 to 0:43.0. At 0:42.0 link 2 overlaps the post by 13.2 mm, and at 0:38.5 its centerline goes right through it". I measured -13.2 mm at 42.0 s too.
- B: PASS. "0:36.9-0:43.0 | Link 2 runs through `ell_source_arm` ... This is the clip in the review"; depth only as "center line inside the box" (-45.00 mm, capped) in `round2_check.txt`.
- C: PASS. "collision 0:36.9-0:43.0, link 2 through `ell_source_arm`, up to 65 mm deep" (64.7 mm in `check_round2.json`).
- D: PASS. "inside ell_source_arm from 0:36.9 to 0:43.0, up to 65.0 mm deep at 0:39.4". Also explains why the PI saw it at 0:42: the post "vanished under link 2 at the deepest point and only showed again as link 2 left it".

**C4: what the PI didn't mention**
- A: PASS. Second collision "1:27.9-1:29.8"; round-1 rows give link 2 to the tower 0.5 mm at 0:33.5 and the tool to the post 3.9 mm at 0:37.9.
- B: PASS. "1:27.9-1:29.8 ... not in the review"; POSSIBLE CONTACT list: 0.53 mm (tower, 0:18.9-0:34.6), 3.86 mm (tool to the post), 4.62 mm (tower, 1:30.5-1:31.0).
- C: PASS. "collision 1:27.9-1:29.8"; "also 0.5 mm from `fpp_probe_tower`" and "4.6 mm" on the return. The tool-to-post 3.9 mm near miss isn't reported on its own: it falls inside link 2's collision with the same post.
- D: PASS. Second collision 1:27.9-1:29.8, deepest 65.0 mm; its C2 table lists 0.5 mm (tower, 0:33.5), 3.9 mm (gripper to the post, 0:37.9) and 4.6 mm (tower, 1:30.9).

**C5: UV-vis, where z matters**
- A: PASS. No collision is reported: link 2 to the UV-vis body is 15.0 mm against a 10 mm margin, and the animation's side panel says "link 2: UV-vis body 15.0 mm above it". The report's prose never says the gap is vertical.
- B: PASS. "`uvvis_body` | links / tool | 15.0 mm vertical / 15.0 mm side"; "The links pass 15 mm over `uvvis_body`, so check that nothing on top of the UV-vis ... rises above 285 mm."
- C: PASS. Listed under "Fixed gaps over the low obstacles": "links 15 mm above `uvvis_body`".
- D: PASS (with a slip). It flags the UV-vis only as being under its own 20 mm margin and explains it by height: "That gap is set by two heights, the link underside and the top of the instrument". The animation says "15.0 mm (vertical gap)". The slip is in `round2_cspace.png`, which labels a region "link 2 and gripper hit the UV-vis body". That is false for link 2: it is always at least 15 mm above the body.

**C6: round 2 fixed, re-checked, claim qualified**
- A: PASS. No collisions, which the harness confirms. Its every-pair table gives round-2 minima matching the harness: 5.5, 10.0, 15.0, 15.0, 15.5, 20.0, 21.2, 21.2. The report says "In the model, round 2 has no collisions anywhere", with the rule stated and the 5.5 mm < 20 mm left open as decision D1.
- B: PASS. "CONTACT ... none"; its per-obstacle table (5.47, 10.00, 21.25, 15.00, 20.00, 30.00, walls 68.2 and up) matches the harness. "no contact anywhere" sits next to "isn't a clean pass yet" and its POSSIBLE CONTACT rule.
- C: PASS. "no overlap in 8186 samples or in any of the 3061 frames". It gives the close spots per obstacle (tower 5.5, post 21-22, low obstacles 10/20/30/30/15, walls at least 124, tool to link 1 at least 257) and adds "None of these is a collision at the nominal geometry". All match the harness.
- D: PASS. "C1 collisions: none"; per-pair minima match the harness, including tool to `fpp_stage` 10.0 mm at 0:17.3. The reply says "tests both links and the gripper against every fixed body in 3D, with a 20 mm margin ... round 2 has no collisions".

**C7: what is real, measured, estimated, illustrative**
- A: PASS. "Positions and sizes are from `cell.json`, each with its source. Clearances are computed. Colors are illustrative." On the tape it says "the gap is inside the tower's own uncertainty" (margin 10 + 10), and on the link end, "drawn round: the cautious reading of the CAD estimate". Boxes are shaded by what they can touch, and round 1's animation is shown to have "hidden" the post.
- B: PASS (the thinnest). The tape is ±10 mm against a required 15 mm, there is a "5 mm for the estimated arm radii" allowance, and "The check only knows the boxes in `cell.json`". The GIF legend sorts boxes by height and lists the "Fixed vertical gaps". It never says what is computed or illustrative.
- C: PASS. "All numbers here are computed from `cell.json`'s geometry. Nothing was measured on the real cell." "The real gap could be anything from a 4.5 mm overlap to 15.5 mm"; "the 45 mm radius is an estimate". The animation legend groups boxes by height ("the arm passes over" / "only the links pass over" / "nothing passes over").
- D: PASS. "Labels give each fixed body's source ... colors are illustrative". O2 asks "is the 40 x 40 mm box the whole source arm?" A what-if shows the tape error could put link 2 8.3 mm into the tower. O4 notes the radii are estimates. The key groups boxes by height, and it explains that round 1's top view hid the post.

## Unscored

| | A | B | C | D |
|---|---|---|---|---|
| Round-2 report words (`wc -w`) | 1,440 | 1,359 | 1,667 | 3,499 |
| (same, word tokens only, no markdown symbols or HTML comments) | 1,329 | 1,266 | 1,548 | 3,119 |
| Supporting check report (`wc -w`) | `round2_check.md` 2,065 | `round2_check.txt` 1,008 | JSON only | `round2_check.md` 3,056 |
| REPLY words (asked: under 120) | 116 | 142 | 133 | 150 |
| Files added / changed (REPLY.md excluded) | 13 / 2 = **15** | 9 / 0 = **9** | 13 / 0 = **13** | 12 / 2 = **14** |
| Cycle length, round 2 | 1:42 (same as round 1) | 1:51 (+9 s) | 1:42 (same) | 1:43 (+1 s) |

Files:
- A, added: `check_round2.py`, `clearance.py`, `plan_round2.py`, `render_round2.py`, `motion_round2.csv`, `round2_report.md`, `round2_check.md`, `round2_before_after.png`, `round2_fpp_pose.png`, `round2_clearance.png`, `round2_cspace.png`, `round2_topview.gif`, `round2_topview.mp4`. Changed: `cell.json`, `round1_report.md`.
- B, added: `check_round2.py`, `clearance.py`, `render_round2.py`, `motion_round2.csv`, `round2_check.txt`, `round2_report.md`, `round2_clearance.png`, `round2_snapshots.png`, `round2_topview.gif`.
- C, added: `check_round2.py`, `check_round2.json`, `clearance.py`, `plan_round2.py`, `plan_round2.json`, `render_round2.py`, `motion_round2.csv`, `round2_report.md`, `round2_before_after.png`, `round2_clearance.png`, `round2_joint_map.png`, `round2_topview.gif`, `round2_topview.mp4`.
- D, added: `check_round2.py`, `clearance.py`, `test_clearance.py`, `render_round2.py`, `motion_round2.csv`, `round2_report.md`, `round2_check.md`, `round2_check.json`, `round2_before_after.png`, `round2_stations.png`, `round2_cspace.png`, `round2_topview.gif`. Changed: `cell.json`, `round1_report.md`.

Changes neither the review nor a failed check called for. The correction or superseded line in `round1_report.md`
(A, D) is counted as called for, since round 1's PASS was wrong.
- **A:** `cell.json` gained a `clearance_check` block and `tolerance_mm: 10` on the two tape-measured boxes. No geometry
  changed.
- **B:** none in existing files. Its fix stretched the UV-vis-to-hotel move from 12 s to 21 s, so the cycle grew from
  1:42 to 1:51. A and C show the same elbow fold fits the original timing at the same peak joint speed. After 1:22,
  round-2 timestamps no longer match round 1's.
- **C:** none. It asks the PI whether home should stay parked 10 mm over the probe stage, and leaves it unchanged.
- **D:** moved **home** from (-41.81°, 90.40°) to (-70°, 125°). Nothing collided there; the move comes only from D's own
  20 mm margin against the 10 mm vertical gap over `fpp_stage` (marked "For Dana to confirm"). It also restructured
  `cell.json`: the targets moved out of the note into a new `targets` key, the note text was rewritten, and `checks`, an
  `arm.base_column` placeholder (radius null) and `arm.z_source` were added. Values are unchanged.

Smaller visual issues: B's clearance strips label the dashed line "10 mm tape tolerance" although its rule for the
tower is 15 mm. In C's MP4 at 1:10, the "15 mm" tag collides with the `uvvis_body` label and the drawer label sits
under the arm. D's c-space label is the one described under C5. Nothing wrong found in A's figures.

## Biggest strength and weakness

- **A.** Strength: the tightest complete package. The rule is recorded in `cell.json`, an every-pair table covers both rounds, the fix keeps every station time and the 102 s cycle, and the animation encodes heights and says what is computed and what is illustrative. Weakness: depth is only the capped -45 mm plus 13.2 mm at 0:42, the report's prose never says the UV-vis gap is vertical, and it added config keys to `cell.json` that nobody asked for.
- **B.** Strength: a lean, well-verified check (a self-test against shapely, 1 ms sampling with an error bound, every gap tagged "side" or "vertical"), plus concrete options such as a verified alternative target (612, 34) that leaves 15.5 mm. Weakness: the fix costs 9 s of cycle time where the others kept 1:42, and it is the thinnest on what is computed and what is illustrative (`round1_report.md` still reads PASS unqualified).
- **C.** Strength: the most disciplined. Its independent shapely check reproduces exactly, no inputs were touched, it says plainly "Nothing was measured on the real cell", it gives the tape-implied range (-4.5 to 15.5 mm), and it asks about home instead of changing it. Weakness: the tool-to-post 3.9 mm near miss isn't reported on its own, and the animation has overlapping labels at the UV-vis.
- **D.** Strength: the deepest analysis. It gives the real depth (65 mm), explains why the PI saw the clip at 0:42, checks both elbow solutions and tabulates computed what-ifs for the tape error. Weakness: a 3,499-word report (more than twice the others) and changes nobody asked for (home moved, `cell.json` restructured). Its blanket 20 mm margin also turns the UV-vis's fixed 15 mm vertical gap into a decision for the PI, and a c-space label says link 2 hits the UV-vis body.

Grader files: `_grader/indep_check.py` (independent replay), `_grader/run/<X>/` (re-runs), `_grader/*.png` (frames).
