# Lab tour: CB154 in true scale

A true-scale 3-D model of the Vertical Cloud Lab's room, CB154 in the Clyde Building, built for Sterling's MRS
talk ([#434](https://github.com/vertical-cloud-lab/byu-vcl/issues/434)). It shows the lab as it is now, not the
vertical-lab design: nothing that isn't in the room today, and no people.

Since 5 December the overview, the floor plan and the tour draw the room from the two-phone walk of 30 November: the
same 310 objects as [`populate/`](populate/README.md), at the positions measured there, with this page's stations
labelled on top. Until then they drew the pre-walk model from the written record, which had the atomizer 1.1 m deeper
in the enclosure, two gas cylinders, the island east–west and no H2D; that version is at
[`7a4a676`](https://github.com/vertical-cloud-lab/byu-vcl/tree/7a4a676/docs/lab-tour).

| File | What |
| --- | --- |
| [`overview.png`](overview.png) | Three-quarter overview of the walk-based model, the 20 stations labelled (1920 × 1080) |
| [`floorplan.png`](floorplan.png) | Top-down floor plan with the same numbers (1920 × 1080) |
| [`tour.mp4`](tour.mp4) | 29.9 s fly-through of the walk-based model, 30 fps, 1080p: seven stops, each with a one-line caption of what it does and what drives it |
| [`capture.gif`](capture.gif), [`capture.mp4`](capture.mp4) | How to film the lab with two phones for a 3-D reconstruction (31.6 s; GIF 720 px at 6 fps, MP4 1280 × 1014 at 20 fps). See [Filming the lab with two phones](#filming-the-lab-with-two-phones) |
| [`scene/`](scene) | The three.js scene: [`lab.js`](scene/lab.js) holds the room, the enclosure, the stations (which objects make up each, its caption and driver) and the tour; [`world.js`](scene/world.js) builds the walk-based room from [`populate/inventory.json`](populate/inventory.json) for every view; [`main.js`](scene/main.js) the labelled views; [`capture.js`](scene/capture.js) the two-phone walk; [`models.js`](scene/models.js) and `assets*.js` the models |
| [`render.mjs`](render.mjs) | Renders all of them with headless Chrome |
| [`recon_tour.mp4`](recon_tour.mp4), [`recon_tour.gif`](recon_tour.gif), [`recon_overview.png`](recon_overview.png), [`recon_plan.png`](recon_plan.png) | **The real room**, rebuilt as a point cloud from the two-phone walk of 30 November ([`recon/`](recon/README.md)). The fly-through follows the walk at 8× with both phones' frames inset. [`scene/recon.js`](scene/recon.js) draws it |
| [`take2/`](take2/README.md) | **The second walk**, filmed the same day (right `ThrgsDuzFO0`, left `TAVhYo-cam0`) and rebuilt on its own. [`take2/tour.mp4`](take2/tour.mp4) (55 s) follows that walk as a smooth fused mesh with no empty pixels, including the PiPER cell and the 3D printers, then orbits that corner. [`take2/compare.jpg`](take2/compare.jpg) puts real frames beside the mesh rendered from the same pose |
| [`populate/`](populate/README.md) | **Every freestanding object as its own 3-D asset.** [`populate/populate.mp4`](populate/populate.mp4) (87 s) starts from the empty room and puts back the 310 objects that take 2 shows, area by area, with the lab's own CAD wherever it exists. [`populate/inventory.csv`](populate/inventory.csv) lists each one with its position, asset, source and the frame it was read from. 320 walk frames from both phones have solved camera poses in the room, and [`populate/walk_compare.mp4`](populate/walk_compare.mp4) renders the model from each of them beside the frame. The walk also settled five of the open questions below |
| [`atomizer/`](atomizer/README.md) | **The atomizer station from the refined rePowder model** (31 December): a light version of byu-vcl's `vertical-lab/repowder/export` at Mark A, the mat and the walkway line, compared with the stand-in it replaces ([`atomizer/compare.jpg`](atomizer/compare.jpg)), and where Audrey's readings disagree with the room. Only `overview.png` and `floorplan.png` were re-rendered for it |
| [`electrical/`](electrical/README.md) | **The room's electrical setup**, from Sterling's seven shorts of 16 December: an inventory of 98 rows (every disconnect, the transformer, receptacles, switches, conduit runs and cords, with frames, transcript times and positions), drawn into the walk-based model as its own layer ([`overview.png`](electrical/overview.png), [`plan.png`](electrical/plan.png), [`tour.mp4`](electrical/tour.mp4)) and checked against the renovation's sheet E1.0. The transformer is 45 kVA, not E1.0's 30 |

![Overview](overview.png)

![Floor plan](floorplan.png)

## Reading the pictures

- **Solid outline or label: the position is documented** by a drawing, a photo or a camera frame (sources below).
  **Dashed, with ≈: estimated.** The thread record pins down the room or the wall, but not the spot.
- The atomizer enclosure is drawn as it is built: opaque galvanized sheet and clear PVC strip doors. In views from
  above, or looking in from outside, its two free faces are cut down to 1.1 m (a faint ghost shows the full height) so
  that you can see inside.
- The walls nearest the camera are cut down to a low curb, dollhouse style.
- Closet CB158 is not the lab. The plan draws it as a solid block of wall; the overview, and the tour after its
  opening shot, draw it as a faint outline so that the PiPER cell behind it stays in view.
- Numbers on the labels match between the overview and the plan. The plan keeps the Facilities drawing's orientation.
  Its north arrow points page-left, so page-top is east, page-right south, page-bottom west (corridor 101).
- Every label is at least 32 px (24 pt at 96 dpi) on the 1920 × 1080 frame. In the video, the station names are
  46 px and the caption lines 32–34 px.

## The room

- **Interior 25.78 × 31.38 ft**, from the Facilities Revit plan ([`cb154-annotated.pdf`](../../cb154-annotated.pdf)).
  Gage's tape-measured sketch on [#31](https://github.com/vertical-cloud-lab/byu-vcl/issues/31) agrees: 310 × 378 in,
  "almost exactly 700 square feet", "useable height ≈103″".
- **Closet CB158**, which isn't the lab, fills the page-bottom-left corner. Every view draws it as a solid block
  labelled as a closet, which turns into an outline once the camera sets off (the tour, populate.mp4) or where it
  would hide the PiPER cell (the overview, populate's full.png).
- **Doors.**
  - Main entrance: page-bottom wall, from corridor 101.
  - **154-1**: page-left wall. It is kept sealed, because the room beyond is a separate lab (sgbaird,
    [robot-arms#2](https://github.com/vertical-cloud-lab/robot-arms/issues/2)). The PiPER cell now stands in front of it.
  - **154-2**: page-top wall, to room 123.
  - A door on the page-right wall, to 154A.
- **Structure.** A free-standing 19 in pillar sits just outside the enclosure, plus two wall pilasters, all from Gage's
  sketch and the Revit plan.
- **Heights.** The enclosure is drawn **3.2 m** (10.5 ft) tall from outside. The Apr 30 work order says "14x10x9",
  and in a Jun 18 build photo its inside back wall is about 0.91 as tall as its 10.3 ft width ([digital-alloy-lab#142](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/142)),
  so inside it may be about 9 ft. But in the walk's frames t0218_B–t0221_B, whose solved poses put door 154-2's head
  within 4 cm, the sink-side face's sheet runs on above 3.2 m with no top edge in view, and the work order's 14 ft
  length turned out to be 17 ft. 3.2 m is a lower bound. The ceiling has not been measured. It is drawn 4.2 m
  (13.8 ft): pipes on the page-top wall show at 3.3–4.1 m in the same frames, and the dehumidifier hangs above the
  roof. Gage's "useable height ≈103″" is presumably the clearance under the ducts.

## Stations

The pictures draw each station where the 30 November walk puts it. [`populate/inventory.csv`](populate/inventory.csv)
gives every object's position and the walk frames it was read from, and [`populate/README.md`](populate/README.md) how
they were measured. The last column below is the record from before the walk, kept as found; where the walk moved or
settled something, the row starts with **Walk:**.

| # | Station | What it does | Driven by | Where, and the evidence |
| --- | --- | --- | --- | --- |
| 1 | **Ultrasonic atomizer** (AMAZEMET rePowder), 1.36 × 0.86 × 1.60 m with its stack and HMI arm | Melts an alloy rod and atomizes the melt into powder on an ultrasonic plate | Run by hand by the atomizer team. Alloys are picked in [digital-alloy-lab](https://github.com/vertical-cloud-lab/digital-alloy-lab) (BOFN). | **Since 12-31: the refined model** (byu-vcl [`vertical-lab/repowder/export`](https://github.com/vertical-cloud-lab/byu-vcl/tree/e80a925/vertical-lab/repowder/export) at `e80a925`, pinned in [`populate/build_assets.py`](populate/build_assets.py)), placed by Mark A, the floor under its cone: 3.685 m from the page-left wall (Audrey's reading, Dec 29) and 1.15 m from the page-top wall (the model's back wall, from the nearest outlet). The mat in front (edges ≈, dashed) and the walkway line 400 mm in front of Mark A are drawn too. Audrey's 1.73 m to the right wall and 2.74 m ceiling disagree with the enclosure's 5.20 m length and 3.2 m roof: see [`atomizer/`](atomizer/README.md). **Before:** a parametric stand-in at lab-models' envelope, against the page-top wall, its center 3.33 m from the page-left wall (walk frames t0309_B, t0310_B, t0349_B); before the walk, under the chilled-water and power drops (9/28 install photo, 10/01 [`picam-ot2` frame](../images/stream-cam-picam-ot2-720p-2026-10-01.jpg), 9/17 install call). |
| 2 | **Atomizer enclosure**, 17 × 10.3 ft, at least 10.5 ft tall, two strip-curtain doors | Steel booth with exhaust and dehumidified air that keeps metal powder in | Daily SOP; air monitored and streamed from byu-vcl | Page-top-left corner, closed by two galvanized faces. Gage: "The area to the pillar and over to the edge of the red line is about 14' W x 10' D" (#31), but the walk measures 17 ft: frame t0209_B, registered to door 154-2's frame (2.9 px), puts the face toward the sink 5.15–5.20 m from the page-left wall, 0.85 m short of door 154-2 ([`populate/`](populate/README.md#camera-poses-from-the-walk)). The plan's 10.29 ft annotation is the enclosure's depth. Galvanized sheet panels about 2 ft wide with screwed seams, a solid steel ceiling with two LED strips, and one strip doorway in each face. The page-bottom face's is at the free corner, 0.9 ft in from it (Jun–Aug build photos and video, [digital-alloy-lab#142](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/142); [#288](https://github.com/vertical-cloud-lab/byu-vcl/issues/288) photos), about 4.3 × 7 ft: two panels wide with two transom panels over it, framed in galvanized trim (Jun 18 build photo; the walk at 1:13). The face toward the sink has its doorway at the wall end instead, 0.55–2.25 m from the page-top wall with its head at 2.3 m (rays from the walk's solved poses at 3:37–3:39). The strips are clear PVC, about 8 in wide at 50% overlap, hung to the floor from a bolted galvanized bar on the inside face (the walk at 1:32–1:34; Aug 19 build photo). See [`populate/enclosure_compare.jpg`](populate/enclosure_compare.jpg). |
| 3 | Heat exchanger (chiller loop) | Closed cooling loop between building chilled water and the atomizer | Part of the rePowder | At the desk's right end, front-left of the atomizer. Sources: 9/28 frames, 10/01 frame. |
| 4 | Gas cylinders | Process gas, chained to a wall rack (two-cylinder limit, [PR #271](https://github.com/vertical-cloud-lab/byu-vcl/pull/271)) | Atomizer SOP | **Walk:** **three** cylinders in a three-place rack, two argon (5N) and a maroon one with a teal cap, between the atomizer's vacuum pump and the corner; the last ends 0.19 m from it (t0309_B). Before the walk: page-top wall, right of the atomizer and its pump, next to the x = 14 face. **Two** dark-blue cylinders in a two-place rack since at least 10-21 ([`p6Itg-ngMZA`](https://www.youtube.com/watch?v=p6Itg-ngMZA) thumbnail; 11-11 photo, [digital-alloy-lab#163](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/163)). One on 10/01. |
| 5 | Nilfisk CFM 118EXP vacuum, 24 × 24 × 42 in | Explosion-proof (ATEX) powder clean-up | Atomizer SOP | On wheels. Along the page-left wall on 10/01; parked beside the argon cylinders on 11-11 ([digital-alloy-lab#163](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/163)), which is where it is drawn. |
| 6 | Consumables desk (sit-stand) | Plates, crucibles and tools | Atomizer SOP | Against the page-top wall, its left end at the page-left wall, a carton on that end. Sources: #288 photos (10-20), 9/28 frames. |
| 7 | Prep table | Charges, nozzles, the ultrasonic stack | Atomizer SOP | Against the enclosure's page-bottom face. Source: 10/01 frame. |
| 8 | Powder storage cabinet | Powders, rods, cups; on its way to becoming a desiccant dry box | [#288](https://github.com/vertical-cloud-lab/byu-vcl/issues/288) | Inside the enclosure ("powder bags in the top shelf of metal cabinet within the enclosure", [PR #232](https://github.com/vertical-cloud-lab/byu-vcl/pull/232)). On 10/01 and 10-20 it stood against the page-bottom face; William's 10-21 photo (PR #232) has its back on the page-left wall beside the desk's end, where it is drawn. |
| 9 | ≈ Quest Dual 155 dehumidifier | Dries the enclosure air | Humidity logged by the AirGradient | Hung on threaded rod and strut channel just above the roof, its condensate pump on the strut ([`w02MRlZhpNk`](https://www.youtube.com/watch?v=w02MRlZhpNk) thumbnail, 9/29). Where on the roof is not recorded. |
| 10 | AirGradient ONE "CB 154" | PM2.5, CO₂, temperature, humidity | AirGradient dashboard; the weekly safety review | **Walk:** on top of the heat exchanger (t0339_B). Inside the enclosure since 9/29. This is the only monitor ([#305](https://github.com/vertical-cloud-lab/byu-vcl/issues/305)). Its exact spot there is unrecorded ([PR #247](https://github.com/vertical-cloud-lab/byu-vcl/pull/247)). On 9/29 Sterling planned "near that prep table, or maybe even on top of or below the atomizer" ([digital-alloy-lab#131](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/131)); it has read about 5 °C above the room since. |
| 11 | ≈ Enclosure camera `picam-ot2` (Pi Zero 2 W) | Livestreams the enclosure (144p, pixelated) | [stream cams](../stream-cams.md), streamingLambda | Ceiling height, upside down, near the enclosure's free corner. The mount is inferred from the 10/01 frame; a USB lead runs up the corner panel there (#288 photo, 10-20). Offline since 11-09. |
| 12 | ≈ Atomizer transformer | Feeds the atomizer; keep 7.5 in clear | Facilities | A dark grey vented steel box with two conduits into its top, between the page-left wall, the pillar, the enclosure and door 154-1's swing (jss265, robot-arms#2). Camera fits to the cell's 10-09 frames put its room-facing side about 0.8 ft short of the PiPER cell. Its size is drawn between two readings: about 0.55 m wide from the 9/1 video thumbnail ([`Kv9DT3Vo0GE`](https://www.youtube.com/watch?v=Kv9DT3Vo0GE)), about 1 m from the cell's frames. |
| 13 | **PiPER arm cell + A1 mini "Thumbelina"** | 6-axis arm in a 48 in PVC-and-canvas cell. It tends the printer and rehearses CubXL vial loading on a mock-up plate. | [robot-arms](https://github.com/vertical-cloud-lab/robot-arms) (`@claude` over Tailscale); prints via `@claude-print` | Spot D: the corner of the page-left wall and closet 158, flush on the closet's block wall, its back over sealed door 154-1 (robot-arms#2, [#38](https://github.com/vertical-cloud-lab/robot-arms/issues/38), [#61](https://github.com/vertical-cloud-lab/robot-arms/issues/61); camera fits to the cell's own frames, 11-02 to 11-20). Since about 10-23 it has stood on a pine table with X-braced legs, with a yellow E-stop on the front-right leg (jss265's photo, 10-26, [robot-arms PR 9](https://github.com/vertical-cloud-lab/robot-arms/pull/9)). Both fixed cameras ride the posts on the enclosure side. Contents as the front cam shows them at 2026-11-29 23:55 MST ([live broadcast](https://www.youtube.com/watch?v=h5TJ0nLUljU)): the A1 mini against the block wall with its AMS lite behind it toward the door, the arm in the middle, the black mock-up of the CubXL deck, a large open carton at the back, and no canvas on the block-wall side. |
| 14 | **CubXL + EZstat Pro** (740 × 605 × 488 mm frame) | Open-hardware pipetting gantry with capper and stirrer, plus a potentiostat for electrochemistry | CubOS on the CubXL Pi; `@claude` in byu-vcl over Tailscale | The corner end of run A, within about 0.3 m of the mitre, under the open shelves; its controller and the beige EZstat Pro beside it on the mitre ([#133](https://github.com/vertical-cloud-lab/byu-vcl/issues/133) photos 9/25 and 10/08; 10/22 deck frames). Ran through 11-24 ([#348](https://github.com/vertical-cloud-lab/byu-vcl/issues/348)). |
| 15 | **Opentrons OT-2**, 63 × 57 × 66 cm, blacked out with cardboard | Pipetting robot for colour-mixing and precipitation plates | [digital-wetlab](https://github.com/vertical-cloud-lab/digital-wetlab) protocols; `@claude` drives it through the CubXL Pi ([#349](https://github.com/vertical-cloud-lab/byu-vcl/issues/349)) | Run B's entrance end, between the shutter and the entrance door frame, back to the wall ([#33](https://github.com/vertical-cloud-lab/byu-vcl/issues/33) photo, 9/10; Gage's Feb photos, [#7](https://github.com/vertical-cloud-lab/byu-vcl/issues/7)). Its USB link to the CubXL Pi since 11-17 (#349) keeps it within cable reach. No lid camera since 11-10. |
| 16 | Lab PCs | The CAEDM workstation, plus the Windows 7 PC that runs the potentiostat | People. The EZstat PC is reached by RDP from the CubXL Pi ([#231](https://github.com/vertical-cloud-lab/byu-vcl/issues/231)). | Run B in front of the shutter, from the corner outward: a small tower with a box on it, one monitor facing the room, a mini-tower toward the OT-2 (robot-arms#2 photo B, 9/22). The EZstat's Windows 7 PC has never been photographed, so which tower is which is unknown. |
| 17 | **Powder doser** | Doses powder with an auger onto a 0.1 mg A&D balance, in closed loop | [powder-doser](https://github.com/vertical-cloud-lab/powder-doser), `@claude` over Tailscale to its Pi | **Walk:** on its HR-100A balance on the prep table inside the enclosure, back to the page-bottom face, as guessed (t0365_A, t0381_B). Back in CB154 since 10-05 ([powder-doser#144](https://github.com/vertical-cloud-lab/powder-doser/issues/144)). Its own camera dates the next move. The whiteboard bench is behind it on 10-07, 10-11 and 10-15 (and PR #176, Oct 5). The camera was taken down by hand on 10-21. From 10-26 to 11-24, the last broadcast with a thumbnail (e.g. [`liMkVvcyzsQ`](https://www.youtube.com/watch?v=liMkVvcyzsQ), [`PLAZPbU97ao`](https://www.youtube.com/watch?v=PLAZPbU97ao)), it sits on a white top with galvanized sheet right behind it, seams and screws like the enclosure's. CB154 has no hood, so it is drawn on the prep table inside the enclosure, back to the page-bottom face. That spot is the best guess; see open questions. |
| 18 | Sink + eye-rinse counter | Hand-wash after powder work, eye-rinse hose | Facilities | "Counter with sink and eye rinse system on the south wall" (#31). It runs between the page-top corner and the page-right door (robot-arms#2 photo C; 38-a/b photos; PiPER wrist-camera frame, 11-04). |
| 19 | **Bambu Lab H2D "Théoden"** | Two-nozzle printer | Prints sent via `@claude-print` | **Walk:** on a black-top bench with a wood cabinet beside the PiPER cell, toward the enclosure (t0417_A, t0425_A, t0423_B). Until the walk the record put it in CB 152A: me-madsen on [#132](https://github.com/vertical-cloud-lab/byu-vcl/issues/132) (06-22), the maintenance tracker [#181](https://github.com/vertical-cloud-lab/byu-vcl/issues/181) (10-05), and its own camera's yellow walls. |
| 20 | **Bambu Lab A1 mini**, the second one | Printer | Prints sent via `@claude-print` | **Walk:** at the far end of the benches under the whiteboard, 6.45–6.85 m down the page-right wall by rays from the posed frame t0080_B (t0033_B, t0079_B). Presumably "Tinkerbell", which the record put in CB 152A. |

Everything else in the room is drawn from the walk too: the built-ins (the L-desk with its open shelves, the shutter,
the whiteboards, the sink counter and the wall fittings) and every freestanding object, 310 of them, down to the
bottles on the shelves and the tools on the counters. [`populate/README.md`](populate/README.md) describes them and
[`populate/inventory.csv`](populate/inventory.csv) lists them.

**Cameras and Pis in the scene:**
- `picam-ot2` in the enclosure (11).
- The CubXL's Pi 5 and its deck camera, on the CubXL.
- The PiPER cell's front camera and back camera, both on its enclosure-side posts, looking into the cell and out of
  its open front. Each Pi 5 sits on a plywood square at the foot of its post. The wrist cameras ride on the arm.
- The doser's Pi Zero 2 W camera, on a pole.

The atomizer's "panel" and "HMI" Pi 5s are in the lab, but their spot isn't recorded and no camera is mounted on
the machine yet, so they aren't drawn.

## Not in the pictures, and why

- **Fume hoods: CB154 has none.**
  - [#29](https://github.com/vertical-cloud-lab/byu-vcl/issues/29): "Installing a fume hood (even tied to general exhaust) is not possible due to university liability concerns."
  - Fume work goes to the Dillon lab hood ([#195](https://github.com/vertical-cloud-lab/byu-vcl/issues/195)); [digital-wetlab#80](https://github.com/vertical-cloud-lab/digital-wetlab/issues/80) still says so on 11-16.
  - The two auction hoods ([#75](https://github.com/vertical-cloud-lab/byu-vcl/issues/75)) never show up in the record.
- **The OT-2 lid camera and its Pi** left for the Borys lab at the University of Utah on 2026-11-10 ([digital-wetlab#92](https://github.com/vertical-cloud-lab/digital-wetlab/issues/92)).
- **The vertical-lab design** ([#303](https://github.com/vertical-cloud-lab/byu-vcl/issues/303) and its follow-ups) is not drawn:
  - Kardex/Modula vertical lift modules, MiR250s, UR arms, gloveboxes, viewport cameras, security cameras;
  - the floor-space layouts in [#406](https://github.com/vertical-cloud-lab/byu-vcl/pull/406).
- **Planned but not done yet** (punch list [#288](https://github.com/vertical-cloud-lab/byu-vcl/issues/288) and later threads):
  - the corner table and shelves;
  - ESD-coat hooks at the enclosure;
  - the Class D extinguisher's wall mount;
  - the PiPER's overhead camera;
  - the real CubXL beside the PiPER ([#266](https://github.com/vertical-cloud-lab/byu-vcl/issues/266) is a plan);
  - a second AirGradient.
- **Elsewhere:** the drop tower (CB 152A), the spare Pi 5s (Sterling's office), and SEM prep (polishing lab CB 104, and the microscopy facility).
- **Exhaust duct runs:** a round collar on the roof with spiral flex duct rising to the building ducts shows in the
  9/1 video thumbnail, but nothing records where, so it isn't drawn.

## Open questions (a quick look in the room would settle them)

**Update, 1 December: the second two-phone walk answers 1, 2, 3 (the AirGradient) and 5** ([`populate/README.md`](populate/README.md#what-the-walk-settled)). The doser is on the prep table inside the enclosure; the "table" under the whiteboard is two black-top benches on open wood shelves; the AirGradient sits on the heat exchanger; and the H2D is in CB154, beside the PiPER cell. For 4, the frames show roughly 0.8–1 m of block wall between the enclosure and door 154-2, which agrees with the October photos rather than the plan. Since 5 December every view draws the walk's answers.

**Update, 2 December: 4 is measured.** Camera poses solved from the walk put the enclosure's face 5.15–5.20 m (17 ft) from the page-left wall and leave 0.85 m (2.8 ft) of block wall before door 154-2's frame, in line with the 10-22 photos. `scene/lab.js` now draws the enclosure 17 ft long, with that face's strip door at the wall end. **Update, 16 December:** two frames of the electrical shorts, posed on door 154-2, put that corner about 0.3 m further along (some 0.5 m of block wall), and counting blocks agrees. So do the walk's own poses of `t0229_B` and `t0209_B`, once `t0209_B`'s pose is applied to the frame it was solved on (phone B frame 2075, not the 2083 that `take2/frames.csv` now lists): see [`electrical/corner.jpg`](electrical/corner.jpg). The model is unchanged until a tape measure confirms it ([`electrical/README.md`](electrical/README.md#camera-poses)). **Update, 31 December:** Audrey's readings at the atomizer put the left wall 3.685 m and the right wall 1.73 m from Mark A, so the walls are 5.415 m apart, between the walk's 5.20 m and the shorts' 5.48 m. Her ceiling, about 2.74 m, is also under the 3.2 m the walk gives the roof. Neither is applied yet ([`atomizer/README.md`](atomizer/README.md#where-it-stands-audreys-readings-against-the-tours-room)).

1. **Which side of the enclosure's steel is the powder doser on?** From 10-26 it stands on a white top against
   galvanized sheet. It is drawn on the prep table inside; a white table against the outside of a face is the
   alternative. Its camera has been down since 11-28.
2. **Is the table under the whiteboard still there?** It was a light-wood sit-stand desk in February and a white
   bench in October. The L-desk corner itself is now confirmed by Gage's Feb 4 walk-in video.
3. **Exact spots for the estimated items:** the AirGradient's spot inside the enclosure, where the dehumidifier and
   the exhaust collar sit on the roof, the transformer's width, and the ceiling height.
4. **How much page-top wall is there between the enclosure and door 154-2?** The 10-22 photos of the PiPER cube being
   built show only about 1.6–2.9 ft there, with two grey disconnect switches and a trash can. The model has 5.9 ft:
   the enclosure is 14 ft wide (#31) and the door is placed from the Facilities plan. One of the two is off.
   The two-phone walk sharpens this but doesn't settle it (1 December). Its 1:14 frame looks square at door 154-2. It
   puts the enclosure's corner about 2.6–3.5 ft left of the door frame, and the room's south-east corner about
   1.4–2.1 ft right of it, so the face would be about 16.5–18 ft from the north wall. The Jun 18 build photo,
   taken from that face's doorway with a 13 mm-equivalent ultra-wide, spans the north wall's 10.3 ft at about 15 ft,
   which puts the doorway about 13–15 ft from the north wall. A tape measure from the north wall to the face, and from
   the face to door 154-2, would settle it. *Measured on 2 December from the walk's solved camera poses: the face is
   5.15–5.20 m (17 ft) from the north wall, 0.85 m (2.8 ft) of block wall before door 154-2, which the model now
   draws. A tape measure would still confirm it.*
5. **Is the H2D really still in CB 152A?** The latest record says so, but no photo after June shows its surroundings.

## Filming the lab with two phones

![Two-phone capture walkthrough](capture.gif)

For a 3-D reconstruction of CB154 before the 3-D scanner arrives (Slack, 2026-11-30). One person carries two
identical phones, both aimed at the same spot, along a loop through the room and the enclosure. Top: what each phone
records. Middle: both audio tracks, with the tongue clicks that line them up. Bottom: the steps, and the room from above
with the walker, both view cones and the path. The real walk takes about 15 minutes. The path is `KEYS` in
[`scene/capture.js`](scene/capture.js). It was re-routed on 5 December through the room as the 30 November walk
placed it, because the old path ran through about 40 of the objects the walk added. It now keeps clear of every
object's footprint, with chairs and stools taken as round. The tightest spot is between the tall carton beside the
H2D bench and the grey office chair at the island, where the walker brushes the carton. In the room from above,
CB158 is drawn as an outline so that the PiPER corner behind it stays in view.

**The phones: the lab's three Samsung Galaxy A12s**, each with 32 GB of storage
([#40](https://github.com/vertical-cloud-lab/byu-vcl/issues/40#issuecomment-3969413708)). Since February one has
been the corner time-lapse camera. If it still is, leave it running and film with the other two. What the A12
means for this:
- **1080p at 30 fps is its maximum.** It has no 4K.
- **It has no optical stabilization, and its Camera app has no video stabilization setting.** That suits a
  reconstruction, because stabilization crops and warps each frame by a different amount.
- **Its Camera app can't fix exposure or white balance for video.** Pro mode, the one that sets ISO and white
  balance, takes photos only. In Video mode the only lock is focus: tap and hold while recording. (Samsung's A12
  manuals: [SM-A125U](https://ss7.vzw.com/is/content/VerizonWireless/samsung-galaxy-a12-ug), pp. 40–41, and
  [SM-A125F](https://org.downloadcenter.samsung.com/downloadfile/ContentsFile.aspx?CDSite=UNI_PK&OriginYN=N&ModelType=N&ModelName=SM-A125F%2FDS&CttFileID=8135062&CDCttType=UM&VPath=UM%2F202105%2F20210513143017967%2FSM-A125F_UM_EU_RR_Eng_Rev.1.0_210513.pdf),
  pp. 29–31.)

So film with [Open Camera](https://play.google.com/store/apps/details?id=net.sourceforge.opencamera) (free, open
source). Every menu name, icon and default below was checked against its [help](https://opencamera.org.uk/help.html)
and its [source](https://sourceforge.net/p/opencamera/code/) on 2026-11-30. Set it up the same way on both phones.

**How much the settings matter: less than how you move.** The 3-D shape comes from slow, overlapping views taken
while sidestepping. The settings mostly decide how even the colours look. In order:
1. **Focus locked: worth doing.** A lens that hunts for focus mid-walk blurs frames.
2. **Exposure lock and a fixed white balance: nice to have.** Without them the shape still comes out, but the splat
   shows patches of different brightness and colour.
3. **Everything else: leave it.** Open Camera's defaults are already right (stabilization off, audio on, 30 fps),
   or the setting doesn't matter here.

Open Camera has two menus. The **gear** icon opens Settings, and the **three dots (⋮)** open a quick popup menu.
Both are on the edge of the camera screen. Switch to video first, with the small video-camera icon next to the
shutter button.

**Once, in Settings (gear):**
- *Video settings… → Video resolution:* the 1920x1080 entry. It is probably selected already, since that is the
  A12's maximum.
- Leave the rest of *Video settings…* alone, because the defaults are what we want:
  - *Enable digital video stabilization* is off.
  - *Record audio* is on, for the tongue clicks that line the two videos up.
  - *Audio source* stays on its default, the same on both phones. Its other choices are Android's recording
    presets, which can add processing such as automatic gain control.
  - *Video frame rate (approx)* is at the very bottom, under *Debugging options*. Leave it on *default*, which is
    30 fps.
- Optional: *Video settings… → Lock screen when recording video* on. Stray touches then can't refocus the phone or
  stop the take. The catch is that you have to swipe the screen before you can press stop.
- Not needed: *Lock photo/video orientation*, *Anti-banding* and *Camera API* (below).
  - A clip keeps the orientation the phone had when you pressed record, so just hold both phones sideways.
  - *Anti-banding* only appears if the phone offers it, and its automatic default is fine.
- **Stay on the main (1×) camera, and don't zoom.**
  - Open Camera may not see the A12's ultra-wide at all, because Samsung decides which lenses other apps get. That
    camera is only 5 MP in any case.
  - The 1× sees about 66° across in landscape video. Stand a little further back than you would with an
    ultra-wide, and make more passes.
  - Phones bought in the US are the SM-A125U (*Settings → About phone* shows the model). Its main camera is
    16 MP, f/1.8, with a 78° diagonal view
    ([Samsung spec sheet](https://image-us.samsung.com/SamsungUS/samsungbusiness/pdfs/spec-sheet/Galaxy-A12-Series-Spec-Sheet-V2.pdf)).
    The 48 MP figure quoted online is for the international model, whose view is about the same.

**Before each take, on both phones, in this order:**
1. **Focus: Locked** (⋮ menu). Near the top of the menu is a row of focus icons with no labels.
   - Tap the plain closed padlock. The menu closes and a message on screen says *Focus Locked*.
   - If the message names another mode, open ⋮ again and try the next icon.
2. **White balance** (⋮ menu). Scroll down to *White balance…* and tap it to open the list.
   - Pick *Fluorescent*, or whichever preset makes the whiteboard look white.
   - Use the same preset on both phones, never *Auto*.
3. **Focus once.** Aim both phones at the same mid-brightness spot about 1.5 m (5 ft) away and tap it on each
   screen. Focus then stays there until the screen is tapped again.
   - With this lens, focus at 1.5 m keeps everything from roughly 0.8 m to the far wall sharp enough for 1080p.
   - So don't film anything closer than about 0.8 m.
4. **Exposure lock, last** (main screen, not a menu). Still aimed at that spot, tap the open padlock with a small
   −/+ badge in its corner. It closes.
   - Don't confuse it with step 1's padlock. That one is in the ⋮ menu and has no badge.
   - If the icon isn't there, tick *Settings → On screen GUI… → Show auto exposure lock icon* (on by default).
   - If that is ticked and the icon is still missing, the phone can't lock exposure. Film anyway.
5. **Check.** Swing each phone from the floor up to a ceiling light. If its preview gets brighter or darker, or
   changes colour, that phone's lock isn't holding. Then record a 10-second test clip on each and play it back,
   listening for the clicks.
6. **Recheck between takes.** Open Camera drops the exposure lock whenever the camera restarts: when the app is
   closed, when the phone sleeps, or when some settings are changed. It remembers *Focus Locked* and the white
   balance preset. If the badged padlock is open again, redo steps 3–4.

**Optional, only if Settings lists *Camera API*.** It is near the bottom of Settings, under *Misc*. Open Camera
lists it only if the phone reports enough Camera2 support. Many budget phones don't, so the A12 may not show it at
all, and everything above works without it.
- Choosing *Camera2 API* restarts the app and adds manual ISO and shutter. Tap the exposure icon on the main screen
  (a square split corner to corner, with − and +). In its top row, pick *M* or any ISO other than *AUTO*, and
  sliders for ISO and shutter appear.
- Set the shutter to 1/120 s, then raise the ISO until the room looks normally bright. That fixes the exposure
  outright, so step 4 isn't needed. It also blurs less than the 1/30–1/60 s that auto exposure usually picks
  indoors.
- Use 1/120 or 1/60 s, not other values. Lights on 60 Hz mains flicker 120 times a second, and those two shutter
  times each span whole flicker cycles, so they don't band.
- If anything misbehaves under Camera2, switch back.

**No time to install anything?** Use Samsung's own Camera app.
- Pick *Video*, 16:9 at FHD, and 1×.
- Start recording, then tap and hold on the subject to hold the focus.
- Exposure and white balance will still drift with the scene. The reconstruction tolerates some drift, but it shows
  up as patches of different colour and brightness in a splat, so Open Camera is better.

**On iPhones, if you use those instead:**
- Film 4K at 30 fps.
- Under *Settings → Camera → Record Video*, turn *Lock Camera* on. Turn *Auto FPS*, *Enhanced Stabilization* and
  *HDR Video* off.
- Press and hold on the screen until *AE/AF LOCK* shows.
- The 0.5× lens sees whole machines inside the enclosure.

**For either kind of phone:**
- Put both phones in airplane mode or Do Not Disturb, and charge them.
- Check storage. 1080p30 takes roughly 0.1–0.15 GB a minute, so about 2 GB each for the walk; 4K30 takes about
  0.2–0.4 GB a minute.
- Turn every light on.

**While filming:**
- **Mark the start and end of every take with tongue clicks.** With a phone in each hand you can't clap, so
  click your tongue instead (Ronnie, [PR 441](https://github.com/vertical-cloud-lab/byu-vcl/pull/441)).
  - With both phones recording and held still, click three times, about a second apart. Do it again at the end.
  - Click loudly, and stay quiet for a second before and after.
- Move, don't pan. Sidestep past benches and walk arcs around each station. Turning on the spot gives the
  reconstruction no depth to work from.
- Keep the phones about 50–60 cm apart, a little wider than your shoulders. With arms spread to 1.5 m, two
  phones 1 m from a machine see it about 75° apart, too far for their frames to be matched reliably. At 60 cm
  it is about 33°.
- Go slowly: half walking speed, and slower still when turning. Blur is the most common failure.
- Film from three heights: chest height, high and looking down, and low looking across and under.
- Keep filming through the strip doors, with the strips held aside. Go in by one door and out by the other, so
  the walk closes a loop. Enter the enclosure only with the atomizer idle, under its usual rules.
- Keep the scene still: nobody else walking through, screens static, nothing running.
- Linger on the [open questions](#open-questions-a-quick-look-in-the-room-would-settle-them) above: the
  doser and the steel behind it, the table under the whiteboard, the AirGradient, the dehumidifier and exhaust
  collar on the roof, the transformer, the stretch of wall between the enclosure and door 154-2, and the ceiling.
- Finish where you started.

The clicks matter least of these. The lab is static, so the usual reconstruction tools (COLMAP, then a mesh or
Gaussian splat) treat every frame as its own photo and don't need the two videos in step. The sync starts to pay
off if the phones are fixed to a bar at a measured spacing. Then each pair of frames has a known baseline, which
gives true scale. It also pays off if something moves.

### Lining up the two videos: the marks are tongue clicks, not claps

For whoever processes the videos. [`sync/sync_clicks.py`](sync/sync_clicks.py) does all of this:

```bash
pip install -r sync/requirements.txt     # and ffmpeg
python sync/sync_clicks.py phoneA.mp4 phoneB.mp4 --out sync --pairs 15
```

It writes `sync.json` with B's offset and clock drift, `sync.png` to check them by eye, and `sync_pairs.csv`, which
pairs every 15th frame of A with the frame of B taken at the same moment.

- **Each take has three tongue clicks at the start and three at the end.**
  - A tongue click lasts about 3 ms, with most of its energy at 2–4 kHz and some near 10 kHz ([Thaler et al.
    2017](https://doi.org/10.1371/journal.pcbi.1005670)).
  - It is quieter than a clap, so it won't be the loudest thing in the track: footsteps and the strip doors can be
    louder. The script looks for it at 1.5–6 kHz, where footsteps and the room's hum are weak.
  - A footstep has a low thud and a tongue click doesn't. The script rejects any candidate with a thud.
  - A tap on one phone's screen is loud on that phone only. The script only counts a click that both phones
    heard.
- **The clicks aren't needed to line the videos up.** The walker carries both phones, so both hear the same
  footsteps and room for the whole walk.
  - The script matches the two tracks in 20 s windows across the take, and fits a straight line through the
    matches. That gives the offset, and the drift between the two phones' clocks.
  - Each set of three clicks is then lined up on its own. It should sit within a millisecond or two of the line.
  - If the clicks are too quiet to find, the script says so and still uses the room sound.
- **Pair frames by timestamp, never by frame number.** Phones film at a variable frame rate. The CSV does this.
- **The result lines up the audio.** It assumes each phone keeps its own sound and picture in step, as phones
  normally do.

Tested only on synthetic takes ([`sync/synth_pair.py`](sync/synth_pair.py)), not on the real phones yet. Each
synthetic take has footsteps, strip doors, a tap on each phone's screen, AAC audio as a phone records it, phone B
starting late, and B's clock drifting.

| Take | Offset error | Drift found (true) | Clicks |
| --- | --- | --- | --- |
| 3 min, clicks well above the room | 0.8 ms | +40.3 ppm (+40) | all 6 found, each within 0.6 ms |
| 15 min, clicks only ~10 dB above the room | 0.7 ms | −34.97 ppm (−35) | not found, and said so; the room sound alone did it |

A frame lasts 33 ms, so both errors are about 1/40 of a frame or less. [`sync/demo.png`](sync/demo.png) is the 3-minute take:

![Synthetic take lined up on its tongue clicks](sync/demo.png)

## How it was built

- **Sources.** Positions come from the written record and photos only. Nobody walked the room for this, and nothing
  in the lab was moved or touched; the research was read-only.
  - The main sources: the Facilities plan; Gage's sketch (#31); the [9/17 install call](../meetings/2026-09-17-repowder-install/transcript.md); the #288 punch list.
  - Photos: jss265's annotated spots A–E (robot-arms#2), the 10/01 enclosure camera frame, and the PiPER wrist and front camera frames.
  - Later threads in byu-vcl, digital-alloy-lab, robot-arms, powder-doser and digital-wetlab.
- **Livestream thumbnails (added 30 November).** YouTube refuses player extraction from a CI runner, but the
  channel listing and the `i.ytimg.com` thumbnails come through. A live broadcast's thumbnail is refreshed as it
  runs, so the PiPER front cam's (`h5TJ0nLUljU`, live since 11-20) is a frame from 2026-11-29 23:55 MST. Of the 778
  broadcasts listed, the useful ones were:
  - PiPER front cam: the cell's contents as of last night.
  - PiPER gripper wide cam, 11-05 11:37 and 17:03 MST: looking out of the cell's open front across the room. These
    show people (pixelated by the stream), so they are cited here, not copied into the repo.
  - Powder doser cam `picam-d1pr`, a broadcast every few hours from 07-30 to 11-24: what stands behind the doser on
    each date.
  - The lab's other uploads: the 9/1 construction update (transformer, roof duct), the 9/29 dehumidifier video, and
    the October–November atomizer runs (two argon cylinders from 10-21).
  - The enclosure camera's own broadcasts (10-01 to 11-09) have no thumbnails, so the 10/01 720p frame is still the
    only full view inside the enclosure.
- **Camera match (added 30 November).** [`match.mjs`](match.mjs) renders the scene from a real camera's pose and lays
  that camera's frame over it, with the room's floor lines, the enclosure outline and every footprint drawn on top.
  It is how the PiPER cell's contents were placed against the live frame, and how the enclosure layout was checked
  against the 10/01 frame. That lens has strong barrel distortion, so the frame is undistorted first (its last
  argument, radial k₁ ≈ −0.2 on the half-diagonal). Even so, that frame only pins the enclosure's layout to about a
  foot: the camera's exact pose isn't known, and the room has few straight edges in view to solve it from. It is also the tool to check this model against the two-phone walkthrough once
  that exists.
- **Sizes.** Envelopes come from vendor specs where one exists, and the shapes between are simplified:
  - rePowder 1000 × 800 × 1600 mm (O&M manual);
  - CubXL frame 740 × 605 × 488 mm (Genmitsu PROVerXL 4030 V2);
  - OT-2 63 × 57 × 66 cm;
  - A1 mini 347 × 315 × 365 mm;
  - PiPER cell 48 in cube on 48 × 48 in plywood ([robot-arms#38](https://github.com/vertical-cloud-lab/robot-arms/issues/38));
  - Nilfisk 24 × 24 × 42 in;
  - sink counter 1840 mm clear.
- **No vendor CAD.** Onshape wasn't used: its REST API has returned HTTP 402 since 2026-10-29. The boxes are close
  enough at room scale.
- **Rendering.** three.js r170 in headless Chrome, using SwiftShader WebGL, since the runner has no GPU and no Blender.
  `render.mjs` serves `scene/`, screenshots each view at 1920 × 1080, and encodes the frames with ffmpeg (H.264,
  CRF 20).

```bash
cd docs/lab-tour
npm ci
python3 populate/build_assets.py # the CAD the room is drawn with, into populate/assets/ (git-ignored; pip install cascadio trimesh pyyaml)
node render.mjs                  # everything; or: node render.mjs overview | plan | tour | capture
# CHROME=/path/to/chrome FFMPEG=/path/to/ffmpeg WORKERS=3 FPS=30 node render.mjs

# camera match: x, y in feet (plan), h in metres, yaw in the plan (0 = page-right, 90 = page-down),
# pitch < 0 looks down, vfov in degrees; hide=<station ids>; lines=0 drops the overlay lines
node match.mjs photo.jpg out.png "x=4.15&y=17.65&h=2.06&yaw=218&pitch=-36&vfov=76&lines=0" 0.5
node match.mjs ../images/stream-cam-picam-ot2-720p-2026-10-01.jpg out.png \
  "x=13.8&y=10.1&h=2.6&yaw=224&pitch=-37&vfov=56&hide=roomcam" 0.6 - -0.2   # opacity, no side-by-side, k1
```

**To move something,** edit its row in [`populate/inventory.py`](populate/inventory.py), run it to rewrite
`inventory.json` and `inventory.csv`, and re-render; every view draws from those files.
- Positions are in metres from the inside corner of the Facilities plan's page-top and page-left walls.
- A station's label, highlight and tour stop follow the objects listed in its `items` in [`scene/lab.js`](scene/lab.js).
  Its caption and driver are there too. Set `est: true` on a station whose spot no frame pins down.
- The tour's stops, captions and camera angles are in `TOUR` in the same file.
