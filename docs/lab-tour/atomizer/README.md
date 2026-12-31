# The atomizer station, from the refined rePowder model

Since 31 December the tour's atomizer (station 1) is byu-vcl's refined model of the AMAZEMET rePowder,
[`vertical-lab/repowder/export/`](https://github.com/vertical-cloud-lab/byu-vcl/tree/e80a925/vertical-lab/repowder/export)
at `e80a925`, refined with Audrey Christiansen's readings at the machine on 29 December
([DAL `readings.md`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/claude/issue-646-20261223-1913/atomizer-collection-cup/robot/readings.md)).
It replaces a parametric stand-in. The station now also has the antistatic mat in front of the machine (edges
estimated, so dashed), the walkway line 400 mm in front of Mark A, and Mark A itself: the taped mark on the floor
under the cone's axis, which is the model's origin.

Only [`../overview.png`](../overview.png) and [`../floorplan.png`](../floorplan.png) were re-rendered. The videos and the
other stills still show the stand-in.

![Before and after](compare.jpg)

*Left: the scene at [`32cb492`](https://github.com/vertical-cloud-lab/byu-vcl/tree/32cb492/docs/lab-tour). Right: this
version. Rows: a high view from inside the enclosure's front-right corner, eye level in front of the machine, and the
enclosure's corner of the floor plan.*

## The station against the refined model

| | Before: parametric stand-in | After: the refined model at `e80a925` |
| --- | --- | --- |
| Model | `repowder` in [`../scene/assets_equipment.js`](../scene/assets_equipment.js), drawn from the walk's frames and scaled to lab-models' envelope, 1.058 × 0.835 × 1.59 m | The export's machine, made light (below): 60 of its 116 parts, each with the export's color. 4 are measured (the cone's chute, the couplings, the base rails, the feet), 8 partly measured (the chamber, the cabinet, the cone's latches, the hoses) and 48 come from AMAZEMET's videos (`status` in the sidecar) |
| Box, W × D × H | 1.05 × 0.78 × 1.59 m | 1.36 × 0.86 × 1.60 m. The blue cabinet is 0.745 m wide, the ultrasonic stack reaches 0.26 m past its left side, and the HMI on its arm reaches 0.35 m past its right side |
| Height | 1.59 m | 1.600 m, the vendor's envelope. Audrey's reading was written as 6.603 m and is probably 1.603 m; still open |
| Footprint on the floor | Base frame about 0.77 × 0.80 m, drawn | The rails' inside faces 460 mm left and 205 mm right of the cone's axis (measured), each rail 40 mm wide (assumed), feet from 9 to 649 mm behind the axis (the back ones assumed): 0.745 × 0.64 m to the feet's outer edges |
| Facing | Front toward page-down (into the enclosure), back to the page-top wall | The same, and the layout agrees: furnace and stack on the left, HMI at the front right |
| Where | Box center (3.33, 0.50) m. Its back was 0.09 m off the page-top wall | Mark A at (3.685, 1.150) m, so the box center is at (3.70, 0.92) m. The cabinet's back is 0.485 m off the wall |

The plan's coordinates: x in meters from the page-left (north) wall, y from the page-top (east) wall
([`../scene/lab.js`](../scene/lab.js)).

## The light GLB, and the one place its commit is pinned

`REPOWDER_COMMIT` in [`../populate/build_assets.py`](../populate/build_assets.py) is the only place the commit is pinned.
To move to a newer version of the model, change that line and run `python3 populate/build_assets.py`, then
`node render.mjs overview plan`. `build_assets.py` fetches `repowder.glb` and `repowder_dims.json` at that commit, and
[`../populate/build_repowder.py`](../populate/build_repowder.py) writes `populate/assets/repowder_refined.glb` and a
sidecar `repowder_refined.json` (both git-ignored, like the other CAD assets). `inventory.py` reads the commit from
`build_assets.py` for its source link, and the scene reads the readings it draws from the sidecar.

The export's GLB has 174k triangles in 3.5 MB. The tour's version has 31.7k triangles in 1.25 MB:

| Left out | Why |
| --- | --- |
| The `cup`, `room` and `zones` nodes | The cup is off (Dec 30). The tour has its own room, and draws the mat, the walkway line and Mark A from the sidecar ([`../scene/world.js`](../scene/world.js), kinds `repowderMat` and `repowderWalkway`) |
| The utilities the export assumes: argon cylinder and regulator, vacuum pump, heat exchanger, air FRL, and the five pipe runs to them | The walk puts the room's own heat exchanger, cylinders and pump elsewhere, and the tour keeps those. The export assumes them on the opposite sides from the walk (below) |
| 27 parts sealed inside the furnace, under its lid and inside the chamber: crucible, coil, insulation, slugs, the stack's inner plate, the catch bowl and so on | Nobody sees them, and the coil alone is 48k triangles |

Two more changes:

- **The hose loop's far leg is 9 mm further out.** Audrey's 166 mm is to the hose's near side (her answer of Dec 30), so
  the leg spans 166–184 mm from the axis and its center is at 175 mm. The export draws its center at 166 mm.
- **The colors are converted to linear.** The export writes the model's sRGB colors as glTF base colors, which glTF
  reads as linear. Without the conversion, three.js shows the blue cabinet pale.

The two parts above 2,000 triangles, the hoses and the ultrasonic tower's cable, are thinned with
`fast_simplification` to about a quarter. Normals are added, smooth up to a 35° crease. The export has none, so three.js
would otherwise shade every part flat.

## Where it stands: Audrey's readings against the tour's room

Mark A is placed by the **left wall**, 3.685 m (Audrey, F2). That wall is the room's own block wall, at x = 0 on the
Facilities plan. The other readings, checked against that placement:

| Reading (Audrey, Dec 29) | In the tour | |
| --- | --- | --- |
| Left wall 3.685 m | 3.685 m | By construction |
| **Right wall 1.73 m** | **1.515 m** to the enclosure's sink-side face, at x = 5.20 m | **Disagrees by 0.215 m.** Her two readings put the walls 5.415 m apart, against the tour's 5.20 m (walk frame t0209_B). The electrical shorts gave 5.48 m ([`../electrical/`](../electrical/README.md#worth-a-tape-measure-the-enclosure-is-probably-028-m-longer-than-the-model)). The walls weren't moved |
| Back wall: not usable, "too many cords" | 1.15 m, the refined model's assumption from the nearest outlet (F5: 1.15 m back, 1.1 m left, 0.4 m up) | Not measured. The stand-in stood against the wall, so the machine is now 0.4 m further out |
| **Ceiling about 2.74 m** (the top "about 1.14 m under the ceiling", if the machine is 1.603 m tall) | Enclosure roof 3.2 m, the room's ceiling 4.2 m | **Disagrees by 0.46 m** with the roof. The tour's 3.2 m is a lower bound from walk frames t0218_B–t0221_B, where the sheet runs on above 3.2 m with no top edge in view. 2.74 m is 9.0 ft, the Apr 30 work order's height. The electrical layer's boxes on the roof are drawn at 3.22–3.24 m. Not changed |

**The walk agrees with Audrey's left-wall reading if the enclosure is about 5.415 m long.** The tour places the
cylinders from the sink-side face: the right-hand one ends 0.19 m short of it (t0309_B). The walk sees 0.37 m between
the blue cabinet and the first cylinder (t0310_B). With the face at 5.20 m that gap comes out 0.21 m. With the face at
5.415 m, and the cylinders moving out with it, it comes out 0.42 m.

**Nothing collides with the new machine.** The cabinet's right side, at 4.035 m, clears the backpack (4.08 m) by
about 5 cm. The HMI passes over the backpack and the trash can at 1.32–1.58 m, and both are under 0.7 m tall. The vacuum
pump box behind it, at y 0.19–0.42 m, clears the cabinet's back (0.485 m).

## The floor: mat, walkway line and Mark A

- **The mat.** It is 8.86 mm thick (measured). Its edges, x −110 to +1400 and y −1300 to −70 mm from Mark A, are the refined
  model's assumption (open: "where does the mat start?", DAL question 1). In the room it covers x 3.575–5.085 m and
  y 1.22–2.45 m. It replaces the walk's 0.9 × 1.2 m stand-in, which was centered on the old machine, 1.0 m further left.
- **The walkway line.** It runs 400–425 mm in front of Mark A (y 1.55–1.575 m) and is measured: "nothing fixed may stand more
  than 400 mm in front of Mark A". It runs wall to wall, as in the refined model, and stops at the tour's sink-side
  face (5.20 m, not Audrey's 5.415).
- **Mark A.** A cream tape cross, 120 × 180 mm, at (3.685, 1.150) m.

What the line crosses in the tour:
- The trash can, which is movable, reaches 7 cm past it.
- The red chair and the steel powder cabinet by the left wall reach 0.05 and 0.19 m past it, 2.3–3.7 m left of Mark A.
- The prep table and the drafting stool along the enclosure's front face stand beyond it, as before.

**Keep-out zones, not drawn:**
- the handles' sweep, x ±300 mm;
- the cone's 111 mm swing-out circle;
- everything right of the couplings, from 65.97 mm out and down to the floor (Audrey, Dec 30).

They are too small to read in the room's views, but they are in the sidecar (`zones`), with the last one added.

## What still needs a person

1. **Tape the enclosure's length**, from the page-left wall to the sink-side face. Audrey's readings give 5.415 m,
   the walk 5.20 m and the electrical shorts 5.48 m. If it is about 5.4 m, change `BOOTH.x1` in
   [`../scene/lab.js`](../scene/lab.js); the cylinders, the pump and the disconnects move with that face.
2. **Measure from Mark A back to the page-top wall.** The 1.15 m comes from an outlet, not the wall. This is also DAL's
   question 3 ("use distance to wall of enclosure from above": which distance?).
3. **Measure the enclosure's ceiling inside, floor to roof panel**, and say whether it was taken to the panel or to a
   light. The answer decides between 2.74 m and 3.2 m or more. It also settles the machine's height reading
   (1.603 or 6.603).
4. **Find where the mat's edges are**, straight ahead and 225 mm to the left (DAL question 1).
5. **Photograph the utilities for the refined model.** It assumes the heat exchanger on the machine's right, and the
   argon and vacuum pump on its left. The walk shows the heat exchanger well to the left, and the pump and cylinders on
   the right. The electrical shorts agree with the walk: the pump and the heat exchanger plug into the machine's own
   outlets.
6. **Move the electrical layer's atomizer items.** Seven rows in
   [`../electrical/inventory.csv`](../electrical/inventory.csv) were placed by eye on the old stand-in: the base outlets,
   the Harting hood, the "I max" label, the main switch and three cords. They now sit up to 0.6 m off the machine, and
   `electrical/` needs re-rendering after.
7. **Re-render the videos and the other stills** (`tour.mp4`, `capture.*`, `populate/*`, `electrical/*`) when wanted.
   They weren't re-rendered here, as asked.

## Rebuilding

```bash
cd docs/lab-tour
pip install cascadio trimesh pyyaml numpy fast-simplification scipy pillow
python3 populate/build_assets.py           # fetches every pinned source; the rePowder at REPOWDER_COMMIT
python3 populate/inventory.py              # inventory.json/csv: the station at Mark A, the mat and the walkway line
npm ci && node render.mjs overview plan    # ../overview.png, ../floorplan.png
# the before/after: the same views from the scene at 32cb492 (in a worktree) and from this one
node atomizer/shoot.mjs "mode=overview&cam=5.05,2.9,3.0&look=3.7,0.55,1.0&fov=50&labels=0" V1.png \
  "mode=overview&cam=3.9,1.62,3.0&look=3.55,0.85,0.75&fov=56&labels=0" V2.png
python3 atomizer/compare.py before/ after/ atomizer/compare.jpg
```

`cam`, `look` (plan meters, x, height, y) and `fov` are a close-up option of the overview mode in
[`../scene/main.js`](../scene/main.js); `labels=0` leaves out the callouts.
