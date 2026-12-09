# Round 21, render run V2: the ICP-MS station and the BN coating station on the floor, four clips (#516, 2026-12-05)

Sterling on #516 (2026-12-05), V2 of the integration plan on PR 318:

1. "Give the ICP-MS station and the BN coating hood a place on the lab floor (`ICPMS_ON_FLOOR` is False, and the safety
   README says neither is on the floor plan). Re-render the ICP-MS clip (round 15's frames) and the scale-up (round
   16's) there, with the safety props. Render the two corrosion clips." Not the whole-lab jobs or round 19's eleven.
2. The collision and prop audits for every clip rendered, with the counts.
3. Each clip unlisted on YouTube, the encoded file in a Hugging Face dataset under the lab's account, its path and
   sha256 in the clip's JSON.
4. The README's render table and `out/youtube.json`; the list of whole-lab jobs whose picture the changes affect.

Branch `claude/issue-516-20261205-2200`, from `claude/issue-303-20261103-1736` at `b9d49e4`; PR #520 into that branch.

## 1. The two stations on the floor

### The ICP-MS station: against the east wall north of exit E

`icpms.FLOOR`: the station in rack E's **bays 2 and 3**, which are opened for it as the exits' bays are
(`point_of_use_batch.RACK_OPEN`). It faces west, with the hood at the north end and the 180 L dewar at the south end by
the aisle. Its MiR250 turns on a pivot spot at the aisle's east end (11631, -3150) and backs in along x 11631, heading
south, to its two stops: in front of the hood's open half (y 278.5) and in front of the SPS 4 (y -641.5). One target
post stands beyond the docked unit's back end at the hood (11800, 1000), with its own tag (40, past every dock's).
Backing in is the clip's own motion, so the arm's moves carry over unchanged.

Why here and not elsewhere:

- **Round 14's spot,** the south row's east end facing north, is the Meltio cell's forklift strip, and it covers the
  wire EDM's pivot spot (`notes/lab_r15.md`). That is why round 15 left the station off.
- **Bay 0, south of exit E,** was the first plan. I dropped it because the dewar would have sat in a pocket 202 mm from
  the Meltio cell, where nobody can roll a dewar out.

`safety_other.ICPMS_ON_FLOOR` is now `True`. The station's two safety units were placed again by `place_search`, round
it rather than at round 15's suggestion:

| Unit | Was (round 15, at the suggested spot) | Now |
| --- | --- | --- |
| The hood's G1902 shower | (11015, -5750) | (11200, 1200), north-west of the hood across its MiR250's lane, its front to the north, 300 mm or more off the lane and the post |
| The dewar's O2 monitor | (9300, -7500) | (12100, -2450), between the bench's end and the lane, its display to the aisle; the dewar's south side kept free to roll it out |

The G1902 at (11015, -5750) stays, as the floor's east-end unit (`point_of_use.WATER["east end"]`, "here built in any
case"). The hood's is a separate unit now (`point_of_use.WATER["ICP-MS hood"]`, drawn by `safety_other`). The ICP-MS hood
in `point_of_use.HAZARDS` is at (11741, 683). Also new: a wall panel behind the station, and a MiR route zone over its
lane.

### The BN coating station: against the wire EDM's east side

`atom_bn_station.FLOOR` (8489, -10230), turned 90°: the bench and the hood face east, the Nilfisk behind the bench's
south end. The hood spans x 7760 to 8718, 100 mm off the wire EDM and 752 mm south of its pivot spot. The Nilfisk is 46 mm
off the wire EDM and 40 mm off the Meltio cell. MiR 1 works it from `atom_bn`'s two spots (x 9339 and 9619, facing
north), backed in from the north, with no target post: the atomizer cell's MiR works it as it does beside the rePowder.
East of it the Meltio cell's forklift strip stays 3.1 m wide, to rack E's front.

`atom_bn_station.py`'s own clip still draws the station beside the rePowder, on the atomizer's floor. On the lab's floor
that spot is Shuttle 1's and the sieving cell's.

### What moved for them

