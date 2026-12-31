# Recent robot and machining clips against the real-path rule (issue 610)

The rule, from [`.claude/skills/real-path-videos/SKILL.md`](../../.claude/skills/real-path-videos/SKILL.md): the actual
planned path, with the actual machine or arm, tool or gripper, fixture and parts, in 3-D. Material comes off as the tool
cuts. No flat path diagrams, stand-in tools or unplanned motion. Use the maker's CAD where its license allows, and
label anything approximate. Check collisions and reach before rendering, and list the problems found.

**Scope.** The lab channel's uploads from 1 to 29 December 2026: 369 videos, about 170 of them robot or machining
clips by title. Real footage (the PiPER auger runs, the CubXL calibration) is left out, and so are plain assembly
explosions. Each clip was traced to the script that rendered it and judged from that code at the commit given, read
on 2026-12-29. Nobody watched the videos for this audit. Four read-only passes, one per group of repos, did the
reading. Letters in **Breaks** follow the rule's parts:

- a: machine or arm geometry;
- b: tool or gripper;
- c: planned motion;
- d: material removal, or a flat path diagram;
- e: collisions and reach checked before rendering, and problems listed;
- f: approximations labeled.

## Summary

| Group | Breaks | Partly | Complies |
|---|---|---|---|
| byu-vcl vertical lab (PR 318) | 3 clips and the long form (6 cuts) | 8 families | 1 |
| byu-vcl LPBF videos (#444, #488) and fixed-shelf lab (#505) | 6 families | 2 | 0 |
| autonomous-cnt-growth | 4 families (11 clips) | 3 (38 clips) | 3 (4 clips) |
| digital-alloy-lab | 4 families | 0 | 1 (mostly) |
| robot-arms | 1 | 2 | 0 (1 n/a) |

What most of the breaks have in common:

- **The MiR250 is boxes** wherever it appears (vertical lab, LPBF videos, early CNT cell). Machines are mostly built
  from data sheets. They are labeled approximate in READMEs, if at all, and almost never on screen.
- **Arms are the strongest part.** byu-vcl's `ur_arm.py`, `robot.py` and `collide.py` give UR's own meshes, IK and
  RRT-Connect. But DAL draws its UR10e as capsules, and other moves are interpolated in joint space, cross-faded or
  hand-routed.
- **No machining clip has everything**: the real machine, tool and holder in 3-D, on the real toolpath, with stock
  removed as it cuts. The closest are DAL's every-step chapter 2 (the real G-code, but in a 2-D top view) and the
  CNT v5 machining clips (G-code cuts voxel stock, but with no machine and primitive tools).
- **Collision checks are made but rarely reach the viewer.** They run during the render or on every Nth frame. Known
  contacts went out anyway (LPBF video 1: 153 frames; 4b: 149). The problems found are not in the YouTube
  descriptions.

## byu-vcl: the vertical lab (PR 318, `vertical-lab/` at `0f56c89`)

| Clip (ids) | Script | Breaks | Why |
|---|---|---|---|
| I4DqJPvAMGA | `setup_lab.py` | **Breaks** c, e, f | The Shuttles and floor machines fade in (`:1496`). Tray items slide in by themselves, while the caption names pallet jacks, skates and people that aren't drawn (`:1531`, `:1718`). 34 collision frames aren't in the description. |
| dE0QzV0Ajc8 | `alloy_workflow.py` | **Breaks** c, d, e | The wire EDM cuts no kerf: each bar is reparented and drops 0.5 mm as the wire passes (`:1833`). The 45° plate comes in by cross-fade (`:1338`). The description lists round 5's collisions, not round 21's. |
| UHO9Vx1rgeg | `scaleup.py`, `r8_scale.py` | **Breaks** b, c, d, e | The band saw is a 24 mm box that passes through the brackets with no kerf (`scaleup.py:355`). The ABB arm is a 4-joint estimate, interpolated between waypoints (`r8_scale.py:715`). "Machined back" is a mesh swap. 153 collision frames go unmentioned. |
| cZq1quLN-gE, 9H5qam-p6tA, NZ3JGQmEdEU, ivSOQAFFWHM, IGm5YZ55c0I, x6InOLb7cOE | `longform.py` | **Breaks** | Inherits every row here, plus a 2-D top-down route (`floor_pass`) and a finale where units jump to their docks with unplanned arm poses (`timelapse.py:1039`). The lathe segment does remove stock. |
| r5jcW4IxdwA | `alloy_print.py` | Partly e, f | Arm moves planned. The printed part grows by z-scaling (`:1245`). The description's collision note is stale (the audit now finds 0 of 3410 frames). |
| uIw0oG9Yg4w | `animate.py` | Partly a, f | Arm planned (0 of 1418 frames), the heap grows with the dose. The CubXL is built "from spec and lab photos", unlabeled (`lab_models/equipment.py:177`). |
| AIwBv4Kyq-c | `atom_vacuum.py` | Partly a, e, f | 0 of 1836 frames, but checked during the render. The rePowder is proportioned from video frames, unlabeled. |
| Cp-8TarX0oQ, DmaV5l0zZMA | `atom_crucible.py` | Partly b, e, f | Both arms planned (0 frames). Tools, the Schmalz needle heads included, are the lab's primitives. |
| nEEeoOs6UJ8, VskChD1ObQU, 54MON9RMxmA | `mcell_route.py` | Partly a, e, f | The MiR route is differential drive with its footprint swept, and the arm is planned (0 of 911). The MiR250 is boxes (`props.py:78-90`). |
| 20CTNPXntMc, HxonxsuIvO0, vwKEQFPcqsk | `base_cameras.py` | Partly a, e, f | Arm planned. The MiR250 and its cameras are primitives. |
| E7Ap22k2g0A | `tour.py` (`cubxl_corrosion`) | Partly a, f | The CubXL is built from spec and photos, unlabeled. The audit is in the description. |
| RFvjUSDNbbk | `atom_container.py` | Partly a, d | The cup is DAL PR 647's meshes, with 0 of 1276 frames in collision. The dust fades on a timer, not where the brush passes (`:434`). |
| -Yu1D7RzNJc | `ot2_corrosion.py` | Complies (minor f) | Opentrons' own STEP with its pipettes, DAL's deck positions, and the audit stated in the description. |

## byu-vcl: LPBF videos (#444, PRs 488 and 448-451) and the fixed-shelf lab (#505)

| Clip (ids) | Script | Breaks | Why |
|---|---|---|---|
| wp_GlFkqbk0, BnfyI0YvbG4, fDnfb-WJl4A, WoKNLrSTmJY (video 1, machining and assembly) | `video1_build.py` over DAL `desktop-lpbf/cad/render_build.py`, `render_machining.py`, `render_vmc.py` at `61c286c` | **Breaks** a, b, c, d, f | The spindle head is a box (`render_vmc.py:14`). Tools are primitives sized from the cut (`render_build.py:681`). Stock vanishes by a moving half-space while the tool runs a made-up zigzag, not the CAM path (`:624`, `:648`). Parts fly in, held by nothing. 153 contact frames were listed but rendered anyway. |
| us9LYOtRNdk, L1aFSqDeqPw, pWMJBOHxw8w, NqLht3o8TIQ (video 2, installation) | `video2_install.py` | **Breaks** c, f | "No people are drawn: the lift table rolls and the parts go into place by themselves" (`:53`). 0 of 3099 frames since 12-05; the 12-01 cuts were never checked. |
| khfDIKXM-Ro, I0uVFJBE2yI, RlTw97RoaZA (video 3, two arms arrive) | `video3_robots.py`, `v3_plan.py` | Partly a, c, f | UR and 2F-85 vendor meshes, IK, RRT-Connect and FCL. The MiR250 is boxes, and its routes are "assumed", checked for clearance only. |
| tdc-mV19k20, 1sH-XdKgwCQ (video 4, 12-01 cut) | `video4a_powder.py`, `video4b_print.py` at `60be27d` | **Breaks** c, e, f | Sterling's review of this pass: "Interferences between things" and "Things moving on their own". 211 of 1284 frames had collisions; the descriptions say nothing. |
| EFTFO29aHCs (video 4a preview) | `video4a_powder.py` | Partly a, f | 0 of 12,285 frames, stated. The lift is invented, the container is lifted by a stand-in valve lever, and the MiR250 is boxes, none labeled. |
| crRA2z5okK0 (video 4b) | `video4b_print.py` | **Breaks** c, e, f | 149 of 6441 contact frames rendered, the gripper up to 50 mm through a jar. Some moves are ones "the planner found no clear path for". Not in the description. |
| -dwLhk5w7_0 (fixed shelves 1) | `fixed-shelf-lab/film.py`, `geom.py` | **Breaks** a, b, c, e | The arm is "drawn as rods", posed by 2-D IK (`geom.py:396`). The gripper is three boxes. Motion is eased keyframes; the pallet changes hands on a timer. No collision code. |
| ttlOherVDmo (fixed shelves 2) | `film2.py`, `real_assets.py` | **Breaks** c, e, f | UR and 2F-85 vendor meshes, but a failed IK keeps the last pose. The tool point bobs on `sin(t*1.3)` (`film2.py:404`), and Retrieve is Deliver played backwards. No collision checks. |

## autonomous-cnt-growth

| Clip (ids) | Script | Breaks | Why |
|---|---|---|---|
| u57TF-3vG_Y | `design/robotics/cad/model.py` at `a87d6be` | **Breaks** a, b, f | MiR250 and top module are boxes, the Hand-E an envelope, unlabeled. Cosine joint interpolation between IK via points. |
| irP3TIo13ns | `design/growth/cad/render.py` at `ab146f1` | **Breaks** a, b, c | No arm: a fork envelope slides along a scripted line. |
| MS2v0uTSRfA, KGoRObB3XCg, DRpKVtLv0sU, x36m7t2XLv8, C65B3X23EuY, O4VFE1SYSoY, _5DYZqFcQRU (CAM toolpaths) | `fab/cam_clips.py` at `f527686` | **Breaks** a, b, d | G-code lines drawn over the finished part in a see-through stock box. Lathe ops are flat 2-D plots. No machine, vise, tool or holder. |
| DitwPIJWCU8 | `design/growth/options/cad/anim_opts.py` at `855082b` | **Breaks** a, b, c | The caption says the robot sets the carrier on the sled, but no robot is drawn: the carrier comes down on its own. |
| hOU6FQiWI-M, 8zQ6chgDsF0, dRmWr3xqKoI, UNrAEQ3AlH4 | `design/integrated/animate_assembly.py` | Partly a, b, c, f | UR's meshes, the planned path replayed, stopping before a known clash with a caption. Box MiR250 and Hand-E envelope in the first cut; reconstructions labeled only in the descriptions. |
| 31 robot-cell clips (S1-S4 as CAD render, MuJoCo and lab layout, and the #84 zooms) | `design/robotics/cell/{plan,check,render}.py` at `083a02a` | Partly c, e, f | UR and DFKI meshes, a Hand-E reconstruction (Robotiq doesn't allow publishing its CAD), exact checks with 0 failing pairs. But the joint moves are hand-routed, not planned. Lids snap open with nothing moving them. No arm-against-arm check, and no on-screen labels. |
| boOaenDjSWg, OZpruFlTx6w, at4CcjQcM9U (v5 machining) | `fab/machining_clips.py` at `dc3d76f` | Partly a, b, e, f | The G-code cuts voxel stock. But there is no machine, the tool, holder, vise and chuck are unlabeled primitives, and only gouges are checked. |
| UAZUd5hCEa8, _93d5PPuw9A, v2lVWOY2Ejg, A6H0J-ENZhU | turntables | Complies | Static, the makers' CAD beside labeled reconstructions. |

## digital-alloy-lab

| Clip (ids) | Script | Breaks | Why |
|---|---|---|---|
| cgjIHmbLaeo (catalog cup, PR 647) and the twist-collar clip | `atomizer-collection-cup/robot/catalog/video/scene_v.py`, `storyboard_v.py`; `robot/render_r.py` | **Breaks** a, b, c, e, f | The UR10e is "link capsules" (`scene_v.py:10`, `:305`) and the 2F-85 an "envelope" with box fingers (`:330`), unlabeled. Four configuration changes are cross-fades labeled "NOT WORKED OUT YET" (`storyboard_v.py:255`). The overlap check runs on every 6th frame. **Redone here**: [`catalog_cup_ur10e/`](catalog_cup_ur10e/). |
| O9lfApf5Cu4, S6jE4YJtS8E (desktop LPBF build v5) | `desktop-lpbf/cad/render_build.py`, `render_machining.py`, `render_vmc.py` at `62650d1` | **Breaks** a, b, c, d, e, f | A stand-in end mill sized from the cut's bounding box, a generic serpentine instead of the CAM path (`:679`), and stock removed by a plane sweep (`:728`). The robot steps in chapter 6 have no robot ("The robot isn't drawn"). |
| KRh8RKszbUo (FT-1 every step, ch. 2) and the full cuts fHOmK-BAYaE, OJ2m_4qL7kQ, OXjTpXVOhdg | `desktop-lpbf/fast-track/video/every-step/ch2/gcode_anim.py` at `4582bad` | **Breaks** a, b, d | The real G-code, but "a top view of the setup": no machine, vise or holder, the tool an orange ring and the stock a box, with the cut swept in 2-D. |
| fiUeDxkCFAE (copper DED) | `custom-ded/media/anim.py` at `598eb28` | **Breaks** a, c, f | Invented wall passes (24 full-width passes, `:705`). The wall does grow as the table passes, but the head and stages are envelopes, in a text-free clip. |
| HzcOsAJ6Els, id9v5olBjk0, FVzxie8CCY8, bifBarWd_Pw (fast track) | `desktop-lpbf/fast-track/video/scan.py`, `v2/`, `v4/` | Mostly complies | The lasing scenes use the real scan programs and timing, and the coupons grow. Assembly scenes are out of scope. |

## robot-arms

| Clip (ids) | Script | Breaks | Why |
|---|---|---|---|
| OF_-ywPkgMw (cell from a bare table; a simulation, not footage) | `bom/station-concept/from_scratch.py` at `ec2bf4e` | **Breaks** c, d, e | Prints grow in 14 flat slices with the head moving on sine waves (`:822`). The person's moves are scripted (`:890` "not simulated: a scripted move"). No problem list. |
| 7Xg6_tFL4l4, YnaTq2RrrnY (PiPER builds the doser, MuJoCo) | `bom/station-concept/full_assembly.py` at `1218914`, `bccf350` | Partly b, c, e, f | The PiPER is MuJoCo Menagerie's meshes, pinned and MIT. But it uses stock fingers rather than the lab's sleeves, and the tray-to-doser moves are eased joint interpolation. Deck parts drop in unheld. Collisions are checked on every 2nd frame, and 7 known touches are rendered. |
| Q1Hue16FM5c (print removal, issue 119) | `PiPER Sandbox Scripts/Print Removal/render_sim.py` at `ccb97a4` | Partly a, b, e, f | The motion is the script's own dry-run trace. But the AgileX meshes are unpinned, the sleeves are boxes, unlabeled, and the checks use points and boxes rather than the drawn meshes. |
| OMGKChMFWMw | `piper-camera-mount/cad/power_assembly.py` | n/a | Wiring; the arm doesn't move. |
