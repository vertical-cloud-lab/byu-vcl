# v3 of the Dec 18 video

Issue #577. v3 starts from v2's final cut (`final_v2_p3.mp4` on the draft release `vlab-video-dec18-v2`) and its
code (the ORC half's branch, `claude/issue-577-20261218-0312`). It works through Sterling's four notes on v2
(2026-12-18). The fallback cut, made with PyVista on the runner, is `fallback_v3.mp4` on the draft release
`vlab-video-dec18-v3-fallback`. Each improved cut is added there as a new asset; none replaces an earlier one. **All
lab and twin results shown are simulated.**

| Note | What v3 does |
|---|---|
| 1. The atomizer is the real machine | H1b and L3 show the lab's own model of its AMAZEMET rePOWDER ([`../repowder/model.py`](../repowder/model.py)), cut away at its mid-plane, with DAL's **measured** outlet cone and stock collection cup underneath (read straight from DAL's STEP and CAD code, pinned by commit and sha256). The melt leaves the nozzle as a thin stream (not drips) and lands on the plate at 45°. Droplets leave along the plate's face normal (up and to the right, as in the lab's footage), freeze, slide down the 45° floor and fall through the cone into the cup. Parts that aren't known are listed below, not invented. |
| 2. The wire EDM shows the catch | No physical prototype of a catch turned up anywhere in the lab's repositories (below). L6a uses **byu-vcl PR #328's comb with ejector pins**, the catch for flat bars: the wire cuts each E8 bar off the plate's face, the bar drops into its slot, a pin lifts it 65 mm, and the UR10e on the MiR250 closes on its upper grip end and draws it out. |
| 3. The real footage plays as video | H1a is a new 9 s shot: the lab's footage of its Nov 10 run, full frame, continuous at 30 fps in real time, tagged Real and credited. It plays on its own for 8 s, then the narration comes in, then H1b brings in the comparison. **It plays silent:** see [The footage](#the-footage-h1a). |
| 4. Numbers wait for the twin | Y2, Y3 and the closing cards are v2's, but drawn from one file, [`numbers_v3.json`](numbers_v3.json), by [`numbers_draw_v3.py`](numbers_draw_v3.py). With v2's numbers they draw the same pixels as v2 (checked at 11 times). See [Numbers](#numbers-one-file). |

v3 is 174.6 s (2:54.6), 4.1 s longer than v2 and under the 3:00 cap, but over the 2:45 target (v2 was 2:50.5).
The new footage and the longer H1 (+6.8 s), L3 (+0.2 s) and L6a (+2.5 s with L5) are paid for by v2's pauses and
transitions: W1 −0.6 s, W2 −2.1 s, H2 −2.2 s (three pauses with nothing said) and L6c −0.5 s, each sped up smoothly
in the middle only (`timemap_v3.py`, "warp"). v2's rules hold: 30 fps, text at least 56 px (28 pt), no static hold
over 6 s, no camera inside geometry, and every changed narration line through `cringe-filter`.

## Files

| File | What it is |
|---|---|
| [`timemap_v3.py`](timemap_v3.py) | v3's timeline as pieces of v2's: `lin` (1:1), `warp` (a C1 speed-up where nothing is said) and `new` (H1a, H1b, L3, L6a). `to_v2`, `from_v2` and `v2_frame` map between the two, so every v2 shot plays the same picture at the same narration as in v2 |
| [`storyboard_v3.py`](storyboard_v3.py) → [`shots_v3.json`](shots_v3.json), [`storyboard_v3.md`](storyboard_v3.md) | The storyboard: v2's shots moved through the time map, the four new shots, and the narration's new lines (`NEW_LINES`, the one place for their words). It keeps the timings `narrate_v3.py` has measured |
| [`program_v3.py`](program_v3.py) | The new shots in PyVista, run in v1's scene server beside `program_v2.ProgramV2` (which it builds and uses for every other shot): the rePOWDER set (H1b, L3) and the EDM set (L6a), their cameras, and a deterministic spray |
| [`dal_outlet_v3.py`](dal_outlet_v3.py) | Fetches DAL's cone STEP and stock-cup CAD at a pinned commit (sha256 checked), builds the cone, the cup and the KF-50 joint, halves them at the cutaway plane and places them under the model's chamber |
| [`graphics_v3.py`](graphics_v3.py), [`footage_v3.json`](footage_v3.json) | The 2D shots and overlays in v3's time: H1a's footage, H1b's comparison panel and labels, the labels on L3 and L6a, the network inset; v2's graphics everywhere else |
| [`numbers_v3.py`](numbers_v3.py) → [`numbers_v3.json`](numbers_v3.json), [`numbers_draw_v3.py`](numbers_draw_v3.py) | Every twin number in Y2, Y3 and C1, and the lines that speak about them, in one file; and v2's charts and cards drawn from it |
| [`narrate_v3.py`](narrate_v3.py) → [`narration_v3.wav`](narration_v3.wav), [`narration_v3.srt`](narration_v3.srt) | v2's voice and rules: speaks the lines (cached), places them (v2's lines where v2 had them, through the time map), checks every line ends 0.5 s before its shot, mixes to −16 LUFS and −1.5 dBTP, and writes the word times the overlays key on (`cues` in `shots_v3.json`). Mixes H1a's own sound under the voice when `footage_v3.json` names a file |
| [`compose_v3.py`](compose_v3.py) | The fallback cut: every frame from `graphics_v3.compose` over v2's PyVista frames (v2's shots) or the new shots' frames, then H.264 with the narration, and a 9-frame contact sheet |

## Sources of the geometry

### The atomizer (H1b, L3)

The machine is the lab's own model of its AMAZEMET rePOWDER, [`../repowder/model.py`](../repowder/model.py), as
chapter 2 of the lab story uses it (millimeters, z up from the floor, the furnace on x = y = 0, the operator at −y).
v3 draws it cut at y = 0 and keeps the back half. Under it, the model's own outlet (an estimate) is replaced by DAL's
measured one.

| Part | Source | How well it is known |
|---|---|---|
| Ultrasonic stack: the plate (4.71 × 0.82 in, 119.6 × 20.8 mm) and the upper sonotrode (Ø 0.785 × 2.23 in, W-Ni-Fe), the plate square to the stack, the stack rising at 45° through the chamber's left wall | Measured on the machine, [DAL #159](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/159#issuecomment-6069616664) (byu-vcl #261 before the move, 8 Oct 2026); `model.py` `SETUPS["measured"]` | Measured. The stack's slide (where the stream lands, 75 mm from the plate's hole) is a choice the lab makes per run (DAL #164) |
| The plate's thickness (2.5 mm, the carbon-fiber plate), the Ti sonotrode below its tip, the booster, the transducer and its cover | Training-video stills | Estimated; the Mo plate's thickness is unknown |
| Crucible (Indutherm's GU500 section scaled to AMAZEMET's 225 cm³), sealing rod, rod adapter, holder arm, induction coil | Copied from `atomizer-charge/cad/charge_cad.py` of [DAL #152](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/152) (byu-vcl #222 before the move) | Scaled, not measured |
| Chamber ("aus500" housing): D-shaped in plan, left wall vertical, 45° underside, outlet under the rounded end; furnace body, cabinet, lid, latch, door and viewport | Training-video frames fitted to the maker's envelope (1000 W × 800 D × 1600 H mm, O&MM; feet 714 × 600, Facility Guide); the lid, its window and the viewport from DAL PR #189's measurements (±12 mm); [`../notes/repowder_refine.md`](../notes/repowder_refine.md) | Proportioned, about ±15 % |
| Outlet cone: KF-50 flange (OD 75.89 mm, bore 48.88 mm), sealing face 240 mm above the floor, funnel 210 mm across at the top, water jacket, 280 × 250 mm frame, side port, water fittings | DAL [`atomizer-collection-cup/`](https://github.com/vertical-cloud-lab/digital-alloy-lab/tree/9a6deb637f3460eeaa9537e0d7b14a981966f7fd/atomizer-collection-cup) `cad/out/machine_cone_section.step` and `dims/` (calipers and tape, 2026-12-04; the photo reads 243.7 mm for the face) | Measured. The two latches and grips on the cone's front fall in the cut-away half |
| Collection cup: KF flange and neck, conical reducer, DN65 butterfly valve, top plate, borosilicate tube in a perforated guard, bottom plate, four tie rods | DAL `cad/parts.py` `stock_cup()` (the AMAZEMET glass cup, from photos and video frames) | DAL marks many sizes ±10 %; its height (about 225 mm) is a sum of parts, not measured |
| KF-50 centering ring and clamp | DAL `cad/parts.py` `joint_hardware()` | Standard parts |

The DAL files are fetched at commit
[`9a6deb6`](https://github.com/vertical-cloud-lab/digital-alloy-lab/commit/9a6deb637f3460eeaa9537e0d7b14a981966f7fd)
and checked by sha256 (`dal_outlet_v3.FILES`). DAL's frame (z = 0 at the KF joint's mid-plane) is placed on the
model's outlet axis (x = 288 mm), with the sealing face 240 mm above the floor.

**What doesn't match, left as found.** The model's chamber is scaled from video and has a 104 mm hole over its
outlet. The measured cone's mouth is 210 mm across and its frame 280 × 250 mm, so in the cutaway the frame runs
78 mm past the model's rounded end. The model is the less certain of the two; a tape measure across the chamber's
bottom flange would settle it.

**Left out.** The model's own outlet estimates (its chute, valve, container, clamp, catch bowl and splash plate),
the HMI arm and screen (in front of the cut), and the utilities cabinet's internals and the charge slugs (not part of
the run).

**Not known, and drawn as a guess.**

- How far the stream falls: the nozzle's exit (1108 mm) and where the stream meets the plate (875 mm) are the
  model's estimates from video.
- The crucible's inside below the pour hole, and how the sealing rod seats.
- The droplets: speeds of 0.6–1.9 m/s along the plate's face normal with a spread, gravity, a little drag, bounces
  off the walls and the upper sonotrode, then a slide down the 45° floor. They illustrate the path, they aren't
  measured, and they are drawn at 0.22× real speed (as chapter 2 does). The plate's shake is exaggerated.
- Anything inside the cone (shields, baffles), and the heap in the cup.

### The wire EDM and its catch (L6a)

**No physical prototype of a catch was found.** Two separate searches of the lab's repositories (code, issues, pull
requests and their comments, and the photos attached to them) found no built catch. The nearest thing is PR #318's
simulated catch shelf, which became a catch comb with ejector pins in round 8 (commit `acbb3c1`, 2026-11-05), after
[Sterling's comment](https://github.com/vertical-cloud-lab/byu-vcl/pull/318#issuecomment-6646276541). PR #328
developed it into three catches, one per build orientation
([`../notes/edm_orientations.md`](../notes/edm_orientations.md), [`../edm_orientations.py`](../edm_orientations.py)):
a comb with an ejector pin for flat bars, a U trough for vertical bars, and a 45° channel with a stop. PR #328 says
of them: "our designs ... none is a product".

v3 uses **PR #328's comb with ejector pins**, because v2's E8 bars are printed flat:

| Part | Source |
|---|---|
| The comb: a slot per bar, its floor 0.5 mm under the bar's foot, walls 75 mm tall, 1.4 mm clear of the wire's plane; the ejector pins and their body | `../alloy_models.py` `COMB`, `catch_comb`, `ejector_pin`, `ejector_body` (PR #328). **Changed:** slots 11 mm wide (PR #328: 13 mm), so that each of v2's bars, 13 mm apart, has its own slot; only the comb's +x arm (the bars sit right of the plate's center) |
| The pick: the pin lifts the bar 65 mm; the gripper comes in level from 130 mm back, closes 13 mm in from the bar's upper end, lifts it 75 mm and backs out 160 mm | PR #328's chapter 5 and `edm_orientations.md` ("A flat bar is lifted by its ejector pin and taken by its upper end, level") |
| The plate on edge against an angle plate, the vertical wire slicing across its face | PR #328 ("one zero-point receiver on an angle plate takes the plate on edge for all three"). The wire runs 0.6 mm off the face here (PR #328: 1.2 mm, through 2.5 mm ribs; v2's bars have no ribs) |
| The plate and its parts | v2's build plate (`program_v2._plate_parts`). Only the E8 bars are cut free: no catch is designed for the other parts, so they stay on the plate |
| MiR250, UR10e, Robotiq 2F-85 with PR #318's specimen fingers | The lab's assets (`../props.py`, `../robot.py`, `../ur_arm.py`); the arm 130 mm back on the MiR's top at 800 mm, the MiR 914 mm in front of the plate's face, as unit 0 docks at the lab's EDM. The arm's path is solved by inverse kinematics every frame (largest joint step 2.4° per frame) |
| Wire head, guides, table, strap clamps, angle plate | v2's stand-ins; the lab has no model of its EDM machine |

### The footage (H1a)

The lab's own atomizer on its Nov 10, 2026 run, filmed with a phone through the view port: the melt stream lands on
the plate and throws a spray of droplets (YouTube [A9JGApq1X-A](https://youtu.be/A9JGApq1X-A), 0:32–0:47). v3 plays
DAL's excerpt of it, the middle panel of `docs/static/videos/teaser.mp4` at DAL
[`9a6deb6`](https://github.com/vertical-cloud-lab/digital-alloy-lab/blob/9a6deb637f3460eeaa9537e0d7b14a981966f7fd/docs/static/videos/teaser.mp4)
(sha256 `b3d6eaf1…`), at its own 30 fps in real time, cropped to the panel (the burned-in caption below it is cut
off). It is portrait, so it stands in the middle at full height over a blurred, darkened copy of itself.

**It plays silent.** None of the lab's own copies (DAL's teaser and run clips) has a sound track, and YouTube refused
every download of the original in this run ("Sign in to confirm you're not a bot"), from the runner and from a lab
Pi alike. `footage_v3.json` takes a clip with sound as a drop-in: set `video` (and `video_sha256`), `t_in` and
`crop` for the picture, and `audio`, `audio_t_in` and `audio_gain_db` for the sound; `duck_db` (−14 dB) is how far
it ducks under the voice. Then run `narrate_v3.py` and `compose_v3.py`. A longer clip without a burned-in caption
(the Oct 6 run, `FDRTt68Vfvo`, or the run in `want`) would also do.

## Numbers: one file

[`numbers_v3.json`](numbers_v3.json) holds every twin number Y2, Y3 and C1 show and the narration lines that speak
about them, with their provenance (twin round 6c on PR #427, 16 seeds per arm). For now it holds v2's numbers
unchanged. To drop in new ones: update the file (or `numbers_v3.py`, which writes it from the twin's outputs), run
`storyboard_v3.py` (it takes the lines from the file), `narrate_v3.py` (it re-speaks only the lines that changed and
checks they still fit), then `compose_v3.py`. `python3 -c "import numbers_draw_v3 as N; N.check_same_as_v2()"`
confirms that with v2's numbers the charts and cards are v2's, pixel for pixel.

## Narration

v2's voice (Kokoro v1.0 `af_heart`, speed 0.96) and rules. Five lines are new or changed; every other line is v2's,
at v2's place in the picture. Each new line scores below zero on `cringe-filter score -c any` with no `lint`
findings.

| Shot | Line | cringe-filter |
|---|---|---|
| H1b (from 36.8 s, over the end of the footage) | Ultrasonic atomization makes powder in small batches, in house. Melt pours onto a vibrating plate and leaves as fine droplets. | −0.38 |
| H1b | Gas atomization needs a large melt for every composition. (v2's) | −0.80 |
| L3 | Then the charge melts and falls in a thin stream onto the vibrating plate, which throws it off as fine powder. | −1.90 |
| L6a | Wire EDM cuts the bars free into a catch, and the robot picks each one up. | −0.91 |
| L6b | Bars are pulled until they neck and break, and a microscope shows the structure behind each result. (v2's second half, placed so the pause after "break" starts as the bar breaks) | −0.93 |

v2 said "Melt drips onto a vibrating plate"; the rePOWDER's melt leaves as a stream. "A thin stream of melt lands on a
vibrating plate" scored +1.03, so H1b says "pours" and L3's close-up names the stream.

## Rebuilding

Set up the runner as in v2's README (`../video-dec18-v2/README.md`), plus `cadquery` for `dal_outlet_v3.py`.

1. Start v1's scene server (`../video-dec18/animatic.py serve` under `xvfb-run`), load `program_v2.ProgramV2` and
   render v2's lab frames (75.5–86.5, 93.5–108.5, 111.8–115.3 and 120.5–170.5 s) to `/tmp/v3/lab_v2`.
2. Load `program_v3.ProgramV3` in a server (about 25 s on a fresh one) and render the new shots (37.8–50.6,
   88.4–95.6 and 109.2–116.4 s) to `/tmp/v3/lab_new`:

   ```bash
   cd vertical-lab/video-dec18
   python3 animatic.py send '{"cmd":"exec","code":"import sys; sys.path.insert(0, \"<abs>/vertical-lab/video-dec18-v3\"); import program_v3 as P3; A.program = P3.ProgramV3(A)"}' 1200
   python3 animatic.py send '{"cmd":"render","t0":37.8,"t1":50.6,"fps":30,"out":"/tmp/v3/lab_new"}' 7200
   ```
3. `python3 storyboard_v3.py`, `python3 narrate_v3.py`, then `python3 compose_v3.py --out /tmp/v3/fallback_v3.mp4`.
