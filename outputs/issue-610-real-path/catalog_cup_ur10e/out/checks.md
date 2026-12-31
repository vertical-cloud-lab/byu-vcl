# Checks before rendering: the catalog cup's pot out, real arm and gripper

> **This path is planned from a base we can't use.** The arm stands where DAL planned it, 450 mm left of the cone's axis and **1050 mm in front of Mark A**. Nothing fixed may stand more than 400 mm in front of Mark A (the walkway; Audrey, F1, Dec 29), so this base is ruled out. The clip shows a real planned path, but from that base. How the same path fares against the measured atomizer is in [`recheck.md`](recheck.md).

Written by `redo.py plan` from DAL at `2698066` and byu-vcl's `ur_arm.py` at `0f56c89`. 912 frames (30.4 s at 30 fps), every one checked with FCL on the drawn meshes: the arm against itself, the arm, changer, gripper and camera against everything else, the held pot against everything but what it rests on, joint limits, reach and the pot's tilt. Clearances are on every third frame.

## Problems found

| Kind | Where | What | Done about it |
|---|---|---|---|
| tool length | every frame of DAL's path | tool point assumed 200 mm from the flange; the real stack's pads are at 174.6 mm (pot) and 185.0 mm (lever) | re-solved here for the real tool; DAL's clamp_ur.py should use the real TCP |
| collision | 10.60-12.37 s (frames 318-370), Reach in under the pot's flange | the 2F-85's right inner knuckle touches the clamp's fixed half and its bracket | not fixed: shown in red in the clip |
| joint values | DAL's clamp_ur_path.json (pot and carry) | 34 of DAL's elbow angles are past +-180 deg (e.g. -276.6); UR's ROS description limits the elbow to +-180 deg | the same pose with the elbow wrapped into +-180 deg (ur_arm.ik does this) |
| near miss | frame 90 (3.0 s), backing off and the joint move | wrist 1 comes within 4.1 mm of the chamber (estimated) | not changed; flagged because it is under 5 mm |
| near miss | frame 792 (26.4 s), the carry | the D405 wrist camera comes within 1.8 mm of the pot stand | not changed; flagged because it is under 5 mm |
| near miss | frame 822 (27.4 s), letting go | the D405 wrist camera comes within 1.4 mm of the pot stand | not changed; flagged because it is under 5 mm |

## Notes

- DAL's path puts the fingertips' center 200.0 mm from the flange (its changer and its 2F-85 envelope). The real 2F-85 on its UR coupling, behind the 30 mm changer, has its pads' center 174.6 mm out on the 76.2 mm tube and 185.0 mm out round the lever's tip. DAL's joint angles would leave the pads 25.4 mm short of the tube's axis; every pose here is solved again for the real tool.
- Configuration change 1 (lever to pot, DAL's first cross-fade): RRT-Connect, 54 iterations, 51 nodes, 4 after shortcutting.
- The open pot's axis stays within 0.00 deg of vertical while held (limit 5.0 deg).
- Reach: the wrist's distance from the base axis is at most 79 % of the UR10e's 1300 mm.
- The capping (a person's step in the original) and the clean pot's return are not part of this clip.

## Tightest clearance per step (mm)

| Step and group | mm | Body | To | Frame |
|---|---:|---|---|---:|
| 1 arm links | 16.4 | wrist2 | chamber (estimated) | 0 |
| 1 changer, gripper and camera | 1.0 | g_left_finger_tip | clamp lever | 0 |
| 2 arm links | 4.1 | wrist1 | chamber (estimated) | 90 |
| 2 changer, gripper and camera | 1.0 | g_left_finger_tip | clamp lever | 60 |
| 3 arm links | 91.2 | wrist1 | latch grip -1 | 327 |
| 3 changer, gripper and camera | 0.0 | g_right_inner_knuckle | clamp fixed half and bracket | 318 |
| 4 arm links | 91.2 | wrist1 | latch grip -1 | 351 |
| 4 changer, gripper and camera | 0.0 | g_right_inner_knuckle | clamp fixed half and bracket | 351 |
| 4 held pot | 0.0 | pot | support: slide plate (UHMW) | 459 |
| 5 arm links | 84.5 | wrist3 | stand 0 | 792 |
| 5 changer, gripper and camera | 1.8 | g_camera | stand 0 | 792 |
| 5 held pot | 12.0 | pot | clamp lever | 525 |
| 6 arm links | 84.3 | wrist3 | stand 0 | 795 |
| 6 changer, gripper and camera | 1.4 | g_camera | stand 0 | 822 |
