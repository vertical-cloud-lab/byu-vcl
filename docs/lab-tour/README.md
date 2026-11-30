# Lab tour: CB154 as it is on 29 November 2026

A true-scale 3-D model of the Vertical Cloud Lab's room, CB154 in the Clyde Building, built for Sterling's MRS
talk ([#434](https://github.com/vertical-cloud-lab/byu-vcl/issues/434)). It shows the lab as it is now, not the
vertical-lab design: nothing that isn't in the room today, and no people.

| File | What |
| --- | --- |
| [`overview.png`](overview.png) | Three-quarter overview, every station labelled (1920 × 1080) |
| [`floorplan.png`](floorplan.png) | Top-down floor plan with the same numbers (1920 × 1080) |
| [`tour.mp4`](tour.mp4) | 29.5 s fly-through, 30 fps, 1080p: seven stops, each with a one-line caption of what it does and what drives it |
| [`capture.gif`](capture.gif), [`capture.mp4`](capture.mp4) | How to film the lab with two phones for a 3-D reconstruction (31.6 s; GIF 800 px at 8 fps, MP4 1280 × 1014 at 20 fps). See [Filming the lab with two phones](#filming-the-lab-with-two-phones) |
| [`scene/`](scene) | The three.js scene: [`lab.js`](scene/lab.js) holds every position, size and caption; [`models.js`](scene/models.js) the simple models; [`main.js`](scene/main.js) the three views; [`capture.js`](scene/capture.js) the two-phone walk |
| [`render.mjs`](render.mjs) | Renders all of them with headless Chrome |

![Overview](overview.png)

![Floor plan](floorplan.png)

## Reading the pictures

- **Solid outline or label: the position is documented** by a drawing, a photo or a camera frame (sources below).
  **Dashed, with ≈: estimated.** The thread record pins down the room or the wall, but not the spot.
- The atomizer enclosure's steel walls are drawn see-through so you can see inside. Its real walls are opaque
  galvanized sheet.
- The walls nearest the camera are cut down to a low curb, dollhouse style.
- Numbers on the labels match between the overview and the plan. The plan keeps the Facilities drawing's orientation.
  Its north arrow points page-left, so page-top is east, page-right south, page-bottom west (corridor 101).
- Every label is at least 32 px (24 pt at 96 dpi) on the 1920 × 1080 frame. In the video, the station names are
  46 px and the caption lines 32–34 px.

## The room

- **Interior 25.78 × 31.38 ft**, from the Facilities Revit plan ([`cb154-annotated.pdf`](../../cb154-annotated.pdf)).
  Gage's tape-measured sketch on [#31](https://github.com/vertical-cloud-lab/byu-vcl/issues/31) agrees: 310 × 378 in,
  "almost exactly 700 square feet", "useable height ≈103″".
- **Closet CB158**, which isn't the lab, fills the page-bottom-left corner. It is drawn with a grey roof.
- **Doors.**
  - Main entrance: page-bottom wall, from corridor 101.
  - **154-1**: page-left wall. It is kept sealed, because the room beyond is a separate lab (sgbaird,
    [robot-arms#2](https://github.com/vertical-cloud-lab/robot-arms/issues/2)). The PiPER cell now stands in front of it.
  - **154-2**: page-top wall, to room 123.
  - A door on the page-right wall, to 154A.
- **Structure.** A free-standing 19 in pillar sits just outside the enclosure, plus two wall pilasters, all from Gage's
  sketch and the Revit plan.
- **Heights.** The walls are drawn 10 ft tall and the enclosure 8 ft (planned "14x10x9", #31). Neither the ceiling
  nor the as-built enclosure height has been measured.

## Stations

| # | Station | What it does | Driven by | Where, and the evidence |
| --- | --- | --- | --- | --- |
| 1 | **Ultrasonic atomizer** (AMAZEMET rePowder), 1000 × 800 × 1600 mm | Melts an alloy rod and atomizes the melt into powder on an ultrasonic plate | Run by hand by the atomizer team. Alloys are picked in [digital-alloy-lab](https://github.com/vertical-cloud-lab/digital-alloy-lab) (BOFN). | Inside the enclosure, against the page-top wall, under the chilled-water and power drops. Sources: 9/28 install photo, 10/01 [`picam-ot2` frame](../images/stream-cam-picam-ot2-720p-2026-10-01.jpg), 9/17 install call. Envelope from the O&M manual. |
| 2 | **Atomizer enclosure**, 14 × 10.3 ft, two strip-curtain doors | Steel booth with exhaust and dehumidified air that keeps metal powder in | Daily SOP; air monitored and streamed from byu-vcl | Page-top-left corner, closed by two galvanized faces. Gage: "The area to the pillar and over to the edge of the red line is about 14' W x 10' D" (#31). The plan's 10.29 ft annotation is the enclosure's depth. The strip doors are on both faces near the free corner ([#288](https://github.com/vertical-cloud-lab/byu-vcl/issues/288) photos). |
| 3 | Heat exchanger (chiller loop) | Closed cooling loop between building chilled water and the atomizer | Part of the rePowder | In front of the atomizer on the desk side. Sources: 9/28 photo, 10/01 frame. |
| 4 | Argon cylinder | Process gas, chained to a wall rack (two-cylinder limit, [PR #271](https://github.com/vertical-cloud-lab/byu-vcl/pull/271)) | Atomizer SOP | Page-top wall, right of the atomizer. Sources: 9/28 photo, 10/01 frame. |
| 5 | Nilfisk CFM 118EXP vacuum, 24 × 24 × 42 in | Explosion-proof (ATEX) powder clean-up | Atomizer SOP | Inside, along the page-left wall. Sources: 10/01 frame, #288 photo. |
| 6 | Consumables desk (sit-stand) | Plates, crucibles and tools | Atomizer SOP | Room corner inside the enclosure. Source: #288 photo. |
| 7 | Prep table | Charges, nozzles, the ultrasonic stack | Atomizer SOP | Against the enclosure's page-bottom face. Source: 10/01 frame. |
| 8 | Powder storage cabinet | Powders, rods, cups; on its way to becoming a desiccant dry box | [#288](https://github.com/vertical-cloud-lab/byu-vcl/issues/288) | Inside the enclosure ("powder bags in the top shelf of metal cabinet within the enclosure", [PR #232](https://github.com/vertical-cloud-lab/byu-vcl/pull/232)). Source: #288 photo. |
| 9 | ≈ Quest Dual 155 dehumidifier | Dries the enclosure air | Humidity logged by the AirGradient | "Up on top" of the enclosure (9/17 call, 9/1 and 9/29 videos). Its spot on the roof and the duct runs are not recorded. |
| 10 | ≈ AirGradient ONE "CB 154" | PM2.5, CO₂, temperature, humidity | AirGradient dashboard; the weekly safety review | Inside the enclosure since 9/29. This is the only monitor ([#305](https://github.com/vertical-cloud-lab/byu-vcl/issues/305)). Its exact spot there is unrecorded ([PR #247](https://github.com/vertical-cloud-lab/byu-vcl/pull/247)). |
| 11 | ≈ Enclosure camera `picam-ot2` (Pi Zero 2 W) | Livestreams the enclosure (144p, pixelated) | [stream cams](../stream-cams.md), streamingLambda | Ceiling height, upside down, near the enclosure's free corner. The mount is inferred from the 10/01 frame. Offline since 11-09. |
| 12 | ≈ Atomizer transformer | Feeds the atomizer; keep 7.5 in clear | Facilities | "In between the wall, pillar, atomizer clean room, and the path of the swinging door" (jss265, robot-arms#2). Size unknown. |
| 13 | **PiPER arm cell + A1 mini "Thumbelina"** | 6-axis arm in a 48 in PVC-and-canvas cell. It tends the printer and rehearses CubXL vial loading on a mock-up plate. | [robot-arms](https://github.com/vertical-cloud-lab/robot-arms) (`@claude` over Tailscale); prints via `@claude-print` | Spot D: the corner of the page-left wall and closet 158, in front of sealed door 154-1 (robot-arms#2, [#38](https://github.com/vertical-cloud-lab/robot-arms/issues/38), [#61](https://github.com/vertical-cloud-lab/robot-arms/issues/61)). The front camera was still streaming on 11-28 (PR #81). |
| 14 | **CubXL + EZstat Pro** (740 × 605 × 488 mm frame) | Open-hardware pipetting gantry with capper and stirrer, plus a potentiostat for electrochemistry | CubOS on the CubXL Pi; `@claude` in byu-vcl over Tailscale | Inner corner of the built-in wood L-desk, under the open shelves ([#133](https://github.com/vertical-cloud-lab/byu-vcl/issues/133) photo, 9/25). Ran through 11-24 ([#348](https://github.com/vertical-cloud-lab/byu-vcl/issues/348)). |
| 15 | **Opentrons OT-2**, 63 × 57 × 66 cm, blacked out with cardboard | Pipetting robot for colour-mixing and precipitation plates | [digital-wetlab](https://github.com/vertical-cloud-lab/digital-wetlab) protocols; `@claude` drives it through the CubXL Pi ([#349](https://github.com/vertical-cloud-lab/byu-vcl/issues/349)) | On the wood desk, just past the roll-down shutter ([#33](https://github.com/vertical-cloud-lab/byu-vcl/issues/33) photo, 9/10). No lid camera since 11-10. |
| 16 | Lab PCs | The CAEDM workstation, plus the Windows 7 PC that runs the potentiostat | People. The EZstat PC is reached by RDP from the CubXL Pi ([#231](https://github.com/vertical-cloud-lab/byu-vcl/issues/231)). | On the desk's return by the shutter (robot-arms#2 photo B). Which tower is which is assumed. |
| 17 | ≈ **Powder doser** | Doses powder with an auger onto a 0.1 mg A&D balance, in closed loop | [powder-doser](https://github.com/vertical-cloud-lab/powder-doser), `@claude` over Tailscale to its Pi | Back in CB154 since 10-05 ([powder-doser#144](https://github.com/vertical-cloud-lab/powder-doser/issues/144)). Drawn at its last documented spot, the table under the whiteboard (PR #176 frame, Oct 5). See open questions. |
| 18 | Sink + eye-rinse counter | Hand-wash after powder work, eye-rinse hose | Facilities | "Counter with sink and eye rinse system on the south wall" (#31). It runs between the page-top corner and the page-right door (robot-arms#2 photo C; 38-a/b photos; PiPER wrist-camera frame, 11-04). |

Furniture is drawn but not numbered:
- the built-in wood L-desk with open shelves (spots A and B, Gage's sketch: 109.5 in up the page-right wall and 128 in
  along the page-bottom wall);
- the whiteboard and the light-wood table under it;
- the black-top island (spot E, position estimated);
- chairs, a bin and the ESD mat.

**Cameras and Pis in the scene:**
- `picam-ot2` in the enclosure (11).
- The CubXL's Pi 5 and its deck camera, on the CubXL.
- The PiPER cell's front camera (Pi 5) and back camera (Pi 5), on two of its posts. The wrist cameras ride on the arm.
- The doser's Pi Zero 2 W camera, on a pole.

The atomizer's "panel" and "HMI" Pi 5s are in the lab, but their spot isn't recorded and no camera is mounted on
the machine yet, so they aren't drawn.

## Not in the pictures, and why

- **H2D "Théoden" and the second A1 mini "Tinkerbell": in CB 152A, not CB154.**
  - me-madsen, [#132](https://github.com/vertical-cloud-lab/byu-vcl/issues/132), 2026-06-22, on the printers' filament order: "It's currently in CB 152A underneath the counter where the 3D printers are located."
  - [#181](https://github.com/vertical-cloud-lab/byu-vcl/issues/181), the printers' maintenance tracker: TPU and PTFE tube "placed in CB152A" (10-05).
  - The H2D's own camera shows CB 152A's yellow walls and tensegrity specimens. Tinkerbell's shows windows, which CB154 doesn't have.
  - The only printer in CB154 is Thumbelina, inside the PiPER cell.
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
- **Exhaust duct runs:** not documented anywhere, so only the dehumidifier sits on the roof.

## Open questions (a quick look in the room would settle them)

1. **Where is the powder doser today?** Its October frames show the whiteboard bench. Its Nov 17–19 frames show a
   brushed-steel wall right behind it on a white surface, which could be the enclosure's outside face, or a hood
   elsewhere.
2. **The wood L-desk** with the CubXL, OT-2 and PCs is placed in the page-bottom-right corner, from Gage's sketch and
   the photos' left/right order. One wide photo of that corner would confirm it.
3. **Exact spots for the estimated items:** the AirGradient's spot inside the enclosure, where the dehumidifier sits on
   the roof, and the transformer's size.
4. **Is the H2D really still in CB 152A?** The latest record says so, but no photo after June shows its surroundings.

## Filming the lab with two phones

![Two-phone capture walkthrough](capture.gif)

For a 3-D reconstruction of CB154 before the 3-D scanner arrives (Slack, 2026-11-30). One person carries two
identical phones, both aimed at the same spot, along a loop through the room and the enclosure. Top: what each phone
records. Middle: both audio tracks, with the two claps that line them up. Bottom: the steps, and the room from above
with the walker, both view cones and the path. The real walk takes about 15 minutes. The path is `KEYS` in
[`scene/capture.js`](scene/capture.js).

**Set up both phones the same way.**
- 4K, 30 fps, landscape. Use the same lens the whole time; 0.5× sees whole machines inside the cramped enclosure.
  Don't zoom.
- On iPhone, under *Settings → Camera → Record Video*: turn *Lock Camera* on, so the phone can't swap lenses
  mid-take. Turn *Auto FPS*, *Enhanced Stabilization* and *HDR Video* off.
- Lock exposure and focus: press and hold on a mid-brightness part of the room until *AE/AF LOCK* shows.
- Put both phones in airplane mode or Do Not Disturb. Check storage (4K30 takes about 0.2–0.4 GB a minute) and
  battery. Turn every light on.

**While filming:**
- Clap once at the start and once at the end, where both phones can see and hear it.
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
  doser, the L-desk corner, the AirGradient, the dehumidifier on the roof and the transformer.
- Finish where you started.

The clap matters least of these. The lab is static, so the usual reconstruction tools (COLMAP, then a mesh or
Gaussian splat) treat every frame as its own photo and don't need the two videos in step. The sync starts to pay
off if the phones are fixed to a bar at a measured spacing. Then each pair of frames has a known baseline, which
gives true scale. It also pays off if something moves.

## How it was built

- **Sources.** Positions come from the written record and photos only. Nobody walked the room for this, and nothing
  in the lab was moved or touched; the research was read-only.
  - The main sources: the Facilities plan; Gage's sketch (#31); the [9/17 install call](../meetings/2026-09-17-repowder-install/transcript.md); the #288 punch list.
  - Photos: jss265's annotated spots A–E (robot-arms#2), the 10/01 enclosure camera frame, and the PiPER wrist and front camera frames.
  - Later threads in byu-vcl, digital-alloy-lab, robot-arms, powder-doser and digital-wetlab.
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
node render.mjs                  # everything; or: node render.mjs overview | plan | tour | capture
# CHROME=/path/to/chrome FFMPEG=/path/to/ffmpeg WORKERS=3 FPS=30 node render.mjs
```

**To move something,** edit its row in [`scene/lab.js`](scene/lab.js) and re-run.
- Positions are in feet, measured from the inside corner of the Facilities plan's page-top and page-left walls.
- Set `est: false` once a spot is confirmed.
- The tour's stops, captions and camera angles are in `TOUR` in the same file.
