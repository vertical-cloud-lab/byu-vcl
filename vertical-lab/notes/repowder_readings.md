# The rePowder model against Audrey's Dec 29 readings

Sterling asked on [PR 318](https://github.com/vertical-cloud-lab/byu-vcl/pull/318) (2026-12-31) to refine this PR's
rePowder model (`repowder/model.py`) with Audrey Christiansen's Dec 29 measurements at the machine, and to export it for
the other projects. This note is step 1: every reading against the model as it stood before the refinement
(commit `0f56c89`).

**Sources**, all in vertical-cloud-lab/digital-alloy-lab, PR 647's branch at `9f93493`, folder
`atomizer-collection-cup/`:
- `robot/readings.md` and `robot/readings.py`: the readings and the open questions.
- `robot/photo_readings_2026-12-29.md`: what each taped number in the five photos is. The photos are in the zip on
  [this comment](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/647#issuecomment-8206314163).
- `robot/scene3d.py`: DAL's simpler model, in Mark A's frame.
- `dims/` and `cad/parts.py`: the cone, its flange and the side port, by calipers on Dec 4.

**Frames.** The readings are from Mark A, the floor under the cone's axis: x to the operator's right, y back into the
machine, z up from the floor, mm. This model has the same axes with its origin on the floor under the furnace axis, and
the cone's axis at x = 288 (`CHUTE_X`, from the videos). So a point in Mark A's frame is the model's point with
288 mm taken off x: `x_A = x_model - 288`, `y_A = y_model`, `z_A = z_model`. Every model value below is converted.

## Every reading against the model

"Model" is the model before this refinement; the difference is model minus reading.

| # | What | Reading (Mark A frame, mm) | Model | Difference | What to change |
|---|---|---|---|---|---|
| 1 | **Cone height**: floor to the KF face | 246 (2a; the joint's mid-plane 244); Dec 4 used 240, a photo 244 | No KF cone. The videos' outlet: a short cone 330-420, a valve 300-330, the flange clamp 288-300 (joint at 294), the airlock container 60-288 | joint +50 (294 against 244); the cone's bottom +84 (330 against 246) | Draw the measured cone (Dec 4 calipers) with its KF face at 246 and its top under the chamber at 425, in place of the videos' short cone. The videos' valve, clamp and container become the cup: optional, and off, as now |
| 2 | Cone flange OD | 74.0, 73.71, 73.7 at 0°, 60°, 120° (Audrey) | none (the videos' clamp ring, 128 across) | - | Draw the KF-50 flange at 75.89 (Gage's calipers, Dec 4), bore 48.88, neck 55.2, spigot 40. Audrey's 74.0 is 2 mm under: listed (perhaps a chord) |
| 3 | Chamber's underside | 425 (179 above the KF face) | 420 (`CH_BOTTOM`) | -5 | Raise the underside to 425, the 45° slope with it |
| 4 | Chamber's front face | y -120 | -120 | 0 | none |
| 5 | Underside's width | 240 | 240 front to back (y -120..120). Left to right the flat bottom is 120 (x -58..+62), then the 45° slope rises to the left | 0 front to back; -120 left to right | none, read as front to back. Which way it was measured is a question |
| 6 | Handles under the chamber | hang 90 below the underside (to 335, 89 above the KF face); in use they need 180 beyond the underside's edges, left and right (about x ±300) | none (the green handle in the model is the videos' airlock valve, at 308-322) | - | Add the cone frame's two toggle latches with green grips, hanging to 335, each with a joint that swings it out. Their shape and x ±95 are DAL's design numbers |
| 7 | Blue cabinet's front | y 148 | 165 | +17 | Move to 148. The lid's back (videos, y 160) then reaches 12 mm into it: listed, not hidden |
| 8 | Blue cabinet's underside | 134 | 175 | +41 | Lower to 134, on the rails' top; its top stays at 1600 |
| 9 | Base rails, left and right | 460 left, 205 right of the axis (which face is open; the 670 mm "inside to inside" tape fits inside faces) | centers -388, +326 (inside faces -368, +306) | inside faces +92 and +101: the base frame is about 96 mm right of the readings | Move the rails and feet left to inside faces at -460 and +205. The cabinet keeps the videos' x, so the frame is no longer centered under it: listed |
| 10 | Base rails, heights | top 134, bottom 92 | 175, 110 | +41, +18 | 92-134 |
| 11 | Base rails' front end | y +4 (C1: 144 from the cabinet's face) | -150 | -154 | Front ends at +4, with the front feet under them (photo C), not at y -90 |
| 12 | Lane between the front feet | 670 inside to inside | 664 (Ø50 feet at the maker's 714 centers) | -6 | none: agrees |
| 13 | Water couplings | closest edge 65.97 from the axis on the 0° line (right); body Ø33.64; 63 from the KF face down to the coupling's metal (B1, probably), so its bottom at 183; a 20 mm fitting; Ø18 hose; the loop's far leg 166 from the axis (A1); the hoses reach the floor | none (the model's water lines run from the heat exchanger to the cabinet's right side) | - | Add the jacket's stub, elbow and coupling, and two hoses looping to the floor on the 0° side |
| 14 | Side port's angle | 0° (right), with the couplings | none (DAL's design had about 140°) | - | Add the Ø15.6 side port at 0°: underside 12.4 above the KF face, out to 48.3 from the axis (Dec 4) |
| 15 | Lid knob | 98 cm above the underside, 7 cm back from the front face, 18 cm left of A: (-180, -50, 1405) | ball's center (-153, -10, 1446); its nearest surface (-167, -39, 1412) | center +27, +40, +41; nearest surface +13, +11, +7 | none: the videos' knob is within the readings' whole centimeters of its nearest surface. Which point was measured is a question. DAL's "58 mm high near the top" used an older conversion of this model (1463) |
| 16 | Side door | hinged on its back edge, swings on a radius of about 300 | hinged on its back edge at (-423, +128); 246 from the hinge to its front edge, 268 to its ears | -54 to the edge, -32 to the ears | none: the door's 236 width is fitted to the videos. Listed: what the 30 cm was measured to |
| 17 | Ultrasonic tower's cable | lowest point 620 | no cable; the air line to the stack's cover sags to 635 at x -646 | +15 | Add the tower's cable, sagging to 620 (its route assumed) |
| 18 | Atomizer's height | "6.603 m" as written, probably 1.603 (open) | 1600 (the cabinet's top: the maker's envelope) | -3 | none |
| 19 | Ceiling | about 1.14 m above the atomizer's top: 2.74 m if the height is 1.603 | none | - | Surroundings: the ceiling at 2743 (open with row 18) |
| 20 | Walls | left 3.685 m, right 1.73 m; the one behind has too many cords to use | none | - | Surroundings: walls at x -3685 and +1730; the back wall at about y 1150 (the outlet's reading) |
| 21 | Mat | antistatic, 8.86 thick; the photos show Mark A on bare concrete, the mat's edge in front and to the right | none (a floor slab only) | - | Surroundings: the mat, its edges estimated from the photos (open) |
| 22 | Walkway | nothing fixed more than 400 in front of A | none | - | Surroundings: the line at y -400 |
| 23 | Nearest power outlet | 1.15 m back, 1.1 m left, 0.4 m up | none | - | Surroundings: (-1100, 1150, 400) |
| 24 | Big red switch | about 0.97 m back, 1.2 m left, 0.51 m up (the side is open) | the cabinet's main switch (yellow plate, red handle, from the videos) at (232, 151, 1100) | a different object | Surroundings: a red switch at (-1200, 970, 510), its side open. The cabinet's switch stays |
| 25 | Cone's swing-out path | nothing within 111 of A; direction not given | none | - | Recorded as a keep-clear circle; no joint until it is known whether the cone swings out |
| 26 | Touchscreen | "not installed yet" (photo E6 shows a screen) | the HMI on its arm at the cabinet's right front, (512, 40, 1450) | - | none: kept from the videos; open |
| 27 | KF face level | mostly level | level | 0 | none |

## What the comparison says

- **The bottom of the machine was wrong in four places**: the outlet (the videos' airlock stack instead of the
  measured cone), the cabinet's underside (41 mm high), the base rails (about 96 mm right, 154 mm too far forward,
  41 mm high at the top) and the couplings and hoses (missing).
- **The upper machine mostly holds.** The chamber's front and underside are within 5 mm. The lid knob is within the
  readings' whole centimeters of its nearest surface, and the height (if 1.603 m) agrees with the cabinet's top to
  3 mm.
- **Two disagreements are listed, not hidden.** The lid's back (y 160, fitted to the videos) against the measured
  cabinet front (148). The rails' x against the videos' cabinet, whose sides weren't measured.

## After the refinement

Steps 2 to 6 are on this branch. The dimensions are in [`repowder/dims.json`](../repowder/dims.json), one entry per
dimension with its value, status (measured, video, vendor or assumed), source, and `open: true` where the reading is
still in question. `model.py` reads it, so the next readings are an edit to that file. Each part carries a status too
(`model.part_status`): measured, partly measured, or from the videos.

**Every reading on the built geometry** ([`repowder/check_dims.py`](../repowder/check_dims.py),
`out/repowder_model/check_dims.md`): every reading now agrees to 0.5 mm, except the feet lane (665 against 670: the
maker's Ø40 feet on the rails' center lines) and the three readings that were not changed (lid knob, door swing,
height; rows 15, 16 and 18).

| Reading | Value | Before | Now |
|---|---|---|---|
| KF face | 246 | 294 | 246 |
| Chamber underside | 425 | 420 | 425 |
| Cabinet front / underside | 148 / 134 | 165 / 175 | 148 / 134 |
| Rails' inside faces | -460 / +205 | -368 / +306 | -460 / +205 |
| Rails' top / bottom / front end | 134 / 92 / +4 | 175 / 110 / -150 | 134 / 92 / +4 |
| Handles: drop below the underside | 90 | none | 90 (to z 335) |
| Couplings: edge from the axis / body / below the face | 65.97 / 33.64 / 63 | none | 65.97 / 33.64 / 63 |
| Hose loop's far leg | 166 | none | 166.1 |
| Side port | 0°, Dec 4's Ø15.6 out to 48.3 | none | 0°, 48.3 |
| Tower cable's lowest point | 620 | none | 620.1 |
| Feet lane | 670 | 664 | 665 |
| Lid knob, door swing, height | rows 15, 16, 18 | unchanged | unchanged |

**Re-registration** ([`repowder/check_fit.py`](../repowder/check_fit.py), `out/repowder_model/check_fit.json`):

- The seven training-video frames in `refs/repowder/`, camera alone fitted to each: mean RMS 19.34 px before,
  19.35 px now. Only `t1_1813` moved (15.08 to 15.13 px). The refinement changed the bottom of the machine, which
  these frames barely show, so the fit to the videos held.
- Audrey's photo A (`refs/repowder_photos/a_8176.jpg`, downsized to 1050 x 1400), camera pose fitted with the lens
  fixed at a phone's 26 mm equivalent (f 1050 px): **32.2 px RMS on 7 picks before, 6.3 px on 10 now.** Before, the
  worst were the flange's back tick (60 px), the right front foot (44 px) and Mark A itself (31 px). Now the worst is the
  coupling's bottom (15 px). One of the ten picks is not independent: the height of the couplings' elbow, which no
  reading gives, was fitted to this photo (z 320, scanned from 240 to 335; it was 300, assumed, which gives 24 px).
- The other four photos were not registered. 8177 and 8180 are close-ups of one coupling and one rail's front end,
  8178 shows only the floor under the machine (Mark A and the tapes, all on one plane), and 8182 is the room from
  across it, which would need its own picks on the cabinet and the room. That is the next check to add.

**The parts that move** ([`repowder/check_motion.py`](../repowder/check_motion.py), FCL meshes, 31 steps per joint,
the stack riding the door as the scenes draw it): the same 11 contacts during a sweep before and now, all in joints
this refinement didn't touch (the furnace latch's lever, its loop swung alone, and the door clamps swung alone through
180°). The two new joints, the cone's toggle latches opened to 90°, hit nothing: the closest part is the cone itself at
6.7 mm, and with the cup on, the videos' valve handle at 64.5 mm. New contacts at rest: the cabinet against the lid's back
and the furnace's extension (below), and the parts mounted on the cone.

