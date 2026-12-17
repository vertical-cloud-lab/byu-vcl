# The Dec 18 video: a vertical lab for alloy discovery, and its digital twin

Issue #577. This is the hosted half of a 1920 × 1080, 30 fps, 2:15 narrated video. It shows the vertical-lab concept
(PR #318's scene) running with the digital twin (PR #427's round 6) over three simulated years. Everything here is
built from the repo. The ORC session renders the same shots in Unreal Engine and composites `final_dec18.mp4` with
this folder's `panels.py`, `narration.wav` and `shots.json`. The fallback cut made here, `fallback_dec18.mp4`, is the
PyVista animatic of every shot with the same panels and narration. It is attached to the draft release
`vlab-video-dec18-fallback`.

**All results in the video are simulated.** The twin's numbers are round 6c's `arms` rows: tier 1b, five-year runs read
to day 1095, policy `fast`, stock `generous`, 16 seeds per lab, replay seed 11. `twin_track.json` names every source
file and commit.

## The pieces, in build order

| File | What it is | Made by |
|---|---|---|
| `shots.json` | The storyboard: 5 shots (S2 in 6 subshots) with frames, cameras, stations and panel content. Also the layout (lab on the left 60 %, panel on the right 40 %), each shot's narration timings and the S3/S4 day maps | Written by hand. `narrate.py` fills in the narration timings and S3's day keyframes |
| `narration.md` | The narration: 231 words, US English, one line per shot with its anchor time | Written by hand |
| `narration.wav`, `narration.srt` | The voice: Kokoro v1.0 `af_heart` at 0.96, the repo's long-form voice (`vertical-lab/notes/narration.md`). 48 kHz mono at −16 LUFS, −1.5 dBTP, with subtitles | `narrate.py` |
| `twin_track.json` | The twin day by day for three years, for both labs: best-so-far per target, alloys tested, queues and busy-% per station group, spend, each design's composition, prediction ± sd and result, milestones. Also the 16-seed bands and S3's close-up | `twin_track.py` |
| `panels.py` | Overlays for any frame: the S1 title, S2 step labels, the S3 and S4 panels (right 40 %, 768 × 1080), the S5 headline card and end card, and the "Simulated" tag on every frame. 1920 × 1080 RGBA PNGs | — |
| `samples/` | Six sample panel frames (S3 start; S4 at days 60, 365, 730 and 1095; S5), plus right-40 % previews | `panels.py --samples` |
| `animatic.py` | A scene server. It builds the vertical-lab scene once (about 3 minutes, 2.7 GB), then takes commands: stills, renders, the collision audit, and code to run | — |
| `shots_program.py` | The scene at any time t: trays at the openings, the units and arms, the sample carrier, the S4 time-lapse, and each shot's camera. Its `plan()` plans S1–S3's arm moves | — |
| `arm_tracks.py`, `arm_tracks.json` | S1–S3's two UR10e arms and MiR250 bases, 30 fps, run in MuJoCo on the Menagerie UR10e, with the checks below. Each frame has each unit's base pose, joint angles (`q_rad`), gripper closure and TCP pose (`tcp_world`), and the sample carrier's pose (`carrier_world`), all in scene coordinates | `arm_tracks.py`; the world poses are read back from the scene |
| `audit/arm_audit_s1_s3.json` | The repo's collision audit (`collide.Auditor`, round 11) on every frame of S1–S3 | `animatic.py` `audit` |
| `compose.py` | Composites the animatic's frames under the panels, with the narration, into `fallback_dec18.mp4`, plus a 480p preview | — |
| `flash_check.py` | A photosensitive-flash check for any finished cut, after WCAG 2.3.1: no more than three general flashes in any second over more than a quarter of a 10° field. See [Flashes](#flashes) | — |

## Rebuilding

Set up once. This is what the hosted runner had: Python 3.14, and Ubuntu packages `ffmpeg xvfb libgl1 libosmesa6
fonts-dejavu-core`.

```bash
export PIP_TIMEOUT=600 PIP_RETRIES=2
pip install numpy scipy matplotlib pillow pyvista vtk mujoco kokoro-onnx soundfile imageio-ffmpeg num2words \
    cadquery trimesh pycollada python-fcl manifold3d coacd psutil simpy qrcode opencv-python-headless
```

1. **Twin data:** fetch the round 6 branch, then build the track:
   `git fetch origin +refs/heads/claude/twin-round6:refs/remotes/origin/claude/twin-round6`, then
   `python3 twin_track.py`. It reads the rows and event logs with `git show`, so nothing is checked out.
2. **Narration:** put Kokoro's model files in `/tmp/kokoro` (`kokoro-v1.0.onnx` and `voices-v1.0.bin`, from
   kokoro-onnx's `model-files-v1.0` release), then run `python3 narrate.py`. It speaks each line of `narration.md`,
   places it at its anchor (or 0.25 s after the line before), checks that each shot's lines end at least 0.5 s
   before the shot does, and normalizes the mix to −16 LUFS. It writes `narration.wav`, `narration.srt` and the
   timings in `shots.json`.
3. **Panels:** `python3 panels.py --frames 0-4049 --outdir /tmp/vwork/panels --workers 4` (about 4 minutes).
   `python3 panels.py --samples` remakes `samples/`.
4. **Scene server:** from this folder, start
   `xvfb-run -a -s "-screen 0 1920x1080x24" python3 animatic.py serve`. It is ready once
   `/tmp/video_dec18_anim/ready` exists. Send it commands with `python3 animatic.py send '<json>'`. To run a second
   server, set `ANIM_CMD_DIR` to another folder.
5. **Arm tracks:** S1–S3 only.
   - Plan the moves against the scene:
     `python3 animatic.py send '{"cmd":"exec","code":"P = A.load_program(); P.plan(); print(P.reference())"}'`.
     This writes `/tmp/vwork/arm_ref.json`.
   - Fetch MuJoCo Menagerie (commit `c78175e`) to `/tmp/menagerie_dl/mm`, then run `python3 arm_tracks.py` to write
     `arm_tracks.json`.
   - Reload the program so it reads the tracks:
     `python3 animatic.py send '{"cmd":"exec","code":"A.load_program()"}'`.
   - Audit:
     `python3 animatic.py send '{"cmd":"audit","t0":0,"t1":70,"fps":30,"out":"audit/arm_audit_s1_s3.json"}'`
     (about 5 minutes).
6. **Animatic frames:** `python3 animatic.py send '{"cmd":"render","t0":0,"t1":10,"fps":30,"out":"/tmp/vwork/frames"}'`,
   and likewise for each range in the render plan below. Frames are named by their 30 fps frame number. Existing
   frames are skipped unless `"overwrite": true` is passed.
7. **The cut:** `python3 compose.py` writes `fallback_dec18.mp4`, then `python3 compose.py --preview` writes
   `preview_480p.mp4`. Check it with `python3 flash_check.py fallback_dec18.mp4` (about 20 s).
8. **Release:** `gh release create vlab-video-dec18-fallback --draft --target <commit> fallback_dec18.mp4`
   (or `gh release upload vlab-video-dec18-fallback fallback_dec18.mp4 --clobber` to replace the file).

### Render plan

| Shot | Time (s) | Animatic rate | Lab camera |
|---|---|---|---|
| S1 | 0–10 | 30 fps | From high over the room down to eye height in the aisle's west end: both Shuttles' openings in three-quarter view. The glide slows where the camera is low (`s1_u`) |
| S2a–f | 10–45 | 30 fps | Close on each station: doser, press, atomizer, sieve, LPBF printer, EDM, then the tensile tester |
| S3 | 45–70 | 30 fps | Wide three-quarter of the Shuttles and the station row, the lab kept in the left 60 % |
| S4 | 70–115 | 30 fps | High wide of the whole lab, a 10° orbit, the lab kept in the left 60 % |
| S5 | 115–135 | 30 fps | Pull-back and rise from the Shuttles to a high wide, then a hold under the end card |

The first cut was rendered at lower rates (S1 at 30 fps, S2, S3 and S5 at 15, S4 at 10). The second pass rendered every
shot at 30 fps. A 1080p frame takes 0.5–2 s, and two servers share the four cores.

`compose.py` holds each lab frame until the next one, so every output frame is 30 fps. The panels are drawn for all
4,050 frames.

## The arm in S1–S3: how it was made and checked

- **Plan.** `shots_program.Program.plan()` plans each move against the scene as it stands at that moment, with the
  repo's own planner, `robot.joint_to`. That planner tries every IK branch, nearest first. It checks the straight
  joint line with FCL on the drawn meshes, and if the line hits anything, it runs RRT-Connect around it. This is how
  `overview_speed.py` moves its units, and the reaches reuse that clip's audited ones: over a presented tray, in
  front of a floor machine, and the camera check on a dock's target post.
- **Run in MuJoCo.** `arm_tracks.py` loads MuJoCo Menagerie's `universal_robots_ur10e/ur10e.xml` and changes one thing.
  It moves the flange site from y = 0.100 m to UR's d6 = 0.11655 m, so Menagerie's flange sits where UR's
  kinematics, and the repo's `ur_arm.py`, put it. With Menagerie's base quaternion kept, the joint angles match
  `ur_arm.py`'s exactly, and the flange agrees with it to within 1 mm.
  - The six Menagerie actuators follow each planned move at 600 Hz, with an inverse-dynamics feedforward.
    `q_rad` holds MuJoCo's own joint angles, and `q_ref_rad` holds the plan.
  - At a cut between shots, the arm is set to the plan and starts at rest.
- **Checks.**
  1. MuJoCo contacts, every step. The arm's collision capsules, a box model of the 2F-85, and the held carrier
     against each other and against the MiR250, cabinet, plate and floor. Any contact deeper than 1 mm counts.
  2. Joint limits.
  3. Joint speeds against the UR10e's rated 120°/s (base and shoulder) and 180°/s (the rest).
  4. The repo's FCL audit on the rendered states of all 2,100 frames, under round 11's strict rules:
     - the arms, grippers and held carrier against everything visible, with 1.5 mm allowed only at a grasp or a
       release;
     - every moving group (MiRs, trays) against everything else.

  The results are in `arm_tracks.json` (`checks`) and `audit/arm_audit_s1_s3.json`.
- **Not simulated:** the MiR250's own driving. MuJoCo's arm base is fixed, and the bases follow the repo's route
  easing.

## What is simulated, and what is a stand-in

- **Every number** on screen and in the narration comes from the twin's simulated runs (round 6c), not from a lab.
- **The S3 prediction ± uncertainty** comes from a display model. It is a GP fitted to the replay's own aluminum
  results before each design starts. The heuristic that proposes the designs keeps no model, and the panel says so.
- **The sample carrier** (110 × 170 mm, a grip block and four cups) was drawn for this video. It is not a lab part.
- **Station activity** is drawn as stand-ins: the atomizer's melt glow (a warm, pulsing light on its chamber in the
  S2c close-up, an orange dot in the wide shots), the sieve stack's shake, the press reach, the tensile crosshead's
  pull and the doser's wait.
- **S4's time-lapse:** the trays cycling at the openings, the units hopping between their Shuttle and the stations
  (dock poses from the repo's floor check), the fading path trails and the slow day-night drift of the light all
  illustrate pace. They are not a replay of the twin's event log. The panel beside them is the replay. The light
  makes six cycles over the shot, not one per simulated day (see [Flashes](#flashes)).
- **The twin's station names** are grouped into generic ones (dose, atomize, sieve and powder QC, print, prep, EDM,
  tensile, SEM). The video names no outside groups.
