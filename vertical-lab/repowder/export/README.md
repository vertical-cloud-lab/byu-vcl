# The rePowder model, exported

The AMAZEMET rePowder at BYU, as this PR's model draws it (`vertical-lab/repowder/model.py`). It was refined on
2026-12-31 with Audrey Christiansen's Dec 29 readings at the machine and the Dec 4 calipers on the cone. Built by
`python3 repowder/export.py`. Every dimension, with its source and status, is in [`../dims.json`](../dims.json). The
comparison with the readings is in [`../../notes/repowder_readings.md`](../../notes/repowder_readings.md).

| File | What | Units, frame |
|---|---|---|
| `repowder_machine.step` | The machine as it stands now: cup off, pipe runs as hoses. One named, colored solid per part | mm, Mark A |
| `repowder_cup.step` | The optional cup: the videos' clamp, container and splash plate, moved onto the measured KF joint | mm, Mark A |
| `repowder_room.step` | The surroundings: concrete floor, the mat, the walkway line 400 mm in front, walls, ceiling, the outlet, the red switch | mm, Mark A |
| `repowder_zones.step` | Keep-out volumes from the readings: the handles' sweep (x ±300) and the cone's swing-out circle (r 111) | mm, Mark A |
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
| Partly measured | The chamber (its front and underside), the cabinet (its front and underside), the toggle latches (how far they hang), the hoses (diameter and loop). |
| From the training videos | The rest: the furnace, lid, latch, door, stack and panel. The utilities are assumed. |

Readings still open are marked `"open": true` in `dims`:
- The height, written 6.603 m and probably 1.603 m.
- What the rails' 460 and 205 mm were measured to.
- Which side the red switch is on.
- What the 33.64, 63 and 20 mm tapes on the couplings are (across or along).
- The flange's OD: 74.0 by tape, 75.89 by calipers.
- Which point of the lid knob was measured.
- What the door's 30 cm radius was measured to.

## Known disagreements, listed rather than hidden

- **The lid and the furnace's flat side reach into the cabinet front by 12 and 6 mm.** Both come from the videos, and
  the measured cabinet front is at y 148. That reading was taken low down, so the cabinet's front may be set back at the
  furnace's height; the video fit wanted the lid deeper still.
- **The base rails are off center under the cabinet.** The measured rails sit about 96 mm left of where the model had
  them, but the cabinet's sides weren't measured, so it keeps the videos' width and place.
- **The videos' valve doesn't fit the measured machine.** The videos show a valve between the cone and the clamp, but the
  measured cone's KF flange sits right at the end of its 40 mm spigot. The valve stays in `model.py` for the existing
  scenes and is left out of every export.
- **The cone's frame is wider than the chamber's round end.** The frame (280 × 250, DAL's design, assumed) reaches 78 mm
  past the videos' round end on the right.