**Loading** ([`repowder/test_loads.py`](../repowder/test_loads.py)): this PR's scenes (`atom_base.build`, 333
actors, every joint driven), `lab._repowder`, `instruments_repowder.repowder` and twelve `atom_*`/`alloy_*` modules
load, and so does PR 488's `lpbfvid/atomizer.py` (its `Atomizer` at PR 488's `f26817e`, in a subprocess). The names
they use are unchanged.

**Export** ([`repowder/export/`](../repowder/export/)): STEP for the machine, the cup, the room and the keep-outs, one
GLB with all four, and `repowder_dims.json`, in Mark A's frame, with the transform to this model's frame and to glTF's.
Its README says how to load them at a fixed commit.

**Listed, not hidden**

1. The lid's back (y 160) and the furnace's extension, fitted to the videos, overlap the measured cabinet front (148)
   by 12 and 6 mm. Either the cabinet's front steps back at the furnace's height, or the videos' depth is off.
2. The measured rails sit about 96 mm left of the videos' cabinet, whose sides were not measured, so the frame is no
   longer centered under it.
3. The videos' airlock valve under the outlet conflicts with the measured spigot and side port. It is kept for the
   scenes (`VIDEO_ONLY`) and left out of the export.
4. The cone's frame plate (280 wide, assumed) reaches 78 mm past the chamber's round end, which is from the videos.
   DAL's model puts the round end 120 mm further right.