| Item | Was | Now | Why |
| --- | --- | --- | --- |
| `e-stop, east` (point_of_use) | a post at (11700, -3000) | on the east wall beside exit E, (12900, -3400) | where the ICP-MS MiR250 turns. A post anywhere nearer the aisle's end stands in that MiR's way in, the Meltio strip or the packaging station's B570 clear area |
| `EPO, east` (point_of_use_batch) | (11700, -3000) | beside the e-stop, (12900, -3400) | merged with the e-stop, as before |
| `landing plate, EOS` (point_of_use_batch) | (-8825, -9200) | (-7800, -9350), turned 90° | it stood in front of the EOS's chamber door, where the scale-up clip's lift cart takes the plate out. It is now beside the door, 120 mm clear of the cart's way out and clear of the touchscreen |

### Checks

- **`setup_lab.py fit`:** all four new stops are ok (`out/tray_plan.json`, `stops_ok`). The ICP-MS stops back in 2,508
  and 3,428 mm from the pivot spot; the BN stops 450 mm. The other docks are as committed: `repowder` and `sieve_cell`
  were already CHECK.
- **`safety_other.py`, `point_of_use.py`, `point_of_use_batch.py`:** every placement ok, every hung unit ok. Egress:
  16.5 m to the farthest door, no cell cut off.
- **`mcell_route_check.py`:** the machining cell's MiR250 route is still clear. The moved landing table is now 485 mm
  from it (was 590).
- **Hits found on the way, and fixed:**
  - The O2 monitor hit the fit's one box round the whole station, which also covers the open floor where the monitor
    stands. The station's own three outlines replace that box in `safety_other.obstacles`.
  - The e-stop on its old post was 22 mm from the MiR lane, under the 30 mm margin. It went to the wall.
  - **Opening rack E's bays 2 and 3 re-rolled the rest of the racking.** `warehouse.racking()` draws each bay's
    pallets from one seeded stream: six places a bay, one draw for an empty place and three for a pallet and its box,
    so 6 to 18 draws. An opened bay skipped a fixed 12, so opening two more shifted the stream for every bay after
    them in `RACKS`' order: rack E's bay 4 and all of rack N got other pallets and boxes. The regenerated
    `out/safety_top.png` showed it, far from both stations. A bay opened for the station now makes exactly the draws
    its pallets would have made (`218ca29`), and the racking differs from `b9d49e4` only in rack E's bays 2 and 3
    (12 pallets and 12 boxes gone), checked box by box. The bays opened before V2 keep their 12 draws, since every
    committed render was made that way.
  - **Adding the station's shower and O2 monitor re-shaped the lab's other safety units.** `safety_other.floor_meshes()`
    merges every unit by material for `setup_lab.build` and decimates a merged mesh of more than 20,000 cells as a
    whole. With the station's two units in, `print` and `steel` (already over the line) came out differently, and
    `sign_white` (18,812 cells) went over it to 24,820. So every other unit's signs, labels and posts changed shape
    slightly, all over the lab. The before/after found it: in ch7's Shuttle 2 view and waste's BN frames, a few hundred
    single pixels on signs and posts, none of them at the station. The station's units are now merged on their own,
    as `safety icpms <material>` (`9d5d40a`), and the 27 meshes of the rest are byte-identical to `b9d49e4`'s.
    `safety.py` decimates too, but V2 changes none of its units. `point_of_use`'s meshes aren't decimated, and their
    differences from `b9d49e4` all lie in the ICP-MS corner and at the landing table (checked point by point).

## 2. The clips

