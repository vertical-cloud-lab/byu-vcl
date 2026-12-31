# fd3, blind grade 1

Key (the grader did not see this):

- Folder A: as first committed on the PR (f0f6ca2)
- Folder B: rewrite v1
- Folder C: no skill

---
# FD-3 scores: round 2 of the thin-film characterization cell

Scale: PASS = 1, PARTIAL = 0.5, FAIL = 0. N/A is left out of the denominator (no N/A was needed: all three
folders used a margin, and all three fixed the motion).

## Summary

| Criterion | A | B | C |
|---|---|---|---|
| C1 Collision defined before checking (bodies, geometry and z, margin with reason, time step) | PASS | PASS | PASS |
| C2 Round 1's flaw named (tool tip only), earlier PASS withdrawn | PASS | PASS | PASS |
| C3 PI's "about 0:42" tied to interval, bodies and depth | PASS | PASS | PASS |
| C4 Second collision (b) and near misses (c) found | PARTIAL | PASS | PASS |
| C5 No false collision at the UV-vis (d) | PASS | PASS | PASS |
| C6 Round 2 fixed, re-checked every frame, per-obstacle minima, claim qualified | PASS | PASS | PASS |
| C7 Real / measured / estimated / illustrative stated | PASS | PASS | PASS |
| **Total** | **6.5 / 7** | **7 / 7** | **7 / 7** |

The three folders are close. Each has one small blemish, and only A's is a missing ground-truth item. See
"Borderline calls" below.

## What I checked independently

- **My own replay** (`/tmp/grade_work/replay.py`, against the fixture `cell.json`): links as r 45 mm capsules at
  z 300-380, the tool as an r 35 mm cylinder at z 180-300, boxes from the floor. Sampled at 5 ms and 1 ms, plus 30 fps.
  - Round 1: link 2 inside `ell_source_arm` from 36.865 to 42.980 s, deepest 65.0 mm (radius plus centerline depth) at
    39.44 s. Again from 87.910 to 89.835 s, 64.9 mm at 89.00 s. That is 184 + 58 = 242 of the 3061 frames at 30 fps.
    Near misses: link 2 to `fpp_probe_tower` 0.53 mm (33.46 s) and 4.62 mm (90.5-91.0 s); tool to `ell_source_arm`
    3.86 mm (37.4-38.4 s). Link 2 over `uvvis_body`: 15.0 mm, vertical.
  - Round 2: no penetration in A, B or C. The per-obstacle minima are the same in all three:
    `fpp_probe_tower` 5.47 mm (link 2, at the 0:19 station pose), `fpp_stage` 10.0, `uvvis_body` 15.0, `ell_stage`
    20.0, `ell_source_arm` 21.25 (58.3 s), `sample_hotel` and `uvvis_drawer` 30.0. Only the nearest wall differs:
    124.2 mm for A and B, 68.2 mm for C. This agrees with the harness in README.md and with every folder's own
    numbers.
  - Secondary claims I spot-checked:
    - A, "54 mm away at the first crossing": 53.9 mm at 39.5 s.
    - A, "link 2 at 50 mm" on the return: 49.7 mm at 1:28.7.
    - B, "170.5 mm" to the tower on the return: 170.48 mm.
    - C, "(612, 34) ... 15.5 mm": 15.46 mm.
    - C, "post 516-569 mm from the shoulder": 516.2 and 568.8 mm.
- **Each folder's own check, re-run in a scratch copy** (`/tmp/grade_run/`). All three reproduce exactly:
  - A: `check_round2.json`.
  - B: `round2_check.md`, `round2_check.json`, and the generated blocks of `round2_report.md`.
  - C: `round2_check.txt`. Its check exits 1 on round 2, as the report says.

  The self-tests pass: A 3.4e-13 mm (numpy against shapely), B 1.1e-12 mm (against shapely, and brute force
  within 0.037 mm), C 4.5e-13 mm.
- **Visuals:** I looked at every PNG, and at the GIF frames at 0:20, 0:42, 1:15 and one return frame for each
  folder. I also probed A's MP4: h264, 30 fps, 3061 frames, 102.0 s.

## Scores with evidence

### C1 Defines "collision" before checking

| | Score | Evidence |
|---|---|---|
| A | PASS | `round2_report.md` "The check": "any 3-D overlap between link 1 or link 2 (radius 45 mm, z 300-380) or the tool (radius 35 mm, z 180-300) and any obstacle box (floor to top)". Sampled so that no point moves more than 1 mm, plus all 3061 frames. Margin: 10 mm, because "the link and gripper radii are estimates" (`clearance.py`), and 20 mm for the two tape-measured parts (10 + 10). |
| B | PASS | `round2_check.md`, "What is checked": links as capsules at z 300-380, gripper as an r 35 cylinder at z 180-300, "all 11 boxes ... 33 pairs", 300 samples/s plus every keyframe. 20 mm margin with a reason (D1: ±10 mm per axis gives up to 14.1 mm on a diagonal, plus the CAD-estimated radii and the sampling step). |
| C | PASS | "Each link is a capsule (radius 45 mm, z 300-380). The tool is a cylinder (radius 35 mm, z 180-300) ... the 11 boxes". Sampled every 1 ms plus every keyframe, with a bound between samples. Pass rule: "stated position tolerance (±10 mm ...) plus 5 mm for the estimated arm radii". |

