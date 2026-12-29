---
name: real-path-videos
description: Read before rendering, previewing or uploading any video, animation or still that shows a robot arm, gripper, mobile base or machine tool at work (pick and place, assembly by robot, tending a machine, CNC milling, turning, EDM, DED, CAM toolpaths). The rule is the actual planned path, with the actual machine or arm, tool or gripper, fixture and parts, in 3-D. Material comes off as the tool cuts, approximations are labeled, and collisions and reach are checked first, with the problems listed.
---

# Robot and machining videos: the real thing on the real path

Sterling's rule ([issue 610](https://github.com/vertical-cloud-lab/byu-vcl/issues/610), 2026-12-29):

> Show the actual planned path with the actual machine or arm, tool or gripper, fixture and parts, in 3D. In
> machining clips, material comes off as the tool cuts it. No flat path diagrams, stand-in tools or motion that
> wasn't planned. Use the maker's CAD where its license allows, and label anything approximate. Check for collisions
> and reach before rendering, and list the problems found.

The reason: a render of the real machine on the real path is easier to give feedback on, and it is where you catch
your own mistakes. A capsule arm can't show a wrist hitting a clamp, and a cross-fade hides a move nobody planned.

## Geometry

- **The maker's CAD for the arm, gripper, tool changer, mobile base and machine.** Pin it (a commit or a download
  date) with a sha256, and note its license. If the license doesn't allow redistribution, fetch it at run time
  and don't commit it. Universal Robots' arms (`UniversalRobots/Universal_Robots_ROS2_Description`) and the Robotiq
  2F-85 (`PickNikRobotics/ros2_robotiq_gripper`) are both BSD-3-Clause.
- **The lab's own CAD for fixtures and parts**, at the commit the plan was made from.
- **Where no CAD exists**, model the part from published dimensions and label it approximate, both on screen and in
  the description, saying what it is based on.
- **Not allowed:** capsules or cylinders on DH frames, a gripper envelope, or a box standing in for a machine,
  unless it is labeled as exactly that.

## Motion

- **Every frame comes from the plan.** The arm follows its tool path by IK, and joint moves come from a planner that
  checks collisions on the drawn meshes. The joint angles are the ones a robot program would get.
- **Parts move only when something moves them:** a closed gripper, a fixture or a conveyor.
- **A segment that isn't planned isn't animated.** No cross-fades, teleports or hand-keyed joints. Plan it, or cut
  to a still captioned "not planned yet" and list it as a problem.
- **Mobile bases** drive a planned path with their footprint checked, and dock the way the maker specifies.

## Machining

- Show the real machine, workholding, tool and holder in 3-D, running the actual toolpath (the G-code or CAM
  output).
- **Material comes off as the tool cuts**, from a stock-removal simulation (dexels, voxels, or the swept tool
  subtracted from the stock). Not a tool moving over a finished part, a part fading in, or 2-D toolpath lines on
  their own. For additive work, material goes on along the deposition path.

## Before rendering

1. **Reach:** every frame solves within the joint limits. Report the share of reach used.
2. **Collisions on every frame**, not every Nth: the arm against itself, and the arm, gripper and held part against
   everything else, including the machine's moving parts and the tool against the fixture. List the contacts that
   are allowed (fingers on the part they grip, a part on its seat), each with a depth cap.
3. **Write down the problems found** (time, the two bodies, depth or clearance) in a file next to the clip, in the
   PR and in the video description. "None found" is also a result; say what was checked.
4. **Then render.** Check fixes on stills and short previews; don't re-render whole long videos to check a fix.

## On screen and on YouTube

- Tag each clip Render or Simulation. Label approximate parts in the frame (a small legend will do) and in the
  description.
- Upload unlisted for review unless asked otherwise (`youtube/yt_service.py upload ... --privacy unlisted`).

## Code to reuse

- byu-vcl PR 318, branch `claude/issue-303-20261103-1736`, `vertical-lab/`: `ur_arm.py` (UR3e, UR7e and UR10e,
  2F-85 and the D405 wrist camera, from the vendors' meshes; FK and IK), `robot.py` (IK line moves, RRT-Connect
  joint moves) and `collide.py` (FCL checks on every frame, `ARM_AUDIT=1`).
- [`outputs/issue-610-real-path/`](../../../outputs/issue-610-real-path/) is a worked example: digital-alloy-lab
  PR 647's UR10e catalog-cup clip, redone to this rule.
