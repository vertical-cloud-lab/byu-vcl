# Issue 610: robot and machining videos show the real thing on the real path

[Issue 610](https://github.com/vertical-cloud-lab/byu-vcl/issues/610) asked for three things:

1. **One rule for robot and machining videos.** It is the skill
   [`.claude/skills/real-path-videos/SKILL.md`](../../.claude/skills/real-path-videos/SKILL.md), and `CLAUDE.md` points
   to it in four lines.
2. **A list of the recent clips that break it.** See [`AUDIT.md`](AUDIT.md), which covers the lab channel's December
   uploads, traced to the code that rendered them.
3. **One UR10e clip redone to match, uploaded unlisted.** See [`catalog_cup_ur10e/`](catalog_cup_ur10e/), described
   below.

## The redo: the catalog cup's pot out, with the real UR10e and 2F-85

> **The base is ruled out (2026-12-31).** The clip's path is planned from DAL's base, 1050 mm in front of Mark A. Nothing fixed may stand more than 400 mm in front of Mark A (the walkway; Audrey, F1, Dec 29). The clip shows a real planned path, but from a base we can't use. [`catalog_cup_ur10e/out/recheck.md`](catalog_cup_ur10e/out/recheck.md) checks the same path against the measured atomizer (byu-vcl `e80a925`) and the stay-out zones, and lists what a new plan needs once the base is chosen.

**On YouTube (unlisted): [TlDdd4KYk0o](https://www.youtube.com/watch?v=TlDdd4KYk0o)**, 37 s: a 6 s title card, then 30.4 s
of motion. (An earlier upload, [Z5VczXiXVxE](https://www.youtube.com/watch?v=Z5VczXiXVxE), is the same clip with "centre" on screen; it can be deleted.) It redoes the middle of digital-alloy-lab PR 647's
[cgjIHmbLaeo](https://www.youtube.com/watch?v=cgjIHmbLaeo), from the clamp standing open to the pot set in the stand.

![Six frames of the redone clip](catalog_cup_ur10e/out/contact_sheet.png)

| | The original (cgjIHmbLaeo) | The redo |
|---|---|---|
| Arm | Capsules on UR's DH frames | The UR10e's meshes from Universal Robots' ROS 2 description (BSD-3-Clause), through byu-vcl's [`ur_arm.py`](https://github.com/vertical-cloud-lab/byu-vcl/blob/0f56c89/vertical-lab/ur_arm.py) |
| Gripper | A 2F-85 "envelope" of cylinders and boxes | The Robotiq 2F-85's meshes and finger linkage (ros2_robotiq_gripper, BSD-3-Clause), with the D405 on its bracket and DAL's 30 mm changer drawn as a disc labeled approximate |
| Tool length | 200 mm from the flange to the fingertips | The real pads' center: 174.6 mm on the 76.2 mm tube and 185.0 mm round the lever. Every pose is solved again. |
| Lever to pot | A cross-fade, "NOT WORKED OUT YET" | The arm backs 100 mm off the lever, then makes a joint move planned with RRT-Connect (54 iterations, 4 waypoints after shortcutting). Every edge is checked at 1° steps. |
| Lift to carry | A cross-fade, "NOT WORKED OUT YET" | Not needed: the carry solves on the lift's own arm configuration and passes every check |
| Checks | VTK triangle test on every 6th frame, done afterwards | Before rendering, on every frame: FCL on the drawn meshes (the arm against itself; the arm, changer, gripper and camera against the scene; the held pot), joint limits, reach and the open pot's tilt. Clearances on every 3rd frame. |
| On screen | No labels for approximate parts | Legend (makers' CAD, lab CAD, approximate parts), the planned path of the pads' center drawn in 3-D, and a red banner and red bodies while a collision is on screen |

The machine, the cup, the Dixon clamp, the support, the pedestal and the stand are DAL's own models at
[`2698066`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/26980662d55a4c7c794f384936fc301b4589c432/atomizer-collection-cup),
from its `scene_v.py`. The tool path is DAL's (`robot/catalog/clamp_ur.py`, `out/clamp_ur_path.json`, option
`dixon_L2`). UR's URDF chain matches DAL's DH kinematics to under 0.0001 mm (and 1e-15 in rotation) on all 55 of DAL's solved poses, so the joint
angles mean the same thing in both.

### Problems found before rendering

From [`catalog_cup_ur10e/out/checks.md`](catalog_cup_ur10e/out/checks.md). Times match the clock in the clip's bottom
right corner.

| | Problem | What was done |
|---|---|---|
| 1 | **Tool length.** DAL's path puts the fingertips 200 mm from the flange; the real stack's pads are at 174.6 mm. With DAL's joint angles the pads would stop 25.4 mm short of the tube's axis. | Solved again here for the real tool. DAL's `clamp_ur.py` should use the real tool center point. |
| 2 | **Collision at the grasp.** The 2F-85's right inner knuckle touches the clamp's fixed half and its bracket, from the last 10 mm of the reach-in through the start of the slide (10.6-12.4 s). DAL's capsule check put a finger 5.8 mm from the same clamp half. | Not fixed. The clip shows it in red. The grasp needs to change in DAL's plan (lower on the tube, or a different approach) before anyone relies on it. |
| 3 | **Elbow angles past ±180°.** 34 of DAL's pot and carry elbow angles are past ±180° (e.g. -276.6°), outside the limits in UR's ROS description. | The same poses with the elbow wrapped into ±180°. The planner reaches the pot with the shoulder at 342.5° rather than -17.5°, through upright rather than through pointing down. |
| 4 | **Near miss.** Wrist 1 passes 4.1 mm from the chamber while the arm backs off the lever (3.0 s). The chamber is DAL's estimate. | Flagged (under 5 mm), not changed |
| 5 | **Near miss.** The D405 wrist camera passes 1.8 mm from the pot stand at the set-down, and 1.4 mm as the arm lets go (26.4 s, 27.4 s). The camera's bracket is approximate. | Flagged (under 5 mm), not changed |

Also checked, with nothing found: no self-collision, no joint past its limit, the open pot within 0.0° of vertical
while held, and the wrist at most 79 % of the UR10e's 1,300 mm reach from the base axis.

### Not done

- **The collision at the grasp (problem 2) isn't fixed.** That means changing DAL's plan, which is its PR's call, so
  nothing in digital-alloy-lab was touched.
- **Only the pot coming out is redone.** Opening the clamp, capping the pot and bringing back the clean one are not
  in this clip.
- **No contact depth is reported.** FCL's mesh-to-mesh penetration depth isn't reliable, so a contact is a run of
  frames.

### Run it

```bash
pip install pyvista python-fcl cadquery scipy pillow imageio imageio-ffmpeg
cd outputs/issue-610-real-path/catalog_cup_ur10e
python redo.py fetch                          # DAL at 2698066 (sparse) and ur_arm.py at 0f56c89 (sha256 checked)
python redo.py plan                           # about 4 min: out/plan.npz, out/checks.json, out/checks.md
REDO_MACHINE=dal python redo.py recheck       # the plan against DAL's older machine: out/recheck_dal.json
python redo.py recheck                        # and against the measured atomizer: out/recheck_repowder.json
xvfb-run -a python redo.py stills             # before and after: out/recheck_*.png
xvfb-run -a python redo.py render 0:456       # and 456:912 on another display; PNGs to $REDO_FRAMES
python redo.py encode                         # out/catalog_cup_ur10e_real.mp4, out/contact_sheet.png
python redo.py upload                         # unlisted; out/youtube.json
```

`redo.py` re-solves, plans and checks; `render.py` draws, encodes and uploads. The machine is the measured rePowder at `REPOWDER_SHA` (one line to change), and the arm's base is one setting, `BASE_MARK_A` (or `REDO_BASE=x,y,z`), in Mark A's frame. Four render processes at once failed on
the runner (the fourth display's OpenGL context), so use two or three.
