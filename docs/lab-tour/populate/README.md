# CB154, emptied and filled again, one object at a time

![The empty lab filling up, area by area](populate.gif)

[`populate.mp4`](populate.mp4) (89 s, 1920 × 1080, 24 fps) starts from the empty room (walls, doors and the
built-in counters, desks, shelves and whiteboards) and puts back every freestanding object that the two-phone walk
of 30 November shows: **313 objects, each its own 3-D asset**, area by area. While an area fills, the walk's own
photo of it sits in the corner. A caption names each larger object as it lands, with a tag for where its model came
from: <b>blue</b> for CAD that already existed (the lab's repos or the vendor's), <b>green</b> for a model made for
this pass. The counter at the top right keeps the tally.

| File | What |
| --- | --- |
| [`populate.mp4`](populate.mp4), [`populate.gif`](populate.gif) | The animation. The GIF is the same timeline seen from one fixed view of the whole room (800 px, 8 fps) |
| [`compare.jpg`](compare.jpg) ([`compare.py`](compare.py)) | Four walk frames beside the model from about the same spot |
| [`full.png`](full.png), [`empty.png`](empty.png) | The finished room and the empty room, three-quarter view |
| [`plan.png`](plan.png) | The finished room from above, the bigger pieces labelled, 1 m grid |
| [`assets.png`](assets.png) | One tile for each of the 88 kinds of asset behind the 313 objects, with its source |
| [`inventory.py`](inventory.py) → [`inventory.json`](inventory.json), [`inventory.csv`](inventory.csv) | Every object: name, area, plan position (m), height, the asset and its source, and the frame(s) it was read from |
| [`knownsize.py`](knownsize.py) → [`knownsize.json`](knownsize.json) | Range to objects of known size, against the depth the walk's model gives |
| [`vp_focal.py`](vp_focal.py) → [`vp_focal.json`](vp_focal.json) | Each phone's focal length from vanishing points (the room's right angles) |
| [`../scene/populate.html`](../scene/populate.html), [`populate.js`](../scene/populate.js), [`assets.js`](../scene/assets.js) | The scene and the new parametric models |
| [`gallery.html`](gallery.html), [`shoot.mjs`](shoot.mjs), [`views.mjs`](views.mjs), [`preview.mjs`](preview.mjs) | Small tools: preview GLBs side by side, screenshot a page, stills from any camera, a contact sheet of the animation |

![The finished room](full.png)

![From above](plan.png)

![Walk frames beside the model](compare.jpg)

*Left: the walk. Right: the model from about the same spot, placed by hand (the walk's own camera poses are too distorted to
reuse, see below). Differences that remain: the model's atomizer is the lab-models envelope with a stainless housing
added, and the cartons and bags are boxes and pillows of the right size and colour.*

## The assets

| Area | Objects | From existing CAD | What's there |
| --- | --- | --- | --- |
| The atomizer enclosure | 68 | 7 | The rePowder, three gas cylinders, the ATEX vacuum, the heat exchanger with the AirGradient on it, the consumables desk and its cartons, the prep table with the doser, balance and vials, a second work table, chairs, cabinet, bins |
| The PiPER corner | 55 | 4 | The arm cell on its pine table (PiPER, A1 mini, AMS lite and the mock deck inside), the H2D and its bench, the AprilTag bench, two cabinets, the transformer |
| By the entrance | 23 | 0 | The table with the analytical balance, the ladder, a pile of shipping cartons, coats, cardboard tubes, the 5-gallon jug |
| The L-desk corner | 70 | 4 | The OT-2, the CubXL and EZstat Pro, the lab PCs, every bottle and box on the open shelves, the things on run A, chairs and stools |
| In front of the whiteboard | 39 | 1 | Two black-top benches on open wood shelves, the second A1 mini, cartons, printed parts and everything on their shelves, the big bin, the Class D extinguisher |
| The island | 38 | 0 | The double bench with its raised shelf, what's on both tops and under the shelf, the blue and black cabinets, chairs, stools, the cable ramp |
| The sink counter | 20 | 0 | Tools, tape, wipes and a phone on the counter; the chair and two bins by door 154-2 |
| **All** | **313** | **16** | plus 19 built-ins (counters, desks, shelves, whiteboards, the shutter, signs) |