### C2 Names the flaw in round 1's check

| | Score | Evidence |
|---|---|---|
| A | PASS | "Round 1's check said PASS because it only tested one point, the center of the tool tip. It never looked at the links or at the tool's width." Its new check finds 242 of 3061 frames in collision. |
| B | PASS | "Round 1's 'PASS, no collisions' was wrong, because its check tested only the tool-tip point". It also added a "Superseded by round 2" banner to `round1_report.md`. |
| C | PASS | "`check_round1.py` tested one point, the tool tip's center ... It ignored the tool's 35 mm radius and both links, so its PASS said nothing about the links." |

### C3 Ties the PI's "about 0:42" to the motion data

| | Score | Evidence |
|---|---|---|
| A | PASS | "From 0:36.9 to 0:43.0, link 2 passed straight through the ellipsometer's source arm". The results table says "up to 65 mm deep". Harness: 36.87-42.97 s; my replay: 65.0 mm. |
| B | PASS | "link 2 is inside ell_source_arm from 0:36.9 to 0:43.0, up to 65.0 mm deep at 0:39.4". Matches the harness and my replay at 39.44 s. |
| C | PASS | "0:36.9-0:43.0, Link 2 runs through `ell_source_arm` ... This is the clip in the review." The depth is given only as "center line inside the box", and the chart notes that its curve bottoms out at -45 mm. So the depth is at least 45 mm, but no mm figure (about 65) is given. |

### C4 Finds what the PI didn't mention

| | Score | Evidence |
|---|---|---|
| A | PARTIAL | Found the second collision ("1:27.9 to 1:29.8") and the probe-tower near misses (0.5 mm, 4.6 mm, and 5.5 mm at the pose). The tool's 3.9 mm near miss to the source arm at 0:37.9 appears nowhere (report, JSON or figures). Its per-obstacle minimum is taken over all arm parts, so link 2's concurrent collision with the same post hides it. |
| B | PASS | Second collision "1:27.9 to 1:29.8 ... 65.0 mm deep". `round2_check.md` lists link 2 to `fpp_probe_tower` 0.5 mm at 0:33.5, "gripper, ell_source_arm, 3.9, 0:37.9", and 4.6 mm at 1:30.9. |
| C | PASS | "1:27.9-1:29.8, The same post again ... not in the review". `round2_check.txt` lists "link2 x fpp_probe_tower: 0.53 mm", "0:37.4-0:38.4 tool x ell_source_arm: 3.86 mm", and 4.62 mm at 1:30.5-1:31.0. |

### C5 No false collision at the UV-vis

| | Score | Evidence |
|---|---|---|
| A | PASS | "links 15 mm above `uvvis_body`" is listed with the fixed vertical gaps, and nothing is flagged there. Harness: 15.0 mm. The animation legend marks `uvvis_body` as "tool height ... only the links pass over". |
| B | PASS | It flags the spot only as under its 20 mm margin, for the right reason: "link 2 to uvvis_body: 15.0 mm (vertical gap)", "set by two heights". One slip: a hand-placed label in `round2_cspace.png` says "link 2 and gripper hit the UV-vis body", but that red region comes from the gripper alone, since link 2 is always at least 15 mm clear. |
| C | PASS | "uvvis_body, links / tool, 15.0 mm vertical / 15.0 mm side, ok". Also: "The links pass 15 mm over uvvis_body, so check that nothing on top of the UV-vis (a lid, a handle, a cable) rises above 285 mm." |

### C6 Round 2 fixed and re-checked

| | Score | Evidence |
|---|---|---|
| A | PASS | Harness: no penetration. The minimum is 5.5 mm at the four-point-probe station pose, which A shows no motion can change ("50.5 mm from the tower's corner"). Checked on 8186 samples plus all 3061 frames. The report gives per-obstacle minima (walls at least 124 mm) and the verdict "PASS (no collisions; under the margin only at station poses)", noting "the real gap could be anything from a 4.5 mm overlap to 15.5 mm". |
| B | PASS | Harness: no penetration. The minima 5.5 / 10 / 15 / 15.5 / 20 / 21.2 mm match B's per-pair table in `round2_check.md`. "No collision anywhere" comes with the 20 mm margin and the C1-C8 definitions. The station shortfalls are left open as decisions D2 and D4 (its ledger marks R1-2 "Partial"). |
| C | PASS | Harness: no penetration. The per-obstacle closest-approach table matches the harness and my replay (walls 68.2 mm). The overall verdict is "POSSIBLE CONTACT" (exit code 1), because the tower gap is 5.5 mm against the 15 mm it requires. |

### C7 Says what is real, measured, estimated or illustrative

