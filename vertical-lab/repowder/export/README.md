# The rePowder model, exported

The AMAZEMET rePowder at BYU, as this PR's model draws it (`vertical-lab/repowder/model.py`). It was refined on
2026-12-31 with Audrey Christiansen's Dec 29 readings at the machine and the Dec 4 calipers on the cone, and on
2027-01-02 with her Dec 30 answers and photos (the hose loop, the stay-out zone, the left rail, the compressed-air line
and the touchscreen's arm). Built by
`python3 repowder/export.py`. Every dimension, with its source and status, is in [`../dims.json`](../dims.json). The
comparison with the readings is in [`../../notes/repowder_readings.md`](../../notes/repowder_readings.md).

| File | What | Units, frame |
|---|---|---|
| `repowder_machine.step` | The machine as it stands now: cup off, pipe runs as hoses. One named, colored solid per part | mm, Mark A |
| `repowder_cup.step` | The optional cup: the videos' clamp, container and splash plate, moved onto the measured KF joint | mm, Mark A |
| `repowder_room.step` | The surroundings: concrete floor, the mat, the walkway line 400 mm in front, walls, ceiling, the outlet, the red switch, the compressed-air line (E3) from the ceiling into the cabinet's top | mm, Mark A |
| `repowder_zones.step` | Keep-out volumes from the readings: the handles' sweep (x ±300), the cone's swing-out circle (r 111), and Audrey's stay-out zone right of the couplings (`zone_stay_out`: x 65.97 to the right rail's inside face at 205, y −120 to 148, floor to the couplings' top at 331) | mm, Mark A |
| `repowder.glb` | All four, as the nodes `machine`, `cup`, `room` and `zones` under a root node `repowder` | glTF: m, +Y up |
| `repowder_dims.json` | `dims.json`, plus every part (group, status, color, box), the joints (point, axis, travel) and the transforms | mm, Mark A |

## Frames

**Mark A** is the origin of every file here. It is the point Audrey taped on the floor (bare concrete) under the cone's
axis:
- x runs to the operator's right;
- y runs back into the machine, away from the operator;
- z points up from the floor.

The KF face (the cone flange's sealing face) is at (0, 0, 246).

**The model's own frame** (`model.py`, and this PR's scenes) has the same axes, with its origin on the floor under the
furnace axis. The cone's axis is 288 mm to the right of that, so the transform is a translation:

```
p_model = p_markA + (288, 0, 0)        # model_from_mark_a in repowder_dims.json
p_markA = p_model - (288, 0, 0)        # mark_a_from_model
```

**The GLB** follows glTF: meters, +Y up, +Z towards the operator. The meshes inside are in Mark A's millimeters, and the
root node `repowder` carries the conversion (`gltf_from_mark_a`):

```
(X, Y, Z)_glTF = (x, z, -y)_markA / 1000
```

three.js, Blender and `trimesh` apply node transforms, so they show the machine upright at meter scale. A Python user who
wants Mark A's millimeters can take each geometry without its node transforms, or apply the inverse.

## Loading it from another repo, at a fixed commit

Pin a commit of this branch, never the branch name, so the model can't change under you. Raw files are public:

```python
import io, json, urllib.request
SHA = "<7-to-40-character commit of vertical-cloud-lab/byu-vcl>"
BASE = f"https://raw.githubusercontent.com/vertical-cloud-lab/byu-vcl/{SHA}/vertical-lab/repowder/export/"

dims = json.load(urllib.request.urlopen(BASE + "repowder_dims.json"))
kf = dims["named_points_mark_a"]["kf_face_center"]            # [0, 0, 246]
lid = dims["joints"]["lid"]                                    # point, axis, deg, parts

import trimesh                                                  # meshes
glb = trimesh.load(io.BytesIO(urllib.request.urlopen(BASE + "repowder.glb").read()), file_type="glb")

import cadquery as cq                                           # solids (save the file first)
open("/tmp/repowder_machine.step", "wb").write(urllib.request.urlopen(BASE + "repowder_machine.step").read())
machine = cq.importers.importStep("/tmp/repowder_machine.step")
```

In a browser (three.js), use `GLTFLoader` on
`https://raw.githubusercontent.com/vertical-cloud-lab/byu-vcl/<SHA>/vertical-lab/repowder/export/repowder.glb`, then hide
the `cup`, `room` or `zones` node as needed.

To use the live model rather than an export (for example, to drive its joints or change a dimension), check out
`vertical-lab/repowder/` at the same commit and `import model`. It needs `cadquery`, `numpy` and, for meshes,
`pyvista`. Then:
- `model.parts(cup=False, room=True)` gives the parts;
- `model.joints()` and `model.joint_matrix(name, value)` drive the joints;
- `model.dim("cone.kf_face_z")` reads the data file.

## What is measured

Each part's status is in `repowder_dims.json` (`parts.<name>.status`), and each number's status is in `dims`.

| Status | Parts |
|---|---|
| Measured | The cone with its KF flange and side port, the couplings, the base rails and feet, and the room. |
| Partly measured | The chamber (its front and underside), the cabinet (its front and underside), the toggle latches (how far they hang), the hoses (diameter, and the loop's far leg: 166 to 184 from the axis, its center line at 175), the touchscreen (its arm's two links, 200 and 142, and pivots, the wall plate's height, the screen's height and depth; where it sits is estimated), the stay-out zone (its left edge and the floor) and the compressed-air line (what it is; where it enters is estimated). |
| From the training videos | The rest: the furnace, lid, latch, door, stack and panel. The utilities are assumed. |

Readings still open are marked `"open": true` in `dims`:
- The height, written 6.603 m and probably 1.603 m.
- Which side the red switch is on.
- **The chamber's rounded end.** Its tip is at x 62, from the videos, and is very likely short: DAL PR 647's fit to
  Audrey's photo E puts it near 184 (95 to 235). When the tape comes, `chamber.round_tip_x` in `dims.json` is the one
  value to change. `repowder_dims.json` still carries `chamber.round_c_x` (the tip minus 120), derived, for readers that
  use it.
- **The top door swing bolt** (`door.top_bolt`): where its pin is, how far the port cover stands off the face, and
  which way the bolt opens. See the disagreements below.
- **The touchscreen's place:** the wall plate's x (drawn over the main switch), the screen's width (400 assumed) and
  the arm's pose, drawn as photo E shows it. Its heights are above photo H's tape zero, read as the floor; if the tape
  starts on the base rail, the plate, arm and screen are 134 mm higher. `named_points_mark_a` has the arm's pivots.
- The stay-out zone's top, front, back and right end (assumed; Audrey gave its left edge and the floor).
- Where the compressed-air line enters the cabinet's top (estimated from photo E).
- The flange's OD: 74.0 by tape, 75.89 by calipers.
- Which point of the lid knob was measured.
- What the door's 30 cm radius was measured to.

## Known disagreements, listed rather than hidden

- **The lid and the furnace's flat side reach into the cabinet front by 12 and 6 mm.** Both come from the videos, and
  the measured cabinet front is at y 148. That reading was taken low down, so the cabinet's front may be set back at the
  furnace's height; the video fit wanted the lid deeper still.
- **The base rails are off center under the cabinet.** The measured rails' inside faces (x −463 and 205, the left one
  remeasured on Dec 30) center 98 mm left of the videos' cabinet, whose sides weren't measured, so it keeps its width
  and place.