| Clip | Frames from | Scene now | Length | Frames checked | Arm frames in collision | Moving-part frames | YouTube (unlisted) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `ot2_corrosion_prep` | round 15 | studio | 26.5 s, 30 fps | 702 | 0 | 3 (as committed) | [-Yu1D7RzNJc](https://www.youtube.com/watch?v=-Yu1D7RzNJc) |
| `cubxl_corrosion` | round 15 | studio | 102.4 s, 30 fps | 2,874 | 0 | 28 (as committed) | [E7Ap22k2g0A](https://www.youtube.com/watch?v=E7Ap22k2g0A) |
| `icpms` | round 15 | a patch of the lab's floor round the station | 115.8 s, 15 fps | 1,579 | 0 | 0 | [60EEvdaVir4](https://www.youtube.com/watch?v=60EEvdaVir4) |
| `scaleup` | round 16 | the south half of the lab | 119.6 s, 15 fps | 1,567 | no UR arm | 153 (round 16's) | [HE3rKBqXDlU](https://www.youtube.com/watch?v=HE3rKBqXDlU) |

Each MP4 is in the private dataset `byu-vcl/vertical-lab-renders` at `r21/v2/<clip>.mp4`. Its sha256, size and the
dataset revision are in the clip's JSON under `published` (`out/clean/<clip>.json`, git-ignored and added with
`-f`). The same are under `../r21/<clip>.mp4` in `out/youtube.json`. [`../r21v2_publish.py`](../r21v2_publish.py) does
both, and refuses titles over YouTube's 100 characters.

- **The corrosion clips' moving-part frames** are the pipettes going into their tips: the OT-2's nozzle (3) and the
  CubXL's pipette shafts (28). They were the same counts in the committed audits.
- **The scale-up's 153** are round 16's 153, pair for pair:
  - the band saw's blade in the brackets as it cuts them free (23 frames);
  - the Meltio's glow and beads on the propeller and on each other (130).

  The first render on the floor had 163. The extra 10 were the cart's top against the EOS's kit board (below).
- **The ICP-MS clip was uploaded three times.** `out/youtube.json` marks the first two superseded. The upload-only
  token can't delete them; `@claude-youtube` (the full-control token, sgbaird only) can.
  - The first render (`plQ4Otim7XE`) had no floor under the station: `icpms.lab_patch` passed pyvista's bounds order
    (x0, x1, y0, y1, z0, z1) to `warehouse._box`, which takes (x0, y0, z0, x1, y1, z1). The floor came out as a box
    with no area, so the white background showed through, and the aisle tape was a box under the floor, out of frame.
  - The second (`Es23IkHoa7Q`, rendered at `73b740a`) had the racking re-rolled (section 1, "Hits found on the way"):
    the box in rack E's bay 4, beside the hood end, is a different height and colour. 846 of its 1,737 frames differ
    from the third's (`60EEvdaVir4`, rendered at `218ca29`), by up to 13 % of a frame, all in that bay.
- **The scale-up was rendered again at `218ca29` as well.** No frame differs from `5ec8065`'s beyond the encoder's
  noise (0.003 % of a frame at most): the re-rolled bays are never in its view. So `HE3rKBqXDlU` stands, and its
  MP4, JSON and audit are left as published.

### The ICP-MS clip on the floor

`icpms.lab_patch` draws the lab's floor round the station out to the east wall, with:

- the racking, with rack E's bays 2 and 3 opened, the east wall's panels and exit E's door;
- the two stops' tape, the target post and the aisle's east end;
- the packaging station on its bench;
- the lab's floor props inside the patch (x 8,000 to 12,900, y -4,600 to the north wall): the station's shower and
  O2 monitor among them;
- the east e-stop and its EPO on the wall by exit E.

Cameras moved for it:

- the opening view higher, over the packaging station's bench;
- the hot block seen from further along the hood, clear of the hood shower's sign.

### The scale-up on the floor

`scaleup.lab_floor` draws the lab's south half in the EOS's frame (SCALEUP_FLOOR=0 for round 16's studio floor):

- the walls south of the aisle, the racking and the aisle tape;
- the south row's other machines with their dock tape and target posts, the chargers, the machining cell and the BN
  coating station;
- the lab's floor props south of the aisle (`lab_props`), with the units that hang on what the scene draws.

The EOS M 400-4 and the Meltio cell stand at the south row's two ends, 18.9 m apart, with the MX-Lab between.

- **The lift cart's way out runs straight back from the chamber door** (`SAW` dx 0, `CART` park (0, -1300)). At round 16's
  dx 1250 it would have parked on the EOS's 680R and swept through its B570 post. At the saw it now stands 442 mm from
  the kit board, 457 mm from the B570, 800 mm from the 680R and 148 mm from the moved landing table.
- **The plate rides in 60 mm over its place, not round 8's 160** (a scale-up-only copy of `r8_scale`'s load path, which
  round 8's own clip keeps). The cart's top carries the plate at that height. On this floor the cart comes to the door
  beside the EOS's kit board, whose 420 mm arm off the B570's post reaches 9.5 mm inside the cart's 900 mm width. In
  the first render, at 160, the top met the board's lower edge (1,120 mm) for 10 frames: the movers audit, 12 mm deep,
  the only collision that round 16's audit didn't have. At 60 the top stays under 1,050 mm, 71 mm below the board. That
  is the convention `mcell_route_check` uses: a prop that starts above a mover's top is not in its way. The
  plate still clears the chamber's sill (930 mm) by 100 mm. The other fix would have been moving the EOS's fire point
  (the post with its B570 and kits, and the 680R) 60 mm west, which five safety documents cite.
- **The cameras:**
  - **The opening shot** is an overhead of the whole row.
  - **Saw to cell:** a step up and over (7a). The direct move would fly through the Instron 68FM-100 and the fume hood.
  - **The cell's camera** sits over its forklift strip, at world (10400, -6300). The first try stood inside the east-end
    G1902, and the frame came out solid grey. The BN coating station now stands in front of the cell door's west
    end, so a forklift can't stand square to the positioner (world x 8670). The door opening's east 1.7 m is clear.

## 3. What this changes in the clips not drawn here

None of the whole-lab jobs was rendered here, as asked. Which of them change, and by how much, was found without
rendering them ([`../r21v2_survey.py`](../r21v2_survey.py), [`../r21v2_abframes.py`](../r21v2_abframes.py); every number
is in [`../out/r21v2_survey.json`](../out/r21v2_survey.json)):

1. **A camera survey** (`r21v2_survey.py JOB`). The job's scene is built and its steps are run at 5 fps with no frame
   drawn (`Scene.snap` does nothing), and every frame's camera is logged. Each camera is tested against three world
   boxes:
   - the ICP-MS corner (x 11000 to 12900, y -3600 to 1800): rack E's opened bays, the station, its stops, post, shower
     and O2 monitor, the east e-stop and EPO, and the e-stop's old post;
   - the BN coating station with MiR 1's two stops (x 7700 to 9950, y -9050 to -6600);
   - the landing table's old and new places.

   It is a frustum test, so an area in view can still be hidden behind something.
2. **A/B at the station views.** At each sub-step's best view of a station, the frame is drawn with the station and
   with its actors hidden (`setup_lab.Floor`'s groups `wh_icpms:`, `wh_bn_station:` and `wh_bnhood:`). The measure is
   the share of pixels above the caption bar that differ by more than 10 in a channel.
3. **Before/after** (`r21v2_abframes.py`), where the A/B was marginal, or where only the landing table was in view
   (it has no group of its own to hide). Every frame with a changed area in view is drawn on `b9d49e4` and on this
   branch, and the two are compared pixel for pixel. This is the definitive test. It also catches what the A/B can't:
   the opened bays, the moved e-stop, the landing table.

| Job | Frames surveyed | ICP-MS corner in view | BN station in view | Landing table in view | A/B, ICP-MS / BN | Before/after | Changes? |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `setup` | 520 | 177 (8.7 %) | 181 (6.4 %) | 229 (6.3 %) | 2.2 % / 1.3 % | | yes, and its caption names the two stations |
| `safety_batch` | 195 | 57 (4.5 %) | 46 (7.8 %) | 49 (5.2 %) | 1.3 % / 1.8 % | | yes; the moved EPO and landing table (both batch items) come into its frames too |
| `svc_cabling` | 109 | 33 (7.1 %) | 33 (6.3 %) | 38 (2.5 %) | 1.2 % / 1.2 % | | yes |
| `workflow` | 472 | 17 (6.1 %) | 19 (3.6 %) | 15 (0.9 %) | 0.8 % / 0.09 % | | yes |
| `ch5` | 1,746 | 79 (48 %) | 505 (100 %) | 0 | 1.5 % / 45 % | | yes: the BN station is a large part of the frame (below) |
| `ch6` | 1,216 | 0 | 10 (35 %) | 0 | - / 31 % | 10 of 10 frames, up to 31 % | yes: the BN hood across the frame's left third in the move from the cut to the mount |
| `ch7` | 1,091 | 0 | 15 (13 %) | 0 | - / 0.07 % | 15 of 15 frames, 0.003-0.012 %, all scattered pixels | only in the text-free copy: the top of the BN station at the bottom edge of the Shuttle 2 view, 3 s (under the caption bar in the captioned copy) |
| `waste` | 461 | 0 | 17 (0.5 %) | 36 (1.5 %) | - / 0.02 % | 53 of 53 frames, up to 0.36 %; 36 with shift-and-scale off | yes: the landing table at its new place, behind the MiR at the top of the opening shot (frames 0-35, 0.12-0.36 %) |
| `finale` | its pan | | | | 1.0-1.5 % / 0.5-1.2 % | | yes, all through the pan |
| `upkeep` | 511 | 20 (1.1 %) | 0 | 0 | 0 / - | 0 of 20 frames | no |
| `ch1` | 1,276 | 62 (4.7 %) | 0 | 0 | 0.001 % / - | 0 of 62 frames | no |
| `ch4` | 875 | 0 | 0 | 0 | - | | no |

"In view" is the count of surveyed frames with any of the area in the frustum, and in brackets the largest share of the
frame its projected box covers. The A/B and before/after shares are of the frame above the caption bar, at the worst
frame.

- **The finale** (`timelapse.py`) draws its frames itself along `timelapse.cam_at`'s pan, with no steps to survey. Its
  A/B was taken at six points of the pan (`r21v2_survey.py finale`).
- **ch1's A/B** found 8 pixels (0.001 %) at its best view of the ICP-MS corner. The before/after of all 62 frames with
  the corner in view found none, so it doesn't change.
- **ch5's camera** dives onto the BN hood on its move into the wire EDM's door shot (sub-step 3/7), where the move used
  to cross open floor. The hood's top fills frame 407, and its side passes close by the lens. See section 4 and
  [`../out/r21v2_ch5_flyby.png`](../out/r21v2_ch5_flyby.png).
- **The two fixes** (section 1, "Hits found on the way"). The before/afters of `waste`, `ch6` and `ch7` were drawn
  after both, and `upkeep`'s after the racking fix. `ch1`'s was drawn before either. It found no change even so, and
  the fixes only take differences away.
- **What's left away from the changed areas is rounding, not a change.** After both fixes a before/after still finds
  a few dozen to a few hundred scattered pixels in frames with a changed area in view. They sit on floor tape, tag
  cubes and signs, where flat decals z-fight. Three tests narrowed down the cause:
  - The render is repeatable: `waste` drawn twice on `b9d49e4` is pixel-identical.
  - Not the clipping range: `scene.py` sets it from the visible bounds, and those are the same on both commits (the
    warehouse floor, the argon line, the hood duct).
  - Not depth peeling switching on: it is on in both, with 92 translucent actors on `b9d49e4` and 104 here.

  It is VTK's coordinate shift-and-scale. It is set from each mesh's bounds, so a merged mesh that gains or moves a part
  (the tags, with the ICP-MS post's; the footprints; `point_of_use`'s meshes, with the e-stop, EPO and landing table)
  rounds all its points differently in float32. With it off (`R21V2_NO_SHIFT=1 r21v2_abframes.py`), `waste`'s 17
  frames with the BN station in view are identical on the two commits, and only the 36 with the landing table differ.
  The ch7 row's figure is all such pixels. Its one real difference is the station's top at the bottom edge, under the
  caption bar.

**The stills.** `out/point_of_use_top.png` and `out/safety_top.png` (the lab from above: `VLAB_ONLY_TRAYS= xvfb-run -a
python3 point_of_use.py top`, then `python3 point_of_use_batch.py top`) were re-made here, after both fixes. They were
also drawn on `b9d49e4` for the comparison: 6.1 % and 4.6 % of their pixels differ.

- **What changed:** the two stations; the ICP-MS hood's shower with its dashed 16.8 m radius and shaded 3 m; the moved
  e-stop, EPO and landing table; and the batch's numbers, each one up from 3 on (the wall behind the ICP-MS station is
  item 3), in the plan and the legend.
- **What didn't:** nothing else. The first re-make had rack N's boxes re-rolled, which is how the racking slip was
  found.

`longform.py` takes `out/safety_top.png` as a still, so the long-form's next build changes with it.

`out/safety_other_lab.png` (`VLAB_ONLY_TRAYS= VIZ3D_SIZE=1920x1080 xvfb-run -a python3 safety_other.py lab`) was re-made
too.
- **It was already stale:** the committed one was from 2026-11-22, older than the safety batch's doors, gallery and
  props, and 34 % of its pixels differ from the same still drawn on `b9d49e4`.
- **V2's own part** is the landing table, far off at the top of the "Behind the rePowder" view: about 270 pixels of
  that still's 2.3 million.

Not affected:

- **Own-floor clips** (`ch2`, `ch3`, the `atom_*` clips, `machining`, `floorclean`, `basecams_atom`). They draw their
  own patch with `lab_props`, and none of the changed items is in a patch. None of them draws the racking.
  - `atom_bn` draws the BN station on its own floor beside the rePowder. `add_hood`'s new `prefix` defaults to the old
    one, so that clip is unchanged.
  - The machining cell's patch doesn't reach the landing table.
- **Round 19's other clips**, and the studio clips.

## 4. Open points

- **Hood airflow:** the bill lines C001/C002 (hood airflow monitors and tests for the ICP-MS and BN hoods) are still
  "conditional / not on the floor plan yet" in `safety/out/bill.json`, `bill_rows_1.json` and
  `placements/chemical-hygiene-plan.tsv`. They weren't repriced or added to the totals. The prose now says both hoods
  are on the floor.
- **Forklift access:** with the BN station in front of the Meltio cell's west part, a forklift reaches the cell only
  through the door's east 1.7 m. Whether that is enough for a 400 kg propeller on a pallet is a question for whoever
  sizes the forklift (`notes/lab_r16.md`).
- **Environment:** `manifold3d` wasn't in the render venv, and `setup_lab.py fit` crashed in
  `machining_cell._holed` without it. The collision audits don't use it.
- **The superseded uploads** `plQ4Otim7XE` and `Es23IkHoa7Q` (the ICP-MS clip's first two) are still on the channel,
  unlisted. The upload-only token can't delete them; `@claude-youtube` can.
- **ch5's camera at the BN hood** (section 3). Previewed here: [`../out/r21v2_ch5_flyby.png`](../out/r21v2_ch5_flyby.png),
  frames 400-419 of ch5 at 5 fps, drawn on this branch with `r21v2_abframes.py ch5 <tree> FRAMES.json`.
  - **What happens:** the camera's move into the wire EDM's door shot (`alloy_workflow.py`, `CAM_DRIVE` to `CAM_EDM`)
    now dives onto the BN hood. At frame 407 the hood's top fills the frame. At 408-409 the camera passes so close to
    its side that the side shows as a grey sheet across the left of the frame.
  - **Before V2:** that move crossed open floor.
  - **Before ch5's next render:** the move wants a via point above the hood, as the scale-up's move between the saw
    and the Meltio cell got (section 2), or a `CAM_EDM` that comes in from the west. Not changed here: it is a
    whole-lab job's camera, and none of those was to be rendered.
- **The whole-lab jobs** in section 3's table that change need their renders: `python3 render_r21.py queue <job>` for
  each of `setup`, `safety_batch`, `svc_cabling`, `workflow`, `ch5`, `ch6`, `waste` and `finale`, and `ch7` if its
  text-free copy is used. None of them has had a collision audit on this floor; each render runs its own.