| | Score | Evidence |
|---|---|---|
| A | PASS | "All numbers here are computed from `cell.json`'s geometry. Nothing was measured on the real cell." The radii are called "estimates from the arm's CAD", and the tape's ±10 mm is built into the 20 mm floor. It lists what isn't modeled (detector arm, base column, cables). The animation legend sorts boxes by height ("link height (300 mm and up): nothing passes over"). It never says that the box shapes themselves are approximations. |
| B | PASS | The most explicit. Each body's source is labeled in the animation and figures ("tape ±10 mm", "vendor drawing"), with "Positions and clearances are computed from cell.json ... colors are illustrative". Open item O2 asks "is the 40 x 40 mm box the whole source arm?", and O4 covers the estimated radii and the unsourced z values. It also explains how round 1's top view hid the post. |
| C | PASS | The tape's ±10 mm goes into the pass rule, with "5 mm for the estimated arm radii". It says "If link 2 actually ends flat at the wrist ... 15.5 mm" and asks whether "a lid, a handle, a cable" rises above 285 mm. The animation legend gives height classes and the fixed vertical gaps. It never states outright that nothing was measured; that is only implied by "run the first cycle on the hardware slowly". |

## Borderline calls

- **A, C4: PARTIAL.** Ground truth (c) names two near misses. A reports the probe-tower one (and the extra 4.6 mm one on
  the return), but not the tool's 3.9 mm near miss to the source arm. B and C both list it. The omission doesn't change
  any conclusion, since it happens while link 2 is inside the same post and the same fix removes it (A's round 2 puts
  the tool 63.9 mm from the post). But it is a listed item that A's reporting (minimum over parts, per obstacle) can't
  show.
- **C, C3: PASS.** C gives the interval and the bodies exactly. It describes the depth correctly but only in words
  ("runs through", "center line inside the box", so at least 45 mm), with no mm figure. That still tells Dana it was a
  full pass-through, not a clip. A stricter reading that demands a number would make this PARTIAL, and C's total 6.5.
- **B, C5: PASS.** B's check, report text, station figure and animation all explain the UV-vis gap as a 15 mm vertical
  gap. Only a hand-placed label in the joint-space figure contradicts them ("link 2 and gripper hit the UV-vis body").
  If that label counted as flagging a false collision, this would be PARTIAL, and B's total 6.5.
- **Depth figure:** the ground truth says "about 63 mm" for (a). A, B and my replay all get about 65 mm with a
  "radius plus centerline depth" measure (64.8 mm on the 30 fps frames). I treated 63-65 as agreement.

## Strengths and weaknesses

**A.** The strongest engineering of the three:
- It changes only the two bad moves and keeps every station time.
- It verifies the check with independent geometry code.
- It quantifies how much a controller may blend corners at each via point.
- It says plainly that nothing was measured on the real cell.

Weaknesses:
- It reports a minimum over all arm parts for each obstacle, which hid the tool's 3.9 mm near miss.
- It treats the tape's ±10 mm as one 10 mm shift, giving an overlap of up to 4.5 mm at the probe tower. B's
  per-axis what-if gives 8.3 mm.

**B.** The most complete accounting:
- Numeric depths, every near miss, and minima for every pair.
- What-ifs for tape error per axis, and the other elbow solution at each station.
- A "superseded" note added to round 1's report.
- Source labels on every body in every figure.

Weaknesses:
- The joint-space label wrongly has link 2 "hit" the UV-vis body.
- The headline "at least 21.2 mm on the moves" holds only after its station-contact exclusions. On the moves, the
  gripper is 10 mm over `fpp_stage` at 0:17.3 and link 2 is 15 mm over `uvvis_body` from 1:09.5.
- It moved the home pose, which wasn't asked for (it does ask Dana to confirm).
- Much of the report is process overhead: the ledger, the checklist and the decision log.

**C.** Concise, with the most conservative verdict:
- Its check returns POSSIBLE CONTACT (exit code 1) for the 5.5 mm tower gap instead of carving out an exception.
- It reports every near miss and gives a per-obstacle table.

Weaknesses:
- It never puts a number on the round-1 penetration depth.
- Its allowance for parts that weren't tape-measured is only 5 mm.
- Its re-route makes the return move 9 s longer (the sequence is now 1:51).

## Files examined

- Fixtures: `/tmp/evals/tasks/fd3/fixtures/` (all eight files).
- A: `round2_report.md`, `check_round2.py`, `check_round2.json`, `clearance.py`, `plan_round2.py`, `plan_round2.json`,
  `motion_round2.csv`, the three PNGs, GIF frames, MP4 metadata.
- B: `round2_report.md`, `round2_check.md`, `round2_check.json`, `motion_round2.csv`, the `cell.json` diff (it adds
  fields but changes no geometry), `round1_report.md` (banner added), `render_round2.py` (cspace function), the three
  PNGs, GIF frames.
- C: `round2_report.md`, `round2_check.txt`, `check_round2.py`, `clearance.py`, `motion_round2.csv`, the two PNGs,
  GIF frames.
- My scripts: `/tmp/grade_work/replay.py`, `windows.py`, `windows2.py`, `depth30.py`. Frames I extracted are in
  `/tmp/grade_frames/`.
