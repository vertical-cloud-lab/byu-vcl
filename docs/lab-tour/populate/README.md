# CB154, emptied and filled again, one object at a time

![The empty lab filling up, area by area](populate.gif)

[`populate.mp4`](populate.mp4) (87 s, 1920 × 1080, 24 fps) starts from the empty room (walls, doors and the
built-in counters, desks, shelves and whiteboards) and puts back every freestanding object that the two-phone walk
of 30 November shows: **310 objects, each its own 3-D asset**, area by area. While an area fills, the walk's own
photo of it sits in the corner. A caption names each larger object as it lands, with a tag for where its model came
from: <b>blue</b> for CAD that already existed (the lab's repos or the vendor's), <b>green</b> for a model made for
this pass. The counter at the top right keeps the tally.

| File | What |
| --- | --- |
| [`populate.mp4`](populate.mp4), [`populate.gif`](populate.gif) | The animation. The GIF is the same timeline seen from one fixed view of the whole room (800 px, 4 fps) |
| [`walk_compare.mp4`](walk_compare.mp4) ([`walk_compare.py`](walk_compare.py)) | Every walk frame that has a solved camera pose, beside the model rendered from that same pose, with the model's edges drawn over the frame and the camera on the plan |
| [`moved.jpg`](moved.jpg) ([`moved.py`](moved.py)) | What moved on 3 December, beside the walk frames that moved it: the atomizer, and the entrance cartons with the door's sweep drawn in |
| [`compare.jpg`](compare.jpg) ([`compare.py`](compare.py)) | Six of them as a still: the island, the sink counter, the strip door, the whiteboard from the island, the PiPER corner, and phone A at door 154-2 |
| [`sfm_models.py`](sfm_models.py), [`sfm_align.py`](sfm_align.py) → [`sfm_poses.json`](sfm_poses.json) | Structure from motion of the walk, and the fit that puts it on the plan: a camera pose in the room for 320 frames, both phones |
| [`register.py`](register.py), [`landmarks.json`](landmarks.json) → [`poses.json`](poses.json) | Single-frame poses from features of known position (door frames, jambs, counter edges); the same landmarks anchor `sfm_align.py` |
| [`posecheck.mjs`](posecheck.mjs) | Renders the finished room from any solved pose, at that phone's focal length |
| [`phototex.py`](phototex.py) → [`tex/whiteboard_right.jpg`](tex/whiteboard_right.jpg) | The whiteboard's photo texture, rectified from three walk frames |
| [`full.png`](full.png), [`empty.png`](empty.png) | The finished room and the empty room, three-quarter view. CB158, the closet in the corner, is a solid block in the empty room and an outline in the finished one |
| [`plan.png`](plan.png) | The finished room from above, the bigger pieces labelled, 1 m grid |
| [`assets.png`](assets.png) | One tile for each kind of asset behind the 310 objects, with its source |
| [`inventory.py`](inventory.py) → [`inventory.json`](inventory.json), [`inventory.csv`](inventory.csv) | Every object: name, area, plan position (m), height, the asset and its source, and the frame(s) it was read from |
| [`knownsize.py`](knownsize.py) → [`knownsize.json`](knownsize.json) | Range to objects of known size, against the depth the walk's model gives |
| [`vp_focal.py`](vp_focal.py) → [`vp_focal.json`](vp_focal.json) | Each phone's focal length from vanishing points (the room's right angles) |
| [`selfcal.py`](selfcal.py) | The lens check: frees each phone's focal length in a model built with it held, and re-solves from 10% low and high |
| [`../scene/populate.html`](../scene/populate.html), [`populate.js`](../scene/populate.js), [`world.js`](../scene/world.js), [`tex.js`](../scene/tex.js) | The scene (`world.js` builds the room and every object from `inventory.json`, for this scene and for the lab tour's labelled overview, plan and fly-through), and its procedural, seeded textures (painted block, sealed concrete, oak, epoxy, galvanized sheet); soft shadows and ambient occlusion (`?ao=0` turns it off) |
| [`assets_room.js`](../scene/assets_room.js), [`assets_furniture.js`](../scene/assets_furniture.js), [`assets_equipment.js`](../scene/assets_equipment.js), [`assets_clutter.js`](../scene/assets_clutter.js), [`assets.js`](../scene/assets.js) | The parametric models: built-ins, furniture, instruments, clutter, and the first set. [`asset_preview.html`](../scene/asset_preview.html) shows one module's models side by side |
| [`gallery.html`](gallery.html), [`shoot.mjs`](shoot.mjs), [`views.mjs`](views.mjs), [`preview.mjs`](preview.mjs) | Small tools: preview GLBs side by side, screenshot a page, stills from any camera, a contact sheet of the animation |

![The finished room](full.png)

![From above](plan.png)

![Walk frames beside the model](compare.jpg)

*Left: the walk frame, undistorted. Right: the model rendered from that frame's solved camera pose, at the phone's
focal length (see [Camera poses from the walk](#camera-poses-from-the-walk)), so this checks positions rather than an
eye-matched view. [`walk_compare.mp4`](walk_compare.mp4) does the same for every posed frame (both phones). Differences that
remain: the cartons and bags are boxes and pillows of the right size and colour, and the clutter is in the right
place on each surface rather than item for item.*

## The assets

| Area | Objects | From existing CAD | What's there |
| --- | --- | --- | --- |
| The atomizer enclosure | 67 | 6 | The rePowder, three gas cylinders, the ATEX vacuum, the heat exchanger with the AirGradient on it, the consumables desk and its cartons, the prep table with the doser, balance and vials, a second work table, chairs, cabinet, bins |
| The PiPER corner | 55 | 3 | The arm cell on its pine table (PiPER, A1 mini, AMS lite and the mock deck inside), the H2D and its bench, the AprilTag bench, two cabinets, the transformer |
| By the entrance | 23 | 0 | The table with the analytical balance, the ladder, a pile of shipping cartons, coats, cardboard tubes, the 5-gallon jug |
| The L-desk corner | 70 | 3 | The OT-2, the CubXL and EZstat Pro, the lab PCs, every bottle and box on the open shelves, the things on run A, chairs and stools |
| In front of the whiteboard | 38 | 1 | Two black-top benches on open wood shelves, the second A1 mini, cartons, printed parts and everything on their shelves, the big bin, the Class D extinguisher |
| The island | 37 | 0 | The raised wood shelf and its bench, the separate bench with the vise, what's on them and under the shelf, the blue and black cabinets, a chair, stools, the cable ramp |
| The sink counter | 20 | 0 | Tools, tape, wipes and a phone on the counter; the chair and two bins by door 154-2 |
| **All** | **310** | **13** | plus 19 built-ins (counters, desks, shelves, whiteboards, the shutter, signs, a hook rail) |

![Every kind of asset](assets.png)

**Existing CAD, used where it exists.** Before modelling anything, every branch of byu-vcl, digital-alloy-lab,
powder-doser, robot-arms, caliber and tensegrity-optimization was searched for 3-D files: 973 branches, 10,318
CAD and mesh files, 3,272 of them distinct. The scene reuses these:

| Object | Model | Source |
| --- | --- | --- |
| AgileX PiPER | The robot-arms digital twin's link meshes (MuJoCo Menagerie, MIT), posed in the rest pose with the twin's own DH table ([`build_piper.py`](build_piper.py)) | [robot-arms](https://github.com/vertical-cloud-lab/robot-arms/tree/claude/issue-76-20261114-0436/PiPER%20Sandbox%20Scripts/Digital%20Twin/assets/piper) |
| CubXL, both A1 minis | byu-vcl lab-models (PR #240): spec envelopes plus photos | [`lab-models/exports`](https://github.com/vertical-cloud-lab/byu-vcl/tree/claude/issue-199-20260915-0846/lab-models/exports) |
| A&D HR-100A balance, two GL45 media bottles, four 20 mL vials | lab-models labware, from vendor drawings | [`lab-models/exports/labware`](https://github.com/vertical-cloud-lab/byu-vcl/tree/claude/issue-199-20260915-0846/lab-models/exports/labware) |
| Powder doser | powder-doser's full assembly (auger, servos, mounting plate) | [powder-doser `cad/full-assembly`](https://github.com/vertical-cloud-lab/powder-doser/tree/claude/issue-165-20261001-1931/cad/full-assembly) |
| AprilTag cube collar | robot-arms' printed tag cube, white and black parts | [robot-arms `AprilTags/Tag Cubes`](https://github.com/vertical-cloud-lab/robot-arms/tree/claude/issue-76-20261114-0436/PiPER%20Sandbox%20Scripts/AprilTags/Tag%20Cubes/print) |
| AMAZEMET rePowder (since 31 December) | byu-vcl's refined model, with Audrey's readings at the machine, made light by [`build_repowder.py`](build_repowder.py) (the machine only: 60 parts, 31.7k triangles) and placed by Mark A, with the mat and the walkway line ([`../atomizer/`](../atomizer/README.md)) | [`vertical-lab/repowder/export`](https://github.com/vertical-cloud-lab/byu-vcl/tree/e80a925/vertical-lab/repowder/export), at `REPOWDER_COMMIT` in [`build_assets.py`](build_assets.py) |

The OT-2 (in its cardboard blackout) and the H2D used to be those CAD files too, and so did the rePowder before its parametric stand-in and then the refined model. The OT-2 and the H2D are now built
to the walk's frames at the CAD's envelope size, because the STEP approximations had the wrong colours and
proportions. 37 more objects use the lab-tour's earlier models ([`../scene/models.js`](../scene/models.js)): the
enclosure, the PiPER cell, cabinets, the vacuum, monitors, PC towers and so on. The other 260 are new parametric
models (bottles, jugs, cartons with tape and labels, bags, tools, chairs, stools, benches, bins, cables, printed
parts…) in the `assets_*.js` modules, textured with procedural wood grain, block, concrete, epoxy, galvanized sheet
and fabric weaves. Each takes the size and colour of the one object it stands for, so no two cartons or bottles are
the same asset unless they are the same in the room.

Not reused, and why: the PiPER-cell **dome / hutch / shelf GLBs** in byu-vcl `robot-arm/enclosure/` are design
options, not the cell as built (a PVC frame with canvas on a pine X-leg table); the labware that the walk doesn't
show (tip racks, plates, conicals, coupons, SEM stubs); and the tensegrity models (the specimens are in CB 152A).

`populate/assets/` is git-ignored: [`build_assets.py`](build_assets.py) fetches each source at a pinned commit and
converts it (STEP with [cascadio](https://github.com/trimesh/cascadio), STL and the PiPER with trimesh).

**The enclosure** (`MD.enclosure` in [`../scene/models.js`](../scene/models.js), shared with the lab-tour scene) is
opaque galvanized sheet: panels about 2 ft wide with seams, galvanized trim round each doorway and corner, and transom
panels over the doorways. It is **5.2 × 3.14 m (17 × 10.3 ft) and at least 3.2 m tall**: the length is measured from
door 154-2's frame, which t0209_B sees square-on, and leaves 0.85 m of block wall between the enclosure's face and that
door, not the 14 ft of the plan sketch. The height is a lower bound: in t0218_B–t0221_B, whose poses put door
154-2's head within 4 cm, the sink-side face's sheet runs on above 3.2 m with no top edge in view, so the 9 ft of the
work order is too low (the model also raises the unmeasured ceiling to 4.2 m, since pipes on that wall show at
3.3–4.1 m). **The strip door in the face toward the sink is at the wall end, not the corner:** 1.7 m wide, from
0.55 to 2.25 m off the wall, with its head at 2.3 m (rays from the solved poses of t0217_B and t0219_B; door 154-2's
frame lands within 1 cm in t0219_B). The other face's strip door is a 4.3 × 7 ft opening at the free corner. Both are
hung with 8 in PVC strips at 50% overlap from a bolted bar on the inside; scuffed, they read milky blue-grey in the
walk, and two overlapping strips hide most of what is behind them. Seen from above, or looking in from
outside, its two free faces are cut down to 1.1 m, like the room's walls, so that the inside shows.

**CB158 is a closet, not part of the lab.** The 2.6 × 4.1 m corner by the entrance is walls to the ceiling, with the
PiPER cell on the far side of them. The animation opens with it as a solid block labelled *CB158, a closet, not part
of the lab*; from 3.6 s, as the camera sets off, it fades over 1.6 s to a faint outline, so the PiPER cell behind it
stays in view for the rest of the run. [`plan.png`](plan.png) and [`empty.png`](empty.png) show it solid,
[`full.png`](full.png) as the outline. Until 3 December it was drawn as a slightly raised floor, which read as part
of the room.

![Walk frames, the old enclosure and the new one from about the same spots](enclosure_compare.jpg)

*From 1 December, when the enclosure first became galvanized sheet; the "new" column still has the strip door at the
corner and the 14 ft length. [`compare.jpg`](compare.jpg) and [`walk_compare.mp4`](walk_compare.mp4) show it as it
is now.*

## Where everything is, and how sure

- **The room and the documented stations** keep their places from [`../scene/lab.js`](../scene/lab.js): the
  Facilities plan, Gage's tape and the photo and camera-frame evidence listed in [`../README.md`](../README.md).
- **Where the walk's solved camera poses reach, they decide** ([below](#camera-poses-from-the-walk)): the
  enclosure's length and its sink-side strip door, the sink counter and the disconnect switches, the whiteboard's
  size and height, run A's open shelves, the island and the bench with the vise, the CB158 whiteboard, the balance
  table and the second A1 mini were all moved or resized to match rays from posed frames.
- **What is on each bench, shelf and floor** comes from the walk. [`inventory.py`](inventory.py) places each object
  on the surface it stands on, at the place along it where the frames show it, so a bench that moves takes its
  contents with it. Every row names the frame(s) it was read from (`ev` in the JSON, `evidence` in the CSV).
- **The PiPER corner was measured** ([`corner_measure.py`](corner_measure.py), [`corner_measure.json`](corner_measure.json)).
  Four points of known plan position (the pillar's two front edges, the cell's E-stop leg and its front post) were
  clicked in the corner's frames and lifted through each frame's depth; the map that puts them on the plan (residuals
  0.16–0.29 m) places the H2D bench, its left end just clear of the pillar, and the step stool and the bin beside it.
  The corner's own posed stretch (t0412–t0471) then moved the blue cabinet: its SfM points sit 0.55 m nearer the
  north wall than that map had it, and it is 0.95 m tall, not 0.72, with the transformer's light grey top behind it.
- **Mapping the depth-fused stretches onto the plan didn't work.** Fitting each stretch's wall-height points to
  the plan's walls, automatically or from clicked room corners, gave scales that disagreed with the known sizes below
  and walls that met at 76–87° instead of 90° ([`walls2d.py`](walls2d.py) finds them). Those stretches are bent by the
  per-frame depth, so they are used locally, never as a whole. Structure from motion of the frames themselves, pinned
  to the plan by landmarks, does hold together (next section).
- **Accuracy.** Where posed frames see a thing: about ±0.1 m within 2 m of the camera. Documented stations: as
  before. Other furniture: about ±0.3 m. Small objects: about ±0.1 m along the surface they sit on. Four positions
  are flagged `est` (≈ in the captions, dashed in the plan): the dehumidifier on the roof, the transformer and the
  enclosure camera, which the walk doesn't show, and the island (see the caveat on t0488_B below).

### What the walk settled

![The atomizer and the entrance cartons, before and after 3 December, with the frames that place them](moved.jpg)

- **The powder doser is on the prep table inside the enclosure**, on its balance, with four powder vials and its
  control board (frames t0365, t0381). That was open question 1.
- **"The table under the whiteboard" is two black-top benches on open wood shelves**, on casters, covered in
  cartons and printed parts, with an **A1 mini** on the second one (t0033, t0079, t0201). Open question 2.
- **The AirGradient sits on top of the heat exchanger**, which is the black AMAZEMET cabinet against the back wall
  between the consumables desk and the atomizer (t0339). Open question 3.
- **The H2D "Théoden" is in CB154**, on a black-top bench in front of the enclosure, beside the PiPER cell, with an
  AMS 2 Pro on top (its label is readable in t0427 and t0431). Open question 5.
- **There are three gas cylinders** in the rack, not two; the third is maroon with a teal cap (t0293, t0309).
- **A whiteboard on CB158's wall** ("Robot Arm Workflow"), above the white table with the analytical balance, by
  the entrance (t0169_B, t0503_B).
- **The island runs north–south: a raised wood shelf with a black-top bench on its west side, and a separate
  black-top bench with a vise about 0.6 m east of the shelf.** t0485_B looks across it from the west, with the run A
  shelves and the page-right whiteboard behind it; t0169_B, t0189_B and t0191_B look along it from the south-east.
  Rays from those three frames' solved poses put the vise bench at x 5.95–6.55 m, y 4.7–6.05 m (the orange pouch on
  it lands at the same spot, (6.08, 5.52), from two of them), the shelf's east edge at x 5.35 m, and bare floor in
  between, where a black mesh chair and the blue two-drawer cabinet with a bag of gloves on it stand. A drawer cabinet
  sits under the vise end, the SPARC regulator box on the shelf's north end. Until 2 December the model had the vise
  bench against the shelf.
- **The atomizer stands beside the gas cylinders, not in front of the chilled-water drops.** Along the back wall
  the walk shows, left to right: the consumables desk, the heat exchanger, the copper and white drops, the atomizer,
  its vacuum pump on the floor, the three cylinders, then the sink-side face (t0297_B, t0309_B, t0310_B–t0313_B,
  t0341_B–t0349_B). With the cylinders (0.235 m across) as the ruler, the last cylinder ends 0.19 m short of that
  face (t0309_B), the blue cabinet's right side is 0.37 m left of the first cylinder (t0310_B) and its left side
  0.78 m right of the copper drop, counting 8 in block courses (t0349_B). That puts the atomizer's centre at
  x 3.33 m, 1.1 m further along than before 3 December, when it came from the 1 October frame and the 14 ft
  enclosure. The pump box is between it and the cylinders, the floor mat in front of it.
- **The entrance cartons are beside the door, not in its swing.** t0503_B and t0505_B look along CB158's wall. From
  the balance table's end toward the entrance: the small "On Dasher" carton with the brown paper in front of it, the
  Bambu carton with the ladder leaning on the wall behind it, then open cartons (one with a closed carton tipped
  into it), up to the black foam boards and an empty coat-hook rail 0.6 m from the entrance wall (t0509_B, t0517_B,
  t0519_B). In t0497_B–t0501_B the floor in front of the entrance door is bare. The door hinges on CB158's side, so
  its leaf (1.16 m) sweeps x 3.11–4.27 m, y 8.41–9.57 m. The pile now runs along CB158's wall from y 7.2 to 9.2 m and
  stays out of that sweep: within 0.5 m of the wall where it passes the door, and out to 0.95 m before it. Until
  3 December it reached 1.35 m out from the wall and almost to the entrance wall, inside the sweep.
- **Between the enclosure and door 154-2 there is 0.85 m of block wall** (open question 4): t0209_B, registered to
  door 154-2's frame and jambs (2.9 px), puts the enclosure's face at x 5.15–5.20 m, so the enclosure is 17 ft long,
  not 14. The three disconnect switches hang above two small bins there (t0217, t0229, t0233). *(Update, 16 December: more likely 0.5 m, with the face at x ≈ 5.48 m. The t0209_B pose fits phone B's frame 2075, not the 2083 that take2/frames.csv lists, and on that frame the corner is at 5.48 m; see [`../electrical/corner.jpg`](../electrical/corner.jpg).)*

## Camera poses from the walk

**One frame at a time** ([`register.py`](register.py)): in a frame that shows features of known plan position (door
154-2's frame and jambs, door 154A's frame, counter edges, wall corners), the clicked pixels in
[`landmarks.json`](landmarks.json) (points, or lines a pixel lies on) fix the camera by least squares, with two weak
priors that hold for the walk: each phone held level (roll 0 ± 6°) at chest height (1.45 ± 0.3 m). t0209_B solves to
2.9 px.

**Whole stretches** ([`sfm_models.py`](sfm_models.py), [`sfm_align.py`](sfm_align.py)): COLMAP (through pycolmap)
reconstructs phone B's frames with its lens held at the calibrated values below. Each model it returns has its own
scale and origin, so `sfm_align.py` fits one similarity transform (rotation, translation, scale) per model, minimising
the landmarks' reprojection error in every frame of the model that sees them, plus the same height and roll priors
over all its frames. A model whose landmarks are all in one or two frames can take two more constraints: the floor
(the lowest layer of its points) and known planes (the marker strokes on the whiteboard lie on its wall).
A model with no landmarks of its own but some frames in common with models already fitted goes on the plan through
those frames instead (`ANCHOR=sfm_poses.json`): its rotation from their orientations, its translation and scale from
their centres. [`sfm_poses.json`](sfm_poses.json) holds 320 posed frames, 231 from phone B and 89 from phone A:

| Model | Frames | Walk time | What they see |
| --- | --- | --- | --- |
| `phone B`, piece 2 | t0060–t0082 (23) | 0:20–0:27 | Run A's shelves and the whiteboard; landmarks in t0068_B (1.2 px) plus the whiteboard plane. Its earlier frames, t0024–t0059, came out about 0.7 m off and are left out |
| `phone B`, piece 0 | t0084–t0149 (66) | 0:28–0:50 | The two whiteboard benches, close up |
| `joint` | t0150–t0230 and t0488–t0489 (76) | 0:50–1:16, 2:43 | The island, the bench with the vise, the sink counter, door 154-2 and the enclosure's sink-side face |
| `phone B`, piece 10 | t0484–t0493 (8) | 2:41–2:44 | The whiteboard and run A from the island |
| `joint`, both phones | phone A t0125–t0226 (89) | 0:42–1:15 | Phone A beside phone B: the whiteboard benches, the island from the east, door 154-2 past the strip door. Fitted through its 66 phone-B frames already posed: 1.7 cm and 0.2° median |
| `joint`, the PiPER corner | t0412–t0471 (56) | 2:17–2:37 | The H2D and its bench, the arm cell, the AprilTag bench. Phone B's own model of this stretch touches nothing already posed, so it was matched again with 18 island frames that see the corner from 4–6 m (0:55–1:04). Those frames are bunched within 0.25 m, which fixes the model's rotation (0.1°) but not its scale: the frames alone put the arm cell's curtain 0.28 m beyond the north wall. With the wall as a plane the scale drops 4.8 %, the curtain sits at the wall and the cameras come down to the walk's usual 1.43 m |

[`walk_compare.mp4`](walk_compare.mp4) shows all of them that look less than 28° down (shelf close-ups say little
about the layout), two frames a second: the walk, the model from the same pose, the model's edges over the walk, and
the camera on the plan. It was re-rendered on 5 December from the current scene (the strip curtains' colour, the
PiPER corner's blue cabinet and the moves of 3 December), with the walk's frames fetched again: the same video frames
that [`../take2/frames.csv`](../take2/frames.csv) records, from YouTube's 720p copies. No posed frame sees the
entrance, and the atomizer shows only through the strip door.

**Why 320 frames, when the walk has far more.** Each phone filmed 3:01 at 30 fps, 1920 × 1080: 5,443 frames from
phone A and 5,439 from phone B, **10,882 in all**. Take 2 keeps one frame in ten from each phone, three a second, at
1280 × 720: **1,088 images**. At walking pace the camera moves about 0.15 m between kept frames, so the nine in between
add almost no new viewpoint, while every extra image adds matching time on a four-core runner. Of the 1,088, the long
model ([below](#the-phones-intrinsics-and-how-far-the-distances-can-be-trusted)) reconstructs 691, but as one bent
piece whose scale drifts, so it isn't used for positions. **What limits the count is the plan, not the frames**: a
frame gets a pose in the room only if its piece of the walk can be pinned to features whose plan position is known
(door frames, jambs, counter edges, wall corners) or shares frames with a piece that already is. 320 frames are in
pieces pinned that way and agreeing with each other. On 3 December the entrance (114 images from both phones, the
first and last half-minute of the walk) and the enclosure's inside (three pieces of 29, 37 and 81 images, t0291–t0402)
were reconstructed too, at 1.0–1.2 px. They hold together and were used to read what stands where along their walls
(the atomizer and the cartons above), but they have no landmarks of known plan position yet, so they aren't in
`sfm_poses.json`. Pinning them (the entrance door's frame, CB158's corner, the enclosure's walls and strip door) would add
about 260 posed frames; taking every third video frame instead of every tenth would mainly help through the fast
turns, where neighbouring kept frames are blurred or too far apart to match.

**What they don't cover:** the inside of the enclosure (its SfM pieces, t0294–t0352, did not join any posed frame
through the strip door), phone A's other stretches, and the entrance and run B (the OT-2, the CubXL, the PCs), which
have none. Those areas keep the placement from the frames described above.

## The phones' intrinsics, and how far the distances can be trusted

**Each phone's lens was solved on its own.** Take 2 was re-solved with one camera per phone
([`sfm2.py`](sfm2.py): the same SIFT matching and global mapper as `../take2/sfm.py`, but features extracted in two
passes so the database holds two cameras):

| Phone | Focal length (px, 1280 × 720) | k1 | Field of view (h × v) |
| --- | --- | --- | --- |
| Right hand (A, `ThrgsDuzFO0`) | 1037.95 | 0.021 | 63.3° × 38.3° |
| Left hand (B, `TAVhYo-cam0`) | 1055.92 | 0.015 | 62.4° × 37.7° |

These come from the 691-image model, where 29,000 points tie the lenses down. The two phones differ by 1.7%,
which is ordinary for two units of the same model. In the short pieces (the enclosure, the white benches) both
focal lengths came out 3–4% longer, so [`remap_fixed.py`](remap_fixed.py) re-solved every piece with the lenses
held at the long model's values.

**Freed again on stretches the long model never used, the lenses come back to the same values.** The entrance and
enclosure pieces of 3 December were reconstructed with the lenses held at the values above. Freeing each phone's
focal length and k1 and re-running bundle adjustment ([`selfcal.py`](selfcal.py)) gives:

| Piece | Images (A + B) | Phone A f (px) | Phone B f (px) | Reprojection |
| --- | --- | --- | --- | --- |
| Entrance, t0001–t0544 | 45 + 69 | 1042.2 (+0.4%) | 1060.4 (+0.4%) | 1.16 px |
| Enclosure, t0312–t0402 | 37 + 44 | 1050.0 (+1.2%) | 1065.9 (+0.9%) | 1.03 px |
| Enclosure, t0291–t0399 | 17 + 20 | 1043.6 (+0.5%) | 1064.3 (+0.8%) | 1.02 px |
| Enclosure, t0362–t0387 | 12 + 17 | 1044.6 (+0.6%) | 1076.5 (+2.0%) | 0.98 px |

Each piece lands on the same values whether the focal lengths start 10% low or 10% high, so these are minima of the
data, not of the starting point. All are within 2% of the long model and the larger pieces within 1.2%; at the 2–3 m
of most measurements that is 2–4 cm. The principal point is held at the image centre and the distortion has one
radial term (k1 0.006–0.04, which moves the frame's side edges by 1.5–10 px), the usual model for phone video with the
lens's own correction already applied; these short stretches can't pin a principal point.

**The room's right angles give the same answer independently.** In a frame that shows two perpendicular
directions converging (block courses along one wall and the edges of the next, a door frame, a bench), the two
vanishing points v1 and v2 satisfy (v1 − c)·(v2 − c) = −f² ([`vp_focal.py`](vp_focal.py), line segments from
OpenCV's LSD on each phone's 200 sharpest frames; [`vp_focal.json`](vp_focal.json)):

| Phone | Frames with two usable vanishing points | f from right angles (median, interquartile) | f from the camera path |
| --- | --- | --- | --- |
| Right hand (A) | 37 | 1069 px (966–1212) | 1038 px |
| Left hand (B) | 134 | 1040 px (985–1084) | 1056 px |

Each agrees with the camera-path value to within its own spread (A's frames are blurrier, so fewer of them count),
and the two phones' lenses are the same to within the precision either method has.

**Known sizes then check the distances.** For three objects of known width seen nearly face-on, the distance
follows from the focal length alone (Z = f·W / w). Against it ([`knownsize.json`](knownsize.json)):

| Object | Frame | From its width | Depth network alone | The walk's model |
| --- | --- | --- | --- | --- |
| Door 154-2 leaf, 0.914 m | t0217_B | 3.11 m | 3.10 m | 3.68 m (+18%) |
| H2D front, 0.492 m | t0419_B | 1.72 m | 1.76 m | 2.27 m (+32%) |
| Main entrance door leaf, 0.914 m | t0013_B | 1.57 m | 2.18 m | 2.14 m (+36%) |

So the lenses are not the limit. The monocular depth network is within 2% on two of the three (it is fooled by the
flat door with a window on the third), but the walk's depth-fused model, which scales each depth map to the drifting
camera path, comes out 18–36% long. A sweep that held both focal lengths 8% shorter or longer didn't square the
room's walls up either. That is why distances come from the plan and from the landmark-pinned poses above, not from
the fused depth.

**What would make the next walk measure the room directly:** a few printed AprilTags of known size (robot-arms
already has a tag set) on the walls and benches before filming, so that every stretch carries its own scale; or
the 3-D scanner due in January.

**Why no NeRF or Gaussian splat here.** Nerfies and its follow-ups (HyperNeRF and the deformable splats) model
scenes that move; this room holds still, and every method that would sharpen it (MVS, a splat) wants a GPU. The
runner has four CPU cores. The camera path, the per-phone lenses and the per-frame metric depth are all ready for a
splat on any GPU machine.

## How to rebuild

```bash
cd docs/lab-tour
npm ci
pip install cascadio trimesh pyyaml numpy && python populate/build_assets.py   # populate/assets/*.glb
python populate/inventory.py                                                    # inventory.json, inventory.csv
POP_FPS=24 POP_GIF_FPS=4 node render.mjs populate   # populate.mp4, populate.gif, full.png, empty.png, plan.png, assets.png (about 2 h on 4 CPU cores)
```

`scene/populate.html?mode=full` (or `empty`, `plan`, `lineup`) opens the scene in a browser.

The measurement side, from the two videos (see [`../take2/README.md`](../take2/README.md) for fetching them):

```bash
python take2/frames.py right.mp4 left.mp4 take2/sync.json OUT --every 10    # the same 1,088 frames as take 2
python populate/sfm2.py OUT --overlap 24                                     # one camera per phone
python populate/remap_fixed.py OUT                                           # every piece with the long model's lenses
python take2/depth.py infer OUT --step 1                                     # metric depth per frame
python populate/fuse_stretch.py OUT --piece 0 --name corner --t0 134 --t1 159   # also desk 0-23, benches2 52-86, ...
python populate/corner_measure.py OUT
python populate/knownsize.py OUT
python populate/vp_focal.py OUT --per-phone 200

# camera poses: structure from motion, then the fit to the plan (needs pycolmap, scipy, opencv)
python populate/sfm_models.py OUT/images SFM/B phone B
python populate/sfm_models.py OUT/images SFM/JB joint B:150-232,470-505
python populate/sfm_models.py OUT/images SFM/J joint A:125-232,475-505+B:160-232,478-502
python populate/sfm_models.py OUT/images SFM/PJ joint B:165-178,187-191,400-476
python populate/register.py                                                  # single-frame poses -> poses.json
SFM_OUT=SFM/a0 python populate/sfm_align.py SFM/B/sparse/0 SFM/B/sparse/10   # each writes sfm_poses.json;
SFM_OUT=SFM/a1 python populate/sfm_align.py SFM/JB/sparse/0                  # merge them by hand
FLOOR=1 PLANES='[{"axis":0,"value":7.858,"box":[[6.9,0.5,5.0],[8.3,2.5,7.0]]}]' \
  SFM_OUT=SFM/a2 python populate/sfm_align.py SFM/B/sparse/2                  # keep t0060-t0082
# with those merged into sfm_poses.json, the two joint models go on through the frames they share with it
ANCHOR=sfm_poses.json SFM_OUT=SFM/a3 python populate/sfm_align.py SFM/J/sparse/0   # add phone A's frames
ANCHOR=sfm_poses.json PLANES='[{"axis":0,"value":0.06,"box":[[-0.6,1.0,4.0],[0.0,2.6,5.6]]}]' \
  SFM_OUT=SFM/a4 python populate/sfm_align.py SFM/PJ/sparse/0                   # add t0412-t0471
# the entrance and the enclosure's inside (reconstructed, not yet on the plan), and the lens check on them
python populate/sfm_models.py OUT/images SFM/N joint A:1-32,470-544+B:1-32,470-544
python populate/sfm_models.py OUT/images SFM/E joint A:276-405+B:276-405
python populate/selfcal.py SFM/N/sparse/0 SFM/E/sparse/1 SFM/E/sparse/2 SFM/E/sparse/0
python populate/compare.py OUT/images                                        # compare.jpg
git show 7d22170:docs/lab-tour/populate/plan.png > before.png
python populate/moved.py before.png populate/plan.png OUT/images             # moved.jpg
BOXES=boxes.json node populate/still.mjs mode=plan plan.png                  # the plan's boxes, for the next line
FRAMES=OUT/images BOXES=boxes.json python populate/walk_compare.py           # walk_compare.mp4 (~15 min)
```

## Caveats

- **Positions away from the posed stretches are estimates** from the frames and the plan, good to about ±0.3 m,
  except the PiPER corner, which was measured. Within the posed stretches, rays from the solved poses place things to
  about ±0.1 m near the camera.
- **The posed models don't always agree with each other.** Piece 10's poses (t0484–t0493) fit the far wall but put
  the island about 0.6–0.9 m too close to the camera, so they are used for the whiteboard and run A only. In the joint
  model, t0488_B (2:43) sees a wood-topped table with an orange box, a blue cable coil and the SPARC box in front of
  the whiteboard; from its pose that table would stand about 1.5 m east of where t0169_B and t0189_B (0:56–1:03) put
  the island's shelf. Either that pose is off or the shelf's things were on another table by then; the model follows
  the three frames that agree.
- **At the whiteboard benches, piece 0 and phone A's close-ups disagree with piece 2.** Piece 2 is pinned there by
  door 154A in t0068_B, whose landmark-only pose (1.0 px) puts the whiteboard's left edge at y 4.81 m, where piece 2
  and the model have it. Piece 0 (t0084–t0149) and phone A's frames from the same minutes, whose nearest landmarks
  are door 154-2 six metres away, see the bench tops about 0.5 m further toward that door and their fronts a little
  farther off. The model follows piece 2 for where the benches are, and all three for how deep they are (0.61 m).
- **The enclosure's height** (3.2 m) is a lower bound from frames that look up at its sink-side face without
  reaching the top edge, and the ceiling (4.2 m) is a guess above the highest pipe in view.
- **Small objects are representative, not exact.** A carton is a box of the right size and colour; a bag is a soft
  pillow; tools lie flat. What is inside closed cabinets, drawers and cartons isn't modelled.
- **The first 20 s and the end of the walk** (the entrance, the desk corner) solve with the rest of the walk but
  at a different scale; their contents come from the frames and lab.js, not from measurement. Their own model (114
  images) isn't pinned to the plan yet. The same goes for the inside of the enclosure: the atomizer and the cartons
  were placed by counting known sizes along the wall in single frames, good to about ±0.15 m.
- **Only what the walk filmed is there.** The tops of the tall cabinets, the inside of the PiPER cell's far side and
  the space behind the strip doors' frames are barely in view, so anything there is missing rather than invented.
- **Fixtures** (counters, the wall desk and its shelves, whiteboards, the shutter, dispensers) belong to the room and
  are there from the first frame; the enclosure counts as an object and rises first.
