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
| 3. The real footage plays as video | H1a is a new 9 s shot: the lab's own footage, full frame, continuous at 30 fps in real time, tagged Real and credited. It plays on its own for 8 s, then the narration comes in, then H1b brings in the comparison. It comes in two versions (see [The footage](#the-footage-h1a)): DAL's teaser excerpt of the Nov 10 run, **silent** (`fallback_v3_r6.mp4`), or a phone video of the Nov 13 run **with its own sound** (`fallback_v3_r5_sound.mp4`). |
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
| [`graphics_v3.py`](graphics_v3.py) | The 2D shots and overlays in v3's time: H1a's footage, H1b's comparison panel and labels, the labels on L3 and L6a, the network inset; v2's graphics everywhere else |
| [`footage_v3.py`](footage_v3.py), [`footage_v3.json`](footage_v3.json), [`footage_v3_sound.json`](footage_v3_sound.json) | H1a's clip: which file, where it starts, its crop, its sound and how far that ducks under the voice. `footage_v3.json` is the default (silent); `V3_FOOTAGE=footage_v3_sound.json` picks the clip with its sound for `narrate_v3.py` and `compose_v3.py`. Files are fetched by pinned DAL commit or GitHub attachment and checked by sha256 |
| [`numbers_v3.py`](numbers_v3.py) → [`numbers_v3.json`](numbers_v3.json), [`numbers_draw_v3.py`](numbers_draw_v3.py) | Every twin number in Y2, Y3 and C1, and the lines that speak about them, in one file; and v2's charts and cards drawn from it |
| [`narrate_v3.py`](narrate_v3.py) → [`narration_v3.wav`](narration_v3.wav), [`narration_v3.srt`](narration_v3.srt) | v2's voice and rules: speaks the lines (cached), places them (v2's lines where v2 had them, through the time map), checks every line ends 0.5 s before its shot, mixes to −16 LUFS with the true peak at −2 dBTP (so the AAC stays under −1.5), and writes the word times the overlays key on (`cues` in `shots_v3.json`). With the sound version's spec it mixes H1a's own sound under the voice into [`narration_v3_sound.wav`](narration_v3_sound.wav) |
| [`compose_v3.py`](compose_v3.py) | The fallback cut: every frame from `graphics_v3.compose` over v2's PyVista frames (v2's shots) or the new shots' frames, then H.264 with the mix (`--audio`), and a 9-frame contact sheet |
| [`check_cams_v3.py`](check_cams_v3.py) → [`checks_v3.json`](checks_v3.json) | The camera and arm checks of the new shots (see [Checks](#checks)) |
| [`dump_l6a_cut_v3.py`](dump_l6a_cut_v3.py) → [`l6a_cut_v3.json`](l6a_cut_v3.json) | L6a's cut, frame by frame: where the wire is and where its sparks are, written from `program_v3` in the scene server so that the overlays can draw the cut's light without the scene (see [r3](#r3-a-first-viewers-notes)) |
| [`unreal/`](unreal/): `record_v3.py`, `make_look_v3.py` → `look_v3.json`, `render_v3.sbatch`, `compose_final_v3.py` | The Unreal inputs for the new shots, the ORC job and the final compositor (see [Unreal](#unreal)) |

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

**Where else I looked.** The atomizer station in PR #318's lab model (the r21 lab scene, [`../lab.py`](../lab.py)
`_repowder`) is built from this same `model.py`, but merged into one mesh per color (`repowder:c<i>`), so it can't be
cut away; v3 builds from `model.py` directly.
`vertical-cloud-lab/vendor-cad` could not be read from this run (HTTP 404 with this run's token, so it is either
private to the app or absent). The code search across the lab's repositories found no vendor or reconstructed CAD of
the rePOWDER beyond `model.py` and DAL's outlet, and the maker's operating manual is behind a private link (DAL
#143). The DAL atomizer threads (#125–#164) gave the measurements above (#159, #152, PR #189) and the photos and
frames the chamber is proportioned from.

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

That version (`footage_v3.json`, the cuts `fallback_v3.mp4` and `fallback_v3_r2.mp4` to `_r6.mp4`) **plays silent.** DAL's
teaser has no sound track, and YouTube refused every download of the original in this run ("Sign in to confirm
you're not a bot"), from the runner and from a lab Pi alike.

**With its own sound** (`footage_v3_sound.json`, the cuts `fallback_v3_r2_sound.mp4` to `_r5_sound.mp4`): the lab's Nov 13, 2026 run,
one continuous handheld phone take by Gage Erickson (iPhone 14, 1080p30, portrait), attached to
[DAL #269](https://github.com/vertical-cloud-lab/digital-alloy-lab/issues/269) (sha256 `19dcdf67…`). Of the videos attached to
the DAL atomizer threads, it is the only one found that shows the machine running, with sound. H1a plays 1.6–10.6 s
of its 18.5 s: the view port with the stream landing on the plate and spraying, a quick pan down to the collection cup
glowing as hot powder falls in, and back up to the view port. Its sound is the machine running, a steady hum with
no speech. It plays on its own about 5 dB under the narration (−21.4 LUFS against −16), fades in over 0.3 s, ducks
14 dB once the narration starts, and fades out over H1b's first 1.5 s. **One caveat:** DAL #269 is the run whose collection cup failed (its seals melted and its glass
cracked), so the glowing cup in the clip is that run's.

The two side by side, six frames each from H1a
([`stills/h1a_two_versions.jpg`](stills/h1a_two_versions.jpg)): the Nov 10 excerpt stays on the view port, with the
stream landing on the plate and the spray, all 9 s. The Nov 13 clip opens on the view port, then pans past the
machine's side to the glowing cup and back.

To use another clip, copy a spec and set `video` (with `video_sha256`), `t_in` and `crop` for the picture, and
`audio`, `audio_t_in` and `audio_gain_db` for the sound; `duck_db` is how far it ducks under the voice. Then run
`V3_FOOTAGE=<spec> python3 narrate_v3.py` and `V3_FOOTAGE=<spec> python3 compose_v3.py --audio narration_v3_<variant>.wav`.
The Nov 10 run's original (`A9JGApq1X-A`) or the Oct 27 run in the default spec's `want` would also do.

## Numbers: one file

[`numbers_v3.json`](numbers_v3.json) holds every twin number Y2, Y3 and C1 show and the narration lines that speak
about them, with their provenance (twin round 6c on PR #427, 16 seeds per arm). For now it holds v2's numbers
unchanged. To drop in new ones: update the file (or `numbers_v3.py`, which writes it from the twin's outputs), run
`storyboard_v3.py` (it takes the lines from the file), `narrate_v3.py` (it re-speaks only the lines that changed and
checks they still fit), then `compose_v3.py`. `python3 -c "import numbers_draw_v3 as N; N.check_same_as_v2()"`
confirms that with v2's numbers the charts and cards are v2's, pixel for pixel. The other direction was tested
too: with a card's value and two node counts changed in a copy of the file, C1's card and Y2's count panel drew
the new values.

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

## Checks

[`check_cams_v3.py`](check_cams_v3.py) runs in the scene server with `ProgramV3` loaded and writes
[`checks_v3.json`](checks_v3.json). Results for r2 (r3 to r6 moved no camera, arm or bar, so they stand):

| Check | Frames | Result |
|---|---|---|
| Camera clearance, H1b | 384 | Passes. The camera is never within 300 mm of any actor's bounding box (it stands 2.5–3.5 m back) |
| Camera clearance, L3 | 216 | Passes. Nearest 274 mm, the chamber, at 91.6 s |
| Camera clearance, L6a | 216 | Passes. Nearest 157 mm, the arm's upper arm, at 115.5 s |
| The arm and the held bar against the set, L6a | 216 | Passes. Closest 3.0 mm: the held bar and its neighbor as it rises, at 114.1 s |
| The held bar against its own plate face, comb slot and ejector pin | 216 | Passes. It touches them (it leaves its kerf and slot along them) but never goes into one |

A frame fails a camera check if the camera is inside a mesh or within 60 mm of one, and the arm check under 2 mm.
The first run of the arm check failed every frame, on two contacts that are by design: the arm's base link on the
cabinet it is bolted to, and the held bar against the plate it was cut from. Those two are now left out of the
2 mm test, and the second is tested for penetration instead (signed distance, fails below −0.05 mm). The largest
joint step of the arm's path is 2.4° per frame.

Also checked on the composed frames:

- **Text.** Every text drawn by `graphics_v3.py` is 56 px or larger (28 pt at 1080p), as in v2.
- **Static holds.** No hold over 6 s. Measured as the mean change from frame to frame on a 240 × 135 gray copy, the
  longest stretch below 0.5 levels is 5.9 s, at H2's start (50.6–56.5 s), where the pipeline's boxes appear one at a
  time, too small to move the mean. The only frames with no change at all are the end card's last 2.5 s.
- **Loudness.** −16.1 LUFS integrated, peak −1.9 dBFS after AAC, both cuts.

## r3: a first viewer's notes

A reviewer who had seen neither the video nor its code watched r2's frames (one a second, the new shots six a
second) and listed what a first-time viewer would miss. r3 (`fallback_v3_r3.mp4`, `fallback_v3_r3_sound.mp4`) acts
on five of the eleven notes. Each claim was checked in the scene or the frames first.

| Note | r3 |
|---|---|
| L6a: the cut can't be seen. The sparks are in the kerf, behind the bars, and the bar drops only 0.5 mm | Confirmed. The cut's light is now drawn over the frame: a glowing line along the wire where it is inside a bar, and a flickering glow at each spark. Both come from [`l6a_cut_v3.json`](l6a_cut_v3.json), so they follow the wire from bar to bar and go dark in the gaps between bars. A "Wire" label points at the wire while "Wire EDM cuts the bars free" is said. The overlay is drawn in both routes, over the Unreal frames too |
| L3: the droplets look like small cubes | Confirmed (6-sided spheres). They are 12-sided in L3's close-up now, and L3 was rendered again. H1b keeps 6, where a droplet is a few pixels across. The Unreal record has its own droplets (8-sided) and is unchanged |
| L3: the plate's label covers a corner of the network inset | Confirmed (by about 35 px). A label that would touch the inset now moves to its left |
| H1b: the gas atomization cards are up 1.0 s and 1.4 s | Confirmed. The gas side now comes in 0.3 s after the ultrasonic side, not 0.6 s, so the cards are up about 1.5 s and 1.9 s (at half fade). Each row is tied to its line of narration, so the rows themselves are unchanged |
| H1a, sound version: the pan down to the cup isn't explained | A note at the top left, "Hot powder falling into the collection cup", from 3.0 s to 5.9 s of the clip (`notes` in [`footage_v3_sound.json`](footage_v3_sound.json)) |
| L6a: the gripper seems to pass through the wire | Not so. Measured in the scene every frame: the wire passes only through the bar being cut (110.67–110.9 s), then parks 164 mm from it. The gripper's box comes no closer to the wire than 137 mm. Unchanged |
| H1b and L3: the plate and horn's layout looks odd | Unchanged. It follows the lab's footage (DAL #219), where the stream lands at the plate's tip |
| H1b: the stream is small; the gas side has no scale | Unchanged |
| L3: the charge is orange before it melts, and the nozzle's bore stays empty | Unchanged; both are simplifications of the model |
| H1b: the cards cover the cone and cup | Unchanged. The cone and cup have their own shot, L3 |

The Unreal inputs (the record and `look_v3.json`, bundle r2) are unchanged by r3: everything r3 changed is either an
overlay, which `compose_final_v3.py` draws over the Unreal frames as it does over PyVista's, or PyVista's droplets.

## r4: a second first viewer

A second reviewer, again with only frames and subtitles, watched r3's new shots. r4 (`fallback_v3_r4.mp4`,
`fallback_v3_r4_sound.mp4`) acts on three of its notes. All three are overlays, so only H1b's and L6a's frames
changed: compared frame by frame with r3, the cuts differ at 44.8–46.2 s, 109.5–110.8 s and 111.9–112.9 s and
nowhere else. The Unreal inputs are unchanged again.

| Note | r4 |
|---|---|
| L6a: the glow down each bar reads as the bars being split lengthwise, not cut off the plate | The wire's label says what the cut does: "Wire, cutting the bars off the plate" |
| L6a: a bar rises out of the catch by itself | The pin that lifts it is inside the comb, out of sight. "Catch" now hands over to "Ejector pin", pointing at the bar's foot as the pin lifts it |
| H1b: the numbers flash past and are never said | The batch sizes' ultrasonic card comes in 1 s before "melt" (v2 showed that row for 3.6 s, r3 for 2.1 s). The prices are unchanged |
| H1a: 8 s with no narration over the real footage | As note 3 asks. The silent version has nothing at all for those 8 s; the sound version has the machine and its note. The reviewer preferred the sound version |
| H1a, sound version: about 3.5 of its 9 s are blurred hand-held pans | Unchanged: note 3 asks for the clip continuous and in real time. A point for the choice of version |
| L6a: the wire stays strung through the robot's path, and at 116.0–116.3 s the held bar passes in front of it | Unchanged. It is the camera's angle, not a collision (r3's check: no closer than 137 mm) |
| H1b: the gas side moves before gas is mentioned and is drawn small; its "$8,000–25,000 per run" against "≈ $25,000 for every composition" at 0:25 | r5: the gas drawing is dimmed to 35 % until "Gas atomization ...", then comes up over 0.6 s. Its size and the two cost figures, all v2's, are unchanged; the figures are worth settling with the numbers ping |
| L3: the droplets are as wide as the stream, more marbles than fine powder | Unchanged. They are drawn far larger than real powder so that they can be seen |
| Minor: the coil's leads are the melt's orange; the inset says "Ultrasonic" over the press; mixed colors in the sieve (L4); "E8 bars" is jargon | Unchanged; all v2's |

**r5** (`fallback_v3_r5.mp4`, `fallback_v3_r5_sound.mp4`) dims H1b's gas drawing until gas is named, as in the table,
and keeps H1b's "Plate, ~40 kHz" label clear of the gas panel: from 43.9 s the camera's move had pushed its box up to
29 px over the divider, in every cut since r1. Only 37.9–45.9 s differ from r4.

**r6** (`fallback_v3_r6.mp4`) gives the silent version a note like the sound version's, "Melt landing on the
vibrating plate", 1.0–6.0 s into H1a (`notes` in [`footage_v3.json`](footage_v3.json)), so that its 8 s without
narration say what is on screen. Only 29.9–34.7 s differ from r5. The sound version doesn't change: made again, it is
byte for byte `fallback_v3_r5_sound.mp4`, so that stays its latest cut.

## Unreal

The new shots are ready for an Unreal render on ORC, by v2's route (`../video-dec18-v2/unreal/README.md`, which is
v1's route and PR #488's pipeline). Nothing has been rendered in Unreal yet. Every other shot of v3 is one of v2's
Unreal parts (`v2_L1.mp4` … `v2_C2.mp4`, polish 3), taken through the time map when the cut is composited, so only
H1b, L3 and L6a need rendering.

| File | What it is |
|---|---|
| [`unreal/record_v3.py`](unreal/record_v3.py) | Records `ProgramV3` for every frame of H1b, L3 and L6a, back to back as one record `v3` (816 frames), through v1's `Recorder`. The spray becomes small sphere actors that each follow one droplet of the program's own precomputed spray, in pools per shot and age band; the EDM's sparks a pool of 30. Also writes the lights the scene doesn't hold (the wire's path, the spark count, the sets' positions) |
| [`unreal/make_look_v3.py`](unreal/make_look_v3.py) → `unreal/look_v3.json` | v2's look, plus depth of field per shot (f/8 on H1b, f/4 on L3, f/5.6 on L6a), key and rim spots on the rePOWDER's cutaway, a flickering melt glow where the stream lands, a dimmer one at the pour hole, and v2's light riding the EDM wire. The two melt lights follow the program's stream: on all through H1b; in L3 the pour hole's comes up as the rod lifts (1.2 s in) and the plate's when the stream lands (1.85 s in), so the plate is dark until then |
| [`unreal/render_v3.sbatch`](unreal/render_v3.sbatch) | `render_v2.sbatch` with v3's record, look and parts (`_H1b` 0–384, `_L3` 384–600, `_L6a` 600–816) |
| [`unreal/compose_final_v3.py`](unreal/compose_final_v3.py) | The final cut: v2's Unreal parts for v2's shots (graded for day and night by v2's `grade_v2.py`), v3's parts for the new shots, and `graphics_v3.compose` over both, with the narration (or the mix with the footage's sound). Any lab frame no part has comes from the fallback cut, and `compose_report.json` lists where every frame came from |

**Recorded and checked (2026-12-18).** The record `v3` has 816 frames and 5,982 actors (about 17 minutes in the
scene server: half planning the droplets' slots, half recording). Cooked with `look_v3.json`, the bundle has 5,296
objects (727 never shown and skipped, among them the program's own spray and spark glyphs), 1,798 meshes,
5.0 M triangles, 724 materials and 430,029 transform keys, with its camera cuts at record frames 0, 384 and 600, the
three shots' starts. `lpbf/check.py` passes ("all checks passed"): the geometry and motion agree with the record to
0.0015 mm under every importer convention, the camera exactly, and what is shown on 263,208 actor-frames. The bundle
is `v3_bundle_r2.tar.zst` on the release (95,098,520 bytes, sha256
`e7966c716acd59a4dc770484509ca482bf3a8d3bfeec4379db3ba1df106eaa45`). The release is a draft, which `gh release
download` may not find by its tag; fetch the asset by id instead: `gh api -H "Accept: application/octet-stream"
repos/vertical-cloud-lab/byu-vcl/releases/assets/902525898 > v3_bundle_r2.tar.zst`. It replaces
`v3_bundle.tar.zst` (asset 902455802), whose two melt lights were on from L3's first frame, before the rod lifts. Only
the look's light keys differ between the two; the meshes and the animation are byte for byte the same, and the new
one passes `lpbf/check.py` too. The record itself is
`v3_record.tar.zst` (asset 902505406, 81,612,194 bytes, sha256
`1eef317e4496dacbc95544b5c2bde29e1c928f4886c9155bc382dd00effbf504`), for cooking again with a changed look
without the scene server; unpack it to `/tmp/v3u/rec`. `record_v3.preview` poses the record's own
droplet and spark actors at six times, and they match the program's frames
([`unreal/stills/record_preview_vs_program.jpg`](unreal/stills/record_preview_vs_program.jpg)). A second run of the
record in the same server gave the same `index.json` and the same keys for everything shown. Only hidden droplet and
spark slots differed, parked where the first run left them. The stand-in test of `compose_final_v3.py`
(PyVista frames encoded as parts, v3's L6a left out) took 2,385 frames from v2's parts, graded 806 of them, and
filled L6a from the fallback cut. Its frames match the fallback cut's within 1.5 gray levels on average (the parts'
encoding), the 2D shots exactly, and Y2 and Y3 come out about 7 levels darker, which is v2's day and night grade.
A second run in the same work folder made the version with H1a's own sound (`V3_FOOTAGE=footage_v3_sound.json`,
`--audio narration_v3_sound.wav`, `--fallback fallback_v3_r2_sound.mp4`). It drew H1a's 270 frames again and took L6a
from the new fallback, and kept the other 5,022. Its H1a matches `fallback_v3_r2_sound.mp4` within 0.3 gray levels,
and the mix measures −16.1 LUFS, as that cut does. That run also fixed two things a second run would have got wrong:
before, frames made earlier were kept whatever they were made from, so H1a would have kept the first version's
picture under the second's sound, and frames from an earlier fallback cut would have stayed. H1a's frames now carry
the footage spec they were drawn with (`frames/footage_spec.json`), each fallback cut gets its own folder, and the
report says where every frame came from, including the ones kept from before. The same held for the overlays, which no
lab frame dates: after the numbers ping changes `numbers_v3.json`, a second run would have kept the old cards. The
frames now carry a hash of everything the overlays draw from (`frames/overlay_inputs.txt`: the code and data at the
top of this folder and v2's, and v1's twin track), and all are made again when it changes. Tested by changing one of
C1's values: all 5,238 frames were made again, and the two cuts differ only where that card is on screen
(164.5–166 s).

Run again with r6's code (the sound version, in the same work folder, `--fallback fallback_v3_r5_sound.mp4`), it made
all 5,238 frames again, since the overlays' inputs had changed, and took L6a's 216 frames from that cut. It matches
`fallback_v3_r5_sound.mp4` within 0.8 gray levels at 11 of 13 times checked across H1a, H1b, L6a and the end, with
r3 to r6's labels, notes and cut light in place, at −16.1 LUFS. The other two are expected: L3 (1.3), whose stand-in
part was encoded before the droplets were made round, and Y2 (6.8), which the compositor grades for night.

To render (from `vertical-lab/video-dec18/unreal`, as v2's README steps 3 to 6):

```bash
python3 ../../video-dec18-v3/unreal/make_look_v3.py /tmp/v3u/rec/v3 ../../video-dec18-v3/unreal/look_v3.json
python3 lpbf/cook.py /tmp/v3u/rec/v3 /tmp/v3u/bundles/v3 --look ../../video-dec18-v3/unreal/look_v3.json
python3 lpbf/check.py /tmp/v3u/rec/v3 /tmp/v3u/bundles/v3      # "all checks passed"
tar -C /tmp/v3u/bundles -cf - v3 | zstd -10 -T0 > /tmp/v3u/v3_bundle_r2.tar.zst
# on ORC: v2's work folder layout with look_v3.json and bundles/v3, then
sbatch --export=ALL,W=$W,MODE=all,STILLS=60:250:350:450:560:660:735:790 render_v3.sbatch
# on the runner, with v2's twelve parts (polish 3) and v3's three:
python3 ../../video-dec18-v3/unreal/compose_final_v3.py --parts-v2 <v2 parts> --parts-v3 <v3 parts> \
    --fallback fallback_v3_r6.mp4 --out final_v3.mp4
# or with H1a's own sound (V3_FOOTAGE is read relative to video-dec18-v3/):
V3_FOOTAGE=footage_v3_sound.json python3 ../../video-dec18-v3/unreal/compose_final_v3.py --parts-v2 <v2 parts> \
    --parts-v3 <v3 parts> --audio ../../video-dec18-v3/narration_v3_sound.wav --fallback fallback_v3_r5_sound.mp4 \
    --out final_v3_sound.mp4
```

Pass the newest fallback cut of the same version: a lab frame that no part has is taken whole from it, overlays and
all, so an older cut would bring back its older labels.

## Rebuilding

Set up the runner as in v2's README (`../video-dec18-v2/README.md`), plus `cadquery` for `dal_outlet_v3.py`.

1. Start v1's scene server (`../video-dec18/animatic.py serve` under `xvfb-run`), load `program_v2.ProgramV2` and
   render v2's lab frames (75.5–86.5, 93.5–108.5, 111.8–115.3 and 120.5–170.5 s) to `/tmp/v3/lab_v2`.
2. Load `program_v3.ProgramV3` in a server (between 25 s and 7 minutes in this run, depending on what the server
   already held) and render the new shots (37.8–50.6,
   88.4–95.6 and 109.2–116.4 s) to `/tmp/v3/lab_new`:

   ```bash
   cd vertical-lab/video-dec18
   python3 animatic.py send '{"cmd":"exec","code":"import sys; sys.path.insert(0, \"<abs>/vertical-lab/video-dec18-v3\"); import program_v3 as P3; A.program = P3.ProgramV3(A)"}' 1200
   python3 animatic.py send '{"cmd":"render","t0":37.8,"t1":50.6,"fps":30,"out":"/tmp/v3/lab_new"}' 7200
   ```
3. `python3 storyboard_v3.py`, `python3 narrate_v3.py`, then `python3 compose_v3.py --out /tmp/v3/fallback_v3.mp4`.
   Run `narrate_v3.py` after every `storyboard_v3.py`: it writes the measured timings back into `shots_v3.json`.
4. The version with the footage's sound: `V3_FOOTAGE=footage_v3_sound.json python3 narrate_v3.py` (writes
   `narration_v3_sound.wav`), then `V3_FOOTAGE=footage_v3_sound.json python3 compose_v3.py --frames <a copy of the
   frames folder without H1a's frames 864–1133> --audio narration_v3_sound.wav --out /tmp/v3/fallback_v3_sound.mp4`.
5. The checks: load `ProgramV3` in a server and run `check_cams_v3.run` (its docstring has the command); about 8
   minutes. If L6a's wire or sparks change, write `l6a_cut_v3.json` again the same way with `dump_l6a_cut_v3.run`
   (about 20 s).
6. Unreal: see [Unreal](#unreal).
