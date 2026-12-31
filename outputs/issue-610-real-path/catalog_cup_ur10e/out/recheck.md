# The clip's path against the measured atomizer (2026-12-31)

> **The base is ruled out.** The clip's path (`plan.npz`) was planned from DAL's base: 450 mm left of the cone's axis
> and **1050 mm in front of Mark A**, on a 400 mm pedestal. Nothing fixed may stand more than 400 mm in front of Mark A,
> because of the walkway (Audrey, F1, Dec 29). The path is a real planned path, but from a base we can't use. Nothing
> here plans it again.

`redo.py recheck` checked the same 912 frames twice:

- **Before:** with `REDO_MACHINE=dal`, DAL's older machine at `2698066`, as the clip was checked. This reproduces
  [`checks.md`](checks.md) exactly: the same collision frames (318-370) and the same 4.1, 1.8 and 1.4 mm near misses.
  So the two runs compare like with like.
- **After:** byu-vcl's refined rePowder model at
  [`e80a925`](https://github.com/vertical-cloud-lab/byu-vcl/tree/e80a925/vertical-lab/repowder/export), loaded by
  `redo.py` from `REPOWDER_SHA`, the one line to change for a newer version. Two things are added to it:
  - **The hose loop:** its far leg is moved to where it measured, centered 175 mm from the axis (spanning 166-184).
    The model has it at 166. This is set in `REPOWDER_FIXES` and is skipped once the model has it.
  - **Four zones**, checked on the meshes' vertices:
    - Audrey's stay-out zone: everything right of the couplings, from 65.97 mm out (Audrey, Dec 30);
    - the walkway, more than 400 mm in front of Mark A;
    - the handles' sweep (x ±300, above the KF face);
    - the cone's swing-out circle (r 111).

The base is one setting, `BASE_MARK_A`, in Mark A's frame. For this recheck it stays where the path was planned on the
cup: (-450, -1050, 406). The height is 406 mm, not DAL's 400, because the measured KF face is 246 mm above the
concrete, not 240.

Numbers are from [`recheck_dal.json`](recheck_dal.json) and [`recheck_repowder.json`](recheck_repowder.json).

## What changes

| | Before: DAL's machine | After: the measured atomizer |
|---|---|---|
| Wrist 1 to the chamber at frame 90 (the clip's near miss) | **4.1 mm** | **244.3 mm**. The closest wrist 1 gets to the chamber in step 2 is 193.7 mm. DAL's chamber was an estimated box well in front of the measured face. |
| Arm links, tightest in steps 2-4 | 4.1 mm (wrist 1, chamber) | 44.1 mm (wrist 3, above the mat, whose place is assumed) |
| Collisions with the machine | none | none |
| The right inner knuckle on the clamp's fixed half and bracket | frames 318-370 | the same: the clamp is DAL's |
| The D405 camera to the pot stand | 1.8 and 1.4 mm | the same: the stand is DAL's |
| **The arm in the stay-out zone** | no zone | **The joint move from the lever to the pot enters it at 7.50-8.37 s (frames 225-250), up to 180 mm in.** It comes down right of the cone (the right finger, the camera and wrist 2). |
| **Fixed parts in the stay-out zone** | no zone | **The support's slide plate and its post with the V stop, 14.0 mm in**, as DAL's readings say |
| **Fixed parts in the walkway** | no line | **The pedestal (825-1275 mm in front of Mark A) and the stand (850-1250 mm)** |
| The support's post and the cooling hose | | It touches the first hose where the hose comes down from the coupling. The hose's route below the photos is assumed, and it is inside the stay-out zone either way. |
| The support's slide plate and the mat | | It touches the mat where the model assumes it. DAL's plate is 9.1 mm thick and stands on DAL's floor, 6 mm above the measured concrete. The readings ask for 15.1 mm on the concrete, clear of the mat. Where the mat starts is still open. |
| The handles' sweep | no zone | The gripper passes through it for 31 frames, between frames 228 and 543, up to 40 mm in. The arm mustn't run while a person works the handles. |
| The cone's swing-out circle | no zone | The cup and the support sit inside it, and the gripper enters it at the pot. This only matters if the cone swings out, which is still open. |
| How far the arm reaches into the walkway | | 1320 mm in front of Mark A (the upper arm, during the carry) |

![The whole cell, before and after](recheck_wide.png)

![Wrist 1 at the chamber, frame 90](recheck_wrist1.png)

![The joint move in the stay-out zone, frame 237](recheck_zone.png)

![The grasp, frame 330](recheck_grasp.png)

## What a new plan needs, once the base is chosen

1. **The base inside the 400 mm line.** Set `BASE_MARK_A` to the measured spot. DAL's readings point to the left of the
   atomizer, since the pot already slides out to the left and the right is out of bounds. The pedestal has to be held by
   ballast or a frame, since the floor shouldn't be drilled (F4). Nothing on its foot may cross the line.
2. **The stand inside the line too.** `cell()` puts it 750 mm left of the base, which is DAL's rule. That rule moves
   with the base, but it has to be checked against the line and the room's left side.
3. **Reach from there.** From the new base, the UR10e (1300 mm) has to reach the pot under the cone, the end of the
   slide, the lift and the stand, all from the left or the front. No arm, reach or stand can come in from the right.
4. **A grasp that clears the inner knuckle.** The 2F-85's right inner knuckle hits the clamp's fixed half and its
   bracket for the last 10 mm of the reach-in and the start of the slide. The new grasp needs at least 5 mm on every
   frame. Ways to try:
   - grip lower on the tube, further from the clamp's band;
   - approach at another yaw, so the knuckles straddle the clamp rather than meet its fixed half;
   - change the bracket so it isn't where the knuckle swings.
   That is DAL's design to change.
5. **The planner has to know the zones.** `recheck` tests them, but `plan()`'s joint-move edge check (`free()`) only
   tests contact with solids. That is how the current joint move went through the stay-out zone. Add the "never" zones to
   `free()` and to the per-frame checks before planning again.
6. **The support as DAL's readings say** (item 4):
   - the V stop moved onto the clamp bracket's upright;
   - the plate cut back to about x 55;
   - the bracket turned from 45° to about 60°;
   - the plate 15.1 mm thick on the concrete and clear of the mat, tied to the left rail rather than drilled;
   - the lower clamp's wing nut pointing to the front.
7. **The real tool length**, as before: the pads are 174.6 mm from the flange, not 200.
8. **Room for the D405 at the stand.** It passes 1.4-1.8 mm from the stand now. The new stand needs a margin for the
   camera.

## What still needs a person

- **The base spot:**
  - the free floor beside the atomizer, inside the 400 mm line (F1 again);
  - how the pedestal is held without drilling.
- **Where the mat starts** (DAL's question 1). It decides the support plate's footprint, and whether the 44 mm over
  the mat in steps 2-4 is real.
- **Whether the cone swings out** (DAL's question 5).
- **The stay-out zone's top and its front and back.** Audrey gave its left edge (65.97 mm) and its bottom (the
  floor). This recheck takes it up to the chamber's underside, and from the walkway line back to the cabinet's front.
- **Whether the arm may move over the walkway while it works.** Nothing fixed may stand there, but the clip's arm
  reaches 1320 mm out, and a base inside the line will still swing the arm forward.
- **The grasp and the support changes** are DAL's to make, in its PR.