![Every kind of asset](assets.png)

**Existing CAD, used where it exists.** Before modelling anything, every branch of byu-vcl, digital-alloy-lab,
powder-doser, robot-arms, caliber and tensegrity-optimization was searched for 3-D files: 973 branches, 10,318
CAD and mesh files, 3,272 of them distinct. The scene reuses these:

| Object | Model | Source |
| --- | --- | --- |
| Opentrons OT-2 | Opentrons' reference model ("Detailed" STEP), tinted black for the cardboard blackout | [Opentrons/ot2](https://github.com/Opentrons/ot2), fetched at build time as [lab-models](https://github.com/vertical-cloud-lab/byu-vcl/tree/claude/issue-199-20260915-0846/lab-models) does |
| AgileX PiPER | The robot-arms digital twin's link meshes (MuJoCo Menagerie, MIT), posed in the rest pose with the twin's own DH table ([`build_piper.py`](build_piper.py)) | [robot-arms](https://github.com/vertical-cloud-lab/robot-arms/tree/claude/issue-76-20261114-0436/PiPER%20Sandbox%20Scripts/Digital%20Twin/assets/piper) |
| CubXL, both A1 minis, H2D, AMAZEMET rePowder | byu-vcl lab-models (PR #240): spec envelopes plus photos | [`lab-models/exports`](https://github.com/vertical-cloud-lab/byu-vcl/tree/claude/issue-199-20260915-0846/lab-models/exports) |
| A&D HR-100A balance, two GL45 media bottles, four 20 mL vials | lab-models labware, from vendor drawings | [`lab-models/exports/labware`](https://github.com/vertical-cloud-lab/byu-vcl/tree/claude/issue-199-20260915-0846/lab-models/exports/labware) |
| Powder doser | powder-doser's full assembly (auger, servos, mounting plate) | [powder-doser `cad/full-assembly`](https://github.com/vertical-cloud-lab/powder-doser/tree/claude/issue-165-20261001-1931/cad/full-assembly) |
| AprilTag cube collar | robot-arms' printed tag cube, white and black parts | [robot-arms `AprilTags/Tag Cubes`](https://github.com/vertical-cloud-lab/robot-arms/tree/claude/issue-76-20261114-0436/PiPER%20Sandbox%20Scripts/AprilTags/Tag%20Cubes/print) |

37 more objects use the lab-tour's earlier models ([`../scene/models.js`](../scene/models.js)): the enclosure,
the PiPER cell, cabinets, the vacuum, monitors, PC towers and so on. The other 260 are new parametric models in
[`../scene/assets.js`](../scene/assets.js) (bottles, jugs, cartons, bags, tools, chairs, stools, benches, bins,
cables, printed parts…). Each takes the size and colour of the one object it stands for, so no two cartons or
bottles are the same asset unless they are the same in the room.

Not reused, and why: the PiPER-cell **dome / hutch / shelf GLBs** in byu-vcl `robot-arm/enclosure/` are design
options, not the cell as built (a PVC frame with canvas on a pine X-leg table); the labware that the walk doesn't
show (tip racks, plates, conicals, coupons, SEM stubs); and the tensegrity models (the specimens are in CB 152A).

`populate/assets/` is git-ignored: [`build_assets.py`](build_assets.py) fetches each source at a pinned commit and
converts it (STEP with [cascadio](https://github.com/trimesh/cascadio), STL and the PiPER with trimesh).

**The enclosure** (`MD.enclosure` in [`../scene/models.js`](../scene/models.js), shared with the lab-tour scene) is
opaque galvanized sheet: panels about 2 ft wide with seams, galvanized trim round each doorway and corner, and transom
panels over the doorways. Each strip door is a 4.3 × 7 ft opening at the free corner, hung with clear 8 in PVC strips at
50% overlap from a bolted bar on the inside. It used to be see-through grey "glass" between dark posts, with 3.2 ft
pale-blue strips. Seen from above, or looking in from outside, its two free faces are cut down to 1.1 m, like the
room's walls, so that the inside shows.

![Walk frames, the old enclosure and the new one from about the same spots](enclosure_compare.jpg)

## Where everything is, and how sure

- **The room and the documented stations** keep their places from [`../scene/lab.js`](../scene/lab.js): the
  Facilities plan, Gage's tape and the photo and camera-frame evidence listed in [`../README.md`](../README.md).
- **What is on each bench, shelf and floor** comes from the walk. [`inventory.py`](inventory.py) places each object
  on the surface it stands on, at the place along it where the frames show it, so a bench that moves takes its
  contents with it. Every row names the frame(s) it was read from (`ev` in the JSON, `evidence` in the CSV).
- **The PiPER corner was measured** ([`corner_measure.py`](corner_measure.py), [`corner_measure.json`](corner_measure.json)).
  Four points of known plan position (the pillar's two front edges, the cell's E-stop leg and its front post) were
  clicked in the corner's frames and lifted through each frame's depth; the map that puts them on the plan (residuals
  0.16–0.29 m) places the H2D bench, its left end just clear of the pillar, and the blue cabinet, the step stool and
  the bin beside it.
- **Mapping whole stretches onto the plan didn't work.** Fitting each stretch's wall-height points to the plan's
  walls, automatically or from clicked room corners, gave scales that disagreed with the known sizes below and walls
  that met at 76–87° instead of 90° ([`walls2d.py`](walls2d.py) finds them). The stretches are bent, not just
  scaled, so they are used locally, never as a whole.
- **Accuracy.** Documented stations: as before. New furniture: about ±0.3 m. Small objects: about ±0.1 m along the
  surface they sit on. Four positions are flagged `est` (≈ in the captions, dashed in the plan): the dehumidifier on
  the roof, the transformer and the enclosure camera, which the walk doesn't show, and the island, whose east–west
  position is only good to about ±0.6 m.

### What the walk settled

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
- **The island runs north–south, with a raised wood shelf down its middle and a black-top bench on each side.**
  t0485_B looks across it from the west, with the run A shelves and the page-right whiteboard behind it; t0169_B and
  t0189_B look along it from the south-east, with the H2D, the PiPER cell and the enclosure ahead. The SPARC
  regulator box sits at the shelf's north end in both, and a bench vise and a drawer cabinet at the north end of the
  east bench. The earlier model had it east–west with the shelf on one side. A blue two-drawer cabinet with a bag of
  gloves on it stands at its north-east corner, a second one in the PiPER corner.
- **Between the enclosure and door 154-2** the frames show roughly 0.8–1 m of block wall: room for three disconnect
  switches above two small bins (t0217, t0229, t0233). That fits open question 4's photos rather than the 1.8 m the
  plan's door position leaves, but nothing in the walk measures it, so the model keeps the plan.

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
flat door with a window on the third), but the walk's model, which scales each depth map to the drifting camera
path, comes out 18–36% long. A sweep that held both focal lengths 8% shorter or longer didn't square the room's
walls up either. That is why the model takes its distances from the plan and uses the walk for what is where.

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
POP_FPS=24 node render.mjs populate     # populate.mp4, populate.gif, full.png, empty.png, plan.png, assets.png (~45 min on 4 CPU cores)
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
```

## Caveats

- **Positions of the new furniture are estimates** from the frames and the plan, good to about ±0.3 m, except the
  PiPER corner, which was measured. The walk's own model is too distorted (18–36% long, and bent along the walk) to
  place things directly.
- **Small objects are representative, not exact.** A carton is a box of the right size and colour; a bag is a soft
  pillow; tools lie flat. What is inside closed cabinets, drawers and cartons isn't modelled.
- **The first 20 s and the end of the walk** (the entrance, the desk corner) solve with the rest of the walk but
  at a different scale; their contents come from the frames and lab.js, not from measurement.
- **Only what the walk filmed is there.** The tops of the tall cabinets, the inside of the PiPER cell's far side and
  the space behind the strip doors' frames are barely in view, so anything there is missing rather than invented.
- **Fixtures** (counters, the wall desk and its shelves, whiteboards, the shutter, dispensers) belong to the room and
  are there from the first frame; the enclosure counts as an object and rises first.