5. The door swing: 300 read, 268 drawn (what the 30 cm was measured to is open).
6. The lid knob: within the readings' whole centimeters of the drawn knob's surface, 41 mm below its ball's center.
   Which point was taped is open.
7. The flange's OD: Audrey's 74.0 (and DAL's 73.7) against Gage's 75.89 by calipers. The model keeps 75.89, marked open.

**Still needs a person**

- The open readings: the height (6.603 m as written; 1.603?), which faces the 460 and 205 were taped to, which side
  the red switch is on, the 33.64, 63 and 20 mm tapes on the couplings (across or along), the flange's OD, which point of the lid knob was taped,
  what the door's 30 cm was measured to, the mat's edges, and the ceiling.
- Readings that would close the listed disagreements: the cabinet's front at the furnace's height, the cabinet's
  sides (x), how far right the chamber's round end reaches, the handles' x, and whether (and which way) the cone
  swings out.
- The hoses' route beyond the measured far leg, and the tower cable's route, are assumed.

## Audrey's Dec 30 answers (2027-01-02)

Sterling asked on PR 318 (2027-01-02) to update the model with Audrey's answers of Dec 30
([DAL PR 647](https://github.com/vertical-cloud-lab/digital-alloy-lab/pull/647#issuecomment-8239976405)), as DAL
records them in `readings.md`, `photo_readings_2026-12-29.md` and `photo_readings_2026-12-30.md` (PR 647's branch at
`fb3b13e`), and to fix two errors the follow-up runs found. They supersede the lists above where they overlap.
Positions are in mm from Mark A.

| What | Before (`e80a925`) | Now | Status |
|---|---|---|---|
| Hose loop's far leg | Center line at 166 (the tape read as the center) | Spans 166 to 184, center line at 175. The 166 is its near side (`couplings.loop_far_near_r`) | Measured |
| Stay-out zone | Not in the export | `zone_stay_out` in `zones`: x 65.97 to 205, y −120 to 148, z 0 to 331 | Left edge and floor measured. Top, front, back and right end assumed, as DAL's `scene3d.py` draws them |
| Left rail's inside face | −460 (which face was open) | −463, the inside face, remeasured. 463 + 205 = 668; the 670 tape includes the soft feet | Measured |
| The couplings' 33.64, 63 and 20 mm | Open (across or along) | Diameters; 63 is from the KF face to the coupling's bottom. The shapes don't change | Measured |
| Copper line E3 | Not drawn | Compressed air going into the atomizer, not a ground point: `room_air_drop`, from the ceiling into the cabinet's top | What it is, measured. Where it enters, estimated from photo E |
| Touchscreen E6 | "Not installed" (open). Drawn on an arm from the cabinet's right side: 400 × 262 × 28, x 327 to 697, z 1319 to 1581 | Installed. Wall plate on the cabinet's front over the main switch (x 197 to 267, z 1160 to 1330); links 200 and 142; screen 400 × 300 × 59 at x 89 to 471, z 1166 to 1466, turned 25° toward the operator, as in photo E | Sizes measured; place and width estimated |
| Top door swing bolt | Pin at x −378, z 1035, 10 mm inside the port cover's left edge | Not moved; marked open (`door.top_bolt`) | Video, open |
| Chamber's rounded end | Tip at 62 (`chamber.round_c_x` −58) | Not moved; marked open. `chamber.round_tip_x` is now the one value to change (DAL's fit to photo E: about 184, 95 to 235) | Video, open |

**The top door swing bolt, looked at again.** In the committed frames, T5 27:16 (door open), T2 51:00 (door shut, from
the front left) and T4 5:41, the top bolt's knob sits about 50 mm left of the port cover's left edge, where the model
has it, and its rod runs right and passes behind the cover's left rim. So its pin is hidden behind the cover, and the
real cover stands off the chamber's face there. None of the frames shows where the pin is, how far the cover stands off,
or which way the bolt opens: in T5 27:16 the door is open and the top bolt still points left. Audrey's photos are of
the cone, the room and the right side, not the door. So it stays where it is, marked open. As drawn, its pin and
bracket sit inside `viewport_flange` (solid to the face), which `check_motion.py` lists, and DAL PR 189 found its pin's
head touching AMAZEMET's LED cover.

**Checks, run again**
- `check_dims.py --before e80a925`: no measured reading is off by more than its tolerance. New rows: the far leg
  175 and its near side 166 (were 166.09 and 157.09), the left rail −463 (was −460), the front feet 668 apart against
  the 670 tape (were 665), the round end's tip 62, the stay-out zone's six edges as in `dims.json`, the wall plate's top
  1330, and the screen's height 300 (was 262).
- `check_fit.py --before e80a925`: Audrey's photo A is unchanged at 6.26 px RMS on 10 picks. Its hose pick is the
  166 tape's end, the far leg's near side, which the check now takes from `couplings.loop_far_near_r`: the same point
  as before. The seven training-video frames stay at 19.35 px mean, and the elbow's fit stays at z 320.
- `check_motion.py` (with and without the cup): the same 9 joints and the same 11 interference pairs. Three contacts
  as built are gone: the old arm with the cabinet, with the right side door and with the screen. None are new. The top
  bolt's contacts with the port cover (`clamp0` and `clamp_body0` with `viewport_flange`) are still there, as above.
- `test_loads.py`: all 15 pass.
- `export.py`: rebuilt. `repowder_dims.json` adds `zone_stay_out`, `room_air_drop` and the touchscreen's pivots
  (`named_points_mark_a`), and keeps `chamber.round_c_x` as a derived entry for readers that use it.
- `render_changes.py --before e80a925`: the before and after in 3-D, with the changed parts solid
  ([front](../out/repowder_model/changes_front.png), [right](../out/repowder_model/changes_right.png),
  [cone](../out/repowder_model/changes_cone.png)).

**Still needs a person**
- One tape from Mark A to the right edge of the chamber's rounded end (Audrey has been asked); then change
  `chamber.round_tip_x`.
- The top door swing bolt: where its pin is relative to the cover's left edge, how far the cover stands off the face,
  how far its head and knob stand out, and which way it swings open (DAL PR 189's question 3).
- The touchscreen: whether photo H's tape starts at the floor or on the rail (+134), where the wall plate is from Mark A
  (right and back, to the pivot axis), and the screen's width.
- Whether the Dec 29 sheet's big red switch (1.2 m left, 0.97 back, 0.51 up) and the red rotary switch under the
  touchscreen are two switches.
- Where the compressed-air line enters the cabinet's top.
- From the Dec 31 list: the height (1.603?), the flange's OD, which point of the lid knob was taped, what the door's
  30 cm was measured to, the mat's edges, the ceiling, the cabinet's sides and its front at the furnace's height, the
  handles' x, and whether the cone swings out.