- **The top door swing bolt sits inside the port cover.** As drawn (the videos and DAL PR 189's measurements), its pin
  and bracket are inside `viewport_flange`, which the model draws solid to the chamber's face, and swung open over the
  top, as the model swings the lower bolt, its rod runs through the cover and the glass from about 60°. DAL PR 189's
  check also found its pin's head touching AMAZEMET's LED cover. The frames show its knob about 50 mm left of the
  cover's left edge, as drawn, and its rod passing behind the cover's left rim, so the real cover stands off the face
  there; they don't show where the pin is or which way the bolt opens (in T5 27:16 the door is open and the top bolt
  still points left). Open, not moved.
- **The touchscreen, posed as in photo E, hangs in front of the videos' melting control panel (GU 500).** Photo E
  shows no white panel beside the screen; whether the panel is behind it or gone is open.
- **The videos' valve doesn't fit the measured machine.** The videos show a valve between the cone and the clamp, but the
  measured cone's KF flange sits right at the end of its 40 mm spigot. The valve stays in `model.py` for the existing
  scenes and is left out of every export.
- **The cone's frame is wider than the chamber's round end.** The frame (280 × 250, DAL's design, assumed) reaches 78 mm
  past the videos' round end on the right. The round end is open (above); at DAL's 184, the frame's right edge (x 140) would be 44 mm inside the tip.
